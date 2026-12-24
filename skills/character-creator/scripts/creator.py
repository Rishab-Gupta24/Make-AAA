#!/usr/bin/env python3
"""Runs the character creator without clicking. Needs only Python 3 and Chrome, Edge or Chromium.

  creator.py open  recipe.json                      edit it in the browser, every change is saved into the file
  creator.py make  recipe.json out/ [options]       pictures and a GLB model
      --shots three,front,side,close,body           or with expression, light and clay: close:angry:lamp, front:calm:side:clay
      --level 1        points of the model: 0 light, 1 medium, 2 fine, -1 no model
      --texture 4096   size of the skin pictures      --textures   also as separate files      --size 900x1100
Expressions: calm smile angry afraid grieving shouting eyes_closed. Light: studio side lamp day."""
import argparse, functools, http.server, json, os, secrets, shutil, subprocess, sys, tempfile, threading, webbrowser
STUDIO = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'studio')
def browser():
    names = ['google-chrome', 'chromium', 'chromium-browser', 'chrome', 'msedge', 'microsoft-edge']
    roots = [os.environ.get(k, '') for k in ('PROGRAMFILES', 'PROGRAMFILES(X86)', 'LOCALAPPDATA')]
    paths = [os.path.join(r, *p) for r in roots if r for p in (('Google', 'Chrome', 'Application', 'chrome.exe'), ('Microsoft', 'Edge', 'Application', 'msedge.exe'))] + ['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge']
    return next((p for p in [os.environ.get('CREATOR_BROWSER', '')] + [shutil.which(n) or '' for n in names] + paths if p and os.path.exists(p)), None)
def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument('do', choices=['open', 'make']); a.add_argument('recipe'); a.add_argument('out', nargs='?', default='.'); a.add_argument('--shots', default='three,front,side'); a.add_argument('--level', type=int, default=1); a.add_argument('--texture', type=int, default=4096); a.add_argument('--textures', action='store_true'); a.add_argument('--size', default='900x1100'); a.add_argument('--wait', type=int, default=150); o = a.parse_args()
    recipe = json.load(open(o.recipe, encoding='utf-8')) if os.path.exists(o.recipe) else {'name': os.path.splitext(os.path.basename(o.recipe))[0]}
    key = secrets.token_urlsafe(16); w, h = map(int, o.size.split('x')); shots = [s for s in o.shots.split(',') if s]; done = threading.Event(); state = {'error': None}
    job = dict(recipe=recipe, live=o.do == 'open', shots=shots, level=o.level, texture=o.texture, textures=o.textures, width=w, height=h)
    allowed = {s.replace(':', '_') + '.png' for s in shots} | {'model.glb', 'colour.jpg', 'normal.png', 'rough.jpg', 'eye.png'}
    class H(http.server.SimpleHTTPRequestHandler):
        def log_message(s, *q): pass
        def good(s): return s.path.endswith('key=' + key)
        def do_GET(s):
            if s.path.startswith('/job'):
                if not s.good(): return s.send_error(403)
                b = json.dumps(job).encode(); s.send_response(200); s.send_header('Content-Length', str(len(b))); s.end_headers(); s.wfile.write(b)
            else: super().do_GET()
        def do_POST(s):
            if not s.good(): return s.send_error(403)
            n = s.path[5:].split('?')[0]; b = s.rfile.read(int(s.headers.get('Content-Length', 0)))
            if n == 'error': state['error'] = b.decode(errors='replace')
            elif n == 'recipe' and o.do == 'open': t = o.recipe + '.tmp'; json.dump(json.loads(b), open(t, 'w', encoding='utf-8'), indent=1, ensure_ascii=False); os.replace(t, o.recipe)
            elif n in allowed: os.makedirs(o.out, exist_ok=True); p = os.path.join(o.out, recipe.get('name', 'character').replace(' ', '_').replace('/', '_') + ('.glb' if n == 'model.glb' else '_' + n)); open(p, 'wb').write(b); print(p, f'{len(b) / 1e6:.1f} MB', flush=True)
            s.send_response(200); s.send_header('Content-Length', '0'); s.end_headers()
            if n in ('done', 'error'): done.set()
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=STUDIO)); threading.Thread(target=srv.serve_forever, daemon=True).start(); url = f'http://127.0.0.1:{srv.server_port}/index.html?job={key}'
    if o.do == 'open':
        print('Open in the browser:', url, '\nEvery change is saved into', o.recipe, '. Stop with Ctrl+C.', flush=True); webbrowser.open(url)
        try: threading.Event().wait()
        except KeyboardInterrupt: return 0
    b = browser()
    if not b: print('No Chrome, Edge or Chromium found. Set CREATOR_BROWSER to its path.'); return 2
    tmp = tempfile.mkdtemp(prefix='creator_'); p = subprocess.Popen([b, '--headless=new', '--no-first-run', '--mute-audio', '--hide-scrollbars', '--ignore-gpu-blocklist', '--enable-unsafe-swiftshader', f'--user-data-dir={tmp}', f'--window-size={max(w + 400, 1300)},{h + 100}', url], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    ok = done.wait(o.wait); p.terminate()
    try: p.wait(10)
    except subprocess.TimeoutExpired: p.kill()
    shutil.rmtree(tmp, ignore_errors=True)
    if not ok: print('Nothing after', o.wait, 'seconds'); return 1
    if state['error']: print('ERROR', state['error']); return 1
    return 0
if __name__ == '__main__': sys.exit(main())
