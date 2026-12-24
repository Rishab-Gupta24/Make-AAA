#!/usr/bin/env python3
"""Real-looking land from one small sheet: mountains, hills, dunes, coast, with a river, roads and level places. Your own work, free to use. Needs numpy and Pillow.

  land.py example art/land/valley/land.json     a filled-in sheet to change
  land.py make  <land.json>                     height map (16 bit) and its tiles, masks for the ground, trees, pictures. About half a minute
  land.py check <land.json>                     do tiles meet, does the river run downhill, is the road drivable, is the village level
  land.py view  <land.json> --from 900,1500 --to 1000,200 [--eye 1.7]     what somebody standing there sees

Metres. x to the east, y to the south, 0,0 is the north west corner. The whole land is made at once and cut afterwards, so tiles always meet.
Another seed is another land. A path or level place that is moved keeps the rest of the land as it was."""
import argparse, json, math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'keywords', 'scripts'))
import noise                                                                              # says it kindly when numpy or Pillow is missing
import numpy as np
from PIL import Image
EXAMPLE = {'name': 'valley', 'kind': 'mountains', 'seed': 7, 'size': 2016, 'points': 1009, 'tiles': 2, 'low': 0, 'high': 420, 'erosion': 1.0, 'sun': [-0.6, -0.5, 0.45],
           'river': {'path': [[1150, 0], [1020, 420], [1180, 900], [960, 1350], [1080, 2016]], 'width': 14, 'from': 95, 'to': 22, 'valley': 560, 'bends': 1},
           'roads': [{'path': [[760, 2016], [850, 1500], [800, 1120], [860, 700], [780, 300]], 'width': 5}], 'level': [{'name': 'village', 'at': [800, 1100], 'radius': 90}], 'treeline': 270, 'snow': 350}
KINDS = ('mountains', 'hills', 'plain', 'dunes', 'coast')
smooth = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


def load(f):
    try:
        with open(f, encoding='utf-8') as h: s = json.load(h)
    except OSError: sys.exit(f'no such sheet: {f}. Begin with:  land.py example {f}')
    except ValueError as e: sys.exit(f'{f} is not valid JSON: {e}')
    s = {**{'seed': 1, 'tiles': 1, 'low': 0, 'erosion': 1.0, 'roads': [], 'level': [], 'river': None, 'treeline': 1e9, 'snow': 1e9, 'sun': [-0.6, -0.5, 0.45]}, **s}; bad = [x for x in ('kind', 'size', 'points', 'high') if x not in s]
    if bad: sys.exit(f'the sheet has no {", ".join(bad)}')
    if s['kind'] not in KINDS: sys.exit(f'kind must be one of {", ".join(KINDS)}')
    if not 65 <= s['points'] <= 8129 or (s['points'] - 1) % s['tiles']: sys.exit('points must be 65 to 8129, and points minus 1 must divide by the number of tiles')
    if s['high'] <= s['low']: sys.exit('high must be above low')
    for p in ([s['river']] if s['river'] else []) + s['roads']:
        if len(p['path']) < 2: sys.exit('a path needs two points or more')
    if s['river'] and s['river'].get('bends', 1): s['river']['path'] = winding(s['river']['path'], s['river']['width'], s['river'].get('bends', 1), s['seed'])
    return s


def winding(path, width, much, seed):
    """A real river bends about every eleven widths, never evenly. It still runs through the points of the sheet."""
    C = curve(path); L = np.r_[0, np.cumsum(np.hypot(*np.diff(C, axis=0).T))]; r = np.random.default_rng(seed + 80); n = max(3, int(L[-1] / (width * 5.5))); at = np.linspace(0, L[-1], n) + np.r_[0, r.uniform(-1.4, 1.4, n - 2) * width, 0]; P = np.stack([np.interp(at, L, C[:, i]) for i in (0, 1)], 1); d = np.stack([np.interp(np.minimum(at + 8, L[-1]), L, C[:, i]) - np.interp(np.maximum(at - 8, 0), L, C[:, i]) for i in (0, 1)], 1); d /= np.maximum(np.hypot(*d.T), 1e-6)[:, None]
    away = np.min([np.hypot(*(P - q).T) for q in np.array(path, float)], 0); side = (-1.) ** np.arange(n) * r.uniform(.2, 1.5, n) * width * much * smooth(0, width * 4, away); return (P + np.stack([-d[:, 1], d[:, 0]], 1) * side[:, None]).tolist()


def fbm(n, cells, octaves, seed, gain=.5, warp=0., ridge=False):
    N, n = n, min(n, max(65, cells * 2 ** (octaves - 1) * 6)); t = np.linspace(0, .999, n); x, y = np.meshgrid(t, t); r = np.random.default_rng(seed); A = argparse.Namespace(cells=cells, octaves=octaves, gain=gain)
    if warp: w = argparse.Namespace(cells=cells, octaves=3, gain=.5); dx, dy = noise.fbm(x, y, w, r), noise.fbm(x, y, w, r); x, y = (x + dx * warp / cells) % 1, (y + dy * warp / cells) % 1
    return resize(noise.fbm(x, y, A, r, ridge).astype('f4'), N)


def resize(z, n, rim=0.):
    """To n points. With rim, that share of the land is cut off on every side."""
    k = len(z)
    if k == n and not rim: return z
    r = (k - 1) * (1 - 2 * rim) / (n - 1); a = (k - 1) * rim + .5 - .5 * r; box = (max(a, 0), max(a, 0), min(a + r * n, k), min(a + r * n, k)); return np.asarray(Image.fromarray(np.asarray(z, 'f4')).resize((n, n), Image.BICUBIC, box=box), 'f4')


def blur(z, r):
    for ax in (0, 1):
        k = np.exp(-(np.arange(-3 * r, 3 * r + 1) / r) ** 2 / 2); k /= k.sum(); p = np.pad(z, [(3 * r, 3 * r) if a == ax else (0, 0) for a in (0, 1)], 'edge'); z = sum(w * np.take(p, range(i, i + z.shape[ax]), ax) for i, w in enumerate(k))
    return z.astype('f4')


