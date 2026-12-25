#!/usr/bin/env python3
"""Corrections of a translation, each in all its places at once: data/TEXT.json, the source file of that translation (tools/rus*_*.json, kat_*.json, eng_*.json)
where there is one, and the log tools/tr_typos.tsv.
usage: tr_fix.py LIST.tsv [--dry]
LIST: text|lang|section <TAB> old words <TAB> new words <TAB> reason. The old words must stand exactly once in the section, otherwise nothing at all is written.
A historical translation (tr_read.py HISTORICAL) is corrected as a fault of the digital copy (reason "print:", edition and page seen) or under EDITORIAL §17
(reason "EDITORIAL §17:"). A §17 correction is refused unless tr_editions.tsv has its line (the first edition with its year, the reading quoted, page and scan leaf;
the reading the site is to show; one of the five classes; the decision; the ground; the owner's decision) and tr_notes.tsv a note under the section in English,
Russian and Georgian (editorial(), tested in test_fixes.py F26).
Afterwards: tr_check.py --update, tr_moves.py REF, and the corrected sections read again (tr_read.py record)."""
import glob, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import tr_read as R
def keys(sec): p, _, n = sec.rpartition('.'); return [sec] + ([p + 'abcde'[int(n) - 1]] if n in tuple('12345') else [])
def dump(path, d, like): open(path, 'w', encoding='utf8').write(json.dumps(d, ensure_ascii=False, **({'indent': len(m[1])} if (m := re.match(r'\{\n( +)', like)) else {} if '": ' in like[:4000] else {'separators': (',', ':')})) + ('\n' if like.endswith('\n') else ''))
def widen(T, whole, old, new):
    """the log names words that stand once in the whole translation (tr_moves.py finds them by that): as many neighbouring words as this needs"""
    i = whole.index(old); j = i + len(old); once = lambda w: sum(str(x).count(w) for x in T.values()) == 1
    while not once(whole[i:j]) and (i, j) != (0, len(whole)): i = max(0, whole.rfind(' ', 0, max(0, i - 1)) + 1); j = len(whole) if (q := whole.find(' ', j + 1)) < 0 else q
    a = whole[i:j].strip(); return a, a.replace(old, new)
CLASSES = ('digital transcription', 'misprint of the printed edition', 'error of the translator', 'variant between editions', 'editorial correction of Anagnosis')
def editorial(t, lang, sec, old, new, root):
    """what is missing for a correction under EDITORIAL §17 of section sec (letter form, 136e) of translation lang of text t: [] when nothing"""
    E = [l.rstrip('\n').split('|') for l in open(os.path.join(root, 'tools', 'tr_editions.tsv'), encoding='utf8') if l.strip() and l[0] != '#'] if os.path.exists(os.path.join(root, 'tools', 'tr_editions.tsv')) else []
    row = next((r for r in E if len(r) == 11 and r[0] == t and r[1] == lang and r[2].split()[0] == sec), None)
    if not row: return [f'a line "{t}|{lang}|{sec}|…" in tools/tr_editions.tsv']
    miss = []; first, shows, cls, dec, ground = row[4], row[7], row[8], row[9], row[10]
    q = re.findall(r'"([^"]+)"', first)
    if not any(x in old or x in new for x in q): miss.append('the first edition\'s reading, quoted, as it stands in the old or the new words')
    if not re.search(r'\b1[5-9]\d\d\b', first): miss.append('the year of the first edition')
    if not re.search(r'\bp\. ?\d+', first): miss.append('the page of the first edition')
    if not re.search(r'\S+ n\d+', first): miss.append('the scan and leaf of the page that was read')
    if not (shows.split(' (')[0].strip().strip('"') and shows.split(' (')[0].strip().strip('"') in new): miss.append('the reading the site is to show (column "site shows") as it stands in the new words')
    if not any(c in cls for c in CLASSES): miss.append('one of the five classes of EDITORIAL §17.3')
    if not dec.strip(): miss.append('the decision')
    if len(ground.strip()) < 20: miss.append('the ground')
    if 'owner' not in dec + ground: miss.append('the owner\'s decision')
    N = [l.rstrip('\n').split('|') for l in open(os.path.join(root, 'tools', 'tr_notes.tsv'), encoding='utf8') if l.strip() and l[0] != '#'] if os.path.exists(os.path.join(root, 'tools', 'tr_notes.tsv')) else []
    note = next((n for n in N if len(n) >= 6 and n[0] == t and n[1] == sec and lang in n[2].split(',')), None)
    if not note: miss.append(f'a note to the reader "{t}|{sec}|{lang}|…" in tools/tr_notes.tsv')
    else: miss += [f'the note in {L}' for L, x in zip(('English', 'Russian', 'Georgian'), note[3:6]) if len(x.strip()) < 20]
    return miss
