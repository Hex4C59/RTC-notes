final class Reference {
    private final Port port;
    private int session;
    private int epoch;
    private int window;
    private int lastToken;
    private boolean alive;
    private boolean visible;

    Reference(Port port) { this.port = port; }
    private void close() {
        if (alive) {
            alive = false;
            visible = false;
            port.stopAndRelease();
        }
    }
    String onEvent(Event e) {
        if (e.kind().equals("open")) {
            if (e.session() <= session || e.epoch() != 1 || e.window() <= 0) return "stale";
            close();
            session = e.session();
            epoch = 1;
            window = e.window();
            lastToken = 0;
            port.start(session, window);
            alive = visible = true;
            return "opened";
        }
        if (!alive || e.session() != session || e.window() != window) return "stale";
        // A stop or a window loss applies across seeks within this same playback.
        if (e.kind().equals("destroy") || e.kind().equals("stop") || e.kind().equals("error")) {
            close();
            return "closed";
        }
        if (e.epoch() != epoch) return "stale";
        switch (e.kind()) {
            case "seek":
                port.flushAndResume(++epoch);
                lastToken = 0;
                return "seeked";
            case "hide":
                visible = false;
                return "hidden";
            case "show":
                visible = true;
                return "visible";
            case "out":
                if (e.token() <= lastToken) return "stale";
                lastToken = e.token();
                boolean display = visible && e.hasPicture();
                port.giveBack(e.token(), display);
                if (e.ends()) close();
                if (display) return e.ends() ? "last" : "submit";
                return e.ends() ? "end" : "discard";
            default:
                return "invalid";
        }
    }
}
