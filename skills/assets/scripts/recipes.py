#!/usr/bin/env python3
"""Every made file knows how it was made. So nothing is made twice, nothing needs to be stored twice, and nobody reads long logs. No packages needed.

  recipes.py add barrel --cmd "blender -b -P art/barrel.py -- {rust} {out}" --from art/barrel.py --out "art/out/SM_Barrel_{kind}.glb" [--each new:rust=0 old:rust=0.8]
  recipes.py make [barrel ...] [--jobs 3] [--force]     makes only what changed. One line of answer, the logs lie in .recipes
  recipes.py list [words]                               one line for each: size, up to date or not
  recipes.py prove [barrel ...]                         makes it again beside the old one. The same to the last byte? Then it needn't be stored
  recipes.py drop  <barrel ...>                         takes proven files off the disk. "make" brings them back
  recipes.py space <folder>                             where the gigabytes are and what could go. Changes nothing
  recipes.py pack  <folder> [--undo]                    Windows: stores files smaller, every program still reads them as before

Recipes lie in art/recipes.json (--file). Run it from the folder of the game. {python} is this Python, {out} the file to make, {kind} the name before the colon in --each.
A file somebody changed by hand is never overwritten and never dropped."""
import argparse, collections, concurrent.futures, hashlib, json, os, shlex, shutil, subprocess, sys, time, zlib
STORE = '.recipes'


def digest(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()


def size(n): return f'{n / 1e9:.1f} GB' if n >= 1e9 else f'{n / 1e6:.0f} MB' if n >= 1e7 else f'{n / 1e6:.1f} MB' if n >= 1e5 else f'{n / 1e3:.0f} kB'
def fill(t, d):
    for k, v in d.items(): t = t.replace('{' + k + '}', str(v))
    return t


def read(f, empty):
    try:
        with open(f, encoding='utf-8') as h: return json.load(h)
    except OSError: return empty
    except ValueError as e: sys.exit(f'{f} is not valid JSON: {e}')


def write(f, x):
    os.makedirs(os.path.dirname(os.path.abspath(f)), exist_ok=True)
    with open(f + '.new', 'w', encoding='utf-8', newline='\n') as h: json.dump(x, h, indent=1, ensure_ascii=False)
    os.replace(f + '.new', f)


class Job:
    """One file to make."""
    def __init__(j, name, r, kind=None, values=None):
        j.name = f'{name}:{kind}' if kind else name; j.family = name; d = {'python': sys.executable, 'kind': kind or '', **(values or {})}; j.out = fill(r['out'], d); j.values = d; j.cmd = r['cmd']; j.needs = r['from']
        j.told = j.cmd + '|' + j.out + '|' + json.dumps(values or {}, sort_keys=True)

    def wants(j):
        gone = [f for f in j.needs if not os.path.isfile(f)]
        if gone: raise OSError(f'{gone[0]} is not there, and it is made from it')
        return hashlib.sha256((j.told + '|'.join(digest(f) for f in j.needs)).encode()).hexdigest()

    def state(j, S):
        s = S.get(j.name); here = os.path.isfile(j.out)
        try: same = s and s['wants'] == j.wants()
        except OSError as e: return f'broken: {e}'
        if here and s and digest(j.out) != s['is']: return 'changed by hand'
        if here and not s: return 'there, but not made by this recipe'
        return 'up to date' if here and same else 'dropped' if same and s.get('dropped') else 'must be made'

    def run(j, out):
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); os.makedirs(STORE, exist_ok=True); log = os.path.join(STORE, j.name.replace(':', '_') + '.log'); d = {**j.values, 'out': out}
        words = [fill(w, d) for w in (shlex.split(j.cmd.replace('\\', '/')))]
        with open(log, 'wb') as h:
            try: end = subprocess.run(words, stdout=h, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL).returncode
            except OSError as e: h.write(str(e).encode()); end = 1
        if end == 0 and os.path.isfile(out): return None
        with open(log, encoding='utf-8', errors='replace') as h: tail = [x.rstrip()[:200] for x in h if x.strip()][-6:]
        return '\n'.join([f'{j.name}: ' + (f'ended with {end}' if end else f'made no {out}') + f', the whole log is {log}', *('    ' + x for x in tail)])


def jobs(R, names):
    L = [Job(n, r, k, v) for n, r in R.items() for k, v in (r.get('each') or {None: None}).items()]
    if not names: return L
    out = [j for j in L if j.name in names or j.family in names]; bad = [n for n in names if not any(n in (j.name, j.family) for j in L)]
    if bad: sys.exit(f'no recipe is called {bad[0]}. There are: {", ".join(list(R)[:20])}')
    return out


