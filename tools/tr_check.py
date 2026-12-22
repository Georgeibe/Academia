"""Translations: completeness and preserved text sequence (Dec 2026).
1. every section of the Greek text has a non-empty translation in every language the text has (gaps listed in
   tools/tr_gaps_allowed.tsv are allowed: text, lang, section, reason);
2. no translation key outside the Greek sections;
3. sequence: the translation, read in the order of the Greek sections, is the same text as recorded in
   tools/tr_sequence.tsv (word count and SHA-1 of the whitespace-normalised text). Moving a section boundary keeps it;
   losing, duplicating, reordering or changing words breaks it. After a deliberate text change (a logged typo fix, a new
   translation) run `tr_check.py --update` and commit the new fingerprint with the change;
4. no rubbish of the import: notes of Wikisource about misprints, markup, a passage of 25 words or more taken in twice
   (Plt. 276e had 82 words of 275e–276a a second time).
usage: tr_check.py [--update]"""
import json, os, sys, glob, hashlib, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEQ = os.path.join(ROOT, 'tools', 'tr_sequence.tsv'); GAPS = os.path.join(ROOT, 'tools', 'tr_gaps_allowed.tsv')

def sections(d, T):
    """the translation keys in the order of the text: Stephanus keys if the translation is keyed that way, else the
    translation's own order"""
    ks = []
    for pg in d['pages']:
        for sc in pg[1]:
            for k in (f"{pg[0]}{'abcde'[sc[0] - 1]}" if isinstance(sc[0], int) and 1 <= sc[0] <= 5 else None, f'{pg[0]}.{sc[0]}', str(pg[0])):
                if k and k in T and k not in ks: ks.append(k); break
    return ks

def fingerprint(order, T):
    txt = ' '.join(' '.join(str(T.get(k, '')) for k in order).split())
    return (str(len(txt.split())), hashlib.sha1(txt.encode('utf8')).hexdigest()[:16])

RUBBISH = re.compile(r'справлена опечатка|[Оо]печатка, правильно|\([ОO][12]\)|</?[a-z]+[ >]|\{\{|\}\}|\[\[|&[a-z]+;|@@')
# the Greek itself repeats the passage: Lysias' speech read again (Phdr. 262e, 263e = 230e); the borders of the empire (Cyr. 8.8.1 = 8.6.21)
REPEATED = {'phaedrus', 'cyropaedia-8'}
def rubbish(order, T, n=25, rep=False):
    bad = [f'{k}: «{m[0]}»' for k in order for m in [RUBBISH.search(str(T.get(k, '')))] if m]; seen = {}; W = [(w, k) for k in order for w in str(T.get(k, '')).split()]
    for i in range(len(W) - n + 1):
        g = ' '.join(w for w, _ in W[i:i + n]); j = seen.setdefault(g, i)
        if i - j >= n and not rep: bad.append(f'{W[i][1]}: {n} words stand already in {W[j][1]}: «{g[:60]}…»'); break
    return bad

def selftest():
    """the fingerprint must survive a boundary move and catch a lost word, a duplicated word and swapped sections"""
    T = {'1a': 'Сокр. Первая речь. Ипп. Ответ.', '1b': 'Сокр. Вторая речь, длинная.', '1c': 'Ипп. Третья.'}
    o = list(T); base = fingerprint(o, T)
    moved = dict(T, **{'1a': 'Сокр. Первая речь.', '1b': 'Ипп. Ответ. Сокр. Вторая речь, длинная.'})
    lost = dict(T, **{'1b': 'Сокр. Вторая речь.'}); dup = dict(T, **{'1c': 'Ипп. Третья. Третья.'})
    swapped = dict(T, **{'1a': T['1b'], '1b': T['1a']})
    ok = fingerprint(o, moved) == base and all(fingerprint(o, x) != base for x in (lost, dup, swapped))
    long = ' '.join(f'слово{i}' for i in range(30)); ok = ok and not rubbish(o, T) and rubbish(o, dict(T, **{'1b': 'Да. Исправлена опечатка: ты (О1) мы'})) and rubbish(o, {'1a': long, '1b': 'Так.', '1c': 'И ' + long}) and not rubbish(['1a'], {'1a': long})
    print('tr_check self-test:', 'pass' if ok else 'FAIL'); return ok

def main():
    if not selftest(): sys.exit(1)
    update = '--update' in sys.argv
    allowed = set()
    if os.path.exists(GAPS):
        for l in open(GAPS, encoding='utf8').read().splitlines()[1:]:
            if l.strip(): allowed.add(tuple(l.split('\t')[:3]))
    old = {}
    if os.path.exists(SEQ):
        for l in open(SEQ, encoding='utf8').read().splitlines()[1:]:
            t, lg, n, h = l.split('\t'); old[(t, lg)] = (n, h)
    new, fail, gaps = {}, [], 0
    for f in sorted(glob.glob(os.path.join(ROOT, 'data', '*.json'))):
        try: d = json.load(open(f, encoding='utf8'))
        except Exception: continue
        if not isinstance(d, dict) or 'tr' not in d or 'pages' not in d: continue
        t = os.path.basename(f)[:-5]
        steph = all(isinstance(sc[0], int) and 1 <= sc[0] <= 5 for pg in d['pages'] for sc in pg[1]) and \
            any(T for T in d['tr'].values()) and all(re.fullmatch(r'\d+[a-e]', k) for T in d['tr'].values() for k in T)
        greek = [f"{pg[0]}{'abcde'[sc[0] - 1]}" for pg in d['pages'] for sc in pg[1]] if steph else None
        for lg, T in sorted(d['tr'].items()):
            if not T: continue
            if steph:
                for k in greek:
                    if not str(T.get(k, '')).strip() and (t, lg, k) not in allowed:
                        fail.append(f'{t} {lg} {k}: no translation'); gaps += 1
                extra = [k for k in T if k not in greek]
                if extra: fail.append(f'{t} {lg}: keys outside the Greek sections {extra[:5]}')
                order = greek
            else:
                order = sections(d, T) or list(T)
            new[(t, lg)] = fingerprint(order, T)
            fail += [f'{t} {lg} {x}' for x in rubbish(order, T, rep=t in REPEATED)]
            if not update and (t, lg) in old and old[(t, lg)] != new[(t, lg)]:
                fail.append(f'{t} {lg}: text sequence changed (words {old[(t, lg)][0]} → {new[(t, lg)][0]}); '
                            'if the change is deliberate run tools/tr_check.py --update')
            if not update and (t, lg) not in old: fail.append(f'{t} {lg}: no recorded fingerprint (run --update)')
    if update:
        with open(SEQ, 'w', encoding='utf8') as w:
            w.write('text\tlang\twords\tsha1\n')
            for (t, lg), (n, h) in sorted(new.items()): w.write(f'{t}\t{lg}\t{n}\t{h}\n')
        print('tr_sequence.tsv updated:', len(new), 'translations')
    for x in fail[:40]: print('FAIL', x)
    print(f'translations: {len(new)} checked; FAIL: {len(fail)}')
    sys.exit(1 if fail else 0)

if __name__ == '__main__':
    main()
