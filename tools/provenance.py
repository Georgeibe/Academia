"""Where each word card comes from, and how far it has been checked (for the word card; DATA_SOURCES.md).
Writes into data/<text>.json (one character per token of W, like R from tools/roles.py):
  S  source of the analysis:  a Perseus AGDT · p Pedalion · g Vanessa Gorman · x GLAUx automatic · - not in the treebank
     (upper case = the card differs from that source: an editorial correction of Academia)
  Q  review status:  m original hand annotation · i checked with AI assistance (whole-text card review) ·
     h checked by a person (tools/review_human.tsv) · a automatic, not further checked · d ambiguous/disputed
     (the token has an alternative reading in context, AC)
  AC alternative readings in context: {token number: [[lemma, parse, note], …]} from tools/alt_context.tsv
Hand annotation is decided per sentence (GLAUx analysis="manual"), never for a whole work; Anabasis I and III
take Gorman's morphology directly (tools/merge_gorman.py).
usage: provenance.py [text …]   (needs /tmp/gt/glaux/xml; rerun after apply_glosses.py)"""
import sys, os, re, json, unicodedata as U
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GX = '/tmp/gt/glaux/xml/'
src = open(os.path.join(ROOT, 'tools/roles.py'), encoding='utf8').read()
TEXTS = eval(re.search(r'TEXTS = (\{.*?\})\n', src, re.S).group(1))
for line in re.findall(r'TEXTS\.update\((.*)\)\n', src): TEXTS.update(eval(line))
TREEBANK = {'0059-001': 'a', '0059-003': 'p', '0032-002': 'p', '0059-002': 'g', '0032-004': 'g', '0032-007': 'g'}   # GLAUx metadata.txt
GORMAN_DIRECT = {'anabasis-1', 'anabasis-3'}
AI_REVIEWED = {'euthyphro', 'crito', 'phaedo', 'alcibiades', 'hippiasmajor'}   # full card review, Dec 2026
def nfc(s): return U.normalize('NFC', s)
def plain(s): return ''.join(c for c in U.normalize('NFD', s.lower()) if not U.combining(c)).replace('ς', 'σ')
def lemkey(l): return plain(re.sub(r'[¹²³⁴0-9]', '', l.split(' (')[0])).strip()
AG = dict(num={'s': 'sg', 'p': 'pl', 'd': 'du'}, tns={'p': 'pres', 'i': 'impf', 'r': 'perf', 'l': 'plpf', 't': 'fperf', 'f': 'fut', 'a': 'aor'},
          mood={'i': 'ind', 's': 'subj', 'o': 'opt', 'n': 'inf', 'm': 'imp', 'p': 'part'}, gen={'m': 'm', 'f': 'f', 'n': 'n'},
          case={'n': 'nom', 'g': 'gen', 'd': 'dat', 'a': 'acc', 'v': 'voc'}, per={'1': '1', '2': '2', '3': '3'})
def agdt(t):
    t = (t or '---------').ljust(9, '-'); f = {}
    for k, i in (('per', 1), ('num', 2), ('tns', 3), ('mood', 4), ('gen', 6), ('case', 7)):
        v = AG[k].get(t[i])
        if v: f[k] = v
    return f
def site(p):
    h = p.split(' · ')[-1]; f = {}
    for k, d in (('case', {'nominative': 'nom', 'genitive': 'gen', 'dative': 'dat', 'accusative': 'acc', 'vocative': 'voc'}),
                 ('num', {'singular': 'sg', 'plural': 'pl', 'dual': 'du'}), ('gen', {'masculine': 'm', 'feminine': 'f', 'neuter': 'n'}),
                 ('mood', {'indicative': 'ind', 'subjunctive': 'subj', 'optative': 'opt', 'imperative': 'imp', 'infinitive': 'inf', 'participle': 'part'})):
        for w, v in d.items():
            if re.search(r'\b' + w + r'\b', h): f[k] = v; break
    for w, v in (('future perfect', 'fperf'), ('pluperfect', 'plpf'), ('imperfect', 'impf'), ('present', 'pres'), ('future', 'fut'), ('aorist', 'aor'), ('perfect', 'perf')):
        if re.search(r'\b' + w + r'\b', h): f['tns'] = v; break
    m = re.search(r'([123])(?:st|nd|rd) person', h)
    if m: f['per'] = m.group(1)
    return f
def differs(card_lem, card_parse, g_lem, g_tag):
    if lemkey(card_lem) != lemkey(g_lem): return True
    a, g = site(card_parse), agdt(g_tag)
    return any(a.get(k) and g.get(k) and a[k] != g[k] for k in a)
