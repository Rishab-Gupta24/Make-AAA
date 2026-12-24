#!/usr/bin/env python3
"""What does the game already have, what uses it, and what is wrong with it? Only reads. Unreal files are read without Unreal.

  stock.py find "wooden barrel" --in <game> [<another game of yours>] [--kind model]   before making or downloading anything
  stock.py uses SM_Barrel --in <game>                                                 before changing, renaming or deleting it
  stock.py check --in <game>                                                          missing, too heavy, twice, named by nothing
  stock.py sheet "barrel" --in <game> --out captures/stock.jpg                        one numbered picture of them (needs Pillow)

Kinds: model, texture, material, sound, animation, level, other. check ends with 1 when something is broken.
"Nothing names it" is never "safe to delete": a name can be built while the game runs, or typed in a console."""
import argparse, collections, difflib, hashlib, io, json, os, re, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import uasset

PLAIN = {**dict.fromkeys('glb gltf fbx obj blend abc usd usdz vox dae stl'.split(), 'model'), **dict.fromkeys('png jpg jpeg tga tif tiff exr hdr dds webp ktx2 psd bmp'.split(), 'texture'), **dict.fromkeys('wav ogg mp3 flac m4a'.split(), 'sound'), **dict.fromkeys('mat tres material'.split(), 'material'), **dict.fromkeys('anim'.split(), 'animation')}
CODE = set('c cc cpp cxx h hpp cs js mjs cjs ts tsx jsx lua luau gd py rs java kt go hx gml html css vue svelte json ini cfg toml yaml yml xml csv txt tscn tres unity prefab asset mat controller scene godot gdshader shader usf ush glsl hlsl uproject uplugin'.split())
SKIP = {'.git', '.godot', '.vs', '.claude', 'node_modules', 'Library', 'Temp', 'Logs', 'Intermediate', 'Saved', 'Binaries', 'DerivedDataCache', 'Build', 'build', 'builds', 'dist', 'captures', '__pycache__', 'docs'}
SAME = [set(g.split()) for g in ('car vehicle auto truck van', 'stone rock boulder', 'tree fir pine cedar', 'gun pistol rifle weapon', 'man woman person character people npc', 'house building hut', 'street road asphalt', 'fence railing', 'barrel drum', 'box crate', 'lamp light lantern', 'step footstep', 'dirt mud soil ground')]
MOST = {'tris': 250_000, 'pixels': 4096}


def kind_of(cls):
    c = cls or ''
    for word, kind in (('Anim', 'animation'), ('BlendSpace', 'animation'), ('Texture', 'texture'), ('Material', 'material'), ('Sound', 'sound'), ('MetaSound', 'sound'), ('Mesh', 'model'), ('World', 'level')):
        if word in c: return kind
    return 'other'


