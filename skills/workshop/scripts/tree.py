#!/usr/bin/env python3
"""The asset tree: everything in the game has one place and one name, so that "make Sofa 2.1 red" can only mean one thing. No packages needed.

  tree.py add  "House 1" [asset]                 a big node. Default file: docs/TREE.md, another one with --tree
  tree.py add  "House 1/Room" [asset] [-n 2]     Room 1 and Room 2. The next free number comes by itself
  tree.py add  "House 1/Room 2/Sofa" SM_Sofa     Sofa 2.1: the first sofa of room 2
  tree.py find "sofa 2.1"                        where it is, what it is made from, what is in it, who else uses that asset
  tree.py show ["House 1/Room 2"] [--deep 2]     a branch
  tree.py uses SM_Sofa                           every place where this asset stands
  tree.py set  "Sofa 2.1" [asset] [--note "red"] [--all]     change one, or with --all every one made from the same asset
  tree.py card "Sofa 2.1" "colour: red leather" "height: 0.82 m"      what others may need to know of it. At most 5 short facts
  tree.py link "Curtain 5.1" "Sofa 2.1" colour     this one is made to fit that one, wherever it stands. --off ends it
  tree.py brief "Curtain 5.1"                      all its maker must know: own card, the cards above it, the facts it reads. Nothing else
  tree.py move "Sofa 2.1" "House 1/Room 1"       gets a new number there
  tree.py drop "Sofa 2.1"                        takes it out, with all inside
  tree.py take art/kits/house/placed.json "House 1"          what kit.py placed becomes nodes
  tree.py names                                  House_1/Room_2/Sofa_2.1 <tab> asset: these names the objects in the engine carry
  tree.py check [--game <folder>] [--seen names.txt]         is all of the game in the tree, and all of the tree in the game?

A line of the file: two spaces for each level, then  - Name = asset | note. Asset and note may be missing.
Below it  > fact: value  is its card, and  < path, fact: value  is a fact it reads, with the value it was made with."""
import argparse, collections, json, os, re, sys
FACTS, READS, LONG = 5, 6, 90
LINE = re.compile(r'^( *)- (.+?)(?: = ([^|]+?))?(?: \| (.*))?$'); HEAD = '# Asset tree\n\nBig node, small nodes inside it, single things at the end. Change it with `tree.py`, or by hand: two spaces for each level, `- Name = asset | note`.\n\n'


class Node:
    def __init__(n, name, asset='', note='', up=None): n.name, n.asset, n.note, n.up, n.kids, n.card, n.reads = name, asset or '', note or '', up, [], {}, []
    def path(n): return (n.up.path() + '/' if n.up and n.up.up else '') + n.name
    def all(n):
        for k in n.kids: yield k; yield from k.all()
    def number(n): m = re.search(r' (\d+(?:\.\d+)*)$', n.name); return m[1] if m else ''
    def word(n): return re.sub(r' \d+(?:\.\d+)*$', '', n.name)


def read(f, new=False):
    top = Node('')
    if not os.path.exists(f):
        if new: return top
        sys.exit(f'no tree yet: {f}. Begin with:  tree.py add "House 1"')
    stack = [(-1, top)]
    with open(f, encoding='utf-8') as h:
        for i, l in enumerate(h.read().splitlines(), 1):
            m = re.match(r'^ *([><]) (?:(.+), )?([^,:]+): (.*)$', l)
            if m and len(stack) > 1:
                if m[1] == '>': stack[-1][1].card[m[3].strip()] = m[4].strip()
                elif m[2]: stack[-1][1].reads.append([m[2].strip(), m[3].strip(), m[4].strip()])
                continue
            m = LINE.match(l)
            if not m: continue
            deep = len(m[1]) // 2
            if len(m[1]) % 2 or deep > stack[-1][0] + 1: sys.exit(f'{f}, line {i}: moved in wrongly. Two spaces for each level')
            while stack[-1][0] >= deep: stack.pop()
            n = Node(m[2].strip(), m[3], m[4], stack[-1][1]); stack[-1][1].kids.append(n); stack.append((deep, n))
    P = {n.path(): n for n in top.all()}
    for n in P.values():
        for r in n.reads: r[0] = P.get(r[0], r[0])
    return top


