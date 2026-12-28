"""Linux only. Local temporary files and a Unix stream socket pair, no devices or remote hosts."""
import os
import select
import socket
import tempfile


def offsets():
    with tempfile.TemporaryDirectory() as directory:
        path = os.path.join(directory, "data.bin")
        with open(path, "wb") as f:
            f.write(b"ABCDE")
        with open(path, "rb", buffering=0) as first:
            # dup 共享打开文件的状态。再次 open 同一路径另有读写位置。
            with os.fdopen(os.dup(first.fileno()), "rb", buffering=0) as second:
                with open(path, "rb", buffering=0) as third:
                    return first.read(2), second.read(2), third.read(2), first.read(2)


def readiness(edge):
    sender, receiver = socket.socketpair()
    with sender, receiver, select.epoll() as ep:
        receiver.setblocking(False)
        ep.register(receiver, select.EPOLLIN | (select.EPOLLET if edge else 0))
        # 一次写 6 字节，在第一次事件之后只取 2 个。此期间发送端没有新的写入。
        sender.sendall(b"ABCDEF")
        assert ep.poll(1), "initial notification missing"
        first = receiver.recv(2)
        second_event = bool(ep.poll(0))
        # 即使没有第二次事件，仍然主动读出已有字节，直到非阻塞读返回“稍后再试”。
        rest = bytearray()
        while True:
            try:
                part = receiver.recv(8)
            except BlockingIOError:
                break
            assert part, "unexpected EOF"
            rest.extend(part)
        sender.shutdown(socket.SHUT_WR)
        assert ep.poll(1), "EOF not reported"
        assert receiver.recv(8) == b""
        return first, bytes(rest), second_event


def partial():
    # 只在本进程申请一对流式套接字。把发送缓冲调小，接收端暂不读。
    tx, rx = socket.socketpair()
    with tx, rx:
        tx.setsockopt(socket.SOL_SOCKET, socket.SO_SNDBUF, 4096)
        tx.setblocking(False)
        rx.setblocking(False)
        message = bytes(range(251)) * 4096
        sent = 0
        received = bytearray()
        blocked = False
        short = False
        for _ in range(4096):  # 防止意外无进展时测试一直挂起
            if sent < len(message):
                try:
                    written = tx.send(memoryview(message)[sent:])
                    if written <= 0:
                        raise RuntimeError("send made no progress")
                    short |= written < len(message) - sent
                    sent += written  # 只有实际写成功的字节才推进偏移
                    continue
                except BlockingIOError:
                    blocked = True
            try:
                part = rx.recv(65536)
            except BlockingIOError:
                continue
            if not part:
                raise RuntimeError("early EOF")
            received.extend(part)
            if len(received) == len(message):
                break
        assert short and blocked and bytes(received) == message
        return len(message)


if __name__ == "__main__":
    # 所有断言均打开。不要用 python -O 运行这一练习。
    if not __debug__:
        raise RuntimeError("run without -O")
    parts = offsets()
    assert parts == (b"AB", b"CD", b"AB", b"E")
    print("offset", *(part.decode() for part in parts))
    for use_edge in (False, True):
        start, rest, again = readiness(use_edge)
        assert start + rest == b"ABCDEF"
        assert again == (not use_edge)
        print("ET" if use_edge else "LT", start.decode(), rest.decode(), "event", int(again))
    print("short + would_block + complete", partial())
