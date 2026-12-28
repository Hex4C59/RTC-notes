"""Linux Redis 7.x fixture. No TCP, external connection details or persistent user files."""
import os
from pathlib import Path
import shutil
import stat
import subprocess
import tempfile
import time


def check(actual, expected):
    if actual != expected:
        raise ValueError(f"got {actual!r}, expected {expected!r}")


def example(cmd):
    # 成员不重复。更新某一人的分数后，再次核对排序与成员总数。
    check(cmd("ZADD", "scores", "8", "a", "6", "b", "8", "c"), "3")
    check(cmd("ZRANGE", "scores", "0", "-1", "REV"), "c\na\nb")
    check(cmd("ZADD", "scores", "10", "b"), "0")
    check(cmd("ZRANGE", "scores", "0", "-1", "REV"), "b\nc\na")
    check(cmd("ZCARD", "scores"), "3")
    print("scores: c a b -> b c a, members=3")

    # 普通覆盖写会清掉旧过期时间。KEEPTTL 提供不同的行为。
    check(cmd("SET", "title", "old", "EX", "60"), "OK")
    check(cmd("SET", "title", "new", "KEEPTTL"), "OK")
    left = int(cmd("TTL", "title"))
    if not 0 < left <= 60:
        raise ValueError("expected the original TTL")
    check(cmd("SET", "title", "newer"), "OK")
    check(cmd("TTL", "title"), "-1")
    check(cmd("EXPIRE", "title", "0"), "1")
    check(cmd("TTL", "title"), "-2")
    print("TTL: kept -> no deadline (-1) -> missing (-2)")

    # 把迟到回填的路径固定下来。“old-read”是数据库旧快照的模拟结果。
    old_read = "1"
    check(cmd("SET", "room", "1"), "OK")
    check(cmd("DEL", "room"), "1")
    check(cmd("SET", "room", old_read, "EX", "60"), "OK")
    check(cmd("GET", "room"), "1")
    # 即使值被删，也保留已确认的最低版本。实际部署要管理其寿命和丢失路径。
    check(cmd("SET", "floor", "2"), "OK")
    check(cmd("DEL", "room"), "1")
    guarded = ("local floor = redis.call('get',KEYS[1]); "
               "if not floor or tonumber(ARGV[1]) < tonumber(floor) then return 0 end; "
               "redis.call('set',KEYS[2],ARGV[1],'EX',60); "
               "redis.call('set',KEYS[1],ARGV[1]); return 1")
    # 只用很小的整数版本和单实例。缺少最低版本时拒绝回填。
    check(cmd("EVAL", guarded, "2", "floor", "room", old_read), "0")
    check(cmd("EVAL", guarded, "2", "floor", "room", "2"), "1")
    check(cmd("GET", "room"), "2")
    print("late refill: stale=1, rejected=1, current=2")

    # 主动令旧键失效，确定性地模拟旧持有者回来时另一个人已经获得租约。
    check(cmd("SET", "lease", "owner-A", "NX", "EX", "60"), "OK")
    check(cmd("SET", "lease", "owner-B", "NX", "EX", "60"), "")
    check(cmd("EXPIRE", "lease", "0"), "1")
    check(cmd("SET", "lease", "owner-B", "NX", "EX", "60"), "OK")
    release = ("if redis.call('get',KEYS[1]) == ARGV[1] then "
               "return redis.call('del',KEYS[1]) else return 0 end")
    check(cmd("EVAL", release, "1", "lease", "owner-A"), "0")
    check(cmd("GET", "lease"), "owner-B")
    check(cmd("EVAL", release, "1", "lease", "owner-B"), "1")
    print("lease: delayed release=0, current owner release=1")

    # 仅本实验的一次手工快照。之后再写 2，退出时明确不保存新版本。
    check(cmd("SET", "saved", "1"), "OK")
    check(cmd("SAVE"), "OK")
    check(cmd("SET", "saved", "2"), "OK")
    check(cmd("GET", "saved"), "2")


