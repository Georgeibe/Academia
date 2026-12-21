"""Strict comparison of the site's cards with Lemming and Morpheus for the six dialogues (Dec 2026; input: lemming_six.py).
A token is confirmed only if a candidate of Lemming or Morpheus has
  - the same lemma, or a lemma paired with the site's in CONV below (explicit, documented conventions: suppletive and
    degree lemmas, -περ/-ί forms, crasis), and
  - the same part of speech (pronoun/adjective/numeral count as one class; Morpheus does not tell noun from adjective),
  - the same degree (comparative/superlative; a degree lemma of CONV implies its degree), and
  - every morphological feature the site states, with no feature missing on either side (a missing feature is not a
    confirmation; middle/passive matches middle or passive; common gender matches m/f; pronouns without gender ignore it).
Particles/conjunctions/adverbs that differ only in that label (same lemma) are counted apart ('label').
Tokens with an individual decision in token_fixes.tsv (tools/token_select.py: #n and previous word) keep the decision;
they are counted, not flagged. Tokens with no GLAUx analysis are checked the same way and counted apart.
usage: lemming_six_flag.py lem_six.tsv OUT.tsv [PREVIOUS_REVIEW.tsv]   (previous verdicts are carried over by token)"""
import csv, sys, re, os, json, collections, unicodedata as U
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from token_select import token_hits
ARGS = sys.argv[1:]; sys.argv = sys.argv[:1]
src = open(os.path.join(ROOT, 'tools/eval/lemming_six.py'), encoding='utf8').read()
ns = {'re': re, 'U': U}
exec(src[src.index('def nfc'):src.index('# ---- tokens')], ns)
site, agdt, morph, lemkey, MORPHK = ns['site'], ns['agdt'], ns['morph'], ns['lemkey'], ns['MORPHK']
TEXTS = os.environ['LEMSIX_TEXTS'].split(',') if os.environ.get('LEMSIX_TEXTS') else ['laches', 'charmides', 'ion', 'protagoras', 'meno', 'gorgias', 'phaedrus', 'psymposium']   # other texts: stage A06 of tools/stages.py

# explicit lemma conventions: site lemma -> {tool lemma: implied degree or ''}
CONV = {'λέγω': {'εἶπον': '', 'ἐρῶ': '', 'εἴρω': '', 'ἐρέω': '', 'εἴρω2': '', 'ἐνέπω': ''},
        'ἀγαθός': {'βέλτιστος': 's', 'βελτίων': 'c', 'ἀμείνων': 'c', 'ἄριστος': 's', 'λῴων': 'c', 'λῷστος': 's', 'κρείσσων': 'c', 'κράτιστος': 's'},
        'κακός': {'χείρων': 'c', 'χείριστος': 's', 'κακίων': 'c', 'κάκιστος': 's', 'ἥσσων': 'c', 'ἥκιστος': 's'},
        'μάλα': {'μᾶλλον': 'c', 'μάλιστα': 's'}, 'ἐλαχύς': {'ἐλάσσων': 'c', 'ἐλάττων': 'c', 'ἐλάχιστος': 's'},
        'κρατύς': {'κράτιστος': 's', 'κρείσσων': 'c'}, 'ἦκα': {'ἥκιστος': 's', 'ἥσσων': 'c'},
        'πολύς': {'πλείων': 'c', 'πλεῖστος': 's'}, 'μέγας': {'μείζων': 'c', 'μέγιστος': 's'}, 'μικρός': {'μικρότερος': 'c'},
        'ὀλίγος': {'ἐλάσσων': 'c', 'ὀλείζων': 'c'}, 'πέρα': {'περαίτερος': 'c'}, 'ῥᾴδιος': {'ῥᾴων': 'c', 'ῥᾷστος': 's'},
        'ταχύς': {'θάσσων': 'c', 'τάχιστος': 's'}, 'καλός': {'καλλίων': 'c', 'κάλλιστος': 's'}, 'αἰσχρός': {'αἰσχίων': 'c', 'αἴσχιστος': 's'},
        'ἐχθρός': {'ἐχθίων': 'c', 'ἔχθιστος': 's'}, 'ἡδύς': {'ἡδίων': 'c', 'ἥδιστος': 's'},
        'σκοπέω': {'σκέπτομαι': ''}, 'πρίαμαι': {'ὠνέομαι': ''}, 'ἐπιλανθάνω': {'ἐπιλανθάνομαι': '', 'ἐπιλήθω': ''},
        'ὁράω': {'εἶδον': '', 'ὄπτομαι': ''}, 'ἔρχομαι': {'εἶμι': '', 'ἦλθον': ''}, 'φέρω': {'οἴσω': '', 'ἤνεγκα': ''},
        'αἱρέω': {'εἷλον': ''}, 'ἐσθίω': {'ἔδω': '', 'φαγεῖν': ''}, 'τρέχω': {'δραμεῖν': ''},
        'οὐδέ': {'οὐ': ''}, 'οὔτε': {'οὐ': ''}, 'μηδέ': {'μή': ''}, 'μήτε': {'μή': ''},
        'ὅς': {'ὅσπερ': ''}, 'ὅστις': {'ὅτιπερ': ''}, 'οἷος': {'οἷόσπερ': ''}, 'ἐπειδή': {'ἐπειδήπερ': ''},
        'σεαυτοῦ': {'σαυτοῦ': ''}, 'νυνδή': {'νυνδί': ''}, 'οὕτως': {'οὑτωσί': ''}, 'ὁστισοῦν': {'ὁτιοῦν': '', 'ὅστις': ''},
        'ἄν': {'κἄν': ''}, 'ἐάν': {'κἄν': '', 'ἄν': ''}, 'πόρρωθεν': {'πρόσωθεν': ''}, 'πλησίον': {'πλησίος': ''},
        'ἁμῇ': {'ἁμός': ''}, 'ἕ': {'οὗ': '', 'οἷ': ''}, 'συμμείγνυμι': {'συμμίγνυμι': ''}, 'κάθημαι': {'καθίημι': ''},
        'παρακάθημαι': {'παρακαθίημι': ''}, 'διάμετρος': {'διάμετρον': ''}}
