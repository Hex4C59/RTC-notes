"""用 Apache Kafka 4.1.2 的发行包创建一次性单节点，只在本机回环上传四条教学记录。"""
import argparse
import base64
import os
from pathlib import Path
import shutil
import socket
import stat
import subprocess
import tempfile
import time
import uuid


def ports():
    # 先同时占两个空闲端口，以免拿到同一编号。若之后被别人占用则启动失败。
    with socket.socket() as one, socket.socket() as two:
        one.bind(("127.0.0.1", 0))
        two.bind(("127.0.0.1", 0))
        return one.getsockname()[1], two.getsockname()[1]


def run(root, base):
    libs = base / "libs"
    if not all((libs / f"{x}-4.1.2.jar").is_file() for x in ("kafka_2.13", "kafka-clients")):
        raise SystemExit("need the unpacked Apache Kafka 2.13-4.1.2 binary distribution")
    if os.getuid() == 0 or stat.S_IMODE(root.stat().st_mode) != 0o700:
        raise SystemExit("run as a regular user with a private Linux temporary directory")
    cfg = root / "lesson.properties"
    # 不使用安装目录里的服务配置，不接收外部服务地址，不修改安装目录。
    env = dict(HOME=str(root), TMPDIR=str(root), PATH=os.environ["PATH"], LC_ALL="C.UTF-8")
    java = ["java", "-XX:ActiveProcessorCount=2", "-XX:-UsePerfData", "-Xmx384m",
            f"-Djava.io.tmpdir={root}", f"-Duser.home={root}",
            "-cp", f"{root}:{libs}/*"]

    def call(argv, limit=45):
        p = subprocess.run(argv, cwd=root, env=env, text=True, stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT, timeout=limit, stdin=subprocess.DEVNULL)
        if p.returncode:
            raise RuntimeError(f"{argv[0]} exited {p.returncode}\n{p.stdout[-2400:]}")
        return p.stdout

    version = call(["javac", "-version"]).strip()
    print(version, "Apache Kafka 4.1.2")
    call(["javac", "-J-XX:-UsePerfData", f"-J-Djava.io.tmpdir={root}", "--release", "17",
          "-encoding", "UTF-8", "-proc:none", "-cp", str(libs / "*"), "-d", str(root),
          str(Path(__file__).resolve().with_name("Offsets.java"))])
    broker, controller = ports()
    # 命令行工具可能把以短横线开头的随机编号当成新参数。
    while True:
        cluster = base64.urlsafe_b64encode(uuid.uuid4().bytes).rstrip(b"=").decode("ascii")
        if not cluster.startswith("-"):
            break
    cfg.write_text(f"""process.roles=broker,controller
node.id=1
controller.quorum.bootstrap.servers=127.0.0.1:{controller}
listeners=PLAINTEXT://127.0.0.1:{broker},CONTROLLER://127.0.0.1:{controller}
advertised.listeners=PLAINTEXT://127.0.0.1:{broker},CONTROLLER://127.0.0.1:{controller}
inter.broker.listener.name=PLAINTEXT
controller.listener.names=CONTROLLER
listener.security.protocol.map=PLAINTEXT:PLAINTEXT,CONTROLLER:PLAINTEXT
log.dirs={root}/data
auto.create.topics.enable=false
offsets.topic.num.partitions=1
offsets.topic.replication.factor=1
transaction.state.log.replication.factor=1
transaction.state.log.min.isr=1
num.partitions=1
group.initial.rebalance.delay.ms=0
""", encoding="utf-8")
    call(java + ["kafka.tools.StorageTool", "format", "--standalone", "-t", cluster, "-c", str(cfg)])
    log = root / "broker.log"
    with log.open("wb") as f:
        p = subprocess.Popen(java + ["kafka.Kafka", str(cfg)], env=env, cwd=root,
                             stdin=subprocess.DEVNULL, stdout=f, stderr=subprocess.STDOUT)
        try:
            deadline = time.monotonic() + 40
            while p.poll() is None and time.monotonic() < deadline:
                try:
                    with socket.create_connection(("127.0.0.1", broker), timeout=0.5):
                        break
                except OSError:
                    time.sleep(0.1)
            else:
                raise RuntimeError("private broker did not start")
            for phase in ("pause", "resume"):
                # 客户端先核对本次新集群的标识，随后才允许创建主题或写入。
                output = call(java + ["Offsets", str(broker), cluster, phase], limit=120)
                lines = [s for s in output.splitlines() if s.startswith(phase + " ")]
                if len(lines) != 3:
                    raise RuntimeError(output[-1600:])
                print(*lines, sep="\n")
        except Exception:
            print(log.read_text(errors="replace")[-1800:])
            raise
        finally:
            # 只等待和停止本次 Popen 持有的进程。
            if p.poll() is None:
                p.terminate()
                try:
                    p.wait(timeout=25)
                except subprocess.TimeoutExpired:
                    p.kill()
                    p.wait(timeout=5)
    print("PASS loopback only")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kafka", type=Path, required=True, help="Kafka 4.1.2 解压根目录")
    args = parser.parse_args()
    if os.name != "posix" or not shutil.which("java") or not shutil.which("javac"):
        raise SystemExit("use Linux with a JDK (tested with JDK 17)")
    with tempfile.TemporaryDirectory(prefix="rtc-offsets-") as tmp:
        run(Path(tmp).resolve(), args.kafka.resolve())