def curve(path, step=4.):
    """A soft line through the points: no corners, that no river and no road has."""
    P = np.array(path, float); P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); out = []
    for a, b, c, d in zip(P, P[1:], P[2:], P[3:]): t = np.linspace(0, 1, max(2, int(np.hypot(*(c - b)) / step)), endpoint=False)[:, None]; out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.vstack(out + [P[-2:-1]])


def near(path, n, size, reach):
    """Distance to the line and how far along it, 0 to 1, for all points within reach."""
    C = curve(path); L = np.r_[0, np.cumsum(np.hypot(*np.diff(C, axis=0).T))]; m = size / (n - 1); D = np.full((n, n), 1e9, 'f4'); A = np.zeros((n, n), 'f4')
    for i in range(0, len(C) - 1, 8):
        S = C[i:i + 9]; lo = np.floor((S.min(0) - reach) / m).astype(int).clip(0, n - 1); hi = np.ceil((S.max(0) + reach) / m).astype(int).clip(0, n - 1); X, Y = np.meshgrid(np.arange(lo[0], hi[0] + 1) * m, np.arange(lo[1], hi[1] + 1) * m); box = np.s_[lo[1]:hi[1] + 1, lo[0]:hi[0] + 1]
        for j in range(len(S) - 1):
            v = S[j + 1] - S[j]; q = max(v @ v, 1e-9); t = (((X - S[j, 0]) * v[0] + (Y - S[j, 1]) * v[1]) / q).clip(0, 1); d = np.hypot(X - S[j, 0] - t * v[0], Y - S[j, 1] - t * v[1]); better = d < D[box]; D[box] = np.where(better, d, D[box]); A[box] = np.where(better, (L[i + j] + t * (L[i + j + 1] - L[i + j])) / L[-1], A[box])
    return D, A


def side_valleys(s):
    """Streams that join the river, at uneven distances, each from another direction. Without them every slope drains straight down and the gullies stand like a comb."""
    R = s['river']; r = np.random.default_rng(s['seed'] + 90); C = curve(R['path']); L = np.r_[0, np.cumsum(np.hypot(*np.diff(C, axis=0).T))]; out = []
    for side in (-1, 1):
        at = L[-1] * r.uniform(.04, .16)
        while at < L[-1] * .97:
            i = int(np.searchsorted(L, at)); d = C[max(i - 12, 0)] - C[min(i + 12, len(C) - 1)]; d /= max(np.hypot(*d), 1e-6); turn = side * r.uniform(.75, 1.45); p = C[i].copy(); P = [p.copy()]; long = s['size'] * r.uniform(.2, .48)
            for _ in range(int(long / 70)): a = turn + r.uniform(-.45, .45); p = p + 70 * np.array([d[0] * math.cos(a) - d[1] * math.sin(a), d[0] * math.sin(a) + d[1] * math.cos(a)]); P.append(p.copy())
            if len(P) > 2: out.append({'path': [q.tolist() for q in P[::-1]], 'width': float(r.uniform(2.5, 5))})
            at += s['size'] * r.uniform(.17, .42)
    return out


def carve(s, n, rounds=70):
    """Mountains the way they come about: the ground rises slowly, every stream cuts down to the river, the more water the deeper. Gives valleys that branch and ridges between them."""
    m = s['size'] / (n - 1); N = n * n; soft = s['kind'] == 'hills'; r = np.random.default_rng(s['seed']); big = max(2, round(s['size'] / 900)); rise = (.45 + 1.1 * noise.even(fbm(n, big, 3, s['seed'] + 3))).ravel()
    if s['river']: D, A = near(s['river']['path'], n, s['size'], s['size'] * 1.5); floor = D < max(m, s['river']['width']); bed = s['river']['from'] + (s['river']['to'] - s['river']['from']) * blur(A, 6)
    else: f = fbm(n, max(2, big), 3, s['seed'] + 4, .45); floor = np.abs(f - np.median(f)) < .012; bed = np.full((n, n), float(s['low']), 'f4')
    calm = np.ones((n, n), 'f4')                                                          # where people live and walk the ground rises less, so the land makes room for them
    if s['river'] and s['river'].get('valley'): calm = np.minimum(calm, .12 + .88 * smooth(s['river']['valley'] * .3, s['river']['valley'] * 1.3, D))
    for q in s['roads']: calm = np.minimum(calm, .15 + .85 * smooth(20, 200, near(q['path'], n, s['size'], 210)[0]))
    for q in s['level']: t = np.arange(n) * m; calm = np.minimum(calm, .08 + .92 * smooth(q['radius'], q['radius'] * 3.5, np.hypot(t[None] - q['at'][0], t[:, None] - q['at'][1])))
    dig = np.ones((n, n), 'f4')
    for q in s.get('sides', []): d, a = near(q['path'], n, s['size'], 260); dig = np.maximum(dig, 1 + 9 * (1 - smooth(m * .6, m * 1.6, d))); calm = np.minimum(calm, .3 + .7 * smooth(20 + 90 * a, 60 + 190 * a, d))            # wider towards the river
    rise = rise * calm.ravel(); fix = floor.ravel(); h = (fbm(n, big * 2, 4, s['seed'] + 5) * 20 + r.random((n, n)) * 3 + 30).ravel().astype(float); h[fix] = 0; ids = np.arange(N); X, Y = ids % n, ids // n; cut = .012 * (.6 + .8 * noise.even(fbm(n, big * 3, 3, s['seed'] + 6))).ravel() * dig.ravel()
    for t in range(rounds):
        H = np.pad(h.reshape(n, n), 1, constant_values=1e9); best, to, far = np.zeros(N), ids.copy(), np.full(N, m)
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)): L = m * math.hypot(dx, dy); g = (h - H[1 + dy:n + 1 + dy, 1 + dx:n + 1 + dx].ravel()) / L * (.9 + .2 * r.random(N)); b = g > best; best[b] = g[b]; to[b] = (ids + dy * n + dx)[b]; far[b] = L
        to[fix] = ids[fix]; p, deep = to.copy(), (to != ids).astype(int)
        while True:
            more = deep[p]
            if not more.any(): break
            deep += more; p = p[p]
        order = np.argsort(deep, kind='stable'); ends = np.searchsorted(deep[order], np.arange(1, deep.max() + 2)); level = [order[a:b] for a, b in zip(ends, ends[1:])]; area = np.full(N, m * m)
        for q in reversed(level): np.add.at(area, to[q], area[q])
        F = cut * np.sqrt(area) / far * 2.; h = np.where(fix, 0, h + rise * 2.)
        for q in level: h[q] = np.maximum((h[q] + F[q] * h[to[q]]) / (1 + F[q]), h[to[q]] + 1e-3)
        if t % 2: z = h.reshape(n, n); h = slide(z * .94 + blur(z, 1) * .06 if not soft else z * .6 + blur(z, 2) * .4, m, 40, 2).ravel(); h[fix] = 0
    h = h.reshape(n, n); z = bed + h * (s['high'] - float(bed.min())) / np.percentile(h, 99.9); z = slide(z, m, 24 if soft else 37, 40); return z.astype('f4')