def encodings(cmd):
    # 显式只取这次测试进程的配置，不拿任何线上实例当样本。
    pairs = cmd("CONFIG", "GET", "zset-max-listpack-*").splitlines()
    config = dict(zip(pairs[::2], pairs[1::2]))
    size = int(config["zset-max-listpack-entries"])
    width = int(config["zset-max-listpack-value"])
    check((size, width), (4, 8))
    print(f"zset lab thresholds: entries={size} value_bytes={width}")

    def report(key, count, encoding):
        check(cmd("ZCARD", key), str(count))
        check(cmd("OBJECT", "ENCODING", key), encoding)
        memory = int(cmd("MEMORY", "USAGE", key))
        if memory <= 0:
            raise ValueError("missing memory measurement")
        print(f"{key}: n={count} encoding={encoding} estimated_bytes={memory}")

    check(cmd("ZADD", "small", "1", "a", "2", "b", "3", "c", "4", "d"), "4")
    report("small", 4, "listpack")
    check(cmd("ZADD", "small", "5", "e"), "1")
    report("small", 5, "skiplist")
    check(cmd("ZRANGE", "small", "0", "1", "REV"), "e\nd")
    check(cmd("ZADD", "wide", "1", "12345678"), "1")
    report("wide", 1, "listpack")
    # 替换为另一个独立的键，仍然只有一个成员。
    check(cmd("ZADD", "wider", "1", "123456789"), "1")
    report("wider", 1, "skiplist")
    check(cmd("UNLINK", "small"), "1")
    check(cmd("EXISTS", "small"), "0")
    print("removed: missing key, no assertion on when bytes are reclaimed")



def main():
    if os.name != "posix" or os.getuid() == 0:
        raise SystemExit("use an ordinary Linux user")
    if not all(shutil.which(x) for x in ("redis-server", "redis-cli")):
        raise SystemExit("need redis-server and redis-cli, version 7.x")
    env = {k: v for k, v in os.environ.items() if not k.startswith("REDIS")}
    with tempfile.TemporaryDirectory(prefix="cache-") as temp:
        work = Path(temp).resolve()
        sock = work / "local.sock"
        if (stat.S_IMODE(work.stat().st_mode) != 0o700 or work.stat().st_uid != os.getuid()
                or len(os.fsencode(sock)) > 98):
            raise SystemExit("use a short, private Linux TMPDIR with mode 0700")

        def cmd(*args):
            result = subprocess.run(["redis-cli", "--raw", "-s", str(sock), *args],
                                    env=env, cwd=work, text=True, capture_output=True,
                                    check=True, timeout=5)
            return result.stdout.rstrip("\r\n")

        for step in (1, 2):
            p = subprocess.Popen(
                ["redis-server", "--port", "0", "--unixsocket", str(sock), "--unixsocketperm",
                 "700", "--save", "", "--appendonly", "no", "--dir", str(work),
                 "--zset-max-listpack-entries", "4", "--zset-max-listpack-value", "8",
                 "--dbfilename", "exercise.rdb", "--daemonize", "no", "--logfile", "lab.log"],
                env=env, cwd=work, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL)
            try:
                for _ in range(150):
                    if p.poll() is not None:
                        raise RuntimeError("temporary Redis server exited")
                    if sock.is_socket():
                        try:
                            if cmd("PING") == "PONG":
                                break
                        except subprocess.CalledProcessError:
                            pass
                    time.sleep(0.03)
                else:
                    raise RuntimeError("socket not ready")
                check(cmd("CONFIG", "GET", "port"), "port\n0")
                version = next(line for line in cmd("INFO", "server").splitlines()
                               if line.startswith("redis_version:"))
                if not version.startswith("redis_version:7."):
                    raise ValueError("this lab targets Redis 7.x")
                if step == 1:
                    print(version)
                    encodings(cmd)
                    example(cmd)
                else:
                    check(cmd("GET", "saved"), "1")
                    print("snapshot: before stop=2, after restart=1")
                cmd("SHUTDOWN", "NOSAVE")
                check(p.wait(timeout=6), 0)
            finally:
                if p.poll() is None:
                    p.terminate()
                    try:
                        p.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        p.kill()
                        p.wait(timeout=5)
    print("PASS Redis tcp=off")


if __name__ == "__main__":
    main()
