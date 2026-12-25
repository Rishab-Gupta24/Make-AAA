#!/usr/bin/env python3
"""What is happening in this picture, pixel by pixel? Works for any scene. Needs Pillow and numpy.

  pixels.py picture.png --out captures/px      splits it into areas, measures each one, and writes two pictures to look at:
                                               map.jpg (where the areas lie) and zoom.jpg (real pixels of each area, enlarged)
  pixels.py picture.png --at .4,.6             one place: its pixels as numbers and what surrounds it (left, top as parts of the picture)
  --areas 14                                   how many areas at most
  --hide 0,.9,1,1                              cover text or a menu: left, top, right, bottom. Can be given several times

It states facts. The cause (material, shape, light, air, camera) is for you to find: references/read-a-picture.md."""
import argparse, colorsys, os, sys
try:
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont, ImageOps
except ImportError as e: sys.exit(f'This needs numpy and Pillow ({e.name} is missing). Install them with:  python -m pip install numpy pillow')
B = 10                                                                                      # one block is 10 x 10 pixels of the picture brought to 800 pixels


def picture(f):
    if not os.path.isfile(f): sys.exit(f'no such picture: {f}')
    with Image.open(f) as im: im = ImageOps.exif_transpose(im).convert('RGB')
    k = 800 / max(im.size); return im.resize((max(B * 4, round(im.width * k)), max(B * 4, round(im.height * k))), Image.LANCZOS) if abs(k - 1) > .01 else im


def light(a): return a @ np.array([.2126, .7152, .0722])


def smooth(g, n=2):
    p = np.pad(g, n, mode='edge'); c = np.cumsum(np.cumsum(np.pad(p, ((1, 0), (1, 0))), 0), 1); w = 2 * n + 1; return (c[w:, w:] - c[:-w, w:] - c[w:, :-w] + c[:-w, :-w]) / w ** 2


def blocks(x, f=np.mean):
    h, w = x.shape[0] // B, x.shape[1] // B; y = x[:h * B, :w * B].reshape(h, B, w, B, *x.shape[2:]); return f(y, axis=(1, 3))


def areas(a, hidden, most):
    """Joins neighbouring blocks of like colour and like structure, the most alike first."""
    g = light(a); fine = np.abs(g - smooth(g)); C = blocks(a); F = blocks(fine); H, W = F.shape; hide = blocks(hidden.astype(float)) > .2; n = H * W
    feat = np.concatenate([C.reshape(n, 3) / 255 * 100, np.log1p(F.reshape(n, 1)) * 12], 1); weight = np.ones(n); boss = np.arange(n)
    def root(i):
        while boss[i] != i: boss[i] = boss[boss[i]]; i = boss[i]
        return i
    idx = np.arange(n).reshape(H, W); P = np.concatenate([np.stack([idx[:, :-1].ravel(), idx[:, 1:].ravel()], 1), np.stack([idx[:-1].ravel(), idx[1:].ravel()], 1)]); P = P[~hide.ravel()[P].any(1)]
    for limit in (3, 5, 7, 9, 12, 15, 18):
        d = np.linalg.norm(feat[[root(i) for i in P[:, 0]]] - feat[[root(i) for i in P[:, 1]]], axis=1)
        for e in np.argsort(d, kind='stable'):
            i, j = root(P[e, 0]), root(P[e, 1])
            if i == j: continue
            grow = 1 + 1.5 / min(weight[i], weight[j]) ** .5                                    # small pieces join sooner
            if np.linalg.norm(feat[i] - feat[j]) < limit * grow: feat[i] = (feat[i] * weight[i] + feat[j] * weight[j]) / (weight[i] + weight[j]); weight[i] += weight[j]; boss[j] = i
    L = np.array([root(i) for i in range(n)]); L[hide.ravel()] = -1; ids, count = np.unique(L[L >= 0], return_counts=True); keep = [i for i, c in sorted(zip(ids, count), key=lambda x: -x[1]) if c >= max(4, n * .006)][:most]
    out = np.zeros(n, int)
    for k, i in enumerate(sorted(keep, key=lambda i: np.argwhere(L.reshape(H, W) == i)[:, 0].mean())): out[L == i] = k + 1
    return out.reshape(H, W), fine