def base(s, n):
    k, sd = s['kind'], s['seed']; big = max(2, round(s['size'] / 900))
    if k in ('mountains', 'hills'): return carve(s, n)
    if k == 'plain': z = noise.even(fbm(n, max(1, big // 2), 4, sd, .38)) * .8
    elif k == 'coast': t = np.linspace(0, 1, n)[:, None]; d = .62 + fbm(n, big, 5, sd, .5, .3) * .45 - t; z = np.where(d > 0, np.maximum(d, 0) ** .75 * (.3 + noise.even(fbm(n, big, 5, sd + 1, .45, .3))), d * .3)      # land in the north, sea in the south
    else:                                                                                # dunes: long gentle side to the wind, short steep side behind the crest
        t = np.linspace(0, s['size'], n); x, y = np.meshgrid(t, t); bend = fbm(n, big, 3, sd) * 260 + fbm(n, big * 4, 2, sd + 2) * 40; tall = .35 + .65 * noise.even(fbm(n, big * 2, 3, sd + 1)); u = ((x + y * .25 + bend) / 170) % 1; z = np.where(u < .74, .5 - .5 * np.cos(np.pi * u / .74), .5 + .5 * np.cos(np.pi * (u - .74) / .26)) * tall
    z = z.astype('f4'); z = (z - z.min()) / (z.max() - z.min()) if k != 'coast' else z / z.max(); return s['low'] + z * (s['high'] - s['low'])


def slope(z, m): gy, gx = np.gradient(z, m); return np.hypot(gx, gy)


def rain(z, m, drops, seed):
    """Drops run downhill, take soil along where they are fast and leave it where they slow down. Gives gullies, fans and flat valley floors."""
    n = len(z); r = np.random.default_rng(seed); flow = np.zeros(n * n, 'f4'); laid = np.zeros(n * n, 'f4'); z = z / m; batch = max(500, n * n // 60)
    for _ in range(max(1, int(drops * n * n / batch))):
        x, y = r.uniform(1, n - 2.01, (2, batch)); vx = vy = np.zeros(batch); v = np.ones(batch); w = np.ones(batch); load = np.zeros(batch); live = np.ones(batch, bool); where, soil, wetted, run = [], [], [], []
        for step in range(48):
            i, j = x.astype(int), y.astype(int); f, g = x - i, y - j; c = j * n + i; Z = z.ravel(); a, b, e, h = Z[c], Z[c + 1], Z[c + n], Z[c + n + 1]; gx, gy = (b - a) * (1 - g) + (h - e) * g, (e - a) * (1 - f) + (h - b) * f; here = a * (1 - f) * (1 - g) + b * f * (1 - g) + e * (1 - f) * g + h * f * g
            vx, vy = vx * .25 - gx * .75, vy * .25 - gy * .75; q = np.hypot(vx, vy); live &= q > 1e-6; q = np.maximum(q, 1e-6); vx, vy = vx / q, vy / q; X, Y = x + vx, y + vy; live &= (X > 1) & (X < n - 2.01) & (Y > 1) & (Y < n - 2.01)
            if not live.any(): break
            X, Y = np.where(live, X, x), np.where(live, Y, y); I, J = X.astype(int), Y.astype(int); F, G = X - I, Y - J; C = J * n + I; new = Z[C] * (1 - F) * (1 - G) + Z[C + 1] * F * (1 - G) + Z[C + n] * (1 - F) * G + Z[C + n + 1] * F * G; dh = new - here; can = np.maximum(-dh, .01) * v * w * 5
            put = np.where(dh > 0, np.minimum(dh, load), np.maximum(load - can, 0) * .3); take = np.where((dh <= 0) & (load < can), np.minimum((can - load) * .3, -dh * .5), 0); delta = (put - take) * live; load += (take - put) * live; W = [(1 - f) * (1 - g), f * (1 - g), (1 - f) * g, f * g]
            where += [c, c + 1, c + n, c + n + 1]; soil += [delta * k for k in W]; wetted.append(c); run.append(w * live)
            v = np.sqrt(np.maximum(v * v - dh * 4, .01)); v = np.minimum(v, 4); w *= .985; x, y = X, Y
        if not where: continue
        D = np.bincount(np.concatenate(where), np.concatenate(soil), n * n).reshape(n, n); flow += np.bincount(np.concatenate(wetted), np.concatenate(run), n * n).astype('f4'); D = (D * 4 + np.roll(D, 1, 0) + np.roll(D, -1, 0) + np.roll(D, 1, 1) + np.roll(D, -1, 1)) / 8; z = z + D.clip(-.35, .35); laid += np.maximum(D.ravel(), 0).astype('f4')
    return (z * m).astype('f4'), flow.reshape(n, n), laid.reshape(n, n) * m


def slide(z, m, deg, rounds):
    """What is steeper than loose stone can lie comes down."""
    most = math.tan(math.radians(deg)) * m
    for _ in range(rounds):
        for ax in (0, 1): d = np.diff(z, axis=ax); over = np.sign(d) * np.maximum(np.abs(d) - most, 0) * .25; pad = [(1, 1) if a == ax else (0, 0) for a in (0, 1)]; z = z + np.diff(np.pad(over, pad), axis=ax)
    return z


def beside(R, at): C = curve(R['path']); L = np.r_[0, np.cumsum(np.hypot(*np.diff(C, axis=0).T))]; return R['from'] + (R['to'] - R['from']) * L[np.hypot(*(C - at).T).argmin()] / L[-1]             # height of the river nearest to a place


def shape(s, z, n, last=False):
    """River, roads and level places. Before the rain roughly, afterwards exactly."""
    m = s['size'] / (n - 1); out = {}
    if s['river']:
        R = s['river']; wide = R.get('valley', 0) if not last else R['width'] * 3; D, A = near(R['path'], n, s['size'], max(wide, R['width'] * 3, R['width'] * 1.8 + 110 + m * 4)); bed = R['from'] + (R['to'] - R['from']) * A; half = max(R['width'] / 2, m * 1.2)                                   # never narrower than the grid can show
        if not last and wide: E = D + (fbm(n, max(3, round(s['size'] / 300)), 4, s['seed'] + 70)) * wide * .9; z = np.where(D < wide, np.minimum(z, bed + (z - bed) * (.12 + .88 * smooth(wide * .15, wide * .9, np.minimum(E, D * 1.6)))), z)                # a valley floor, not only a ditch
        wave = np.sin(A * 61 + s['seed']) * .5 + np.sin(A * 23 + 2 * s['seed']) * .5; half = half * (1 + .32 * wave) if last else half; w = 1 - smooth(half, half * 3.2, D); deep = np.maximum(1 - (D / half) ** 2, 0) * min(3, R['width'] * .12); z = z * (1 - w) + (bed + .3 - 1.3 * (D < half) * (1 - (D / half).clip(0, 1) ** 2)) * w - deep * w; out['river'] = (D, bed)
    if last:
        out['streams'] = []
        for q in s.get('sides', []):                                                     # a small bed that always falls, down to the river
            C = curve(q['path'], m); C = C[(C.min(1) >= 0) & (C.max(1) <= s['size'])]
            if len(C) < 12: continue
            h = np.minimum.accumulate(z[(C[:, 1] / m).round().astype(int).clip(0, n - 1), (C[:, 0] / m).round().astype(int).clip(0, n - 1)] - .6); d, a = near(C[::max(1, int(6 / m))].tolist(), n, s['size'], 40); H = np.interp(a, np.linspace(0, 1, len(h)), h); half2 = max(q['width'] / 2, m * .8); w = (1 - smooth(half2, half2 * 5, d)) * (smooth(half, half * 2.2, D)); z = np.where(d < 40, z * (1 - w) + np.minimum(z, H) * w, z); out['streams'].append((d, half2, C))
        out['level'] = []
        for q in s['level']:
            t = np.arange(n) * m; X, Y = np.meshgrid(t, t); d = np.hypot(X - q['at'][0], Y - q['at'][1]) + fbm(n, 12, 2, s['seed'] + 50) * q['radius'] * .25; h = float(np.median(z[d < q['radius'] * .7])); h = max(h, beside(s['river'], q['at']) + 2.5) if s['river'] else h; w = (1 - smooth(q['radius'], q['radius'] * 3, d)) * (smooth(half * 3, half * 3 + 90, out['river'][0]) if s['river'] else 1); z = z * (1 - w) + (h + (z - h) * .03) * w; out['level'].append((q, h))
        out['roads'] = []
        for q in s['roads']:
            C = curve(q['path'], m); hold = lambda C: z[(C[:, 1] / m).round().astype(int).clip(0, n - 1), (C[:, 0] / m).round().astype(int).clip(0, n - 1)]; h = hold(C).astype(float); L = np.r_[0, np.cumsum(np.hypot(*np.diff(C, axis=0).T))]; most = q.get('steepest', .1)
            for _ in range(60): h = np.convolve(np.pad(h, 8, 'edge'), np.ones(17) / 17, 'valid')
            for _ in range(3):
                for i in range(1, len(h)): h[i] = min(max(h[i], h[i - 1] - most * (L[i] - L[i - 1])), h[i - 1] + most * (L[i] - L[i - 1]))
                for i in range(len(h) - 2, -1, -1): h[i] = min(max(h[i], h[i + 1] - most * (L[i + 1] - L[i])), h[i + 1] + most * (L[i + 1] - L[i]))
            for p, top in out['level']:                                                   # through a village the road lies as high as the village
                d = np.hypot(C[:, 0] - p['at'][0], C[:, 1] - p['at'][1]); on = np.flatnonzero(d < p['radius'])
                if len(on): away = np.abs(L[:, None] - L[on][None]).min(1); h = np.clip(h, top - most * away, top + most * away)
            D, A = near(q['path'], n, s['size'], q['width'] * 6); H = np.interp(A, L / L[-1], h).astype('f4'); w = 1 - smooth(q['width'] * .6 + m * .5, q['width'] * 3 + m * 2, D); w = w * smooth(s['river']['width'] * .55, s['river']['width'] * .8, out['river'][0]) if s['river'] else w; z = z * (1 - w) + H * w; out['roads'].append((D, q, C, h))
    return z.astype('f4'), out


def find_way(z, m, path, river=None):
    """Between the points of the sheet a road goes where it is least steep, as people have always done."""
    import heapq; st = max(1, int(round(8 / m))); k = blur(z, max(1, int(6 / m)))[::st, ::st]; M = m * st; n = len(k); path = np.array(path, float); D = np.full((n, n), 1e9); out = [path[0]]; hop = [(dx, dy, math.hypot(dx, dy) * M) for dx in (-2, -1, 0, 1, 2) for dy in (-2, -1, 0, 1, 2) if (dx or dy) and math.gcd(dx, dy) == 1]
    for a, b in zip(path, path[1:]):
        A, B = [tuple((p / M).round().astype(int).clip(0, n - 1)) for p in (a, b)]; wide = max(120, np.hypot(*(b - a)) * .3); best, came, heap = {A: 0}, {}, [(0, A)]
        while heap:
            c, u = heapq.heappop(heap)
            if u == B: break
            if c > best[u]: continue
            for dx, dy, far in hop:
                v = (u[0] + dx, u[1] + dy)
                if not (0 <= v[0] < n and 0 <= v[1] < n): continue
                t = np.clip(((v[0] * M - a[0]) * (b[0] - a[0]) + (v[1] * M - a[1]) * (b[1] - a[1])) / max((b - a) @ (b - a), 1e-6), 0, 1); off = math.hypot(v[0] * M - a[0] - t * (b[0] - a[0]), v[1] * M - a[1] - t * (b[1] - a[1]))
                if off > wide: continue
                g = abs(k[v[1], v[0]] - k[u[1], u[0]]) / far; w = 6 if river is not None and river[min(v[1] * st, len(z) - 1), min(v[0] * st, len(z) - 1)] < 30 else 0; e = c + far * (1 + 90 * g * g + 9 * g + w)
                if e < best.get(v, 1e18): best[v] = e; came[v] = u; heapq.heappush(heap, (e, v))
        L = [B]
        while L[-1] in came and L[-1] != A: L.append(came[L[-1]])
        W = np.array(L[::-1], float) * M; W[0], W[-1] = a, b; W = np.stack([np.convolve(np.pad(W[:, i], 3, 'edge'), np.ones(7) / 7, 'valid') for i in (0, 1)], 1); W[0], W[-1] = a, b; far = np.r_[0, np.cumsum(np.hypot(*np.diff(W, axis=0).T))]; c = max(2, int(far[-1] / 45)); out += [np.array([np.interp(x, far, W[:, i]) for i in (0, 1)]) for x in np.linspace(0, far[-1], c + 1)[1:]]
    return [p.tolist() for p in out]


RIM = .09
def make(s):
    """Made larger than asked for and cut to size, so nothing at the edge shows that the land ends there."""
    n, S = s['points'], s['size']; off = S * RIM / (1 - 2 * RIM); wide = {**s, 'size': S + 2 * off}; go = lambda a, b: (a + off + (a - b) / max(np.hypot(*(a - b)), 1e-6) * off * 1.1).tolist(); push = lambda p: {**p, 'path': [go(*np.array(p['path'][:2], float)), *[[x + off, y + off] for x, y in p['path']], go(*np.array(p['path'][:-3:-1], float))]}
    wide['roads'] = [push(q) for q in s['roads']]; wide['level'] = [{**q, 'at': [q['at'][0] + off, q['at'][1] + off]} for q in s['level']]
    if s['river']: wide['river'] = push(s['river']); wide['river'].update({'from': s['river']['from'] + (s['river']['from'] - s['river']['to']) * .07, 'to': s['river']['to'] - (s['river']['from'] - s['river']['to']) * .07})
    if s['river'] and s['kind'] in ('mountains', 'hills'): wide['sides'] = side_valleys(wide); s = {**s, 'sides': [{**q, 'path': [[x - off, y - off] for x, y in q['path']]} for q in wide['sides']]}
    k = 257; z = shape(wide, base(wide, k), k)[0]; flow = laid = None; soft = {'mountains': .7, 'hills': .25, 'plain': .2, 'coast': .35, 'dunes': 0}[s['kind']]
    for i, k in enumerate(x for x in (385, 769) if x < n * 2.2):                                                    # then gullies, from coarse to fine
        m = wide['size'] / (k - 1); z = resize(z, k)
        if s['erosion'] and s['kind'] != 'dunes': z = z + fbm(k, 24 * 2 ** i, 3, s['seed'] + 10 + i, .5, .4, True) * [7, 3][i] * soft * smooth(.08, .5, slope(z, m)); z, f, l = rain(z, m, [1.0, .45][i] * s['erosion'] * (.3 if s['kind'] in ('hills', 'plain', 'coast') else .8), s['seed'] + i); flow = f if flow is None else resize(flow, k) * .6 + f; laid = l if laid is None else resize(laid, k) + l
        z = slide(z, m, {'dunes': 33, 'hills': 34, 'plain': 30, 'coast': 40}.get(s['kind'], 44), 14)
    if flow is None: flow = laid = np.zeros_like(z)
    z = resize(z, n, RIM); top = float(z.max()); knee = s['low'] + (s['high'] - s['low']) * .7                    # the peaks end where the sheet says
    if s['kind'] in ('mountains', 'hills') and top > s['high'] > knee: z = np.where(z > knee, knee + (z - knee) * (s['high'] - knee) / (top - knee), z)
    flow, laid = np.maximum(resize(flow, n, RIM), 0), np.maximum(resize(laid, n, RIM), 0); m = s['size'] / (n - 1); steep = slope(z, m)
    fine = fbm(n, min(64, n // 16), 4, s['seed'] + 9, .55, .3, True) - .5; z = z + fine * (.25 + 2 * smooth(.5, 1.1, steep)) * (0.15 if s['kind'] == 'dunes' else 1) * min(1, 4 / m + .4); z = slide(z, m, {'dunes': 33, 'hills': 40, 'plain': 35}.get(s['kind'], 52), 14); s = {**s, 'roads': [{**q, 'path': find_way(z, m, q['path'], near(s['river']['path'], n, S, 60)[0] if s['river'] else None)} if q.get('look', 1) else q for q in s['roads']]}; z, made = shape(s, z, n, True)
    if s['river'] or s['kind'] == 'plain': z = z + fbm(n, max(8, round(S / 45)), 3, s['seed'] + 71) * 1.1 * (1 - smooth(.05, .3, slope(z, m))) * (smooth(20, 60, made['river'][0]) if s['river'] else 1) * calm_near(made, z)       # no floor is a table
    made['paths'] = {'river': s['river']['path'] if s['river'] else None, 'roads': [q['path'] for q in s['roads']], 'streams': [C[::4].tolist() for _, _, C in made.get('streams', [])]}; return z, flow, laid, made


def calm_near(made, z):
    k = np.ones_like(z)
    for D, q, _, _ in made.get('roads', []): k = np.minimum(k, smooth(q['width'], q['width'] * 4, D))
    return k


def ground(s, z, flow, laid, made):
    """What lies where. Four shares that add up to one, plus wetness and where trees may grow."""
    n = len(z); m = s['size'] / (n - 1); steep = np.degrees(np.arctan(blur(slope(z, m), 1))); rough = fbm(n, 32, 4, s['seed'] + 20) * 9; rock = smooth(33, 44, steep + rough) if s['kind'] != 'dunes' else np.zeros_like(z); high = z + rough * 4
    snow = smooth(s['snow'] - 15, s['snow'] + 25, high) * (1 - smooth(42, 55, steep + rough)); loose = smooth(25, 33, steep + rough) * .9; loose = np.maximum(loose, smooth(s['treeline'] - 20, s['treeline'] + 60, high) * .8) if s['kind'] != 'dunes' else np.ones_like(z)
    wet = smooth(.55, 1., np.log1p(flow) / max(np.percentile(np.log1p(flow), 99.5), 1e-6)) * (1 - rock * .5); water = np.zeros_like(z); road = np.zeros_like(z)
    if 'river' in made: D, bed = made['river']; half = s['river']['width'] / 2; water = ((D < half * 1.6) & (z < bed)).astype('f4'); loose = np.maximum(loose, 1 - smooth(half * 1.2, half * 2.6, D)); wet = np.maximum(wet, 1 - smooth(half, half * 3, D))
    for d, half2, _ in made.get('streams', []): loose = np.maximum(loose, .9 * (1 - smooth(half2, half2 * 2.6, d))); wet = np.maximum(wet, 1 - smooth(half2, half2 * 4, d)); water = np.maximum(water, d < half2 * .7)
    if s['kind'] == 'coast': water = np.maximum(water, z < 0); loose = np.maximum(loose, 1 - smooth(2, 5, z))
    for D, q, _, _ in made.get('roads', []): road = np.maximum(road, 1 - smooth(q['width'] * .45, q['width'] * .65 + m * .3, D))
    loose = loose * (1 - rock) * (1 - snow); rock = rock * (1 - snow); grass = (1 - rock - snow - loose).clip(0, 1); clump = smooth(-.12, .3, fbm(n, max(4, round(s['size'] / 160)), 3, s['seed'] + 30)); wood = grass * clump * (1 - smooth(26, 34, steep)) * (1 - smooth(s['treeline'] - 50, s['treeline'], high)) * (1 - road) * (1 - smooth(.0, .3, water.astype('f4')))
    for q, _ in made.get('level', []): t = np.arange(n) * m; X, Y = np.meshgrid(t, t); wood *= smooth(q['radius'] * .9, q['radius'] * 1.5, np.hypot(X - q['at'][0], Y - q['at'][1]))
    for D, q, _, _ in made.get('roads', []): wood *= smooth(q['width'], q['width'] * 2.5, D)
    if s['kind'] == 'dunes': wood *= 0
    return {'rock': rock, 'loose': loose, 'grass': grass, 'snow': snow, 'wet': wet, 'road': road, 'water': water.astype('f4'), 'wood': wood}


def trees(s, z, G, apart=6.5):
    n = len(z); m = s['size'] / (n - 1); r = np.random.default_rng(s['seed'] + 40); k = int(s['size'] / apart); x, y = np.meshgrid(np.arange(k), np.arange(k)); x, y = ((x + r.uniform(.05, .95, x.shape)) * apart).ravel(), ((y + r.uniform(.05, .95, y.shape)) * apart).ravel(); i, j = (x / m).astype(int).clip(0, n - 1), (y / m).astype(int).clip(0, n - 1); keep = r.random(len(x)) < G['wood'][j, i] * .85
    return np.c_[x, y, z[j, i], r.lognormal(0, .28, len(x)).clip(.45, 1.7), r.uniform(0, 360, len(x))][keep]


def light(z, m, sun):
    L = np.array(sun, float); L /= np.linalg.norm(L); gy, gx = np.gradient(z, m); d = np.maximum((-gx * L[0] - gy * L[1] + L[2]) / np.sqrt(gx ** 2 + gy ** 2 + 1), 0); n = len(z); lit = np.ones_like(z); flat = math.hypot(L[0], L[1]); X, Y = np.meshgrid(np.arange(n), np.arange(n))
    for q in np.geomspace(1.5, n * .5, 40): i, j = (X + L[0] / flat * q).round().astype(int), (Y + L[1] / flat * q).round().astype(int); ok = (i >= 0) & (i < n) & (j >= 0) & (j < n); h = np.where(ok, z[j.clip(0, n - 1), i.clip(0, n - 1)], -1e9); ray = z + q * m * L[2] / flat; lit = np.minimum(lit, 1 - smooth(-.3 * m, .6 * m + q * m * .01, h - ray))
    return d * lit, .5 + .5 / np.sqrt(gx ** 2 + gy ** 2 + 1)


def paint(s, z, G, T=None):
    """Colour of the ground, already in light, and the height with trees on it."""
    n = len(z); m = s['size'] / (n - 1); v = fbm(n, 48, 4, s['seed'] + 60, .6)[..., None]; w = fbm(n, 6, 4, s['seed'] + 61)[..., None]; C = lambda *c: np.array(c, 'f4'); sand = s['kind'] in ('dunes', 'coast')
    col = G['rock'][..., None] * C(.155, .14, .125) * (1 + v * .7) * (1 + .22 * np.sin(z / 5.5 + v[..., 0] * 9))[..., None] + G['loose'][..., None] * (C(.50, .37, .23) if sand else C(.25, .22, .18)) * (1 + v * .5) + G['grass'][..., None] * (C(.105, .125, .045) + w * C(.06, .02, .0)) * (1 + v * .6) + G['snow'][..., None] * C(.8, .83, .88)
    col = col * (1 - .4 * G['wet'][..., None]); col = col * (1 - G['road'][..., None]) + C(.27, .235, .19) * (1 + v * .3) * G['road'][..., None]; tall = z.copy()
    if T is not None and len(T): i, j = (T[:, 0] / m).round().astype(int).clip(0, n - 1), (T[:, 1] / m).round().astype(int).clip(0, n - 1); np.maximum.at(tall, (j, i), T[:, 2] + 13 * T[:, 3]); on = tall > z + 1; col[on] = C(.032, .05, .022) * (1 + v[on] * 1.2)
    d, a = light(tall, m, s['sun']); lit = col * (d[..., None] * C(1.0, .9, .74) * 2.5 + a[..., None] * C(.42, .52, .70) * .62); W = G['water'] > .5; lit[W] = C(.10, .16, .20) * (1 + v[W] * .15); return lit, tall


def see(s, col, tall, z, at, to, eye=1.7, fov=62, W=1280, H=640):
    n = len(z); m = s['size'] / (n - 1); at, to = np.array(at, float), np.array(to, float); f = to - at; f /= max(np.hypot(*f), 1e-6); right = np.array([-f[1], f[0]]); px = lambda P: (P / m).clip(0, n - 1.001)
    def read(Z, X, Y): i, j = X.astype(int), Y.astype(int); a, b = (X - i), (Y - j); a, b = (a[..., None], b[..., None]) if Z.ndim == 3 else (a, b); return Z[j, i] * (1 - a) * (1 - b) + Z[j, i + 1] * a * (1 - b) + Z[j + 1, i] * (1 - a) * b + Z[j + 1, i + 1] * a * b
    P = px(at); e = float(read(z, *np.array(P)[:, None])[0]) + eye; k = W / 2 / math.tan(math.radians(fov / 2)); q = np.geomspace(1.2, s['size'] * 1.45, 900)[:, None]; u = (np.arange(W) - W / 2 + .5) / k; X, Y = at[0] + q * (f[0] + right[0] * u), at[1] + q * (f[1] + right[1] * u); inside = (X >= 0) & (X <= s['size']) & (Y >= 0) & (Y <= s['size']); h = np.where(inside, read(tall, px(X), px(Y)), -1e9)
    row = np.maximum.accumulate((h - e) / q * k, 0); far = q * np.sqrt(1 + u * u); L = np.array(s['sun'], float); L /= np.linalg.norm(L); up = (H * .46 - np.arange(H)); sky = smooth(-40, H * .5, up)[:, None, None] * np.array([.16, .30, .55]) + (1 - smooth(-40, H * .5, up))[:, None, None] * np.array([.62, .68, .72]); im = np.broadcast_to(sky, (H, W, 3)).copy(); haze = np.array([.56, .63, .70])
    for c in range(W):
        i = np.searchsorted(row[:, c], up[::-1])[::-1]; hit = i < len(q); i = i[hit]; g = 1 - np.exp(-(far[i, c] / 3800) ** 1.1); im[hit, c] = read(col, px(X[i, c]), px(Y[i, c])) * (1 - g[:, None]) + haze * g[:, None]
    return picture(im)


def picture(im): x = np.clip(im * 1.05, 0, None); x = x * (2.51 * x + .03) / (x * (2.43 * x + .59) + .14); return Image.fromarray((np.clip(x, 0, 1) ** (1 / 2.2) * 255 + .5).astype('u1'))


def viewpoints(s):
    S = s['size']; V = []
    if s['level']: a = np.array(s['level'][0]['at'], float); c = np.array([S / 2, S / 2]); d = c - a if np.hypot(*(c - a)) > S * .1 else np.array([.3, -1.]) * S; V.append((a, a + d, 1.7))
    if s['roads']: C = curve(s['roads'][0]['path']); V.append((C[len(C) // 5], C[len(C) // 5 + 40 if len(C) > 220 else -1], 1.7))
    if s['river']: C = curve(s['river']['path']); i = int(len(C) * .8); V.append((C[i], C[max(i - 60, 0)], 9))                                          # above the river, looking up the valley
    while len(V) < 3: i = len(V); V.append((np.array([S * (.25 + .25 * i), S * .8]), np.array([S * .5, S * .3 + S * .12 * i]), 1.7))
    return V[:3]


def store(s, D, z, G, T, made):
    with open(os.path.join(D, 'paths.json'), 'w', encoding='utf-8', newline='\n') as h: json.dump(made['paths'], h)
    os.makedirs(os.path.join(D, 'tiles'), exist_ok=True); n = len(z); lo, hi = math.floor(z.min() - 1), math.ceil(z.max() + 1); u = np.round((z - lo) / (hi - lo) * 65535).astype('u2'); Image.fromarray(u).save(os.path.join(D, 'height.png')); k = (n - 1) // s['tiles']; b = lambda x: (np.clip(x, 0, 1) * 255 + .5).astype('u1'); masks = {'ground': np.dstack([b(G[x]) for x in ('rock', 'loose', 'grass', 'snow')]), 'extra': np.dstack([b(G[x]) for x in ('wet', 'road', 'water', 'wood')])}
    for name, a in masks.items(): Image.fromarray(a, 'RGBA').save(os.path.join(D, name + '.png'))
    if s['tiles'] > 1:
        for y in range(s['tiles']):
            for x in range(s['tiles']): cut = np.s_[y * k:(y + 1) * k + 1, x * k:(x + 1) * k + 1]; Image.fromarray(u[cut]).save(os.path.join(D, 'tiles', f'height_x{x}_y{y}.png')); [Image.fromarray(a[cut], 'RGBA').save(os.path.join(D, 'tiles', f'{q}_x{x}_y{y}.png')) for q, a in masks.items()]
    with open(os.path.join(D, 'trees.csv'), 'w', encoding='utf-8', newline='\n') as h: h.write('x,y,height,scale,turn\n' + ''.join(f'{a:.2f},{c:.2f},{e:.2f},{f:.2f},{g:.0f}\n' for a, c, e, f, g in T))
    m = s['size'] / (n - 1); info = {'metres_per_point': m, 'low': lo, 'high': hi, 'height': 'low + value / 65535 * (high - low), metres', 'ground.png': 'red rock, green loose stone or sand, blue grass and soil, alpha snow', 'extra.png': 'red wet, green road, blue water, alpha woods', 'trees.csv': 'x and y in metres from the north west corner', 'unreal': {'scale_xy': m * 100, 'scale_z': round((hi - lo) * 100 / 512, 4), 'middle_z_cm': (hi + lo) * 50, 'points_that_fit': [505, 1009, 2017, 4033, 8129]}}
    with open(os.path.join(D, 'info.json'), 'w', encoding='utf-8', newline='\n') as h: json.dump(info, h, indent=1)


def fetch(D):
    try:
        with open(os.path.join(D, 'info.json'), encoding='utf-8') as h: I = json.load(h)
        z = np.asarray(Image.open(os.path.join(D, 'height.png'))).astype('f4') / 65535 * (I['high'] - I['low']) + I['low']; a, b = (np.asarray(Image.open(os.path.join(D, x + '.png'))).astype('f4') / 255 for x in ('ground', 'extra')); T = np.loadtxt(os.path.join(D, 'trees.csv'), delimiter=',', skiprows=1, ndmin=2) if os.path.getsize(os.path.join(D, 'trees.csv')) > 40 else np.zeros((0, 5))
    except OSError: sys.exit('the land isn\'t made yet:  land.py make')
    return z, dict(zip(('rock', 'loose', 'grass', 'snow', 'wet', 'road', 'water', 'wood'), [*np.moveaxis(a, 2, 0), *np.moveaxis(b, 2, 0)])), T


def check(s, D):
    z, G, T = fetch(D); n = len(z); m = s['size'] / (n - 1); bad, told = [], []; at = lambda C: z[(C[:, 1] / m).round().astype(int).clip(0, n - 1), (C[:, 0] / m).round().astype(int).clip(0, n - 1)]
    with open(os.path.join(D, 'paths.json'), encoding='utf-8') as h: W = json.load(h)
    s = {**s, 'roads': [{**q, 'path': p} for q, p in zip(s['roads'], W['roads'])]}
    if n != s['points']: sys.exit('the sheet has changed since:  land.py make')
    if s['tiles'] > 1:
        t = lambda x, y: np.asarray(Image.open(os.path.join(D, 'tiles', f'height_x{x}_y{y}.png'))).astype(int); gap = max([np.abs(t(x, y)[:, -1] - t(x + 1, y)[:, 0]).max() for y in range(s['tiles']) for x in range(s['tiles'] - 1)] + [np.abs(t(x, y)[-1] - t(x, y + 1)[0]).max() for y in range(s['tiles'] - 1) for x in range(s['tiles'])]); told.append(f'{s["tiles"] ** 2} tiles, largest gap {gap}'); bad += ['tiles don\'t meet'] if gap else []
    steep = np.degrees(np.arctan(slope(z, m))); told.append(f'slopes: half of the land under {np.median(steep):.0f} degrees, 1% above {np.percentile(steep, 99):.0f}'); bad += ['more than 1% is steeper than 65 degrees. Stretched ground shows there, use cliff models or a lower "high"'] if np.percentile(steep, 99) > 65 else []
    if s['river']: h = at(curve(s['river']['path'])); up = np.maximum(h - np.minimum.accumulate(h), 0).max(); told.append(f'river falls {h[0] - h[-1]:.0f} m'); bad += [f'the river runs {up:.1f} m uphill'] if up > .4 + .1 * m or h[0] <= h[-1] else []
    for i, q in enumerate(s['roads'], 1):
        C = curve(q['path'], 10); h = at(C); g = np.abs(np.diff(h)) / np.maximum(np.hypot(*np.diff(C, axis=0).T), 1)
        if s['river']:                                                                   # over the river the road needs a bridge, the ground there doesn't count
            R = curve(s['river']['path']); over = np.array([np.hypot(*(R - c).T).min() for c in C]) < s['river']['width'] * 1.7; g = np.where(over[1:] | over[:-1], 0, g); cross = [C[k] for k in np.flatnonzero(over) if not over[k - 1] or not k]; told += [f'road {i} needs a bridge at {c[0]:.0f}, {c[1]:.0f}' for c in cross]
        g = np.convolve(g, np.ones(3) / 3, 'valid'); told.append(f'road {i}: steepest {g.max():.0%}'); bad += [f'road {i} climbs {g.max():.0%}, more than {q.get("steepest", .1) + .04:.0%}. Give it more bends'] if g.max() > q.get('steepest', .1) + .04 else []
    for q in s['level']: t = np.arange(n) * m; X, Y = np.meshgrid(t, t); p = steep[np.hypot(X - q['at'][0], Y - q['at'][1]) < q['radius'] * .7]; told.append(f'{q.get("name", "level place")}: {np.percentile(p, 90):.0f} degrees'); bad += [f'{q.get("name", "level place")} isn\'t level: {np.percentile(p, 90):.0f} degrees'] if np.percentile(p, 90) > 6 else []
    told.append(f'{len(T):,} trees' if len(T) else 'no trees'); told.append('ground: ' + ', '.join(f'{k} {G[k].mean():.0%}' for k in ('rock', 'loose', 'grass', 'snow'))); print('\n'.join(told)); print('\n'.join('WRONG: ' + x for x in bad) if bad else 'all in order'); return bool(bad)


def main():
    sys.stdout.reconfigure(encoding='utf-8'); p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('do', choices=['example', 'make', 'check', 'view']); p.add_argument('sheet'); p.add_argument('--from', dest='at'); p.add_argument('--to'); p.add_argument('--eye', type=float, default=1.7); p.add_argument('--fov', type=float, default=62); p.add_argument('--out'); a = p.parse_args(); D = os.path.dirname(os.path.abspath(a.sheet))
    if a.do == 'example':
        if os.path.exists(a.sheet): sys.exit(f'{a.sheet} exists already')
        os.makedirs(D, exist_ok=True)
        with open(a.sheet, 'w', encoding='utf-8', newline='\n') as h: json.dump(EXAMPLE, h, indent=1)
        print(f'{a.sheet}: change it, then  land.py make'); return 0
    s = load(a.sheet)
    if a.do == 'check': return check(s, D)
    if a.do == 'make': z, flow, laid, made = make(s); G = ground(s, z, flow, laid, made); T = trees(s, z, G); store(s, D, z, G, T, made)
    else: z, G, T = fetch(D)
    k = min(len(z), 1009); small = lambda x: resize(x, k); Z = small(z); col, tall = paint(s, Z, {q: small(v) for q, v in G.items()}, T)
    if a.do == 'view':
        if not a.at or not a.to: sys.exit('--from x,y and --to x,y, in metres')
        out = a.out or os.path.join(D, 'view_here.jpg'); see(s, col, tall, Z, [float(x) for x in a.at.split(',')], [float(x) for x in a.to.split(',')], a.eye, a.fov).save(out, quality=90); print(out); return 0
    picture(col).save(os.path.join(D, 'above.jpg'), quality=90); [see(s, col, tall, Z, f, t, e).save(os.path.join(D, f'view{i}.jpg'), quality=90) for i, (f, t, e) in enumerate(viewpoints({**s, 'roads': [{**q, 'path': p} for q, p in zip(s['roads'], made['paths']['roads'])]}), 1)]; print(f'{D}: height.png, tiles, ground.png, extra.png, trees.csv, paths.json (river, roads, streams), info.json. Now look at above.jpg and view1 to view3.jpg'); return check(s, D)


if __name__ == '__main__': sys.exit(main())
