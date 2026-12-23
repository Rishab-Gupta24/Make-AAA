"""Puts the plan files into a game project. Never overwrites anything.
python new_project.py <project folder> --name "My Game" [--engine unreal|unity|godot|web|other] [--size small|full]"""
import argparse, datetime, os, sys

p = argparse.ArgumentParser(); p.add_argument('folder'); p.add_argument('--name', required=True)
p.add_argument('--engine', default='other', choices=['unreal', 'unity', 'godot', 'web', 'other']); p.add_argument('--size', default='full', choices=['small', 'full']); a = p.parse_args()

SOURCE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'templates')
FULL = ['PRODUCTION_PLAN.md', 'PRD.md', 'DESIGN.md', 'STORY.md', 'METRICS.md', 'ARCHITECTURE.md', 'ART_BIBLE.md', 'GAME_STUDY.md', 'CREDITS.md']
IGNORE = {
    'unreal': 'Binaries/\nBuild/\nDerivedDataCache/\nIntermediate/\nSaved/\n.vs/\n*.sln\n*.slnx\n',
    'unity': '[Ll]ibrary/\n[Tt]emp/\n[Oo]bj/\n[Bb]uild/\n[Bb]uilds/\n[Ll]ogs/\n[Uu]serSettings/\n*.csproj\n*.sln\n',
    'godot': '.godot/\nbuild/\n',
    'web': 'node_modules/\ndist/\n',
    'other': 'build/\n'}
BIG = {'unreal': ['uasset', 'umap'], 'unity': ['fbx', 'psd'], 'godot': [], 'web': [], 'other': []}

made, kept = [], []
def write(name, text):
    path = os.path.join(a.folder, name)
    if os.path.exists(path): kept.append(name); return
    os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
    with open(path, 'w', encoding='utf-8', newline='\n') as f: f.write(text)
    made.append(name)
def template(name):
    with open(os.path.join(SOURCE, name), encoding='utf-8') as f: return f.read().replace('{{GAME}}', a.name).replace('{{DATE}}', datetime.date.today().isoformat())

small = a.size == 'small'
if small: write('docs/PRODUCTION_PLAN.md', template('PLAN.small.md')); write('docs/CREDITS.md', template('CREDITS.md'))
else:
    for n in FULL: write('docs/' + n, template(n))
write('CLAUDE.md', template('CLAUDE.small.md' if small else 'CLAUDE.template.md'))
write('.gitignore', IGNORE[a.engine] + '.env\n*.log\n')
if a.size == 'full':
    kinds = BIG[a.engine] + ['png', 'tga', 'wav', 'ogg', 'mp4', 'blend', 'glb']
    write('.gitattributes', '* text=auto\n' + ''.join(f'*.{k} filter=lfs diff=lfs merge=lfs -text\n' for k in kinds))
print('Made: ' + (', '.join(made) or 'nothing'))
if kept: print('Left as they were: ' + ', '.join(kept) + '. Add what is missing by hand.')
if '.gitattributes' in made: print('Large files go through Git LFS. Run "git lfs install" once before the first commit.')
