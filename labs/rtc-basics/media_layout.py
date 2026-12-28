"""Concrete teaching arrays, stride copying, block assembly and optional FFmpeg resampling."""
import argparse
import hashlib
import json
import math
import shutil
import struct
import subprocess
import tempfile
import wave
from pathlib import Path


def layout_report():
    left, right = [1000, 2000, 3000, 4000], [-1000, -2000, -3000, -4000]
    interleaved = [v for pair in zip(left, right) for v in pair]
    raw = struct.pack("<8h", *interleaved)
    stride, width, height = 8, 2, 2
    image = bytes([10, 20, 30, 40, 50, 60, 238, 238, 70, 80, 90, 100, 110, 120, 238, 238])
    packed = b"".join(image[y*stride:y*stride+width*3] for y in range(height))
    samples = list(range(960))
    pending, output = [], []
    for block in [samples[:300], samples[300:480], samples[480:]]:
        pending.extend(block)
        while len(pending) >= 960:
            output.append(pending[:960])
            del pending[:960]
    assert output == [samples] and not pending
    y, u, v = [16, 32, 48, 64, 80, 96, 112, 128], [90, 110], [130, 150]
    i420 = y + u + v
    nv12 = y + [value for pair in zip(u, v) for value in pair]
    return {"scope": "explicit arrays and synchronous copies; no devices, GPU or codec",
            "pcm": {"format": "s16le stereo", "left": left, "right": right, "interleaved": interleaved,
                    "bytes_hex": raw.hex(), "sample_bytes": 2,
                    "left_byte_offsets": [0, 4, 8, 12], "right_byte_offsets": [2, 6, 10, 14],
                    "wrong_first_half_as_left": interleaved[:4],
                    "first_sample_correct_little_endian": struct.unpack("<h", raw[:2])[0],
                    "first_sample_wrong_big_endian": struct.unpack(">h", raw[:2])[0]},
            "rgb_stride": {"width": width, "height": height, "pixel_bytes": 3, "stride_bytes": stride,
                           "source_bytes": list(image), "valid_row_bytes": 6, "packed_bytes": list(packed),
                           "wrong_contiguous_12_bytes": list(image[:12]),
                           "teaching_base_address": "0x1000", "pixel_1_1_address": "0x100b"},
            "yuv420": {"width": 4, "height": 2, "alignment": "tightly packed 8-bit", "i420": i420, "nv12": nv12,
                       "pixel_3_1_YUV": [y[7], u[1], v[1]], "i420_U_byte_offset": 9,
                       "i420_V_byte_offset": 11, "nv12_UV_pair_byte_offset": 10},
            "blocks": {"rate_hz": 48000, "input_block_samples": [300, 180, 480], "encoded_frame_samples": 960,
                       "output_frames": len(output), "remaining_samples": len(pending), "output_duration_ms": 20,
                       "first_sample_index": output[0][0], "last_sample_index": output[0][-1]},
            "mix_example": {"integer_inputs": [30000, 10000], "sum": 40000, "chosen_hard_clip_output": 32767,
                            "float_inputs": [0.7, 0.6], "gain_each": 0.5, "output": 0.65}}


def amplitude(samples, frequency, rate):
    start, stop = 200, len(samples)-200
    data = samples[start:stop]
    sine = sum(v * math.sin(2*math.pi*frequency*(start+i)/rate) for i,v in enumerate(data))
    cosine = sum(v * math.cos(2*math.pi*frequency*(start+i)/rate) for i,v in enumerate(data))
    return 2 * math.hypot(sine, cosine) / len(data)


def wav(path, samples, rate):
    with wave.open(str(path), "wb") as out:
        out.setnchannels(1); out.setsampwidth(2); out.setframerate(rate)
        out.writeframes(struct.pack("<"+"h"*len(samples), *samples))


def resample_report(output):
    if not shutil.which("ffmpeg"):
        raise RuntimeError("ffmpeg is required for --resample")
    out = output.resolve() if output else Path(tempfile.mkdtemp(prefix="rtc-layout-resample-"))
    if output: out.mkdir(parents=True, exist_ok=False)
    source = [round(8000*math.sin(2*math.pi*1000*i/48000)+4000*math.sin(2*math.pi*12000*i/48000)) for i in range(48000)]
    raw = struct.pack("<48000h", *source)
    (out/"source.s16le").write_bytes(raw)
    command = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin", "-n", "-f", "s16le", "-ar", "48000", "-ac", "1",
               "-i", str(out/"source.s16le"), "-af", "aresample=16000", "-ar", "16000", "-f", "s16le", str(out/"resampled.s16le")]
    subprocess.run(command, check=True)
    data = (out/"resampled.s16le").read_bytes()
    if len(data)%2: raise RuntimeError("odd output byte count")
    converted = list(struct.unpack("<"+"h"*(len(data)//2), data))
    naive = source[::3]
    wav(out/"source.wav", source, 48000)
    wav(out/"wrong_label.wav", source, 16000)
    wav(out/"naive_decimation.wav", naive, 16000)
    wav(out/"resampled.wav", converted, 16000)
    version = subprocess.check_output(["ffmpeg", "-version"],text=True).splitlines()[0]
    report = {"scope": "one second synthetic tones; FFmpeg software resampling; no physical output or speech quality",
              "version": version, "source_samples": len(source), "source_rate_hz": 48000,
              "converted_samples": len(converted), "converted_rate_hz": 16000,
              "converted_duration_s": len(converted)/16000, "wrong_label_duration_s": len(source)/16000,
              "naive_4k_amplitude": amplitude(naive, 4000, 16000),
              "converted_4k_amplitude": amplitude(converted, 4000, 16000),
              "converted_1k_amplitude": amplitude(converted, 1000, 16000),
              "source_sha256": hashlib.sha256(raw).hexdigest(), "command": command}
    (out/"report.json").write_text(json.dumps(report,indent=2)+"\n")
    return {"output_directory": str(out), "report": report}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--resample", action="store_true")
    ap.add_argument("--output", type=Path)
    args = ap.parse_args()
    if args.output and not args.resample: ap.error("--output is only used with --resample")
    report = layout_report()
    if args.resample: report["resampling"] = resample_report(args.output)
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
