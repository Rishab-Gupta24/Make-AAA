"""Do bodies have weight, and do people really touch?   python bodies.py scene.csv [--touch "Ann.hand_r=Ben.head@3.2-5.0"] [--box wall:0,0,0,20,300,250] [--ground 0]
One line for each body point and picture, with this header, lengths in cm, height last:
    time,who,part,x,y,z          and if you have them: r (how thick the body is around the point), ground (height of the floor below it)
Parts: head chest hips shoulder elbow hand knee foot toe, the last six with _l and _r. Unreal's own bone names work too (spine_05, pelvis, upperarm_l,
lowerarm_l, hand_l, calf_l, foot_l, ball_l). Write them AFTER foot and hand correction, from the finished pose.
It finds: hanging in the air, sinking in, a body lying on nothing, a pose that would tip over, a fall like a plank or faster than gravity, snapping,
twitching after the end, statues, hands that miss or go through,
people in each other, and arms and legs in walls (--box name:lowest x,y,z,highest x,y,z; as many as you like). It judges physics, not beauty: look at the strip as well."""
import argparse, csv, re, sys
try:
    import numpy as np
except ImportError as e: raise SystemExit(f'This needs the Python package {e.name}. Install it with:  python -m pip install numpy')

SAME = dict(spine_05='chest', spine_04='chest', spine_03='chest', pelvis='hips', upperarm='shoulder', lowerarm='elbow', calf='knee', ball='toe')
THICK = dict(head=9, chest=11, hips=11, shoulder=6, elbow=4.5, hand=3, knee=6, foot=7, toe=3)
SHARE = dict(head=8.1, chest=35.5, hips=24.2, shoulder=1.4, elbow=2.2, hand=1.4, knee=7.3, foot=3.8, toe=.0)      # per cent of the weight at each point, limbs shared between their ends (Winter's tables)
WIDE = dict(chest=15, hips=16)                                             # half the width from side to side: a body on its side is higher than one on its back
G = 981.

def load(f, ground):
    P = {}
    with open(f, encoding='utf-8-sig', newline='') as h:
        rows = csv.DictReader(h); need = {'time', 'who', 'part', 'x', 'y', 'z'}
        if not need <= set(rows.fieldnames or []): raise SystemExit(f'The first line must name: time,who,part,x,y,z. Found: {rows.fieldnames}')
        for w in rows:
            m = re.fullmatch(r'(.+?)(_[lr])?', w['part'].strip().lower()); kind = SAME.get(m[1], m[1])
            if kind not in THICK: continue
            P.setdefault(w['who'].strip(), {}).setdefault(kind + (m[2] or ''), []).append([float(w[k]) for k in ('time', 'x', 'y', 'z')] + [float(w.get('r') or THICK[kind]), float(w.get('ground') or ground)])
    out = {}
    for who, parts in P.items():
        T = sorted({r[0] for r in next(iter(parts.values()))}); A = {}
        for n, L in parts.items():
            L = np.array(sorted(L))
            if len(L) != len(T) or np.abs(L[:, 0] - T).max() > 1e-6: raise SystemExit(f'{who}.{n} has {len(L)} pictures, others have {len(T)}. Every part is needed in every picture')
            A[n] = L[:, 1:]
        lack = {'head', 'chest', 'hips'} - set(A)
        if lack: raise SystemExit(f'{who}: missing {", ".join(sorted(lack))}')
        if len(T) < 12: raise SystemExit(f'{who}: only {len(T)} pictures. A judgement needs at least 12')
        given = any(w.get('r') for w in [next(csv.DictReader(open(f, encoding='utf-8-sig', newline='')))])
        if not given and {'shoulder_l', 'shoulder_r'} <= set(A):
            side = A['shoulder_l'][:, :3] - A['shoulder_r'][:, :3]; up = side[:, 2] / np.maximum(np.linalg.norm(side, axis=1), 1e-6)
            for n, w in WIDE.items(): A[n][:, 3] = np.sqrt((w * up) ** 2 + THICK[n] ** 2 * (1 - up ** 2))
        out[who] = (np.array(T), A)
    if not out: raise SystemExit('Nothing in this file')
    return out

def spans(t, bad, least):
    e = np.flatnonzero(np.diff(np.concatenate([[0], np.asarray(bad).astype(int), [0]]))); return [(s, z - 1) for s, z in zip(e[::2], e[1::2]) if t[z - 1] - t[s] >= least]

