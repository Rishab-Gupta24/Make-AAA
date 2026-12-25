#!/usr/bin/env python3
"""Photographs the real game from fixed cameras, compares it with the pictures you approved and reports the frame time. Any engine.

  capture.py shots.json                 take all pictures, check them, write report.md. Exit code 1 when something is wrong
  capture.py shots.json --only gate     only some
  capture.py shots.json --approve       the pictures of the last run are now the ones to compare with. Look at them first!

shots.json:
{ "run": ["{chrome}", "--headless=new", "--screenshot={out}", "--window-size={width},{height}", "--virtual-time-budget=4000", "{file:index.html}?view={name}"],
  "size": [1280, 720], "timeout": 120, "folder": "captures", "difference": 6,
  "frames": {"file": "Saved/frames.csv", "column": "ms", "limit": 16.67},
  "shots": [ {"name": "gate"}, {"name": "bridge", "run": ["other", "command"], "x": "120", "difference": 12} ] }
"run" is the command that starts the game, saves one picture to {out} and quits. Every value of a shot can be used in it as {name}, {x}, ...
{chrome} finds Chrome or Edge, {unreal} the newest Unreal (or the one in UE_ROOT), {file:...} is the address of a file, {here} the folder of shots.json, {temp} an empty folder that is thrown away
afterwards (a browser needs one). Start from fixed seeds and fixed
times, or every run differs. "together": 4 takes four at the same time.
Only for light games and never with "frames", because they slow each other down. "difference" is how far a picture may move from the approved one (average, 0 to 255).
"frames" is optional: a CSV the game writes while it runs. "column" is its header, in milliseconds. One hidden run tells how much work a frame
is, not whether the game feels smooth: for that use pace.py in the performance skill while somebody plays."""
import argparse, concurrent.futures, csv, glob, json, math, os, pathlib, re, shutil, subprocess, sys, tempfile, time
try: from PIL import Image, ImageChops, ImageDraw, ImageStat
except ImportError: sys.exit('This needs Pillow. Install it with:  python -m pip install pillow')


def chrome():
    names = ['google-chrome', 'chromium', 'chromium-browser', 'chrome', 'msedge', 'microsoft-edge']; roots = [os.environ.get(k, '') for k in ('PROGRAMFILES', 'PROGRAMFILES(X86)', 'LOCALAPPDATA')]
    paths = [os.path.join(r, *p) for r in roots if r for p in (('Google', 'Chrome', 'Application', 'chrome.exe'), ('Microsoft', 'Edge', 'Application', 'msedge.exe'))] + ['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge']
    return next((p for p in [os.environ.get('CREATOR_BROWSER', '')] + [shutil.which(n) or '' for n in names] + paths if p and os.path.exists(p)), None) or sys.exit('no Chrome or Edge found. Put its path into CREATOR_BROWSER')


def unreal():
    if os.environ.get('UE_ROOT'): roots = [os.environ['UE_ROOT']]
    else: roots = sorted(glob.glob(os.path.join(os.environ.get('PROGRAMFILES', ''), 'Epic Games', 'UE_*')) + glob.glob('/Users/Shared/Epic Games/UE_*'), reverse=True)
    paths = [os.path.join(r, 'Engine', 'Binaries', *p) for r in roots for p in (('Win64', 'UnrealEditor.exe'), ('Mac', 'UnrealEditor.app', 'Contents', 'MacOS', 'UnrealEditor'), ('Linux', 'UnrealEditor'))]
    return next((p for p in paths if os.path.exists(p)), None) or sys.exit('no Unreal Engine found. Put its folder into UE_ROOT')


def fill(part, values, here):
    def one(m):
        k = m.group(1)
        if k == 'chrome': return chrome()
        if k == 'unreal': return unreal()
        if k.startswith('file:'): return pathlib.Path(here, k[5:]).resolve().as_uri()
        if k not in values: sys.exit(f'{{{k}}} is used in "run" but the shot has no such value')
        return str(values[k])
    return re.sub(r'\{(file:[^}]+|\w+)\}', one, part)


def stop(p):
    if os.name == 'nt': subprocess.run(['taskkill', '/T', '/F', '/PID', str(p.pid)], capture_output=True)      # only the game started here, and its children
    p.kill(); p.wait()


