import android.graphics.ImageFormat;
import android.media.Image;
import android.media.ImageReader;
import android.os.Handler;
import android.os.HandlerThread;
import android.os.SystemClock;
import android.view.Surface;
import java.io.File;
import java.io.IOException;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.concurrent.atomic.AtomicReference;

/**
 * Android API 35. Run in a temporary emulator with the silent 160 x 96 lesson.
 * A submitted buffer, an acquired image and a displayed frame are three events.
 */
public final class SubmitCheck {
    private static void require(boolean ok, String reason) {
        if (!ok) throw new AssertionError(reason);
    }

    private static void play(File movie, int generation, boolean cancel) throws Exception {
        AtomicInteger acquired = new AtomicInteger();
        AtomicReference<Throwable> callbackError = new AtomicReference<>();
        HandlerThread receiver = new HandlerThread("images-" + generation);
        receiver.start();
        try (ImageReader reader = ImageReader.newInstance(160, 96, ImageFormat.PRIVATE, 3)) {
            Handler handler = new Handler(receiver.getLooper());
            // PRIVATE buffers need no CPU mapping. Close each image promptly to return its slot.
            reader.setOnImageAvailableListener(new ImageReader.OnImageAvailableListener() {
                @Override public void onImageAvailable(ImageReader source) {
                    try (Image image = source.acquireLatestImage()) {
                        if (image == null) return;  // A previous callback may have drained this event.
                        require(image.getWidth() == 160 && image.getHeight() == 96, "geometry");
                        acquired.incrementAndGet();
                    } catch (Throwable problem) {
                        callbackError.compareAndSet(null, problem);
                    }
                }
            }, handler);
            Surface target = reader.getSurface();
            int sent;
            try {
                sent = FileToSurface.submit(movie, target, new AtomicBoolean(cancel));
                // A decoder can submit faster than the consumer acquires. Do not demand 50 callbacks.
                long deadline = SystemClock.elapsedRealtime() + 3000;
                while (!cancel && acquired.get() == 0 && callbackError.get() == null
                        && SystemClock.elapsedRealtime() < deadline) {
                    Thread.sleep(10);
                }
            } finally {
                reader.setOnImageAvailableListener(null, null);
                receiver.quitSafely();
                receiver.join(3000);
            }
            require(!receiver.isAlive(), "image consumer still running");
            if (callbackError.get() != null) throw new AssertionError(callbackError.get());
            System.out.println("generation=" + generation + " submitted=" + sent
                    + " acquired=" + acquired.get());
            require(sent == (cancel ? 0 : 50), "submission count");
            require(cancel ? acquired.get() == 0 : acquired.get() > 0, "acquisition count");
        } finally {
            if (receiver.isAlive()) {
                receiver.quitSafely();
                receiver.join(3000);
            }
        }
    }

    public static void main(String[] args) throws Exception {
        require(args.length == 1, "pass the path to lesson.mp4");
        File movie = new File(args[0]);
        require(movie.isFile(), "missing input");
        play(movie, 1, false);
        // A released Surface must be rejected at entry, before any decoder is configured.
        try (ImageReader closed = ImageReader.newInstance(160, 96, ImageFormat.PRIVATE, 3)) {
            Surface stale = closed.getSurface();
            stale.release();
            require(!stale.isValid(), "old surface still valid");
            try {
                FileToSurface.submit(movie, stale, new AtomicBoolean(false));
                throw new AssertionError("accepted stale surface");
            } catch (IOException expected) {
                require("need file and valid Surface".equals(expected.getMessage()), "unexpected error");
                System.out.println("rejected released Surface");
            }
        }
        play(movie, 2, true);
        play(movie, 3, false);
        System.out.println("PASS no display, no microphone, no camera");
    }
    private SubmitCheck() {}
}
