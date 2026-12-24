#!/usr/bin/env python3
"""Large things from parts that different helpers make at the same time, and that still fit. No packages needed.

  kit.py example art/kits/house/kit.json    a small filled-in kit sheet to change
  kit.py plan  <kit.json>                   does the plan hold? Rows equally long, neighbours with the same joint, nothing inside something else
  kit.py grey  <kit.json>                   a grey block for each part that isn't made yet
  kit.py brief <kit.json> <part>            the whole brief for the one helper who makes this part
  kit.py check <kit.json> [part]            is it as ordered? Size, joints, materials, texture scale, triangles
  kit.py place <kit.json>                   puts all together: whole.glb, and placed.json for the engine

Metres. X to the right, Y up, the front looks to +Z. A part begins at its left lower FRONT corner: x 0 to width, y 0 to height, z from -depth to 0.
What sticks out of the wall has z above 0. In Blender that is X right, Z up, front to -Y, exported as GLB with "+Y up"."""
import argparse, json, math, os, struct, sys
TOL = .003; SIDES = ('left', 'right', 'bottom', 'top')
EXAMPLE = {
 'name': 'row_house', 'what': 'Front of a plain brick house in a row of houses, shop below, two floors above, about 1900, worn but lived in', 'refs': [],
 'look': ['Bricks 215 x 65 mm with 10 mm joints: 8 bricks and 24 rows are 1.8 m', 'Every edge one can see is rounded by 4 to 8 mm', 'The wall face lies at z = 0, window glass 100 to 130 mm behind it', 'Wood is painted thickly, stone edges are chipped here and there'],
 'metres_per_texture': 1.8,
 'materials': {'Brick': {'what': 'red brick, sooty', 'colour': [.33, .13, .09], 'rough': .85}, 'Stone': {'what': 'pale sandstone, worn', 'colour': [.48, .42, .33], 'rough': .8}, 'Wood': {'what': 'old dark green paint on wood', 'colour': [.04, .1, .07], 'rough': .45}, 'Glass': {'what': 'window glass, dark room behind', 'colour': [.02, .025, .03], 'rough': .05}},
 'joints': {'wall': [-.3, 0], 'cornice': [-.3, .25]},
 'parts': {
  'shop': {'only': 'One bay of a wooden shop front: panelled base, one large pane, slim posts at both sides, stone lintel above, brick up to the top', 'not': 'no letters, no lamp, no awning, no goods', 'size': [1.8, 3.6, .3], 'over': {'front': .15}, 'card': {'lintel': 'lower edge 2.85 m, upper edge 3.075 m above ground, 60 mm in front of the wall'}, 'left': 'wall', 'right': 'wall', 'bottom': 'wall', 'top': 'wall', 'materials': ['Brick', 'Stone', 'Wood', 'Glass'], 'triangles': 6000},
  'door': {'only': 'One bay of brick wall with a panelled house door in a deep opening, a small window above the door, a stone lintel and one stone step', 'not': 'no number, no bell, no letter box', 'size': [1.8, 3.6, .3], 'over': {'front': .3}, 'reads': {'shop': ['lintel']}, 'left': 'wall', 'right': 'wall', 'bottom': 'wall', 'top': 'wall', 'materials': ['Brick', 'Stone', 'Wood', 'Glass'], 'triangles': 6000},
  'window': {'only': 'One bay of brick wall with one sash window of two halves, a stone sill and a stone lintel', 'not': 'no curtains, no flower box, no lamp', 'size': [1.8, 2.7, .3], 'over': {'front': .12}, 'left': 'wall', 'right': 'wall', 'bottom': 'wall', 'top': 'wall', 'materials': ['Brick', 'Stone', 'Wood', 'Glass'], 'triangles': 6000},
  'cornice': {'only': 'One bay of the stone cornice that ends the wall at the top: several steps outwards, small brackets below', 'not': 'no gutter, no roof', 'size': [1.8, .6, .3], 'over': {'front': .25}, 'left': 'cornice', 'right': 'cornice', 'bottom': 'wall', 'top': None, 'materials': ['Stone'], 'triangles': 4000}},
 'faces': [{'at': [0, 0, 0], 'turn': 0, 'rows': [['shop', 'shop', 'shop', 'door'], ['window'] * 4, ['window'] * 4, ['cornice'] * 4]}],
 'extra': []}


