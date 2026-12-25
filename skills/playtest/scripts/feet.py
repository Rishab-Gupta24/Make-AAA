"""Do the feet slide? python feet.py feet.csv [--lift 1.5] [--limit 20]
Let the game write one line per frame, no header, lengths in cm, height last:
time, frame seconds, velocity x, velocity y, facing x, facing y, left foot x, y, z, right foot x, y, z      (use the ball of the foot)
A foot counts as planted while it is within --lift cm of its own lowest height. Only steady walking counts.
Exit code 1 when a foot slides faster than --limit per cent of the body, never touches down, or nothing could be measured."""
import argparse
try:
    import numpy as np
except ImportError as e: raise SystemExit(f'This needs the Python package {e.name}. Install it with:  python -m pip install numpy')

p = argparse.ArgumentParser(); p.add_argument('file'); p.add_argument('--lift', type=float, default=1.5); p.add_argument('--limit', type=float, default=20); a = p.parse_args()
d = np.loadtxt(a.file, delimiter=',', ndmin=2); hang = False
if not np.isfinite(d).all(): raise SystemExit('There are broken numbers in this file. Repair the export first')
t, dt, v, face = d[:, 0], d[:, 1], d[:, 2:4], d[:, 4:6]; speed = np.hypot(*v.T)
own = np.stack([(v * face).sum(1), face[:, 0] * v[:, 1] - face[:, 1] * v[:, 0]], 1)          # as the body sees it, so walking in a circle is steady too
n = max(2, round(.25 / np.median(dt))); steady = np.zeros(len(t), bool)
for i in range(n, len(t)): steady[i] = speed[i] > 60 and np.abs(own[i - n:i + 1] - own[i]).max() < .08 * speed[i]
edges = np.flatnonzero(np.diff(np.concatenate([[0], steady.astype(int), [0]]))); runs = [(s, e) for s, e in zip(edges[::2], edges[1::2]) if t[e - 1] - t[s] > .5]; worst = None
for s, e in runs:
    way = np.degrees(np.arctan2(own[s, 1], own[s, 0])); out = []
    for k, name in ((6, 'left'), (9, 'right')):
        f = d[s:e, k:k + 3]; move = np.hypot(*np.diff(f[:, :2], axis=0).T) / dt[s + 1:e]; low = np.percentile(f[:, 2], 3); down = np.maximum(f[1:, 2], f[:-1, 2]) < low + a.lift
        if down.sum() < 3: out.append(f'{name}: never planted'); hang = True; continue
        slide = np.median(move[down]); worst = max(worst or 0, slide / speed[s]); out.append(f'{name}: planted {100 * down.mean():.0f}% of the time, slides {slide:.0f} cm/s')
    print(f'{t[s]:.1f} to {t[e - 1]:.1f} s, {speed[s]:.0f} cm/s, direction {way:.0f} deg   ' + ',  '.join(out))
if worst is None: raise SystemExit('NOTHING MEASURED: no steady walking with a planted foot in this file')
print(f'worst {100 * worst:.0f}% of body speed. Under about 20% is hard to see')
raise SystemExit(1 if hang or 100 * worst > a.limit else 0)
