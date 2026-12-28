import android.graphics.ImageFormat;
import android.graphics.Rect;
import android.media.Image;
import android.media.MediaCodec;
import android.media.MediaCodecInfo;
import android.media.MediaCodecList;
import android.media.MediaExtractor;
import android.media.MediaFormat;
import android.os.SystemClock;
import java.io.File;
import java.io.FileInputStream;
import java.nio.ByteBuffer;

/**
 * Companion to SubmitCheck. Request CPU-readable YUV on API 35.
 * Fixed input: a silent MP4 from labs/endpoints/windows/check_mf.py.
 */
public final class PixelCheck {
    private static void require(boolean condition, String msg) {
        if (!condition) throw new AssertionError(msg);
    }

    private static int sample(Image image, int x, int y) {
        Rect rect = image.getCropRect();
        require(x >= 0 && y >= 0 && x < rect.width() && y < rect.height(), "outside crop");
        Image.Plane luma = image.getPlanes()[0];
        ByteBuffer bytes = luma.getBuffer();
        // Row stride is a byte count. Crop offsets are expressed in luma pixels.
        int offset = (rect.top + y) * luma.getRowStride() + (rect.left + x) * luma.getPixelStride();
        return bytes.get(bytes.position() + offset) & 255;
    }

    private static int number(Image image) {
        require(image.getFormat() == ImageFormat.YUV_420_888, "need YUV_420_888");
        int value = 0;
        for (int bit = 0; bit < 8; ++bit) {
            // Sample the center of each square made by labs/playback/source.py.
            int level = sample(image, 23 + 16 * bit, 14);
            require(level <= 90 || level >= 175, "ambiguous bit level " + level);
            value = value * 2 + (level >= 175 ? 1 : 0);
        }
        return value;
    }

    private static void decode(MediaExtractor file, MediaCodec decoder, boolean fault) throws Exception {
        MediaCodec.BufferInfo info = new MediaCodec.BufferInfo();
        int frames = 0;
        long firstUs = 0;
        boolean sentEnd = false;
        long deadline = SystemClock.elapsedRealtime() + 15000;
        while (true) {
            require(SystemClock.elapsedRealtime() < deadline, "deadline");
            if (!sentEnd) {
                int index = decoder.dequeueInputBuffer(5000);
                if (index >= 0) {
                    ByteBuffer input = decoder.getInputBuffer(index);
                    require(input != null, "input missing");
                    input.clear();
                    int bytes = file.readSampleData(input, 0);
                    if (bytes < 0) {
                        sentEnd = true;
                        decoder.queueInputBuffer(index, 0, 0, 0, MediaCodec.BUFFER_FLAG_END_OF_STREAM);
                    } else {
                        decoder.queueInputBuffer(index, 0, bytes, file.getSampleTime(), 0);
                        file.advance();
                    }
                }
            }
            int index = decoder.dequeueOutputBuffer(info, 5000);
            if (index == MediaCodec.INFO_OUTPUT_FORMAT_CHANGED) {
                System.out.println("output=" + decoder.getOutputFormat());
            }
            if (index < 0) continue;
            boolean end = (info.flags & MediaCodec.BUFFER_FLAG_END_OF_STREAM) != 0;
            try {
                // The last image can carry end-of-stream itself.
                if (info.size > 0 && (info.flags & MediaCodec.BUFFER_FLAG_CODEC_CONFIG) == 0) {
                    try (Image image = decoder.getOutputImage(index)) {
                        require(image != null, "no readable image");
                        Rect crop = image.getCropRect();
                        require(crop.width() == 160 && crop.height() == 96, "size " + crop);
                        if (frames == 0) {
                            firstUs = info.presentationTimeUs;
                            System.out.println("first_us=" + firstUs + " row_bytes="
                                    + image.getPlanes()[0].getRowStride());
                        }
                        int id = number(image);
                        boolean flash = sample(image, 80, 85) > 175;
                        require(id == frames, "id=" + id + " expected=" + frames);
                        require(flash == (id == 10 || id == 35), "wrong flash at " + id);
                        long expectedUs = frames * (fault ? 4000L : 40000L);
                        require(info.presentationTimeUs - firstUs == expectedUs, "spacing at " + id);
                        ++frames;
                    }
                }
            } finally {
                decoder.releaseOutputBuffer(index, false);
            }
            if (end) break;
        }
        require(frames == 50, "incomplete " + frames);
        System.out.println("PASS pixels=0..49 spacing_us=40000 flashes=10,35");
    }

    private static String softwareDecoder(MediaCodecList catalog, MediaFormat format) {
        for (MediaCodecInfo component : catalog.getCodecInfos()) {
            if (component.isEncoder() || component.isAlias() || !component.isSoftwareOnly()) continue;
            for (String mime : component.getSupportedTypes()) {
                if ("video/avc".equals(mime)
                        && component.getCapabilitiesForType(mime).isFormatSupported(format)) {
                    return component.getName();
                }
            }
        }
        return null;
    }

    public static void main(String[] args) {
        try {
            runTest(args);
        } catch (Exception | AssertionError error) {
            // app_process can otherwise report a generic process death. Keep the failing check.
            error.printStackTrace(System.err);
            System.exit(1);
        }
    }

    private static void runTest(String[] args) throws Exception {
        require(args.length == 1 || (args.length == 2 && (args[1].equals("--wrong-time")
                || args[1].equals("--software"))),
                "pass lesson.mp4 [--wrong-time|--software]");
        MediaExtractor file = new MediaExtractor();
        try (FileInputStream src = new FileInputStream(new File(args[0]))) {
            file.setDataSource(src.getFD());
            require(file.getTrackCount() == 1, "one video track expected");
            MediaFormat fmt = file.getTrackFormat(0);
            require("video/avc".equals(fmt.getString(MediaFormat.KEY_MIME)), "expected AVC");
            file.selectTrack(0);
            // Require this output layout; whether a component can supply it is device-specific.
            fmt.setInteger(MediaFormat.KEY_COLOR_FORMAT,
                    MediaCodecInfo.CodecCapabilities.COLOR_FormatYUV420Flexible);
            MediaCodecList catalog = new MediaCodecList(MediaCodecList.REGULAR_CODECS);
            String name = args.length == 2 && args[1].equals("--software")
                    ? softwareDecoder(catalog, fmt) : catalog.findDecoderForFormat(fmt);
            require(name != null, "no compatible decoder for this format");
            MediaCodec decoder = MediaCodec.createByCodecName(name);
            boolean started = false;
            try {
                MediaCodecInfo caps = decoder.getCodecInfo();
                System.out.println("name=" + name + " advertisedHardware=" + caps.isHardwareAccelerated()
                        + " softwareOnly=" + caps.isSoftwareOnly());
                decoder.configure(fmt, null, null, 0);
                decoder.start();
                started = true;
                decode(file, decoder, args.length == 2 && args[1].equals("--wrong-time"));
            } finally {
                try {
                    if (started) decoder.stop();
                } finally {
                    decoder.release();
                }
            }
        } finally {
            file.release();
        }
    }
    private PixelCheck() {}
}
