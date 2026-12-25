#!/usr/bin/env python3
"""All checks of the toolkit, side by side, in under a minute.   python tests/run.py [--all] [--only name]
--all makes a missing program (node, sh, numpy, pillow) a failure instead of a skip. That is what GitHub uses."""
import concurrent.futures, json, os, random, re, shutil, subprocess, sys, tempfile, time, threading
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); PY = sys.executable; S = os.path.join(ROOT, 'skills'); TESTS = []
class Skip(Exception): pass
def test(f): TESTS.append(f); return f
def path(*p): return os.path.join(S, *p)
def read(p):
    with open(p, encoding='utf-8') as f: return f.read()
def put(p, text):
    os.makedirs(os.path.dirname(p) or '.', exist_ok=True)
    with open(p, 'w', encoding='utf-8', newline='\n') as f: f.write(text)
    return p
def run(*cmd, code=0, cwd=None, env=None):
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True, encoding='utf-8', errors='replace', cwd=cwd, timeout=100, env={**os.environ, 'PYTHONIOENCODING': 'utf-8', **(env or {})}); out = r.stdout + r.stderr
    assert 'Traceback' not in out, f'{os.path.basename(str(cmd[1]))} crashed:\n{out[-900:]}'
    if code is not None: assert r.returncode == code, f'{os.path.basename(str(cmd[1]))} ended with {r.returncode}, expected {code}:\n{out[-900:]}'
    return out
def need(*names):
    for n in names:
        if n in ('numpy', 'PIL'):
            try: __import__(n)
            except ImportError: raise Skip(n)
        elif not shutil.which(n): raise Skip(n)
def shell():
    git = shutil.which('git'); own = [os.path.join(os.path.dirname(os.path.dirname(git)), 'usr', 'bin', 'sh.exe'), os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(git))), 'usr', 'bin', 'sh.exe')] if git and os.name == 'nt' else []
    return next((p for p in own + [shutil.which('sh')] if p and os.path.exists(p)), None) or (_ for _ in ()).throw(Skip('sh'))


@test
def every_link_and_script_named_in_a_guide_exists(d):
    bad = []
    for base, ds, fs in os.walk(ROOT):
        ds[:] = [x for x in ds if x not in ('.git', 'captures', 'templates', 'starters')]
        for f in fs:
            if not f.endswith('.md'): continue
            text, here = read(os.path.join(base, f)), base; up = os.path.join(S, os.path.relpath(base, S).split(os.sep)[0]) if base.startswith(S) else ROOT
            for x in re.findall(r'\]\((?!https?:|#|mailto:)([^)#]+)\)', text):
                if not os.path.exists(os.path.join(here, x)): bad.append(f'{f}: link {x}')
            for x in re.findall(r'\$\{CLAUDE_SKILL_DIR\}/([\w./-]*\w)', text):
                if not os.path.exists(os.path.join(up, x)): bad.append(f'{os.path.relpath(base, ROOT)}/{f}: {x}')
            for x in re.findall(r'make-aaa:([\w-]+)', text):
                if x not in ('name',) and not os.path.exists(path(x, 'SKILL.md')) and not os.path.exists(os.path.join(ROOT, 'agents', x + '.md')): bad.append(f'{f}: make-aaa:{x}')
    assert not bad, '\n'.join(bad)


@test
def every_skill_and_role_has_a_proper_head(d):
    readme = read(os.path.join(ROOT, 'README.md')); names = [(n, path(n, 'SKILL.md')) for n in sorted(os.listdir(S)) if os.path.isdir(path(n))] + [(f[:-3], os.path.join(ROOT, 'agents', f)) for f in sorted(os.listdir(os.path.join(ROOT, 'agents')))]
    for n, p in names:
        head = read(p).split('---')[1]; about = re.search(r'^description: (.+)$', head, re.M); assert re.search(rf'^name: {n}$', head, re.M), f'{n}: name is wrong'; assert about and 60 < len(about.group(1)) <= 1024, f'{n}: description too short or too long'; assert f'`{n}`' in readme, f'{n} is missing in the README'
    for f in ('plugin.json', 'marketplace.json'): json.loads(read(os.path.join(ROOT, '.claude-plugin', f)))
    json.loads(read(os.path.join(ROOT, 'hooks', 'hooks.json')))


@test
def a_new_project_gets_its_files_and_nothing_is_overwritten(d):
    tool = path('make-game', 'scripts', 'new_project.py')
    for engine in ('unreal', 'unity', 'godot', 'web', 'other'):
        for size in ('small', 'full'):
            g = os.path.join(d, engine + size); put(os.path.join(g, 'CLAUDE.md'), 'mine'); out = run(PY, tool, g, '--name', 'Test Game', '--engine', engine, '--size', size); assert 'Left as they were: CLAUDE.md' in out and read(os.path.join(g, 'CLAUDE.md')) == 'mine'
            left = [f for b, _, fs in os.walk(g) for f in fs if '{{' in read(os.path.join(b, f)).replace('{{GAME', '{{G') and re.search(r'\{\{(GAME|G|DATE)', read(os.path.join(b, f)))]; assert not left, f'unfilled names in {left}'
            if engine == 'web': assert os.path.exists(os.path.join(g, 'core.js'))
            if size == 'full': assert all(os.path.exists(os.path.join(g, 'docs', x + '.md')) for x in ('DIRECTION', 'FIXES', 'SCORE', 'KEYWORDS', 'EYE'))
    g = os.path.join(d, 'has'); put(os.path.join(g, 'index.html'), 'old'); assert 'no starter' in run(PY, tool, g, '--name', 'x', '--engine', 'web') and not os.path.exists(os.path.join(g, 'core.js'))


@test
def the_start_hook_knows_every_stage(d):
    sh, hook = shell(), os.path.join(ROOT, 'hooks', 'session-start.sh'); say = lambda folder: run(sh, hook, env={'CLAUDE_PROJECT_DIR': folder.replace(os.sep, '/')})
    for name in ('PRODUCTION_PLAN.md', 'PLAN.small.md'):
        text = read(path('make-game', 'templates', name)); stages = sorted({int(x) for x in re.findall(r'^\| (\d) \|', text, re.M)} | {int(x) for x in re.findall(r'^## Stage (\d)', text, re.M)}); assert len(stages) >= 5
        for n in stages:
            g = os.path.join(d, name + str(n)); put(os.path.join(g, 'docs', 'PRODUCTION_PLAN.md'), text.replace('**Stage:** 0', f'**Stage:** {n}').replace('{{GAME}}', 'X')); out = say(g); assert f'Stage: {n}' in out, f'{name}: stage {n} not shown'
            part = re.split(rf'^## Stage {n}\b.*$', text, flags=re.M); assert len(part) == 2, f'{name}: stage {n} has no heading'; boxes = re.findall(r'^- \[ \]', re.split(r'^## ', part[1], flags=re.M)[0], re.M); assert (not boxes and n == 1) or 'Next open boxes' in out, f'{name}: the open boxes of stage {n} are not shown'
    g = os.path.join(d, 'PRODUCTION_PLAN.md2'); n = 2; bare = run(sh, hook, env={'CLAUDE_PROJECT_DIR': g.replace(os.sep, '/'), 'PATH': os.path.join(d, 'nothing')}); assert f'Stage: {n}' in bare and 'not found' not in bare, 'without a PATH: ' + bare
    e = os.path.join(d, 'empty'); os.makedirs(e); assert 'empty' in say(e); o = os.path.join(d, 'other'); put(os.path.join(o, 'letter.txt'), 'x'); assert say(o).strip() == ''
    put(os.path.join(o, 'project.godot'), ''); assert 'Godot' in say(o); w = os.path.join(d, 'plan'); put(os.path.join(w, 'PRODUCTION_PLAN.md'), '# Bakery\n- [ ] ovens\n'); assert 'Make-AAA' not in say(w), 'a stranger\'s plan was taken for ours'