def stop(t): sys.exit(t)


def load(f):
    try:
        with open(f, encoding='utf-8') as h: k = json.load(h)
    except OSError: stop(f'no such kit sheet: {f}. Begin with:  kit.py example {f}')
    except ValueError as e: stop(f'{f} is not valid JSON: {e}')
    miss = [x for x in ('name', 'what', 'look', 'metres_per_texture', 'materials', 'joints', 'parts', 'faces') if x not in k]
    if miss: stop(f'the kit sheet has no {", ".join(miss)}')
    return k


def turn(deg, v, at=(0, 0, 0)): c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg)); return (round(at[0] + v[0] * c + v[2] * s, 5), round(at[1] + v[1], 5), round(at[2] - v[0] * s + v[2] * c, 5))


def plan(k):
    """faults, hints, [(part, place, turn)]"""
    bad, hint, out = [], [], []
    for n, p in k['parts'].items():
        miss = [x for x in ('only', 'size', 'materials', 'triangles') if not p.get(x)] + [s for s in SIDES if s not in p]
        if miss: bad.append(f'{n}: no {", ".join(miss)}'); continue
        if len(p['size']) != 3 or min(p['size']) <= 0: bad.append(f'{n}: size needs width, height, depth'); continue
        bad += [f'{n}: material {m} is not in the kit' for m in p['materials'] if m not in k['materials']] + [f'{n}: joint {p[s]} is not in the kit' for s in SIDES if p[s] and p[s] not in k['joints']]
        half = k['metres_per_texture'] / 2
        for word, size, on in (('wide', p['size'][0], p['right']), ('high', p['size'][1], p['top'])):
            if on and abs(size / half - round(size / half)) > .01: hint.append(f'{n} is {size:g} m {word}: not a multiple of {half:g} m (half a texture), so bricks or planks won\'t run on into the next part')
    for n, p in k['parts'].items():
        if len(p.get('card', {})) > 5: bad.append(f'{n}: its card has more than 5 facts. Only what others must know')
        if sum(map(len, p.get('reads', {}).values())) > 6: bad.append(f'{n}: reads more than 6 facts. What needs so much belongs to one maker')
        bad += [f'{n}: reads "{x}" of {o}, its card doesn\'t say that' for o, L in p.get('reads', {}).items() for x in L if x not in k['parts'].get(o, {}).get('card', {})]
    if bad: return bad, hint, out
    for i, f in enumerate(k['faces'], 1):
        y, below = 0, None
        for r, row in enumerate(f['rows'], 1):
            gone = [n for n in row if n not in k['parts']]
            if gone or not row: bad.append(f'face {i}, row {r}: {"no part is called " + ", ".join(gone) if gone else "is empty"}'); break
            P = [k['parts'][n] for n in row]; x, ends = 0, []
            if len({p['size'][1] for p in P}) > 1: bad.append(f'face {i}, row {r}: parts of different height')
            for a, b, m, n in zip(P, P[1:], row, row[1:]):
                if a['right'] != b['left']: bad.append(f'face {i}, row {r}: {m} ends in "{a["right"]}", {n} begins with "{b["left"]}"')
            for n, p in zip(row, P): out.append((n, turn(f.get('turn', 0), (x, y, 0), f['at']), f.get('turn', 0))); ends.append((x, x + p['size'][0], p)); x += p['size'][0]
            if below:
                if abs(below[-1][1] - x) > TOL: bad.append(f'face {i}: row {r} is {x:g} m long, the one below {below[-1][1]:g} m')
                for a, b, p in ends:
                    for c, d, q in below:
                        if min(b, d) - max(a, c) > TOL and q['top'] != p['bottom']: bad.append(f'face {i}, row {r}: "{p["bottom"]}" stands on "{q["top"]}"'); break
            below = ends; y += P[0]['size'][1]
    for e in k.get('extra', []):
        if e.get('part') not in k['parts']: bad.append(f'extra: no part is called {e.get("part")}')
        else: out.append((e['part'], tuple(e['at']), e.get('turn', 0)))
    box = []
    for n, at, deg in out:
        if deg % 90: continue                                                             # slanting parts: look at them, a box would lie
        w, h, d = k['parts'][n]['size']; C = [turn(deg, (x, y, z), at) for x in (0, w) for y in (0, h) for z in (-d, 0)]; box.append((n, [min(c[i] for c in C) for i in range(3)], [max(c[i] for c in C) for i in range(3)]))
    for i, (n, lo, hi) in enumerate(box):
        for m, lo2, hi2 in box[i + 1:]:
            if all(min(hi[j], hi2[j]) - max(lo[j], lo2[j]) > TOL for j in range(3)): bad.append(f'{n} and {m} stand inside each other near {", ".join(f"{max(lo[j], lo2[j]):g}" for j in range(3))}. Two faces meet there? They need a corner part between them')
    used = {n for n, _, _ in out}; bad += [f'{n}: is ordered but stands nowhere' for n in k['parts'] if n not in used and not bad]
    return list(dict.fromkeys(bad)), hint, out


