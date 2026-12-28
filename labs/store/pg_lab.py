"""Optional Linux lab. Creates and stops its own Unix-socket-only PostgreSQL 16 cluster."""
import concurrent.futures
import os
from pathlib import Path
import stat
import subprocess
import tempfile
import threading

def main():
    if os.name != "posix" or os.getuid() == 0:
        raise SystemExit("Use an ordinary Linux user, not root.")
    bins = Path(os.environ.get("PG_LAB_BIN", "/usr/lib/postgresql/16/bin"))
    needed = ["initdb", "pg_ctl", "psql", "postgres"]
    if not all((bins / tool).is_file() for tool in needed):
        raise SystemExit("PostgreSQL 16 binaries missing; set PG_LAB_BIN to the bin directory.")
    env = {k:v for k,v in os.environ.items() if not k.startswith("PG")}
    env.update(PGCONNECT_TIMEOUT="3", LC_ALL="C")
    with tempfile.TemporaryDirectory(prefix="pg16-") as name:
        work = Path(name).resolve()
        if stat.S_IMODE(work.stat().st_mode) != 0o700 or work.stat().st_uid != os.getuid():
            raise SystemExit("This filesystem cannot isolate the socket; choose a private Linux TMPDIR.")
        if len(os.fsencode(work)) > 83:
            raise SystemExit("Use a shorter TMPDIR for the Unix socket.")
        def call(cmd, *args, sql=None):
            proc = subprocess.run([str(bins / cmd), *args], text=True, input=sql,
                                  cwd=work, env=env, timeout=45, capture_output=True)
            if proc.returncode:
                raise RuntimeError(f"{cmd}: {proc.stderr[-1200:]} {proc.stdout[-300:]}")
            return proc.stdout.strip()
        version = call("postgres", "--version")
        print(version)
        if "(PostgreSQL) 16." not in version:
            raise SystemExit("Use PostgreSQL 16 binaries in PG_LAB_BIN.")
        call("initdb", "-D", "data", "-U", "lab", "-A", "trust", "--auth-host=reject",
             "--encoding=UTF8", "--locale=C", "--no-sync")
        with (work/"data"/"postgresql.conf").open("a", encoding="ascii") as cfg:
            cfg.write("\nlisten_addresses = ''\nport = 55436\n")
            cfg.write("unix_socket_directories = '..'\nunix_socket_permissions = 0700\n")
            cfg.write("shared_buffers = '8MB'\nmax_connections = 12\n")
        def server(action):
            call("pg_ctl", "-D", "data", "-l", "lab.log", "-w", "-t", "20",
                 "-m", "fast", action)
        def query(sql):
            return call("psql", "-h", str(work), "-p", "55436", "-U", "lab", "-d", "postgres",
                        "-X", "-qAt", "-v", "ON_ERROR_STOP=1", "-w", sql=sql)
        def check(condition, msg):
            if not condition:
                raise RuntimeError(msg)
        running=False
        try:
            server("start")
            running=True
            check(query("SHOW listen_addresses;")=="", "unexpected TCP listener")
            query("CREATE TABLE seat(room int PRIMARY KEY, holder text, version int NOT NULL);"
                  "INSERT INTO seat VALUES(8,NULL,0);"
                  "CREATE TABLE receipt(id text PRIMARY KEY, value text NOT NULL);")
            barrier=threading.Barrier(2, timeout=6)
            def claim(user):
                # Validated constant fixture values only. Use query parameters in application code.
                if user not in ("a","b"):
                    raise ValueError(user)
                barrier.wait()
                return query(
                    "BEGIN ISOLATION LEVEL READ COMMITTED;\n"
                    "SET LOCAL lock_timeout='5s';\n"
                    "WITH won AS (UPDATE seat SET holder='"+user+"',version=version+1 "
                    "WHERE room=8 AND holder IS NULL RETURNING holder) SELECT count(*) FROM won;\n"
                    "SELECT pg_sleep(0.10);\nCOMMIT;")
            with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
                counts=sorted(pool.map(claim, ["a","b"]))
            check(counts==["0","1"], str(counts))
            print("conditional rows",counts)
            query("BEGIN; UPDATE seat SET version=99; ROLLBACK;")
            check(query("SELECT version FROM seat;")=="1","rollback")
            for value in ("saved", "duplicate"):
                query("INSERT INTO receipt VALUES('q1','"+value+"') ON CONFLICT (id) DO NOTHING;")
            server("stop")
            running=False
            server("start")
            running=True
            check(query("SELECT value FROM receipt WHERE id='q1';")=="saved","receipt")
            check(query("SELECT version FROM seat WHERE room=8;")=="1","version")
            print("PASS PostgreSQL: rollback=1 restart=1 receipt=saved tcp=off")
        finally:
            if running or (work/"data"/"postmaster.pid").exists():
                server("stop")

if __name__=="__main__":
    main()
