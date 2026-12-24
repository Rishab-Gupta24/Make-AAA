"""Reads what an Unreal package (.uasset, .umap) says about itself, without Unreal. No packages needed.

Adapted from readUasset in Lexicon, https://github.com/MakersWorkbench/lexicon
Copyright 2026 TheMakersWorkbench. Licensed under the Apache License 2.0, see licences/Lexicon-Apache-2.0.txt.
Changed for Make-AAA: rewritten in Python, names ending in a number, soft references, levels, facts such as triangles and size."""
import re, struct

FACTS = ('Triangles', 'Vertices', 'Dimensions', 'Duration', 'NaniteEnabled')
SMALL = {'BodySetup', 'AssetImportData', 'FbxStaticMeshImportData', 'NavCollision', 'MetaData', 'PackageMetaData'}


def fact(b, key):
    k = key.encode(); at = b.find(struct.pack('<i', len(k) + 1) + k + b'\0')
    while at >= 0:
        p = at + 5 + len(k); n = struct.unpack_from('<i', b, p)[0] if p + 4 <= len(b) else 0
        if 1 < n < 40 and b[p + 3 + n:p + 4 + n] == b'\0' and re.fullmatch(rb'[\w.,]+', b[p + 4:p + 3 + n]): return b[p + 4:p + 3 + n].decode('latin1')
        at = b.find(struct.pack('<i', len(k) + 1) + k + b'\0', at + 1)
    return None


def picture(b):
    """The small picture the editor keeps in the package, as PNG or JPEG bytes, or None."""
    i = b.find(b'\x89PNG\r\n\x1a\n')
    if i >= 0:
        e = b.find(b'IEND', i)
        if e > 0: return b[i:e + 8]
    i = b.find(b'\xff\xd8\xff')
    if i >= 0:
        e = b.find(b'\xff\xd9', i)
        if e > i + 500: return b[i:e + 2]
    return None


def read(b):
    """{'cls', 'needs': packages it can't load without, 'may': packages it names softly, 'facts', 'source': checksum of the imported file}"""
    if len(b) < 64 or b[:4] != b'\xc1\x83\x2a\x9e': raise ValueError('not an Unreal package')
    at = 4
    def num(f='<i'):
        nonlocal at; v = struct.unpack_from(f, b, at)[0]; at += 4; return v
    def text():
        nonlocal at; n = num(); size = -n * 2 if n < 0 else n
        if size > len(b) - at: raise ValueError('unknown layout')
        s = b[at:at + size]; at += size; return s.decode('utf-16-le' if n < 0 else 'latin1', 'replace').rstrip('\0')
    try:
        legacy = num()
        if legacy != -4: num()
        v4 = num(); v5 = num() if legacy <= -8 else 0; num()
        if v5 >= 1016: at += 24
        n = num('<I'); at += n * 20                                                               # in two steps: num() moves on too
        if v5 < 1016: num()
        text(); stripped = bool(num('<I') & 0x80000000); names_n, names_at = num(), num()
        if v5 >= 1008: at += 8
        if not stripped and v4 >= 516: text()
        if v4 >= 459: at += 8
        out_n, out_at, in_n, in_at = num(), num(), num(), num()
        if v5 >= 1015: at += 16
        if v5 >= 1014: at += 4
        depends = num(); soft_n, soft_at = (num(), num()) if v4 >= 516 else (0, 0)
        if not all(0 <= n < 1e6 for n in (names_n, out_n, in_n, soft_n)): raise ValueError('unknown layout')
        at = names_at; names = []
        for _ in range(names_n):
            names.append(text())
            if v4 >= 504: at += 4
        def name():
            i, n = num(), num(); return names[i] + (f'_{n - 1}' if n > 0 else '')                    # Unreal keeps "T_Brick_1" as "T_Brick" and a number
        at = in_at; imports = []
        for _ in range(in_n):
            name(); cls = name(); num(); own = name(); imports.append((cls, own))
            if v4 >= 520 and not stripped: at += 8
            if v5 >= 1003: at += 4
        cls = None
        for i in range(out_n):
            at = out_at + i * ((depends - out_at) // out_n); c = num(); num()
            if v4 >= 508: num()
            if num() == 0 and c < 0:
                k = imports[-c - 1][1]
                if cls is None and k not in ('MetaData', 'PackageMetaData') or cls in SMALL and k not in SMALL: cls = k
        at = soft_at; may = {name() for _ in range(soft_n)}
    except (struct.error, IndexError, ZeroDivisionError) as e: raise ValueError(f'unknown layout ({e})')
    keep = lambda L: {n for n in L if n.startswith('/') and not n.startswith(('/Script/', '/Engine/', '/Temp/'))}
    source = re.search(rb'"FileMD5"\s*:\s*"([0-9a-f]{32})"', b)
    return {'cls': cls, 'needs': keep(n for c, n in imports if c == 'Package'), 'may': keep(may), 'facts': {k: v for k in FACTS if (v := fact(b, k))}, 'source': source and source[1].decode()}