def write_glb(f, g, b):
    b = bytes(b) + bytes(-len(b) % 4); g['buffers'] = [{'byteLength': len(b)}]; j = json.dumps(g, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); os.makedirs(os.path.dirname(os.path.abspath(f)), exist_ok=True)
    with open(f, 'wb') as h: h.write(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(b)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(b), b'BIN\0') + b)


def read_glb(f):
    with open(f, 'rb') as h: d = h.read()
    if d[:4] != b'glTF': raise ValueError('is not a GLB file')
    n = struct.unpack_from('<I', d, 12)[0]; g = json.loads(d[20:20 + n]); return g, d[28 + n:28 + n + struct.unpack_from('<I', d, 20 + n)[0]] if len(d) > 28 + n else b''


def grey(k, folder):
    made = []
    for n, p in k['parts'].items():
        if os.path.exists(os.path.join(folder, n + '.glb')): continue
        w, h, d = p['size']; pos, nor, uv, idx = [], [], [], []; box = [((0, 0, -d), (w, h, 0))]; o = p.get('over', {}).get('front', 0); M = k['metres_per_texture']
        if o: box.append(((w * .25, h * .3, 0), (w * .75, h * .7, o)))
        for lo, hi in box:
            for ax in range(3):
                for s in (0, 1):
                    a, b = [i for i in range(3) if i != ax]; base = len(pos)
                    for u, v in ((0, 0), (1, 0), (1, 1), (0, 1)): c = [0, 0, 0]; c[ax] = (lo, hi)[s][ax]; c[a] = (lo, hi)[u][a]; c[b] = (lo, hi)[v][b]; pos.append(c); m = [0, 0, 0]; m[ax] = 1 if s else -1; nor.append(m); uv.append((c[a] / M, -c[b] / M))
                    idx += [base + i for i in ((0, 1, 2, 0, 2, 3) if (s == 1) != (ax == 1) else (0, 2, 1, 0, 3, 2))]
        b = b''.join(struct.pack(f'<{len(x)}f', *x) for L in (pos, nor, uv) for x in L); c = len(pos); i0 = len(b); b += struct.pack(f'<{len(idx)}I', *idx); view = lambda o, l: {'buffer': 0, 'byteOffset': o, 'byteLength': l}
        write_glb(os.path.join(folder, n + '.grey.glb'), {'asset': {'version': '2.0'}, 'scene': 0, 'scenes': [{'nodes': [0]}], 'nodes': [{'name': n, 'mesh': 0}], 'meshes': [{'name': n, 'primitives': [{'attributes': {'POSITION': 0, 'NORMAL': 1, 'TEXCOORD_0': 2}, 'indices': 3, 'material': 0}]}], 'materials': [{'name': 'TMP_Grey', 'pbrMetallicRoughness': {'baseColorFactor': [.5, .5, .5, 1], 'metallicFactor': 0, 'roughnessFactor': .9}}],
             'bufferViews': [view(0, c * 12), view(c * 12, c * 12), view(c * 24, c * 8), view(i0, len(idx) * 4)], 'accessors': [{'bufferView': 0, 'componentType': 5126, 'count': c, 'type': 'VEC3', 'min': [min(q[i] for q in pos) for i in range(3)], 'max': [max(q[i] for q in pos) for i in range(3)]}, {'bufferView': 1, 'componentType': 5126, 'count': c, 'type': 'VEC3'}, {'bufferView': 2, 'componentType': 5126, 'count': c, 'type': 'VEC2'}, {'bufferView': 3, 'componentType': 5125, 'count': len(idx), 'type': 'SCALAR'}]}, b); made.append(n)
    return made


