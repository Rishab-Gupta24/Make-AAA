"""Do bodies have weight, do people really touch, and does the hand really hold the thing?
  python bodies.py scene.csv [--touch "Ann.hand_r=Ben.head@3.2-5.0"] [--grip "Ann.palm_r=Bat.grip@0-3"] [--carried "Ann=Ben@4-6"] [--box wall:0,0,0,20,300,250] [--ground 0] [--shift Ben=0.5]
One line for each point and picture, with this header, lengths in cm, height last:
    time,who,part,x,y,z          and if you have them: r (thickness around the point), ground (height of the floor below it), qx,qy,qz,qw (rotation)
Parts: head chest hips shoulder elbow hand knee foot toe, the last six with _l and _r. Unreal's own bone names work too (spine_05, pelvis, upperarm_l,
lowerarm_l, hand_l, calf_l, foot_l, ball_l). Write them AFTER foot and hand correction, from the finished pose. Any other point of a person may be there too, such as palm_r.
A thing is a "who" without head, chest and hips. Its points have any name: Bat,grip and Bat,tip.
It finds: hanging in the air, sinking in, a body lying on nothing, a pose that would tip over, a fall like a plank or faster than gravity, snapping, twitching
after the end, statues, hands that miss or go through, people in each other, and arms and legs in walls (--box name:lowest x,y,z,highest x,y,z; as many as you like).
Being touched is not being carried. A body off the ground never passes by itself. Lifted, on somebody's shoulders, hanging from a ledge, on a horse: confirm it with
--carried "who=by whom or what@from-to". The tool then checks that they touch and that whoever carries has ground below him.
--grip: the hand is at the handle, doesn't slide along it or turn on it, isn't across or upside down (add the word reverse if it is meant), two hands don't share a place.
For that it needs hand, index_01 and pinky_01 of the same side, and of the thing grip, tip and one more point off that line (or its rotation). If the point "hand" is
the wrist, as in Unreal, add palm_r in the middle of the palm.
All times are on ONE clock. Whoever was recorded on another one is moved with --shift. People are compared only while both are there.
Ends with 0: nothing found. 1: something to look at, or a file that can't be judged. 2: nothing found, but not everything asked for could be measured.
It judges physics, not beauty: look at the strip as well."""
import argparse, csv, re, sys
try:
    import numpy as np
except ImportError as e: raise SystemExit(f'This needs the Python package {e.name}. Install it with:  python -m pip install numpy')

SAME = dict(spine_05='chest', spine_04='chest', spine_03='chest', pelvis='hips', upperarm='shoulder', lowerarm='elbow', calf='knee', ball='toe')
THICK = dict(head=9, chest=11, hips=11, shoulder=6, elbow=4.5, hand=3, knee=6, foot=7, toe=3)
SHARE = dict(head=8.1, chest=35.5, hips=24.2, shoulder=1.4, elbow=2.2, hand=1.4, knee=7.3, foot=3.8, toe=.0)      # per cent of the weight at each point, limbs shared between their ends (Winter's tables)
WIDE = dict(chest=15, hips=16)                                             # half the width from side to side: a body on its side is higher than one on its back
G = 981.

class Track:
    """Everything known about one person or thing: times, points (x, y, z, thickness, floor) and rotations."""
    def __init__(self, t, points, turns): self.t, self.points, self.turns = t, points, turns

    def same(self, t): return len(t) == len(self.t) and np.abs(t - self.t).max() < 1e-3

    def there(self, t): return (t >= self.t[0] - 1e-3) & (t <= self.t[-1] + 1e-3)

    def at(self, name, t):
        X = self.points[name]; return X if self.same(t) else np.stack([np.interp(t, self.t, c) for c in X.T], 1)

    def turn(self, name, t):
        q = self.turns[name]; q = q * np.cumprod(np.concatenate([[1], np.where((q[1:] * q[:-1]).sum(1) < 0, -1, 1)]))[:, None]
        if not self.same(t): q = np.stack([np.interp(t, self.t, c) for c in q.T], 1)
        x, y, z, w = (q / np.linalg.norm(q, axis=1, keepdims=True)).T; return np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w), 2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w), 2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], 1).reshape(-1, 3, 3)

