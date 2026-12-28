import android.media.MediaCodec;
import android.media.MediaCodecInfo;
import android.media.MediaCodecList;
import android.media.MediaFormat;
import android.media.MediaMuxer;
import android.opengl.EGL14;
import android.opengl.EGLConfig;
import android.opengl.EGLContext;
import android.opengl.EGLDisplay;
import android.opengl.EGLExt;
import android.opengl.EGLSurface;
import android.opengl.GLES20;
import android.os.SystemClock;
import android.view.Surface;
import java.io.File;
import java.nio.ByteBuffer;

/** API 35 教学录像。只输入合成的黑白编号，最后交给 PixelCheck 独立解码。 */
public final class EncodeCheck {
    private static final int W = 160, H = 96, COUNT = 50;
    private static final long STEP_US = 40000;
    private static void check(boolean ok, String reason) {
        if (!ok) throw new AssertionError(reason);
    }

    // 把 OpenGL ES 绘图目标连接到编码器的输入 Surface。所有操作都在本线程执行。
    private static final class Drawing implements AutoCloseable {
        private EGLDisplay display = EGL14.EGL_NO_DISPLAY;
        private EGLSurface window = EGL14.EGL_NO_SURFACE;
        private EGLContext context = EGL14.EGL_NO_CONTEXT;

        void open(Surface target) {
            display = EGL14.eglGetDisplay(EGL14.EGL_DEFAULT_DISPLAY);
            check(!display.equals(EGL14.EGL_NO_DISPLAY), "EGL display");
            int[] version = new int[2];
            check(EGL14.eglInitialize(display, version, 0, version, 1), "eglInitialize");
            int[] attributes = {
                EGL14.EGL_SURFACE_TYPE, EGL14.EGL_WINDOW_BIT,
                EGL14.EGL_RED_SIZE, 8, EGL14.EGL_GREEN_SIZE, 8, EGL14.EGL_BLUE_SIZE, 8,
                EGL14.EGL_RENDERABLE_TYPE, EGL14.EGL_OPENGL_ES2_BIT,
                0x3142, 1, // EGL_RECORDABLE_ANDROID
                EGL14.EGL_NONE
            };
            EGLConfig[] candidates = new EGLConfig[1];
            int[] count = new int[1];
            check(EGL14.eglChooseConfig(display, attributes, 0, candidates, 0, 1, count, 0)
                    && count[0] == 1, "need recordable EGL config");
            int[] opts = {EGL14.EGL_CONTEXT_CLIENT_VERSION, 2, EGL14.EGL_NONE};
            context = EGL14.eglCreateContext(display, candidates[0], EGL14.EGL_NO_CONTEXT, opts, 0);
            check(!context.equals(EGL14.EGL_NO_CONTEXT), "EGL context");
            window = EGL14.eglCreateWindowSurface(display, candidates[0], target,
                    new int[]{EGL14.EGL_NONE}, 0);
            check(!window.equals(EGL14.EGL_NO_SURFACE), "EGL surface");
            check(EGL14.eglMakeCurrent(display, window, window, context), "eglMakeCurrent");
            GLES20.glViewport(0, 0, W, H);
            GLES20.glEnable(GLES20.GL_SCISSOR_TEST);
        }

        // 本题用左上角坐标。GL 的剪裁矩形从左下角算起。
        private void fill(int x, int y, int w, int h, float gray) {
            GLES20.glScissor(x, H - y - h, w, h);
            GLES20.glClearColor(gray, gray, gray, 1f);
            GLES20.glClear(GLES20.GL_COLOR_BUFFER_BIT);
        }

        void draw(int id, long ns) {
            fill(0, 0, W, H, 0f);
            for (int i = 0; i < 8; ++i) {
                if ((id & (128 >> i)) != 0) fill(16 + 16 * i, 6, 15, 16, 1f);
            }
            if (id == 10 || id == 35) fill(0, 76, W, 20, 1f);
            check(GLES20.glGetError() == GLES20.GL_NO_ERROR, "GL draw");
            check(EGLExt.eglPresentationTimeANDROID(display, window, ns), "EGL time");
            check(EGL14.eglSwapBuffers(display, window), "EGL swap");
        }

        @Override public void close() {
            if (display.equals(EGL14.EGL_NO_DISPLAY)) return;
            EGL14.eglMakeCurrent(display, EGL14.EGL_NO_SURFACE,
                    EGL14.EGL_NO_SURFACE, EGL14.EGL_NO_CONTEXT);
            if (!window.equals(EGL14.EGL_NO_SURFACE)) EGL14.eglDestroySurface(display, window);
            if (!context.equals(EGL14.EGL_NO_CONTEXT)) EGL14.eglDestroyContext(display, context);
            EGL14.eglReleaseThread();
            EGL14.eglTerminate(display);
        }
    }

    private static final class Output implements AutoCloseable {
        final MediaCodec codec;
        final MediaMuxer mux;
        final MediaCodec.BufferInfo info = new MediaCodec.BufferInfo();
        int track = -1, samples = 0;
        boolean started = false, ended = false;
        long firstUs;