def numbers(g, b, i):
    a = g['accessors'][i]; n = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]; f = {5120: 'b', 5121: 'B', 5122: 'h', 5123: 'H', 5125: 'I', 5126: 'f'}[a['componentType']]; v = g['bufferViews'][a['bufferView']]; size = struct.calcsize(f) * n; step = v.get('byteStride', size); at = v.get('byteOffset', 0) + a.get('byteOffset', 0)
    L = [struct.unpack_from(f'<{n}{f}', b, at + j * step) for j in range(a['count'])]; return [x[0] for x in L] if n == 1 else L


def matrix(n):
    if 'matrix' in n: m = n['matrix']; return [[m[c * 4 + r] for c in range(4)] for r in range(3)]
    x, y, z, w = n.get('rotation', (0, 0, 0, 1)); s = n.get('scale', (1, 1, 1)); t = n.get('translation', (0, 0, 0)); R = [[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]
    return [[R[r][c] * s[c] for c in range(3)] + [t[r]] for r in range(3)]


def triangles(g, b):
    """(material name, 3 points, 3 texture points or None) for each triangle, in the part's own space."""
    def walk(i, M):
        n = g['nodes'][i]; A = matrix(n); M = [[sum(M[r][k] * A[k][c] for k in range(3)) + (M[r][3] if c == 3 else 0) for c in range(4)] for r in range(3)]
        if 'mesh' in n:
            for p in g['meshes'][n['mesh']]['primitives']:
                if p.get('mode', 4) != 4: continue
                P = [tuple(M[r][0] * q[0] + M[r][1] * q[1] + M[r][2] * q[2] + M[r][3] for r in range(3)) for q in numbers(g, b, p['attributes']['POSITION'])]; U = numbers(g, b, p['attributes']['TEXCOORD_0']) if 'TEXCOORD_0' in p['attributes'] else None; I = numbers(g, b, p['indices']) if 'indices' in p else range(len(P)); m = g['materials'][p['material']].get('name', '') if 'material' in p else ''
                for j in range(0, len(I) - 2, 3): t = I[j:j + 3]; yield m, [P[x] for x in t], [U[x] for x in t] if U else None
        for c in n.get('children', []): yield from walk(c, M)
    for r in g['scenes'][g.get('scene', 0)]['nodes']: yield from walk(r, [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0]])


