"""Stage 3 (Dec 2026): the site's finite verb forms (data/verbs) against the forms that Lemming's database (table `blt`,
built with Ifthimos inflection) gives for the same lemma and the same person/number/tense/mood/voice.
A site form missing there is only a candidate: Lemming also overgenerates (epic unaugmented forms) and lacks some stems.
usage: verbs_vs_lemming.py OUT.tsv   (LEMDB=…/lemmatizer.sqlite)"""
import sys, os, re, json, glob, sqlite3, collections, unicodedata as U
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
db = sqlite3.connect(os.environ.get('LEMDB', '/tmp/ev/lemdb/lemmatizer.sqlite'))
def norm(f): return U.normalize('NFC', U.normalize('NFD', f).replace('̀', '́')).rstrip('ν') if f else f
PN = ['1s', '2s', '3s', '1p', '2p', '3p']
st = collections.Counter(); out = []
for p in sorted(glob.glob(os.path.join(ROOT, 'data/verbs/*.json'))):
    for lem, V in json.load(open(p, encoding='utf8')).items():
        rows = db.execute('select pos, form from blt where lemma=? and pos like "v%"', (lem,)).fetchall()
        if not rows: st['lemma not in Lemming'] += 1; continue
        have = collections.defaultdict(set)
        for pos, f in rows:
            if pos[4] in 'iosm': have[(pos[1] + pos[2], pos[3], pos[4], pos[5])].add(norm(f))
        for g, cells in V.items():
            if len(g) != 3 or g[1] not in 'iosm': continue
            t, m, v = g
            vs = {'a': 'a', 'm': 'me', 'p': 'pe'}[v] if t in 'pirl' else v
            for k, c in enumerate(cells.split('|')):
                for form in c.split('/'):
                    gen = form.startswith('*'); form = form.lstrip('*')
                    if not form: continue
                    pn = PN[k] if m != 'm' else ['', '2s', '3s', '', '2p', '3p'][k]
                    if not pn: continue
                    key = (pn[0] + pn[1], t, m)
                    ok = any(norm(form) in have.get((key[0], t, m, vv), ()) for vv in vs)
                    known = any((key[0], t, m, vv) in have for vv in vs)
                    st[('generated' if gen else 'attested', 'ok' if ok else 'cell absent in Lemming' if not known else 'DIFFERENT')] += 1
                    if known and not ok:
                        alt = sorted({f for vv in vs for f in have.get((key[0], t, m, vv), ())})[:6]
                        out.append([lem, g, pn, ('*' if gen else '') + form, ' '.join(alt)])
with open(sys.argv[1], 'w', encoding='utf8') as fh:
    fh.write('lemma\tgroup\tcell\tsite_form(*=generated)\tlemming_forms\n')
    for r in out: fh.write('\t'.join(r) + '\n')
for k, v in sorted(st.items(), key=str): print(k, v)
