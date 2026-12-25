#!/usr/bin/env python3
"""Does the game feel smooth to the person who plays it? Any engine, no packages.

python pace.py frames.csv [--fps 60] [--skip 60]

Let the game write one line per drawn frame, no header:   <seconds on a real clock>,<seconds the game moved on>
Record it while somebody PLAYS: in the real window, with sound, from the menu on, on the power setting they use.
A test with a fixed time step (for example Unreal's -benchmark -fps=60) moves on by the same amount every frame. It can measure
how much work a frame is, but it can never show choppiness. This script notices that and refuses.
Exit code 1 when it isn't smooth, 2 when the recording can't answer the question."""
import argparse, csv, math, sys


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('file'); p.add_argument('--fps', type=float, default=60); p.add_argument('--skip', type=int, default=60, help='frames to ignore at the start'); a = p.parse_args(); rows = []
    try:
        with open(a.file, encoding='utf-8', newline='') as f:
            for r in csv.reader(f):
                try: rows.append((float(r[0]), float(r[1])))
                except (ValueError, IndexError): pass
    except OSError as e: print(f'cannot read the recording: {e}'); return 2
    rows = [r for r in rows[a.skip:] if math.isfinite(r[0]) and math.isfinite(r[1])]
    if len(rows) < 120: print(f'NOTHING MEASURED: {len(rows)} frames after the first {a.skip}. Record at least a minute'); return 2
    real = [b[0] - c[0] for b, c in zip(rows[1:], rows)]; game = [r[1] for r in rows[1:]]
    if min(real) < 0: print('the real clock runs backwards, so the first column is not a clock'); return 2
    spread = lambda v: (max(v) - min(v)) / (sum(v) / len(v) or 1)
    if spread(game) < .001 and spread(real) > .05: print(f'FIXED CLOCK: the game always moved on by {game[0] * 1000:.2f} ms, while real frames took {min(real) * 1000:.1f} to {max(real) * 1000:.1f} ms.\nThis recording cannot show choppiness. Record a run with the free clock.'); return 2
    want = 1 / a.fps; order = sorted(real); at = lambda q: order[min(len(order) - 1, int(len(order) * q))]; mean = sum(real) / len(real); long_ = [x for x in real if x > max(2 * mean, .033)]; uneven = sum(abs(b - c) > .5 * mean for b, c in zip(real[1:], real)); minutes = sum(real) / 60
    checks = [(at(.95) <= want * 1.1, f'95% of the frames take under {at(.95) * 1000:.1f} ms, limit {want * 1100:.1f}'), (len(long_) / minutes <= 4, f'{len(long_) / minutes:.1f} hitches a minute, worst {order[-1] * 1000:.0f} ms, limit 4'), (uneven / len(real) <= .05, f'{100 * uneven / len(real):.0f}% of the frames are much longer or shorter than the one before, limit 5%')]
    print(f'{len(real)} frames in {minutes:.1f} minutes, {1 / mean:.0f} a second on average')
    for ok, text in checks: print('ok  ' if ok else 'FIX ', text)
    return not all(ok for ok, _ in checks)


if __name__ == '__main__': sys.exit(main())
