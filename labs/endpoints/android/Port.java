// Called on a single owner thread. The token labels the particular acquisition, not a slot index.
interface Port {
    void start(int session, int window);
    void flushAndResume(int epoch);
    void giveBack(int token, boolean render);
    void stopAndRelease();
}