@test
def the_material_library_is_whole(d):
    tool = path('assets', 'scripts', 'library.py'); run(PY, tool, 'check'); t = os.path.join(d, 'mats'); run(PY, tool, 'use', t, 'wood_floor', 'red_brick_03'); run(PY, tool, 'check', t); put(os.path.join(t, 'stolen.png'), 'x'); assert 'nobody wrote down' in run(PY, tool, 'check', t, code=1); run(PY, tool, 'use', t, 'nothing', code=1)


@test
def credits_finds_what_nobody_wrote_down(d):
    tool = path('assets', 'scripts', 'credits.py'); run(PY, tool, d, code=1); put(os.path.join(d, 'docs', 'CREDITS.md'), '| File | By |\n| :--- | :--- |\n| `Art/tree.png` | A |\n| Sound/pack/ | B |\n'); put(os.path.join(d, 'Art', 'tree.png'), ''); put(os.path.join(d, 'Sound', 'pack', 'x', 'a.wav'), ''); assert '0 without a source' in run(PY, tool, d)
    put(os.path.join(d, 'Art', 'TMP_box.png'), ''); assert '1 placeholders' in run(PY, tool, d); put(os.path.join(d, 'Art', 'rock.png'), ''); assert 'rock.png' in run(PY, tool, d, code=1); put(os.path.join(d, 'Made', 'z.png'), ''); assert 'z.png' not in run(PY, tool, d, '--own', 'Made', code=1)
    run(PY, path('assets', 'scripts', 'library.py'), 'use', os.path.join(d, 'Mats'), 'wood_floor'); assert 'wood_floor' not in run(PY, tool, d, code=1)


@test
def pace_refuses_a_fixed_clock_and_finds_hitches(d):
    tool = path('performance', 'scripts', 'pace.py'); r = random.Random(1)
    def rec(name, real, game=None):
        t, L = 0, []
        for i, x in enumerate(real): t += x; L.append(f'{t:.6f},{game or x:.6f}')
        return put(os.path.join(d, name), '\n'.join(L))
    smooth = [.0166 + r.uniform(-.0005, .0005) for _ in range(4000)]; run(PY, tool, rec('a.csv', smooth)); assert 'FIXED CLOCK' in run(PY, tool, rec('b.csv', [r.uniform(.012, .04) for _ in range(2000)], 1 / 60), code=2); assert 'hitches' in run(PY, tool, rec('c.csv', [.12 if i % 200 == 0 else x for i, x in enumerate(smooth)]), code=1)
    assert 'NOTHING' in run(PY, tool, rec('e.csv', smooth[:50]), code=2); run(PY, tool, os.path.join(d, 'none.csv'), code=2)


@test
def the_profile_report_knows_slow_and_empty(d):
    sys.path.insert(0, path('performance', 'scripts')); import unreal_csv_report as tool
    def rec(name, ms, n=400): return put(os.path.join(d, name), 'FrameTime,GPUTime,GameThreadTime\n' + '\n'.join(f'{ms},{ms - 4},3' for _ in range(n)))
    inside(tool, rec('ok.csv', 12)); assert 'TOO SLOW' in inside(tool, rec('slow.csv', 30), code=1); assert 'NOTHING' in inside(tool, rec('short.csv', 12, 100), code=1); inside(tool, rec('sixty.csv', 16.6667)); inside(tool, rec('sixty.csv', 16.6667), '--frame', '16.6'); inside(tool, rec('late.csv', 16.9), code=1); inside(tool, rec('thirty.csv', 33.3), '--fps', '30', '--gpu', '30')
    def cols(name, head, line): return put(os.path.join(d, name), head + '\n' + '\n'.join([line] * 400))
    assert 'NOTHING MEASURED' in inside(tool, cols('foreign.csv', 'Foo,Bar', '1,2'), code=1); assert 'NOTHING MEASURED' in inside(tool, cols('nan.csv', 'FrameTime,GPUTime', 'nan,3'), code=1); assert 'NOTHING MEASURED' in inside(tool, cols('zero.csv', 'FrameTime,GPUTime', '0,0'), code=1)
    nogpu = cols('nogpu.csv', 'FrameTime,GPUTime,GameThreadTime', '12,0,3'); assert 'Says nothing about: graphics card' in inside(tool, nogpu); inside(tool, nogpu, '--gpu', '14', code=1); inside(tool, put(os.path.join(d, 'x', 'empty.csv'), ''), code=1); inside(tool, os.path.join(d, 'none.csv'), code=1)


@test
def the_feel_room_and_the_fight_report(d):
    need('node'); tool = path('playtest', 'scripts', 'fight_report.py'); assert 'ALL GOOD' in run('node', path('action-feel', 'room', 'test.js'), d); run(PY, tool, os.path.join(d, 'good.jsonl')); out = run(PY, tool, os.path.join(d, 'poor.jsonl'), code=1)
    for point in ('weight', 'warning', 'spacing', 'camera', 'retry'): assert re.search(rf'FIX\s+{point}', out), f'{point} is not found in the poor fight'
    run(PY, tool, put(os.path.join(d, 'empty.jsonl'), ''), code=1); run(PY, tool, put(os.path.join(d, 'bad.jsonl'), 'hello\n'), code=1)


@test
def the_web_starter_plays(d): need('node'); assert 'ALL GOOD' in run('node', path('make-game', 'starters', 'web', 'test.js'))


@test
def the_character_creator_core(d): need('node'); assert 'ALL GOOD' in run('node', path('character-creator', 'scripts', 'test.js'))


@test
def pictures_are_joined_and_mistakes_are_explained(d):
    need('PIL'); from PIL import Image; tool = path('playtest', 'scripts', 'contact_sheet.py'); f = [os.path.join(d, f'{i}.png') for i in range(5)]
    for i, p in enumerate(f): Image.new('RGB', (64, 36), (i * 40, 90, 60)).save(p)
    assert '5 pictures' in run(PY, tool, os.path.join(d, 'o.jpg'), 3, os.path.join(d, '*.png')); run(PY, tool, os.path.join(d, 'o.jpg'), 0, *f, code=1); run(PY, tool, os.path.join(d, 'o.jpg'), 3, os.path.join(d, 'none*.png'), code=1)


@test
def capture_sees_black_changed_missing_and_slow(d):
    need('PIL'); game = put(os.path.join(d, 'game.py'), "import sys\nfrom PIL import Image, ImageDraw\nout, kind, frames = sys.argv[1:4]\nif kind == 'nothing': sys.exit()\nim = Image.new('RGB', (320, 180), (0, 0, 0) if kind == 'black' else (70, 90, 60))\nif kind != 'black': ImageDraw.Draw(im).rectangle((40, 40, 280 if kind == 'changed' else 120, 150), fill=(220, 180, 90))\nim.save(out)\nopen(frames, 'w').write('ms\\n' + '\\n'.join(['30' if kind == 'slow' else '12'] * 100))\n")
    def cfg(kind): return put(os.path.join(d, 'shots.json'), json.dumps({'run': [PY, game, '{out}', kind, '{here}/f.csv'], 'size': [320, 180], 'frames': {'file': 'f.csv', 'column': 'ms', 'limit': 16.6}, 'shots': [{'name': 'gate'}]}))
    tool = path('playtest', 'scripts', 'capture.py'); assert 'nobody has approved' in run(PY, tool, cfg('fine')); run(PY, tool, cfg('fine'), '--approve'); assert 'nobody' not in run(PY, tool, cfg('fine'))
    for kind, word in (('changed', 'differs'), ('black', 'flat colour'), ('nothing', 'no picture'), ('slow', 'too slow')): assert word in run(PY, tool, cfg(kind), code=1), kind