def known(part):
    """The tool's name for a body point, or None."""
    m = re.fullmatch(r'(.+?)(_[lr])?', part); kind = SAME.get(m[1], m[1]); return kind + (m[2] or '') if kind in THICK else None

def load(f, ground, shift):
    raw, turns, thick = {}, {}, False
    with open(f, encoding='utf-8-sig', newline='') as h:
        rows = csv.DictReader(h); need = {'time', 'who', 'part', 'x', 'y', 'z'}
        if not need <= set(rows.fieldnames or []): raise SystemExit(f'The first line must name: time,who,part,x,y,z. Found: {rows.fieldnames}')
        for line, w in enumerate(rows, 2):
            try:
                who, part = w['who'].strip(), w['part'].strip().lower(); v = [float(w[k]) for k in ('time', 'x', 'y', 'z')] + [float(w.get('r') or -1), float(w.get('ground') or ground)]; q = [float(w[k]) for k in ('qx', 'qy', 'qz', 'qw')] if w.get('qw') else None
            except (ValueError, TypeError, AttributeError): raise SystemExit(f'Line {line} is not complete or not a number: {",".join(str(x) for x in w.values())}')
            if not np.isfinite(v + (q or [])).all() or (q and np.linalg.norm(q) < .5): raise SystemExit(f'Line {line}: {who}.{part} has a broken number. Repair the export, nothing can be judged with it')
            v[0] += shift.get(who, 0); thick |= bool(w.get('r')); raw.setdefault(who, {}).setdefault(part, []).append(v)
            if q: turns.setdefault(who, {}).setdefault(part, []).append([v[0]] + q)
    if not raw: raise SystemExit('Nothing in this file')
    lost = set(shift) - set(raw)
    if lost: raise SystemExit(f'--shift: {", ".join(sorted(lost))} is not in the file')
    P, all_ = {}, {}
    for who, parts in raw.items():
        core = {known(n) for n in parts} & {'head', 'chest', 'hips'}; person = len(core) > 1; T = np.array(sorted(r[0] for r in next(iter(parts.values())))); A, turn = {}, {}
        if person and len(core) < 3: raise SystemExit(f'{who}: missing {", ".join(sorted({"head", "chest", "hips"} - core))}')
        if len(T) < 12: raise SystemExit(f'{who}: only {len(T)} pictures. A judgement needs at least 12')
        step = np.diff(T); hole = step.argmax()
        if step.min() < 1e-6: raise SystemExit(f'{who}: the time {T[step.argmin()]:.3f} s is there twice. Two recordings in one name?')
        if step[hole] > max(.1, 3 * np.median(step)): raise SystemExit(f'{who}: nothing was recorded from {T[hole]:.2f} to {T[hole + 1]:.2f} s. What happens there can\'t be judged. Record again, or cut the file there')
        for n, L in parts.items():
            L = np.array(sorted(L))
            if len(L) != len(T) or np.abs(L[:, 0] - T).max() > 1e-6: raise SystemExit(f'{who}.{n} has {len(L)} pictures, others have {len(T)}, or they are at other times. Every part is needed in every picture')
            name = person and known(n) or n; X = L[:, 1:]; X[:, 3] = np.where(X[:, 3] < 0, THICK[name.split('_')[0]] if person and known(n) else 2, X[:, 3])
            if name in A: raise SystemExit(f'{who}: {name} is there twice, under two names')
            A[name] = X; q = sorted(turns.get(who, {}).get(n, []))
            if len(q) == len(T): turn[name] = np.array(q)[:, 1:]
        if person and not thick and {'shoulder_l', 'shoulder_r'} <= set(A):
            side = A['shoulder_l'][:, :3] - A['shoulder_r'][:, :3]; up = side[:, 2] / np.maximum(np.linalg.norm(side, axis=1), 1e-6)
            for n, w in WIDE.items(): A[n][:, 3] = np.sqrt((w * up) ** 2 + THICK[n] ** 2 * (1 - up ** 2))
        all_[who] = Track(T, A, turn)
        if person: P[who] = (T, {n: X for n, X in A.items() if known(n) == n})
    if not P: raise SystemExit(f'Nobody in this file has a head, a chest and hips. Found: {", ".join(raw)}')
    return P, all_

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