def motion(t, X, w=.1):
    """Speed and acceleration from a small curve laid through 0.1 s, so that rounding in the numbers isn't taken for a blow."""
    dt = np.median(np.diff(t)); n = max(2, round(w / 2 / dt)); k = np.arange(-n, n + 1) * dt; M = np.linalg.pinv(np.stack([k ** 0, k, k * k], 1)); Y = np.pad(X, ((n, n), (0, 0)), 'edge'); W = np.stack([Y[i:len(Y) - 2 * n + i] for i in range(2 * n + 1)], 1)
    v, a = np.einsum('k,fkc->fc', M[1], W), 2 * np.einsum('k,fkc->fc', M[2], W); a[:n] = 0; a[-n:] = 0; return v, a

def outside(p, Q):
    """How far a point lies outside the shape spanned by the support points."""
    Q = np.unique(np.round(Q, 3), axis=0)
    if len(Q) > 2 and np.linalg.matrix_rank(Q - Q[0], tol=.5) == 2:
        c = sorted(map(tuple, Q)); cross = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]); H = []
        for pts in (c, c[::-1]):
            h = []
            for q in pts:
                while len(h) > 1 and cross(h[-2], h[-1], q) <= 0: h.pop()
                h.append(q)
            H += h[:-1]
        if all(cross(H[i], H[(i + 1) % len(H)], p) >= 0 for i in range(len(H))): return 0.
        E = [(np.array(H[i]), np.array(H[(i + 1) % len(H)])) for i in range(len(H))]
    else: E = [(a, b) for a in Q for b in Q]
    return min(np.linalg.norm(p - (a + (b - a) * np.clip((p - a) @ (b - a) / max((b - a) @ (b - a), 1e-9), 0, 1))) for a, b in E)