@test
def feet_that_slide_are_measured(d):
    need('numpy'); tool = path('playtest', 'scripts', 'feet.py')
    def walk(slip):
        L = []
        for i in range(240):
            t = i / 60; x = 150 * t; row = [t, 1 / 60, 150, 0, 1, 0]
            for side in (0, .5): u = (t + side) % 1; base = 150 * (t - u); row += [base + (slip * 150 * u if u < .5 else 150 * (u - .5) * 2), 10, 0 if u < .5 else 12]
            L.append(','.join(f'{v:.4f}' for v in row))
        return put(os.path.join(d, f'{slip}.csv'), '\n'.join(L))
    worst = lambda slip, code=0: int(re.search(r'worst (\d+)%', run(PY, tool, walk(slip), code=code)).group(1)); assert worst(0) <= 5 and worst(.4, 1) >= 30


@test
def bodies_that_float_miss_or_go_through_are_found(d):
    need('numpy'); import numpy as np; sys.path.insert(0, path('playtest', 'scripts')); import bodies
    def both(c, **k): return {**c, **{n + s: (x, y * v, z) for n, (x, y, z) in k.items() for s, v in (('_l', 1), ('_r', -1))}}
    stand = both(dict(head=(0, 0, 160), chest=(0, 0, 130), hips=(0, 0, 95)), shoulder=(0, 18, 142), elbow=(0, 24, 112), hand=(4, 24, 86), knee=(2, 11, 50), foot=(0, 12, 7), toe=(14, 12, 3))
    kneel = both(dict(head=(12, 0, 108), chest=(6, 0, 80), hips=(-6, 0, 46)), shoulder=(8, 18, 90), elbow=(12, 24, 62), hand=(24, 20, 40), knee=(16, 11, 6), foot=(-26, 12, 7), toe=(-38, 12, 3))
    lying = both(dict(head=(92, 0, 9), chest=(62, 0, 11), hips=(18, 0, 11)), shoulder=(70, 18, 7), elbow=(56, 34, 4.5), hand=(66, 50, 3), knee=(-22, 14, 6), foot=(-62, 16, 7), toe=(-74, 18, 3))
    def film(keys, change=None, at=(0, 0, 0), who='Ann', breath=.4, fps=60):
        rows = []
        for i in range(int(keys[-1][0] * fps) + 1):
            t = i / fps; j = max(k for k in range(len(keys) - 1) if keys[k][0] <= t); (a, A), (b, B) = keys[j], keys[j + 1]; u = (1 - np.cos(np.pi * min(1, (t - a) / (b - a)))) / 2
            for p in A:
                q = np.array(A[p]) * (1 - u) + np.array(B[p]) * u + at + np.array([0, 0, breath * np.sin(t * 1.7) if p in ('chest', 'head') else 0])
                if change: q = change(t, p, q)
                rows.append(f'{t:.4f},{who},{p},{q[0]:.3f},{q[1]:.3f},{q[2]:.3f}')
        return rows
    def ask(name, rows, *a, code=1): return inside(bodies, put(os.path.join(d, name + '.csv'), 'time,who,part,x,y,z\n' + '\n'.join(rows)), *a, code=code)
    fall = [(0, stand), (.5, stand), (1.05, kneel), (1.6, lying), (5, lying)]; out = ask('good', film(fall, breath=0), code=0); assert 'ALL GOOD' in out and 'Lands: knee' in out, out
    ask('stands', film([(0, stand), (6, stand)]), code=0); assert 'STATUE' in ask('statue', film([(0, stand), (6, stand)], breath=0))
    lift = lambda t, p, q: q + [0, 0, 25] if t > 1.6 else q + [0, 0, 25 * max(0, t - 1.05) / .55]
    assert 'LIES ON NOTHING' in ask('floats', film(fall, lift, breath=0)); assert 'upper body' in ask('shoulder', film([(0, lying), (3, lying)], lambda t, p, q: q + [0, 0, 14] if p[:4] in ('ches', 'shou', 'head') else q))
    assert 'HANGS IN THE AIR' in ask('hangs', film([(0, stand), (2, stand)], at=(0, 0, 30))); assert 'SINKS IN' in ask('sinks', film([(0, lying), (2, lying)], at=(0, 0, -12))); assert 'TIP OVER' in ask('tips', film([(0, stand), (2, stand)], lambda t, p, q: q + [0, 45, 0] if p[:4] in ('hips', 'ches', 'head', 'shou') else q))
    assert 'SNAPS: hand_l' in ask('snaps', film([(0, stand), (2, stand)], lambda t, p, q: q + [40, 0, 30] if p == 'hand_l' and t > 1 else q))
    pair = film([(0, stand), (2, stand)]) + film([(0, stand), (2, stand)], at=(0, 90, 0), who='Ben'); touch = '--touch', 'Ann.hand_l=Ben.hand_r'; out = ask('misses', pair, *touch); assert 'DOESN\'T TOUCH: 36 cm' in out, out
    ask('touches', film([(0, stand), (2, stand)]) + film([(0, stand), (2, stand)], at=(0, 53.5, 0), who='Ben'), *touch, code=0); assert 'IN EACH OTHER' in ask('inside', film([(0, stand), (2, stand)]) + film([(0, stand), (2, stand)], at=(0, 15, 0), who='Ben'))
    assert 'IN THE WALL: hand' in ask('wall', film([(0, stand), (2, stand)], lambda t, p, q: np.array([60, q[1], 130]) if p == 'hand_l' else q), '--box', 'wall:50,-200,0,70,200,300'); ask('beside', film([(0, stand), (2, stand)]), '--box', 'wall:50,-200,0,70,200,300', code=0)


    # touched is not carried, and one clock for all
    up = film([(0, stand), (2, stand)], at=(0, 0, 25)); high = lambda t, p, q: q + [0, 0, 25] if p == 'hand_r' else q; near = film([(0, stand), (2, stand)], high, at=(0, 53.5, 0), who='Ben'); assert 'Ann, 0.00' in (out := ask('touched', up + near)) and 'HANGS IN THE AIR' in out, out
    assert ask('both up', up + film([(0, stand), (2, stand)], at=(0, 53.5, 25), who='Ben')).count('HANGS IN THE AIR') == 2; said = '--carried', 'Ann=Ben'; out = ask('lifted', up + near, *said, code=0); assert 'carried by Ben' in out, out
    assert 'NOT CARRIED' in ask('far', up + film([(0, stand), (2, stand)], at=(0, 150, 0), who='Ben'), *said); assert 'HANGS' in ask('nobody', up + film([(0, stand), (2, stand)], at=(0, 53.5, 25), who='Ben'), *said)
    ride = film([(0, stand), (3, stand)], at=(0, 0, 149), who='Ben'); out = ask('on the shoulders', film([(0, {**stand, 'shoulder_l': (0, 12, 142), 'shoulder_r': (0, -12, 142)}), (3, {**stand, 'shoulder_l': (0, 12, 142), 'shoulder_r': (0, -12, 142)})]) + ride, code=2); assert '--carried "Ben=Ann@0.00-3.00"' in out, out; ask('on the shoulders', open(os.path.join(d, 'on the shoulders.csv')).read().splitlines()[1:], '--carried', 'Ben=Ann@0.00-3.00', code=0)
    slow = film([(0, stand), (2, stand)], at=(0, 53.5, 0), who='Ben', fps=30); ask('other rate', film([(0, stand), (2, stand)]) + slow, *touch, code=0); late = [f'{float(a) + 3:.4f},{b}' for a, b in (r.split(',', 1) for r in slow)]
    assert 'never there at the same time' in ask('late', film([(0, stand), (2, stand)]) + late, *touch); assert 'INCOMPLETE' in ask('late', film([(0, stand), (2, stand)]) + late, code=2); ask('late', film([(0, stand), (2, stand)]) + late, *touch, '--shift', 'Ben=-3', code=0)
    half = [f'{float(a) + 1:.4f},{b}' for a, b in (r.split(',', 1) for r in slow)]; assert 'both are there only from 1.00' in ask('window', film([(0, stand), (2, stand)]) + half, '--touch', 'Ann.hand_l=Ben.hand_r@0-2'); assert '1.00 to 2.00 s' in ask('window', film([(0, stand), (2, stand)]) + half, *touch, code=0)
    one = film([(0, stand), (3, stand)]); assert 'nothing was recorded' in ask('hole', [r for r in one if not 1 < float(r.split(',')[0]) < 2]); assert 'broken number' in ask('nan', one[:20] + [one[20].rsplit(',', 1)[0] + ',nan'] + one[21:]); assert 'there twice' in ask('double', one + one)


