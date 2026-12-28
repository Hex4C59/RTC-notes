"""Deterministic teaching model: fixed playout deadlines, not NetEQ or audio PLC."""
import argparse
import json

PACKETS = [
    {"seq": 100, "media_ms": 0, "arrival_ms": 0},
    {"seq": 101, "media_ms": 20, "arrival_ms": 75},
    {"seq": 102, "media_ms": 40, "arrival_ms": 50},
    {"seq": 103, "media_ms": 60, "arrival_ms": None},
    {"seq": 104, "media_ms": 80, "arrival_ms": 90},
    {"seq": 105, "media_ms": 100, "arrival_ms": 175},
    {"seq": 106, "media_ms": 120, "arrival_ms": 130},
    {"seq": 107, "media_ms": 140, "arrival_ms": 145},
]


def simulate(wait_ms, decode_ms):
    rows = []
    for packet in PACKETS:
        arrival = packet["arrival_ms"]
        deadline = wait_ms + packet["media_ms"]
        ready = None if arrival is None else arrival + decode_ms
        normal = ready is not None and ready <= deadline
        rows.append(dict(packet, deadline_ms=deadline, ready_ms=ready,
                         output="normal" if normal else "PLC_placeholder",
                         reason="on_time" if normal else "not_received_in_input" if arrival is None else "late_after_preparation",
                         ready_to_play_wait_ms=deadline-ready if normal else None,
                         arrived_future_sequences=[p["seq"] for p in PACKETS if p["media_ms"] > packet["media_ms"] and p["arrival_ms"] is not None and p["arrival_ms"] <= deadline]))
    # Each sequence number is used once. A duplicate 102 arriving at 55 ms
    # would be rejected without advancing the media clock a second time.
    return {"initial_wait_ms": wait_ms, "decode_prepare_ms": decode_ms,
            "normal_intervals": sum(r["output"] == "normal" for r in rows),
            "placeholder_intervals": sum(r["output"] != "normal" for r in rows),
            "output_media_ms": 160, "rows": rows}


def recovery(wait_ms, network_roundtrip_ms):
    # Separate scenario: original 101 is absent, 102 arrives at 50 ms.
    # One request at gap detection; no actual NACK/RTX packets are sent.
    detection, sender_prepare, receiver_prepare = 50, 5, 5
    ready = detection + network_roundtrip_ms + sender_prepare + receiver_prepare
    deadline = wait_ms + 20
    return {"missing_seq": 101, "detection_ms": detection, "initial_wait_ms": wait_ms,
            "deadline_ms": deadline, "network_roundtrip_ms": network_roundtrip_ms,
            "sender_prepare_ms": sender_prepare, "receiver_prepare_ms": receiver_prepare,
            "repaired_ready_ms": ready, "request_count": 1,
            "used_for_playout": ready <= deadline,
            "output": "repaired" if ready <= deadline else "PLC_placeholder"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--wait-ms", type=int, help="show one fixed initial wait; default: 20,60,100")
    ap.add_argument("--decode-ms", type=int, default=5)
    args = ap.parse_args()
    if args.decode_ms < 0 or (args.wait_ms is not None and args.wait_ms < 0):
        ap.error("wait and preparation times must be nonnegative")
    waits = [args.wait_ms] if args.wait_ms is not None else [20, 60, 100]
    result = {"scope": "offline fixed-wait timing model; PLC is only a label; no NetEQ, codec, network or device",
              "clock": "all values in one teaching time axis, milliseconds; first packet arrives at 0",
              "results": [simulate(w, args.decode_ms) for w in waits],
              "recovery_scenarios": [recovery(60, 20), recovery(60, 80), recovery(100, 40)],
              "duplicate_example": {"seq": 102, "arrival_ms": 55, "action": "discard_duplicate", "extra_output_intervals": 0}}
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
