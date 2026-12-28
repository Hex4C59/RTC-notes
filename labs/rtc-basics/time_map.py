"""Exact media positions, submission deadlines and a simulated audio device. Python 3.9+."""
import argparse
from fractions import Fraction


def difference(current, base, same_stream=True):
    """Only for one known continuous interval shorter than half a 32-bit cycle."""
    if not same_stream:
        raise ValueError("new source, need another reference")
    if not (0 <= current < 2**32 and 0 <= base < 2**32):
        raise ValueError("outside 32-bit field")
    delta = (current - base) % 2**32
    if delta == 2**31:
        raise ValueError("ambiguous half cycle")
    return delta - 2**32 if delta > 2**31 else delta


def event_ms(sr_ms, anchor, event, hz):
    return sr_ms + Fraction(1000 * difference(event, anchor), hz)


def finish(plan_ms, ready_ms, cost_ms):
    latest = plan_ms - cost_ms
    return latest, max(ready_ms, latest) + cost_ms


def pair(audio_shift=0, video_wait=0, delay=120):
    # All values below are milliseconds except timestamps and rates.
    audio = event_ms(10000, 480000, 484800 + audio_shift * 48, 48000)
    video = event_ms(10040, 900000, 905400, 90000)
    audio_due, a = finish(50000 + audio - 10000 + delay, 50185 + audio_shift, 10)
    video_due, v = finish(50000 + video - 10000 + delay, 50210 + video_wait, 5)
    return audio, video, audio_due, video_due, a, v, v - a


def drift(ppm, seconds, learn=False):
    """One real second per step. Continuous sound, no packet jitter. No sample values."""
    stock = 5760  # source positions at 48 kHz
    requested, consumed, missing = 0, 0, 0
    block_start = 0
    denominator = 480000  # nominal device demand in 10 seconds
    carry = 0
    for second in range(1, seconds + 1):
        # Cumulative integer requests avoid truncating the fractional part every second.
        target = (48000 * second * (1000000 + ppm)) // 1000000
        due = target - requested
        requested = target
        # Convert output demand to a count of source samples; no waveform is generated.
        need, carry = divmod(due * 480000 + carry, denominator)
        stock += 48000
        given = min(need, stock)
        consumed += given
        stock -= given
        missing += need - given
        if second % 10 == 0 and learn:
            measured = requested - block_start
            carry = carry * measured // denominator
            denominator = measured
            block_start = requested
        if second in (1, 10, 11, 60, 300, 600, 1200, seconds):
            yield (second, requested, consumed, stock, missing, denominator)


def show(opts):
    values = pair(opts.audio_shift, opts.video_wait, opts.delay)
    print("eventA eventV deadlineA deadlineV sound picture V_minus_A (ms)")
    print(*values)
    print("Opus wrap +20 ms:", difference(664, 4294967000), "ticks")
    print("s requests_total source_read_total remaining missing_total demand_per_10s_next")
    for row in drift(opts.ppm, opts.seconds, opts.learn):
        print(*row)


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--ppm", type=int, default=100, help="receiver rate error")
    cli.add_argument("--seconds", type=int, default=600, help="simulated seconds")
    cli.add_argument("--learn", action="store_true", help="adjust ratio every ten seconds")
    cli.add_argument("--audio-shift", type=int, default=0, help="shift sound later (ms)")
    cli.add_argument("--video-wait", type=int, default=0, help="extra wait before video is ready (ms)")
    cli.add_argument("--delay", type=int, default=120, help="common playout offset (ms)")
    args = cli.parse_args()
    if not (-1000 <= args.ppm <= 1000 and 1 <= args.seconds <= 86400):
        cli.error("try ppm in [-1000,1000] and seconds in [1,86400]")
    if not all(0 <= x <= 10000 for x in (args.audio_shift, args.video_wait, args.delay)):
        cli.error("all durations must be between 0 and 10000 ms")
    show(args)
