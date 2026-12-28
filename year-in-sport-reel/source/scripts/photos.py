#!/usr/bin/env python3
"""Shared photo helpers. As a command: photos.py scan PHOTO_DIR contact.jpg
prints size and capture date of every photo and draws a contact sheet with a 10% grid for picking focus points."""
import glob, os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageOps
try:
    import pillow_heif; pillow_heif.register_heif_opener()
except ImportError: pass
EXT = ('.jpg', '.jpeg', '.png', '.webp', '.heic', '.heif')

def load(path):
    """-> (upright RGB image, 'YYYY-MM-DD' from EXIF or None)"""
    try: im = Image.open(path)
    except Exception:
        if sys.platform != 'darwin': raise SystemExit(f'Cannot open {path}: install "pillow-heif" for HEIC, or convert it to JPG.')
        t = os.path.join(tempfile.mkdtemp(), 'x.jpg')
        subprocess.run(['sips', '-s', 'format', 'jpeg', '-s', 'formatOptions', '95', path, '--out', t], check=True, stdout=subprocess.DEVNULL)
        im = Image.open(t)
    ex = im.getexif(); d = ex.get_ifd(0x8769).get(36867) or ex.get(306)
    return ImageOps.exif_transpose(im).convert('RGB'), d and str(d)[:10].replace(':', '-')

def scan(folder, out):
    F = sorted(f for f in glob.glob(os.path.join(folder, '*')) if f.lower().endswith(EXT))
    if not F: raise SystemExit('No photos found.')
    cols, cw, ch = 5, 390, 560; S = Image.new('RGB', (cols * cw, -(-len(F) // cols) * ch), '#222'); g = ImageDraw.Draw(S)
    for i, f in enumerate(F):
        im, d = load(f); print(f"{i + 1:2} | {os.path.basename(f)} | {im.width}x{im.height} | {d or 'NO DATE'}")
        im.thumbnail((cw - 10, ch - 30)); x, y = i % cols * cw, i // cols * ch + 22; S.paste(im, (x, y)); g.text((x + 2, y - 16), f'{i + 1}  {os.path.basename(f)[:34]}  {d}', fill='white')
        for k in range(1, 10):
            c = '#ff0' if k == 5 else '#bbb'
            g.line((x + im.width * k / 10, y, x + im.width * k / 10, y + im.height), fill=c); g.line((x, y + im.height * k / 10, x + im.width, y + im.height * k / 10), fill=c)
    S.save(out, quality=88); print('contact sheet:', out)

if __name__ == '__main__':
    if len(sys.argv) != 4 or sys.argv[1] != 'scan': raise SystemExit(__doc__)
    scan(sys.argv[2], sys.argv[3])
