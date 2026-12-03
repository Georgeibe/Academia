#!/usr/bin/env python3
"""Split the OCR text of Goodwin & White's notes (archive.org firstfourbooksof0000unse, 1894 revised ed.)
into book/chapter/section chunks: writes tools/gw/raw/<book>.<chapter>.json = {section: text}."""
import re, sys, json, os
src = sys.argv[1]
L = open(src, encoding='utf-8').read().split('\n')
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'raw'); os.makedirs(out, exist_ok=True)
BOOKS = {'FIRST': 1, 'SECOND': 2, 'THIRD': 3, 'FOURTH': 4}
start = next(i for i, l in enumerate(L) if l.strip() == 'NOTES.' and i > 11000)
book = ch = 0; cur = {}; buf = []
def flush():
    if book and ch and buf:
        txt = '\n'.join(buf)
        txt = re.sub(r'\n\s*\d+\s+ANABASIS[^\n]*\n', '\n', txt)          # running heads (even pages)
        txt = re.sub(r'\n\s*ANABASIS[^\n]*\d+\s*\n', '\n', txt)          # running heads (odd pages)
        txt = re.sub(r'Page \d+\.?\s?[\]1|}]', '', txt)
        parts = re.split(r'(?:^|\n)\s*[*"\']?\s*[§$ὃἃ]\s?(\d{1,2})[.,]', '\n' + txt)
        d = {}
        if parts[0].strip(): d[1] = re.sub(r'\s+', ' ', parts[0].replace('-\n', '')).strip()
        for k in range(1, len(parts), 2):
            d[int(parts[k])] = re.sub(r'\s+', ' ', (d.get(int(parts[k]), '') + ' ' + parts[k + 1].replace('-\n', ''))).strip()
        json.dump(d, open(os.path.join(out, f'{book}.{ch}.json'), 'w'), ensure_ascii=False, indent=1)
        print(book, ch, len(d), sorted(d)[:3], '...', sorted(d)[-1:])
for l in L[start:]:
    m = re.match(r'^BOOK (FIRST|SECOND|THIRD|FOURTH)\.', l.strip())
    if m: flush(); buf = []; book = BOOKS[m.group(1)]; ch = 0; continue
    m = re.match(r'^CHAPTER\s+([IVXLl1\]]+)', l.strip())
    if m and book:
        flush(); buf = []; ch += 1; continue
    if book == 4 and ch == 8 and re.match(r'^(INDEX|VOCABULARY|LEXICON|APPENDIX)', l.strip()): break
    buf.append(l)
flush()