def where(m):
    y, x = np.argwhere(m).mean(0) / np.array(m.shape); return ('top', 'middle', 'bottom')[min(2, int(y * 3))] + ' ' + ('left', 'centre', 'right')[min(2, int(x * 3))]


def tone(rgb):
    h, l, s = colorsys.rgb_to_hls(*[v / 255 for v in rgb]); c = max(rgb) - min(rgb)
    if c < 14: return 'black' if l < .07 else 'white' if l > .93 else 'grey'
    return ('dark ' if l < .22 else 'pale ' if l > .75 else '') + ('red', 'orange', 'yellow', 'green', 'green', 'green', 'blue-green', 'blue', 'blue', 'violet', 'pink', 'red')[int(((h * 360 + 15) % 360) / 30)]


def repeat(g):
    """Does the same pattern come again? Strength 0 to 1 and distance in pixels."""
    if min(g.shape) < 60: return 0, 0
    g = g - smooth(g, 12); g = g - g.mean(); s = g.std()
    if s < 1.5: return 0, 0
    f = np.fft.rfft2(g * np.outer(np.hanning(g.shape[0]), np.hanning(g.shape[1]))); r = np.fft.irfft2(np.abs(f) ** 2, g.shape); r /= r[0, 0]; h, w = g.shape; best = (0, 0)
    r = r[:h // 2, :w // 2].copy(); yy, xx = np.indices(r.shape); d = np.hypot(yy, xx); r[d < 14] = 0; i = np.unravel_index(r.argmax(), r.shape)
    return (float(r[i]), float(d[i])) if d[i] > 17 else (0, 0)                                  # at the inner border it is only the slope of the middle peak, no repeat


def facts(a, g, fine, M, m, total):
    """m: blocks of this area. All numbers from its real pixels."""
    P = np.kron(m, np.ones((B, B), bool)); P = np.pad(P, ((0, g.shape[0] - P.shape[0]), (0, g.shape[1] - P.shape[1]))); px, l, fi = a[P], g[P], fine[P]; rgb = px.mean(0); lo, mid, hi = np.percentile(l, (3, 50, 97))
    dx, dy = np.zeros_like(P), np.zeros_like(P); dx[:, 1:] = P[:, 1:] & P[:, :-1]; dy[1:] = P[1:] & P[:-1]; same = np.r_[(np.abs(a[:, 1:] - a[:, :-1]).max(-1) < 1.5)[dx[:, 1:]], (np.abs(a[1:] - a[:-1]).max(-1) < 1.5)[dy[1:]]].mean() if dx.any() else 0
    y, x = np.argwhere(P).T; c = np.linalg.lstsq(np.stack([x - x.mean(), y - y.mean(), np.ones(len(x))], 1), l, rcond=None)[0]; slope = np.hypot(c[0] * (np.ptp(x) + 1), c[1] * (np.ptp(y) + 1)); sat = ((px.max(1) - px.min(1)) / np.maximum(px.max(1), 1)).mean()
    b = P.any(0).nonzero()[0]; r = P.any(1).nonzero()[0]; sub = P[r[0]:r[-1] + 1, b[0]:b[-1] + 1]; rep = repeat(g[r[0]:r[-1] + 1, b[0]:b[-1] + 1]) if sub.mean() > .7 else (0, 0)
    return {'share': m.sum() / total * 100, 'where': where(m), 'rgb': rgb, 'light': l.mean(), 'low': lo, 'high': hi, 'fine': fi.mean(), 'same': same * 100, 'slope': slope, 'sat': sat * 100, 'shine': ((l > mid + 60) & (l > 170)).mean() * 100, 'burnt': (px.min(1) > 250).mean() * 100, 'black': (l < 6).mean() * 100, 'huespread': (px / np.maximum(px.sum(1, keepdims=True), 1)).std(0).mean() * 100, 'repeat': rep, 'down': (r[-1] + 1) / g.shape[0]}


def say(f):
    s = []
    if f['fine'] < .7 and f['light'] < 245 and f['black'] < 50: s.append(('ONE FLAT COLOUR' if f['high'] - f['low'] < 14 else 'SMOOTH RUN OF COLOUR WITHOUT GRAIN') + (', strong colour' if f['sat'] > 55 else ''))
    elif f['fine'] < 1.6 and f['light'] < 245 and f['black'] < 50: s.append('hardly any grain')
    if f['fine'] > 9: s.append('very fine, busy structure')
    if f['sat'] > 72 and f['light'] > 60: s.append('colour stronger than almost anything in nature')
    if f['huespread'] < .5 and f['fine'] > 1.6 and f['sat'] > 12: s.append('light and dark change, the colour itself never does')
    if f['shine'] > 2: s.append(f"bright spots on {f['shine']:.0f}%")
    if f['burnt'] > 8: s.append(f"{f['burnt']:.0f}% burnt to white")
    if f['black'] > 25: s.append(f"{f['black']:.0f}% black, nothing to see in it")
    if f['repeat'][0] > .38: s.append(f"the same pattern again every {f['repeat'][1]:.0f} pixels")
    return '; '.join(s) or '-'


def label(d, xy, t, size=20):
    try: f = ImageFont.load_default(size=size)
    except TypeError: f = ImageFont.load_default()
    b = d.textbbox(xy, t, font=f); d.rectangle([b[0] - 4, b[1] - 3, b[2] + 4, b[3] + 3], fill=(0, 0, 0)); d.text(xy, t, fill=(255, 230, 0), font=f)


def one_place(a, g, at):
    H, W = g.shape; x, y = min(W - 1, int(at[0] * W)), min(H - 1, int(at[1] * H)); print(f'Pixel {x},{y} of {W} x {H}: red {a[y, x, 0]:.0f} green {a[y, x, 1]:.0f} blue {a[y, x, 2]:.0f}, light {g[y, x]:.0f}\nLight around it, every 3rd pixel:')
    for j in range(-4, 5): print('  ' + ' '.join(f'{g[min(H - 1, max(0, y + j * 3)), min(W - 1, max(0, x + i * 3))]:4.0f}' for i in range(-6, 7)))
    for n, dx, dy in (('to the left', -1, 0), ('to the right', 1, 0), ('up', 0, -1), ('down', 0, 1)):                   # means of small windows, so a grain isn't taken for an edge
        far = min(60, (x if dx < 0 else W - 1 - x) if dx else (y if dy < 0 else H - 1 - y)); L = [(x + dx * k, y + dy * k) for k in range(far + 1)]
        if far < 10: print(f'  {n}: the picture ends'); continue
        v = np.array([a[max(0, q - 3 * abs(dx)):q + 3 * abs(dx) + 1, max(0, p - 3 * abs(dy)):p + 3 * abs(dy) + 1].mean((0, 1)) for p, q in L]); m = 4; before = np.array([v[max(0, k - m):k].mean(0) for k in range(m, far - m + 2)]); after = np.array([v[k:k + m].mean(0) for k in range(m, far - m + 2)]); d = np.abs(after - before).max(1); k = int(d.argmax()) + m; noise = np.median(d)
        if d.max() < max(5, 2.2 * noise): print(f'  {n}: no clear edge within {far} pixels'); continue
        c0, c1 = v[max(0, k - 9):max(1, k - 2)].mean(0), v[k + 2:k + 9].mean(0); axis = (c1 - c0) / max(np.linalg.norm(c1 - c0), 1); run = (v - c0) @ axis / max(np.linalg.norm(c1 - c0), 1); z = run[max(0, k - 12):k + 13]; width = int(((z > .15) & (z < .85)).sum()); t0, t1 = c0 / max(c0.sum(), 1), c1 / max(c1.sum(), 1)
        print(f"  {n}: edge after {k} pixels, light {light(c0):.0f} to {light(c1):.0f}, {'hard' if width <= 3 else f'soft, about {width} pixels wide'}, " + ('same colour, only lighter or darker: rather a shadow or a fold' if np.abs(t0 - t1).max() < .035 else 'another colour: rather another material or another lamp'))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('picture'); p.add_argument('--out', default=''); p.add_argument('--at', default=''); p.add_argument('--areas', type=int, default=14); p.add_argument('--hide', action='append', default=[]); z = p.parse_args()
    if hasattr(sys.stdout, 'reconfigure'): sys.stdout.reconfigure(encoding='utf-8')
    def parts(t, n):
        try: v = [float(x) for x in t.split(',')]
        except ValueError: v = []
        if len(v) != n or min(v) < 0 or max(v) > 1: sys.exit(f'"{t}": give {n} numbers between 0 and 1')
        return v
    im = picture(z.picture); a = np.asarray(im, float); g = light(a); H, W = g.shape
    if z.at: one_place(a, g, parts(z.at, 2)); return 0
    hidden = np.zeros((H, W), bool)
    for t in z.hide: x0, y0, x1, y1 = parts(t, 4); hidden[int(y0 * H):int(y1 * H), int(x0 * W):int(x1 * W)] = True
    M, fine = areas(a, hidden, max(2, z.areas)); A = [(k, facts(a, g, fine, M, M == k, M.size)) for k in range(1, M.max() + 1)]
    print(f'{os.path.basename(z.picture)}: {len(A)} areas, from top to bottom. Numbers 0 to 255; "same" is the share of neighbouring pixels that are exactly alike\n'); print(f"{'':>3} {'where':14} {'share':>5}  {'colour':12} {'light':>5} {'dark-bright':>11} {'grain':>5} {'same':>5} {'strength':>8}  what stands out")
    for k, f in A: print(f"{k:3} {f['where']:14} {f['share']:4.0f}%  {tone(f['rgb']):12} {f['light']:5.0f} {f['low']:5.0f}-{f['high']:<5.0f} {f['fine']:5.1f} {f['same']:4.0f}% {f['sat']:7.0f}%  {say(f)}")
    see = ~hidden; print(f"\nWhole picture: darkest {np.percentile(g[see], 1):.0f}, middle {np.percentile(g[see], 50):.0f}, brightest {np.percentile(g[see], 99):.0f}; burnt {(a.min(2) > 250)[see].mean() * 100:.0f}%, black {(g < 6)[see].mean() * 100:.0f}%")
    G = [f['fine'] for k, f in A if f['share'] > 1.5]; raw = [k for k, f in A if f['fine'] < .7 and f['light'] < 245 and f['black'] < 50 and f['share'] > .6]
    if raw and max(G, default=0) > 3: print(f"Odd ones out: {', '.join(map(str, raw))} without any grain, while others have it. Clear sky, still water, fog, glass and blur may be so. Is it one of these?")
    elif raw and len(raw) > len(A) / 2: print('Almost everything is without grain: the whole picture is still raw')
    if z.out:
        os.makedirs(z.out, exist_ok=True); s = im.copy(); d = ImageDraw.Draw(s); K = np.kron(M, np.ones((B, B), int))
        e = np.zeros(K.shape, bool); e[:, 1:] |= K[:, 1:] != K[:, :-1]; e[1:] |= K[1:] != K[:-1]; s2 = np.asarray(s).copy(); s2[:K.shape[0], :K.shape[1]][e] = (255, 230, 0); s = Image.fromarray(s2); d = ImageDraw.Draw(s); w = 230; cols = 5; rows = -(-len(A) // cols); t = Image.new('RGB', (cols * (w + 8), rows * (w + 8)))
        for n, (k, f) in enumerate(A):
            q = np.argwhere(M == k); solid = smooth((M == k).astype(float), 2); c = np.unravel_index((solid * (M == k)).argmax(), M.shape); label(d, (c[1] * B, c[0] * B), str(k)); r = 23; cy, cx = min(max(c[0] * B + B // 2, r), H - r), min(max(c[1] * B + B // 2, r), W - r)
            crop = im.crop((cx - r, cy - r, cx + r, cy + r)).resize((w, w), Image.NEAREST); o = ((n % cols) * (w + 8), (n // cols) * (w + 8)); t.paste(crop, o); label(ImageDraw.Draw(t), (o[0] + 6, o[1] + 6), str(k))
        s.save(os.path.join(z.out, 'map.jpg'), quality=92); t.save(os.path.join(z.out, 'zoom.jpg'), quality=95); print(f'\nLook at both: {os.path.join(z.out, "map.jpg")} (areas), {os.path.join(z.out, "zoom.jpg")} (46 real pixels of each, five times enlarged)')
    return 0


if __name__ == '__main__': sys.exit(main())