        Output(MediaCodec codec, File file) throws Exception {
            this.codec = codec;
            this.mux = new MediaMuxer(file.getAbsolutePath(),
                    MediaMuxer.OutputFormat.MUXER_OUTPUT_MPEG_4);
        }

        void drain(boolean finish) {
            long end = SystemClock.elapsedRealtime() + 15000;
            while (!ended) {
                check(SystemClock.elapsedRealtime() < end, "encoder timeout");
                int slot = codec.dequeueOutputBuffer(info, finish ? 10000 : 0);
                if (slot == MediaCodec.INFO_TRY_AGAIN_LATER) {
                    if (!finish) return; // 当前还没有，先去画下一张。
                    continue;           // 输入已经结束，仍可能有图留在编码器里。
                }
                if (slot == MediaCodec.INFO_OUTPUT_FORMAT_CHANGED) {
                    check(!started, "this lesson expects one track format");
                    MediaFormat actual = codec.getOutputFormat();
                    check(actual.containsKey("csd-0"), "missing AVC configuration");
                    track = mux.addTrack(actual);
                    mux.start();
                    started = true;
                    continue;
                }
                if (slot < 0) continue;
                try {
                    boolean config = (info.flags & MediaCodec.BUFFER_FLAG_CODEC_CONFIG) != 0;
                    // 配置已经随输出格式交给了 mux。含有最后一张图的结束缓冲仍要写。
                    if (info.size > 0 && !config) {
                        check(started, "media before format");
                        ByteBuffer buffer = codec.getOutputBuffer(slot);
                        check(buffer != null, "no output");
                        if (samples == 0) firstUs = info.presentationTimeUs;
                        check(info.presentationTimeUs - firstUs == samples * STEP_US,
                                "encoder spacing at " + samples + " got " + info.presentationTimeUs);
                        mux.writeSampleData(track, buffer, info);
                        ++samples;
                    }
                    ended = (info.flags & MediaCodec.BUFFER_FLAG_END_OF_STREAM) != 0;
                } finally {
                    codec.releaseOutputBuffer(slot, false);
                }
            }
        }

        @Override public void close() {
            try {
                if (started) mux.stop();
            } finally {
                mux.release();
            }
        }
    }

    private static void record(File movie, boolean shortInput) throws Exception {
        MediaFormat fmt = MediaFormat.createVideoFormat("video/avc", W, H);
        fmt.setInteger(MediaFormat.KEY_COLOR_FORMAT, MediaCodecInfo.CodecCapabilities.COLOR_FormatSurface);
        fmt.setInteger(MediaFormat.KEY_FRAME_RATE, 25);
        fmt.setInteger(MediaFormat.KEY_BIT_RATE, 500000);
        fmt.setInteger(MediaFormat.KEY_I_FRAME_INTERVAL, 1);
        fmt.setInteger(MediaFormat.KEY_MAX_B_FRAMES, 0); // 本例按显示顺序逐张核对。
        String name = new MediaCodecList(MediaCodecList.REGULAR_CODECS).findEncoderForFormat(fmt);
        check(name != null, "no compatible AVC Surface encoder");
        MediaCodec codec = MediaCodec.createByCodecName(name);
        System.out.println("encoder=" + name + " softwareOnly=" + codec.getCodecInfo().isSoftwareOnly());
        Surface input = null;
        boolean started = false;
        try {
            codec.configure(fmt, null, null, MediaCodec.CONFIGURE_FLAG_ENCODE);
            input = codec.createInputSurface();
            codec.start();
            started = true;
            try (Drawing gl = new Drawing(); Output out = new Output(codec, movie)) {
                gl.open(input);
                int submitted = shortInput ? COUNT - 1 : COUNT;
                for (int id = 0; id < submitted; ++id) {
                    out.drain(false); // 边画边取出，避免一直占用编码器的输出槽位。
                    gl.draw(id, (1000000L + id * STEP_US) * 1000L);
                }
                codec.signalEndOfInputStream();
                int before = out.samples;
                out.drain(true);
                System.out.println("input=" + submitted + " beforeDrain=" + before
                        + " samples=" + out.samples + " eos=" + out.ended);
                check(out.ended && out.samples == COUNT, "expected 50 samples");
            }
        } finally {
            try {
                if (started) codec.stop();
            } finally {
                try {
                    if (input != null) input.release();
                } finally {
                    codec.release();
                }
            }
        }
    }

    public static void main(String[] args) {
        try {
            verify(args);
        } catch (Throwable error) {
            // app_process 的未捕获异常可能只进入系统日志。在终端把失败位置交给学习者。
            error.printStackTrace(System.err);
            System.exit(1);
        }
    }

    private static void verify(String[] args) throws Exception {
        check(args.length == 1 || (args.length == 2 && "--short".equals(args[1])),
                "new-file.mp4 [--short]");
        File file = new File(args[0]);
        check(file.createNewFile(), "use a new file");
        record(file, args.length == 2);
        PixelCheck.main(new String[]{file.getAbsolutePath()});
        System.out.println("PASS encode and read back");
    }
}
