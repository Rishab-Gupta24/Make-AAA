"""Compares an Unreal CSV profile with your limits.
Record one: start the game with   -ExecCmds="csv.GpuStats 1,csvprofile frames=600"   Files land in <Project>/Saved/Profiling/CSV.
python unreal_csv_report.py <file or folder> [--frame 16.6] [--gpu 14] [--game 10] [--skip 90]
Exit code 1 when a limit is broken, so a build script can use it."""
import argparse, csv, glob, os, sys

p = argparse.ArgumentParser(); p.add_argument('path'); p.add_argument('--frame', type=float, default=16.6); p.add_argument('--gpu', type=float, default=14); p.add_argument('--game', type=float, default=10); p.add_argument('--skip', type=int, default=90, help='frames to ignore at the start'); a = p.parse_args()
f = a.path
if os.path.isdir(f):
    files = glob.glob(os.path.join(f, '*.csv'))
    if not files: sys.exit(f'No CSV files in {f}')
    f = max(files, key=os.path.getmtime)
try:
    with open(f, encoding='utf-8', errors='ignore', newline='') as h: rows = list(csv.reader(h))
except OSError as e: sys.exit(f'cannot read the profile: {e}')
if not rows: sys.exit(f'{f} is empty')
head = rows[0]; data = [r for r in rows[1:] if len(r) >= len(head) - 1 and r != head][a.skip:]; bad = False
if len(data) < 30: sys.exit(f'NOTHING MEASURED: {len(data)} frames after the first {a.skip}')
print(os.path.basename(f), len(data), 'frames')
for name, label, limit in (('FrameTime', 'whole frame', a.frame), ('GPUTime', 'graphics card', a.gpu), ('GameThreadTime', 'game code', a.game)):
    if name not in head: print(f'{label:14} not recorded'); continue
    i = head.index(name); v = []
    for r in data:
        try: v.append(float(r[i]))
        except (ValueError, IndexError): pass
    if not v: print(f'{label:14} no values'); continue
    v.sort(); mean, p95 = sum(v) / len(v), v[min(len(v) - 1, len(v) * 95 // 100)]; ok = p95 <= limit; bad |= not ok
    print(f'{label:14} average {mean:6.1f} ms   95% under {p95:6.1f} ms   worst {v[-1]:6.1f} ms   limit {limit:g} ms   {"ok" if ok else "TOO SLOW"}')
sys.exit(bad)
