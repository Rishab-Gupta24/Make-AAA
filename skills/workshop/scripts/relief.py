#!/usr/bin/env python3
"""Bumps and ridges for walls and wood, with real measurements. Your own work, free to use. Needs numpy and Pillow.

  relief.py brick   out/wall     bricks each at its own height, worn edges, creases, deep gritty joints
  relief.py plaster out/wall     plaster with trowel waves and cracks, broken off in places down to the brick
  relief.py boards  out/wood     boards that cup and gape, raised grain, knots, drying cracks, nails
  relief.py timber  out/post     one grown piece for posts and beams: hewn marks, grain, long deep cracks. Grain runs upwards

  --age 0..1     new to very old (0.5)       --colour .45,.17,.10   main colour, plain light values 0 to 1
  --size 2048    pixels                      --seed 1               another wall of the same kind
  --cover 0.75   plaster: how much of it is still there
Writes <out>_H.png (height, 16 bit), _N.png (bumps, green up as in OpenGL; --dx for Unreal), _D.png (colour), _ARM.png (hollows, roughness, metal)
and <out>.json with the real size of the picture and the depth in metres. All seamless.
A picture alone stays flat at the outline. relief_mesh.py turns the height into real shape."""
import argparse, json, os, sys
from concurrent.futures import ThreadPoolExecutor
try:
    import numpy as np
    from PIL import Image
except ImportError as e: sys.exit(f'This needs numpy and Pillow ({e.name} is missing). Install them with:  python -m pip install numpy pillow')
MM = .001; POOL = ThreadPoolExecutor(min(8, os.cpu_count() or 4))


def pn(u, v, nx, ny, r):
    """Seamless noise, nx by ny cells over the picture, about -1 to 1. Rows are shared out to all cores."""
    a = r.uniform(0, 2 * np.pi, (ny, nx)).astype('f4'); gx, gy = np.cos(a), np.sin(a); u, v = np.broadcast_arrays(np.asarray(u, 'f4'), np.asarray(v, 'f4')); out = np.empty(u.shape, 'f4'); f = lambda t: t * t * t * (t * (t * 6 - 15) + 10)
    def rows(k):
        x, y = u[k] * np.float32(nx), v[k] * np.float32(ny); i, j = np.floor(x), np.floor(y); p, q = x - i, y - j; i, j = i.astype('i4') % nx, j.astype('i4') % ny; I, J = (i + 1) % nx, (j + 1) % ny; d = lambda b, a, bb, aa: gx[b, a] * (p - aa) + gy[b, a] * (q - bb); s, t = f(p), f(q); top = d(j, i, 0, 0); top += (d(j, I, 0, 1) - top) * s; low = d(J, i, 1, 0); low += (d(J, I, 1, 1) - low) * s; out[k] = (top + (low - top) * t) * np.float32(1.5)
    list(POOL.map(rows, [slice(k, k + 64) for k in range(0, len(u), 64)])); return out


def fbm(u, v, nx, ny, r, o=4, g=.5): return sum(pn(u, v, nx * 2 ** k, ny * 2 ** k, r) * g ** k for k in range(o)) / sum(g ** k for k in range(o))
NOISE, FBM = pn, fbm
def step(a, b, x): t = ((x - a) / (b - a)).clip(0, 1); return t * t * (3 - 2 * t)
def mix(a, b, t): t = t[..., None]; return a * (1 - t) + b * t


