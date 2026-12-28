"""Optional Linux lab. No host, port, password, existing database or Python driver required."""
import os
from pathlib import Path
import shutil
import stat
import subprocess
import tempfile
import time

def main():
    if os.name!="posix" or os.getuid()==0:
        raise SystemExit("Use an ordinary Linux user, not root.")
    if not all(shutil.which(x) for x in ("redis-server","redis-cli")):
        raise SystemExit("Need Redis 7.x server and CLI")
    env={k:v for k,v in os.environ.items() if not k.startswith("REDIS")}
    with tempfile.TemporaryDirectory(prefix="redis-") as name:
        work=Path(name).resolve()
        if stat.S_IMODE(work.stat().st_mode)!=0o700 or work.stat().st_uid!=os.getuid():
            raise SystemExit("Choose a Linux TMPDIR with private directory permissions.")
        sock=work/"only.sock"
        if len(os.fsencode(sock))>98:
            raise SystemExit("Use a shorter TMPDIR.")
        proc=subprocess.Popen(["redis-server","--port","0","--unixsocket",str(sock),
            "--unixsocketperm","700","--save","","--appendonly","no","--daemonize","no",
            "--dir",str(work),"--logfile","redis.log"],cwd=work,env=env,
            stdout=subprocess.DEVNULL,stderr=subprocess.STDOUT)
        def redis(*args):
            call=subprocess.run(["redis-cli","--raw","-s",str(sock),*args],cwd=work,env=env,
                                text=True,capture_output=True,timeout=4,check=True)
            return call.stdout.strip()
        def expect(actual,desired):
            if actual!=desired:
                raise RuntimeError(f"got {actual!r} expected {desired!r}")
        try:
            for _ in range(100):
                if sock.exists() or proc.poll() is not None:
                    break
                time.sleep(0.03)
            expect(redis("PING"),"PONG")
            expect(redis("CONFIG","GET","port"),"port\n0")
            version=next(s for s in redis("INFO","server").splitlines() if s.startswith("redis_version:"))
            print(version)
            if not version.startswith("redis_version:7."):
                raise SystemExit("This lesson targets Redis 7.x.")
            expect(redis("SET","r8:title","old","EX","60"),"OK")
            current="new"
            expect(redis("GET","r8:title"),"old")
            expect(redis("DEL","r8:title"),"1")
            expect(redis("GET","r8:title"),"")
            expect(redis("SET","r8:title",current,"EX","60"),"OK")
            expect(redis("GET","r8:title"),current)
            print("cache stale -> miss -> new")
            # Demonstrates a short-lived de-dup marker, not an authorization record.
            expect(redis("SET","seen:41","a","NX","EX","60"),"OK")
            expect(redis("SET","seen:41","b","NX","EX","60"),"")
            expect(redis("GET","seen:41"),"a")
            expect(redis("XGROUP","CREATE","updates","ui","0","MKSTREAM"),"OK")
            event=redis("XADD","updates","*","session","1","version","2","holder","none")
            first=redis("XREADGROUP","GROUP","ui","worker-a","COUNT","1","STREAMS","updates",">")
            expect(first.splitlines()[1],event)
            expect(redis("XPENDING","updates","ui").splitlines()[0],"1")
            # Worker A has applied the snapshot but not acknowledged it.
            seen={event}
            retry=redis("XAUTOCLAIM","updates","ui","worker-b","0","0-0","COUNT","1")
            again=retry.splitlines()[1]
            expect(again,event)
            seen.add(again)
            expect(len(seen),1)
            expect(redis("XACK","updates","ui",again),"1")
            expect(redis("XPENDING","updates","ui").splitlines()[0],"0")
            expect(redis("XLEN","updates"),"1")
            print("PASS Redis: tcp=off deliveries=2 distinct=1 pending=0 retained=1")
        finally:
            if proc.poll() is None:
                proc.terminate()
                try:proc.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait()

if __name__=="__main__":
    main()
