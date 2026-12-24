#!/usr/bin/env python3
"""From "this doesn't look real" to the word that fixes it, and how to build it. No packages needed.

  keywords.py find "skin looks like plastic"      the 3 best entries, complete. -n 5 for more, --in light,people to narrow
  keywords.py show "global illumination" noise    entries by name or other name
  keywords.py list [part]                         only the names
  keywords.py engine [folder of Unreal]           are all settings and classes named here in YOUR version? 1 to 3 minutes
  keywords.py check                               is the library itself in order?"""
import argparse, concurrent.futures as cf, glob, math, os, re, sys
HERE = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'library')); FIELDS = ['also', 'wrong', 'do', 'unreal', 'start', 'proof', 'not', 'cost']
SHOW = [('wrong', 'Looks wrong when'), ('not', 'NOT the answer when'), ('do', 'Do'), ('unreal', 'In Unreal'), ('start', 'Start with'), ('proof', 'Proof'), ('cost', 'Cost')]
STOP = set('a an the and or of in on at to is are was be it its this that as like looks look looking seems feels feel very too so not no with my our from for i you we they he she more much really just when does doesn dont don isn t s have has there their them if by but game thing things all every'.split())
SAME = {'lamp': 'light', 'lighting': 'light', 'lit': 'light', 'plasticky': 'plastic', 'waxy': 'wax', 'photo': 'real', 'realistic': 'real', 'coat': 'cloth', 'jacket': 'cloth', 'clothing': 'cloth', 'clothes': 'cloth', 'shirt': 'cloth', 'road': 'street', 'feet': 'foot', 'legs': 'foot', 'sliding': 'slide', 'glide': 'slide', 'skating': 'slide', 'repeating': 'repeat', 'repetitive': 'repeat', 'tiles': 'tile', 'tiling': 'tile', 'colours': 'colour', 'color': 'colour', 'colors': 'colour', 'colorful': 'colourful', 'laggy': 'choppy', 'lag': 'choppy', 'stutters': 'stutter', 'stuttering': 'stutter', 'punches': 'hit', 'punching': 'hit', 'hits': 'hit', 'punch': 'hit', 'blow': 'hit', 'blows': 'hit', 'muddy': 'mush', 'floating': 'float', 'floats': 'float', 'floaty': 'float', 'robotic': 'robot', 'grey': 'gray', 'foggy': 'fog', 'glowing': 'glow', 'glows': 'glow', 'empties': 'empty', 'bare': 'empty', 'lifeless': 'dead', 'blurred': 'blurry', 'faces': 'face', 'eyes': 'eye', 'leaf': 'leaves'}


def load():
    out = []
    for f in sorted(glob.glob(os.path.join(HERE, '*.md'))):
        part = os.path.basename(f)[:-3]
        with open(f, encoding='utf-8') as h: text = h.read()
        for block in re.split(r'^## ', text, flags=re.M)[1:]:
            lines = block.strip().splitlines(); e = {'name': lines[0].strip(), 'part': part}
            for l in lines[1:]:
                k, _, v = l.partition(':')
                if l.strip(): e[k.strip()] = v.strip()
            out.append(e)
    return out


def words(t):
    r = []
    for w in re.findall(r"[a-z0-9]+", t.lower().replace('-', ' ')):
        if w in STOP: continue
        w = SAME.get(w, w)
        for end in ('ing', 'ies', 'es', 'ed', 'ly', 's'):
            if w.endswith(end) and len(w) - len(end) >= 4: w = w[:-len(end)]; break
        r.append(w.rstrip('e') if len(w) > 4 else w)
    return r


def find(E, ask, n):
    docs = [{'name': words(e['name']), 'also': words(e['also']), 'wrong': words(e['wrong']), 'do': words(e['do'])} for e in E]; q = list(dict.fromkeys(words(ask))); have = [set(sum(d.values(), [])) for d in docs]; got = []
    for e, d in zip(E, docs):
        s = 0
        for w in q:
            seen = sum(w in h for h in have)
            if seen: s += math.log(1 + len(E) / seen) * (3 if w in d['name'] else 2.2 if w in d['also'] or w in d['wrong'] else .4 if w in d['do'] else 0)
        for phrase in e['wrong'].split(';'):                                       # several words of the complaint in one and the same complaint here
            p = set(words(phrase)); hit = sum(w in p for w in q)
            if hit > 1: s += 2.5 * hit * hit / max(len(p), len(q))
        names = [e['name'].lower()] + [x.strip().lower() for x in e['also'].split(',')]
        s += 6 * any(re.search(rf'\b{re.escape(x)}\b', ask.lower()) for x in names)
        if s > 1.5: got.append((s, e))
    got.sort(key=lambda x: -x[0]); return [e for s, e in got[:n] if s > got[0][0] * .35]