def brick(U, V, a, r):
    """Flemish bond, 215 x 65 mm, joints of 10 mm. A corner of a building at 0 falls into the middle of a brick in every row."""
    k = a.wide; pn = lambda u, v, nx, ny, r: NOISE(u, v, nx * k, ny * k, r); fbm = lambda u, v, nx, ny, r, o=4, g=.5: FBM(u, v, nx * k, ny * k, r, o, g); W = 1.35 * k; P, R = .3375, .075; x, y = U * W + .5 * P, V * W; y = y + 1.6 * MM * pn(U, V, 5, 4, r); row = np.floor(y / R).astype(int); n = row % (18 * k); x = x + (row % 2) * P / 2 + 1.6 * MM * pn(U, V, 6, 14, r); per = np.floor(x / P).astype(int); f = x - per * P; long = (f > P / 2 - .1125) & (f < P / 2 + .1125); f0 = np.where(long, f - P / 2, np.where(f > P / 2, f - P, f)); idx = np.where(long, per * 2 + 1, np.where(f > P / 2, per * 2 + 2, per * 2)) % (8 * k)
    hx = np.where(long, .1075, .05125); hy = .0325; t = lambda lo, hi: r.uniform(lo, hi, (18 * k, 8 * k))[n, idx].astype('f4'); fy = y - row * R - R / 2
    worn = (.5 + 3.5 * a.age) * MM; edge = np.minimum(hx - np.abs(f0) - t(-1, 2.5) * MM, hy - np.abs(fy) - t(-1, 2) * MM); corner = np.hypot((np.abs(f0) - hx + .012).clip(0), (np.abs(fy) - hy + .012).clip(0)); edge = np.minimum(edge, .012 - corner)
    chip = pn(U, V, 50, 50, r); edge = edge - worn * (.6 + fbm(U, V, 40, 40, r, 3)) - 14 * MM * a.age * (chip - .55).clip(0) * (t(0, 1) > .45); body = step(-.5 * MM, (2.5 + 3 * a.age) * MM, edge)
    crease = (1 - np.abs(fbm(U + .013 / k * pn(U, V, 20, 20, r), V, 13, 30, r, 3)) * 5).clip(0) * step(-.2, .5, pn(U, V, 9, 14, r)); pits = (fbm(U, V, 150, 150, r, 2) - .32).clip(0) * 4; rough = fbm(U, V, 60, 60, r, 4)
    face = 10 * MM + t(-1, 1) * (1 + 3 * a.age) * MM + f0 / .1 * t(-1.6, 1.6) * MM + fy / .03 * t(-1.4, 1.4) * MM + rough * 1.5 * MM - crease * (1.2 + 2.4 * a.age) * MM - pits * 1.6 * MM
    grit = fbm(U, V, 170, 170, r, 2); joint = 1.5 * MM + 1.6 * MM * fbm(U, V, 24, 24, r, 3) + 1.3 * MM * grit - 6 * MM * a.age * (pn(U, V, 9, 9, r) - .3).clip(0) + 2.2 * MM * step(9 * MM, 0, -edge); H = joint * (1 - body) + face * body
    c = np.array(a.colour or (.42, .135, .07)); tone = t(.62, 1.25)[..., None]; hue = t(-1, 1)[..., None] * np.array([.035, .012, .006]); burnt = ((t(0, 1) > .9) * (.45 + .4 * step(-.2, .4, pn(U, V, 14, 20, r))))[..., None]; b = (c * tone + hue).clip(.02, 1); b = b * (1 - burnt) + np.array([.035, .03, .032]) * burnt; b = b * (1 + .5 * rough[..., None]) * (1 - .55 * crease[..., None]) * (1 - .45 * pits[..., None].clip(0, 1))
    m = np.array([.25, .225, .19]) * (1 + .45 * grit + .25 * fbm(U, V, 8, 8, r, 3))[..., None]; lime = step(.42, .7, fbm(U, V, 11, 11, r, 4)) * a.age * .5; D = mix(m, b, body); D = mix(D, np.array([.55, .52, .47]) * np.ones_like(D), lime * body); return H, D.clip(.01, .9), (.88 - .1 * body + .1 * rough).clip(.5, 1), W


def plaster(U, V, a, r):
    H, D, R, W = brick(U, V, a, r); n = fbm(U, V, 5, 5, r, 6, .55); cut = np.quantile(n, a.cover); inside = (cut - n) * .6; layer = step(0, .008, inside)                  # broken edge
    wave = 2.2 * MM * fbm(U, V, 8, 10, r, 3) + .8 * MM * pn(U, V + .03 * pn(U, V, 5, 5, r), 13, 34, r) + .35 * MM * fbm(U, V, 200, 200, r, 2); w = fbm(U, V, 6, 6, r, 3) * .03; near = np.abs(fbm(U + w, V - w, 7, 7, r, 2)); crack = (1 - near / .008).clip(0) * step(.0, .35, pn(U, V, 7, 7, r)); lift = 3 * MM * step(.035, 0, inside)
    P = 19 * MM + wave - crack * 3 * MM + lift; c = np.array(a.colour or (.50, .44, .34)); d = c * (1 + .28 * fbm(U, V, 3, 3, r, 5) + .1 * fbm(U, V, 90, 90, r, 2))[..., None]; d = d * (1 - .7 * crack[..., None]) * (1 - .3 * step(.03, 0, inside)[..., None]); edge = step(0, .5, layer) * step(1, .6, layer)
    D = mix(D * .85 + .06, d, layer); D = mix(D, np.array([.56, .52, .46]) * np.ones_like(D), edge * .7); return H * (1 - layer) + P * layer, D.clip(.01, .9), R * (1 - layer) + (.82 + .1 * wave / (3 * MM)) * layer, W