@test
def a_thing_is_held_and_not_only_near_the_hand(d):
    need('numpy'); import numpy as np; sys.path.insert(0, path('playtest', 'scripts')); import bodies
    base = dict(head=(0, 0, 160), chest=(0, 0, 130), hips=(0, 0, 95), foot_l=(0, 12, 7), foot_r=(0, -12, 7), toe_l=(14, 12, 3), toe_r=(14, -12, 3), knee_l=(2, 11, 50), knee_r=(2, -11, 50)); up = np.array([.5, 0, .866]); out_ = np.array([.866, 0, -.5]); G = np.array([32., -10, 105])
    def ask(name, *rules, code=0, bat=None, hold=up, second=12., leave=(), spin=None, turns=False):
        rows = []
        for i in range(120):
            t = i / 60; s = np.sin(t * 2); a = .5 * s; R = np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]]); P = {k: np.array(v, float) + [0, 0, .4 * s] for k, v in base.items()}; T = {}
            for side, at in (('_r', 0.), ('_l', second)):
                c = up * at; P['palm' + side] = c - out_ * 2; P['hand' + side] = c - out_ * 9; P['index_01' + side] = c + hold * 3.5 + out_; P['pinky_01' + side] = c - hold * 3.5 + out_
            T = {'grip': 0 * up, 'grip2': up * 12, 'tip': up * 75, 'mark': up * 40 + np.array([0, 6, 0])}
            if spin: w = spin(t); T['mark'] = up * 40 + 6 * (np.array([0, np.cos(w), 0]) + np.cross(up, [0, 1, 0]) * np.sin(w))
            for k in P: P[k] = R @ P[k] + G if k[:4] in ('palm', 'hand', 'inde', 'pink') else P[k]
            T = {k: R @ (v + (bat(t) if bat else 0)) + G for k, v in T.items()}; q = f',0,{np.sin(a / 2):.6f},0,{np.cos(a / 2):.6f}' if turns else ',,,,'
            rows += [f'{t:.4f},{w},{k},' + ','.join(f'{x:.3f}' for x in v) + (q if w == 'Bat' or k == 'palm_r' else ',,,,') for w, D in (('Ann', P), ('Bat', T)) for k, v in D.items() if k not in leave]
        return inside(bodies, put(os.path.join(d, name + '.csv'), 'time,who,part,x,y,z,qx,qy,qz,qw\n' + '\n'.join(rows)), *[x for r in rules for x in ('--grip', r)], code=code)
    one, two = 'Ann.palm_r=Bat.grip', 'Ann.palm_l=Bat.grip2'; assert 'ALL GOOD' in ask('good', one, two); assert 'ALL GOOD' in ask('turned', one, leave=('mark',), turns=True)
    assert 'DOESN\'T HOLD' in ask('near', one, bat=lambda t: up * 0 + [0, 14, 0], code=1); assert 'SLIPS' in ask('slips', one, bat=lambda t: up * 4 * (t > 1), code=1); assert 'TURNS IN THE HAND' in ask('spins', one, spin=lambda t: t, code=1)
    assert 'HELD ACROSS' in ask('across', one, hold=np.array([0, 1., 0]), code=1); assert 'UPSIDE DOWN' in ask('down', one, hold=-up, code=1); ask('meant', one + ' reverse', hold=-up); assert 'TWO HANDS IN ONE PLACE' in ask('stacked', one, 'Ann.palm_l=Bat.grip', second=3., code=1)
    assert 'INCOMPLETE' in ask('poor', one, leave=('tip', 'mark', 'grip2'), code=2); assert 'whether it turns' in ask('line', one, leave=('mark',), code=2); assert 'which way round' in ask('fingers', one, leave=('index_01_r',), code=2); assert 'is not in the file' in ask('none', 'Ann.palm_r=Bat.handle', code=1)


@test
def keywords_leads_from_a_complaint_to_the_word(d):
    tool = path('keywords', 'scripts', 'keywords.py'); assert 'all complete' in run(PY, tool, 'check'); sys.path.insert(0, os.path.dirname(tool)); import keywords as k; E = k.load(); n = len(E)
    for f in (path('keywords', 'SKILL.md'), os.path.join(ROOT, 'README.md')): assert f'{n} build words' in read(f), f'{os.path.basename(f)} names another number than {n}'
    asks = {'skin looks like plastic': 'Subsurface scattering', 'the light is flat and fake': 'Global illumination', 'feet are sliding': 'Foot locking', 'you can see the texture repeating on the ground': 'Macro variation noise', 'hair looks like a helmet': 'Strand hair', 'punch feels light': 'Hit stop', 'it feels choppy': 'Even pace', 'objects float above the ground': 'Contact shadows', 'street looks empty': 'Set dressing', 'he never blinks': 'Gaze', 'corpse twitches': 'Living fall', 'neon sign doesnt light the street': 'Glow that lights', 'god rays cant be seen': 'God rays', 'light leaks through the wall': 'Light leaks', 'dark sky shows steps': 'Colour bands', 'wood grain runs across the plank': 'Grain direction', 'all barrels look the same': 'No two copies', 'cracks look like scribbles': 'Cell noise', 'dirt is evenly spread': 'Shaped noise', 'fingers like sausages': 'Living hands', 'corner stays black although the wall is bright': 'Bounce helper', 'attack slides like on ice': 'Root motion', 'metal looks like plastic': 'Metal or not', 'night is too blue, no tension': 'Darkness', 'i hear the enemy through the wall': 'Sound behind walls', 'wall looks flat even with a texture': 'Real relief', 'wooden post is a cylinder with a picture': 'Real relief', 'car paint looks like plastic': 'Car paint', 'ships cut through the waves': 'Floating right', 'waterfall is a blue strip': 'Falling water', 'flag stays dark against the sun': 'Light through cloth', 'no foam on the waves': 'Whitecaps', 'cliffs look like lumps': 'Rock from volumes', 'every window is the same': 'Buildings from rules', 'far trees look like cardboard': 'Tree pictures', 'game stutters when smoke fills the picture': 'See-through layers', 'picture gets blurry and stays blurry': 'Adaptive resolution', 'feet float on the stairs': 'Foot locking', 'slow when looking at a wall': 'Hidden things', 'a light flashes for a moment': 'Flicker with a cause', 'dead body floats above the street': 'Resting weight', 'characters go through each other': 'Paired movement', 'arm goes through the wall': 'Limbs stop at walls', 'only the face shows the feeling': 'Body acting', 'windows look painted on the wall': 'Whole window', 'it rains and the window stays dry': 'Rain on glass'}
    bad = [f'{a}: {[e["name"] for e in k.find(E, a, 3)]}' for a, w in asks.items() if w not in [e['name'] for e in k.find(E, a, 3)]]; assert not bad, '\n'.join(bad)
    known = {e['name'].lower() for e in E}; text = read(path('realism', 'references', 'giveaways.md')); lost = [w for g in re.findall(r'\*\(([^)]+)\)\*', text) for w in re.split(r', (?=[A-Z])', g) if w.lower() not in known]; assert not lost, f'realism names words that are not in the library: {lost}'
    out = run(PY, tool, 'show', 'noise'); assert out.count('## ') >= 4 and 'NOT the answer' in out; run(PY, tool, 'find', 'xyzzy', code=1)


