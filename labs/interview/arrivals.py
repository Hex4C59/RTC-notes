"""One simulated server, no sockets. Each arrival in [0, 1000) finishes even if it runs late."""
from argparse import ArgumentParser
from dataclasses import dataclass


@dataclass(frozen=True)
class Request:
    arrival: int
    start: int
    done: int

    @property
    def latency(self):
        return self.done - self.arrival


def nearest(values, rank):
    """Nearest-rank rule with positions starting at 1. This is not interpolation."""
    if not values or not 1 <= rank <= 100:
        raise ValueError("need observations and a rank in 1..100")
    return sorted(values)[(len(values) * rank + 99) // 100 - 1]


def serve(mode, pause):
    # Pause starts just as a request becomes eligible. Every job costs 5 ms.
    # Both schedules normally submit at 0, 10, 20, ...; only 'closed' waits for replies.
    if mode not in ("open", "closed") or pause < 0:
        raise ValueError("invalid scenario")
    arrival = free = 0
    rows = []
    while arrival < 1000:
        start = max(free, arrival)
        if 100 <= start < 100 + pause:
            start = 100 + pause
        free = start + 5
        rows.append(Request(arrival, start, free))
        arrival = arrival + 10 if mode == "open" else free + 5
    return rows


def metrics(rows):
    durations = [r.latency for r in rows]
    return (len(rows), sum(ms > 50 for ms in durations), nearest(durations, 95),
            max(durations), rows[-1].done)


def check(actual, expected, case):
    if actual != expected:
        raise AssertionError(f"{case}: got {actual}, expected {expected}")


def tests():
    check(metrics(serve("open", 0)), (100, 0, 5, 5, 995), "healthy")
    check(serve("closed", 0), serve("open", 0), "same schedule when healthy")
    check(metrics(serve("open", 200)), (100, 31, 180, 205, 995), "fixed arrivals")
    check(metrics(serve("closed", 200)), (80, 1, 5, 205, 995), "one outstanding")
    check(metrics(serve("open", 1000)), (100, 90, 980, 1005, 1550), "do not censor at t=1000")
    check(nearest([45] * 94 + [1185] * 4, 95), 45, "successful starts only")
    check(nearest([45] * 94 + [1185] * 6, 95), 1185, "more slow starts")
    check(nearest([7], 95), 7, "one observation")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--pause", type=int, default=200, help="stall in milliseconds, starts at 100")
    parser.add_argument("--trace", action="store_true")
    parser.add_argument("--wrong-clock", action="store_true",
                        help="demonstrate accidentally resetting the timer when service begins")
    args = parser.parse_args()
    if not 0 <= args.pause <= 10000:
        parser.error("--pause must be 0..10000")
    tests()
    print("mode scheduled_if_healthy sent over_50ms p95_ms max_ms last_done_ms")
    for mode in ["open", "closed"]:
        rows = serve(mode, args.pause)
        print(mode, 100, *metrics(rows))
        if args.trace:
            print("arrival start done latency (ms)")
            for row in rows[8:14]:
                print(row.arrival, row.start, row.done, row.latency)
        if args.wrong_clock:
            for row in rows:
                check(row.done - row.start, row.latency, f"timer starts too late at arrival={row.arrival}")
    print("PASS deterministic schedule and nearest-rank examples")
