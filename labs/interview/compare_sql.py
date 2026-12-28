"""Synthetic data only. SQLite in memory or a fresh local Unix-socket-only lab instance."""
import argparse
import contextlib
import os
from pathlib import Path
import queue
import sqlite3
import stat
import subprocess
import tempfile
import threading
import time

ROOT = Path(__file__).resolve().parent
SEED = (ROOT / "sql/seed.sql").read_text(encoding="utf-8")
COUNT = (ROOT.parent / "store/answer.sql").read_text(encoding="utf-8")
SEEK = (ROOT / "sql/seek.sql").read_text(encoding="utf-8")


def expect(got, wanted):
    if got != wanted:
        raise ValueError(f"expected {wanted!r} but got {got!r}")


def queries(run):
    # 三条错误改写都能执行，结果却不同。先做错误版本，再核对正确版本。
    inner = COUNT.replace("LEFT JOIN", "INNER JOIN")
    wrong_count = COUNT.replace("COUNT(a.user_id)", "COUNT(*)")
    missing_session = COUNT.replace(" AND a.session = b.session", "")
    expect(run(inner), ["r8 2 2"])
    expect(run(wrong_count), ["r8 2 2", "r9 1 1"])
    expect(run(missing_session), ["r8 2 3", "r9 1 0"])
    expect(run(COUNT), ["r8 2 2", "r9 1 0"])
    print("waiting: inner misses r9, count(*) gives 1, old session gives 3, correct 2 and 0")

    # 只记时间会漏掉与上一页最后一条同时到达的事件。
    wrong_page = SEEK.replace(" OR (arrived_ms = 20 AND id > 2)", "")
    expect(run(wrong_page), ["4 30"])
    expect(run(SEEK), ["3 20", "4 30"])
    print("next ids: time only=4, time and id=3,4")
    expect(run("SELECT version FROM seat WHERE room=8;"), ["0"])


def local():
    with contextlib.closing(sqlite3.connect(":memory:")) as db:
        db.executescript(SEED)

        def run(sql):
            return [" ".join(map(str, row)) for row in db.execute(sql)]

        print("SQLite", sqlite3.sqlite_version)
        queries(run)
        print("plan", run("EXPLAIN QUERY PLAN " + SEEK))


class Terminal:
    """One SQL session. A fixed marker ends each response. No user-supplied SQL."""
    def __init__(self, argv, env):
        self.p = subprocess.Popen(argv, env=env, text=True, encoding="utf-8",
                                  stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                  stderr=subprocess.STDOUT, bufsize=1)
        self.rows = queue.Queue()

        def read():
            for line in self.p.stdout:
                self.rows.put(line.rstrip("\r\n"))
            self.rows.put(None)

        self.thread = threading.Thread(target=read, daemon=True)
        self.thread.start()

    def execute(self, sql):
        self.p.stdin.write(sql + "\nSELECT 'rtc_fixture_end';\n")
        self.p.stdin.flush()
        result = []
        while True:
            try:
                line = self.rows.get(timeout=10)
            except queue.Empty as e:
                raise RuntimeError(f"SQL timeout, partial rows {result}") from e
            if line is None:
                raise RuntimeError(f"client stopped early {result}")
            if line == "rtc_fixture_end":
                return result
            if line:
                result.append(" ".join(line.split()))

    def close(self):
        try:
            self.p.stdin.close()
            self.p.wait(timeout=4)
        except (BrokenPipeError, subprocess.TimeoutExpired):
            self.p.kill()
            self.p.wait(timeout=4)
        finally:
            self.thread.join(timeout=4)
            self.p.stdout.close()


