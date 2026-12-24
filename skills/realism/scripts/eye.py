#!/usr/bin/env python3
"""Real or a game? Prepares a blind test, cuts out details, compares numbers. Needs Pillow and numpy.

  eye.py blind ours1.png ours2.png --with photo1.jpg photo2.jpg ... --out captures/blind    same size, no names, shuffled. Answers in a file BESIDE the folder
  eye.py score captures/blind answers.txt       answers: one line for each letter, "A made 90" or "B photo 60"
  eye.py crops picture.png --out captures/near  9 large pieces and the picture in grey
  eye.py numbers ours.png --with photo1.jpg ... what lies outside the range of the photos. Only a hint where to look, never a verdict"""
import argparse, glob, json, os, random, re, sys
try:
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont, ImageOps
except ImportError as e: sys.exit(f'This needs numpy and Pillow ({e.name} is missing). Install them with:  python -m pip install numpy pillow')


def files(items):
    out = []
    for i in items: out += sorted(glob.glob(i)) or [i]
    bad = [f for f in out if not os.path.isfile(f)]
    if bad: sys.exit('no such picture: ' + ', '.join(bad))
    return out


def picture(f):
    with Image.open(f) as im: return ImageOps.exif_transpose(im).convert('RGB')


def font(n):
    try: return ImageFont.load_default(size=n)
    except TypeError: return ImageFont.load_default()


