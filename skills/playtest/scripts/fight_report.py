#!/usr/bin/env python3
"""Is the fight heavy, readable and fair? Reads the log of a fight and compares it with limits. Any engine, no packages.

python fight_report.py fight.jsonl [--attackers 2] [--warning 0.5] [--space 2.0] [--retry 3] [--back 15]

Let the game write one line of JSON per event. Seconds and metres. "t" is the time since the start:
  {"e":"swing","t":3.2}                                                       the player attacks
  {"e":"hit","t":3.4,"by":"player","on":"e1","stop":0.05,"react":true}       stop = seconds of slow-down, react = the body answered
  {"e":"windup","t":4.0,"who":"e2","lands":0.6,"seen":true,"cue":false}      an enemy begins, lands = seconds until it can hit, cue = a warning
                                                                              sound. "chain":true for the later blows of a combo
  {"e":"look","t":4.1,"enemies":[{"id":"e1","m":2.4,"seen":true,"busy":true}]}   ten times a second. busy = attacking, seen = in the picture.
                                                                              "waits":false for those who are hurt or recovering
  {"e":"death","t":9.0}  {"e":"control","t":11.0}  {"e":"fight","t":14.0}    died, may move again, back at the enemy
Exit code 1 when something is outside its limit, or when the log holds too little to judge."""
import argparse, json, sys


def share(part, whole): return 100 * len(part) / len(whole) if whole else 0


def judge(events, a):
    of = lambda kind: [x for x in events if x.get('e') == kind]; out = []
    def say(point, ok, text): out.append((point, ok, text))
    hits, swings, winds, looks = [h for h in of('hit') if h.get('by') == 'player'], of('swing'), of('windup'), of('look')
    if len(hits) < 5: say('weight', False, f'only {len(hits)} hits by the player, too few to judge')
    else:
        soft = [h for h in hits if not .03 <= h.get('stop', 0) <= .20]; dead = [h for h in hits if not h.get('react')]
        say('weight', share(soft, hits) <= 5, f'{share(soft, hits):.0f}% of {len(hits)} hits have no slow-down between 0.03 and 0.20 s'); say('weight', share(dead, hits) <= 5, f'{share(dead, hits):.0f}% of the hits get no answer from the body')
    if swings: n = share(hits, swings); say('reach', n >= 50, f'{n:.0f} hits per 100 swings. Under 50 a player says "I can\'t land a hit"')
    if len(winds) < 5: say('warning', False, f'only {len(winds)} enemy attacks, too few to judge')
    else:
        short = [w for w in winds if w.get('lands', 0) < (a.warning * .6 if w.get('chain') else a.warning) - 1e-6]; blind = [w for w in winds if not w.get('seen', True) and not w.get('cue')]
        say('warning', not short, f'{len(short)} of {len(winds)} attacks land sooner than {a.warning:g} s (chained ones {a.warning * .6:g} s)'); say('warning', not blind, f'{len(blind)} attacks start outside the picture without a sound')
    near = [e for l in looks for e in l['enemies'] if e['m'] < 8]
    if len(near) < 30: say('spacing', False, f'only {len(near)} looks at nearby enemies, too few to judge')
    else:
        most = max(sum(bool(e.get('busy')) for e in l['enemies']) for l in looks); say('spacing', most <= a.attackers, f'up to {most} attack at the same time, limit {a.attackers}')
        wait = [e for e in near if e.get('waits', not e.get('busy'))]; tight = [e for e in wait if e['m'] < a.space]; say('spacing', share(tight, wait) <= 25, f'those who wait stand closer than {a.space:g} m in {share(tight, wait):.0f}% of the looks, limit 25%')
        gone = [e for e in near if not e.get('seen')]; say('camera', share(gone, near) <= 10, f'enemies within 8 m are outside the picture in {share(gone, near):.0f}% of the looks, limit 10%')
    for d in of('death'):
        after = lambda kind: next((x['t'] - d['t'] for x in of(kind) if x['t'] > d['t']), None); c, f = after('control'), after('fight')
        if c is not None: say('retry', c <= a.retry, f'{c:.1f} s from death to moving again, limit {a.retry:g}')
        if f is not None: say('retry', f <= a.back, f'{f:.1f} s from death back to the enemy, limit {a.back:g}')
    if not of('death'): say('retry', None, 'nobody died, so this is not tested. Let the bot lose once')
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('log')
    for n, v, t in (('attackers', 2, int), ('warning', .5, float), ('space', 2., float), ('retry', 3., float), ('back', 15., float)): p.add_argument('--' + n, type=t, default=v)
    a = p.parse_args(); events = []
    try:
        with open(a.log, encoding='utf-8') as f:
            for i, line in enumerate(f, 1):
                if line.strip():
                    try: events.append(json.loads(line))
                    except ValueError: sys.exit(f'line {i} is not JSON: {line.strip()[:80]}')
    except OSError as e: sys.exit(f'cannot read the log: {e}')
    if not events: sys.exit('NOTHING MEASURED: the log is empty')
    out = judge(events, a); done = set()
    for point, ok, text in out:
        if (point, text) in done: continue
        done.add((point, text)); print(f"{'ok  ' if ok else '--  ' if ok is None else 'FIX '} {point:8} {text}")
    return any(ok is False for _, ok, _ in out)


if __name__ == '__main__': sys.exit(main())
