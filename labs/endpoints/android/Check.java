import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.Random;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.FutureTask;
import java.util.concurrent.TimeUnit;
import java.util.function.Function;

public final class Check {
    private static final class RecordingPort implements Port {
        final List<String> calls = new ArrayList<>();
        final Thread owner = Thread.currentThread();
        boolean running;
        int s, epoch, w;
        void require(boolean ok) {
            if (!ok || owner != Thread.currentThread()) throw new IllegalStateException("port owner or state");
        }
        public void start(int session, int window) {
            require(!running);
            running = true;
            s = session; w = window; epoch = 1;
            calls.add("open:" + s + ":" + w);
        }
        public void flushAndResume(int next) {
            require(running && next == epoch + 1);
            epoch = next;
            calls.add("seek:" + epoch);
        }
        public void giveBack(int token, boolean render) {
            require(running);
            calls.add((render ? "draw:" : "drop:") + token);
        }
        public void stopAndRelease() {
            require(running);
            running = false;
            calls.add("close:" + s);
        }
    }
    private final RecordingPort port = new RecordingPort();
    private final Function<Event,String> onEvent;
    private int steps;
    private Check(boolean student) {
        onEvent = student ? new Start(port)::onEvent : new Reference(port)::onEvent;
    }
    private void step(Event event, String want, boolean verbose) {
        steps++;
        port.calls.clear();
        String actual = onEvent.apply(event);
        for (String call : port.calls) actual += " " + call;
        if (verbose) System.out.println(steps + " " + event.kind() + " -> " + actual);
        if (!actual.equals(want)) throw new AssertionError(
                "FAIL step " + steps + " " + event + " expected " + want + ", got " + actual);
    }

    private void run(boolean verbose, long seed) throws Exception {
        List<String> fixture = Files.readAllLines(Path.of("switch.txt"));
        String[] expected = {
            "opened open:7:20", "submit draw:1", "hidden", "discard drop:2",
            "seeked seek:2", "stale", "visible", "submit draw:1", "closed close:7",
            "opened open:8:21", "stale", "stale", "last draw:1 close:8", "stale"};
        if (fixture.size() != expected.length) throw new AssertionError("sample changed");
        for (int i=0; i<fixture.size(); ++i) step(Event.parse(fixture.get(i)),expected[i],verbose);
        Random random = new Random(seed);
        for (int s = 9; s < 59; ++s) {
            int w = 1 + random.nextInt(900);
            int k = 1 + random.nextInt(70);
            step(new Event("open",s,1,w,0,0),"opened open:" + s + ":" + w,false);
            step(new Event("open",s,1,w,0,0),"stale",false);
            step(new Event("out",s,1,w,k,1),"submit draw:" + k,false);
            step(new Event("out",s,1,w,k,1),"stale",false);
            step(new Event("out",s,1,w+1,k+1,1),"stale",false);
            step(new Event("seek",s,1,w,0,0),"seeked seek:2",false);
            step(new Event("out",s,1,w,k+1,3),"stale",false);
            step(new Event("seek",s,1,w,0,0),"stale",false);
            step(new Event("out",s,2,w,1,0),"discard drop:1",false);
            switch (s % 4) {
                case 0 -> step(new Event("error",s,2,w,0,0),"closed close:" + s,false);
                case 1 -> step(new Event("out",s,2,w,2,2),"end drop:2 close:" + s,false);
                case 2 -> step(new Event("stop",s,1,w,0,0),"closed close:" + s,false);
                case 3 -> {
                    step(new Event("hide",s,2,w,0,0),"hidden",false);
                    step(new Event("out",s,2,w,2,3),"end drop:2 close:" + s,false);
                }
            }
            step(new Event("destroy",s,2,w,0,0),"stale",false);
        }
        // A callback is captured on a worker before session 60 but delivered after it.
        step(Event.parse("open 59 1 7 0 0"),"opened open:59:7",verbose);
        CountDownLatch captured = new CountDownLatch(1), resumed = new CountDownLatch(1);
        FutureTask<Event> late = new FutureTask<>(() -> {
            Event envelope = Event.parse("out 59 1 7 1 1");
            captured.countDown();
            if (!resumed.await(3, TimeUnit.SECONDS)) throw new AssertionError("timed out");
            return envelope;
        });
        Thread worker = new Thread(late, "delayed-callback");
        worker.start();
        try {
            if (!captured.await(3, TimeUnit.SECONDS)) throw new AssertionError("timed out");
            step(Event.parse("open 60 1 7 0 0"),"opened close:59 open:60:7",verbose);
        } finally { resumed.countDown(); }
        step(late.get(3, TimeUnit.SECONDS),"stale",verbose);
        worker.join(3000);
        step(Event.parse("out 60 1 7 1 1"),"submit draw:1",verbose);
        step(Event.parse("stop 60 1 7 0 0"),"closed close:60",verbose);
        if (worker.isAlive() || port.running) throw new AssertionError("resource remains");
        System.out.println("PASS " + steps + " steps seed=" + seed + " late callback, no Android device");
    }
    public static void main(String[] args) throws Exception {
        List<String> flags = List.of(args);
        int idx = flags.indexOf("--seed");
        long seed = idx == -1 ? 4123 : Long.parseLong(args[idx+1]);
        new Check(flags.contains("--student")).run(flags.contains("--verbose"),seed);
    }
}
