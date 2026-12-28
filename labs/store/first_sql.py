"""Run a small insert, read, conditional update, rollback, commit and delete."""
import sqlite3
from contextlib import closing
from pathlib import Path

def run():
    with closing(sqlite3.connect(":memory:",isolation_level=None)) as db:
        db.executescript(Path(__file__).with_name("seat.sql").read_text(encoding="utf-8"))
        def show():
            print(db.execute("SELECT room, session, holder, version FROM seat "
                             "ORDER BY room,session").fetchall())
        show()
        db.execute("INSERT INTO seat(room,session) VALUES (?,?)",("r9",1))
        show()
        sql=("UPDATE seat SET holder=?,version=version+1 "
             "WHERE room=? AND session=? AND holder IS NULL")
        db.execute("BEGIN")
        print("try",db.execute(sql, ("a","r8",1)).rowcount)
        show()
        db.execute("ROLLBACK")
        show()
        db.execute("BEGIN")
        print("first",db.execute(sql, ("a","r8",1)).rowcount)
        print("second",db.execute(sql, ("b","r8",1)).rowcount)
        db.execute("COMMIT")
        show()
        print("removed",db.execute("DELETE FROM seat WHERE room=? AND session=? "
                                  "AND holder IS NULL",("r9",1)).rowcount)
        show()
        if db.execute("SELECT * FROM seat").fetchall()!=[("r8",1,"a",1)]:
            raise SystemExit("unexpected rows")
if __name__=="__main__": run()