def inside_out(T, R):
    """Pieces whose faces look inwards. The engine draws only the outside, so they would be holes. Piece = triangles that share points."""
    boss, key = {}, lambda q: tuple(round(x, 4) for x in q)
    def top(a):
        while boss.setdefault(a, a) != a: boss[a] = boss[boss[a]]; a = boss[a]
        return a
    for _, V, _ in T: a, b, c = map(key, V); boss[top(b)] = top(a); boss[top(c)] = top(a)
    pieces = {}
    for m, V, _ in T: pieces.setdefault(top(key(V[0])), []).append((m, V))
    out = []
    for L in pieces.values():
        edges, vol, area = {}, 0, 0
        for m, V in L:
            K = [key(q) for q in V]
            for i in range(3): e = (K[i], K[(i + 1) % 3]); edges[e] = edges.get(e, 0) + 1
        closed = all(edges.get((b, a), 0) == c for (a, b), c in edges.items()); at = L[0][1][0] if closed else R     # an open piece is judged from behind the wall
        for m, (A, B, C) in L: e, q = [B[i] - A[i] for i in range(3)], [C[i] - A[i] for i in range(3)]; c = (e[1] * q[2] - e[2] * q[1], e[2] * q[0] - e[0] * q[2], e[0] * q[1] - e[1] * q[0]); vol += sum((A[i] - at[i]) * c[i] for i in range(3)) / 6; area += math.sqrt(sum(x * x for x in c)) / 2
        if vol < (-1e-9 if closed else -area) and area > 1e-4: P = [q for _, V in L for q in V]; out.append((L[0][0], [sum(q[i] for q in P) / len(P) for i in range(3)], area))
    return sorted(out, key=lambda x: -x[2])


def check(k, n, f):
    p = k['parts'][n]; bad = []
    try: g, b = read_glb(f); T = list(triangles(g, b))
    except (ValueError, KeyError, IndexError, struct.error, OSError) as e: return [f'can\'t be read: {e!r}. Export plain GLB, without compression'], ''
    if not T: return ['is empty'], ''
    V = [q for _, t, _ in T for q in t]; w, h, d = p['size']; o = p.get('over', {}); lo = [min(q[i] for q in V) for i in range(3)]; hi = [max(q[i] for q in V) for i in range(3)]
    for s, edge, is_, way in (('left', -o.get('left', 0), lo[0], -1), ('right', w + o.get('right', 0), hi[0], 1), ('bottom', -o.get('bottom', 0), lo[1], -1), ('top', h + o.get('top', 0), hi[1], 1), ('back', -d - o.get('back', 0), lo[2], -1), ('front', o.get('front', 0), hi[2], 1)):
        if (is_ - edge) * way > TOL: bad.append(f'{s}: goes to {is_:.3f} m, allowed is {edge:.3f}')
    for s in SIDES:
        if not p[s]: continue
        ax = 0 if s in ('left', 'right') else 1; plane = {'left': 0, 'right': w, 'bottom': 0, 'top': h}[s]; back, front = k['joints'][p[s]]; E = [q for q in V if abs(q[ax] - plane) <= TOL]; long = h if ax == 0 else w
        if not E: bad.append(f'{s} joint "{p[s]}": nothing lies on the plane {"xy"[ax]} = {plane:g}, so a gap stays open'); continue
        for name, have, need in (('starts', min(q[1 - ax] for q in E), 0), ('ends', max(q[1 - ax] for q in E), long), ('back', min(q[2] for q in E), back), ('front', max(q[2] for q in E), front)):
            if abs(have - need) > TOL: bad.append(f'{s} joint "{p[s]}": {name} at {have:.3f} m, must be {need:.3f}')
    wrong = {m for m, _, _ in T} - set(p['materials'])
    if wrong: bad.append(f'materials that aren\'t ordered: {", ".join(sorted(x or "(none)" for x in wrong))}. Allowed: {", ".join(p["materials"])}')
    if len(T) > p['triangles']: bad.append(f'{len(T):,} triangles, allowed are {p["triangles"]:,}')
    scale = {}
    for m, (A, B, C), U in T:
        e, q = [B[i] - A[i] for i in range(3)], [C[i] - A[i] for i in range(3)]; c = (e[1] * q[2] - e[2] * q[1], e[2] * q[0] - e[0] * q[2], e[0] * q[1] - e[1] * q[0]); s = scale.setdefault(m, [0, 0])
        if U: s[0] += math.sqrt(sum(x * x for x in c)) / 2; s[1] += abs((U[1][0] - U[0][0]) * (U[2][1] - U[0][1]) - (U[2][0] - U[0][0]) * (U[1][1] - U[0][1])) / 2
    turned = inside_out(T, (w / 2, h / 2, -d - 10))
    if turned: bad.append(f'{len(turned)} of its pieces are inside out, in the game they are holes: ' + ', '.join(f'{m} near x {c[0]:.2f} y {c[1]:.2f}' for m, c, _ in turned[:4]) + '. Turn their faces around')
    for m, s in scale.items():
        if s[1] <= 1e-9: bad.append(f'{m}: has no texture layout'); continue
        v = math.sqrt(s[0] / s[1])
        if abs(v / k['metres_per_texture'] - 1) > .2: bad.append(f'{m}: one texture covers {v:.2f} m, must be {k["metres_per_texture"]:g} m, or it looks sharper or blurrier than its neighbours')
    return bad, f'{len(T):,} triangles, {hi[0] - lo[0]:.2f} x {hi[1] - lo[1]:.2f} x {hi[2] - lo[2]:.2f} m'