def plain_facts(path, ext, b):
    """Size of pictures, triangles and files a model points at."""
    f, missing = {}, []
    try:
        if ext == 'png' and b[:4] == b'\x89PNG': f['size'] = struct.unpack('>II', b[16:24])
        elif ext in ('jpg', 'jpeg'):
            i = 2
            while i < len(b) - 9 and b[i] == 0xff:
                if b[i + 1] in (0xc0, 0xc1, 0xc2): f['size'] = struct.unpack('>HH', b[i + 5:i + 9])[::-1]; break
                i += 2 + struct.unpack('>H', b[i + 2:i + 4])[0]
        elif ext in ('glb', 'gltf'):
            g = json.loads(b[20:20 + struct.unpack('<I', b[12:16])[0]] if ext == 'glb' else b); acc = g.get('accessors', [])
            f['tris'] = sum(acc[p['indices'] if 'indices' in p else p['attributes']['POSITION']]['count'] // 3 for m in g.get('meshes', []) for p in m['primitives'] if p.get('mode', 4) == 4)
            missing = [u for x in g.get('images', []) + g.get('buffers', []) if (u := x.get('uri')) and not u.startswith('data:') and not os.path.exists(os.path.join(os.path.dirname(path), u.replace('%20', ' ')))]
    except (ValueError, KeyError, IndexError, struct.error, TypeError) as e: return f, missing, f'can\'t be read ({type(e).__name__})'
    return f, missing, None


class Game:
    def __init__(g, root):
        g.root = os.path.abspath(root); g.items, g.by, g.users, g.texts, g.levels = [], {}, collections.defaultdict(set), [], 0; g.roots = {}
        if not os.path.isdir(g.root): sys.exit(f'no such folder: {root}')
        g.unreal = any(f.endswith('.uproject') for f in os.listdir(g.root))
        for d, ds, fs in os.walk(g.root):
            ds[:] = sorted(x for x in ds if x not in SKIP); rel = os.path.relpath(d, g.root).replace(os.sep, '/')
            if g.unreal and os.path.basename(d) == 'Content' and (rel == 'Content' or 'Plugins/' in rel): g.roots[rel] = '/Game' if rel == 'Content' else '/' + rel.split('/')[-2]
            for n in sorted(fs): g.add(os.path.join(d, n), (rel + '/' if rel != '.' else '') + n)
        g.by = {i['name'].lower(): i for i in g.items}
        g.read_code()

    def add(g, path, rel):
        stem, _, ext = os.path.basename(rel).rpartition('.'); ext = ext.lower()
        if ext in ('uasset', 'umap'):
            home = max((r for r in g.roots if rel.startswith(r + '/')), key=len, default=None); name = (g.roots[home] + rel[len(home):] if home else '/' + rel).rsplit('.', 1)[0]
            with open(path, 'rb') as f: b = f.read()
            part = '__External' in rel; it = {'name': name, 'stem': stem, 'rel': rel, 'path': path, 'bytes': len(b), 'facts': {}, 'missing': [], 'bad': None, 'needs': set(), 'hash': None, 'package': True, 'kind': 'level' if ext == 'umap' else 'other', 'cls': None}
            try:
                u = uasset.read(b); it.update(cls=u['cls'], needs=u['needs'] - {name}, hash=u['source']); it['kind'] = 'level' if ext == 'umap' else kind_of(u['cls']); t = u['facts']; it['facts'] = {k: v for k, v in (('tris', int(t['Triangles'].replace(',', '')) if t.get('Triangles', '').replace(',', '').isdigit() else None), ('verts', int(t['Vertices']) if t.get('Vertices', '').isdigit() else None), ('size', tuple(map(int, re.findall(r'\d+', t['Dimensions'])[:2])) if 'Dimensions' in t else None), ('seconds', float(t['Duration']) if re.fullmatch(r'\d+(\.\d+)?', t.get('Duration', '')) else None), ('nanite', t.get('NaniteEnabled') == 'True' or None)) if v is not None}
                for n in (u['needs'] | u['may']) - {name}: g.users[n.lower()].add(('level' if ext == 'umap' or part else 'asset', rel, 0, 'needs it' if n in u['needs'] else 'names it, loads it later'))
            except ValueError as e: it['bad'] = str(e)
            g.levels += ext == 'umap'
            if not part: g.items.append(it)
            return
        if ext in PLAIN and not (g.unreal and not any(rel.startswith(r + '/') for r in g.roots)):    # beside Content lie sources, not the game
            with open(path, 'rb') as f: b = f.read()
            facts, missing, bad = plain_facts(path, ext, b); guid = None
            if os.path.exists(path + '.meta'):
                with open(path + '.meta', encoding='utf-8', errors='replace') as f: m = re.search(r'^guid: (\w+)', f.read(), re.M); guid = m and m[1]
            g.items.append({'name': rel, 'stem': stem, 'rel': rel, 'path': path, 'bytes': len(b), 'facts': facts, 'missing': missing, 'bad': bad or (None if b else 'is empty'), 'needs': set(), 'hash': hashlib.md5(b).hexdigest() if b else None, 'package': False, 'kind': PLAIN[ext], 'cls': ext, 'guid': guid})
        if ext in CODE and os.path.getsize(path) < 5e6 and not re.search(r'(^|[/.])(secrets?|credentials?)\.|package-lock', rel, re.I):
            with open(path, encoding='utf-8', errors='replace') as f: g.texts.append((rel, f.read()))

    def read_code(g):
        """Words and quoted names in code and data, and names put together while the game runs."""
        g.words, g.files, g.built = {}, {}, []; seen = set()
        for rel, text in g.texts:
            tool = g.unreal and rel.endswith('.py')
            for no, line in enumerate(text.split('\n'), 1):
                if len(line) > 200_000: continue
                at = ('script' if tool else 'code', rel, no)
                for w in set(re.findall(r'\w[\w-]*', line)): g.words.setdefault(w.lower(), []).append(at) if len(g.words.get(w.lower(), ())) < 30 else None
                for w in set(re.findall(r'[\w.\-]+\.\w{2,6}\b', line)): g.files.setdefault(w.lower(), []).append(at)
                if tool or rel.endswith(('.ini', '.csv')): continue
                for q in re.findall(r'"([^"\n]{3,90})"|\'([^\'\n]{3,90})\'|`([^`\n]{3,90})`', line):
                    s = next(x for x in q if x) if any(q) else ''; hole = r'%[-\d.]*[sdif]|\{[^}]*\}|\$\{[^}]*\}|\*'; open_end = re.search(r'[_/\-]$', s) and not re.search(r'\s', s)
                    if not (open_end or re.search(hole, s)) or s in seen or re.search(r'\s', s): continue
                    seen.add(s); last = re.split(r'[/.](?=[^/.]*$)', re.sub(hole, '\0', s))
                    if '/' in s and s.startswith('/') and re.match(r'/\w+/', s): body, whole = re.sub(hole, '\0', s).split('.')[0], True
                    else: body, whole = re.sub(hole, '\0', re.sub(r'\.\w{2,5}$', '', s)).split('/')[-1] or re.sub(hole, '\0', s), False
                    if len(re.sub(r'[\W\d_]', '', body.replace('/Game', ''))) < 2: continue
                    pattern = '.+'.join(re.escape(p) for p in body.split('\0')) + ('.+' if open_end else ''); g.built.append((re.compile(('' if whole else r'(?:.*/)?') + pattern + '$', re.I), s, at))

    def uses(g, it):
        """(sure, maybe): each a list of (kind, file, line, how)."""
        sure = sorted(g.users.get(it['name'].lower(), ())) if it['package'] else []; own = it['rel']
        if it['package']: hits = g.words.get(it['stem'].lower(), [])
        else:
            hits = list(g.files.get(os.path.basename(own).lower(), [])) + (g.words.get(it['guid'], []) if it.get('guid') else [])
            if not hits and len(it['stem']) > 3 and re.search(r'[_\-\d]', it['stem']): hits = g.words.get(it['stem'].lower(), [])
        sure += [(k, f, n, 'by name') for k, f, n in hits if f != own and k != 'script']
        maybe = [(k, f, n, f'a name built from "{s}"') for p, s, (k, f, n) in g.built if p.match(it['name'] if it['package'] else own.rsplit('.', 1)[0])] + [(k, f, n, 'by a script') for k, f, n in hits if k == 'script']
        rest = re.sub(r'^[A-Z][A-Za-z]{0,3}_', '', it['stem'])                                # "A_Sit" is often "A_" + "Sit" from a data file
        if not sure and rest != it['stem'] and len(rest) > 2: maybe += [(k, f, n, f'without its prefix, as "{rest}"') for k, f, n in g.words.get(rest.lower(), []) if k != 'script']
        return sure, maybe


def told(it):
    f = it['facts']; return ', '.join(x for x in (it['cls'] or it['kind'], f"{f['tris']:,} triangles" if 'tris' in f else f"{f['verts']:,} points" if 'verts' in f else '', 'Nanite' if f.get('nanite') else '', '{} x {}'.format(*f['size']) if 'size' in f else '', f"{f['seconds']:.1f} s" if 'seconds' in f else '', f"{it['bytes'] / 1e6:.1f} MB") if x)


def look(games, words, kind):
    ask = [w for w in re.findall(r'\w+', words.lower()) if w not in ('a', 'the', 'with', 'of', 'and')]; out = []; every = {p for g in games for i in g.items for p in parts(i)}
    for w in ask: close = difflib.get_close_matches(w, every, 1, .8); out.append({w, w.rstrip('s')} | next((s for s in SAME if w.rstrip('s') in s), set()) | set(close))
    hits = []
    for g in games:
        for i in g.items:
            if kind and i['kind'] != kind: continue
            p = parts(i); low = i['name'].lower(); n = sum(1. if w in p or w in low else .7 if o & p else 0 for w, o in zip(ask, out))
            if n or not ask: hits.append((-n, len(low), g, i))
    best = min((h[0] for h in hits), default=0); return [(g, i) for n, _, g, i in sorted(hits, key=lambda h: h[:2]) if n <= best * .6]


def parts(i): return {x.lower() for x in re.findall(r'[A-Z]?[a-z]+|[A-Z]+(?![a-z])|\d+', i['name'].split('/Game/')[-1])}


def check(g):
    bad, warn, unread = [], [], []; same = collections.defaultdict(list); lost = []
    for i in g.items:
        f = i['facts']; n = i['name']
        if i['bad']: (unread if 'layout' in i['bad'] else bad).append(f'{n}: {i["bad"]}')
        gone = [d for d in i['needs'] if d.lower() not in g.by and any(d.startswith(r + '/') for r in g.roots.values())] + i['missing']
        if gone: bad.append(f'{n}: needs {", ".join(sorted(gone)[:3])}{f" and {len(gone) - 3} more" if len(gone) > 3 else ""}, not there')
        if f.get('tris', f.get('verts', 0)) > MOST['tris'] and not f.get('nanite'): warn.append(f'{n}: heavy, {told(i)}')
        if 'size' in f and max(f['size']) > MOST['pixels']: warn.append(f'{n}: more pixels than anybody sees, {told(i)}')
        if i['hash'] and i['kind'] in ('texture', 'sound', 'model') and (not i['package'] or i['kind'] != 'model') and i['bytes'] > 2000: same[(i['hash'], i['package'], i['kind'])].append(n)
        if i['kind'] != 'level' and i['cls'] != 'ObjectRedirector' and not i['name'].startswith(tuple(r + '/' for r in g.roots.values() if r != '/Game') or ('\0',)):
            sure, maybe = g.uses(i)
            if not sure and not maybe: lost.append(i)
    twice = [f'{L[0]}: the same file as {", ".join(L[1:4])}{f" and {len(L) - 4} more" if len(L) > 4 else ""}' for L in same.values() if len(L) > 1]; lost.sort(key=lambda i: -i['bytes'])
    print(f'{len(g.items)} assets, {g.levels} levels, {len(g.texts)} files of code and data in {os.path.basename(g.root)}')
    for title, L in (('🔴 Broken', bad), ('🟠 Heavy', warn), ('🟡 There twice', twice), ('⚫ Not read, this tool doesn\'t know that version of Unreal. What they use is missing below', unread), (f'⚪ Nothing names it, {sum(i["bytes"] for i in lost) / 1e6:.0f} MB. Ask before deleting, a name can be built in a way no reader sees', [f'{i["name"]}: {told(i)}' for i in lost])):
        if L: print(f'\n{title}: {len(L)}'); print('\n'.join('  ' + x for x in L[:15])); print(f'  ... and {len(L) - 15} more' if len(L) > 15 else '', end='\n' if len(L) > 15 else '')
    if not g.items: sys.exit('nothing found: is this the folder of the game?')
    return 1 if bad else 0


def sheet(hits, out):
    try: from PIL import Image, ImageDraw, ImageStat
    except ImportError: sys.exit('This needs Pillow:  python -m pip install pillow')
    cells, empty = [], 0
    for g, i in hits:
        if len(cells) == 48: break
        try:
            with open(i['path'], 'rb') as f: b = f.read()
            p = uasset.picture(b) if i['package'] else b if i['kind'] == 'texture' else None; im = Image.open(io.BytesIO(p)).convert('RGB') if p else None
        except Exception: im = None                                                       # a damaged or unknown picture must not stop the sheet
        if im and i['package'] and ImageStat.Stat(im.convert('L')).stddev[0] < 6 and i['kind'] == 'model': empty += 1; continue
        if im: im.thumbnail((200, 200)); cells.append((im, i))
    if not cells: sys.exit('none of them has a picture inside. In Unreal: save them once in the editor')
    s = Image.new('RGB', (8 * 210, ((len(cells) + 7) // 8) * 236), (24, 24, 24)); d = ImageDraw.Draw(s)
    for n, (im, i) in enumerate(cells): x, y = n % 8 * 210 + 5, n // 8 * 236 + 5; s.paste(im, (x, y)); d.text((x, y + 204), f'{n + 1} {i["stem"][:28]}', fill=(240, 220, 90)); print(n + 1, i['name'], told(i), sep='  ')
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); s.save(out, quality=88); print(f'{len(cells)} of {len(hits)} in {out}' + (f'. {empty} models have an empty picture: they were imported in the background. Open and save them once in the editor' if empty else ''))


def main():
    sys.stdout.reconfigure(encoding='utf-8', errors='replace'); p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('do', choices=['find', 'uses', 'check', 'sheet']); p.add_argument('what', nargs='?', default=''); p.add_argument('--in', dest='games', nargs='+', default=['.']); p.add_argument('--kind', choices=['model', 'texture', 'material', 'sound', 'animation', 'level', 'other']); p.add_argument('--out', default='captures/stock.jpg'); a = p.parse_args(); games = [Game(x) for x in a.games]
    if a.do == 'check': return max(check(g) for g in games)
    if a.do == 'uses':
        if not a.what: sys.exit('uses needs a name')
        w = a.what.lower().replace('\\', '/'); hits = [(g, i) for g in games for i in g.items if w in (i['name'].lower(), i['stem'].lower(), i['rel'].lower(), os.path.basename(i['rel']).lower())]
        if not hits: sys.exit(f'no asset is called {a.what}. Try:  stock.py find "{a.what}"')
        for g, i in hits:
            sure, maybe = g.uses(i); print(f'{i["name"]}  ({told(i)})')
            for title, L in (('Used by', sure), ('Perhaps used by', maybe)):
                if L: print(f'  {title} {len(L)}:'); print('\n'.join(f'    {k}: {f}{f":{n}" if n else ""}  {how}' for k, f, n, how in L[:20])); print(f'    ... and {len(L) - 20} more' if len(L) > 20 else '', end='\n' if len(L) > 20 else '')
            if not sure and not maybe: print('  Nothing names it. That is not "safe to delete": ask, and run the game without it first')
        return 0
    hits = look(games, a.what, a.kind)
    if not hits: print(f'Nothing like "{a.what}". Try two other words before making it'); return 1
    if a.do == 'sheet': return sheet(hits, a.out)
    for g, i in hits[:40]: print(f'{os.path.basename(g.root) + ": " if len(games) > 1 else ""}{i["name"]}  ({told(i)})')
    print(f'{len(hits)} found' + (', the best 40 shown' if len(hits) > 40 else '')); return 0


if __name__ == '__main__': sys.exit(main())
