-- 只能由配套程序在新建的临时数据库内执行。账号、房间、时间均为构造值。
CREATE TABLE broadcast (
    room VARCHAR(12) NOT NULL,
    session INTEGER NOT NULL,
    live INTEGER NOT NULL,
    PRIMARY KEY (room, session)
);
CREATE TABLE application (
    room VARCHAR(12) NOT NULL,
    session INTEGER NOT NULL,
    user_id VARCHAR(12) NOT NULL,
    state VARCHAR(16) NOT NULL,
    PRIMARY KEY (room, session, user_id)
);
INSERT INTO broadcast VALUES ('r8',1,0),('r8',2,1),('r9',1,1);
INSERT INTO application VALUES
    ('r8',1,'a','waiting'),('r8',2,'a','waiting'),('r8',2,'b','waiting'),
    ('r8',2,'c','accepted'),('r9',1,'a','rejected');

-- 两条申请可以同时到达。按到达时刻分页时，还要用事件号分开。
CREATE TABLE room_event (
    id INTEGER PRIMARY KEY,
    room INTEGER NOT NULL,
    arrived_ms INTEGER NOT NULL
);
INSERT INTO room_event VALUES (1,8,10),(2,8,20),(3,8,20),(4,8,30),(5,9,30);
CREATE INDEX by_room_time ON room_event(room, arrived_ms, id);
CREATE TABLE seat (
    room INTEGER PRIMARY KEY,
    version INTEGER NOT NULL,
    holder INTEGER
);
INSERT INTO seat VALUES (8,0,NULL);
