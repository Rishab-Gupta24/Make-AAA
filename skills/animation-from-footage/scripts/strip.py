"""One picture per frame, numbered, on a single sheet. For studying one move.
python strip.py video.mp4 --start 12.4 --out cut.jpg [--cols 8 --rows 4] [--width 240] [--fps 30] [--crop w:h:x:y]"""
import argparse, subprocess, tempfile, glob, os, shutil
try:
    from PIL import Image, ImageDraw
except ImportError as e: raise SystemExit(f'This needs the Python package {e.name}. Install it with:  python -m pip install pillow')

p = argparse.ArgumentParser(); p.add_argument('video'); p.add_argument('--start', type=float, default=0); p.add_argument('--out', required=True)
p.add_argument('--cols', type=int, default=8); p.add_argument('--rows', type=int, default=4); p.add_argument('--width', type=int, default=240)
p.add_argument('--fps', help='leave out to keep every frame of the video'); p.add_argument('--crop', help='w:h:x:y in pixels of the video'); a = p.parse_args()
if a.cols < 1 or a.rows < 1 or a.width < 16: raise SystemExit('cols and rows are at least 1, width at least 16')
if not shutil.which('ffmpeg'): raise SystemExit('This needs ffmpeg, which was not found. Get it from ffmpeg.org or your package manager')

steps = ([f'crop={a.crop}'] if a.crop else []) + ([f'fps={a.fps}'] if a.fps else []) + [f'scale={a.width}:-2']
with tempfile.TemporaryDirectory() as d:
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-ss', str(a.start), '-i', a.video, '-vf', ','.join(steps), '-fps_mode', 'passthrough', '-frames:v', str(a.cols * a.rows), os.path.join(d, '%05d.png')], check=True)
    files = sorted(glob.glob(os.path.join(d, '*.png')))
    if not files: raise SystemExit('No frames. Is --start inside the video?')
    with Image.open(files[0]) as first: w, h = first.size
    sheet = Image.new('RGB', (w * a.cols, h * ((len(files) + a.cols - 1) // a.cols)))
    for i, f in enumerate(files):
        with Image.open(f) as raw: im = raw.convert('RGB')          # closed at once, or Windows can't delete the folder
        t = ImageDraw.Draw(im); t.rectangle((0, 0, 30, 14), fill=(0, 0, 0)); t.text((4, 1), str(i), fill=(255, 255, 0)); sheet.paste(im, (i % a.cols * w, i // a.cols * h))
    sheet.save(a.out, quality=90)
print(f'{len(files)} frames in {a.out}')