def blind(ours, photos, out, seed, wide=960):
    if not photos: sys.exit('a blind test needs real photos: --with photo1.jpg photo2.jpg')
    os.makedirs(out, exist_ok=True)
    for f in glob.glob(os.path.join(out, '*.jpg')): os.remove(f)                         # only what an earlier test left here
    if len(ours) + len(photos) > 26: sys.exit('at most 26 pictures at once')
    items = [(f, 'made') for f in ours] + [(f, 'photo') for f in photos]; random.Random(seed).shuffle(items); size = (wide, wide * 9 // 16); key = {}; small = []
    for i, (f, what) in enumerate(items):
        letter = chr(65 + i); im = picture(f); w, h = im.size
        trim = np.asarray(im.convert('L')).max(axis=1) > 12; rows = np.flatnonzero(trim)
        if len(rows) > h * .4: im = im.crop((0, rows[0], w, rows[-1] + 1))               # black film bars would give it away
        im = ImageOps.fit(im, size, Image.LANCZOS); im.save(os.path.join(out, letter + '.jpg'), quality=88); key[letter] = {'is': what, 'file': f}; s = im.resize((480, 270)); ImageDraw.Draw(s).text((8, 4), letter, fill=(255, 230, 0), font=font(28), stroke_width=2, stroke_fill=(0, 0, 0)); small.append(s)
    cols = 3; sheet = Image.new('RGB', (480 * cols, 270 * ((len(small) + cols - 1) // cols)))
    for i, s in enumerate(small): sheet.paste(s, (i % cols * 480, i // cols * 270))
    sheet.save(os.path.join(out, 'sheet.jpg'), quality=90)
    with open(out.rstrip('/\\') + '_answers.json', 'w', encoding='utf-8') as h: json.dump(key, h, indent=1)
    print(f'{len(items)} pictures in {out}. Look at sheet.jpg first. The answers are beside the folder: open them only after judging')


def score(out, answers):
    with open(out.rstrip('/\\') + '_answers.json', encoding='utf-8') as h: key = json.load(h)
    with open(answers, encoding='utf-8') as h: said = {m[1].upper(): (m[2].lower(), int(m[3] or 75)) for m in re.finditer(r'^\W*([A-Za-z])\W+(made|photo)\w*\W*(\d+)?', h.read(), re.M | re.I)}
    miss = sorted(set(key) - set(said))
    if miss: sys.exit('no answer for ' + ', '.join(miss))
    right = 0; caught = []; ours = [k for k in key if key[k]['is'] == 'made']
    for k in sorted(key):
        what, sure = said[k]; ok = what == key[k]['is']; right += ok; print(f"{'right' if ok else 'WRONG'}  {k}  said {what} {sure}%, is {key[k]['is']}: {os.path.basename(key[k]['file'])}")
        if k in ours and ok: caught.append(k)
    alarms = sum(said[k][0] == 'made' for k in key if key[k]['is'] == 'photo'); print(f'\n{right} of {len(key)} right. Our pictures recognised: {len(caught)} of {len(ours)}. Photos taken for made: {alarms} of {len(key) - len(ours)}')
    if len(ours) < 6: print('Under six of our pictures this says little about "looks like a photo". The reasons still count.')
    elif len(caught) / len(ours) <= alarms / max(1, len(key) - len(ours)) + .15: print('Ours can hardly be told from the photos.')
    return 0


def crops(f, out):
    os.makedirs(out, exist_ok=True); im = picture(f); w, h = im.size; n = 0; base = os.path.splitext(os.path.basename(f))[0]
    for y in range(3):
        for x in range(3):
            c = im.crop((x * w // 3, y * h // 3, (x + 1) * w // 3, (y + 1) * h // 3)); k = max(1, 960 / c.width); c.resize((round(c.width * k), round(c.height * k)), Image.LANCZOS).save(os.path.join(out, f'{base}_{"top middle bottom".split()[y]}_{"left centre right".split()[x]}.png')); n += 1
    im.convert('L').save(os.path.join(out, base + '_grey.png')); print(f'{n} pieces and one in grey in {out}')


def measure(f):
    im = ImageOps.fit(picture(f), (960, 540), Image.LANCZOS); a = np.asarray(im, np.float32) / 255; g = a @ np.array([.299, .587, .114], np.float32); hi, lo = a.max(2), a.min(2); sat = np.where(hi > .08, (hi - lo) / np.maximum(hi, 1e-3), 0)
    fine = g - (np.roll(g, 1, 0) + np.roll(g, -1, 0) + np.roll(g, 1, 1) + np.roll(g, -1, 1)) / 4; b = 20; T = lambda z: z[:540 // b * b].reshape(540 // b, b, 960 // b, b).transpose(0, 2, 1, 3).reshape(-1, b * b); lit = T(g).mean(1) > .06; tex = T(fine).std(1)[lit] if lit.any() else np.zeros(1)
    m = g - g.mean(); p = np.abs(np.fft.rfft2(m * np.outer(np.hanning(540), np.hanning(960)))) ** 2; ac = np.fft.irfft2(p); ac /= max(ac[0, 0], 1e-9); v = ac[24:200, 24:400]; near = np.maximum.reduce([np.roll(v, s, ax) for s in (12, -12) for ax in (0, 1)])
    return {'plain black, % of the picture': (g < .02).mean() * 100, 'burnt white, %': (g > .985).mean() * 100, 'colour strength, average %': sat.mean() * 100, 'very strong colour, % of the picture': ((sat > .8) & (hi > .25)).mean() * 100, 'areas without any fine structure, %': (tex < .0015).mean() * 100, 'fine structure, middle value': float(np.median(tex)) * 1000, 'repeat, strongest': float((v - near).max()) * 100}


def numbers(ours, photos):
    if len(photos) < 3: sys.exit('at least three photos of the same kind, or the range means nothing')
    P = [measure(f) for f in photos]
    for f in ours:
        print(os.path.basename(f)); m = measure(f)
        for k in m:
            r = [p[k] for p in P]; lo, hi = min(r), max(r); pad = (hi - lo) * .25 + 1e-6; out = m[k] < lo - pad or m[k] > hi + pad; print(f"  {'LOOK' if out else 'ok  '} {k:38} {m[k]:7.1f}   photos {lo:.1f} to {hi:.1f}")
    print('Only hints. A picture can have all numbers like a photo and still show a doll.')


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('do', choices=['blind', 'score', 'crops', 'numbers']); p.add_argument('what', nargs='+'); p.add_argument('--with', dest='photos', nargs='*', default=[]); p.add_argument('--out', default='captures/blind'); p.add_argument('--seed', type=int); a = p.parse_args()
    if a.do == 'score':
        if len(a.what) != 2: sys.exit('score needs the folder and the file with answers')
        return score(*a.what)
    ours = files(a.what); photos = files(a.photos)
    if a.do == 'blind': return blind(ours, photos, a.out, a.seed)
    if a.do == 'numbers': return numbers(ours, photos)
    for f in ours: crops(f, a.out)


if __name__ == '__main__': sys.exit(main())