def make(L, S, state, force, many):
    todo, by_hand, broken = [], [], []
    for j in L:
        t = j.state(S)
        if t.startswith('broken'): broken.append(f'{j.name}: {t[8:]}')
        elif t in ('changed by hand', 'there, but not made by this recipe') and not force: by_hand.append(f'{j.name}: {j.out} is {t}, left alone. --force overwrites it')
        elif t != 'up to date' or force: todo.append(j)
    t0 = time.time(); bad = []
    def one(j): w = j.wants(); part = j.out + '.part' + os.path.splitext(j.out)[1]; e = j.run(part); return j, w, part, e
    with concurrent.futures.ThreadPoolExecutor(many) as pool:
        for j, w, part, e in pool.map(one, todo):
            if e:
                bad.append(e)
                if os.path.exists(part): os.remove(part)
                continue
            os.replace(part, j.out); new = digest(j.out); old = S.get(j.name, {}); back = old.get('dropped') and old['wants'] == w; S[j.name] = {'wants': w, 'is': new, 'bytes': os.path.getsize(j.out), 'proven': bool(old.get('proven') and old['wants'] == w and old['is'] == new)}; write(state, S)
            if back and old['is'] != new: bad.append(f'{j.name}: came back different from before it was dropped. Has the program that makes it been updated? Look at it')
    print(f'{len(todo) - len(bad)} made, {len(L) - len(todo) - len(by_hand) - len(broken)} were up to date, {time.time() - t0:.0f} s'); print('\n'.join(by_hand + broken + bad), end='\n' if by_hand + broken + bad else ''); return bool(bad or broken)


AGAIN = {'Intermediate': 'the engine, at the next build', 'DerivedDataCache': 'the engine, slowly at the next start', 'Binaries': 'the compiler', 'Library': 'Unity, at the next start', '.godot': 'Godot, at the next start', '.import': 'Godot, at the next start', 'node_modules': 'npm install', '__pycache__': 'Python', 'obj': 'the compiler'}
SAVED = {'Cooked': 'the next package', 'StagedBuilds': 'the next package', 'Logs': 'nobody, only old logs', 'Crashes': 'nobody, only old crashes', 'ShaderDebugInfo': 'the engine', 'Shaders': 'the engine', 'Temp': 'the engine'}
WORK = set('pkl npz npy cache tmp bak blend1 blend2 abc bin'.split())


