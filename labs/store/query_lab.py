"""Independent check for a SELECT statement on synthetic SQLite tables."""
import argparse
import random
import sqlite3
from contextlib import closing
from pathlib import Path

here=Path(__file__).resolve().parent
ddl="""
CREATE TABLE broadcast(
  room TEXT NOT NULL, session INTEGER NOT NULL, live INTEGER NOT NULL,
  PRIMARY KEY (room, session)
);
CREATE TABLE application(
  room TEXT NOT NULL, session INTEGER NOT NULL, user_id TEXT NOT NULL,
  state TEXT NOT NULL, PRIMARY KEY(room,session,user_id)
);
"""
example=([("r8",1,0),("r8",2,1),("r9",1,1)],
         [("r8",1,"a","waiting"),("r8",2,"a","waiting"),("r8",2,"b","waiting"),
          ("r8",2,"c","accepted"),("r9",1,"a","rejected")])
def datasets(seed):
    yield example
    yield [],[]
    yield [("r7",1,1)],[]
    yield [("r1",1,0)],[("r1",1,"u","waiting")]
    rand=random.Random(seed)
    for _ in range(40):
        starts=[]
        applicants=[]
        for room in rand.sample(["r5","r21","r3","r8","r1"],rand.randint(1,5)):
            last=rand.randint(1,4)
            for index in range(1,last+1):
                starts.append((room,index,int(index==last and rand.random()<0.8)))
                for k in range(rand.randint(0,8)):
                    applicants.append((room,index,"u"+str(k),
                                       rand.choice(["waiting","accepted","rejected"])))
        rand.shuffle(applicants)
        yield starts,applicants

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("file",type=Path,nargs="?",default=here/"student.sql")
    ap.add_argument("--seed",type=int,default=84)
    ap.add_argument("--show",action="store_true")
    args=ap.parse_args()
    sql=args.file.read_text(encoding="utf-8-sig")
    for i,(rooms,apps) in enumerate(datasets(args.seed),1):
        want=sorted((r,n,sum(1 for x,y,_,s in apps if (x,y,s)==(r,n,"waiting")))
                    for r,n,live in rooms if live)
        with closing(sqlite3.connect(":memory:")) as db:
            db.executescript(ddl)
            db.executemany("INSERT INTO broadcast VALUES (?,?,?)",rooms)
            db.executemany("INSERT INTO application VALUES (?,?,?,?)",apps)
            db.execute("PRAGMA query_only = ON")
            allowed={sqlite3.SQLITE_SELECT,sqlite3.SQLITE_READ,sqlite3.SQLITE_FUNCTION}
            db.set_authorizer(lambda verb,*_: sqlite3.SQLITE_OK if verb in allowed else sqlite3.SQLITE_DENY)
            budget=iter(range(100))
            db.set_progress_handler(lambda: int(next(budget,None) is None),10000)
            try:
                got=db.execute(sql).fetchmany(len(want)+1)
            except sqlite3.Error as exc:
                raise SystemExit(f"SQL case {i}: {exc}") from exc
        if i==1 and args.show: print("case 1",got)
        if got!=want: raise SystemExit(f"FAIL {i} rooms={rooms} apps={apps} got={got} want={want}")
    print("PASS queries",i,"seed",args.seed)

if __name__=="__main__":main()