def look(path, old, size, limit):
    """What is wrong with this picture? An empty list is good."""
    with Image.open(path) as f: im = f.convert('RGB')
    bad = []; spread = ImageStat.Stat(im.convert('L')); mean, dev = spread.mean[0], spread.stddev[0]
    if im.size != tuple(size): bad.append(f'is {im.width}x{im.height}, not {size[0]}x{size[1]}. The game changed the window')
    if dev < 3: bad.append('is one flat colour. Nothing was drawn')
    elif mean < 8: bad.append('is almost black')
    elif mean > 247: bad.append('is almost white')
    if not os.path.exists(old): return bad, None
    with Image.open(old) as f: was = f.convert('RGB')
    if was.size != im.size: was = was.resize(im.size)
    d = sum(ImageStat.Stat(ImageChops.difference(im, was)).mean) / 3
    if d > limit: bad.append(f'differs from the approved picture by {d:.1f}, allowed {limit:g}. Look at both')
    return bad, d


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('config'); p.add_argument('--only'); p.add_argument('--approve', action='store_true'); a = p.parse_args(); here = os.path.dirname(os.path.abspath(a.config))
    with open(a.config, encoding='utf-8') as f: c = json.load(f)
    folder = os.path.join(here, c.get('folder', 'captures')); new, good = os.path.join(folder, 'new'), os.path.join(folder, 'approved'); size = c.get('size', [1280, 720]); shots = [s for s in c['shots'] if not a.only or s['name'] in a.only.split(',')]
    if not shots: sys.exit('no shot with this name')
    if a.approve:
        os.makedirs(good, exist_ok=True); done = [s['name'] for s in shots if os.path.exists(os.path.join(new, s['name'] + '.png'))]
        for n in done: shutil.copyfile(os.path.join(new, n + '.png'), os.path.join(good, n + '.png'))
        print(f"approved: {', '.join(done) or 'nothing, take the pictures first'}"); return not done
    os.makedirs(new, exist_ok=True); rows, wrong, pics = [], 0, []; together = 1 if c.get('frames') else max(1, c.get('together', 1))
    def take(s):
        out = os.path.join(new, s['name'] + '.png'); frames = c.get('frames'); fpath = frames and os.path.join(here, fill(frames['file'], s, here)); start = time.time()
        for old in (out, fpath):
            if old and os.path.exists(old): os.remove(old)                      # or yesterday's result would pass for today's
        cmd = [fill(x, {**s, 'out': out, 'temp': os.path.join(temp, s['name']), 'here': here, 'width': size[0], 'height': size[1]}, here) for x in s.get('run', c.get('run', []))]
        if not cmd: sys.exit(f"{s['name']}: no \"run\"")
        try: game = subprocess.Popen(cmd, cwd=here, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except OSError as e: sys.exit(f'cannot start {cmd[0]}: {e}')
        try: game.wait(timeout=c.get('timeout', 120)); late = False
        except subprocess.TimeoutExpired: stop(game); late = True
        bad, d, speed = ([], None, '') if os.path.exists(out) else (['no picture'], None, '')
        if not bad: bad, d = look(out, os.path.join(good, s['name'] + '.png'), size, s.get('difference', c.get('difference', 6)))
        if late: bad.append(f"did not end within {c.get('timeout', 120)} s and was stopped")
        if frames:
            v = []
            if os.path.exists(fpath):
                with open(fpath, encoding='utf-8', errors='ignore', newline='') as f:
                    for r in csv.DictReader(f):
                        try: v.append(float(r[frames['column']]))
                        except (KeyError, TypeError, ValueError): pass
            v = sorted(x for x in v[frames.get('skip', 0):] if math.isfinite(x) and x > 0)
            if len(v) < 30: bad.append(f'only {len(v)} frame times')
            else:
                p95 = v[min(len(v) - 1, len(v) * 95 // 100)]; speed = f'{sum(v) / len(v):.1f} average, 95% under {p95:.1f}'
                if p95 > s.get('limit', frames['limit']) + .1: bad.append(f"too slow, limit {s.get('limit', frames['limit'])} ms")
        state = '; '.join(bad) or ('ok' if d is not None else 'ok, but nobody has approved a picture yet'); row = (s['name'], state, '' if d is None else f'{d:.1f}', speed); print(f"{'FIX ' if bad else 'ok  '}{s['name']:16} {state}{'   ms: ' + speed if speed else ''}   ({time.time() - start:.0f} s)", flush=True); return bool(bad), (s['name'], out) if os.path.exists(out) else None, row
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as temp, concurrent.futures.ThreadPoolExecutor(together) as pool:
        for bad, pic, row in pool.map(take, shots): wrong += bad; rows.append(row); pics += [pic] if pic else []
    if pics:
        w = 480; h = w * size[1] // size[0]; cols = min(4, len(pics)); sheet = Image.new('RGB', (w * cols, h * ((len(pics) + cols - 1) // cols)))
        for i, (n, f) in enumerate(pics):
            with Image.open(f) as raw: im = raw.convert('RGB').resize((w, h))
            ImageDraw.Draw(im).text((6, 4), n, fill=(255, 255, 0)); sheet.paste(im, (i % cols * w, i // cols * h))
        sheet.save(os.path.join(folder, 'sheet.jpg'), quality=88)
    with open(os.path.join(folder, 'report.md'), 'w', encoding='utf-8', newline='\n') as f: f.write(f"# Pictures of {time.strftime('%Y-%m-%d %H:%M')}\n\n| Shot | Result | Difference | Frame time in ms |\n| :--- | :--- | ---: | :--- |\n" + ''.join(f"| {' | '.join(r)} |\n" for r in rows))
    print(f"{len(shots)} shots, {wrong} to fix. Look at {os.path.join(folder, 'sheet.jpg')}"); return bool(wrong)


if __name__ == '__main__': sys.exit(main())
