"""Build and run the local codec lab. Python 3.9+, cc, pkg-config, libopus."""
import argparse
import hashlib
import os
import sys
import json
import math
import shlex
import shutil
import subprocess
import tempfile
import wave
from pathlib import Path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", type=Path, help="new output directory; defaults to a private temporary directory")
    ap.add_argument("--loss-index", type=int, default=12)
    ap.add_argument("--bitrate", type=int, choices=[16000, 24000], default=24000, help="bit/s")
    ap.add_argument("--decode-source", choices=["on", "off"], default="on",
                    help="decode all three paths using the same FEC-on or FEC-off stream")
    ap.add_argument("--cc", default="gcc" if os.name=="nt" else "cc")
    ap.add_argument("--root", type=Path, help="local Opus install with include/opus and lib/libopus.a")
    ap.add_argument("--sanitize", action="store_true", help="GCC ASan + UBSan for the C driver on Linux")
    ap.add_argument("--span", type=int, choices=[1, 3], default=1, help="consecutive missing inputs")
    ap.add_argument("--late", action="store_true", help="following packet misses the recovery deadline")
    args = ap.parse_args()
    if args.loss_index < 0 or args.loss_index + args.span >= 100:
        ap.error("loss-index + span must leave a following packet (0..99)")
    if not shutil.which(args.cc):
        ap.error("missing C compiler: " + args.cc)
    if args.root:
        prefix = args.root.resolve()
        library = prefix / "lib" / "libopus.a"
        inc = prefix / "include" / "opus"
        if not library.is_file() or not (inc / "opus.h").is_file():
            ap.error("expected lib/libopus.a and include/opus/opus.h under --root")
        flags = ["-I" + str(inc), str(library), "-lm"]
        version = None
    else:
        if not shutil.which("pkg-config"):
            ap.error("missing pkg-config; try --root with an isolated Opus installation")
        version = subprocess.check_output(["pkg-config", "--modversion", "opus"], text=True).strip()
        flags = shlex.split(subprocess.check_output(["pkg-config", "--cflags", "--libs", "opus"], text=True))
    if args.sanitize:
        if not sys.platform.startswith("linux"):
            ap.error("--sanitize uses Linux linker options")
        flags += ["-g", "-fno-pie", "-no-pie", "-fno-omit-frame-pointer",
                  "-fsanitize=address,undefined", "-fno-sanitize-recover=all"]
    out = args.output.resolve() if args.output else Path(tempfile.mkdtemp(prefix="rtc-opus-"))
    if args.output:
        out.mkdir(parents=True, exist_ok=False)
    source = Path(__file__).with_name("opus_roundtrip.c")
    binary = out / ("opus_roundtrip.exe" if os.name=="nt" else "opus_roundtrip")
    build = [args.cc, "-std=c11", "-O1", "-Wall", "-Wextra", "-Werror", str(source), "-o", str(binary)] + flags
    subprocess.run(build, check=True, timeout=180)
    # A synthetic voiced signal, not a recording or a speech quality benchmark.
    pcm = bytearray()
    phase = 0.0
    for i in range(32000):
        t = i / 16000
        phase += 2 * math.pi * (120 + 25 * math.sin(2 * math.pi * 1.3 * t)) / 16000
        envelope = 0.55 + 0.35 * math.sin(2 * math.pi * 2.1 * t) ** 2
        value = round(envelope * (7000 * math.sin(phase) + 2200 * math.sin(2 * phase) + 900 * math.sin(3 * phase)))
        pcm.extend(int(value).to_bytes(2, "little", signed=True))
    (out / "input.s16le").write_bytes(pcm)
    run = [str(binary), "input.s16le", ".", str(args.loss_index), str(args.bitrate), args.decode_source,
           str(args.span), "late" if args.late else "before"]
    result = subprocess.run(run, cwd=out, capture_output=True, text=True, timeout=30)
    if result.returncode:
        raise SystemExit(f"C lab failed ({result.returncode}): {result.stderr}")
    report = json.loads(result.stdout)
    if report["bitrate_bit_s"] != args.bitrate or report["decode_source"] != args.decode_source:
        raise RuntimeError("configuration mismatch")
    report.update({"scope": "local codec; assumed availability relative to a deadline; no network or device",
                   "pkg_config_version": version, "encoder_settings": {"application": "VOIP", "target_bitrate_bit_s": args.bitrate, "complexity": 5, "signal": "VOICE", "max_bandwidth": "WIDEBAND", "dtx": 0, "expected_loss_percent": 20}, "build_command": build, "run_command": run, "run_directory": str(out),
                   "source_sha256": hashlib.sha256(source.read_bytes()).hexdigest(), "outputs": {}})
    for name in ["input", "normal", "plc", "fec_request"]:
        data = (out / (name + ".s16le")).read_bytes()
        if len(data) != 64000:
            raise RuntimeError("unexpected output length: " + name)
        with wave.open(str(out / (name + ".wav")), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(16000)
            w.writeframes(data)
        report["outputs"][name] = {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
    (out / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"output_directory": str(out), "report": report}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
