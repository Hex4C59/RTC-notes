// Plain Java 17 model, no Android runtime. These flags are specific to this exercise.
record Event(String kind, int session, int epoch, int window, int token, int flags) {
    static Event parse(String line) {
        String[] fields = line.trim().split("\\s+");
        if (fields.length != 6) throw new IllegalArgumentException(line);
        return new Event(fields[0], Integer.parseInt(fields[1]), Integer.parseInt(fields[2]),
                Integer.parseInt(fields[3]), Integer.parseInt(fields[4]), Integer.parseInt(fields[5]));
    }
    boolean hasPicture() { return (flags & 1) != 0; }
    boolean ends() { return (flags & 2) != 0; }
}
