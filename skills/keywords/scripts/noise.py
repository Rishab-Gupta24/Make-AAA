#!/usr/bin/env python3
"""Makes seamless noise pictures for dirt, wear, cracks and streaks. Your own work, free to use. Needs numpy and Pillow.

  noise.py soft out.png [--size 1024] [--cells 4] [--octaves 5] [--gain 0.5] [--warp 0.25]     clouds, large stains
  noise.py ridge out.png                                                                      veins, creases, dry river lines
  noise.py pebble out.png        noise.py crack out.png                                       cells: round pieces, or the gaps between them
  noise.py streak out.png                                                                     lines downwards: water, rust, brushing
  noise.py pack out.png                                                                       four in one: red soft, green fine grain, blue cracks, alpha streaks

  --cut 0.55 0.7    everything below the first value black, above the second white: from grey fog to stains. --cover 0.25 finds both for you
  --normal 2        writes <name>_N.png too, bumps of this strength (green up as in OpenGL, --dx for Unreal)
  --look            writes <name>_look.jpg: 3 x 3 tiles, so a seam or a repeat shows itself
Bring it in as plain data (sRGB off)."""
import argparse, os, sys
try:
    import numpy as np
    from PIL import Image
except ImportError as e: sys.exit(f'This needs numpy and Pillow ({e.name} is missing). Install them with:  python -m pip install numpy pillow')


def perlin(x, y, n, r):
    a = r.uniform(0, 2 * np.pi, (n, n)); gx, gy = np.cos(a), np.sin(a); x, y = x * n, y * n; i, j = np.floor(x).astype(int), np.floor(y).astype(int); u, v = x - i, y - j; f = lambda t: t * t * t * (t * (t * 6 - 15) + 10)
    d = lambda a, b: gx[(j + b) % n, (i + a) % n] * (u - a) + gy[(j + b) % n, (i + a) % n] * (v - b); s, t = f(u), f(v); return ((d(0, 0) * (1 - s) + d(1, 0) * s) * (1 - t) + (d(0, 1) * (1 - s) + d(1, 1) * s) * t) * 1.5


def fbm(x, y, a, r, ridge=False):
    out, amp, n, total = 0, 1., a.cells, 0
    for _ in range(a.octaves): p = perlin(x, y, n, r); out = out + amp * ((1 - np.abs(p) * 2) if ridge else p); total += amp; amp *= a.gain; n *= 2
    return out / total


def cells(x, y, n, r):
    p = r.uniform(0, 1, (n, n, 2)); x, y = x * n, y * n; i, j = np.floor(x).astype(int), np.floor(y).astype(int); near = np.full(x.shape, 9.); mx, my = near.copy(), near.copy(); edge = near.copy()
    for b in (-2, -1, 0, 1, 2):
        for a in (-2, -1, 0, 1, 2): q = p[(j + b) % n, (i + a) % n]; vx, vy = i + a + q[..., 0] - x, j + b + q[..., 1] - y; d = np.hypot(vx, vy); c = d < near; near, mx, my = np.where(c, d, near), np.where(c, vx, mx), np.where(c, vy, my)
    for b in (-2, -1, 0, 1, 2):                                                        # true distance to the border, so every crack is equally wide
        for a in (-2, -1, 0, 1, 2): q = p[(j + b) % n, (i + a) % n]; vx, vy = i + a + q[..., 0] - x, j + b + q[..., 1] - y; wx, wy = vx - mx, vy - my; far = np.hypot(wx, wy); edge = np.where(far > 1e-6, np.minimum(edge, ((mx + vx) * wx + (my + vy) * wy) / 2 / np.maximum(far, 1e-6)), edge)
    return near, edge


def even(z): lo, hi = np.percentile(z, [.5, 99.5]); return ((z - lo) / max(hi - lo, 1e-9)).clip(0, 1)