def judge(who, t, A, c, say):
    names = list(A); X = np.stack([A[n][:, :3] for n in names], 1); r = np.stack([A[n][:, 3] for n in names], 1); gap = X[..., 2] - r - np.stack([A[n][:, 4] for n in names], 1); kind = [n.split('_')[0] for n in names]
    m = np.array([SHARE[k] for k in kind]); com = (X * m[None, :, None]).sum(1) / m.sum(); v, a = motion(t, com); speed = np.linalg.norm(v, axis=1); at = lambda s, e: f'{t[s]:.2f} to {t[e]:.2f} s'
    touch = gap < 2.5; borne = np.stack([c['borne'].get(n, np.zeros(len(t), bool)) for n in names], 1); told, carried = c['told'], c['carried']      # borne = lies on somebody, told = --carried
    trunk = np.array([k in ('chest', 'hips', 'shoulder') for k in kind]); height = com[:, 2] - A['hips'][:, 4]
    for s, e in spans(t, gap.min(1) < -4, .08): i = np.unravel_index(gap[s:e + 1].argmin(), gap[s:e + 1].shape)[1]; say(who, at(s, e), f'SINKS IN: {names[i]} is {-gap[s:e + 1, i].min():.0f} cm below the floor', 'Raise the hips of the clip, or correct the ground height. Not the whole figure by eye')
    free = ~touch.any(1) & ~carried
    for s, e in spans(t, free & (np.abs(a[:, 2] + G) > .5 * G), .1):
        low = gap[s:e + 1].min(1); say(who, at(s, e), f'HANGS IN THE AIR: nothing touches the ground (lowest {names[gap[s:e + 1].min(0).argmin()]}, up to {low.max():.0f} cm), but the body doesn\'t fall like one in the air', 'Something has to carry: knee, hand or shoulder on the ground first. Or let it fall with gravity')
    lying = (height < 45) & (A['chest'][:, 2] - A['hips'][:, 2] < 22) & (speed < 12)
    upper, knees = np.array([k in ('chest', 'shoulder') for k in kind]), np.array([k == 'knee' for k in kind]); high = np.where(borne, 0, gap); up, hip = np.where(upper, high, 99).min(1), high[:, names.index('hips')]
    hip = np.where((borne & upper).any(1) & (borne & knees).any(1), 0, hip)                                    # one arm below the back, one below the knees: the hips are carried too
    for s, e in spans(t, lying & ~told & (np.maximum(up, hip) > 4), .15):
        u, q = np.median(up[s:e + 1]), np.median(hip[s:e + 1]); say(who, at(s, e), f'LIES ON NOTHING: {"shoulder and hips" if min(u, q) > 4 else "the upper body" if u > q else "the hips"} {max(u, q):.0f} cm above the floor', 'Shoulder and hips both press on the ground. Lower or turn the part that hangs, then let head and limbs follow')
    h = names.index('head'); 
    for s, e in spans(t, lying & touch[:, trunk].any(1) & (gap[:, h] > 5) & ~c['head'] & ~told, .4): say(who, at(s, e), f'HEAD HOVERS {np.median(gap[s:e + 1, h]):.0f} cm above the floor in a lying body', 'An unconscious head lies down. Only somebody awake, or a hand below it, holds it up')
    still = (speed < 10) & (touch.any(1) | carried) & ~told; lean = np.array([outside(com[i, :2], np.concatenate([X[i, touch[i], :2], c['ball'][i, c['near'][i], :2]])) if still[i] else 0 for i in range(len(t))]); reach = np.array([10 if np.isin([kind[j] for j in np.flatnonzero(touch[i])], ('foot', 'toe')).any() else 8 for i in range(len(t))])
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
        end = max([s for _, s in order] + [t[d]]) + 1.5; late = (t > end) & ~c['near'].any(1)              # somebody who holds him may move him
        if late.sum() > 5:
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

