"""Joins screenshots into one picture, with their names. python contact_sheet.py out.jpg <columns> <files...>"""
import glob, os, sys
from PIL import Image, ImageDraw

if len(sys.argv) < 4: raise SystemExit(__doc__)
out, cols = sys.argv[1], int(sys.argv[2]); files = [f for a in sys.argv[3:] for f in (sorted(glob.glob(a)) or [a])]; width = 1920 // cols; pics = []
for f in files:
    with Image.open(f) as raw: im = raw.convert('RGB')
    im = im.resize((width, im.height * width // im.width)); ImageDraw.Draw(im).text((6, 4), os.path.splitext(os.path.basename(f))[0], fill=(255, 255, 0)); pics.append(im)
high = max(p.height for p in pics); sheet = Image.new('RGB', (width * cols, high * ((len(pics) + cols - 1) // cols)))
for i, im in enumerate(pics): sheet.paste(im, (i % cols * width, i // cols * high))
sheet.save(out, quality=88); print(f'{len(pics)} pictures in {out}')