@test
def the_blind_test_hides_and_counts(d):
    need('numpy', 'PIL'); from PIL import Image; import numpy as np; tool = path('realism', 'scripts', 'eye.py'); r = np.random.default_rng(1); made, photo = [], []
    for i in range(6):
        for kind, L in (('made', made), ('photo', photo)):
            a = np.full((360, 640, 3), 60 + i * 20, np.uint8) if kind == 'made' else r.normal(90 + i * 10, 25, (360, 640, 3)).clip(0, 255).astype(np.uint8); L.append(os.path.join(d, f'{kind}{i}.png')); Image.fromarray(a).save(L[-1])
    out = os.path.join(d, 'blind'); run(PY, tool, 'blind', *made, '--with', *photo, '--out', out, '--seed', 3); names = sorted(os.listdir(out)); assert names == [chr(65 + i) + '.jpg' for i in range(12)] + ['sheet.jpg'], names
    key = json.loads(read(out + '_answers.json')); every = put(os.path.join(d, 'a.txt'), '\n'.join(f'{k} {v["is"]} 90' for k, v in key.items())); assert '12 of 12 right' in run(PY, tool, 'score', out, every)
    half = put(os.path.join(d, 'b.txt'), '\n'.join(f'{k} photo 60' for k in key)); assert 'hardly be told' in run(PY, tool, 'score', out, half); run(PY, tool, 'score', out, put(os.path.join(d, 'c.txt'), 'A made 50\n'), code=1)
    n = run(PY, tool, 'numbers', made[0], '--with', *photo); assert re.search(r'LOOK .*fine structure', n); assert not re.search(r'LOOK .*fine structure', run(PY, tool, 'numbers', photo[2], '--with', *photo)); run(PY, tool, 'crops', made[0], '--out', os.path.join(d, 'near')); assert len(os.listdir(os.path.join(d, 'near'))) == 10; run(PY, tool, 'blind', made[0], code=1)


ONE = threading.RLock()


def inside(tool, *a, code=0):
    """Runs a tool in this process: fifty starts of Python would take minutes. One at a time, because the output is shared by all tests."""
    with ONE: return _inside(tool, *a, code=code)


def _inside(tool, *a, code):
    import contextlib, io; out, was = io.TextIOWrapper(io.BytesIO(), 'utf-8'), sys.argv; sys.argv = [tool.__name__ + '.py', *a]; end = 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        try: end = tool.main()
        except SystemExit as e: end = e.code if isinstance(e.code, int) else print(e.code) or 1
    sys.argv = was; out.flush(); text = out.buffer.getvalue().decode('utf-8').replace('\r', ''); assert (end or 0) == code, f'{tool.__name__} {a}: ended with {end}, expected {code}: {text}'; return text


def package(cls, needs=(), may=(), facts=(), md5=''):
    """A tiny Unreal package, built here byte by byte, so that no file of the engine lies in the toolkit. Names are (text, number)."""
    import struct; I = lambda *v: struct.pack(f'<{len(v)}i', *v); T = lambda s: I(len(s) + 1) + s.encode() + b'\0'
    split = lambda n: (m[1], int(m[2]) + 1) if (m := re.fullmatch(r'(.+)_(0|[1-9]\d*)', n)) else (n, 0); names = ['None', 'Class', 'Package', '/Script/CoreUObject', cls]; ref = lambda n: (names.index(split(n)[0]) if split(n)[0] in names else names.append(split(n)[0]) or len(names) - 1, split(n)[1])
    imp = [('/Script/CoreUObject', 'Class', cls)] + [('/Script/CoreUObject', 'Package', n) for n in needs]; imports = b''.join(I(*ref(a), *ref(b), 0, *ref(c)) + bytes(12) for a, b, c in imp); exports = I(-1, 0, 0, 0, *ref(cls)) + bytes(80); soft = b''.join(I(*ref(n)) for n in may); table = b''.join(T(n) + bytes(4) for n in names)
    def head(at): n, i, e, s = at; return struct.pack('<I', 0x9e2a83c1) + I(-8, 864, 522, 1009, 0, 0, 0) + T('None') + I(0, len(names), n, 0, 0) + T('id') + I(0, 0, 1, e, len(imp), i, s, len(may), s)
    z = len(head((0, 0, 0, 0))); at = (z, z + len(table), z + len(table) + len(imports), z + len(table) + len(imports) + len(exports)); return head(at) + table + imports + exports + soft + b''.join(T(k) + T(v) for k, v in facts) + (f'"FileMD5" : "{md5}"'.encode() if md5 else b'')


@test
def stock_knows_what_is_there_and_who_uses_it(d):
    tool = path('assets', 'scripts', 'stock.py'); C = os.path.join(d, 'G', 'Content')
    def pack(n, *a, **k):
        p = os.path.join(C, *n.split('/')); os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, 'wb') as f: f.write(package(*a, **k))
    put(os.path.join(d, 'G', 'G.uproject'), '{}'); pack('Tex/T_Brick_1.uasset', 'Texture2D', facts=[('Dimensions', '8192x8192')]); pack('M_Wall.uasset', 'Material', needs=['/Game/Tex/T_Brick_1', '/Game/Tex/T_Gone']); pack('SM_Wall.uasset', 'StaticMesh', needs=['/Game/M_Wall'], facts=[('Triangles', '900000'), ('NaniteEnabled', 'False')])
    pack('L_Town.umap', 'World', needs=['/Game/SM_Wall'], may=['/Game/SM_Late']); pack('SM_Late.uasset', 'StaticMesh'); pack('SKM_Rook.uasset', 'SkeletalMesh'); pack('A_Kneel.uasset', 'AnimSequence'); pack('SM_Alone.uasset', 'StaticMesh', facts=[('Triangles', '12')]); put(os.path.join(d, 'G', 'Source', 'Body.cpp'), 'Load(TEXT("/Game/SKM_") + Name);'); put(os.path.join(C, 'Data', 'scene.json'), '{"clip": "Kneel"}')
    g = os.path.join(d, 'G'); out = run(PY, tool, 'check', '--in', g, code=1); assert 'M_Wall: needs /Game/Tex/T_Gone, not there' in out and 'T_Brick' not in out.split('Heavy')[0] and '900,000 triangles' in out and '8192 x 8192' in out, out
    alone = out.split('Nothing names it')[1]; assert 'SM_Alone' in alone and not re.search('SM_Late|SKM_Rook|A_Kneel|SM_Wall|T_Brick', alone), alone
    assert 'L_Town.umap' in run(PY, tool, 'uses', 'SM_Wall', '--in', g) and 'Perhaps' in run(PY, tool, 'uses', 'SKM_Rook', '--in', g) and 'not "safe to delete"' in run(PY, tool, 'uses', 'SM_Alone', '--in', g); assert 'T_Brick_1' in run(PY, tool, 'find', 'bricks', '--in', g); run(PY, tool, 'find', 'zeppelin', '--in', g, code=1)
    w = os.path.join(d, 'W'); put(os.path.join(w, 'a.gltf'), json.dumps({'images': [{'uri': 'gone.png'}]})); put(os.path.join(w, 'main.js'), 'load("a.gltf")'); out = run(PY, tool, 'check', '--in', w, code=1); assert 'gone.png' in out and 'Nothing names it' not in out
    run(PY, tool, 'check', '--in', os.path.join(d, 'none'), code=1)


