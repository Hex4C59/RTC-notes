"""Linux, Python 3.12。单线程程序只派生一个子进程。5 字节代替一张图。

两根单向管道只传“该读哪张”和“刚读完哪张”。像素始终放在同一片内存。
"""
import argparse
import mmap
import os
import select
import sys

FRAMES = (b"\0----", b"\1AAAA", b"\2BBBB")


def read_one(fd):
    # 全程只有一个读取者。另一端提前退出时 read 返回空字节串。
    readers, _, _ = select.select([fd], [], [], 5)
    if not readers:
        raise TimeoutError("control message missing")
    return os.read(fd, 1)


def send_one(fd, number):
    if os.write(fd, bytes([number])) != 1:
        raise OSError("short control write")


def consumer(slot, commands, reports, leave):
    while True:
        wanted = read_one(commands)
        if not wanted or leave:
            return
        # 只在收到读取许可后查看这五个字节。切片在本实验里会复制一份用于检查。
        snapshot = slot[:]
        version = snapshot[0]
        if version >= len(FRAMES) or snapshot != FRAMES[version]:
            raise ValueError("version and pixels disagree")
        # 读完以后再报告实际版本，之后才允许正常的生产者覆盖。
        send_one(reports, version)


def producer(slot, commands, reports, overwrite):
    for expected in (1, 2):
        slot[:] = FRAMES[expected]
        if overwrite:
            # 故意把第二张提前写进同一格，再按第一张的编号通知。
            # 先写后通知使错帧可重复出现，没有借助两个进程争抢写入时机。
            slot[:] = FRAMES[2]
        send_one(commands, expected)
        actual = read_one(reports)
        if not actual:
            print("reader left without a receipt")
            return 1
        print(f"requested={expected} observed={actual[0]}")
        if actual[0] != expected:
            print("wrong frame")
            return 1
    return 0


def run(args):
    kind = mmap.MAP_PRIVATE if args.private else mmap.MAP_SHARED
    with mmap.mmap(-1, len(FRAMES[0]), flags=kind,
                   prot=mmap.PROT_READ | mmap.PROT_WRITE) as slot:
        slot[:] = FRAMES[0]
        cmd_r, cmd_w = os.pipe()
        ack_r, ack_w = os.pipe()
        pid = os.fork()
        if pid == 0:
            os.close(cmd_w)
            os.close(ack_r)
            code = 0
            try:
                consumer(slot, cmd_r, ack_w, args.depart)
            except Exception as exc:
                print("child:", exc, file=sys.stderr, flush=True)
                code = 2
            finally:
                os.close(cmd_r)
                os.close(ack_w)
                slot.close()
            # 子进程只负责自己的资源，避免重复运行父进程的退出代码。
            os._exit(code)
        os.close(cmd_r)
        os.close(ack_w)
        try:
            status = producer(slot, cmd_w, ack_r, args.overwrite)
        finally:
            os.close(cmd_w)  # 让仍在等下一张的子进程读到结束
            os.close(ack_r)
            _, child_status = os.waitpid(pid, 0)
        if os.waitstatus_to_exitcode(child_status) != 0:
            raise RuntimeError("reader failed")
        return status


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    cases = parser.add_mutually_exclusive_group()
    cases.add_argument("--private", action="store_true")
    cases.add_argument("--overwrite", action="store_true")
    cases.add_argument("--depart", action="store_true")
    raise SystemExit(run(parser.parse_args()))
