"""A deterministic lesson. All times share one simulated clock. No audio or network."""
import argparse
from dataclasses import dataclass


@dataclass(frozen=True)
class Grant:
    room: int
    session: int
    member: str
    turn: int  # unique speaking turn within this session

    def label(self):
        return f"R{self.room}/L{self.session}/{self.member}/M{self.turn}"


class Gate:
    def __init__(self, active):
        self.active = active

    def revoke(self, target, unsafe=False):
        # This toy model forbids reuse of a grant, and has only one speaker.
        if self.active is None:
            return "already_closed"
        if target == self.active or (unsafe and target.member == self.active.member):
            self.active = None
            return "closed"
        return "stale"


def simulate(case, close_ms=None, traces=True):
    old, new = Grant(7, 5, "guest", 1), Grant(7, 5, "guest", 2)
    gate = Gate(old)
    log, accepted, playout = [], [], []
    cutoff = (200 if case == "late" else 112) if close_ms is None else close_ms
    if not 111 <= cutoff <= 210:
        raise ValueError("close_ms must be in 111..210")
    lost = case == "lost"
    unsafe = case == "wrong"

    def event(t, line):
        log.append((t, line))

    def packet(t, grant, number):
        admitted = gate.active == grant
        event(t, f"gate {grant.label()} P{number} " + ("forward" if admitted else "deny"))
        if admitted:
            accepted.append(number)
            # Every forwarded packet arrives after 6 ms. The receiver schedules it
            # 100 ms after the decision. No claim about physical speaker output.
            event(t + 6, f"receiver P{number} queued")
            playout.append((number, t + 100))
            event(t + 100, f"receiver P{number} scheduled_playout")

    event(0, f"grant {old.label()} watch=on")
    packet(90, old, 1)
    event(100, f"guest request D1 down {old.label()}")
    event(110, "room D1 pending, button disabled")
    # P2 is a probe from the old publishing path. Decide the tie in favor of revoke.
    if cutoff > 150:
        packet(150, old, 2)
    event(cutoff, f"gate D1 {gate.revoke(old)} {old.label()}")
    event(cutoff + 1, "gate D1 ack " + ("lost" if lost else "delivered"))
    if cutoff <= 150:
        packet(150, old, 2)
    if lost:
        event(220, f"gate D1 retry {gate.revoke(old)}, ack delivered")
    if gate.active is not None:
        raise AssertionError("old grant not closed")
    # The next grant is issued only after confirmation. An old copy of D1 can still arrive.
    gate.active = new
    event(240, f"grant {new.label()} watch=on")
    packet(250, new, 3)
    event(270, f"gate D1 duplicate target={old.label()} result={gate.revoke(old, unsafe)}")
    packet(290, new, 4)
    packet(300, old, 5)
    if traces:
        print(f"\n{case} (simulated milliseconds)")
        for t, line in sorted(log, key=lambda pair: pair[0]):
            print(f"{t:3d} {line}")
    return accepted, playout, gate.active == new


def require(value, message):
    if not value:
        raise AssertionError(message)


def run(name, close_ms):
    cases = ["buffered", "late", "lost", "wrong", "restored"]
    for case in cases if name == "all" else [name]:
        accepted, playout, remains = simulate(case, close_ms)
        late = case == "late" if close_ms is None else close_ms > 150
        expect = [1] + ([2] if late else []) + [3] + ([] if case == "wrong" else [4])
        require(accepted == expect, "unexpected forwarding decision")
        require(remains == (case != "wrong"), "new grant was changed incorrectly")
        require(playout[0] == (1, 190), "the buffered sound should be scheduled at 190")
        require(((2, 250) in playout) == late, "post-request probe should match gate decision")
        print("verified", case, "forwarded", accepted, "new_can_publish", remains)

    # Independent boundary checks. Move exactly one event, leaving all packet times unchanged.
    for t, expected in ((149, [1, 3, 4]), (150, [1, 3, 4]), (151, [1, 2, 3, 4])):
        require(simulate("buffered", t, False)[0] == expected, f"boundary {t}")
    current = Grant(7, 6, "guest", 1)
    other = Gate(current)
    for old in [Grant(7, 5, "guest", 1), Grant(8, 6, "guest", 1), Grant(7, 6, "other", 1)]:
        require(other.revoke(old) == "stale" and other.active == current, "wrong identity")
    print("PASS 149/150/151 and different session, room, member. Model only.")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("case", nargs="?", choices=["all", "buffered", "late", "lost", "wrong", "restored"],
                     default="all")
    cli.add_argument("--close-ms", type=int, choices=range(111, 211), metavar="111..210")
    args = cli.parse_args()
    run(args.case, args.close_ms)
