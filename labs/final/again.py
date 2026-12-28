"""Independent models for the second C++ interviews. Small examples prioritize clarity."""
from itertools import accumulate

def restart(row):
    n,cap,sent,minimum,*data=row
    records=list(zip(*[iter(data)]*3))
    assert len(records)==n and len(data)==3*n
    locked=int(sent>0)
    initial=records[0][1] if locked else 0
    if initial>cap:return ["close",-1,n,0,0]
    cumulative=list(accumulate([r[1] for r in records],initial=0))
    for index,(stamp,_,is_start) in enumerate(records):
        if index<locked or not is_start or stamp<minimum:continue
        retained=initial+cumulative[-1]-cumulative[index]
        if retained<=cap:return ["resume",index,index-locked,retained,retained-sent]
    return ["wait",-1,n-locked,initial,initial-sent]

def confirm(row):
    n,current,screen,now,limit,*data=row
    assert len(data)==n*5
    groups={}
    for seq,(at,g,w,key,kind) in enumerate(zip(*[iter(data)]*5)):
        if current==g and screen==w:
            groups.setdefault(key,[]).append((seq,at,kind))
    pairs=[]
    waiting=expired=0
    for events in groups.values():
        started=next((e for e in events if not e[2]),None)
        if started is None:continue
        end=next((e for e in events if e[0]>started[0] and e[2]),None)
        if end:pairs.append((end[0],end[1],end[1]-started[1]))
        elif started[1]+limit<=now:expired+=1
        else:waiting+=1
    pairs.sort()
    times=[p[1] for p in pairs]
    return [len(pairs),sum(wait>limit for _,_,wait in pairs),waiting,expired,
            n-len(pairs)*2-waiting-expired,times[0] if times else -1,
            max((b-a for a,b in zip(times,times[1:])),default=-1),
            max((p[2] for p in pairs),default=-1)]

def restart_rows(rng):
    for n in (0,1,4,9):
        for cap in (0,1,2,4,16,18):
            for sent in ([0,1] if n else [0]):
                for minimum in (0,1,3):
                    yield [n,cap,sent,minimum,*(x for i in range(n) for x in (i,2,int(i%3==0)))]
    for _ in range(448):
        n=rng.randint(1,80)
        t=rng.choice([0,9000000000])
        rows=[]
        for i in range(n):
            t+=rng.randrange(41)
            rows.append((t,rng.randint(1,65540),rng.randrange(2)))
        sent=rng.choice([0,rng.randrange(rows[0][1])])
        first=rng.randrange(n)
        cap=sum(x[1] for x in rows[first:])+rng.choice([-1,0,1])
        if sent and first:cap+=rows[0][1]
        yield [n,cap,sent,rows[rng.randrange(n)][0],*(v for row in rows for v in row)]
    yield [50000,5000000000,0,0,*(v for i in range(50000) for v in (i,100000,i%2))]

def confirm_rows(rng):
    for start in (0,9000000000):
        for timeout in (1,37,1000):
            for delta in (-1,0,1):
                for kind in (0,1):
                    at=start+timeout+delta
                    yield [2,8,2,at,timeout,start,8,2,15,0,at,8,2,15,kind]
    for _ in range(500):
        at=rng.choice([0,9000000000])
        n=rng.randrange(100)
        events=[]
        for i in range(n):
            at+=rng.randint(0,6)
            events.extend((at,rng.choice([6,7,7,7]),rng.choice([1,2,2,2]),rng.randrange(15),rng.randrange(2)))
        yield [n,7,2,at+rng.randint(0,50),rng.randint(1,100),*events]
    yield [50000,1,1,10000000000,500,*(x for i in range(50000) for x in
           (i if i<25000 else 5000000000+i,1,1,i%25000,i//25000))]