def space(root):
    if not os.path.isdir(root): sys.exit(f'no such folder: {root}')
    names = set(os.listdir(root)); kind = 'unreal' if any(x.endswith('.uproject') for x in names) else 'unity' if {'Assets', 'ProjectSettings'} <= names else 'other'; total = 0; again, ext, large = collections.Counter(), collections.Counter(), collections.defaultdict(list); why = {}; rare = collections.Counter(); sample = collections.defaultdict(list)
    for d, ds, fs in os.walk(root):
        rel = os.path.relpath(d, root).replace(os.sep, '/').split('/'); key = None
        for i, p in enumerate(rel):
            if p == '.git': key = '.git'; why[key] = 'history. Smaller only without the large files in it, see the reference'
            elif p in AGAIN and (p not in ('Library', 'obj', 'Binaries', 'Intermediate') or kind in ('unity', 'unreal')): key = p; why[key] = 'made again by ' + AGAIN[p]
            elif i and rel[i - 1] == 'Saved' and p in SAVED and kind == 'unreal': key = 'Saved/' + p; why[key] = 'made again by ' + SAVED[p]
            if key in ('Binaries', 'Intermediate') and i and not os.path.isdir(os.path.join(root, *rel[:i], 'Source')): key = None     # a bought plugin without its code can't be made again
            if key: break
        for f in fs:
            p = os.path.join(d, f)
            try: st = os.stat(p)
            except OSError: continue
            n = st.st_size; total += n
            if key: again[key] += n; continue
            e = f.rsplit('.', 1)[-1].lower() if '.' in f else '(none)'; ext[e] += n; large[n].append(p)
            if n > 4000: sample[e].append((n, p))
    twins = 0
    for n, L in large.items():
        if n > 4000 and len(L) > 1: twins += n * (len(L) - len({digest(p) for p in L}))
    print(f'{root}: {size(total)}\n'); free = sum(v for k, v in again.items() if k != '.git')
    for k, v in again.most_common(): print(f'  {size(v):>8}  {k}: {why[k]}') if v > total * .002 else None
    for e, n in ext.most_common(8):
        a = b = 0
        for k in range(24):                                                               # blocks spread evenly over all bytes of that kind, packed the way Windows does
            at = (k + .5) / 24 * sum(m for m, _ in sample[e])
            for m, p in sample[e]:
                if at < m: break
                at -= m
            else: break
            with open(p, 'rb') as h: h.seek(int(min(at, max(0, m - 65536)))); q = h.read(65536)
            for i in range(0, len(q), 16384): c = q[i:i + 16384]; a += len(c); b += min(len(c), -(-len(zlib.compress(c, 1)) // 4096) * 4096)
        g = 1 - b / a if a else 0; print(f'  {size(n):>8}  .{e}' + (', work files between two steps' if e in WORK else '') + (f', about {g:.0%} smaller when packed' if g > .15 else '')) if n > total * .002 else None
    print(f'  {size(twins):>8}  of it the same file twice (stock.py check names them)'); print(f'\n{size(free)} ({free / max(total, 1):.0%}) can be made again by programs. Close the engine first, and ask the person before removing anything: the next start takes longer'); return 0


def pack(root, undo):
    if os.name != 'nt': sys.exit('only Windows has this in the file system that comes with it. On a Mac or Linux leave it, or use a file system that packs, like btrfs or zfs')
    if not os.path.isdir(root): sys.exit(f'no such folder: {root}')
    if os.path.splitdrive(os.path.abspath(root))[1].strip('\\/').split('\\')[0].lower() in ('windows', '') : sys.exit('not on that folder')
    before = shutil.disk_usage(root).free; r = subprocess.run(['compact.exe', '/u' if undo else '/c', '/s:' + os.path.abspath(root), '/i', '/q', '/a', '/exe:xpress16k'], capture_output=True)
    if r.returncode: sys.exit('Windows refused: ' + r.stdout.decode(errors='replace').strip()[-300:])
    n = shutil.disk_usage(root).free - before; print(f'{size(abs(n))} {"more" if n >= 0 else "less"} free on the disk. The files are the same for every program. A file that is written again is stored in full again, so this is for what rests: sources, old builds, libraries'); return 0


def main():
    sys.stdout.reconfigure(encoding='utf-8', errors='replace'); p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('do', choices=['add', 'make', 'list', 'prove', 'drop', 'space', 'pack']); p.add_argument('names', nargs='*'); p.add_argument('--cmd'); p.add_argument('--from', dest='needs', nargs='+'); p.add_argument('--out'); p.add_argument('--each', nargs='+', default=[]); p.add_argument('--jobs', type=int, default=2); p.add_argument('--force', action='store_true'); p.add_argument('--undo', action='store_true'); p.add_argument('--file', default='art/recipes.json'); a = p.parse_args()
    if a.do in ('space', 'pack'):
        if len(a.names) != 1: sys.exit(f'{a.do} needs one folder')
        return space(a.names[0]) if a.do == 'space' else pack(a.names[0], a.undo)
    R = read(a.file, {}); state = os.path.join(STORE, 'state.json'); S = read(state, {})
    if a.do == 'add':
        if len(a.names) != 1 or not (a.cmd and a.needs and a.out): sys.exit('add needs a name, --cmd, --from and --out')
        if '{out}' not in a.cmd: sys.exit('the command must say {out} where the name of the file goes, so that a trial never touches the real one')
        E = {}
        for e in a.each:
            k, _, rest = e.partition(':'); E[k] = dict(x.split('=', 1) for x in rest.split(',') if '=' in x)
        if E and '{kind}' not in a.out: sys.exit('several kinds need {kind} in --out, or they overwrite each other')
        old = [n for n, r in R.items() if n != a.names[0] and {j.out for j in jobs({n: r}, [])} & {j.out for j in jobs({'x': {'cmd': a.cmd, 'from': a.needs, 'out': a.out, 'each': E}}, [])}]
        if old: sys.exit(f'{old[0]} already makes that file')
        R[a.names[0]] = {'cmd': a.cmd, 'from': [x.replace('\\', '/') for x in a.needs], 'out': a.out.replace('\\', '/'), **({'each': E} if E else {})}; write(a.file, R); print(f'{a.names[0]} is in {a.file}, {max(1, len(E))} file{"s" if len(E) > 1 else ""}. Now  recipes.py make {a.names[0]}'); return 0
    if not R: sys.exit(f'no recipes in {a.file} yet:  recipes.py add')
    if a.do == 'list':
        L = [j for j in jobs(R, []) if all(w.lower() in (j.name + j.out).lower() for w in a.names)]
        for j in L[:60]: s = S.get(j.name, {}); print(f'{j.name}  {j.out}  {size(s.get("bytes", 0))}, {j.state(S)}' + (', proven' if s.get('proven') else ''))
        print(f'{len(L)} files' + (', the first 60 shown' if len(L) > 60 else '')); return 0
    L = jobs(R, a.names)
    if a.do == 'make': return make(L, S, state, a.force, max(1, a.jobs))
    if a.do == 'prove':
        bad = 0
        for j in L:
            if (t := j.state(S)) != 'up to date': print(f'{j.name}: {t}. First  recipes.py make'); bad = 1; continue
            part = j.out + '.proof' + os.path.splitext(j.out)[1]; e = j.run(part); same = not e and digest(part) == S[j.name]['is']
            if os.path.exists(part): os.remove(part)
            S[j.name]['proven'] = same; write(state, S); bad |= not same; print(e or f'{j.name}: ' + ('the same to the last byte, needn\'t be stored' if same else 'comes out a little different each time, so it must be stored. A fixed seed and no date in the file help'))
        return bad
    if not a.names: sys.exit('drop needs names')
    n = bad = 0
    for j in L:
        t = j.state(S); s = S.get(j.name, {})
        if t != 'up to date' or not s.get('proven'): print(f'{j.name}: stays, ' + (t if t != 'up to date' else 'not proven yet:  recipes.py prove')); bad = 1; continue
        os.remove(j.out); s['dropped'] = True; n += s['bytes']; write(state, S)
    print(f'{size(n)} freed'); return bad


if __name__ == '__main__': sys.exit(main())
