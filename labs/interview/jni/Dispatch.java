import java.util.Arrays;

// Java 17 on a desktop JVM. No Android SDK and no UI thread are needed here.
public final class Dispatch {
    static { System.loadLibrary("dispatch"); }

    private static final class Sink {
        private final long current;
        private final int throwAt;
        private final long caller = Thread.currentThread().getId();
        private final boolean ignoreGeneration;
        private int last = -1;
        private int received = 0;

        Sink(long current, int throwAt, boolean ignoreGeneration) {
            this.current = current;
            this.throwAt = throwAt;
            this.ignoreGeneration = ignoreGeneration;
        }

        // This runs on a worker started by C++. Do not update a UI widget here.
        synchronized boolean onFrame(long session, int index, byte[] data) {
            if (Thread.currentThread().getId() == caller) throw new AssertionError("same thread");
            if (!ignoreGeneration && session != current) return false;
            if (index == throwAt) throw new IllegalStateException("callback at " + index);
            if (data.length != 1 || data[0] != (byte)(index % 101) || index != last + 1) {
                throw new AssertionError("bad payload or order");
            }
            last = index;
            ++received;
            return true;
        }
        synchronized int count() { return received; }
    }

    private static native int deliver(long session, Sink target, int count);
    private static void check(boolean test, String reason) {
        if (!test) throw new AssertionError(reason);
    }

    public static void main(String[] args) {
        boolean fault = Arrays.asList(args).contains("--accept-old");
        Sink sink = new Sink(8, -1, fault);
        check(deliver(7, sink, 1) == 0 && sink.count() == 0, "old frame reached session 8");
        check(deliver(8, sink, 4096) == 4096 && sink.count() == 4096, "current frames missing");
        Sink failing = new Sink(9, 3, false);
        try {
            deliver(9, failing, 100);
            throw new AssertionError("exception lost");
        } catch (IllegalStateException expected) {
            check("callback at 3".equals(expected.getMessage()), "wrong exception");
            check(failing.count() == 3, "callbacks continued");
        }
        Sink next = new Sink(10, -1, false);
        check(deliver(10, next, 2) == 2 && next.count() == 2, "did not recover");
        System.out.println("PASS stale=0 accepted=4096 beforeError=3 recovered=2");
    }
}
