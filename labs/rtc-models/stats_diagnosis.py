"""合成记录：对象重建、窗口增量和 nearest-rank 百分位。"""
import json
import math

def rate_kbps(previous, current):
    if previous is None or previous['id'] != current['id']:
        return None, 'new baseline'
    dt = current['time_ms'] - previous['time_ms']
    db = current['bytes'] - previous['bytes']
    if dt <= 0 or db < 0:
        return None, 'reset or invalid interval'
    return db * 8 / dt, 'valid'

def percentile(values, p):
    if not values or not 0 < p <= 1:
        raise ValueError('nonempty values and 0 < p <= 1 required')
    ordered = sorted(values)
    return ordered[math.ceil(p*len(ordered))-1]

if __name__ == '__main__':
    samples = [dict(id='video-1', time_ms=0, bytes=1000),
               dict(id='video-1', time_ms=1000, bytes=5000),
               dict(id='video-2', time_ms=2000, bytes=100),
               dict(id='video-2', time_ms=3000, bytes=4100)]
    rows, previous = [], None
    for current in samples:
        rate, reason = rate_kbps(previous, current)
        rows.append(dict(sample=current, rate_kbps=rate, reason=reason))
        previous = current
    delay = [10,11,12,13,14,15,16,17,18,200]
    print(json.dumps(dict(windows=rows, latency_ms=dict(n=len(delay), mean=sum(delay)/len(delay),
                           p50=percentile(delay, .5), p95=percentile(delay, .95)),
                          evidence=dict(connected=True, received_bytes_increase=True,
                                        decoded_frames_increase=False,
                                        next_check='assembly, decoder dependencies and errors; then presentation')), indent=2))