@test
def noise_has_no_seam_and_covers_what_it_should(d):
    need('numpy', 'PIL'); import numpy as np; from PIL import Image; tool = path('keywords', 'scripts', 'noise.py')
    for k in ('soft', 'ridge', 'pebble', 'crack', 'streak', 'grain'):
        o = os.path.join(d, k + '.png'); run(PY, tool, k, o, '--size', '256', '--cells', '3', '--octaves', '3'); z = np.asarray(Image.open(o), float); assert z.std() > 8, f'{k} is empty'
        for ax in (0, 1): step = np.abs(np.diff(z, axis=ax)).mean(); seam = np.abs(np.take(z, 0, ax) - np.take(z, -1, ax)).mean(); assert seam < step * 2.2 + 2, f'{k}: seam {seam:.1f}, inside {step:.1f}'
    o = os.path.join(d, 's.png'); run(PY, tool, 'soft', o, '--size', '256', '--octaves', '4', '--cover', '0.25', '--normal', '2'); assert .15 < (np.asarray(Image.open(o)) > 127).mean() < .35 and os.path.exists(os.path.join(d, 's_N.png')); run(PY, tool, 'pack', o, '--size', '256', '--octaves', '4'); assert Image.open(o).mode == 'RGBA'; run(PY, tool, 'soft', o, '--size', '300', code=1)


@test
def depth_and_pixels_say_what_happened(d):
    need('numpy', 'PIL'); import numpy as np; from PIL import Image; r = np.random.default_rng(3); p = lambda n: os.path.join(d, n)
    a = r.normal(120, 28, (400, 600)).clip(0, 255); fog = a.copy(); fog[:200] = 170 + (fog[:200] - 120) * .1; pic = np.stack([a, a, a], -1); pic[230:360, 60:260] = (40, 90, 230)
    for n, x in (('a.png', a), ('fog.png', fog), ('odd.png', pic), ('small.png', a[:100])): Image.fromarray(x.astype('u1')).save(p(n))
    tool = path('keywords', 'scripts', 'depth.py'); box = ('--near', '0,.6,1,1', '--far', '0,.1,1,.4'); out = run(PY, tool, p('a.png'), p('fog.png'), '--names', 'before,fog', *box); rows = [x for x in out.splitlines() if x.startswith(('before', 'fog'))]; assert len(rows) >= 2, out
    far = [float(x.split()[6]) for x in rows[:2]]; assert far[1] < far[0] * .3, f'fog did not soften the far part: {far}'
    assert 'hardly anything' in run(PY, tool, p('a.png'), p('a.png'), '--names', 'before,same', *box); run(PY, tool, p('a.png'), p('small.png'), code=1); run(PY, tool, p('a.png'), code=1)
    tool = path('keywords', 'scripts', 'pixels.py'); out = run(PY, tool, p('odd.png'), '--out', p('px')); flat = [x for x in out.splitlines() if 'ONE FLAT COLOUR' in x]; assert len(flat) == 1 and 'blue' in flat[0] and 'bottom left' in flat[0], out; assert 'Odd ones out' in out and os.path.exists(p('px/map.jpg')) and os.path.exists(p('px/zoom.jpg')); assert 'another colour' in run(PY, tool, p('odd.png'), '--at', '.42,.75'); run(PY, tool, p('odd.png'), '--at', '4,9', code=1); run(PY, tool, p('none.png'), code=1)


@test
def relief_is_deep_seamless_and_true_to_size(d):
    need('numpy', 'PIL'); import numpy as np; from PIL import Image; tool = path('workshop', 'scripts', 'relief.py')
    kinds = {'brick': (.009, .03), 'plaster': (.012, .04), 'boards': (.012, .04), 'timber': (.012, .045)}
    with concurrent.futures.ThreadPoolExecutor(4) as pool: list(pool.map(lambda k: run(PY, tool, k, os.path.join(d, k), '--size', '512'), kinds))
    for kind, deep in kinds.items():
        o = os.path.join(d, kind); j = json.loads(read(o + '.json')); H = np.asarray(Image.open(o + '_H.png')).astype(float); assert deep[0] < j['depth_m'] < deep[1], (kind, j); assert H.max() == 65535 and H.min() == 0
        for ax in (0, 1): seam = np.abs(np.take(H, 0, ax) - np.take(H, -1, ax)).mean(); usual = np.abs(np.diff(H, axis=ax)).mean((0, 1)); most = np.abs(np.diff(H, axis=ax)).mean(1 - ax).max(); assert seam <= max(most, usual * 2) * 1.05, f'{kind}: a seam is visible ({seam:.0f}, usual {usual:.0f})'
        N = np.asarray(Image.open(o + '_N.png')).astype(float) / 127.5 - 1; assert abs(np.linalg.norm(N, axis=-1).mean() - 1) < .02 and N[..., 2].min() > -.02
    H = np.asarray(Image.open(os.path.join(d, 'brick_H.png'))).astype(float); rows = H.mean(1); joint = rows < (rows.min() + rows.max()) / 2; assert np.count_nonzero(joint[1:] & ~joint[:-1]) in (17, 18, 19), 'a brick wall of 1.35 m has 18 rows'
    run(PY, tool, 'brick', os.path.join(d, 'x'), '--age', '3', code=1); run(PY, tool, 'brick', os.path.join(d, 'x'), '--colour', 'red', code=1)


@test
def every_environment_can_be_kept_under_control(d):
    tool = path('keywords', 'scripts', 'environment.py'); assert 'all in order' in run(PY, tool, 'check'); names = [l.split()[1] for l in run(PY, tool, 'list').splitlines()]; assert len(names) >= 20, names
    o = os.path.join(d, 'env', 'DOCK.md'); run(PY, tool, 'sheet', 'street', 'night', 'rain', '--out', o); t = read(o); rows = [l for l in t.splitlines() if l.startswith('| ⬜')]; assert len(rows) > 90; heads = [r.split('|')[3].strip().lower() for r in rows]
    run(PY, tool, 'sheet', 'street', '--out', o, code=1); run(PY, tool, 'sheet', 'night', '--out', o + 'x', code=1); assert 'red and open' in run(PY, tool, 'state', os.path.join(d, 'env'), code=1); put(o, t.replace('| ⬜ | 🔴', '| ✅ | 🔴')); run(PY, tool, 'state', os.path.join(d, 'env')); run(PY, tool, 'state', os.path.join(d, 'none'), code=1)