def show(e): return '\n'.join([f"## {e['name']}   ({e['part']})", f"Also called: {e['also']}"] + [f'{t}: {e[k]}' for k, t in SHOW])


def check(E):
    bad, seen = [], {}
    for e in E:
        for k in FIELDS:
            if not e.get(k): bad.append(f"{e['name']}: no \"{k}\"")
        bad += [f"{e['name']}: unknown line \"{k}\"" for k in e if k not in FIELDS + ['name', 'part']]
        if e['name'].lower() in seen: bad.append(f"{e['name']} is there twice")
        seen[e['name'].lower()] = 1
        if e.get('cost') not in ('free', 'low', 'medium', 'high'): bad.append(f"{e['name']}: cost must be free, low, medium or high")
    return bad


def engine_words(E):
    w = {re.split(r'[ =]', x)[0] for e in E for k in FIELDS for x in re.findall(r'`([^`]+)`', e.get(k, ''))}
    return sorted(x for x in w if not re.search(r'\.(py|json)$', x))


def scan(job):
    files, rx = job; s = set()
    for f in files:
        try:
            with open(f, 'rb') as h: d = h.read()
        except OSError: continue
        s.update(m.group(1).decode() for m in rx.finditer(d)); s.update('ShowFlag.' + m.group(1).decode() for m in re.finditer(rb'^SHOWFLAG_\w+\((?:\d+, *)?(\w+)', d, re.M))
    return s


def engine(E, root):
    if not root:
        found = sorted(glob.glob(os.path.join(os.environ.get('PROGRAMFILES', ''), 'Epic Games', 'UE_*')) + glob.glob('/Users/Shared/Epic Games/UE_*')); root = os.environ.get('UE_ROOT') or (found[-1] if found else '')
    base = os.path.join(root, 'Engine')
    if not root or not os.path.isdir(os.path.join(base, 'Source', 'Runtime')): sys.exit('no Unreal source found. Give the folder that contains "Engine"')
    W = engine_words(E); rx = re.compile(rb'(?<![\w.])(' + b'|'.join(re.escape(x.encode()) for x in sorted(W, key=len, reverse=True)) + rb')(?!\w)'); files = []
    for r in ('Source/Runtime', 'Plugins'):
        for b, ds, fs in os.walk(os.path.join(base, r)):
            ds[:] = [d for d in ds if d not in ('Intermediate', 'Binaries', 'Content', 'ThirdParty', 'Resources')]; files += [os.path.join(b, f) for f in fs if f.endswith(('.h', '.cpp', '.inl'))]
    files += glob.glob(os.path.join(base, 'Config', 'Base*.ini')); got = set()
    with cf.ProcessPoolExecutor(min(6, os.cpu_count() or 2)) as pool:
        for s in pool.map(scan, [(files[i::36], rx) for i in range(36)]): got |= s
    miss = [x for x in W if x not in got]; print(f'{root}: {len(W)} settings and classes, {len(miss)} not in this version'); [print('  missing:', x, ' in ', ', '.join(e['name'] for e in E if f'`{x}' in e.get('unreal', '') + e.get('proof', '') + e.get('start', ''))) for x in miss]; return bool(miss)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('do', choices=['find', 'show', 'list', 'engine', 'check']); p.add_argument('what', nargs='*'); p.add_argument('-n', type=int, default=3); p.add_argument('--in', dest='part', default=''); a = p.parse_args(); E = load()
    if hasattr(sys.stdout, 'reconfigure'): sys.stdout.reconfigure(encoding='utf-8')
    if a.do == 'check':
        bad = check(E); print('\n'.join(bad) or f'{len(E)} keywords, all complete'); return bool(bad)
    if a.do == 'engine': return engine(E, ' '.join(a.what))
    if a.do == 'list':
        for part in dict.fromkeys(e['part'] for e in E):
            if not a.what or part in a.what: print(f"{part}: {', '.join(e['name'] for e in E if e['part'] == part)}")
        return 0
    if not a.what: sys.exit('what looks wrong? For example: keywords.py find "skin looks like plastic"')
    if a.part: E = [e for e in E if e['part'] in a.part.split(',')]
    if a.do == 'find': got = find(E, ' '.join(a.what), a.n)
    else: got = [e for w in a.what for e in E if w.lower() == e['name'].lower() or w.lower() in [x.strip().lower() for x in e['also'].split(',')]]
    if not got: print('Nothing fits. Say it in other words: which thing, and what about it (colour, edge, shine, movement, sound)? keywords.py list shows all names.'); return 1
    print('\n\n'.join(show(e) for e in got)); return 0


if __name__ == '__main__': sys.exit(main())
