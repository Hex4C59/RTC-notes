#!/usr/bin/env python3
"""Two-second flash/tone source: 320x180 YUV420p, 10fps; PCM 48kHz mono s16le."""
import argparse
import json
import math
import struct
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--out', required=True, type=Path, help='new directory')
parser.add_argument('--audio-offset-ms', type=int, choices=[0, 200], default=0)
args = parser.parse_args()
args.out.mkdir(parents=True, exist_ok=False)
w, h = 320, 180
with (args.out/'sample.yuv').open('wb') as out:
    for frame in range(20):
        flash = frame in (5, 15)
        y, u, v = (145, 54, 34) if flash else (16, 128, 128)
        out.write(bytes([y])*(w*h)+bytes([u])*(w*h//4)+bytes([v])*(w*h//4))
with (args.out/'sample.pcm').open('wb') as out:
    for sample in range(96000):
        t = sample/48000
        pulse = any(start+args.audio_offset_ms/1000 <= t < start+args.audio_offset_ms/1000+0.100 for start in (0.5, 1.5))
        value = int(0.25*32767*math.sin(2*math.pi*1000*t)) if pulse else 0
        out.write(struct.pack('<h', value))
manifest = dict(duration_s=2, width=w, height=h, fps=10, pixel_format='yuv420p', color='BT.601 limited',
                audio_sample_rate=48000, audio_channels=1, audio_format='s16le',
                video_onsets_ms=[500, 1500], audio_onsets_ms=[500+args.audio_offset_ms, 1500+args.audio_offset_ms],
                intended_audio_minus_video_ms=args.audio_offset_ms,
                yuv_bytes=(args.out/'sample.yuv').stat().st_size, pcm_bytes=(args.out/'sample.pcm').stat().st_size)
(args.out/'manifest.json').write_text(json.dumps(manifest, indent=2)+'\n')
print(json.dumps(manifest, indent=2))