def seen(track, t):
    """Somebody's body at other people's times."""
    return flesh({n: track.at(n, t) for n in track.points if known(n) == n})

def support(P, all_, told, say):
    """Who has ground below him, and who only through somebody else? Being touched carries nobody: he has to be ABOVE the other body, not with an arm and not stuck inside it, and the other one has to stand on something."""
    C, on, ground, ask = {}, {}, {}, []
    for w, (t, A) in P.items():
        X, r, n = flesh(A); arm = np.array([a.split('_')[0] in ('shoulder', 'elbow') and not (a.startswith('shoulder') and k == 0) for a, b in BONES if a in A and b in A for k in range(5)]); ground[w] = np.any([a[:, 2] - a[:, 3] - a[:, 4] < 2.5 for a in A.values()], 0); on[w] = {}; C[w] = dict(ball=X, n=n)
        for o in P:
            if o == w: continue
            there = all_[o].there(t); Y, q, _ = seen(all_[o], t); D = X[:, :, None] - Y[:, None]; far = np.linalg.norm(D, axis=3); d = far - r[:, :, None] - q[:, None]; free = (d.min(2) > -6) & there[:, None]                  # stuck inside somebody is a fault, not a support
            d, D, far = d.reshape(*d.shape[:2], -1, 5), D[..., 2].reshape(*d.shape[:2], -1, 5), far.reshape(*d.shape[:2], -1, 5); j = d.argmin(3)[..., None]; near = (np.take_along_axis(d, j, 3)[..., 0] < 3) & free[..., None]      # the nearest place on EACH bone: feet on shoulders also touch the head
            up = np.take_along_axis(D, j, 3)[..., 0] / np.maximum(np.take_along_axis(far, j, 3)[..., 0], 1e-6); skull = np.array([a == 'chest' and b == 'head' and k > 3 for a, b in BONES if a in A and b in A for k in range(5)])
            on[w][o] = [near.any(2), (near & (up > .7)).any(2) & ~arm, (near & (up > .3)).any(2) & skull, np.zeros(len(t), bool)]
    for rule in told:
        m = re.fullmatch(r'\s*(.+?)\s*=\s*(.+?)\s*(?:@\s*([\d.]+)\s*-\s*([\d.]+))?\s*', rule)
        if not m or m[1] not in P or m[2] not in all_ or m[1] == m[2]: raise SystemExit(f'Write it like this: --carried "Ann=Ben@3-5". Ann is a person, Ben a person or thing in the file. Got: {rule}')
        w, o = m[1], m[2]; t = P[w][0]; k = window(m[3], m[4], [all_[w], all_[o]], t, rule); X, r, _ = flesh(P[w][1])
        if o in P: Y, q, _ = seen(all_[o], t)
        else: B = np.stack([all_[o].at(n, t) for n in all_[o].points], 1); Y, q = B[..., :3], B[..., 3]
        d = (np.linalg.norm(X[:, :, None] - Y[:, None], axis=3) - r[:, :, None] - q[:, None]).reshape(len(t), -1).min(1); on[w].setdefault(o, [np.zeros(X.shape[:2], bool)] * 3 + [np.zeros(len(t), bool)]); on[w][o][3] = on[w][o][3] | (k & (d < 5))
        for s, e in spans(t, k & (d >= 5), .06): say(w, f'{t[s]:.2f} to {t[e]:.2f} s', f'NOT CARRIED: {o} is {d[s:e + 1].max():.0f} cm away', 'Whoever carries has to touch. Close the hands around the body, or bring both together')
    has = {w: g.copy() for w, g in ground.items()}; firm = lambda o, t: has[o][np.abs(P[o][0][:, None] - t).argmin(0)] if len(t) * len(P[o][0]) < 4e7 else has[o][np.clip(np.searchsorted(P[o][0], t - 1e-4), 0, len(has[o]) - 1)]
    for _ in P:                                                                                                # from the ground upwards: two who hang on each other in the air have nothing
        for w in P:
            for o, (_, above, _, said) in on[w].items(): has[w] = has[w] | (above.any(1) | said) & (firm(o, P[w][0]) if o in P else True)
    for w, (t, A) in P.items():
        zero = np.zeros(len(t), bool); c = C[w]; c.update(near=np.zeros(c['ball'].shape[:2], bool), borne={}, head=zero, carried=zero, told=zero); by = {}
        for o, (near, above, head, said) in on[w].items():
            f = firm(o, t) if o in P else np.ones(len(t), bool); c['near'] = c['near'] | near & f[:, None]; c['head'] = c['head'] | (head & f[:, None]).any(1); c['told'] = c['told'] | said & f; by[o] = (above.any(1) | said) & f; c['carried'] = c['carried'] | by[o]
            for i, n in enumerate(c['n']): c['borne'][n] = c['borne'].get(n, zero) | above[:, i] & f
        for s, e in spans(t, c['carried'] & ~ground[w], .1):
            who = [o for o, b in by.items() if b[s:e + 1].any()]; print(f'{w}: off the ground from {t[s]:.2f} to {t[e]:.2f} s, carried by {" and ".join(who)}')
            if not c['told'][s:e + 1].all(): ask.append(f'{w} is off the ground from {t[s]:.2f} to {t[e]:.2f} s and only {" and ".join(who)} could carry. If that is meant, confirm it: --carried "{w}={who[0]}@{t[s]:.2f}-{t[e]:.2f}"')
    return C, ask