def judge(who, t, A, others, say):
    names = list(A); X = np.stack([A[n][:, :3] for n in names], 1); r = np.stack([A[n][:, 3] for n in names], 1); gap = X[..., 2] - r - np.stack([A[n][:, 4] for n in names], 1); kind = [n.split('_')[0] for n in names]
    m = np.array([SHARE[k] for k in kind]); com = (X * m[None, :, None]).sum(1) / m.sum(); v, a = motion(t, com); speed = np.linalg.norm(v, axis=1); at = lambda s, e: f'{t[s]:.2f} to {t[e]:.2f} s'
    held = np.zeros(gap.shape, bool); touch = gap < 2.5                                                      # another person or their hands may carry somebody
    for oX, oR in others:
        d = np.linalg.norm(X[:, :, None] - oX[:, None], axis=3) - r[:, :, None] - oR[:, None]; held |= ((d < 3) & (d > -6)).any(2)
    carried = held.any(1); big = np.array([k in ('head', 'chest', 'hips', 'shoulder') for k in kind]); trunk = np.array([k in ('chest', 'hips', 'shoulder') for k in kind]); height = com[:, 2] - A['hips'][:, 4]
    for s, e in spans(t, gap.min(1) < -4, .08): i = np.unravel_index(gap[s:e + 1].argmin(), gap[s:e + 1].shape)[1]; say(who, at(s, e), f'SINKS IN: {names[i]} is {-gap[s:e + 1, i].min():.0f} cm below the floor', 'Raise the hips of the clip, or correct the ground height. Not the whole figure by eye')
    free = ~touch.any(1) & ~carried
    for s, e in spans(t, free & (np.abs(a[:, 2] + G) > .5 * G), .1):
        low = gap[s:e + 1].min(1); say(who, at(s, e), f'HANGS IN THE AIR: nothing touches the ground (lowest {names[gap[s:e + 1].min(0).argmin()]}, up to {low.max():.0f} cm), but the body doesn\'t fall like one in the air', 'Something has to carry: knee, hand or shoulder on the ground first. Or let it fall with gravity')
    lying = (height < 45) & (A['chest'][:, 2] - A['hips'][:, 2] < 22) & (speed < 12)
    upper = np.array([k in ('chest', 'shoulder') for k in kind]); up, hip = np.where(upper, gap, 99).min(1), gap[:, names.index('hips')]
    for s, e in spans(t, lying & ~carried & (np.maximum(up, hip) > 4), .15):
        u, q = np.median(up[s:e + 1]), np.median(hip[s:e + 1]); say(who, at(s, e), f'LIES ON NOTHING: {"shoulder and hips" if min(u, q) > 4 else "the upper body" if u > q else "the hips"} {max(u, q):.0f} cm above the floor', 'Shoulder and hips both press on the ground. Lower or turn the part that hangs, then let head and limbs follow')
    h = names.index('head'); 
    for s, e in spans(t, lying & touch[:, trunk].any(1) & (gap[:, h] > 5) & ~held[:, h], .4): say(who, at(s, e), f'HEAD HOVERS {np.median(gap[s:e + 1, h]):.0f} cm above the floor in a lying body', 'An unconscious head lies down. Only somebody awake, or a hand below it, holds it up')
    still = (speed < 10) & touch.any(1) & ~carried; lean = np.array([outside(com[i, :2], X[i, touch[i], :2]) if still[i] else 0 for i in range(len(t))]); reach = np.array([10 if np.isin([kind[j] for j in np.flatnonzero(touch[i])], ('foot', 'toe')).any() else 8 for i in range(len(t))])
    for s, e in spans(t, lean > reach, .3): say(who, at(s, e), f'WOULD TIP OVER: the weight is {lean[s:e + 1].max():.0f} cm outside what carries it', 'Hips over the carrying foot or knee, or a hand on the ground')
    for s, e in spans(t, a[:, 2] < -1.4 * G, .06): say(who, at(s, e), f'PULLED DOWN: falls with {-a[s:e + 1, 2].min() / G:.1f} times gravity', 'Give this part of the fall more time')
    step = np.linalg.norm(np.diff(X, axis=0), axis=2) / np.diff(t)[:, None]; mid = np.stack([np.pad(step, ((3, 3), (0, 0)), 'edge')[i:i + len(step)] for i in range(7)]); mid = np.median(mid, 0); jump = (step > 5 * mid + 250)
    for s, e in spans(t[1:], jump.any(1), 0)[:4]: j = (step[s:e + 1] - 5 * mid[s:e + 1]).max(0).argmax(); say(who, f'{t[s + 1]:.2f} s', f'SNAPS: {names[j]} jumps {np.linalg.norm(X[s + 1, j] - X[s, j]):.0f} cm in one picture', 'Blend 0.15 to 0.25 s and keep the speed of each limb. If the poses are far apart, a step in between is missing')
    top = np.maximum.accumulate(height); down = np.flatnonzero((height < 40) & (top > 50) & (A['chest'][:, 2] - A['hips'][:, 2] < 25))
    if len(down):                                                                                            # there is a fall in it: what lands when
        d = down[0]; go = np.flatnonzero(height[:d] > top[d] - 5); go = go[-1] if len(go) else 0; land = {}
        for j, n in enumerate(names):
            hit = np.flatnonzero(touch[go:, j])
            if len(hit) and not touch[go, j] and kind[j] in ('knee', 'hand', 'hips', 'shoulder', 'chest', 'head'): land.setdefault(kind[j], t[go + hit[0]])
        order = sorted(land.items(), key=lambda q: q[1]); print(f'{who}: falls at {t[go]:.2f} s, down after {t[d] - t[go]:.2f} s. Lands: ' + (', '.join(f'{k} {s - t[go]:.2f}' for k, s in order) or 'nothing'))
        body = [s for k, s in order if k in ('knee', 'hips', 'shoulder', 'chest', 'head')]
        if len(body) > 2 and max(body) - min(body) < .07: say(who, f'{min(body):.2f} s', 'FALLS LIKE A PLANK: everything lands at the same moment', 'One part after the other: knee or hip, then shoulder, the head last')
        end = max([s for _, s in order] + [t[d]]) + 1.5; late = t > end
        if late.any() and not carried[late].any():
            far = np.linalg.norm(X[late] - np.median(X[late], 0), axis=2).max(0); j = far.argmax(); fast = motion(t, X[:, j])[0][late]
            if np.linalg.norm(fast, axis=1).max() > 25: say(who, f'after {end:.2f} s', f'TWITCHES: {names[j]} still moves although the body has come to rest', 'More damping in the joints, then freeze the pose')
    else:
        run = spans(t, (speed < 3) & (height > 45), 4.)
        for s, e in run:
            c = A['chest'][s:e + 1, :3]; moved = np.ptp(c, 0).max() + np.ptp(A['head'][s:e + 1, :3] - c, 0).max()
            if moved < .3: say(who, at(s, e), 'STATUE: chest and head don\'t move at all for 4 s', 'Breath, a shift of weight, eyes. Out of step with the others')

BONES = [('hips', 'chest'), ('chest', 'head')] + [(a + s if a not in ('hips',) else a, b + s) for s in ('_l', '_r') for a, b in (('shoulder', 'elbow'), ('elbow', 'hand'), ('hips', 'knee'), ('knee', 'foot'), ('foot', 'toe'))]

def flesh(A):
    """Five balls along each bone: where the body really is."""
    B = [(a, b) for a, b in BONES if a in A and b in A]; k = np.linspace(0, 1, 5); c = np.concatenate([A[a][:, None, :4] * (1 - k)[None, :, None] + A[b][:, None, :4] * k[None, :, None] for a, b in B], 1); return c[..., :3], c[..., 3], [a if q < .5 else b for a, b in B for q in k]

