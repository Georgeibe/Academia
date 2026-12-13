#!/usr/bin/env python3
"""Cross-check the word cards of a text with Morpheus (Perseus morphological analyser, github.com/perseids-tools/morpheus).

For every token: is its lemma among Morpheus's lemmas for that form, and is its parse (case, number, gender; tense,
mood, voice, person) among Morpheus's analyses? Writes the tokens where they disagree, with Morpheus's analyses,
to a TSV for review (corrections then go to tools/token_fixes.tsv or tools/lemma_fixes.tsv).
Forms Morpheus does not know are listed separately.

usage: morph_check.py data/TEXT.json OUT.tsv   (MORPHEUS=/path/to/morpheus built from source)
"""
import json, os, re, subprocess, sys, unicodedata as U, collections

MORPH = os.environ.get('MORPHEUS', '/home/claude/morpheus')
SRC, OUT = sys.argv[1], sys.argv[2]
d = json.load(open(SRC, encoding='utf8'))

BETA = {'α': 'a', 'β': 'b', 'γ': 'g', 'δ': 'd', 'ε': 'e', 'ζ': 'z', 'η': 'h', 'θ': 'q', 'ι': 'i', 'κ': 'k', 'λ': 'l', 'μ': 'm',
        'ν': 'n', 'ξ': 'c', 'ο': 'o', 'π': 'p', 'ρ': 'r', 'σ': 's', 'ς': 's', 'τ': 't', 'υ': 'u', 'φ': 'f', 'χ': 'x', 'ψ': 'y', 'ω': 'w'}
MARK = {'̓': ')', '̔': '(', '́': '/', '̀': '/', '͂': '=', 'ͅ': '|', '̈': '+'}
UNB = {v: k for k, v in BETA.items() if k != 'ς'}


def beta(w):
    out = []
    for c in U.normalize('NFD', w.lower()):
        if c in BETA: out.append(BETA[c])
        elif c in MARK: out.append(MARK[c])
    s = ''.join(out)
    # Beta Code puts breathing and accent after the vowel; for a capital (dropped) the same
    return s


def plain(w): return ''.join(c for c in U.normalize('NFD', w.lower()) if not U.combining(c)).replace('ς', 'σ')


def unbeta_plain(b): return ''.join(UNB.get(c, '') for c in re.sub(r'\d', '', b.lower()))


forms = sorted({w[0] for w in d['W'] if any(c.isalpha() for c in w[0])})
inp = '\n'.join(beta(f.replace('’', '').replace('᾽', '')) for f in forms) + '\n'
r = subprocess.run([os.path.join(MORPH, 'bin/cruncher'), '-d'], input=inp, capture_output=True, text=True,
                   env={**os.environ, 'MORPHLIB': os.path.join(MORPH, 'stemlib')})
A = collections.defaultdict(list)   # beta form -> [(lemma plain, feature string)]
cur = lem = None
for ln in r.stdout.split('\n'):
    if ln.startswith(':raw '): cur = ln[5:].strip(); continue
    if ln.startswith(':lem '): lem = unbeta_plain(ln[5:].strip().split(',')[0]); continue
    if ln.startswith(':end ') and cur:
        A[cur].append((lem, ln[5:]))

CASE = {'nominative': 'nom', 'genitive': 'gen', 'dative': 'dat', 'accusative': 'acc', 'vocative': 'voc'}
NUM = {'singular': 'sg', 'plural': 'pl', 'dual': 'dual'}
GEN = {'masculine': 'masc', 'feminine': 'fem', 'neuter': 'neut'}
TNS = {'present': 'pres', 'imperfect': 'imperf', 'future': 'fut', 'aorist': 'aor', 'perfect': 'perf', 'pluperfect': 'plupf', 'future perfect': 'futperf'}
MOOD = {'indicative': 'ind', 'subjunctive': 'subj', 'optative': 'opt', 'imperative': 'imperat', 'infinitive': 'inf', 'participle': 'part'}


def feats(p):
    """the parse's features as Morpheus writes them"""
    p = p.split(' · ')[-1]
    f = set()
    for k, v in {**CASE, **NUM, **GEN, **MOOD}.items():
        if re.search(r'\b' + k + r'\b', p): f.add(v)
    for k, v in sorted(TNS.items(), key=lambda x: -len(x[0])):
        if re.search(r'\b' + k + r'\b', p): f.add(v); break
    m = re.search(r'(\d)(?:st|nd|rd) person', p)
    if m: f.add(m.group(1) + 'st' if m.group(1) == '1' else m.group(1) + ('nd' if m.group(1) == '2' else 'rd'))
    return f


rows, unknown = [], collections.Counter()
for i, w in enumerate(d['W']):
    f = w[0]
    if not any(c.isalpha() for c in f): continue
    an = A.get(beta(f.replace('’', '').replace('᾽', '')))
    L, P = d['L'][w[1]], d['P'][w[2]][0] if w[2] is not None else ''
    if not an: unknown[(f, L[0])] += 1; continue
    lem = plain(re.sub(r'[¹²³⁴]', '', L[0].split(' (')[0]))
    lem_ok = any(a[0] == lem or a[0].rstrip('0123456789') == lem for a in an)
    ff = feats(P)
    want = {x for x in ff if x in set(CASE.values()) | set(NUM.values()) | set(GEN.values()) | set(TNS.values()) | set(MOOD.values()) | {'1st', '2nd', '3rd'}}
    par_ok = not want or any(want <= set(re.split(r'[\s/]+', a[1])) | {'1st' if ' 1st' in a[1] else ''} for a in an) or \
        any(all(x in a[1] for x in want) for a in an)
    if not (lem_ok and par_ok):
        rows.append([str(i + 1), f, L[0], P, ('' if lem_ok else 'LEMMA ') + ('' if par_ok else 'PARSE'),
                     ' ; '.join(sorted({f'{a[0]}: {a[1].strip()}' for a in an}))[:400]])
with open(OUT, 'w', encoding='utf8') as fh:
    fh.write('#token\tform\tlemma\tparse\tdisagrees\tMorpheus\n')
    for r_ in rows: fh.write('\t'.join(r_) + '\n')
    fh.write('# unknown to Morpheus: ' + '; '.join(f'{f} ({l}) ×{n}' for (f, l), n in unknown.most_common()) + '\n')
print(SRC, 'tokens', len(d['W']), 'disagree', len(rows), 'unknown forms', len(unknown))