@test
def parts_of_different_makers_fit(d):
    tool = path('workshop', 'scripts', 'kit.py'); sys.path.insert(0, os.path.dirname(tool)); import kit; run(PY, tool, 'plan', os.path.join(d, 'none.json'), code=1)
    f = os.path.join(d, 'a', 'kit.json'); inside(kit, 'example', f); out = inside(kit, 'plan', f); assert '16 places' in out and 'Hint' not in out, out; b = inside(kit, 'brief', f, 'door'); assert 'ONE part and nothing else: "door"' in b and '0.3 m' in b and 'Fit to the part "shop", lintel' in b and 'Others count on this' in inside(kit, 'brief', f, 'shop')
    inside(kit, 'grey', f); assert 'Still grey' in inside(kit, 'place', f); g, _ = kit.read_glb(os.path.join(d, 'a', 'whole.glb')); assert sum(n['name'].startswith('window_') for n in g['nodes']) == 8
    p = {'only': 'x', 'size': [2, 3, .3], 'left': 'w', 'right': 'w', 'bottom': 'w', 'top': None, 'materials': ['TMP_Grey'], 'triangles': 50}; K = {'name': 'k', 'what': 'x', 'look': ['x'], 'metres_per_texture': 2, 'materials': {'TMP_Grey': 'x'}, 'joints': {'w': [-.3, 0], 'v': [-.2, 0]}, 'parts': {'wall': p, 'post': {**p, 'size': [.3, 3, .3]}}, 'faces': [{'at': [0, 0, 0], 'turn': 0, 'rows': [['wall', 'post']]}, {'at': [2.3, 0, -.3], 'turn': 90, 'rows': [['wall']]}]}
    f = os.path.join(d, 'b', 'kit.json'); put(f, json.dumps(K)); inside(kit, 'plan', f); inside(kit, 'grey', f)
    for n in ('wall', 'post'): os.replace(os.path.join(d, 'b', n + '.grey.glb'), os.path.join(d, 'b', n + '.glb'))
    out = inside(kit, 'check', f); assert out.count('fits') == 2, out; inside(kit, 'place', f); g, b = kit.read_glb(os.path.join(d, 'b', 'whole.glb')); V = [q for _, t, _ in kit.triangles(g, b) for q in t]; assert [round(max(q[i] for q in V), 3) for i in (0, 2)] == [2.3, 0] and round(min(q[2] for q in V), 3) == -2.3
    g, b = kit.read_glb(os.path.join(d, 'b', 'wall.glb')); a = g['bufferViews'][3]; at = a['byteOffset']; import struct; I = struct.unpack_from('<36I', b, at); flip = b[:at] + struct.pack('<36I', *(x for t in range(0, 36, 3) for x in (I[t], I[t + 2], I[t + 1]))); w = os.path.join(d, 'b', 'wall.glb'); kit.write_glb(w, g, flip); assert 'inside out' in inside(kit, 'check', f, 'wall', code=1)
    def bad(word, part='wall', do='check', **new): L = json.loads(json.dumps(K)); L['parts']['wall'].update(new); put(f, json.dumps(L)); kit.write_glb(w, g, b); out = inside(kit, do, f, part, code=1); assert word in out, (word, out)
    bad('allowed is', size=[2, 3, .2]); bad('triangles, allowed', triangles=5); bad('ends in "v"', do='plan', right='v')
    bad('its card doesn\'t say that', do='plan', reads={'post': ['width']}); L = json.loads(json.dumps(K)); L['faces'][1]['at'] = [2.3, 0, 0]; put(f, json.dumps(L)); assert 'stand inside each other' in inside(kit, 'plan', f, code=1); L = json.loads(json.dumps(K)); L['metres_per_texture'] = 1; put(f, json.dumps(L)); assert 'one texture covers 2.00 m' in inside(kit, 'check', f, 'post', code=1)


@test
def nothing_is_made_twice_and_nothing_is_lost(d):
    tool = path('assets', 'scripts', 'recipes.py'); here = os.getcwd(); os.chdir(d)
    try:
        run(PY, tool, 'list', code=1); sys.path.insert(0, os.path.dirname(tool)); import recipes; go = lambda *a, code=0: inside(recipes, *a, code=code); put(os.path.join(d, 'art', 'dot.py'), "import sys\nif sys.argv[1] == 'bad': sys.exit('no colour')\nopen(sys.argv[2], 'w').write(sys.argv[1] * 9)\n"); add = ['add', 'dot', '--from', 'art/dot.py', '--each', 'a:c=1', 'b:c=2', '--cmd', '{python} art/dot.py {c} {out}']
        go(*add, '--out', 'art/out/dot.txt', code=1); go(*add, '--out', 'art/out/{kind}.txt'); assert '2 made' in go('make'); assert '0 made, 2 were up to date' in go('make'); assert 'not proven' in go('drop', 'dot', code=1) and os.path.exists('art/out/a.txt')
        assert 'last byte' in go('prove', 'dot:a'); go('drop', 'dot:a'); assert not os.path.exists('art/out/a.txt') and 'dropped' in go('list', 'dot:a'); assert '1 made' in go('make'); put(os.path.join(d, 'art', 'out', 'a.txt'), 'by hand'); assert 'left alone' in go('make') and open('art/out/a.txt').read() == 'by hand'; go('drop', 'dot:a', code=1)
        open('art/dot.py', 'a').write('# changed'); assert '1 made' in go('make'); go('add', 'bad', '--from', 'art/dot.py', '--out', 'art/out/bad.txt', '--cmd', '{python} art/dot.py bad {out}'); assert 'no colour' in go('make', code=1); go('add', 'thief', '--from', 'art/dot.py', '--out', 'art/out/a.txt', '--cmd', 'x {out}', code=1)
        put(os.path.join(d, 'G.uproject'), '{}'); put(os.path.join(d, 'Intermediate', 'x.obj'), 'x' * 90000); put(os.path.join(d, 'Source', 'a.cpp'), 'x'); put(os.path.join(d, 'Plugins', 'P', 'Binaries', 'p.dll'), 'x' * 50000); t = go('space', '.'); assert 'Intermediate' in t and 'Binaries' not in t, t
    finally: os.chdir(here)


@test
def land_is_cut_by_water_and_can_be_walked(d):
    tool = path('worlds', 'scripts', 'land.py'); f = os.path.join(d, 'land.json'); run(PY, tool, 'check', f, code=1); sys.path.insert(0, os.path.dirname(tool)); import land; go = lambda *a, code=0: inside(land, *a, code=code); go('example', f); go('example', f, code=1); s = json.load(open(f)); s.update(points=253, tiles=2); json.dump(s, open(f, 'w'))
    t = go('make', f); assert 'largest gap 0' in t and 'all in order' in t, t
    import numpy as np; from PIL import Image; read = lambda: np.asarray(Image.open(os.path.join(d, 'height.png'))).astype(float); z = read(); assert z.shape == (253, 253) and z.max() > 60000; go('view', f, '--from', '900,1500', '--to', '1000,300'); G = np.asarray(Image.open(os.path.join(d, 'ground.png'))).astype(int).sum(2); assert abs(G - 255).max() < 6, 'the shares of the ground must add up'
    go('make', f); assert (read() == z).all(), 'the same sheet must give the same land'; z[110:116, 130:165] += 9000; Image.fromarray(z.clip(0, 65535).astype('u2')).save(os.path.join(d, 'height.png')); assert 'uphill' in go('check', f, code=1)
    for k in ('hills', 'dunes', 'coast', 'plain'): json.dump({'kind': k, 'size': 1000, 'points': 129, 'high': 40, 'seed': 2}, open(f, 'w')); t = go('make', f); assert 'all in order' in t, k + t
    json.dump({'kind': 'moon', 'size': 1000, 'points': 129, 'high': 40}, open(f, 'w')); go('make', f, code=1)


