#!/usr/bin/env python3
"""Split the OCR text of Boise's notes (archive.org xenophonsanab00xeno, 1860) for Books V-VII
into tools/boise/raw/<book>.<chapter>.json = {section: text}."""
import re, sys, json, os
L = open(sys.argv[1], encoding='utf-8').read().split('\n')
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'raw'); os.makedirs(out, exist_ok=True)
BOOKS = {'FIFTH': 5, 'SIXTH': 6, 'SEVENTH': 7}
start = next(i for i, l in enumerate(L) if l.strip().startswith('BOOK FIFTH') and i > 30000)
book = ch = 0; buf = []
def flush():
    if book and ch and buf:
        txt = '\n'.join(buf)
        txt = re.sub(r'\n\s*BOOK [VIl1]+[.,]? ?[CO]HAP[^\n]*\n', '\n', txt)
        txt = re.sub(r'\n\s*\d+\s*\|?\s*NOTES\.\s*\n', '\n', txt)
        parts = re.split(r'(?:^|\n|\s)[*"\']?\s*[§$ὃἃδ8]\s?(\d{1,2})[.,]\s', '\n' + txt)
        d = {}
        if parts[0].strip(): d[0] = re.sub(r'\s+', ' ', parts[0].replace('-\n', '')).strip()
        for k in range(1, len(parts), 2):
            d[int(parts[k])] = re.sub(r'\s+', ' ', (d.get(int(parts[k]), '') + ' ' + parts[k + 1].replace('-\n', ''))).strip()
        json.dump(d, open(os.path.join(out, f'{book}.{ch}.json'), 'w'), ensure_ascii=False, indent=1)
        print(book, ch, len(d), sorted(d))
for l in L[start:]:
    s = l.strip()
    m = re.match(r'^BOOK (FIFTH|SIXTH|SEVENTH)\.', s)
    if m:
        flush(); buf = []; book = BOOKS[m.group(1)]; ch = 0
        if book == 7: ch = 1   # Book VII chapter I heading is missing in the OCR
        continue
    if re.match(r'^CHAP[.,]?\s+[IVXLlΤΥΠi1]+[.,]?\s*$', s) and book:
        flush(); buf = []; ch += 1; continue
    if s.startswith('THE ἘΝ') or s.startswith('Latin Classical'): break
    buf.append(l)
flush()