def wood(L, C, l, c, k, a, r, knots):
    """Grain along l, across c, both in metres; seamless over L and C. k: number of the board, so each has its own rings. Returns height in mm, dark lines, cracks."""
    u, v = l / L, c / C; ring = c * 260 + 2.6 * fbm(u, v, 2, 6, r, 3) + k * 3.7; q = 0
    for _ in range(knots):
        kl, kc, s = r.uniform(0, L), r.uniform(0, C), r.uniform(.006, .017); dl = (l - kl + L / 2) % L - L / 2; dc = (c - kc + C / 2) % C - C / 2; d = np.hypot(dl / 2.2, dc); ring = ring + np.tanh(dc / s * 1.3) * 4 * np.exp(-(d / (s * 1.6)) ** 2); q = np.maximum(q, step(s, s * .6, np.hypot(dl / 1.25, dc)))
    late = .5 + .5 * np.sin(2 * np.pi * ring); late = late ** 2.2; fibre = fbm(u, v, 5, int(C * 700), r, 2, .6); w = c / C + .004 * fbm(u, v, 3, 5, r, 3); ny = max(8, int(C * 95)); cr = np.abs(pn(u, w, 3, ny, r)); where = step(.12, .5, pn(u, v, 4, max(4, int(C * 34)), r)); crack = (1 - cr / .075).clip(0) * where
    return (.35 + 1.5 * a.age) * late + .45 * fibre + 1.8 * q * (.4 + .6 * a.age) - (2 + 7 * a.age) * crack, late, crack, q, fibre


def wood_colour(a, base, late, crack, q, fibre, tone, U, V, r):
    c = np.array(a.colour or base); grey = np.array([.27, .25, .225]); along, over = (V, U) if a.kind == 'timber' else (U, V); g = lambda n, m, o: fbm(along, over, n, m, r, o) if a.kind != 'timber' else fbm(over, along, m, n, r, o); streak = g(2, 40, 4); old = (step(-.45, .45, .55 * g(2, 14, 4) + .6 * streak + .35 * fbm(U, V, 3, 3, r, 2)) * a.age * .8)[..., None]; d = c * tone[..., None]; d = d * (1 - old) + grey * tone[..., None] * old; d = d * (1.18 - .5 * late + .3 * fibre + .7 * streak)[..., None]; d = mix(d, d * .35, q); return mix(d, np.array([.02, .015, .012]) * np.ones_like(d), (crack * 1.3).clip(0, 1)).clip(.008, .9)


def boards(U, V, a, r):
    W, B = 1.6, .16; x, y = U * W, V * W; row = np.floor(y / B).astype(int) % 10; t = lambda lo, hi: r.uniform(lo, hi, 10)[row].astype('f4'); fy = y % B - B / 2; end = t(0, W); has = t(0, 1) < .6; dx = (x - end + W / 2) % W - W / 2; h, late, crack, q, fibre = wood(W, W, (x + t(0, W)) % W, y, row, a, r, 16)
    gap = B / 2 - np.abs(fy) - (.8 + 2.2 * a.age) * MM * (1 + .7 * pn(U, V, 5, 20, r)) - t(0, 1.6) * MM; edge = np.where(has, np.minimum(gap, np.abs(dx) - 1.8 * MM), gap) - .9 * MM * fbm(U, V, 30, 60, r, 2); body = step(0, 4 * MM, edge); cup = (np.abs(fy) / (B / 2)) ** 2 * t(-1, 2.6) * (.5 + a.age)
    nail = np.full(U.shape, 9.)
    for s in (-1, 1): nail = np.where(has, np.minimum(nail, np.minimum(np.hypot(dx - .028, fy - s * .045), np.hypot(dx + .028, fy - s * .045))), nail)
    dent = step(6.5 * MM, 4 * MM, nail); head = step(4 * MM, 3.4 * MM, nail); H = (16 + h + cup + t(-1, 1) * (1 + 3 * a.age) + np.where(has, np.sign(dx) * (.5 - np.abs(dx) / W) * t(-3, 3), 0) - 1.6 * dent + 1.2 * head) * MM; D = wood_colour(a, (.27, .15, .075), late, crack, q, fibre, t(.72, 1.22), U, V, r); rust = step(.03, 0, nail) * step(-.02, .03, (V * W * 0 + fy * 0 + .02)); D = mix(D, D * np.array([.55, .4, .32]), rust * .55); D = mix(D, np.array([.12, .07, .05]) * np.ones_like(D), head)
    return H * body - 2 * MM * (1 - body), D * (.12 + .88 * body[..., None]), (.86 - .16 * late * body).clip(.3, 1), W