ALT = {}
for l in open(os.path.join(ROOT, 'tools/alt_context.tsv'), encoding='utf8'):
    if l.startswith('#') or not l.strip(): continue
    x = l.rstrip('\n').split('|'); ALT.setdefault(x[0], []).append(x)
HUMAN = set()
_hp = os.path.join(ROOT, 'tools/review_human.tsv')
if os.path.exists(_hp):
    for l in open(_hp, encoding='utf8'):
        if l.strip() and not l.startswith('#'): x = l.rstrip('\n').split('|'); HUMAN.add((x[0], x[1], x[2]))

def run(text):
    xf, book = TEXTS[text]; xmlf = GX + xf + '.xml'; dataf = os.path.join(ROOT, 'data', text + '.json')
    if not os.path.exists(xmlf): print(text, 'skipped: no', xmlf); return
    toks = []; man = {}; sid = 0
    for m in re.finditer(r'<sentence ([^>]*)>|<word ([^>]*)/>', open(xmlf, encoding='utf8').read()):
        if m.group(2) is None: sid += 1; man[sid] = 'analysis="manual"' in m.group(1); continue
        a = dict(re.findall(r'(\w+)="([^"]*)"', m.group(2)))
        if book and a.get('div_book') != book: continue
        a['man'] = man[sid]; a['form'] = nfc(a['form']); a['lemma'] = nfc(a.get('lemma', '')); toks.append(a)
    words = [t for t in toks if (t.get('postag') or 'u')[0] != 'u' and t['form'] not in ('', '·', ',', '.', ';')]
    d = json.load(open(dataf, encoding='utf8')); W = d['W']; BW = [plain(w[0]) for w in W]
    S = ['-'] * len(W); Q = ['a'] * len(W); wi = 0
    for k, t in enumerate(words):
        f = plain(t['form']); cand = None
        for j in range(wi, min(wi + 6, len(W))):
            if BW[j] == f: cand = j; break
        if cand is None:   # as in tools/constructions.py: a longer look-ahead, confirmed by the next two words
            nx = [plain(x['form']) for x in words[k + 1:k + 3]]
            for j in range(wi, min(wi + 400, len(W) - 2)):
                if BW[j] == f and BW[j + 1:j + 1 + len(nx)] == nx: cand = j; break
        for j in ([cand] if cand is not None else []):
            if True:
                wi = j + 1
                s = ('g' if text in GORMAN_DIRECT else TREEBANK.get(xf, 'x') if t['man'] else 'x')
                if text not in GORMAN_DIRECT and differs(d['L'][W[j][1]][0], d['P'][W[j][2]][0] if W[j][2] is not None else '', t['lemma'], t.get('postag', '')):
                    s = s.upper()
                S[j] = s; Q[j] = 'm' if s in 'apg' else 'i' if s in 'APGX' else 'a'   # corrected cards: editorial check (AI-assisted)
    if text in AI_REVIEWED: Q = ['i' if q in 'am' else q for q in Q]
    sec = {}
    for p, ss in d['pages']:
        for s_ in ss:
            for i in range(s_[2][0] - 1, s_[2][1]): sec.setdefault(f'{p}.{s_[0]}', []).append(i)
    AC = {}
    for x in ALT.get(text, []):
        idx = [i for i in sec.get(x[1], []) if nfc(W[i][0]) == nfc(x[2].split('#')[0])]
        n = int(x[2].split('#')[1]) if '#' in x[2] else 1
        if len(idx) >= n:
            i = idx[n - 1]; AC.setdefault(str(i + 1), []).append([x[3], x[4], x[5] if len(x) > 5 else '']); Q[i] = 'd'
        else: print(text, 'alt_context: not found', x[1], x[2])
    for (t_, sc, fm) in HUMAN:
        if t_ != text: continue
        idx = [i for i in sec.get(sc, []) if nfc(W[i][0]) == nfc(fm.split('#')[0])]
        n = int(fm.split('#')[1]) if '#' in fm else 1
        if len(idx) >= n and Q[idx[n - 1]] != 'd': Q[idx[n - 1]] = 'h'
    d['S'] = ''.join(S); d['Q'] = ''.join(Q)
    if AC: d['AC'] = AC
    else: d.pop('AC', None)
    json.dump(d, open(dataf, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    import collections
    print(text, dict(collections.Counter(S)), dict(collections.Counter(Q)), 'alternatives', len(AC))

for t in (sys.argv[1:] or TEXTS): run(t)
