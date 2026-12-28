import android.media.MediaCodec;
import android.media.MediaExtractor;
import android.media.MediaFormat;
import android.view.Surface;
import java.io.File;
import java.io.FileInputStream;
import java.io.IOException;
import java.nio.ByteBuffer;
import java.util.concurrent.atomic.AtomicBoolean;

/**
 * Android API 35 compile exercise. One local, unencrypted H.264 MP4, no sound.
 * A worker owns this call and its codec. The caller owns the Surface, signals
 * cancellation and must wait until the worker stops using it before destroy returns.
 * This drains as quickly as the decoder allows. It is not a timed movie player.
 */
public final class FileToSurface {
    public static int submit(File movie, Surface output, AtomicBoolean cancel) throws IOException {
        if (!movie.isFile() || !output.isValid()) throw new IOException("need file and valid Surface");
        MediaExtractor extractor = new MediaExtractor();
        try (FileInputStream source = new FileInputStream(movie)) {
            extractor.setDataSource(source.getFD());
            MediaFormat selected = null;
            for (int i = 0; i < extractor.getTrackCount(); ++i) {
                MediaFormat track = extractor.getTrackFormat(i);
                if ("video/avc".equals(track.getString(MediaFormat.KEY_MIME))) {
                    extractor.selectTrack(i);
                    selected = track;
                    break;
                }
            }
            if (selected == null) throw new IOException("expected H.264 video");
            MediaCodec codec = MediaCodec.createDecoderByType("video/avc");
            boolean started = false;
            try {
                codec.configure(selected, output, null, 0);
                codec.start();
                started = true;
                return pump(extractor, codec, cancel);
            } finally {
                try {
                    if (started) codec.stop();
                } finally {
                    codec.release();
                }
            }
        } finally {
            extractor.release();
        }
    }

    private static int pump(MediaExtractor extractor, MediaCodec codec, AtomicBoolean cancel)
            throws IOException {
        MediaCodec.BufferInfo info = new MediaCodec.BufferInfo();
        boolean sentEnd = false;
        int submitted = 0;
        long lastProgress = System.nanoTime();
        while (!cancel.get()) {
            if (System.nanoTime() - lastProgress > 5_000_000_000L)
                throw new IOException("no input or output progress for five seconds");
            if (!sentEnd) {
                int input = codec.dequeueInputBuffer(5_000); // microseconds
                if (input >= 0) {
                    ByteBuffer bytes = codec.getInputBuffer(input);
                    if (bytes == null) throw new IOException("missing input buffer");
                    bytes.clear();
                    int count = extractor.readSampleData(bytes, 0);
                    if (count < 0) {
                        codec.queueInputBuffer(input, 0, 0, 0, MediaCodec.BUFFER_FLAG_END_OF_STREAM);
                        sentEnd = true;
                    } else {
                        long ptsUs = extractor.getSampleTime();
                        codec.queueInputBuffer(input, 0, count, ptsUs, 0);
                        extractor.advance();
                    }
                    lastProgress = System.nanoTime();
                }
            }
            int index = codec.dequeueOutputBuffer(info, 5_000);
            if (index == MediaCodec.INFO_OUTPUT_FORMAT_CHANGED) {
                // Fixed test input. A real window must adapt its crop and size here.
                MediaFormat actual = codec.getOutputFormat();
                if (actual.getInteger(MediaFormat.KEY_WIDTH) <= 0 ||
                    actual.getInteger(MediaFormat.KEY_HEIGHT) <= 0)
                    throw new IOException("invalid frame dimensions");
            }
            if (index < 0) continue;
            boolean end = (info.flags & MediaCodec.BUFFER_FLAG_END_OF_STREAM) != 0;
            boolean render = info.size > 0 && !cancel.get();
            codec.releaseOutputBuffer(index, render);
            if (render) ++submitted;
            lastProgress = System.nanoTime();
            if (end) break;
        }
        return submitted;
    }
    private FileToSurface() {}
}