def main(lst, dry):
    rows = [l.rstrip('\n').split('\t') for l in open(lst, encoding='utf8') if l.strip() and l[0] != '#']; root = R.s.ROOT; F = {}; err = []; log = []; no = set()
    def load(p):
        if p not in F: raw = open(p, encoding='utf8').read(); F[p] = [json.loads(raw), raw, False]
        return F[p]
    for r in rows:
        if len(r) != 4 or not r[3].strip() or not r[1] or r[1] == r[2]: err.append(f'{r[0]}: four columns, two different texts and a reason'); continue
        t, lang, sec = r[0].split('|'); old, new, why = r[1:]
        if lang in R.HISTORICAL[R.family(t)] and not why.startswith(('print:', 'EDITORIAL §17:')): err.append(f'{r[0]}: a historical translation: reason "print: edition, page" (fault of the digital copy) or "EDITORIAL §17: first edition, page, class, ground"'); continue
        f = load(os.path.join(root, 'data', t + '.json')); T = f[0]['tr'].get(lang, {}); k = next((k for k in keys(sec) if isinstance(T.get(k), str)), None)
        if not k or T[k].count(old) != 1: err.append(f'{r[0]}: {old!r} stands {T[k].count(old) if k else 0} times'); continue
        if why.startswith('EDITORIAL §17:') and (m := editorial(t, lang, k, old, new, root)): err.append(f'{r[0]}: EDITORIAL §17: missing ' + '; '.join(m)); continue
        whole = T[k]; a, b = widen(T, whole, old, new); T[k] = whole.replace(old, new); f[2] = True; log.append('\t'.join((t, lang, k, a, b, why))); hit = 0
        base = re.sub(r'-(\d+)$', r'\1', t); pre = {'en': 'eng', 'ka': 'kat'}.get(lang, 'rus2' if lang == 'ru2' else 'rus')
        for p in glob.glob(os.path.join(root, 'tools', f'{pre}*_{base}.json')) + glob.glob(os.path.join(root, 'tools', f'{pre}_{base}.json')):
            if lang == 'ru' and 'rus2' in os.path.basename(p): continue
            g = load(p); kk = next((x for x in keys(sec) if isinstance(g[0], dict) and isinstance(g[0].get(x), str)), None)
            if isinstance(g[0], dict) and not (kk and g[0][kk].strip() == whole.strip()):       # cut elsewhere: the place whose words stand once in the whole file
                c = [x for x, v in g[0].items() if isinstance(v, str) and a in v]
                if len(c) == 1 and g[0][c[0]].count(a) == 1: g[0][c[0]] = g[0][c[0]].replace(a, b); g[2] = True; hit = 1; break
                continue
            if kk and g[0][kk].strip() == whole.strip(): g[0][kk] = g[0][kk].replace(old, new); g[2] = True; hit = 1; break
        if not hit: no.add(f'{t} {lang}')
    if err: sys.exit(f'nothing written: {len(err)}: ' + '; '.join(err[:8]))
    if not dry:
        for p, (d, raw, ch) in F.items():
            if ch: dump(p, d, raw)
        open(os.path.join(root, 'tools/tr_typos.tsv'), 'a', encoding='utf8').write('\n'.join(log) + '\n')
    print(f'{len(log)} corrections{" (dry run)" if dry else ""}; files: {sum(x[2] for x in F.values())}' + (f'; no source file with the same text (data only): {", ".join(sorted(no))}' if no else ''))
if __name__ == '__main__': a = [x for x in sys.argv[1:] if x != '--dry']; main(a[0], '--dry' in sys.argv) if len(a) == 1 else sys.exit(__doc__)