@test
def the_asset_tree_means_one_thing(d):
    tool = path('workshop', 'scripts', 'tree.py'); T = ['--tree', os.path.join(d, 'docs', 'TREE.md')]; run(PY, tool, 'find', 'x', *T, code=1); sys.path.insert(0, os.path.dirname(tool)); import tree
    go = lambda *a, code=0: inside(tree, *a, *T, code=code)
    go('find', 'x', code=1); go('add', 'House 1', 'SM_House'); assert 'House 1/Room 2' in go('add', 'House 1/Room', '-n', '2'); go('add', 'House 1/Corridor'); go('add', 'House 1/Room 1/Sofa', 'SM_Sofa'); assert go('add', 'House 1/Room 2/Sofa', 'SM_Sofa', '-n', '2').split() == 'House 1/Room 2/Sofa 2.1 House 1/Room 2/Sofa 2.2'.split()
    go('add', 'Room 1/Lamp', 'SM_Lamp'); assert 'Lamp 1.2' in go('add', 'Corridor 1/Lamp', 'SM_Lamp'), 'a name twice in one house'; go('add', 'Sofa 2.1/Cushion', 'SM_Cushion'); out = go('find', 'sofa_2.1'); assert 'House 1/Room 2/Sofa 2.1' in out and 'in 2 more' in out and 'Cushion 2.1.1' in out
    go('set', 'sofa 2.1', 'SM_Red', '--note', 'torn'); assert 'stands 2 times' in go('uses', 'SM_Sofa'); assert '2 changed' in go('set', 'sofa 2.2', 'SM_Old', '--all'); go('uses', 'SM_Sofa', code=1); assert 'Sofa 1.2, and 1 inside' in go('move', 'sofa 2.1', 'Room 1') and 'Cushion 1.2.1' in go('show', 'Room 1')
    go('add', 'House 2/Room', code=1); go('add', 'House 2'); go('add', 'House 2/Room'); assert 'can mean 2' in go('find', 'Room 1', code=1); go('find', 'House 2/Room 1'); go('add', 'House 2/Room 1/Bed', 'SM_Bed'); go('check'); n = os.path.join(d, 'n.txt'); L = go('names').splitlines(); put(n, '\n'.join(L)); go('check', '--seen', n); put(n, '\n'.join(L[:-1] + ['House_2/Ghost\tSM_X'])); out = go('check', '--seen', n, code=1); assert 'Bed 1.1: is in the tree, not in the running game' in out and 'ghost: is in the running game' in out
    g = os.path.join(d, 'G'); put(os.path.join(g, 'SM_House.obj'), 'v 0 0 0'); put(os.path.join(g, 'SM_Lost.obj'), 'v 0 0 0'); out = go('check', '--game', g, code=1); assert 'SM_Bed: stands 1 times' in out and 'SM_Lost' in out.split('Open')[1] and 'SM_House' not in out.replace('House 1', '')
    go('add', 'House 4'); go('add', 'House 4/Room', '-n', '3'); go('add', 'House 4/Room 1/Sofa', 'SM_Sofa'); go('add', 'House 4/Room 3/Curtain', 'SM_C'); go('link', 'Curtain 3.1', 'House 4/Room 1/Sofa 1.1', 'colour', code=1); go('card', 'House 4', 'wear: old'); go('card', 'House 4/Room 1/Sofa 1.1', 'colour: red', 'height: 0.8 m'); b = go('link', 'Curtain 3.1', 'House 4/Room 1/Sofa 1.1', 'colour'); assert 'colour: red' in b and 'wear: old' in b and 'height' not in b, b
    assert 'Curtain 3.1 was made for the old colour' in go('card', 'House 4/Room 1/Sofa 1.1', 'colour: green'); assert 'now it is "green"' in go('check', code=1); go('move', 'House 4/Room 1/Sofa 1.1', 'House 4/Room 2'); assert 'House 4/Room 2/Sofa 2.1, colour: green (was red' in go('brief', 'Curtain 3.1'); go('link', 'Curtain 3.1', 'House 4/Room 2/Sofa 2.1', 'colour'); go('check')
    go('card', 'House 4', 'a: 1', 'b: 1', 'c: 1', 'd: 1', 'e: 1', code=1); go('card', 'House 4', 'a: ' + 'x' * 99, code=1); assert 'look at it again' in go('drop', 'House 4/Room 2'); go('check')
    kit = path('workshop', 'scripts', 'kit.py'); k = os.path.join(d, 'k', 'kit.json')
    for a in ('example', 'grey', 'place'): run(PY, kit, a, k)
    assert 'Shop 1 to Cornice 4' in go('take', os.path.join(d, 'k', 'placed.json'), 'House 3'); go('drop', 'House 3'); go('find', 'cornice 4', code=1)


@test
def nothing_private_is_inside(d):
    bad = []
    for base, ds, fs in os.walk(ROOT):
        ds[:] = [x for x in ds if x not in ('.git', 'captures', '__pycache__')]
        for f in fs:
            p = os.path.join(base, f)
            if os.path.samefile(p, __file__): continue                             # it holds the patterns themselves
            if f.lower().endswith(('.pdf', '.mp4', '.env', '.uasset', '.umap')): bad.append(f'{f} does not belong here')
            if f.endswith(('.md', '.py', '.js', '.json', '.html', '.sh', '.cpp', '.h', '.ini', '.yml', '.cs')) and os.path.getsize(p) < 2e6:
                if re.search(r'[A-Z]:[\\/]Users[\\/]\w|/home/\w+/|/c/Users/|[\w.]+@(gmail|outlook|yahoo|hotmail)\.|sk-[A-Za-z0-9]{20}|ghp_[A-Za-z0-9]{20}', read(p)): bad.append(f'{os.path.relpath(p, ROOT)}: a private path, address or key')
    assert not bad, '\n'.join(bad)


def one(f):
    start = time.time()
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        try: f(d); return f"{f.__name__} ({time.time() - start:.0f} s)", 'ok  ', ''
        except Skip as e: return f.__name__, 'FAIL' if '--all' in sys.argv else 'skip', f'{e} is not installed'
        except AssertionError as e: return f.__name__, 'FAIL', str(e) or 'see the test'
        except Exception as e: return f.__name__, 'FAIL', f'{type(e).__name__}: {e}'


if __name__ == '__main__':
    OUT = sys.stdout                                    # the real one: a tool inside a test may have borrowed sys.stdout at that moment
    only = sys.argv[sys.argv.index('--only') + 1] if '--only' in sys.argv else ''; todo = [t for t in TESTS if only in t.__name__]; bad = not todo
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        for name, state, why in pool.map(one, todo): bad |= state == 'FAIL'; print(state, name.replace('_', ' ') + (':  ' + why if why else ''), flush=True, file=OUT)
    print('FAILED' if bad else f'ALL GOOD, {len(todo)} tests', flush=True, file=OUT); sys.exit(bad)
