"""Single-threaded loopback. The reader's buffer, not TCP, sets the first limit."""
import socket
from inspect_bytes import split

LOCAL = ("127.0.0.1", 0)


def tcp():
    with socket.socket() as listener, socket.socket() as sender:
        listener.settimeout(3)
        sender.settimeout(3)
        listener.bind(LOCAL)
        listener.listen(1)
        sender.connect(listener.getsockname())
        receiver, _ = listener.accept()
        with receiver:
            receiver.settimeout(3)
            sender.sendall(b"\x00\x03abc")
            sender.sendall(b"\x00\x02de")
            sender.shutdown(socket.SHUT_WR)
            pending = b""
            messages = []
            while True:
                data = receiver.recv(2)
                if not data:
                    break
                print("tcp read", data.hex())
                pending += data
                while True:
                    part, pending = split(pending)
                    if part is None:
                        break
                    messages.append(part)
            if pending or messages != [b"abc", b"de"]:
                raise RuntimeError("bad stream or partial final message")
            print("TCP", messages)


def udp():
    with socket.socket(type=socket.SOCK_DGRAM) as receiver, \
            socket.socket(type=socket.SOCK_DGRAM) as sender:
        receiver.settimeout(3)
        sender.settimeout(3)
        receiver.bind(LOCAL)
        sender.bind(LOCAL)
        for msg in (b"abc", b"de"):
            sender.sendto(msg, receiver.getsockname())
            part, address = receiver.recvfrom(128)
            if part != msg or address != sender.getsockname():
                raise RuntimeError("unexpected datagram")
            print("UDP", part)


if __name__ == "__main__":
    tcp()
    udp()
