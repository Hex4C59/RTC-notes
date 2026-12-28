"""Check one generated lesson report, the actual audio and CSV actions. Python 3.9+."""
import csv
import hashlib
import json
import sys
import wave
from pathlib import Path


def require(ok, why):
    if not ok:
        raise ValueError(why)


def check(root):
    data = json.loads((root / "report.json").read_text(encoding="utf-8"))
    index = data["loss_index"]
    span, late = data.get("span",1), data.get("late",0)
    require(span in (1,3) and late in (0,1), "scenario")
    require(0 <= index <= 99 - span and data["frames"] == 100, "require 100 frames and a following packet")
    require(data["sample_rate_hz"] == 16000 and data["channels"] == 1, "format")
    require(data["frame_samples"] == 320 and data["decoded_samples"] == [32000]*3, "duration")
    require(data["bitrate_bit_s"] == data["encoder_settings"]["target_bitrate_bit_s"], "bitrate")
    with (root / "frames.csv").open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    by = {(row["path"], int(row["index"])): row for row in rows}
    require(len(rows) == len(by) == 500, "duplicate or missing rows")
    for setting in ("off", "on"):
        total = 0
        for n in range(100):
            item = by["encode_fec_" + setting, n]
            require(int(item["encoded_bytes"]) > 0 and item["has_lbrr"] in ("0", "1"), f"encode {n}")
            require(int(item["samples_per_channel"]) == 320, f"duration {n}")
            total += int(item["encoded_bytes"])
        require(total == data[f"fec_{setting}_bytes"], f"wrong byte count {setting}")
    source = "encode_fec_" + data["decode_source"]
    present = int(by[source, index+span]["has_lbrr"])
    require(present == data["next_packet_has_lbrr"], "wrong look-ahead packet")
    method = "fec_from_next" if present else "fec_request_plc_fallback"
    if late:
        method = "plc"
    for branch in ("normal", "plc", "fec_request"):
        for n in range(100):
            row = by["decode_" + branch, n]
            packet, approach = n, "normal"
            if branch != "normal" and n in range(index, index+span):
                packet, approach = -1, "plc"
                if branch == "fec_request" and not late and n == index+span-1:
                    packet, approach = n + 1, method
            check_at = f"{branch} at {n}: expected {approach}, input packet {packet}"
            require(int(row["samples_per_channel"]) == 320, check_at)
            require((int(row["input_packet_index"]), row["method"]) == (packet, approach), check_at)
            for field in ("encoded_bytes", "has_lbrr"):
                require(row[field] == ("0" if packet < 0 else by[source, packet][field]), check_at)
    samples = {}
    for name in ("input", "normal", "plc", "fec_request"):
        body = (root / (name + ".s16le")).read_bytes()
        require(data["outputs"][name]["bytes"] == len(body) == 64000, name + " length")
        require(hashlib.sha256(body).hexdigest() == data["outputs"][name]["sha256"], name + " digest")
        with wave.open(str(root / (name + ".wav")), "rb") as wav:
            require((wav.getnchannels(), wav.getsampwidth(), wav.getframerate(),
                     wav.getnframes()) == (1, 2, 16000, 32000), name + " WAV metadata")
            require(wav.readframes(32000) == body, name + " WAV data")
        samples[name] = body
    start = index * 640
    for key in ("plc", "fec_request"):
        require(samples[key][:start] == samples["normal"][:start], "difference before simulated loss")
    if not present or late:
        require(samples["fec_request"] == samples["plc"], "unexpected difference from PLC path for this fixture")
    print(f"OK 500 rows, 4 PCM/WAV pairs, missing={index} count={span} next={index+span} LBRR={present} method={method}")
    print("Same PCM as PLC:", samples["plc"] == samples["fec_request"])


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: python check.py OUTPUT_DIRECTORY")
    try:
        check(Path(sys.argv[1]))
    except (OSError, KeyError, ValueError, wave.Error, EOFError, TypeError) as exc:
        raise SystemExit(f"FAIL: {exc}")