def brief(k, n, f):
    p = k['parts'][n]; w, h, d = p['size']; o = p.get('over', {}); D = os.path.dirname(os.path.abspath(f)).replace(os.sep, '/'); here = os.path.dirname(os.path.abspath(__file__)).replace(os.sep, '/'); what = lambda m: k['materials'][m]['what'] if isinstance(k['materials'][m], dict) else k['materials'][m]; others = [x for x in k['parts'] if x != n]
    j = lambda s: f'joint "{p[s]}": the material goes from z = {k["joints"][p[s]][0]:g} to {k["joints"][p[s]][1]:g} exactly on this plane, along the whole side' if p[s] else 'open, nothing joins here'
    return f'''You make ONE part and nothing else: "{n}" of the kit "{k['name']}".

**The part:** {p['only']}.{' **Not:** ' + p['not'] + '.' if p.get('not') else ''}
**It belongs to:** {k['what']}. {f'Others make {", ".join(others)} at this moment. Don{chr(39)}t make them.' if others else ''} Don't change the kit sheet. If something in it can't work, stop and say so.

**Fixed, to 3 millimetres**
- Metres. X right, Y up, front looks to +Z. (Blender: X right, Z up, front to -Y. Apply all transforms, export GLB with "+Y up", without compression.)
- x 0 to {w:g}, y 0 to {h:g}, z {-d:g} to 0. The origin is the left lower front corner. {'May stick out: ' + ', '.join(f'{s} {v:g} m' for s, v in o.items()) if o else 'Nothing sticks out'}.
- left, x = 0: {j('left')}
- right, x = {w:g}: {j('right')}
- bottom, y = 0: {j('bottom')}
- top, y = {h:g}: {j('top')}
- Materials with exactly these names: {'; '.join(f'{m} ({what(m)})' for m in p['materials'])}. Plain colours will do, the real ones are put on for all parts together.
- Texture layout: one texture covers {k['metres_per_texture']:g} m everywhere, u = x / {k['metres_per_texture']:g}, v = height / {k['metres_per_texture']:g} on the front. Then rows run on into the next part. Wood grain runs along each piece.
{''.join(f'- Others count on this, keep it exactly: {x}: {v}' + chr(10) for x, v in p.get('card', {}).items())}{''.join(f'- Fit to the part "{q}", {x}: {k["parts"][q]["card"][x]}' + chr(10) for q, L in p.get('reads', {}).items() for x in L)}- At most {p['triangles']:,} triangles. Spend them on what one sees from the street.

**The look all makers share**
{chr(10).join('- ' + x for x in k['look'])}
- References: {', '.join(k.get('refs', [])) or 'none given. Think of the real thing: how is it built, which piece lies on which'}

**Your files:** the script `{D}/{n}.py`, its result `{D}/{n}.glb` and pictures `{D}/{n}_*.jpg`. Nothing else.

**Done means**
1. `python "{here}/kit.py" check "{D}/{os.path.basename(f)}" {n}` says "fits".
2. You have looked at it: `<blender> -b --factory-startup -P "{here}/shot.py" -- "{D}/{n}.glb" "{D}/{n}_look.jpg"` shows it from the front, slanting and close, with light from one side. A real one has thickness, depth and pieces that lie on each other. A flat box with lines is not done. Improve it at least once after looking.

**Report, at most 80 words:** triangles, what you improved after looking, what is weakest, what the director must know.'''


