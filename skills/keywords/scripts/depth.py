#!/usr/bin/env python3
"""What did a keyword do to the depth of the picture? Same camera, one picture after each step. Needs Pillow and numpy.

  depth.py before.png after.png                 what changed near, far and between them
  depth.py 0.png 1.png 2.png ... --names draft,shine,lamp,fog      a whole row of steps
  --near 0,.75,1,1   --far .4,.3,.6,.55         where near and far lie: left, top, right, bottom, as parts of the picture. No text or menu inside
  --look sheet.jpg                              the steps side by side with both frames drawn in, to check them

It shows WHAT changed, never whether it is good. That is decided beside a real photo (eye.py in make-aaa:realism)."""
import argparse, os, sys
try:
    import numpy as np
    from PIL import Image, ImageDraw, ImageOps
except ImportError as e: sys.exit(f'This needs numpy and Pillow ({e.name} is missing). Install them with:  python -m pip install numpy pillow')


def picture(f, size=None):
    if not os.path.isfile(f): sys.exit(f'no such picture: {f}')
    with Image.open(f) as im: im = ImageOps.exif_transpose(im).convert('RGB')
    if size is None: size = (max(8, round(im.width * 720 / max(im.size))), max(8, round(im.height * 720 / max(im.size))))
    elif abs(im.width / im.height - size[0] / size[1]) > .02: sys.exit(f'{f} has another shape than the first picture. Depth can only be compared with the same camera')
    return im.resize(size, Image.LANCZOS)


def box(t, size):
    try: v = [float(x) for x in t.split(',')]
    except ValueError: v = []
    if len(v) != 4 or not (0 <= v[0] < v[2] <= 1 and 0 <= v[1] < v[3] <= 1): sys.exit(f'"{t}": give left,top,right,bottom between 0 and 1')
    b = [round(v[0] * size[0]), round(v[1] * size[1]), round(v[2] * size[0]), round(v[3] * size[1])]
    if b[2] - b[0] < 8 or b[3] - b[1] < 8: sys.exit(f'"{t}" is too small')
    return b


def part(a, b):
    p = a[b[1]:b[3], b[0]:b[2]]; g = p @ np.array([.2126, .7152, .0722]); lo, hi = np.percentile(g, (5, 95))
    return {'light': g.mean(), 'range': hi - lo, 'detail': (np.abs(np.diff(g, axis=0)).mean() + np.abs(np.diff(g, axis=1)).mean()) / 2, 'rgb': p.reshape(-1, 3).mean(0)}


def measure(im, near, far):
    a = np.asarray(im, float); g = a @ np.array([.2126, .7152, .0722]); n, f = part(a, near), part(a, far)
    return {'near': n, 'far': f, 'apart': abs(f['light'] - n['light']), 'air': f['detail'] / max(n["detail"], .5), 'burnt': (a.min(2) > 250).mean() * 100, 'black': (g < 6).mean() * 100, 'colour': (a.max(2) - a.min(2)).mean()}


def changes(o, n):
    """Plain words for what is clearly different. Small changes stay unsaid."""
    out = []; more = lambda a, b, by, least: b > a * by and b - a > least
    for k in ('near', 'far'):
        a, b = o[k], n[k]
        if more(a['detail'], b['detail'], 1.25, .3): out.append(f'{k}: more fine structure')
        if more(b['detail'], a['detail'], 1.25, .3): out.append(f'{k}: less fine structure' + (' (air, or it was wiped away)' if k == 'far' else ''))
        if more(a['range'], b['range'], 1.3, 10): out.append(f'{k}: more between light and dark (shape, shine or shadow)')
        if more(b['range'], a['range'], 1.3, 10): out.append(f'{k}: flatter')
        if abs(a['light'] - b['light']) > 12: out.append(f"{k}: {'brighter' if b['light'] > a['light'] else 'darker'}")
    if abs(n['apart'] - o['apart']) > 10: out.append('near and far lie ' + ('further apart' if n['apart'] > o['apart'] else 'closer together') + ' in brightness')
    if n['burnt'] > o['burnt'] + 2: out.append(f"CAREFUL: {n['burnt']:.0f}% burnt to white, was {o['burnt']:.0f}%")
    if n['black'] > max(25, o['black'] + 10): out.append(f"CAREFUL: {n['black']:.0f}% black without drawing")
    return out or ['hardly anything here. Does it show somewhere else, or can it go out again?']


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('pictures', nargs='+'); p.add_argument('--names', default=''); p.add_argument('--near', default='0,.75,1,1'); p.add_argument('--far', default='.35,.35,.65,.55'); p.add_argument('--look', default=''); a = p.parse_args()
    if hasattr(sys.stdout, 'reconfigure'): sys.stdout.reconfigure(encoding='utf-8')
    if len(a.pictures) < 2: sys.exit('at least two pictures from the same camera: before and after')
    names = a.names.split(',') if a.names else [os.path.splitext(os.path.basename(f))[0] for f in a.pictures]
    if len(names) != len(a.pictures): sys.exit(f'{len(a.pictures)} pictures but {len(names)} names')
    first = picture(a.pictures[0]); ims = [first] + [picture(f, first.size) for f in a.pictures[1:]]; near, far = box(a.near, first.size), box(a.far, first.size); M = [measure(im, near, far) for im in ims]; w = max(8, *map(len, names))
    print(f"{'':{w}}  near: light range detail   far: light range detail   apart  far/near detail  burnt black colour")
    for n, m in zip(names, M): print(f"{n:{w}}  {m['near']['light']:11.0f} {m['near']['range']:5.0f} {m['near']['detail']:6.1f} {m['far']['light']:12.0f} {m['far']['range']:5.0f} {m['far']['detail']:6.1f} {m['apart']:7.0f} {m['air']:16.2f} {m['burnt']:5.0f}% {m['black']:4.0f}% {m['colour']:6.0f}")
    for i in range(1, len(M)): print(f'\n{names[i - 1]} -> {names[i]}\n  ' + '\n  '.join(changes(M[i - 1], M[i])))
    if a.look:
        h = 520; k = h / first.height; W = round(first.width * k); s = Image.new('RGB', ((W + 6) * len(ims), h + 20)); d = ImageDraw.Draw(s)
        for i, im in enumerate(ims):
            x = i * (W + 6); s.paste(im.resize((W, h)), (x, 20)); d.text((x + 3, 4), names[i], fill='white')
            for b, c in ((near, 'yellow'), (far, 'cyan')): d.rectangle([x + b[0] * k, 20 + b[1] * k, x + b[2] * k - 1, 19 + b[3] * k], outline=c, width=2)
        os.makedirs(os.path.dirname(os.path.abspath(a.look)), exist_ok=True); s.save(a.look, quality=90); print(f'\nLook at {a.look}: yellow is near, blue is far. Do the frames lie right?')
    return 0


if __name__ == '__main__': sys.exit(main())
