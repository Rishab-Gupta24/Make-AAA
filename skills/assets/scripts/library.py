#!/usr/bin/env python3
"""A small library of free materials, each with its source. No packages needed.

  library.py list                         what is here
  library.py use <folder> [id ...]        copy materials into a game, with their credits (all, or only some)
  library.py get <id> --res 2k --to <folder>    the same material sharper, from its own site (1k, 2k, 4k, 8k)
  library.py check [folder]               every file has a source, a licence and the right checksum. Exit code 1 if not
  library.py add <id> "<what it is>" [--kind hdri]    put another Poly Haven asset into the library

Files: _D colour (sRGB), _N relief (DirectX green, as Unreal wants it; for Unity and Godot flip green),
_ARM shade, roughness, metal in red, green, blue (not sRGB)."""
import argparse, datetime, hashlib, json, os, shutil, sys, urllib.request
HERE = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'library')); BOOK = os.path.join(HERE, 'library.json'); API = 'https://api.polyhaven.com/'
MAPS = {'D': ('Diffuse',), 'N': ('nor_dx',), 'ARM': ('arm',)}; FREE = {'CC0-1.0': 'https://creativecommons.org/publicdomain/zero/1.0/'}
NEED = ('about', 'kind', 'source', 'authors', 'licence', 'licence_url', 'fetched', 'files')


def web(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'make-aaa-toolkit'}), timeout=60) as r: return r.read()


def book(path=BOOK):
    if not os.path.exists(path): return {}
    with open(path, encoding='utf-8') as f: return json.load(f)


def sha(path):
    with open(path, 'rb') as f: return hashlib.sha256(f.read()).hexdigest()


def save(b, folder):
    with open(os.path.join(folder, 'library.json'), 'w', encoding='utf-8', newline='\n') as f: json.dump(b, f, indent=1, ensure_ascii=False, sort_keys=True); f.write('\n')
    L = ['# Where these files come from', '', 'Written by `library.py`. Keep this file next to the materials. CC0 asks for no credit; naming the makers is still right.', '', '| Material | Made by | Source | Licence | Fetched |', '| :--- | :--- | :--- | :--- | :--- |']
    L += [f"| {k}: {v['about']} | {', '.join(v['authors'])} | {v['source']} | [{v['licence']}]({v['licence_url']}) | {v['fetched']} |" for k, v in sorted(b.items())]
    with open(os.path.join(folder, 'CREDITS.md'), 'w', encoding='utf-8', newline='\n') as f: f.write('\n'.join(L) + '\n')


def fetch(id, res, folder, about=None, kind='texture'):
    """One asset from Poly Haven. The checksum the site publishes must fit, or nothing is kept."""
    if not id.replace('_', '').replace('-', '').isalnum(): sys.exit(f'not an id: {id}')
    info, files = json.loads(web(API + 'info/' + id)), json.loads(web(API + 'files/' + id)); os.makedirs(os.path.join(folder, id), exist_ok=True); out = {}
    want = {'SKY': files['hdri'][res]['hdr']} if kind == 'hdri' else {m: files[n][res].get('jpg') or files[n][res]['png'] for m, ns in MAPS.items() for n in ns if n in files and res in files[n]}
    for m, d in want.items():
        if not d['url'].startswith('https://dl.polyhaven.org/'): sys.exit(f"unexpected address {d['url']}")
        data = web(d['url'])
        if hashlib.md5(data).hexdigest() != d['md5']: sys.exit(f'{id} {m}: the download is damaged')
        name = f"{id}/{id}_{m}.{d['url'].rsplit('.', 1)[1]}"
        with open(os.path.join(folder, name), 'wb') as f: f.write(data)
        out[m] = dict(file=name, sha256=hashlib.sha256(data).hexdigest())
    e = dict(about=about or info['name'], kind=kind, source='https://polyhaven.com/a/' + id, authors=sorted(info['authors']), licence='CC0-1.0', licence_url=FREE['CC0-1.0'], fetched=datetime.date.today().isoformat(), resolution=res, files=out)
    if info.get('dimensions') and kind != 'hdri': e['size_m'] = round(info['dimensions'][0] / 1000, 2)
    return e


def check(folder):
    b, bad = book(os.path.join(folder, 'library.json')), []
    if not b: bad.append(f'no library.json in {folder}')
    known = {'library.json', 'CREDITS.md'}
    for k, v in b.items():
        bad += [f'{k}: no {n}' for n in NEED if not v.get(n)]
        if v.get('licence') not in FREE: bad.append(f"{k}: licence {v.get('licence')} is not on the free list")
        for f in v.get('files', {}).values():
            p = os.path.join(folder, f['file']); known.add(f['file'])
            if not os.path.exists(p): bad.append(f"{k}: {f['file']} is missing")
            elif sha(p) != f['sha256']: bad.append(f"{k}: {f['file']} is not the file that was written down")
    for d, _, fs in os.walk(folder):
        for f in fs:
            r = os.path.relpath(os.path.join(d, f), folder).replace(os.sep, '/')
            if r not in known: bad.append(f'{r}: nobody wrote down where it comes from')
    return b, bad


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); s = a.add_subparsers(dest='do', required=True)
    s.add_parser('list'); p = s.add_parser('use'); p.add_argument('folder'); p.add_argument('ids', nargs='*'); p = s.add_parser('get'); p.add_argument('id'); p.add_argument('--res', default='2k', choices=('1k', '2k', '4k', '8k')); p.add_argument('--to', required=True)
    p = s.add_parser('check'); p.add_argument('folder', nargs='?', default=HERE); p = s.add_parser('add'); p.add_argument('id'); p.add_argument('about'); p.add_argument('--kind', default='texture', choices=('texture', 'hdri')); p.add_argument('--res', default='1k'); o = a.parse_args(); b = book()
    if o.do == 'list':
        for k, v in sorted(b.items()): print(f"{k:28s} {v['about']}" + (f", {v['size_m']} m wide" if v.get('size_m') else ''))
    elif o.do == 'use':
        ids = o.ids or sorted(b); gone = [i for i in ids if i not in b]
        if gone: sys.exit(f"not in the library: {', '.join(gone)}")
        mine = book(os.path.join(o.folder, 'library.json'))
        for i in ids:
            os.makedirs(os.path.join(o.folder, i), exist_ok=True); mine[i] = b[i]
            for f in b[i]['files'].values(): shutil.copyfile(os.path.join(HERE, f['file']), os.path.join(o.folder, f['file']))
        save(mine, o.folder); print(f'{len(ids)} materials in {o.folder}, credits in CREDITS.md')
    elif o.do == 'get':
        mine = book(os.path.join(o.folder if hasattr(o, 'folder') else o.to, 'library.json')); old = b.get(o.id, {}); os.makedirs(o.to, exist_ok=True); mine[o.id] = fetch(o.id, o.res, o.to, old.get('about'), old.get('kind', 'texture')); save(mine, o.to); print(o.id, o.res, 'in', o.to)
    elif o.do == 'add': b[o.id] = fetch(o.id, o.res, HERE, o.about, o.kind); save(b, HERE); print('added', o.id)
    else:
        b, bad = check(o.folder); print('\n'.join(bad) if bad else f'{len(b)} assets, every file has its source and is unchanged'); return bool(bad)


if __name__ == '__main__': sys.exit(main())