def finish(k, name, old):
    m = k['materials'].get(name)
    if not isinstance(m, dict) or 'colour' not in m: return old, []
    pic = m.get('pictures', {}); G = {'name': name, 'pbrMetallicRoughness': {'baseColorFactor': [1, 1, 1, 1] if 'colour' in pic else [*m['colour'], 1], 'metallicFactor': m.get('metal', 0), 'roughnessFactor': m.get('rough', .8)}}; return G, [(x, pic[x]) for x in ('colour', 'normal') if x in pic]


def place(k, folder, where):
    g = {'asset': {'version': '2.0'}, 'scene': 0, 'scenes': [{'nodes': []}], 'nodes': [], 'meshes': [], 'materials': [], 'accessors': [], 'bufferViews': []}; b = bytearray(); base, mats, tris, greys = {}, {}, 0, set()
    def shift(o, by): return {q: ({**shift(v, by), 'index': v['index'] + by} if isinstance(v, dict) and 'index' in v else shift(v, by)) for q, v in o.items()} if isinstance(o, dict) else o
    for n in dict.fromkeys(x for x, _, _ in where):
        f = os.path.join(folder, n + '.glb')
        if not os.path.exists(f): f = os.path.join(folder, n + '.grey.glb'); greys.add(n)
        if not os.path.exists(f): stop(f'{n} is neither made nor grey. First:  kit.py grey')
        s, sb = read_glb(f); b += bytes(-len(b) % 4); at = len(b); b += sb; v0, a0, m0, i0, t0, s0 = (len(g.get(x, [])) for x in ('bufferViews', 'accessors', 'meshes', 'images', 'textures', 'samplers'))
        for v in s.get('bufferViews', []): g['bufferViews'].append({**v, 'buffer': 0, 'byteOffset': v.get('byteOffset', 0) + at})
        for a in s['accessors']: g['accessors'].append({**a, 'bufferView': a['bufferView'] + v0} if 'bufferView' in a else a)
        for x, L in (('images', [{**i, **({'bufferView': i['bufferView'] + v0} if 'bufferView' in i else {})} for i in s.get('images', [])]), ('samplers', s.get('samplers', [])), ('textures', [{**t, **{q: t[q] + z for q, z in (('source', i0), ('sampler', s0)) if q in t}} for t in s.get('textures', [])])):
            if L: g.setdefault(x, []).extend(L)
        own = []
        for m in s.get('materials', []):                                                  # one material for one name in the whole thing, the kit's own look before a maker's
            if m.get('name') not in mats:
                new, pics = finish(k, m.get('name'), shift(m, t0)); mats[m.get('name')] = len(g['materials']); g['materials'].append(new)
                for kind, file in pics:
                    g.setdefault('images', []).append({'uri': file}); g.setdefault('textures', []).append({'source': len(g['images']) - 1}); ref = {'index': len(g['textures']) - 1}
                    if kind == 'colour': new['pbrMetallicRoughness']['baseColorTexture'] = ref
                    else: new['normalTexture'] = ref
            own.append(mats[m.get('name')])
        for m in s['meshes']: g['meshes'].append({**m, 'primitives': [{**p, 'attributes': {q: v + a0 for q, v in p['attributes'].items()}, **({'indices': p['indices'] + a0} if 'indices' in p else {}), **({'material': own[p['material']]} if 'material' in p else {})} for p in m['primitives']]})
        if s.get('extensionsUsed'): g['extensionsUsed'] = sorted(set(g.get('extensionsUsed', [])) | set(s['extensionsUsed']))
        base[n] = (s, m0, sum(1 for _ in triangles(s, sb)))
    for i, (n, at, deg) in enumerate(where):
        s, m0, t = base[n]; tris += t; n0 = len(g['nodes']) + 1; g['scenes'][0]['nodes'].append(n0 - 1); g['nodes'].append({'name': f'{n}_{i:03}', 'translation': list(at), 'rotation': [0, math.sin(math.radians(deg) / 2), 0, math.cos(math.radians(deg) / 2)], 'children': [r + n0 for r in s['scenes'][s.get('scene', 0)]['nodes']]})
        for q in s['nodes']: g['nodes'].append({**{x: v for x, v in q.items() if x not in ('camera', 'skin', 'extensions')}, **({'mesh': q['mesh'] + m0} if 'mesh' in q else {}), **({'children': [c + n0 for c in q['children']]} if q.get('children') else {})})
    write_glb(os.path.join(folder, 'whole.glb'), g, b)
    with open(os.path.join(folder, 'placed.json'), 'w', encoding='utf-8', newline='\n') as h: json.dump({'units': 'at: metres, Y up, front to +Z. unreal: centimetres, for parts that Unreal imported from GLB', 'parts': [{'part': n, 'at': list(a), 'turn': t, 'unreal': {'location': [round(a[0] * 100, 2), round(a[2] * 100, 2), round(a[1] * 100, 2)], 'yaw': -t}} for n, a, t in where]}, h, indent=1)
    return tris, greys


