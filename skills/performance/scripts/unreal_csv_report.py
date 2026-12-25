"""Compares an Unreal CSV profile with your limits.
Record one: start the game with   -ExecCmds="csv.GpuStats 1,csvprofile frames=600"   Files land in <Project>/Saved/Profiling/CSV.
python unreal_csv_report.py <file or folder> [--fps 60 or --frame 16.67] [--gpu 14] [--game 10] [--skip 90]
Exit code 1 when a limit is broken, when there is no frame time, or when a limit you name was not recorded, so a build script can use it."""
import argparse, csv, glob, math, os, sys
ROUND = .1                                                                    # ms. 60 pictures a second are 16.667 ms: a limit written as 16.6 still means 60


def main():
    p = argparse.ArgumentParser(); p.add_argument('path'); p.add_argument('--frame', type=float); p.add_argument('--fps', type=float); p.add_argument('--gpu', type=float); p.add_argument('--game', type=float); p.add_argument('--skip', type=int, default=90, help='frames to ignore at the start'); a = p.parse_args(); a.frame = a.frame or (1000 / a.fps if a.fps else None)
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
    asked = {n for n in ('frame', 'gpu', 'game') if getattr(a, n) is not None}; silent = []
    for name, label, key, usual in (('FrameTime', 'whole frame', 'frame', 1000 / 60), ('GPUTime', 'graphics card', 'gpu', 14.), ('GameThreadTime', 'game code', 'game', 10.)):
        limit = getattr(a, key) or usual; v = []; i = head.index(name) if name in head else None
        for r in data if i is not None else []:
            try: x = float(r[i])
            except (ValueError, IndexError): continue
            if math.isfinite(x): v.append(x)
        why = 'not recorded' if i is None else f'only {len(v)} of {len(data)} frames have a number' if len(v) < .9 * len(data) else 'is always 0, so it was not measured' if max(v) <= 0 else ''
        if why:
            print(f'{label:14} {name}: {why}'); silent.append(label); bad |= key == 'frame' or key in asked; continue              # without the frame time, or a limit somebody asked for, this is no pass
        v.sort(); mean, p95 = sum(v) / len(v), v[min(len(v) - 1, len(v) * 95 // 100)]; ok = p95 <= limit + ROUND; bad |= not ok
        print(f'{label:14} average {mean:6.1f} ms   95% under {p95:6.2f} ms   worst {v[-1]:6.1f} ms   limit {limit:.2f} ms   {"ok" if ok else "TOO SLOW"}')
    if 'whole frame' in silent: print('NOTHING MEASURED: there is no usable FrameTime in this file, so it says nothing about speed. Is it an Unreal CSV profile?')
    elif silent: print(f'Says nothing about: {", ".join(silent)}')
    return int(bad)


if __name__ == '__main__': sys.exit(main())
