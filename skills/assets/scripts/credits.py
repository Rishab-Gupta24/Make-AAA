#!/usr/bin/env python3
"""Has every file from outside its line in CREDITS.md, and is any placeholder left? No packages needed.

  credits.py <project folder> [--credits docs/CREDITS.md] [--own Art/Made,Audio/Made]

Looks at pictures, sounds, models, fonts and films. A file is known when CREDITS.md names it, or a folder above it that ends in /, or when a
library.json beside it does (see library.py). --own names folders with your own work. Placeholders are files with TMP in the name.
Exit code 1 when a source is missing."""
import argparse, json, os, re, sys
KINDS = {'png', 'jpg', 'jpeg', 'tga', 'tif', 'tiff', 'exr', 'hdr', 'dds', 'webp', 'gif', 'svg', 'wav', 'ogg', 'mp3', 'flac', 'm4a', 'fbx', 'obj', 'glb', 'gltf', 'blend', 'abc', 'usd', 'usdz', 'vox', 'ttf', 'otf', 'woff', 'woff2', 'mp4', 'webm', 'mov', 'uasset', 'unitypackage'}
SKIP = {'.git', '.godot', '.vs', 'node_modules', 'Library', 'Temp', 'Logs', 'Intermediate', 'Saved', 'Binaries', 'DerivedDataCache', 'Build', 'build', 'builds', 'dist', 'captures', '__pycache__'}


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('folder'); p.add_argument('--credits', default='docs/CREDITS.md'); p.add_argument('--own', default=''); a = p.parse_args()
    if not os.path.isdir(a.folder): sys.exit(f'no such folder: {a.folder}')
    try:
        with open(os.path.join(a.folder, a.credits), encoding='utf-8') as f: text = f.read().replace('\\', '/')
    except OSError: sys.exit(f'{a.credits} is missing. Without it nobody knows what may be shipped')
    words = {w.strip('`*[]() ') for line in text.split('\n') if line.startswith('|') for w in line.split('|')[1:2]}; words |= set(re.findall(r'`([^`]+)`', text)); words.discard('')
    folders = [w.rstrip('/') for w in words if w.endswith('/')] + [o.strip().strip('/') for o in a.own.replace('\\', '/').split(',') if o.strip()]; found, unknown, tmp = 0, [], []
    for d, ds, fs in os.walk(a.folder):
        ds[:] = [x for x in ds if x not in SKIP]; listed = set()
        for up in (d, os.path.dirname(d)):
            try:
                with open(os.path.join(up, 'library.json'), encoding='utf-8') as f: listed |= {os.path.normpath(os.path.join(up, x['file'])) for e in json.load(f).values() for x in e['files'].values()}
            except (OSError, ValueError, KeyError, TypeError, AttributeError): pass
        for n in fs:
            if n.rsplit('.', 1)[-1].lower() not in KINDS: continue
            found += 1; path = os.path.normpath(os.path.join(d, n)); r = os.path.relpath(path, a.folder).replace(os.sep, '/')
            if re.search(r'(^|[_\-. ])TMP([_\-. ]|$)', n, re.I): tmp.append(r); continue
            if not (r in words or n in words or path in listed or any(r.startswith(x + '/') for x in folders)): unknown.append(r)
    for title, L in (('Nobody wrote down where these come from', unknown), ('Placeholders still here', tmp)):
        if L: print(f'{title}: {len(L)}'); print('\n'.join('  ' + x for x in sorted(L)[:40])); print(f'  ... and {len(L) - 40} more' if len(L) > 40 else '', end='\n' if len(L) > 40 else '')
    print(f'{found} files looked at, {len(unknown)} without a source, {len(tmp)} placeholders'); return bool(unknown)


if __name__ == '__main__': sys.exit(main())