@contextlib.contextmanager
def server(kind, prefix, home):
    # 新目录只允许当前普通用户访问。工具只连接这里的 Unix 套接字。
    env = {k: v for k, v in os.environ.items() if not k.startswith(("PG", "MYSQL"))}
    env.update(HOME=str(home), TMPDIR=str(home), LC_ALL="C", PGCONNECT_TIMEOUT="3")

    def call(args):
        r = subprocess.run(args, env=env, text=True, capture_output=True, timeout=75)
        if r.returncode:
            raise RuntimeError(f"{args[0]} failed: {r.stderr[-1200:]} {r.stdout[-500:]}")
        return r.stdout.strip()

    if kind == "postgres":
        base = prefix / "bin"
        version = call([base / "postgres", "--version"])
        if "(PostgreSQL) 16." not in version:
            raise ValueError("requires PostgreSQL 16")
        print(version)
        call([base / "initdb", "-D", "data", "-U", "lab", "--auth-host=reject",
              "--auth-local=trust", "--locale=C", "--encoding=UTF8", "--no-sync"])
        with open("data/postgresql.conf", "a", encoding="ascii") as cfg:
            cfg.write("\nlisten_addresses=''\nport=55437\nunix_socket_directories='..'\n")
            cfg.write("unix_socket_permissions=0700\nshared_buffers='8MB'\nmax_connections=12\n")
        ctl = [base / "pg_ctl", "-D", "data", "-l", "pg.log", "-w", "-t", "25"]
        try:
            call(ctl + ["start"])
            yield [base / "psql", "-X", "-qAt", "-F", " ", "-v", "ON_ERROR_STOP=1",
                   "-U", "lab", "-h", str(home), "-p", "55437", "-d", "postgres"], env
        finally:
            if Path("data/postmaster.pid").exists():
                call(ctl + ["-m", "fast", "stop"])
    else:
        daemon = prefix / "sbin/mysqld"
        client = prefix / "bin/mysql"
        version = call([daemon, "--no-defaults", "--version"])
        if "Ver 8.4." not in version or "MySQL" not in version:
            raise ValueError("requires Oracle MySQL 8.4, with sbin/mysqld and bin/mysql")
        print(version)
        sock = str(home / "only.sock")
        options = [daemon, "--no-defaults", "--basedir=" + str(prefix),
                   "--datadir=" + str(home / "data"), "--socket=" + sock,
                   "--pid-file=" + str(home / "mysql.pid"), "--skip-networking",
                   "--mysqlx=OFF", "--skip-log-bin", "--secure-file-priv=NULL",
                   "--innodb-buffer-pool-size=32M", "--innodb-redo-log-capacity=32M",
                   "--log-error=" + str(home / "mysql.log"), "--performance-schema=OFF"]
        # 仅一次性、无 TCP、0700 的教学目录使用无初始口令的本地账号。
        call(options + ["--initialize-insecure"])
        cli = [client, "--no-defaults", "--no-login-paths", "--protocol=socket",
               "--socket=" + sock, "-uroot", "--connect-timeout=3",
               "--batch", "--unbuffered", "--skip-column-names", "--raw"]
        p = subprocess.Popen(options, env=env, stdin=subprocess.DEVNULL)
        try:
            deadline = time.monotonic() + 35
            while p.poll() is None and time.monotonic() < deadline:
                if Path(sock).is_socket():
                    try:
                        if call(cli + ["-e", "SELECT @@skip_networking;"]) == "1":
                            break
                    except RuntimeError:
                        pass
                time.sleep(0.05)
            else:
                raise RuntimeError("MySQL failed to start in the temporary directory")
            call(cli + ["-e", "CREATE DATABASE rtc_fixture;"])
            yield cli + ["rtc_fixture"], env
        finally:
            if p.poll() is None:
                p.terminate()
                try:
                    p.wait(timeout=30)
                except subprocess.TimeoutExpired:
                    p.kill()
                    p.wait(timeout=5)


def covering_test(kind, run):
    """同一批 4096 条事件，只改变要返回的列。没有向现有业务表写入。"""
    run("CREATE TABLE event_log (id INTEGER PRIMARY KEY, room INTEGER NOT NULL, "
        "stamp INTEGER NOT NULL, caption VARCHAR(192) NOT NULL);")
    # MySQL 的常规 InnoDB 二级索引记录已经携带主键。
    # PostgreSQL 专门把 id 放进叶页，以便下一步把计划与可见性分开。
    extra = " INCLUDE (id)" if kind == "postgres" else ""
    run("CREATE INDEX event_by_room ON event_log(room, stamp)" + extra + ";")
    run("BEGIN;")
    for start in range(0, 4096, 128):
        values = [f"({i},{i % 16},{i},'title{i}-" + "x" * 96 + "')"
                  for i in range(start, start + 128)]
        run("INSERT INTO event_log VALUES " + ",".join(values) + ";")
    run("COMMIT;")
    if kind == "mysql":
        run("ANALYZE TABLE event_log;")
        explain = "EXPLAIN "
    else:
        run("VACUUM (ANALYZE) event_log;")
        explain = "EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF, SUMMARY OFF) "
    tail = " FROM event_log WHERE room=7 AND stamp>=0 ORDER BY stamp LIMIT 3;"
    covered = "SELECT id" + tail
    extra_col = "SELECT id,caption" + tail
    expect(run(covered), ["7", "23", "39"])
    expect(run(extra_col), [f"{i} title{i}-" + "x" * 96 for i in (7, 23, 39)])
    first = " ".join(run(explain + covered))
    second = " ".join(run(explain + extra_col))
    print("covering: ids=7,23,39")
    print("id only:", first)
    print("with caption:", second)
    if kind == "postgres":
        # 未改索引列。更新后即使仍是 Index Only Scan，也可能需要访问表页确认可见性。
        run("UPDATE event_log SET caption='changed' WHERE id=7;")
        expect(run(covered), ["7", "23", "39"])
        print("after update:", " ".join(run(explain + covered)))
        run("VACUUM (ANALYZE) event_log;")
        print("after vacuum:", " ".join(run(explain + covered)))
    else:
        print("InnoDB page bytes:", run("SELECT @@innodb_page_size;")[0])
        print("leaf estimate:", run("SELECT stat_value FROM mysql.innodb_index_stats "
                                    "WHERE database_name=DATABASE() AND table_name='event_log' "
                                    "AND index_name='event_by_room' AND stat_name='n_leaf_pages';"))



