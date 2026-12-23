#!/usr/bin/env python3
"""One register of readings seen on the image of a printed page, kept in two files that never repeat each other:
  tools/stages/print_checks.tsv     single places, whatever the question was (letters, stops, dashes, signs)
  tools/stages/restored_signs_marchant.tsv   the 78 signs of Marchant's Anabasis (same columns; the digital text = Perseus)
  tools/stages/restored_signs_marchant_2_4.tsv   Marchant's signs, differing words and addenda in the smaller works of Xenophon (451 places, 2026-12-23)
  tools/stages/restored_signs.tsv   the series of 197 critical signs restored on 2026-12-22 (with the MTP reading, decision, reason)
A new place goes to print_checks.tsv; a new series may have a file of its own if it is added to FILES below.
usage: print_register.py [TEXT [SECTION]]    what has been seen (section as 57a or 57.1)
       print_register.py --check             no place in both files; every place exists; every word or sign restored in
                                             Burnet's [ ] or ⟨ ⟩ since 2026-12-22 has its page"""
import json, os, re, sys
R = os.environ.get('ANAGNOSIS_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rows = lambda p: [l.rstrip('\n').split('|') for l in open(os.path.join(R, p), encoding='utf8') if l.strip() and l[0] != '#'] if os.path.exists(os.path.join(R, p)) else []
def single(c): return dict(text=c[0], place=c[1], printed=c[2], page=c[3], who=c[4], date=c[5])
def series(c): return dict(text=c[0], place=c[1], printed=c[3], page=c[4], who='Claude (AI)', date='2026-12-22', decision=c[5])
FILES = (('tools/stages/print_checks.tsv', 6, single), ('tools/stages/restored_signs.tsv', 7, series), ('tools/stages/restored_signs_marchant.tsv', 7, series), ('tools/stages/restored_signs_marchant_2_4.tsv', 7, lambda c: dict(series(c), date='2026-12-23')))
def sec(place):
    """43d4, 43d → 43.4; 43.4 stays"""
    m = re.match(r'(\d+)([a-e])', place); return f"{m.group(1)}.{'abcde'.index(m.group(2)) + 1}" if m else '.'.join(place.split('.')[:2])
def register():
    return [dict(f(c), file=os.path.basename(p), section=sec(c[1])) for p, n, f in FILES for c in rows(p) if len(c) == n]
def core(s): return re.sub(r'[^\w’\[\]⟨⟩]', '', s)
def problems():
    err = [f'{p}: {len(c)} columns, {n} expected: {"|".join(c)[:60]}' for p, n, _ in FILES for c in rows(p) if len(c) != n]; reg = register(); T = {}
    for r in reg:
        t = r['text']
        if t not in T:
            p = os.path.join(R, 'data', t + '.json'); d = json.load(open(p, encoding='utf8')) if os.path.exists(p) else None
            T[t] = {f'{a[0]}.{s[0]}' for a in d['pages'] for s in a[1]} if d else None
        exact = re.fullmatch(r'\d+(\.\d+|[a-e]\d*)', r['place'])          # a range or a description ("speech dashes") is not one section
        if exact and T[t] is not None and r['section'] not in T[t]: err.append(f"{r['file']}: {t} {r['place']}: no such section")
        for k in ('printed', 'page', 'who', 'date'):
            if not r[k].strip(): err.append(f"{r['file']}: {t} {r['place']}: {k} is empty")
    sg = lambda r: set(re.findall(r'\[[^\]]+\]|⟨[^⟩]+⟩', r['printed']))
    a, b = [r for r in reg if r['file'] == 'print_checks.tsv'], [r for r in reg if r['file'] != 'print_checks.tsv']
    for r in b:
        for q in a:
            if (r['text'], r['section']) == (q['text'], q['section']) and {core(x) for x in sg(r)} & {core(x) for x in sg(q)}: err.append(f"{r['text']} {r['place']}: the same sign in both files")
    seen = {}
    for r in reg: seen.setdefault((r['text'], r['section']), []).append(core(r['printed'].replace(' ', '')))
    n = 0
    for c in rows('tools/text_corrections.tsv'):
        if len(c) > 7 and re.search(r'(Burnet|Marchant) prints in his text in \[ \]', c[6]):
            n += 1
            for w in set(re.findall(r'\[[^\]]+\]', c[3])) - set(re.findall(r'\[[^\]]+\]', c[2])):
                if not any(core(w.replace(' ', '')).lower() in x.lower() for x in seen.get((c[0], c[1]), [])): err.append(f'{c[0]} {c[1]}: {w} restored, but no page is recorded for it')
    return err, reg, n
if __name__ == '__main__':
    if sys.argv[1:] == ['--check']:
        e, reg, n = problems(); print('\n'.join(e)) if e else None
        print(f"page images: {len(reg)} places in one register ({', '.join(f'{sum(r['file'] == os.path.basename(p) for r in reg)} {os.path.basename(p)}' for p, _, _ in FILES)}), {n} restored passages have theirs; FAIL: {len(e)}"); sys.exit(1 if e else 0)
    t = sys.argv[1] if len(sys.argv) > 1 else None; s = sec(sys.argv[2]) if len(sys.argv) > 2 else None
    for r in register():
        if (not t or r['text'] == t) and (not s or r['section'] == s): print(f"{r['text']} {r['place']} | {r['printed'][:110]} | {r['page']} | {r['who']} {r['date']} | {r['file']}")
