#!/usr/bin/env python3
"""Keeps a whole place under control: every factor that makes it look and sound real, on one sheet, each with a state. No packages needed.

  environment.py list                                                  places and conditions there are
  environment.py sheet street night rain --out docs/env/DOCK_STREET.md   one sheet for one place of your game: a place first, then its conditions
  environment.py state docs/env                                        what is still open in all sheets. Ends with 1 while something red is open
  environment.py check                                                 are the lists themselves in order?

States in a sheet: ⬜ open, 🔧 being built, ✅ seen in the running game, ➖ not in this place (say why in "Here")."""
import argparse, collections, glob, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import keywords
HERE = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'environments'))
GROUPS = ['Light', 'Air', 'Ground', 'Built', 'Plants', 'Things', 'People and animals', 'Water and weather', 'Far and sky', 'Sound', 'Movement', 'Camera and colour']
WEIGHT = {'🔴': 0, '🟠': 1, '🟡': 2}


def cells(line): return [c.strip() for c in line.strip().strip('|').split('|')]


def read(f):
    """name, what it is, [(group, weight, factor, in life, start, words, proof)]"""
    with open(f, encoding='utf-8') as h: L = h.read().splitlines()
    rows, group = [], ''
    for l in L:
        if l.startswith('## '): group = l[3:].strip()
        elif l.startswith('|') and not re.match(r'\|\s*(:?-|Weight)', l): rows.append((group, *cells(l)))
    return L[0].lstrip('# ').strip() if L else '', next((l for l in L[1:] if l.strip()), ''), rows


def every(): return {os.path.basename(f)[:-3]: (os.path.basename(os.path.dirname(f)), f) for k in ('places', 'conditions') for f in sorted(glob.glob(os.path.join(HERE, k, '*.md')))}


def check(only=None):
    bad = []; known = {n.strip().lower() for e in keywords.load() for n in [e['name']]}
    for name, (kind, f) in every().items():
        if only and name not in only: continue
        title, what, rows = read(f); seen = set(); least = 40 if kind == 'places' else 18
        if not title or not what or what.startswith(('#', '|')): bad.append(f'{name}: needs a title and one line saying what it is')
        if len(rows) < least: bad.append(f'{name}: {len(rows)} factors, at least {least} wanted')
        for r in rows:
            if len(r) != 7 or not all(r): bad.append(f'{name}: this line needs 6 filled cells: {" | ".join(r)[:90]}'); continue
            g, w, factor, life, start, words, proof = r
            if g not in GROUPS: bad.append(f'{name}: unknown group "{g}"')
            if w not in WEIGHT: bad.append(f'{name}: {factor}: weight must be 🔴 🟠 or 🟡')
            if factor.lower() in seen: bad.append(f'{name}: {factor} is there twice')
            seen.add(factor.lower())
            for x in re.split(r'; ?', words):
                if x != '-' and x.lower() not in known: bad.append(f'{name}: {factor}: no keyword is called "{x}"')
            if len(' '.join(r)) > 520: bad.append(f'{name}: {factor}: too long')
        red = sum(len(r) > 1 and r[1] == '🔴' for r in rows)
        if not 3 <= red <= 14: bad.append(f'{name}: {red} red factors, 3 to 14 make sense')
    return bad


def sheet(names, out):
    E = every(); gone = [n for n in names if n not in E]
    if gone: sys.exit(f'no list called {", ".join(gone)}. There are: {", ".join(E)}')
    if os.path.exists(out): sys.exit(f'{out} exists already. Delete it yourself if its states may go')
    if E[names[0]][0] != 'places': sys.exit('a place comes first, then its conditions')
    by = collections.defaultdict(dict)
    for n in names:                                                                      # a condition says it better than the place: it replaces a factor of the same name
        for g, w, factor, life, start, words, proof in read(E[n][1])[2]: by[g][factor.lower()] = (w, factor, life, start, words, proof, n)
    T = [f'# {os.path.splitext(os.path.basename(out))[0].replace("_", " ").capitalize()}', '', f'Made from: {" + ".join(names)}. The director fills "Here" (value, or why not) before anyone builds. The tester sets the state after looking at the running game.', '', '⬜ open, 🔧 being built, ✅ seen in the running game, ➖ not in this place. 🔴 gives it away at once, 🟠 on a second look, 🟡 fine work. Red first.', '']; n = 0
    for g in GROUPS:
        if not by[g]: continue
        T += [f'## {g}', '', '| State | Weight | Factor | In life | Here | Words | Proof |', '| :--- | :--- | :--- | :--- | :--- | :--- | :--- |']
        for w, factor, life, start, words, proof, frm in sorted(by[g].values(), key=lambda r: WEIGHT.get(r[0], 3)): T.append(f'| ⬜ | {w} | {factor} | {life} | *start: {start}* | {words} | {proof} |'); n += 1
        T.append('')
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    with open(out, 'w', encoding='utf-8', newline='\n') as h: h.write('\n'.join(T))
    print(f'{n} factors in {out}. Mark what doesn\'t belong there with ➖, then start with the red ones')


def state(where):
    files = sorted(glob.glob(os.path.join(where, '*.md'))) if os.path.isdir(where) else [where]; red = total = 0
    for f in files:
        c, left = collections.Counter(), []
        if not os.path.isfile(f): sys.exit(f'no such sheet: {f}')
        with open(f, encoding='utf-8') as h:
            for l in h:
                m = cells(l) if l.startswith('|') else []
                if len(m) == 7 and m[0] in ('⬜', '🔧', '✅', '➖'):
                    c[m[0]] += 1
                    if m[0] in ('⬜', '🔧') and m[1] == '🔴': left.append(m[2])
                    if m[0] == '➖' and (not m[4] or m[4].startswith('*start')): left.append(m[2] + ' (➖ without a reason)')
        if not c: continue
        total += 1; red += len(left); n = sum(c.values()) - c['➖']; print(f'{os.path.basename(f)[:-3]}: {c["✅"]} of {n} seen, {c["🔧"]} being built, {c["⬜"]} open' + (f'\n  red and open: {", ".join(left[:12])}{f" and {len(left) - 12} more" if len(left) > 12 else ""}' if left else ''))
    if not total: sys.exit(f'no sheet in {where}. Make one with:  environment.py sheet street night --out {where}/NAME.md')
    return 1 if red else 0


def main():
    sys.stdout.reconfigure(encoding='utf-8'); p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('do', choices=['list', 'sheet', 'state', 'check']); p.add_argument('what', nargs='*'); p.add_argument('--out', default=''); a = p.parse_args()
    if a.do == 'list':
        for n, (k, f) in every().items(): t, w, r = read(f); print(f'{k[:-1]:10} {n:12} {len(r):3} factors  {w}')
        return 0
    if a.do == 'check':
        bad = check(set(a.what)); print('\n'.join(bad) or f'{len(every()) if not a.what else len(a.what)} lists, {sum(len(read(f)[2]) for n, (_, f) in every().items() if not a.what or n in a.what)} factors, all in order'); return bool(bad)
    if not a.what: sys.exit(f'{a.do} of what? See --help')
    if a.do == 'state': return state(a.what[0])
    return sheet(a.what, a.out or os.path.join('docs', 'env', '_'.join(a.what).upper() + '.md'))


if __name__ == '__main__': sys.exit(main())
