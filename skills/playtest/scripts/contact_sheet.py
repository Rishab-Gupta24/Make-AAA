"""Joins screenshots into one picture, with their names. python contact_sheet.py out.jpg <columns> <files...>"""
import glob, os, sys
try:
    from PIL import Image, ImageDraw
except ImportError as e: raise SystemExit(f'This needs the Python package {e.name}. Install it with:  python -m pip install pillow')

if len(sys.argv) < 4 or not sys.argv[2].isdigit() or not 1 <= int(sys.argv[2]) <= 40: raise SystemExit(__doc__ + '\ncolumns is a number from 1 to 40')
out, cols = sys.argv[1], int(sys.argv[2]); files = [f for a in sys.argv[3:] for f in (sorted(glob.glob(a)) or [a]) if os.path.isfile(f)]; width = 1920 // cols; pics = []
if not files: raise SystemExit('no such pictures: ' + ' '.join(sys.argv[3:]))
for f in files:
    with Image.open(f) as raw: im = raw.convert('RGB')
    im = im.resize((width, im.height * width // im.width)); ImageDraw.Draw(im).text((6, 4), os.path.splitext(os.path.basename(f))[0], fill=(255, 255, 0)); pics.append(im)
high = max(p.height for p in pics); sheet = Image.new('RGB', (width * cols, high * ((len(pics) + cols - 1) // cols)))
for i, im in enumerate(pics): sheet.paste(im, (i % cols * width, i // cols * high))
sheet.save(out, quality=88); print(f'{len(pics)} pictures in {out}')