def timber(U, V, a, r):
    """V runs along the grain (up), U around the post."""
    W = 1.0; h, late, crack, q, fibre = wood(W, W, V * W, U * W, 0, a, r, 7); nx, ny = 11, 9; ju, jv = r.uniform(-.35, .35, (2, ny, nx)); best = np.full(U.shape, 9.); x, y = U * nx, V * ny; i, j = np.floor(x).astype(int), np.floor(y).astype(int)
    for b in (-1, 0, 1):
        for c in (-1, 0, 1): J, I = (j + b) % ny, (i + c) % nx; best = np.minimum(best, (x - i - c - .5 - ju[J, I]) ** 2 * 1.3 + (y - j - b - .5 - jv[J, I]) ** 2)                    # shallow scallops of the axe
    deep = np.zeros_like(U)
    for _ in range(3):
        c0, s, long = r.uniform(0, 1), r.uniform(0, 1), r.uniform(.45, .8); line = c0 + .012 * pn(U * 0, V, 1, 3, r) + .003 * pn(U * 0, V, 1, 22, r); dv = np.abs((V - s + .5) % 1 - .5) / (long / 2); wide = (1 - dv ** 2).clip(0) * r.uniform(.0022, .0042) * (.4 + 1.2 * a.age); d = np.abs((U - line + .5) % 1 - .5); deep = np.maximum(deep, (1 - d / (wide + 1e-6)).clip(0) ** .6 * (wide > 2e-4))
    H = (22 + h + 3.2 * best.clip(0, 1.2) + 4 * fbm(U, V, 2, 2, r, 2) - (10 + 10 * a.age) * deep) * MM; D = wood_colour(a, (.20, .115, .06), late, np.maximum(crack, deep), q, fibre, 1 + .18 * fbm(U, V, 3, 2, r, 3), U, V, r); return H, D, (.84 - .16 * late).clip(.3, 1), W


def blur(z, n):
    for ax in (0, 1): p = np.concatenate([np.take(z, range(-n, 0), ax), z, np.take(z, range(0, n + 1), ax)], ax); c = np.cumsum(p, ax, dtype='f8'); c = np.concatenate([np.zeros_like(np.take(c, [0], ax)), c], ax); N = z.shape[ax]; z = (np.take(c, range(2 * n + 1, 2 * n + 1 + N), ax) - np.take(c, range(0, N), ax)) / (2 * n + 1)
    return z


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('kind', choices=['brick', 'plaster', 'boards', 'timber']); p.add_argument('out'); p.add_argument('--age', type=float, default=.5); p.add_argument('--colour', default=''); p.add_argument('--size', type=int, default=2048); p.add_argument('--seed', type=int, default=1); p.add_argument('--cover', type=float, default=.75); p.add_argument('--dx', action='store_true'); a = p.parse_args()
    if not 0 <= a.age <= 1 or not .05 <= a.cover <= 1: sys.exit('--age lies between 0 and 1, --cover between 0.05 and 1')
    if not 256 <= a.size <= 8192: sys.exit('--size lies between 256 and 8192')
    if a.colour:
        try: a.colour = [float(x) for x in a.colour.split(',')]; assert len(a.colour) == 3 and 0 <= min(a.colour) and max(a.colour) <= 1
        except (ValueError, AssertionError): sys.exit('--colour needs three numbers between 0 and 1, such as .45,.17,.10')
    a.wide = 2 if a.kind == 'plaster' else 1; r = np.random.default_rng(a.seed); n = a.size; t = ((np.arange(n) + .5) / n).astype('f4'); U, V = np.meshgrid(t, t[::-1]); H, D, R, W = globals()[a.kind](U, V, a, r); lo, hi = float(H.min()), float(H.max()); px = W / n
    ao = np.ones_like(H)
    for s in (2, 6, 18, 45): k = max(1, round(s * MM / px)); ao -= .55 / (1 + s / 14) * ((blur(H, k) - H) / (s * MM * .5)).clip(0, 1)
    ao = ao.clip(.08, 1); gx = (np.roll(H, -1, 1) - np.roll(H, 1, 1)) / (2 * px); gy = (np.roll(H, 1, 0) - np.roll(H, -1, 0)) / (2 * px); N = np.stack([-gx, -gy * (-1 if a.dx else 1), np.ones_like(H)], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True); srgb = np.where(D < .0031308, D * 12.92, 1.055 * np.maximum(D, 1e-6) ** (1 / 2.4) - .055); b8 = lambda x: Image.fromarray((x.clip(0, 1) * 255 + .5).astype('u1'))
    Image.fromarray(((H - lo) / (hi - lo) * 65535 + .5).astype('u2')).save(a.out + '_H.png'); b8(N * .5 + .5).save(a.out + '_N.png'); b8(srgb).save(a.out + '_D.png'); b8(np.stack([ao, R, np.zeros_like(R)], -1)).save(a.out + '_ARM.png'); json.dump({'kind': a.kind, 'size_m': W, 'depth_m': round(hi - lo, 5), 'middle': round(float((np.median(H) - lo) / (hi - lo)), 4), 'age': a.age, 'seed': a.seed, 'normal': 'DirectX' if a.dx else 'OpenGL'}, open(a.out + '.json', 'w'), indent=1)
    print(f'{a.out}: {a.kind}, {W:g} x {W:g} m, {px * 1000:.2f} mm for each pixel, relief {1000 * (hi - lo):.0f} mm deep'); return 0


if __name__ == '__main__': sys.exit(main())