def make(kind, a, seed):
    r = np.random.default_rng(seed); t = (np.arange(a.size) + .5) / a.size; x, y = np.meshgrid(t, t)
    if a.warp and kind != 'streak': w = argparse.Namespace(cells=a.cells, octaves=3, gain=.5); dx, dy = fbm(x, y, w, r), fbm(x, y, w, r); n = a.cells * (3 if kind in ('pebble', 'crack') else 1); x, y = x + dx * a.warp / n, y + dy * a.warp / n
    if kind == 'crack': f = argparse.Namespace(cells=min(a.cells * 8, a.size // 16), octaves=2, gain=.5); dx, dy = fbm(x, y, f, r), fbm(x, y, f, r); x, y = x + dx * .06 / a.cells, y + dy * .06 / a.cells    # broken edges, not glass
    if kind == 'soft': return even(fbm(x, y, a, r))
    if kind == 'ridge': return even(fbm(x, y, a, r, True)) ** 2
    if kind == 'grain': g = argparse.Namespace(cells=a.size // 8, octaves=2, gain=.6); return even(fbm(x, y, g, r))
    if kind in ('pebble', 'crack'): near, gap = cells(x, y, a.cells * 3, r); return even(1 - near) if kind == 'pebble' else (1 - gap / .03).clip(0, 1) * (even(perlin(x, y, a.cells, r)) > .35)
    line = np.zeros((a.size, a.size)); rows = np.arange(a.size)[:, None]                 # each streak starts somewhere, runs down and fades
    for _ in range(a.cells * 40): c, s, long, wide = r.integers(a.size), r.integers(a.size), r.uniform(.08, .5) * a.size, r.uniform(.8, 6) * a.size / 1024; w = int(wide * 3) + 2; k = np.arange(-w, w + 1); down = (rows[:, 0] - s) % a.size / long; line[:, (c + k) % a.size] += (np.maximum(1 - down, 0) ** 1.5 * r.uniform(.3, 1))[:, None] * np.exp(-(k / wide) ** 2)[None]
    return line.clip(0, 1)


def cut(z, a):
    if a.cover: hi = np.quantile(z, 1 - a.cover * .7); lo = np.quantile(z, 1 - min(.99, a.cover * 1.3))
    elif a.cut: lo, hi = a.cut
    else: return z
    t = ((z - lo) / max(hi - lo, 1e-6)).clip(0, 1); return t * t * (3 - 2 * t)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('kind', choices=['soft', 'ridge', 'grain', 'pebble', 'crack', 'streak', 'pack']); p.add_argument('out'); p.add_argument('--size', type=int, default=1024); p.add_argument('--cells', type=int, default=4); p.add_argument('--octaves', type=int, default=5); p.add_argument('--gain', type=float, default=.5); p.add_argument('--warp', type=float, default=.25); p.add_argument('--seed', type=int, default=1); p.add_argument('--cut', nargs=2, type=float); p.add_argument('--cover', type=float); p.add_argument('--normal', type=float); p.add_argument('--dx', action='store_true'); p.add_argument('--look', action='store_true'); a = p.parse_args()
    if not 64 <= a.size <= 4096 or a.size & (a.size - 1): sys.exit('--size must be a power of two from 64 to 4096')
    if not 1 <= a.cells <= 64 or not 1 <= a.octaves <= 8 or a.cells * 2 ** (a.octaves - 1) > a.size // 2: sys.exit('too many cells or octaves for this size: the smallest detail would be under two pixels')
    if a.cover is not None and not 0 < a.cover < 1: sys.exit('--cover is a share between 0 and 1')
    base = os.path.splitext(a.out)[0]; os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True); b8 = lambda z: (z * 255 + .5).astype(np.uint8)
    if a.kind == 'pack': C = [make(k, a, a.seed + i) for i, k in enumerate(('soft', 'grain', 'crack', 'streak'))]; im = Image.fromarray(np.dstack([b8(c) for c in C]), 'RGBA'); z = C[0]; show = np.hstack(C)
    else: z = cut(make(a.kind, a, a.seed), a); im = Image.fromarray(b8(z)); show = np.tile(z, (3, 3))
    im.save(a.out); print(f'{a.out}: {a.size} x {a.size}, seamless, {"" if a.kind == "pack" else f"{(z > .5).mean():.0%} bright"}')
    if a.normal: k = a.normal * a.size / 256; dx, dy = (np.roll(z, -1, 1) - np.roll(z, 1, 1)) * k, (np.roll(z, -1, 0) - np.roll(z, 1, 0)) * k; n = np.dstack([-dx, -dy if a.dx else dy, np.ones_like(z)]); n /= np.linalg.norm(n, axis=2, keepdims=True); Image.fromarray(b8(n * .5 + .5)).save(base + '_N.png')
    if a.look: v = Image.fromarray(b8(show)); v.thumbnail((1536, 1536)); v.save(base + '_look.jpg', quality=88)


if __name__ == '__main__': main()
