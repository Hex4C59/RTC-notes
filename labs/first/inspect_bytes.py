"""Use a two-byte length prefix. The example is not a media protocol."""
import struct


def split(data):
    if len(data) < 2:
        return None, data
    size = struct.unpack("!H", data[:2])[0]
    if size > 1024:
        raise ValueError("message exceeds 1024 bytes")
    if len(data) < size + 2:
        return None, data
    return data[2:size + 2], data[size + 2:]


def main():
    print("big", int.from_bytes(b"\x01\x02", "big"))
    print("little", int.from_bytes(b"\x01\x02", "little"))
    text = "麦".encode("utf-8")
    print("bytes", len(text), text.hex())
    data = b""
    for chunk in (b"\x00", b"\x03" + text[:1], text[1:] + b"\x00\x01A"):
        data += chunk
        while True:
            one, data = split(data)
            if one is None:
                print("pending", len(data))
                break
            print("message", one.hex(), "rest", len(data))


if __name__ == "__main__":
    main()
