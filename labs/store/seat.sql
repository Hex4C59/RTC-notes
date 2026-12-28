PRAGMA foreign_keys = ON;
CREATE TABLE seat (
    room TEXT NOT NULL,
    session INTEGER NOT NULL CHECK (session > 0),
    holder TEXT,
    version INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (room, session)
);
CREATE TABLE receipt (
    room TEXT NOT NULL, session INTEGER NOT NULL, actor TEXT NOT NULL,
    request_id TEXT NOT NULL, candidate TEXT NOT NULL, outcome TEXT NOT NULL,
    PRIMARY KEY (room, session, actor, request_id),
    FOREIGN KEY (room, session) REFERENCES seat(room, session)
);
CREATE TABLE outbox (
    event_id INTEGER PRIMARY KEY, room TEXT NOT NULL, session INTEGER NOT NULL,
    version INTEGER NOT NULL, holder TEXT, sent INTEGER NOT NULL DEFAULT 0,
    UNIQUE (room, session, version)
);
CREATE INDEX pending_event ON outbox(sent, event_id);
CREATE TABLE display_state (
    room TEXT PRIMARY KEY, session INTEGER NOT NULL, version INTEGER NOT NULL,
    holder TEXT
);
INSERT INTO seat(room,session) VALUES ('r8',1);