def main():
    sys.stdout.reconfigure(encoding='utf-8'); p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('do', choices=['example', 'plan', 'grey', 'brief', 'check', 'place']); p.add_argument('kit'); p.add_argument('part', nargs='?'); a = p.parse_args(); folder = os.path.dirname(os.path.abspath(a.kit))
    if a.do == 'example':
        if os.path.exists(a.kit): stop(f'{a.kit} exists already')
        os.makedirs(folder, exist_ok=True)
        with open(a.kit, 'w', encoding='utf-8', newline='\n') as h: json.dump(EXAMPLE, h, indent=1)
        print(f'{a.kit}: change it, then  kit.py plan'); return 0
    k = load(a.kit); bad, hint, where = plan(k)
    if bad: print('The plan doesn\'t hold yet:\n' + '\n'.join('  ' + x for x in bad)); return 1
    if a.part and a.part not in k['parts']: stop(f'no part is called {a.part}. There are: {", ".join(k["parts"])}')
    if a.do == 'plan': print(f'{len(k["parts"])} parts, {len(where)} places: ' + ', '.join(f'{n} {sum(x == n for x, _, _ in where)} times' for n in k['parts']) + '. Everything meets with the right joint' + ''.join('\nHint: ' + x for x in hint)); return 0
    if a.do == 'grey': print(f'grey blocks: {", ".join(grey(k, folder)) or "none needed"}'); return 0
    if a.do == 'brief':
        if not a.part: stop('brief for which part?')
        print(brief(k, a.part, a.kit)); return 0
    if a.do == 'check':
        fault = 0
        for n in [a.part] if a.part else k['parts']:
            f = os.path.join(folder, n + '.glb')
            if not os.path.exists(f): print(f'{n}: not made yet'); fault = 1; continue
            b, t = check(k, n, f); fault |= bool(b); print(f'{n}: ' + ('fits. ' + t if not b else 'doesn\'t fit' + (f' ({t})' if t else '') + ''.join('\n  ' + x for x in b)))
        return fault
    tris, greys = place(k, folder, where); print(f'whole.glb and placed.json: {len(where)} pieces, {tris:,} triangles' + (f'. Still grey: {", ".join(sorted(greys))}' if greys else '')); return 0


if __name__ == '__main__': sys.exit(main())