def solid(P, all_, boxes, say):
    W = list(P); alone = []
    for i, w in enumerate(W):
        t = P[w][0]; X, r, n = flesh(P[w][1])
        for o in W[i + 1:]:
            there = all_[o].there(t)
            if not there.any(): alone.append(f'{w} with {o}, they are never there at the same time (--shift moves a clock)'); continue
            if not all_[o].same(t): print(f'{w} and {o}: both there from {t[there][0]:.2f} to {t[there][-1]:.2f} s, compared only in this time')
            Y, q, m = seen(all_[o], t); d = (r[:, :, None] + q[:, None] - np.linalg.norm(X[:, :, None] - Y[:, None], axis=3)).reshape(len(t), -1); deep = np.where(there, d.max(1), -99)
            for s, e in spans(t, deep > 6, .1): z = s + deep[s:e + 1].argmax(); j, k = divmod(d[z].argmax(), len(m)); say(f'{w} and {o}', f'{t[s]:.2f} to {t[e]:.2f} s', f'IN EACH OTHER: {n[j]} of {w} is {deep[z]:.0f} cm inside {m[k]} of {o}', 'Move the two bodies apart first, then bend the limb around the other person')
        for name, lo, hi in boxes:
            c, half = (lo + hi) / 2, (hi - lo) / 2; g = np.abs(X - c) - half; out = np.linalg.norm(np.maximum(g, 0), axis=2) + np.minimum(g.max(2), 0); d = r - out; deep = d.max(1)
            for s, e in spans(t, deep > 3, .05): z = s + deep[s:e + 1].argmax(); say(w, f'{t[s]:.2f} to {t[e]:.2f} s', f'IN THE {name.upper()}: {n[d[z].argmax()]} is {deep[z]:.0f} cm inside', 'Look ahead with a ball along the limb and stop at the surface. Closer than an arm\'s length: another pose')
    return alone