def lines(n, deep=99, at=0, cards=True):
    for k in n.kids:
        yield '  ' * at + f'- {k.name}' + (f' = {k.asset}' if k.asset else '') + (f' | {k.note}' if k.note else '') + (f'  ({sum(1 for _ in k.all())} inside)' if at + 1 >= deep and k.kids else '')
        if cards: yield from ('  ' * (at + 1) + x for x in [f'> {f}: {v}' for f, v in k.card.items()] + [f'< {r[0].path() if isinstance(r[0], Node) else r[0]}, {r[1]}: {r[2]}' for r in k.reads])
        if at + 1 < deep: yield from lines(k, deep, at + 1, cards)


def write(f, top):
    os.makedirs(os.path.dirname(os.path.abspath(f)), exist_ok=True); tmp = f + '.new'
    with open(tmp, 'w', encoding='utf-8', newline='\n') as h: h.write(HEAD + '\n'.join(lines(top)) + '\n')
    os.replace(tmp, f)


flat = lambda s: re.sub(r'[\s_]+', ' ', s).strip().lower()


def seek(top, what):
    """All nodes this may mean: by whole path, by the end of a path, by name, by name anywhere under a named node."""
    W = [flat(x) for x in what.split('/') if x.strip()]
    if not W: return []
    hit = []
    for n in top.all():
        P = [flat(x) for x in n.path().split('/')]
        if P[-1] != W[-1]: continue
        i = 0
        for x in P: i += i < len(W) and x == W[i]                                          # the words in this order, others may stand between
        if i == len(W): hit.append((P == W, n))
    exact = [n for e, n in hit if e]; return exact or [n for _, n in hit]


def one(top, what):
    H = seek(top, what)
    if len(H) == 1: return H[0]
    if H: sys.exit(f'"{what}" can mean {len(H)}. Which one?\n' + '\n'.join('  ' + n.path() for n in H[:12]))
    near = [n for n in top.all() if flat(what.split('/')[-1]).split(' ')[0] in flat(n.name)]; sys.exit(f'nothing is called "{what}"' + ('. Near it:\n' + '\n'.join('  ' + n.path() for n in near[:12]) if near else ''))


def big(n):
    while n.up and n.up.up: n = n.up
    return n


def grow(up, word, asset='', note=''):
    """The number says where it belongs: things in room 2 are 2.1, 2.2. Inside one big node no name comes twice, so "Lamp 1.2" may stand in corridor 1 because room 1 has 1.1."""
    word = re.sub(r'\s+', ' ', word).strip()
    if not word or re.search(r'[/=|\n]', word): sys.exit(f'"{word}" can\'t be a name: no / = or | in it')
    if re.search(r' \d+(\.\d+)*$', word): name = word
    else:
        pre = up.number() + '.' if up.up and up.up.up and up.number() else ''; taken = {flat(n.name) for n in (big(up).all() if up.up else up.kids)}; i = 1
        while flat(f'{word} {pre}{i}') in taken: i += 1
        name = f'{word} {pre}{i}'
    if any(flat(k.name) == flat(name) for k in up.kids): sys.exit(f'{name} is there already')
    n = Node(name, asset, note, up); up.kids.append(n); return n


who = lambda x: x.path() if isinstance(x, Node) else x
readers = lambda top, n, fact=None: [(m, r) for m in top.all() for r in m.reads if r[0] is n and fact in (None, r[1])]
old = lambda r: isinstance(r[0], Node) and r[0].card.get(r[1]) not in (None, r[2])


