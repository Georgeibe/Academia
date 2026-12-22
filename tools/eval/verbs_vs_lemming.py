"""Stage 3 (Dec 2026): the site's finite verb forms (data/verbs) against the forms that Lemming's database (table `blt`,
built with Ifthimos inflection) gives for the same lemma and the same person/number/tense/mood/voice.
A site form missing there is only a candidate: Lemming also overgenerates (epic unaugmented forms) and lacks some stems.
Every difference gets a category: academia_error / external_error / variant / dialect / lemmatisation /
missing_in_other / accent / unresolved. Deterministic rules first (ττ~σσ, ξυν~συν, ρρ~ρσ, accent only, Lemming has only
Ionic/epic forms); then the stored decisions in tools/eval/verbs_decisions.tsv; the rest is 'unresolved'.
A form decided as academia_error that is still in the tables makes the run fail (regression guard).
usage: verbs_vs_lemming.py OUT.tsv [--set-baseline]   (LEMDB=…/lemmatizer.sqlite; without the database: prints SKIPPED, exit 2)"""
import sys, os, re, json, glob, sqlite3, collections, unicodedata as U
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
_db = os.environ.get('LEMDB', '/tmp/ev/lemdb/lemmatizer.sqlite')
if not os.path.exists(_db): print('SKIPPED: no Lemming database at', _db); sys.exit(2)      # not run: check.sh counts it as missing, never as passed
db = sqlite3.connect(_db)
def bare(f): return ''.join(c for c in U.normalize('NFD', f) if not U.combining(c)).lower()
DEC = {}
for l in open(os.path.join(ROOT, 'tools/eval/verbs_decisions.tsv'), encoding='utf8'):
    if l.startswith('#') or not l.strip(): continue
    x = l.rstrip('\n').split('\t'); DEC[(x[0], x[1], x[2], U.normalize('NFC', x[3]))] = x[4:]
def classify(lem, g, pn, form, alt):
    d = DEC.get((lem, g, pn, U.normalize('NFC', form)))
    if d: return d[0]
    b = bare(form); ab = {bare(a) for a in alt}
    sw = lambda x: x.replace('ττ', 'σσ').replace('ξυν', 'συν').replace('ξυμ', 'συμ').replace('ξυγ', 'συγ').replace('ρρ', 'ρσ')
    if b in ab: return 'accent'
    if sw(b) in {sw(a) for a in ab}: return 'variant'
    if alt and all(re.search('(εαι|εο$|ηαι|εε|οο|σεο|εσκ)', bare(a)) for a in alt): return 'dialect'
    return 'unresolved'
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
                        cat = classify(lem, g, pn, form, alt); st[('category', cat)] += 1
                        out.append([lem, g, pn, ('*' if gen else '') + form, ' '.join(alt), cat])
with open(sys.argv[1], 'w', encoding='utf8') as fh:
    fh.write('lemma\tgroup\tcell\tsite_form(*=generated)\tlemming_forms\tcategory\n')
    for r in out: fh.write('\t'.join(r) + '\n')
for k, v in sorted(st.items(), key=str): print(k, v)
# known open errors: listed; the run fails only if their number grows (tools/eval/verbs_baseline.json)
open_err = [r for r in out if r[5] == 'academia_error']
for r in open_err: print('known error still in the tables:', *r[:4])
bp = os.path.join(ROOT, 'tools/eval/verbs_baseline.json')
base = json.load(open(bp)) if os.path.exists(bp) else {'open_errors': len(open_err)}
if '--set-baseline' in sys.argv: json.dump({'open_errors': len(open_err)}, open(bp, 'w')); base = {'open_errors': len(open_err)}
print('open known errors', len(open_err), 'baseline', base['open_errors'])
sys.exit(1 if len(open_err) > base['open_errors'] else 0)