def solid(P, boxes, say):
    F = {w: flesh(A) for w, (_, A) in P.items()}; W = list(P)
    for i, w in enumerate(W):
        t, (X, r, n) = P[w][0], F[w]
        for o in W[i + 1:]:
            Y, q, m = F[o]; d = (r[:, :, None] + q[:, None] - np.linalg.norm(X[:, :, None] - Y[:, None], axis=3)).reshape(len(t), -1); deep = d.max(1)
            for s, e in spans(t, deep > 6, .1): z = s + deep[s:e + 1].argmax(); j, k = divmod(d[z].argmax(), len(m)); say(f'{w} and {o}', f'{t[s]:.2f} to {t[e]:.2f} s', f'IN EACH OTHER: {n[j]} of {w} is {deep[z]:.0f} cm inside {m[k]} of {o}', 'Move the two bodies apart first, then bend the limb around the other person')
        for name, lo, hi in boxes:
            c, half = (lo + hi) / 2, (hi - lo) / 2; g = np.abs(X - c) - half; out = np.linalg.norm(np.maximum(g, 0), axis=2) + np.minimum(g.max(2), 0); d = r - out; deep = d.max(1)
            for s, e in spans(t, deep > 3, .05): z = s + deep[s:e + 1].argmax(); say(w, f'{t[s]:.2f} to {t[e]:.2f} s', f'IN THE {name.upper()}: {n[d[z].argmax()]} is {deep[z]:.0f} cm inside', 'Look ahead with a ball along the limb and stop at the surface. Closer than an arm\'s length: another pose')

def meet(P, rule, say):
    m = re.fullmatch(r'\s*(.+)\.(\w+)\s*=\s*(.+)\.(\w+?)\s*(?:@\s*([\d.]+)\s*-\s*([\d.]+))?\s*', rule)
    if not m: raise SystemExit(f'Write a touch like this: "Ann.hand_r=Ben.head@3.2-5.0". Got: {rule}')
    for w, n in ((m[1], m[2]), (m[3], m[4])):
        if w not in P or n not in P[w][1]: raise SystemExit(f'{w}.{n} is not in the file. There is: ' + ', '.join(f'{x}.{k}' for x in P for k in P[x][1]))
    t, A = P[m[1]]; B = P[m[3]][1][m[4]]; A = A[m[2]]; k = (t >= float(m[5] or 0)) & (t <= float(m[6] or 1e9)); who = f'{m[1]}.{m[2]} on {m[3]}.{m[4]}'
    if not k.any(): raise SystemExit(f'{rule}: no picture in this time')
    D = A[k, :3] - B[k, :3]; g = np.linalg.norm(D, axis=1) - A[k, 3] - B[k, 3]; t = t[k]; print(f'{who}: gap {g.min():.1f} to {g.max():.1f} cm')
    for s, e in spans(t, g > 2, .06): say(who, f'{t[s]:.2f} to {t[e]:.2f} s', f'DOESN\'T TOUCH: {g[s:e + 1].max():.0f} cm of air between them', 'Hand correction onto the other person, up to 30 cm. More: bring the bodies closer first')
    for s, e in spans(t, g < -3, .06): say(who, f'{t[s]:.2f} to {t[e]:.2f} s', f'GOES THROUGH: {-g[s:e + 1].min():.0f} cm deep', 'Stop at the skin, let the other body give way, close the fingers around it')

def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('file'); p.add_argument('--touch', action='append', default=[]); p.add_argument('--box', action='append', default=[]); p.add_argument('--ground', type=float, default=0); a = p.parse_args(); P = load(a.file, a.ground); found = []; boxes = []
    for b in a.box:
        name, _, n = b.partition(':')
        try: n = np.array([float(x) for x in n.split(',')]).reshape(2, 3)
        except ValueError: raise SystemExit(f'Write a box like this: wall:0,0,0,20,300,250. Got: {b}')
        boxes.append((name, n.min(0), n.max(0)))
    say = lambda *w: found.append(w)
    if len({len(t) for t, _ in P.values()}) > 1: raise SystemExit('Everybody needs the same pictures at the same times')
    pack = {w: (np.stack([v[:, :3] for v in A.values()], 1), np.stack([v[:, 3] for v in A.values()], 1)) for w, (_, A) in P.items()}
    for w, (t, A) in P.items(): judge(w, t, A, [pack[o] for o in P if o != w], say)
    solid(P, boxes, say)
    for r in a.touch: meet(P, r, say)
    for who, when, what, cure in found: print(f'LOOK  {who}, {when}: {what}\n      Try: {cure}')
    print(f'{len(found)} to look at' if found else 'ALL GOOD: nothing hangs, sinks, tips or snaps. Now look at the strip'); return 1 if found else 0

if __name__ == '__main__': sys.exit(main())