def window(a, b, tracks, t, rule):
    """The pictures a rule speaks about. Both have to be there the whole time, or the answer would be about something else."""
    lo, hi = max(x.t[0] for x in tracks), min(x.t[-1] for x in tracks); room = 1.5 * max(np.median(np.diff(x.t)) for x in tracks)
    if hi - lo < .1: raise SystemExit(f'{rule}: the two are never there at the same time. One is recorded from {tracks[0].t[0]:.2f} to {tracks[0].t[-1]:.2f} s, the other from {tracks[1].t[0]:.2f} to {tracks[1].t[-1]:.2f} s. Put both on one clock, --shift moves one of them')
    a, b = float(a) if a else lo, float(b) if b else hi
    if a < lo - room or b > hi + room or b < a: raise SystemExit(f'{rule}: both are there only from {lo:.2f} to {hi:.2f} s')
    k = (t >= max(a, lo) - 1e-3) & (t <= min(b, hi) + 1e-3)
    if k.sum() < 3: raise SystemExit(f'{rule}: fewer than 3 pictures in this time')
    return k

def pair(all_, rule, tail=''):
    m = re.fullmatch(r'\s*(.+)\.(\w+)\s*=\s*(.+)\.(\w+?)\s*(?:@\s*([\d.]+)\s*-\s*([\d.]+))?' + tail + r'\s*', rule)
    if not m: raise SystemExit(f'Write it like this: "Ann.hand_r=Ben.head@3.2-5.0". Got: {rule}')
    ends = []
    for w, n in ((m[1], m[2].lower()), (m[3], m[4].lower())):
        if w in all_ and n not in all_[w].points: n = known(n) or n
        if w not in all_ or n not in all_[w].points: raise SystemExit(f'{w}.{n} is not in the file. There is: ' + ', '.join(f'{x}.{k}' for x in all_ for k in all_[x].points))
        ends.append((w, n))
    (w, n), (o, p) = ends; t = all_[w].t; k = window(m[5], m[6], [all_[w], all_[o]], t, rule); return w, n, o, p, t[k], m

def meet(all_, rule, say, people):
    w, n, o, p, t, _ = pair(all_, rule); A, B = all_[w].at(n, all_[w].t)[np.isin(all_[w].t, t)], all_[o].at(p, t) if not all_[o].same(all_[w].t) else all_[o].points[p][np.isin(all_[w].t, t)]; who = f'{w}.{n} on {o}.{p}'
    g = np.linalg.norm(A[:, :3] - B[:, :3], axis=1) - A[:, 3] - B[:, 3]; print(f'{who}: gap {g.min():.1f} to {g.max():.1f} cm, {t[0]:.2f} to {t[-1]:.2f} s')
    for s, e in spans(t, g > 2, .06): say(who, f'{t[s]:.2f} to {t[e]:.2f} s', f'DOESN\'T TOUCH: {g[s:e + 1].max():.0f} cm of air between them', 'Hand correction onto the other one, up to 30 cm. More: bring the bodies closer first')
    for s, e in spans(t, g < -3, .06): say(who, f'{t[s]:.2f} to {t[e]:.2f} s', f'GOES THROUGH: {-g[s:e + 1].min():.0f} cm deep', 'Stop at the skin, let the other body give way, close the fingers around it' if o in people else 'Stop at the surface. For something held in the hand use --grip')

