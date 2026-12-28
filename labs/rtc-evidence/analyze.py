#!/usr/bin/env python3
"""Read the browser's real exported snapshots without inventing a root cause."""
import argparse
import csv
import json
import statistics
import math
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('input', type=Path)
parser.add_argument('--csv', type=Path, help='new CSV file containing valid video windows')
parser.add_argument('--whole-stage', action='store_true',
                    help='exclude windows touching a phase note or playback change')
args = parser.parse_args()
data = json.loads(args.input.read_text(encoding='utf-8-sig'))
if data.get('format') != 'rtc-study-evidence-v1':
    raise SystemExit('Unsupported evidence format')
previous, windows, skipped = {}, [], []
changes = {}
for event in data['events']:
    if event['name'] in ('phase_note', 'player_paused', 'player_resumed'):
        changes.setdefault(event['generation'], []).append(event['tMs'])

def numeric(row, name):
    value = row.get(name)
    return type(value) in (int, float) and math.isfinite(value) and value >= 0

for snapshot in data['snapshots']:
    for row in snapshot['stats']:
        if row['type'] != 'inbound-rtp' or row.get('kind', row.get('mediaType')) != 'video':
            continue
        key = (snapshot['generation'], row['id'])
        prior = previous.get(key)
        when = snapshot['tMs']
        paused = snapshot['player']['paused']
        problem = dict(generation=key[0], stats_id=key[1], end_ms=when)
        if not all(numeric(row, name) for name in ('timestamp','bytesReceived','framesDecoded')):
            skipped.append(dict(**problem, reason='missing_or_invalid_field'))
            previous.pop(key, None)
            continue
        previous[key] = (row, when, paused)
        if not prior:
            continue
        old, start, paused_at_start = prior
        dt = row['timestamp'] - old['timestamp']
        delta_bytes = row['bytesReceived'] - old['bytesReceived']
        delta_frames = row['framesDecoded'] - old['framesDecoded']
        if dt <= 0 or when <= start or delta_bytes < 0 or delta_frames < 0:
            skipped.append(dict(**problem, reason='invalid_interval_or_counter_reset'))
            continue
        mixed = (paused_at_start != paused or
                 any(start <= moment <= when for moment in changes.get(key[0], [])))
        if mixed and args.whole_stage:
            skipped.append(dict(**problem, reason='stage_changed'))
            continue
        windows.append(dict(**problem, start_ms=start, interval_ms=dt,
                            payload_kbit_s=delta_bytes*8/dt, decoded_frames=delta_frames,
                            player_paused=paused, connection=snapshot['connection'],
                            mixed_stage=mixed))
# Match onset detections within the same PC generation. One audio event is used once.
pairs, used = [], set()
audio = [(i, e) for i, e in enumerate(data['events']) if e['name'] == 'av_audio_edge']
for video in [e for e in data['events'] if e['name'] == 'av_video_edge']:
    candidates = [(abs(e['tMs']-video['tMs']), i, e) for i, e in audio if i not in used and e['generation'] == video['generation'] and abs(e['tMs']-video['tMs']) < 450]
    if candidates:
        _, index, edge = min(candidates)
        used.add(index)
        pairs.append(dict(generation=video['generation'], video_ms=video['tMs'], audio_ms=edge['tMs'], audio_minus_video_ms=edge['tMs']-video['tMs']))
result = dict(side=data['side'], omitted=data['omitted'], video_windows=windows, skipped_windows=skipped, av_pairs=pairs,
              av_median_ms=statistics.median(p['audio_minus_video_ms'] for p in pairs) if pairs else None,
              scope='Browser observation callbacks; not physical speaker/screen latency')
if args.csv:
    columns = ['generation', 'stats_id', 'end_ms', 'interval_ms', 'payload_kbit_s', 'decoded_frames', 'player_paused', 'connection', 'start_ms', 'mixed_stage']
    with args.csv.open('x', newline='', encoding='utf-8') as output:
        writer = csv.DictWriter(output, fieldnames=columns)
        writer.writeheader()
        writer.writerows(windows)
print(json.dumps(result, ensure_ascii=False, indent=2))
