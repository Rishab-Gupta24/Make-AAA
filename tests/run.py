#!/usr/bin/env python3
"""All checks of the toolkit, side by side, in under a minute.   python tests/run.py [--all] [--only name]
--all makes a missing program (node, sh, numpy, pillow) a failure instead of a skip. That is what GitHub uses."""
import concurrent.futures, json, os, random, re, shutil, subprocess, sys, tempfile, time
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
    tool = path('performance', 'scripts', 'unreal_csv_report.py')
    def rec(name, ms, n=400): return put(os.path.join(d, name), 'FrameTime,GPUTime,GameThreadTime\n' + '\n'.join(f'{ms},{ms - 4},3' for _ in range(n)))
    run(PY, tool, rec('ok.csv', 12)); assert 'TOO SLOW' in run(PY, tool, rec('slow.csv', 30), code=1); assert 'NOTHING' in run(PY, tool, rec('short.csv', 12, 100), code=1); run(PY, tool, put(os.path.join(d, 'x', 'empty.csv'), ''), code=1); run(PY, tool, os.path.join(d, 'none.csv'), code=1)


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
    worst = lambda slip: int(re.search(r'worst (\d+)%', run(PY, tool, walk(slip))).group(1)); assert worst(0) <= 5 and worst(.4) >= 30


@test
def keywords_leads_from_a_complaint_to_the_word(d):
    tool = path('keywords', 'scripts', 'keywords.py'); assert 'all complete' in run(PY, tool, 'check'); sys.path.insert(0, os.path.dirname(tool)); import keywords as k; E = k.load(); n = len(E)
    for f in (path('keywords', 'SKILL.md'), os.path.join(ROOT, 'README.md')): assert f'{n} build words' in read(f), f'{os.path.basename(f)} names another number than {n}'
    asks = {'skin looks like plastic': 'Subsurface scattering', 'the light is flat and fake': 'Global illumination', 'feet are sliding': 'Foot locking', 'you can see the texture repeating on the ground': 'Macro variation noise', 'hair looks like a helmet': 'Strand hair', 'punch feels light': 'Hit stop', 'it feels choppy': 'Even pace', 'objects float above the ground': 'Contact shadows', 'street looks empty': 'Set dressing', 'he never blinks': 'Gaze', 'corpse twitches': 'Living fall', 'neon sign doesnt light the street': 'Glow that lights', 'metal looks like plastic': 'Metal or not', 'night is too blue, no tension': 'Darkness', 'i hear the enemy through the wall': 'Sound behind walls'}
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
    only = sys.argv[sys.argv.index('--only') + 1] if '--only' in sys.argv else ''; todo = [t for t in TESTS if only in t.__name__]; bad = not todo
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        for name, state, why in pool.map(one, todo): bad |= state == 'FAIL'; print(state, name.replace('_', ' ') + (':  ' + why if why else ''), flush=True)
    print('FAILED' if bad else 'ALL GOOD'); sys.exit(bad)