def frame(track, t, names):
    """How something is turned: from its rotation, else from three points that don't lie on one line."""
    for n in names:
        if n in track.turns: return track.turn(n, t)
    if len(names) < 3: return None
    a, b, c = (track.at(n, t)[:, :3] for n in names[:3]); x, y = b - a, c - a; z = np.cross(x, y); big = np.linalg.norm(z, axis=1)
    if big.min() < 1: return None
    x = x / np.linalg.norm(x, axis=1, keepdims=True); z = z / big[:, None]; return np.stack([x, np.cross(z, x), z], 2)

def grip(all_, rule, say):
    w, n, o, p, t, m = pair(all_, rule, r'(\s+reverse)?'); hand, thing = all_[w], all_[o]; H, B = hand.at(n, t) if hand.same(t) else np.stack([np.interp(t, hand.t, c) for c in hand.points[n].T], 1), np.stack([np.interp(t, thing.t, c) for c in thing.points[p].T], 1)
    who, open_ = f'{w}.{n} on {o}.{p}', []; at = lambda s, e: f'{t[s]:.2f} to {t[e]:.2f} s'; side = n[-2:] if n[-2:] in ('_l', '_r') else ''; bones = ['hand' + side, 'index_01' + side, 'pinky_01' + side]; whole = all(x in hand.points for x in bones); D = H[:, :3] - B[:, :3]; far = np.linalg.norm(D, axis=1); g = far - H[:, 3] - B[:, 3]
    others = sorted((x for x in thing.points if x != p), key=lambda x: (x != 'tip', -np.linalg.norm(thing.at(x, t)[0, :3] - B[0, :3]))); tip = others[0] if others and np.linalg.norm(thing.at(others[0], t)[0, :3] - B[0, :3]) > 5 else None; axis = None; RT = None
    if tip: axis = thing.at(tip, t)[:, :3] - B[:, :3]; axis = axis / np.linalg.norm(axis, axis=1, keepdims=True)
    for third in others[1:] or [None]:
        RT = frame(thing, t, [p] + others if third is None else [p, tip or others[0], third] + others)
        if RT is not None: break
    RH = frame(hand, t, ([n] if n in hand.turns else []) + (bones if whole else [])); print(f'{who}: hand to handle {far.min():.1f} to {far.max():.1f} cm, {t[0]:.2f} to {t[-1]:.2f} s')
    for s, e in spans(t, g > 2, .06): say(who, at(s, e), f'DOESN\'T HOLD: the hand is {far[s:e + 1].max():.0f} cm from the handle', 'Attach the thing to a socket in the palm, not to the wrist. If this point IS the wrist, record one in the palm')
    if RT is not None: local = np.einsum('fji,fj->fi', RT, D)
    elif axis is not None: local = (D * axis).sum(1)[:, None]; open_.append(f'{who}, whether it turns: one more point of {o} beside the line, or its rotation')
    else: local = far[:, None]; open_.append(f'{who}, sliding and turning: {o} needs a second point (tip), and one beside that line or its rotation')
    slip = np.linalg.norm(local - np.median(local, 0), axis=1)
    for s, e in spans(t, slip > 1.5, .06): say(who, at(s, e), f'SLIPS: the hand moves {slip[s:e + 1].max():.0f} cm on the handle', 'Thing fixed to one hand, the other hand follows it with hand correction. A hand that is meant to slide: check it in its own time, or with --touch')
    if RT is not None and RH is not None:
        rel = np.einsum('fji,fjk->fik', RH, RT); U, _, V = np.linalg.svd(rel.mean(0)); mean = U @ np.diag([1, 1, np.linalg.det(U @ V)]) @ V; turn = np.degrees(np.arccos(np.clip((np.einsum('fij,ij->f', rel, mean) - 1) / 2, -1, 1)))
        for s, e in spans(t, turn > 12, .06): say(who, at(s, e), f'TURNS IN THE HAND by {turn[s:e + 1].max():.0f} degrees', 'Turn the wrist, not the thing. A new hold needs a moment where the fingers open')
    elif RT is not None: open_.append(f'{who}, whether it turns: {w} needs {", ".join(bones)}, or the rotation of {n}')
    if whole and axis is not None:
        k = hand.at(bones[1], t)[:, :3] - hand.at(bones[2], t)[:, :3]; angle = np.degrees(np.arccos(np.clip((k * axis).sum(1) / np.maximum(np.linalg.norm(k, axis=1), 1e-6), -1, 1))); angle = 180 - angle if m[7] else angle
        for s, e in spans(t, (angle > 60) & (angle < 120), .1): say(who, at(s, e), f'HELD ACROSS: the handle runs {np.median(angle[s:e + 1]):.0f} degrees to the knuckles', 'The handle lies along the row of knuckles, slightly slanted: 10 to 45 degrees')
        for s, e in spans(t, angle >= 120, .1): say(who, at(s, e), f'UPSIDE DOWN: {tip} is on the side of the {"index" if m[7] else "little"} finger', 'Turn the socket by 180 degrees' + ('' if m[7] else '. If it is meant, such as a knife pointing down, write reverse at the end of the rule'))
    else: open_.append(f'{who}, which way round: ' + ' and '.join(([] if whole else [f'{w} needs {", ".join(bones)}']) + ([] if axis is not None else [f'{o} needs its tip'])))
    return (w, n, o, t, H), open_