CONVK = {lemkey(a): {lemkey(b): d for b, d in m.items()} for a, m in CONV.items()}
GENDERLESS = {lemkey(x) for x in ('ἐγώ', 'σύ', 'ἡμεῖς', 'ὑμεῖς', 'σφεῖς', 'τίς', 'τις', 'ἕ')}
NOMINAL = {'n', 'a', 'p', 'm', 'l'}
PRONOMINAL = {'p', 'a', 'm', 'l'}   # Lemming tags the article as a pronoun (p)

def degree(parse): return 'c' if 'comparative' in parse else 's' if 'superlative' in parse else ''
def mpos(s):
    if 'indeclform' in s and not re.search(r'\b(nom|gen|dat|acc|voc)\b', s):   # Morpheus also writes indeclform on pronoun stems
        return next((c for w, c in (('conj', 'c'), ('particle', 'g'), ('interrog', 'g'), ('adverb', 'd'), ('prep', 'r'), ('exclam', 'i'), ('numeral', 'm')) if w in s), 'x')
    if re.search(r'\b(ind|subj|opt|imperat|inf|part)\b', s): return 'v'
    return 'N'
def cands(r):
    out = []
    for x in r['lemming'].split(' ; '):
        if not x.strip(): continue
        l, t = x.rsplit(' ', 1); t = t.ljust(9, '-'); f = agdt(t)
        out.append(('L', l, f.pop('pos'), t[8] if t[8] in 'cs' else '', f))
    for x in r['morpheus'].split(' ; '):
        if ': ' not in x: continue
        l, s = x.split(': ', 1); p = mpos(s); dg = 'c' if ' comp' in s else 's' if 'superl' in s else ''
        for f in morph(s): out.append(('M', l, p, dg, f))
    return out
def lemma_rel(al, cl):
    cl = re.sub(r'\d+$', '', cl)
    if cl == al: return 'same', None
    if cl in CONVK.get(al, {}): return 'conv', CONVK[al][cl]
    return 'other', None
def pos_rel(ap, cp):
    if cp == 'N': return 'same' if ap in NOMINAL else 'diff'
    if ap == cp or {ap, cp} <= PRONOMINAL: return 'same'
    if {ap, cp} <= {'d', 'c', 'g'}: return 'label'
    return 'diff'
