"""Python 3.9+, SQLite >= 3.24. Exercise files are always created in a fresh private directory."""
import argparse
import concurrent.futures
import sqlite3
import tempfile
import threading
from contextlib import closing
from pathlib import Path

def connect(path):
    db = sqlite3.connect(path, timeout=5.0, isolation_level=None)
    db.execute("PRAGMA foreign_keys=ON")
    return db

def check(condition, message):
    if not condition:
        raise RuntimeError(message)

def init(path):
    with closing(connect(path)) as db:
        db.executescript(Path(__file__).with_name("seat.sql").read_text(encoding="utf-8"))

def claim(path, request_id, candidate, fault=""):
    key = ("r8", 1, "host", request_id)
    with closing(connect(path)) as db:
        db.execute("BEGIN IMMEDIATE")
        try:
            old = db.execute(
                "SELECT candidate, outcome FROM receipt "
                "WHERE room=? AND session=? AND actor=? AND request_id=?", key).fetchone()
            if old is not None:
                db.execute("COMMIT")
                return "replay:" + old[1] if old[0] == candidate else "conflict"
            changed = db.execute(
                "UPDATE seat SET holder=?, version=version+1 "
                "WHERE room=? AND session=? AND holder IS NULL", (candidate, *key[:2])).rowcount
            if fault == "rollback":
                raise ValueError("stopped before receipt")
            result = "ok" if changed == 1 else "busy"
            db.execute("INSERT INTO receipt VALUES (?,?,?,?,?,?)", (*key, candidate, result))
            if changed:
                db.execute("INSERT INTO outbox(room,session,version,holder) "
                           "SELECT room,session,version,holder FROM seat WHERE room=? AND session=?",
                           key[:2])
            db.execute("COMMIT")
        except BaseException:
            if db.in_transaction:
                db.execute("ROLLBACK")
            raise
    if fault == "lost":
        raise TimeoutError("no reply after commit")
    return result

def broken(path):
    # Two independent reads followed by unconditional writes. A controlled interleaving.
    with closing(connect(path)) as a, closing(connect(path)) as b:
        reads = [conn.execute("SELECT holder FROM seat").fetchone()[0] for conn in (a,b)]
        successes = 0
        for conn, old, actor in zip((a,b), reads, ("a","b")):
            if old is None:
                conn.execute("UPDATE seat SET holder=? WHERE room='r8' AND session=1", (actor,))
                successes += 1
        final = a.execute("SELECT holder FROM seat").fetchone()[0]
        check(successes == 2 and final == "b", "failed to reproduce")
        print("unsafe: accepted=2 final=b")

def compete(path):
    barrier = threading.Barrier(2, timeout=5)
    def work(user):
        barrier.wait()
        return claim(path, "req-" + user, user)
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        answers = sorted(pool.map(work, ("a", "b")))
    with closing(connect(path)) as db:
        count = db.execute("SELECT count(*) FROM outbox").fetchone()[0]
        check(answers == ["busy","ok"] and count == 1, "seat overbooked")
        print("safe:", answers, "events", count)

def retry(path):
    try:
        claim(path,"q0","a","rollback")
    except ValueError:
        pass
    with closing(connect(path)) as db:
        check(db.execute("SELECT holder,version FROM seat").fetchone() == (None,0), "partial state")
        check(db.execute("SELECT count(*) FROM receipt").fetchone()[0] == 0, "receipt leaked")
    try:
        claim(path,"q1","a","lost")
    except TimeoutError:
        pass
    # Reopen a connection to the on-disk database and request the same outcome.
    check(claim(path,"q1","a") == "replay:ok", "did not reuse committed result")
    check(claim(path,"q1","b") == "conflict", "same key, different user")
    with closing(connect(path)) as db:
        check(db.execute("SELECT holder,version FROM seat").fetchone() == ("a",1), "double effect")
        check(db.execute("SELECT count(*) FROM outbox").fetchone()[0] == 1, "duplicate event")
        print("retry: rollback=empty lost=replay:ok conflict=conflict version=1 events=1")
        print("plan:", db.execute("EXPLAIN QUERY PLAN SELECT event_id FROM outbox "
                                  "WHERE sent=0 ORDER BY event_id LIMIT 1").fetchall())

def project(db, row):
    # The row is a complete snapshot. Newer state replaces older state.
    return db.execute(
        "INSERT INTO display_state VALUES(?,?,?,?) ON CONFLICT(room) DO UPDATE SET "
        "session=excluded.session, version=excluded.version, holder=excluded.holder "
        "WHERE excluded.session>display_state.session OR "
        "(excluded.session=display_state.session AND excluded.version>display_state.version)",
        row).rowcount

def events(path):
    claim(path,"p","a")
    with closing(connect(path)) as db:
        db.execute("BEGIN IMMEDIATE")
        db.execute("UPDATE seat SET holder=NULL,version=version+1 WHERE room='r8' AND session=1")
        db.execute("INSERT INTO outbox(room,session,version,holder) "
                   "SELECT room,session,version,holder FROM seat WHERE room='r8' AND session=1")
        db.execute("COMMIT")
        one,two=db.execute("SELECT room,session,version,holder FROM outbox ORDER BY event_id").fetchall()
        changes=[project(db,evt) for evt in (two,two,one,("r8",2,1,"b"),two)]
        final=db.execute("SELECT session,version,holder FROM display_state").fetchone()
        check(changes == [1,0,0,1,0] and final == (2,1,"b"), "old effect")
        print("ordered snapshot:", changes, "final",final)

def main():
    parser=argparse.ArgumentParser()
    cases={"unsafe":broken,"safe":compete,"retry":retry,"events":events}
    parser.add_argument("mode",choices=[*cases,"all"],default="all",nargs="?")
    args=parser.parse_args()
    print("SQLite",sqlite3.sqlite_version)
    if sqlite3.sqlite_version_info < (3,24,0):
        raise SystemExit("SQLite >= 3.24 required")
    with tempfile.TemporaryDirectory(prefix="seat-db-") as folder:
        for mode,func in cases.items():
            if args.mode not in ("all",mode):
                continue
            path=Path(folder)/(mode+".sqlite")
            init(path)
            func(path)
    print("PASS",args.mode)

if __name__=="__main__":
    main()