def brief(n):
    """A slice of fixed size, however large the game is."""
    T = [f'{n.path()}' + (f', made from {n.asset}' if n.asset else '') + (f'. {n.note}' if n.note else '')]; T += [f'- {f}: {v}' for f, v in n.card.items()]; up = n.up
    while up and up.up:
        if up.card: T.append(f'It belongs to {up.path()}:'); T += [f'- {f}: {v}' for f, v in up.card.items()]
        up = up.up
    if n.reads: T.append('It must fit to:'); T += [f'- {who(r[0])}, {r[1]}: {r[0].card.get(r[1], "gone, ask") if isinstance(r[0], Node) else "gone, ask"}' + (f' (was {r[2]} when this was made)' if old(r) else '') for r in n.reads]
    return '\n'.join(T)


def told(n, top):
    T = [n.path(), f'  made from: {n.asset}' if n.asset else '  made from: nothing of its own' + (', it only holds what is inside' if n.kids else '. Give it its asset with  tree.py set')]
    if n.note: T.append(f'  note: {n.note}')
    T += [f'  {f}: {v}' for f, v in n.card.items()] + [f'  made to fit {who(r[0])}: {r[1]}, {r[2]}' for r in n.reads]
    R = readers(top, n)
    if R: T.append('  read by: ' + ', '.join(f'{m.path()} ({r[1]})' for m, r in R[:8]))
    if n.kids: T += ['  inside:', *('    ' + l for l in lines(n, 1, 0, False))]
    same = [m for m in top.all() if n.asset and m.asset == n.asset and m is not n]
    if same: T.append(f'  the same asset stands in {len(same)} more: ' + ', '.join(m.path() for m in same[:8]) + (' ...' if len(same) > 8 else '') + '. Changing the asset changes all of them')
    return '\n'.join(T)


def check(top, game, seen):
    bad, open_, N = [], [], list(top.all()); used = collections.Counter(n.asset for n in N if n.asset)
    for up in [top, *N]:
        for name, c in collections.Counter(flat(k.name) for k in up.kids).items():
            if c > 1: bad.append(f'{up.path() or "top"}: "{name}" is there {c} times')
    for b in top.kids:
        for name, c in collections.Counter(flat(n.name) for n in b.all()).items():
            if c > 1 and re.search(r'\d+\.\d+$', name): open_.append(f'{b.name}: {c} things are called "{name}", say the room too')
    for n in N:
        for r in n.reads:
            if not isinstance(r[0], Node): bad.append(f'{n.path()}: must fit to {r[0]}, which isn\'t there')
            elif r[1] not in r[0].card: bad.append(f'{n.path()}: reads "{r[1]}" of {r[0].path()}, its card doesn\'t say that')
            elif old(r): bad.append(f'{n.path()}: was made for {r[1]} "{r[2]}" of {r[0].path()}, now it is "{r[0].card[r[1]]}". Change it, then link it again')
        if len(n.card) > FACTS or any(len(f) + len(v) > LONG for f, v in n.card.items()): open_.append(f'{n.path()}: its card is too long to be read by others')
    open_ += [f'{n.path()}: an end without an asset' for n in N if not n.kids and not n.asset]
    if game:
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'scripts')); import stock
        g = stock.Game(game); short = lambda s: os.path.splitext(s.replace('\\', '/').split('/')[-1].split('.')[0] if '/Game/' in s else s.replace('\\', '/').split('/')[-1])[0].lower(); have = {short(i['name']) for i in g.items}; mine = {short(a) for a in used}
        bad += [f'{a}: stands {c} times in the tree, the game has no such asset' for a, c in used.items() if short(a) not in have]
        inside = {short(d) for i in g.items for d in i['needs'] if i['kind'] != 'level'}         # parts of something else come with it: a skeleton, the texture of a model
        lost = [i for i in g.items if i['kind'] in ('model', 'sound', 'animation') and i['name'].startswith(('/Game/',)) | (not i['package']) and short(i['name']) not in mine | inside]
        open_ += [f'{i["name"]}: a {i["kind"]} of the game that stands nowhere in the tree' for i in lost]
    if seen:
        try:
            with open(seen, encoding='utf-8-sig') as h: S = {flat(l.split('\t')[0].strip().strip('/')): l.split('\t')[1].strip() if '\t' in l else '' for l in h if l.strip()}
        except OSError: sys.exit(f'no such list: {seen}')
        T = {flat(n.path()): n for n in N}; bad += [f'{n.path()}: is in the tree, not in the running game' for p, n in T.items() if n.asset and p not in S] + [f'{p}: is in the running game, not in the tree' for p in S if p not in T] + [f'{T[p].path()}: made from {a} in the game, from {T[p].asset} in the tree' for p, a in S.items() if a and p in T and T[p].asset and a.split('/')[-1].split('.')[0] != T[p].asset.split('/')[-1].split('.')[0]]
    print(f'{len(N)} nodes, {len(used)} different assets, {len(top.kids)} big nodes')
    for t, L in (('🔴 Wrong', bad), ('🟡 Open', open_)):
        if L: print(f'{t}: {len(L)}'); print('\n'.join('  ' + x for x in L[:20])); print(f'  ... and {len(L) - 20} more' if len(L) > 20 else '', end='\n' if len(L) > 20 else '')
    return 1 if bad else 0