def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('file'); p.add_argument('--ground', type=float, default=0); found, boxes, shift = [], [], {}
    for n in ('touch', 'grip', 'carried', 'box', 'shift'): p.add_argument('--' + n, action='append', default=[])
    a = p.parse_args()
    for s in a.shift:
        w, _, n = s.rpartition('=')
        try: shift[w.strip()] = float(n)
        except ValueError: raise SystemExit(f'Write a shift like this: Ben=0.5. Got: {s}')
    for b in a.box:
        name, _, n = b.partition(':')
        try: n = np.array([float(x) for x in n.split(',')]).reshape(2, 3)
        except ValueError: raise SystemExit(f'Write a box like this: wall:0,0,0,20,300,250. Got: {b}')
        boxes.append((name, n.min(0), n.max(0)))
    P, all_ = load(a.file, a.ground, shift); say = lambda *w: found.append(w); things = [w for w in all_ if w not in P]
    if things: print(f'Things, not judged as bodies: {", ".join(things)}')
    C, ask = support(P, all_, a.carried, say)
    for w, (t, A) in P.items(): judge(w, t, A, C[w], say)
    open_ = ask + solid(P, all_, boxes, say); hands = []
    for r in a.touch: meet(all_, r, say, P)
    for r in a.grip: h, o = grip(all_, r, say); hands.append(h); open_ += o
    for i, (w, n, o, t, H) in enumerate(hands):
        for v, m, q, u, K in hands[i + 1:]:
            if o != q or (w, n) == (v, m) or min(t[-1], u[-1]) - max(t[0], u[0]) < .1: continue
            d = np.linalg.norm(H[:, :3] - np.stack([np.interp(t, u, c) for c in K[:, :3].T], 1), axis=1)
            for s, e in spans(t, (d < 6) & (t >= u[0]) & (t <= u[-1]), .06): say(f'{w}.{n} and {v}.{m}', f'{t[s]:.2f} to {t[e]:.2f} s', f'TWO HANDS IN ONE PLACE on {o}: {d[s:e + 1].min():.0f} cm apart', 'A hand is 8 to 10 cm wide. One handle point for each hand')
    for who, when, what, cure in found: print(f'LOOK  {who}, {when}: {what}\n      Try: {cure}')
    for o in open_: print(f'NOT MEASURED  {o}')
    print(f'{len(found)} to look at' if found else f'INCOMPLETE: nothing found, but {len(open_)} not measured' if open_ else 'ALL GOOD: nothing hangs, sinks, tips or snaps. Now look at the strip'); return 1 if found else 2 if open_ else 0

if __name__ == '__main__': sys.exit(main())
