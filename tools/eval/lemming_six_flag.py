"""Meaningful differences from lemming_six.py (Dec 2026): a token is kept only if neither Lemming nor Morpheus has the
site's analysis AND neither has the site's morphology under any lemma (so the site's lemma conventions — εἶπον under
λέγω, ἄριστος under ἀγαθός, μᾶλλον under μάλα — and part-of-speech conventions for particles are not flagged), and the
token has no individual decision in token_fixes.tsv (decisions keep priority).
usage: lemming_six_flag.py lem_six.tsv OUT.tsv"""
import csv, sys, re, os, collections
sys.argv, (IN, OUT) = sys.argv[:1], sys.argv[1:3]
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
src = open(os.path.join(ROOT, 'tools/eval/lemming_six.py'), encoding='utf8').read()
ns = {'re': re, 'U': __import__('unicodedata')}
exec(src[src.index('def nfc'):src.index('# ---- tokens')], ns)   # feature normalisation only
site, agdt, morph, same_morph = ns['site'], ns['agdt'], ns['morph'], ns['same_morph']
fixed = set()
for l in open(os.path.join(ROOT, 'tools/token_fixes.tsv'), encoding='utf8'):
    p = l.rstrip('\n').split('|')
    if len(p) >= 3: fixed.add((p[0], p[1], re.sub(r'#\d+$', '', p[2].split(' ')[-1])))
csv.field_size_limit(10**7)
rows = list(csv.DictReader(open(IN, encoding='utf8'), delimiter='\t', quoting=csv.QUOTE_NONE))
out = []; c = collections.Counter()
for r in rows:
    if r['a_in_lemming'] != '0' or r['a_in_morpheus'] != '0': continue
    c['no tool has the analysis'] += 1
    if (r['text'], r['sec'], r['form']) in fixed: c['individual decision'] += 1; continue
    A = site(r['a_parse'])
    if A['pos'] in ('d', 'c', 'g', 'i', 'r', ''): c['particle/adverb POS convention'] += 1; continue
    cands = [agdt(x.split(' ')[-1]) for x in r['lemming'].split(' ; ') if x] + \
            [f for x in r['morpheus'].split(' ; ') if ': ' in x for f in morph(x.split(': ', 1)[1])]
    if any(same_morph(A, x) and same_morph(x, A) for x in cands): c['lemma convention (morphology agrees)'] += 1; continue
    out.append(r)
c['flagged'] = len(out)
with open(OUT, 'w', encoding='utf8') as f:
    f.write('text\tsec\ti\tform\tsite_lemma\tsite_parse\tglaux\tlemming\tmorpheus\tctx\n')
    for r in out: f.write('\t'.join([r['text'], r['sec'], r['i'], r['form'], r['a_lem'], r['a_parse'], f"{r['g_lem']} {r['g_tag']}", r['lemming'][:200], r['morpheus'][:200], r['ctx']]) + '\n')
for k, v in c.items(): print(k, v)
