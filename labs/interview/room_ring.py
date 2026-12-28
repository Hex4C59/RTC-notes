"""用给定的 100 个散列位置比较扩容，不依赖服务、随机数或时钟。"""
from bisect import bisect_left
from collections import Counter


def owner(points, place):
    # 每台节点可拥有多个点。沿编号增加的方向找到第一个不小于房间位置的点。
    if not points or not 0 <= place < 100:
        raise ValueError("need at least one node and a position in 0..99")
    keys = sorted(points)
    return points[keys[bisect_left(keys, place) % len(keys)]]


def table(points):
    return [owner(points, k) for k in range(100)]


def changes(before, after):
    return [k for k, (a, b) in enumerate(zip(before, after, strict=True)) if a != b]


def main():
    old = {20: "A", 60: "B", 90: "C"}
    new = {**old, 40: "D"}
    first, second = table(old), table(new)
    moved = changes(first, second)
    if moved != list(range(21, 41)) or first[91] != "A" or second[40] != "D":
        raise AssertionError("check equality or wrap at the end of the ring")
    if not all(first[k] == "B" and second[k] == "D" for k in moved):
        raise AssertionError("unexpected owners")
    print("ring: moved=20 positions=21..40 from=B to=D")
    a = ["ABC"[i % 3] for i in range(100)]
    b = ["ABCD"[i % 4] for i in range(100)]
    if len(changes(a, b)) != 73:
        raise AssertionError("modulo comparison")
    print("modulo: moved=73")

    # 80 号位置的房间每秒 1000 个请求，其他位置各 1 个。观察扩容后谁还忙。
    rate = Counter()
    for i, name in enumerate(second):
        rate[name] += 1000 if i == 80 else 1
    if rate != {"A": 30, "B": 20, "C": 1029, "D": 20}:
        raise AssertionError(rate)
    print("requests/s:", " ".join(f"{n}={rate[n]}" for n in "ABCD"))

    # 只删掉新增的 D，比较各房间的候选节点如何恢复。未执行真实状态迁移。
    restored = {i: n for i, n in new.items() if n != "D"}
    if table(restored) != first or set(table({7: "only"})) != {"only"}:
        raise AssertionError("single-node or remove check")
    try:
        owner({}, 1)
    except ValueError:
        print("empty: no route")
    else:
        raise AssertionError("an empty set cannot route a room")


if __name__ == "__main__":
    main()
