"""Detectors for four classes of card errors that no other test finds. They only LIST suspicious places for review
(stage A12 of tools/stages.py); nothing is corrected, and many hits are correct Greek — each one is read in context.

  ean_mood     ἐάν, ἐπειδάν, ὅταν, ὁπόταν, ἐπάν, ἤν, κἄν: the next finite verb (within 10 words) is not subjunctive
  impf_aor     a verb parsed imperfect or aorist indicative whose form stands in BOTH paradigms of its lemma (data/verbs)
  voc          the noun/adjective right after ὦ is not parsed vocative
  case_role    a noun without article whose case contradicts its sentence member (data R, treebank texts only):
               subject of a finite verb parsed accusative, or direct object parsed nominative
  neut_pl      a neuter plural nominative subject next to a 3rd person plural verb (Attic uses the singular: a plural
               verb is possible but rarer, and may show that the 'subject' is something else)

Limits: no punctuation or clause boundaries are known (windows of words); R exists only where GLAUx has a tree and
is partly automatic; impf_aor needs the verb in data/verbs; the lists are a help for a reader, not a proof.
usage: detect_grammar.py TEXT [TEXT…]     prints ITEM<TAB>id<TAB>sec:KEY<TAB>description and CHECKED<TAB>sections"""
import json, os, sys, glob, re, unicodedata as U
ROOT = os.environ.get('ANAGNOSIS_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
nfc = lambda s: U.normalize('NFC', s)
def bare(s): return nfc(s).replace('*', '').replace('(ν)', '').rstrip('’ʼ\'')
SUBJ_CONJ = {'ἐάν', 'ἐπειδάν', 'ὅταν', 'ὁπόταν', 'ἐπάν', 'ἤν', 'ἐπήν', 'ὁπότερος ἄν'}
_V = None
def verbs():
    global _V
    if _V is None:
        _V = {}
        for f in glob.glob(os.path.join(ROOT, 'data', 'verbs', '*.json')):
            for lem, tab in json.load(open(f, encoding='utf8')).items(): _V[nfc(lem)] = tab
    return _V
def cells(lemma, form):
    """keys of the paradigm cells of this lemma that contain the form (ν movable and elision ignored)"""
    tab = verbs().get(nfc(re.sub(r'[¹²³⁴]', '', lemma).split(' (')[0])); f = bare(form); out = set()
    if not tab: return out
    for k, v in tab.items():
        if isinstance(v, str) and any(bare(c) == f or bare(c) + 'ν' == f or bare(c) == f + 'ν' for c in re.split(r'[|/, ]+', v) if c): out.add(k)
    return out
def detect(text):
    d = json.load(open(os.path.join(ROOT, 'data', text + '.json'), encoding='utf8')); W, L, P = d['W'], d['L'], d['P']; R = d.get('R', ''); n = len(W)
    lem = lambda i: nfc(L[W[i][1]][0]); par = lambda i: P[W[i][2]][0]; sec = {}; nsec = 0
    for page, ss in d['pages']:
        for s in ss:
            nsec += 1
            for i in range(s[2][0] - 1, s[2][1]): sec[i] = f'{page}.{s[0]}'
    finite = lambda i: par(i).split(' · ')[-1].startswith('verb:') and 'person' in par(i)
    ctx = lambda i: ' '.join(W[j][0] for j in range(max(0, i - 4), min(n, i + 6)))
    out = []
    def hit(kind, i, what): out.append((f'gram:{kind}:{text}:{sec.get(i, "?")}:{i + 1}:{W[i][0]}', f'sec:{sec.get(i, "?")}', f'{kind}: {what} | … {ctx(i)} …'))
    for i in range(n):
        p = par(i); l = lem(i)
        if l in SUBJ_CONJ or 'καί + ἐάν' in p or (l == 'ἄν' and p.startswith('conjunction')):
            for j in range(i + 1, min(n, i + 11)):
                if lem(j) in SUBJ_CONJ: break
                if finite(j):
                    if 'subjunctive' not in par(j): hit('ean_mood', j, f'{W[j][0]} after {W[i][0]} is parsed "{par(j)}"')
                    break
        if p.startswith('verb:') and 'indicative' in p and ('imperfect' in p or 'aorist' in p):
            c = cells(l, W[i][0]); im = {k for k in c if k[:2] == 'ii'}; ao = {k for k in c if k[:2] == 'ai'}
            if im and ao: hit('impf_aor', i, f'{W[i][0]} ({l}) is imperfect and aorist in the paradigm ({", ".join(sorted(im | ao))}); the card says "{p}"')
        if nfc(W[i][0]).lower() == 'ὦ' and i + 1 < n:
            q = par(i + 1)
            if q.split(':')[0] in ('noun', 'adjective') and 'vocative' not in q and lem(i + 1) != 'ὁ': hit('voc', i + 1, f'{W[i + 1][0]} after ὦ is parsed "{q}"')
        if R and p.split(':')[0] == 'noun' and (i == 0 or lem(i - 1) != 'ὁ'):
            if R[i] == 's' and 'accusative' in p: hit('case_role', i, f'{W[i][0]}: sentence member = subject of a finite verb, card says "{p}"')
            if R[i] == 'o' and 'nominative' in p: hit('case_role', i, f'{W[i][0]}: sentence member = direct object, card says "{p}"')
        if 'nominative plural neuter' in p and p.split(':')[0] in ('noun', 'adjective', 'demonstrative pronoun', 'relative pronoun') and (not R or R[i] == 's'):
            for j in range(max(0, i - 4), min(n, i + 5)):
                if j != i and finite(j) and '3rd person plural' in par(j) and (not R or R[j] == 'p'):
                    hit('neut_pl', i, f'{W[i][0]} (neuter plural{" subject" if R else ""}) near the plural verb {W[j][0]}'); break
    return out, nsec
if __name__ == '__main__':
    for t in sys.argv[1:]:
        items, nsec = detect(t)
        for it in items: print('ITEM\t' + '\t'.join(it))
        print(f'CHECKED\t{nsec}')