def gap_test(kind, a, cli, env):
    # 唯一主键里只有 10 和 20。甲锁定一个范围，乙只试插入原本不存在的 15。
    a("CREATE TABLE gap_test (id INTEGER PRIMARY KEY); INSERT INTO gap_test VALUES (10),(20);")
    for level in ("READ COMMITTED", "REPEATABLE READ"):
        if kind == "mysql":
            a(f"SET TRANSACTION ISOLATION LEVEL {level}; START TRANSACTION;")
            timeout = "SET SESSION innodb_lock_wait_timeout=1;"
        else:
            a(f"BEGIN ISOLATION LEVEL {level};")
            timeout = "SET lock_timeout='2s';"
        try:
            expect(a("SELECT id FROM gap_test WHERE id >= 10 AND id < 20 FOR UPDATE;"), ["10"])
            # 用短命的独立会话容纳预期内的错误，无论能否插入都不保留 15。
            sql = timeout + " BEGIN; INSERT INTO gap_test VALUES (15); ROLLBACK;"
            trial = subprocess.run(cli, env=env, input=sql, text=True, capture_output=True, timeout=10)
            if kind == "mysql" and level == "REPEATABLE READ":
                if trial.returncode == 0 or "ERROR 1205" not in trial.stderr:
                    raise RuntimeError(f"expected InnoDB lock wait, got {trial.stderr!r}")
                print(level, "range [10,20), insert 15 timed out (1205)")
            else:
                if trial.returncode:
                    raise RuntimeError(trial.stderr)
                print(level, "range [10,20), insert 15 succeeded and rolled back")
        finally:
            a("ROLLBACK;")
        expect(a("SELECT COUNT(*) FROM gap_test WHERE id=15;"), ["0"])


def compare(kind, prefix):
    if os.name != "posix" or os.getuid() == 0:
        raise ValueError("requires an ordinary, non-root Linux user")
    prefix = prefix.resolve()
    cwd = Path.cwd()
    with tempfile.TemporaryDirectory(prefix="compare-") as temp:
        home = Path(temp).resolve()
        if (home.stat().st_uid != os.getuid() or stat.S_IMODE(home.stat().st_mode) != 0o700
                or len(os.fsencode(home)) > 80):
            raise ValueError("use a short, private Linux TMPDIR supporting mode 0700")
        os.chdir(home)
        try:
            with server(kind, prefix, home) as (cli, env), contextlib.ExitStack() as stack:
                a = stack.enter_context(contextlib.closing(Terminal(cli, env))).execute
                b = stack.enter_context(contextlib.closing(Terminal(cli, env))).execute
                if kind == "mysql":
                    expect(a("SELECT @@default_storage_engine;"), ["InnoDB"])
                a(SEED)
                queries(a)
                print("plan", a("EXPLAIN " + SEEK))

                # 甲保持同一个事务，乙在两次普通查询之间提交新版本。
                for level, second in [("READ COMMITTED", "1"), ("REPEATABLE READ", "0")]:
                    b("UPDATE seat SET version=0 WHERE room=8;")
                    if kind == "mysql":
                        a(f"SET TRANSACTION ISOLATION LEVEL {level}; START TRANSACTION;")
                    else:
                        a(f"BEGIN ISOLATION LEVEL {level};")
                    first = a("SELECT version FROM seat WHERE room=8;")
                    b("UPDATE seat SET version=1 WHERE room=8;")
                    again = a("SELECT version FROM seat WHERE room=8;")
                    a("COMMIT;")
                    after = a("SELECT version FROM seat WHERE room=8;")
                    expect([first, again, after], [["0"], [second], ["1"]])
                    print(level, first, again, after)
                gap_test(kind, a, cli, env)
                covering_test(kind, a)
                # 即使两边都曾看见空位，也要在更新时重新检查条件。
                for f in (a, b):
                    expect(f("SELECT COUNT(*) FROM seat WHERE holder IS NULL;"), ["1"])
                for f, user in ((a, 11), (b, 12)):
                    f(f"UPDATE seat SET holder={user} WHERE room=8 AND holder IS NULL;")
                expect(b("SELECT holder FROM seat WHERE room=8;"), ["11"])
                print("conditional update: holder=11, TCP disabled")
        except Exception:
            for path in [Path("mysql.log"), Path("pg.log")]:
                if path.exists():
                    print(path.read_text(errors="replace")[-1800:])
            raise
        finally:
            os.chdir(cwd)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("engine", nargs="?", default="sqlite", choices=["sqlite", "postgres", "mysql"])
    ap.add_argument("--prefix", type=Path, help="installation folder only, never a data directory")
    args = ap.parse_args()
    if args.engine == "sqlite":
        local()
    else:
        default = "/usr" if args.engine == "mysql" else "/usr/lib/postgresql/16"
        compare(args.engine, args.prefix or Path(default))
    print("PASS", args.engine)


if __name__ == "__main__":
    main()