P_NOPER = False
def feats_ok(A, C, gl):
    for k in MORPHK:
        a, c = A.get(k), C.get(k)
        if k == 'gen' and gl: continue
        if k == 'per' and P_NOPER and not a: continue   # the site does not state person for pronouns (ἐγώ = 1st person by lemma)
        if not a and not c: continue
        if not a or not c: return False
        if k == 'voice' and 'mp' in (a, c) and {a, c} <= {'mid', 'pass', 'mp'}: continue
        if k == 'gen' and 'c' in (a, c) and {a, c} <= {'m', 'f', 'c'}: continue
        if a != c: return False
    return True

def verdict(r):
    A = site(r['a_parse']); ap = A.pop('pos'); ad = degree(r['a_parse']); al = lemkey(r['a_lem']); gl = al in GENDERLESS
    C = cands(r)
    if not C: return 'unknown', ''
    RANK = {'morph': 0, 'degree': 1, 'pos': 2, 'lemma': 3}; best = 'lemma'   # keep the closest candidate's reason
    global P_NOPER; P_NOPER = ap == 'p'
    for src, l, p, d, f in C:
        lr, imp = lemma_rel(al, lemkey(l)); pr = pos_rel(ap, p); dg = imp if imp else d
        if lr == 'other' and ap == 'd' and p == 'd' and lemkey(l).endswith('ωσ'): lr = 'conv'   # adverb in -ως under its adjective
        fo = feats_ok(A, f, gl)
        if lr != 'other' and pr in ('same', 'label') and dg == ad and fo:
            return ('agree' if pr == 'same' else 'label'), src
        if lr != 'other':
            why = 'pos' if pr == 'diff' else 'degree' if dg != ad else 'morph'
            if RANK[why] < RANK[best]: best = why
    return best, ''

def main(IN, OUT, PREV=None):
    csv.field_size_limit(10**8)
    rows = list(csv.DictReader(open(IN, encoding='utf8'), delimiter='\t', quoting=csv.QUOTE_NONE))
    dec = set()
    data = {t: json.load(open(os.path.join(ROOT, 'data', t + '.json'), encoding='utf8')) for t in TEXTS}
    for l in open(os.path.join(ROOT, 'tools/token_fixes.tsv'), encoding='utf8'):
        p = l.rstrip('\n').split('|')
        if len(p) >= 3 and p[0] in data:
            for i in token_hits(data[p[0]], p[1], p[2]): dec.add((p[0], i + 1))
    prev = {}
    if PREV and os.path.exists(PREV):
        for r in csv.DictReader(open(PREV, encoding='utf8'), delimiter='\t', quoting=csv.QUOTE_NONE):
            if r.get('verdict'): prev[(r['text'], r['sec'], r['form'], r.get('site_lemma', ''), r.get('site_parse', ''))] = r['verdict']
    c = collections.Counter(); out = []
    for r in rows:
        v, src = verdict(r); key = 'no GLAUx ' if r['no_glaux'] == '1' else ''
        c[key + v] += 1
        if v in ('agree', 'label', 'unknown'): continue
        if (r['text'], int(r['i'])) in dec: c['individual decision (kept): ' + v] += 1; continue
        out.append((v, r))
    with open(OUT, 'w', encoding='utf8') as f:
        f.write('text\tsec\ti\tform\tsite_lemma\tsite_parse\tglaux\tno_glaux\twhy\tlemming\tmorpheus\tctx\tverdict\n')
        for v, r in out:
            k = (r['text'], r['sec'], r['form'], r['a_lem'], r['a_parse']); pv = prev.get(k, '')
            c['carried-over verdict' if pv else 'new, to review'] += 1
            f.write('\t'.join([r['text'], r['sec'], r['i'], r['form'], r['a_lem'], r['a_parse'], f"{r['g_lem']} {r['g_tag']}".strip(),
                               r['no_glaux'], v, r['lemming'], r['morpheus'], r['ctx'], pv]) + '\n')
    cov = collections.Counter(); ng = collections.Counter()
    for r in rows: cov[r['text']] += 1; ng[r['text']] += r['no_glaux'] == '1'
    with open(os.environ.get('LEMSIX_COVERAGE') or os.path.join(ROOT, 'tools/eval/lemming_six_coverage.tsv'), 'w', encoding='utf8') as f:
        f.write('text\ttokens_compared\tno_glaux\n')
        for t in TEXTS: f.write(f'{t}\t{cov[t]}\t{ng[t]}\n')
    print('tokens', len(rows), 'with an individual decision', len(dec))
    for k in sorted(c): print(f'{k}\t{c[k]}')

if __name__ == '__main__':
    main(*ARGS[:3])