def main():
    sys.stdout.reconfigure(encoding='utf-8'); sys.stderr.reconfigure(encoding='utf-8'); p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('do', choices=['add', 'find', 'show', 'uses', 'set', 'card', 'link', 'brief', 'move', 'drop', 'take', 'names', 'check']); p.add_argument('what', nargs='?', default=''); p.add_argument('to', nargs='?', default=''); p.add_argument('more', nargs='*'); p.add_argument('--off', action='store_true'); p.add_argument('--tree', default=os.path.join('docs', 'TREE.md')); p.add_argument('-n', type=int, default=1); p.add_argument('--note', default=None); p.add_argument('--deep', type=int, default=99); p.add_argument('--all', action='store_true'); p.add_argument('--game'); p.add_argument('--seen'); a = p.parse_args(); top = read(a.tree, a.do in ('add', 'take'))
    if a.more and a.do not in ('card', 'link'): sys.exit(f'too many words: {" ".join(a.more)}. Put names with a space into quotes')
    if a.do in ('add', 'find', 'uses', 'set', 'card', 'link', 'brief', 'move', 'drop', 'take') and not a.what: sys.exit(f'{a.do} what? See --help')
    if a.do == 'add':
        up, _, word = a.what.strip('/').rpartition('/'); at = one(top, up) if up else top
        if a.n < 1 or a.n > 1 and re.search(r' \d+(\.\d+)*$', word): sys.exit('several at once: give the name without a number')
        new = [grow(at, word, a.to, a.note or '') for _ in range(a.n)]; write(a.tree, top); print('\n'.join(n.path() for n in new)); return 0
    if a.do == 'find': print(told(one(top, a.what), top)); return 0
    if a.do == 'show': n = one(top, a.what) if a.what else top; print('\n'.join(([n.path()] if a.what else []) + list(lines(n, a.deep)))); return 0
    if a.do == 'uses':
        H = [n for n in top.all() if n.asset and n.asset.lower().split('/')[-1].split('.')[0] == a.what.lower().split('/')[-1].split('.')[0]]; print(f'{a.what} stands {len(H)} times' + ''.join('\n  ' + n.path() + (f' | {n.note}' if n.note else '') for n in H)); return 0 if H else 1
    if a.do == 'set':
        n = one(top, a.what); H = [m for m in top.all() if m is n or a.all and n.asset and m.asset == n.asset]
        if not a.to and a.note is None: sys.exit('set what? An asset, or --note "..."')
        for m in H: m.asset = a.to or m.asset; m.note = m.note if a.note is None else a.note
        write(a.tree, top); print(f'{len(H)} changed\n' + told(n, top)); return 0
    if a.do == 'brief': print(brief(one(top, a.what))); return 0
    if a.do == 'card':
        n = one(top, a.what); hit = []
        for t in [a.to, *a.more]:
            f, colon, v = t.partition(':'); f, v = f.strip(), v.strip()
            if not colon or not f or ',' in f or '\n' in t: sys.exit(f'"{t}" is no fact. Like this: "colour: red leather"')
            if len(f) + len(v) > LONG: sys.exit(f'"{f}" is too long, {LONG} letters at most. A card is not a description')
            if n.card.get(f) != v: hit += readers(top, n, f)
            if v: n.card[f] = v
            else: n.card.pop(f, None)
        if len(n.card) > FACTS: sys.exit(f'{len(n.card)} facts, at most {FACTS}: only what others must know. "fact:" without a value takes one off')
        write(a.tree, top); print('\n'.join([n.path()] + [f'- {f}: {v}' for f, v in n.card.items()] + [f'{m.path()} was made for the old {r[1]}, look at it again' for m, r in hit])); return 0
    if a.do == 'link':
        n = one(top, a.what); to = one(top, a.to) if a.to else sys.exit('link it to what?')
        if to is n: sys.exit('it can\'t fit to itself')
        keys = a.more or list(to.card)
        if not a.off and not keys: sys.exit(f'{to.path()} has no card yet:  tree.py card "{to.name}" "colour: red"')
        gone = [f for f in keys if f not in to.card]
        if gone and not a.off: sys.exit(f'the card of {to.path()} doesn\'t say {", ".join(gone)}. It says: {", ".join(to.card) or "nothing"}')
        n.reads = [r for r in n.reads if not (r[0] is to and (r[1] in keys or a.off and not a.more))] + ([] if a.off else [[to, f, to.card[f]] for f in keys])
        if len(n.reads) > READS: sys.exit(f'it would read {len(n.reads)} facts, at most {READS}. What needs so much belongs together')
        write(a.tree, top); print(brief(n)); return 0
    if a.do in ('move', 'drop'):
        n = one(top, a.what); was = n.path()
        if a.do == 'move':
            to = one(top, a.to) if a.to else sys.exit('move it where?')
            if to is n or to in n.all(): sys.exit('it can\'t go into itself')
        n.up.kids.remove(n); count = sum(1 for _ in n.all())
        if a.do == 'drop':
            out = [n, *n.all()]; lost = [(m, r) for m in top.all() for r in m.reads if any(r[0] is x for x in out)]
            for m, r in lost: m.reads.remove(r); print(f'{m.path()} was made to fit {r[1]} of {r[0].name}, look at it again')
            write(a.tree, top); print(f'{was} is out of the tree' + (f', with {count} inside' if count else '') + '. The asset itself is still in the game'); return 0
        same = {}
        def again(src, up):
            new = grow(up, src.word(), src.asset, src.note); new.card, new.reads = src.card, src.reads; same[id(src)] = new
            for k in src.kids: again(k, new)
            return new
        new = again(n, to)
        for m in top.all():
            for r in m.reads: r[0] = same.get(id(r[0]), r[0])
        write(a.tree, top); print(f'{was} -> {new.path()}' + (f', and {count} inside with new numbers' if count else '')); return 0
    if a.do == 'take':
        try:
            with open(a.what, encoding='utf-8') as h: P = json.load(h)['parts']
        except (OSError, ValueError, KeyError) as e: sys.exit(f'{a.what}: {e!r}. This wants the placed.json of kit.py place')
        if not a.to: sys.exit('into which node? For example: tree.py take placed.json "House 1"')
        at = (seek(top, a.to) or [grow(top, a.to)])[0]; new = [grow(at, x['part'].replace('_', ' ').capitalize(), x['part'], 'at ' + ', '.join(f'{v:g}' for v in x['at']) + (f', turned {x["turn"]:g}' if x.get('turn') else '')) for x in P]; write(a.tree, top); print(f'{len(new)} nodes in {at.path()}: {new[0].name} to {new[-1].name}'); return 0
    if a.do == 'names': print('\n'.join(n.path().replace(' ', '_') + '\t' + n.asset for n in top.all())); return 0
    return check(top, a.game, a.seen)


if __name__ == '__main__': sys.exit(main())
