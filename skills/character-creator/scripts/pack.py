"""Packs MakeHuman's CC0 body into studio/data.js, which the creator loads. Only needed to rebuild the data.
python pack.py <folder with mpfb/ and skins>   Needs numpy and Pillow."""
import sys, os, json, gzip, base64, io, glob, numpy as np
from PIL import Image
R = sys.argv[1]; MH = R + '/data/mpfb/'; OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'studio')
groups = {k: np.concatenate([np.arange(a, b + 1) for a, b in r]) for k, r in json.load(open(MH + 'mesh_metadata/basemesh_vertex_groups.json')).items()}
v, vt, f, ft, g = [], [], [], [], ''
for l in open(MH + '3dobjs/base.obj'):
    p = l.split()
    if not p: continue
    if p[0] == 'v': v.append([float(x) for x in p[1:4]])
    elif p[0] == 'vt': vt.append([float(x) for x in p[1:3]])
    elif p[0] == 'g': g = p[1]
    elif p[0] == 'f' and g == 'body': q = [x.split('/') for x in p[1:]]; f.append([int(x[0]) - 1 for x in q]); ft.append([int(x[1]) - 1 for x in q])
v = np.array(v); f = np.array(f); ft = np.array(ft); n = len(v)
joints = sorted(k for k in groups if k.startswith('joint-')); extra = np.concatenate([groups['helper-l-eye'], groups['helper-r-eye']] + [groups[j] for j in joints])
keep = np.concatenate([np.arange(13380), extra]); new = np.full(n, -1); new[keep] = np.arange(len(keep)); used, ftn = np.unique(ft, return_inverse=True); ftn = ftn.reshape(ft.shape)
blob, head = io.BytesIO(), {}
def put(name, a, **k): head[name] = dict(at=blob.tell(), n=int(a.size), type=a.dtype.name, **k); blob.write(a.tobytes()); blob.write(b'\0' * (-blob.tell() % 4))
put('v', v[keep].astype('f4')); put('f', new[f].astype('u2')); put('uv', np.array(vt)[used].astype('f4')); put('fuv', ftn.astype('u2'))
def read(p):
    i, d = [], []
    with (gzip.open if p.endswith('.gz') else open)(p, 'rt') as h:
        for l in h:
            q = l.split()
            if len(q) == 4 and q[0][0] != '#' and new[int(q[0])] >= 0: i.append(new[int(q[0])]); d.append([float(x) for x in q[1:]])
    o = np.argsort(i); return np.array(i, int)[o], np.array(d).reshape(-1, 3)[o]
targets = {}
def add(name, p):
    i, d = read(p)
    if not len(i): return
    s = float(np.abs(d).max()) / 32000 or 1; put('t:' + name, np.diff(np.r_[0, i]).astype('u2')); put('d:' + name, np.round(d / s).astype('i2')); targets[name] = s
T = MH + 'targets/'
for g_ in ('female', 'male'):
    for a in ('child', 'young', 'old'):
        for r in ('asian', 'african', 'caucasian'): add(f'race/{r}-{g_}-{a}', T + f'macrodetails/{r}-{g_}-{a}.target.gz')
        for m in ('min', 'average', 'max'):
            for w in ('min', 'average', 'max'): add(f'build/{g_}-{a}-{m}-{w}', T + f'macrodetails/universal-{g_}-{a}-{m}muscle-{w}weight.target.gz')
        for h in ('min', 'max'): add(f'height/{g_}-{a}-{h}', T + f'macrodetails/height/{g_}-{a}-averagemuscle-averageweight-{h}height.target.gz')
for d in 'head forehead eyebrows eyes nose cheek mouth chin ears neck asym torso arms hands'.split():
    for p in sorted(glob.glob(T + d + '/*.target.gz')): add(f'{d}/' + os.path.basename(p)[:-10], p)
for p in sorted(glob.glob(R + '/data/targets/faceunits/*.target*')):
    if 'eyeLook' not in p: add('face/' + os.path.basename(p).split('.')[0], p)
rig = json.load(open(MH + 'rigs/standard/rig.game_engine.json')); W = json.load(open(MH + 'rigs/standard/weights.game_engine.json'))['weights']; bones = []
def visit(p):
    for b, q in rig.items():
        if (q.get('parent') or '') == p: bones.append(b); visit(b)
visit(''); w = np.zeros((13380, len(bones)), 'f4')
for b, q in W.items():
    if b in bones:
        for i, x in q:
            if i < 13380: w[i, bones.index(b)] = x
top = np.argsort(-w, 1)[:, :4]; tw = np.take_along_axis(w, top, 1); tw /= np.maximum(tw.sum(1, keepdims=True), 1e-6); put('wi', top.astype('u1')); put('ww', np.round(tw * 255).astype('u1'))
jo = {j: [int(new[i]) for i in groups[j]] for j in joints}
def cube(q): return q.get('cube_name') if q.get('strategy') == 'CUBE' else None
meta = dict(head=head, targets=targets, eyes=dict(l=[int(new[i]) for i in groups['helper-l-eye']], r=[int(new[i]) for i in groups['helper-r-eye']]), joints=jo, mouth=jo['joint-mouth'],
            bones=[dict(name=b, parent=bones.index(rig[b]['parent']) if rig[b].get('parent') in bones else -1, joint=cube(rig[b]['head']), at=rig[b]['head'].get('default_position')) for b in bones])
m = json.dumps(meta, separators=(',', ':')).encode(); m += b' ' * (-len(m) % 4); raw = np.array([len(m)], 'u4').tobytes() + m + blob.getvalue(); z = gzip.compress(raw, 9)
skins = {}
for n_, p in dict(young_man='young_asian_male', man='middleage_asian_male', old_man='old_asian_male', young_woman='young_asian_female').items():
    b = io.BytesIO(); Image.open(glob.glob(f'{R}/sys/skins/{p}/*.png')[0]).convert('RGB').resize((2048, 2048), Image.LANCZOS).save(b, 'WEBP', quality=84, method=6); skins[n_] = base64.b64encode(b.getvalue()).decode()
open(OUT + '/data.js', 'w').write('// MakeHuman body, shapes, skeleton and skins, all CC0. Made by scripts/pack.py\nglobalThis.PACK=' + json.dumps(base64.b64encode(z).decode()) + ';\nglobalThis.SKINS=' + json.dumps(skins) + ';\n')
print('targets', len(targets), 'bones', len(bones), 'raw MB', round(len(raw) / 1e6, 1), 'file MB', round(os.path.getsize(OUT + '/data.js') / 1e6, 1), 'uv', len(used), 'joints missing', [b['name'] for b in meta['bones'] if not b['joint']])
