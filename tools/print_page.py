#!/usr/bin/env python3
"""Fetch the image of a printed page from the Internet Archive, to look at one place (tools/print_compare.py names leaf and crop).
usage: print_page.py SCAN_ID LEAF [--crop X,Y,W,H] [--out FILE.png]     LEAF = 291 or n291; prints the name of the picture
The crop is enlarged and has the lines above and below the place. Look at the picture: the OCR never decides a reading.
Pages are kept in $ANAGNOSIS_OUT/pages (outside the repository)."""
import argparse, os, re, sys, urllib.request
from PIL import Image
OUT = os.path.join(os.environ.get('ANAGNOSIS_OUT', '/tmp/anagnosis_stages'), 'pages')
def page(scan, leaf):
    if not re.fullmatch(r'[A-Za-z0-9_.-]+', scan): sys.exit(f'not a scan id: {scan}')
    p = os.path.join(OUT, f'{scan}_n{leaf}.jpg')
    if not os.path.exists(p):
        os.makedirs(OUT, exist_ok=True)
        with urllib.request.urlopen(f'https://archive.org/download/{scan}/page/n{leaf}.jpg', timeout=90) as r: b = r.read()
        if not b.startswith(b'\xff\xd8'): sys.exit('the answer is not a picture (wrong scan or leaf?)')
        open(p, 'wb').write(b)
    return p
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('scan'); ap.add_argument('leaf'); ap.add_argument('--crop'); ap.add_argument('--out'); a = ap.parse_args()
    leaf = int(a.leaf.lstrip('n')); im = Image.open(page(a.scan, leaf)); W, H = im.size
    if a.crop:
        x, y, w, h = map(int, a.crop.split(',')); box = (max(0, x - 200), max(0, y - 60), min(W, x + w + 200), min(H, y + h + 60))
        if box[0] >= box[2] or box[1] >= box[3]: sys.exit(f'the crop lies outside the page ({W}×{H}): is it from the OCR of this very scan?')
        im = im.crop(box)
    k = min(1.0, 1500 / im.size[0]) if not a.crop else 1500 / im.size[0]; im = im.resize((round(im.size[0] * k), round(im.size[1] * k)))
    out = a.out or os.path.join(OUT, f'{a.scan}_n{leaf}' + ('_' + a.crop.replace(',', '_') if a.crop else '') + '.png'); im.convert('L').save(out); print(out)
if __name__ == '__main__': main()
