"""Where each word card comes from, and how far it has been checked (for the word card; DATA_SOURCES.md).
Writes into data/<text>.json (one character per token of W, like R from tools/roles.py):
  S  source of the analysis:  a Perseus AGDT · p Pedalion · g Vanessa Gorman · x GLAUx automatic ·
     e Academia's own tagging (study texts without a treebank: lexicon of GLAUx forms + dictionaries + hand list) ·
     - not aligned (upper case = the card differs from that source in lemma, homonym, part of speech, case/number/
     gender/person/tense/mood, voice or degree: diff_kind; labelling conventions in POS_SAME do not count)
  Q  review status, only from a procedure actually carried out:
     m original hand annotation (treebank sentence marked manual, card agrees with it) ·
     i checked with AI assistance: the token's own correction in tools/token_fixes.tsv, or a whole-text card review
       recorded in tools/review_log.tsv · h checked by a person (tools/review_human.tsv) ·
     r read in its sentence by two independent AI readers, a third where they differ (tools/card_read.py: the section is "confirmed", counted from
       the kept answers and sheets for the cards as they are now, never typed in) ·
     a automatic, not further checked (also cards changed only by site-wide rules) · d ambiguous/disputed (AC)
  AR the words of the confirmed sections, [[first, last], …]: that reading is a check by AI beside m, i, h, d and says nothing about the source S;
     r replaces a only. A card, mark or sentence member changed after the reading takes its section out (rerun this program)
  AC alternative readings in context: {token number: [[lemma, parse, note], …]} from tools/alt_context.tsv
  TN textual notes (variant readings): {token number: [en, ru, ka]} from tools/text_notes.tsv
  GC genitives of comparison: {token number: [token number of the comparative, …]} from tools/gen_comp.tsv
Hand annotation is decided per sentence (GLAUx analysis="manual"), never for a whole work. Anabasis I and III take
Gorman's morphology (tools/merge_gorman.py); their cards are compared with Gorman's original trees, so editorial
corrections there show as G.
usage: provenance.py [text …]   (needs /tmp/gt/glaux/xml; rerun after apply_glosses.py)"""
import sys, os, re, json, unicodedata as U
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from token_select import one_in, equivalent, last_fixes
from insert_tokens import restored
from provenance_tables import added, under, comparison
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GX = os.environ.get('ANAGNOSIS_GLAUX', '/tmp/gt/glaux/xml/').rstrip('/') + '/'
src = open(os.path.join(ROOT, 'tools/roles.py'), encoding='utf8').read()
TEXTS = eval(re.search(r'TEXTS = (\{.*?\})\n', src, re.S).group(1))
for line in re.findall(r'TEXTS\.update\((.*)\)\n', src): TEXTS.update(eval(line))
TREEBANK = {'0059-001': 'a', '0059-003': 'p', '0032-002': 'p', '0059-002': 'g', '0032-004': 'g', '0032-007': 'g'}   # GLAUx metadata.txt
GORMAN = os.environ.get('ANAGNOSIS_GORMAN', '/tmp/gt/Greek-Dependency-Trees/xml versions/').rstrip('/') + '/'
GORMAN_FILES = {'anabasis-1': ['Xen_Anab_book_1.1-5.xml', 'Xen_Anab_book_1.6-9.xml'], 'anabasis-3': ['Xen_Anab_book_3.xml']}
def nfc(s): return U.normalize('NFC', s)
G2W = {'ηι': 'η', 'ωι': 'ω'}      # as in tools/constructions.py: GLAUx keeps the iota adscript of capitals
ADSCR = {'ωι': 'ω', 'ηι': 'η'}   # ὧι, ἧι = ᾧ, ᾗ
def plain(s): b = ''.join(c for c in U.normalize('NFD', s.lower()) if not U.combining(c)).replace('ς', 'σ'); return ADSCR.get(b, b)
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
# part of speech: the site's class (from the parse line) against AGDT postag[0]; pairs listed in POS_SAME are
# labelling conventions of the treebanks, not different analyses (Gorman: particles/conjunctions as adverbs,
# demonstratives/numerals as adjectives; GLAUx: ἄλλος, πᾶς … as pronouns or adjectives) — measured with --stats
POS = {'verb': 'v', 'noun': 'n', 'proper noun': 'n', 'adjective': 'a', 'adverb': 'd', 'definite article': 'l', 'numeral': 'm',
       'preposition': 'r', 'conjunction': 'c', 'particle': 'g', 'interjection': 'i', 'personal pronoun': 'p', 'demonstrative pronoun': 'p',
       'relative pronoun': 'p', 'indefinite pronoun': 'p', 'interrogative pronoun': 'p', 'reflexive pronoun': 'p', 'reciprocal pronoun': 'p',
       'possessive pronoun': 'p', 'pronoun': 'p'}
POS_SAME = {frozenset(x) for x in ('am', 'ap', 'pm', 'dg', 'dc', 'cg', 'pl', 'da', 'dp', 'dr', 'cb', 'db', 'gb', 'an', 'ig')}   # b: GLAUx 'conjunction (coordinating)'
def site_pos(p):
    h = p.split(' · ')[-1]; k = h.split(':')[0].replace(' (comparative)', '').replace(' (superlative)', '').replace(' (indeclinable)', '').strip()
    return 'm' if k.startswith('numeral') else POS.get(k)
def site_voice(h):
    for w, v in (('middle/passive', 'mpe'), ('middle', 'me'), ('passive', 'pe'), ('active', 'a')):
        if re.search(r'\b' + re.escape(w) + r'\b', h): return v
def site_deg(h): return 'c' if 'comparative' in h else 's' if 'superlative' in h else ''
def lemnorm(l):   # spelling of the lemma with accents; homonym numbers and the εἶμι tag dropped
    l = re.sub(r'[¹²³⁴⁵0-9]+$', '', l.split(' (')[0].strip()).lower()   # capitals, grave and diaeresis: spelling only
    return nfc(U.normalize('NFD', l).replace('\u0300', '\u0301').replace('\u0308', ''))
def diff_kind(card_lem, card_parse, g_lem, g_tag):
    """None if the card agrees with the treebank, else what differs: lemma, homonym, pos, morph, voice, degree."""
    if lemkey(card_lem) != lemkey(g_lem): return 'lemma'
    t = (g_tag or '---------').ljust(9, '-'); h = card_parse.split(' · ')[-1]
    sp, gp = site_pos(card_parse), t[0] if t[0] != '-' else None
    if sp and gp and sp != gp and frozenset((sp, gp)) not in POS_SAME: return 'pos'
    if lemnorm(card_lem) != lemnorm(g_lem): return 'homonym'   # same letters, other accent: πείθω / πειθώ
    a, g = site(card_parse), agdt(g_tag)
    if any(a.get(k) and g.get(k) and a[k] != g[k] for k in a): return 'morph'
    sv = site_voice(h)   # middle vs passive of -θη- aorists and futures is a labelling convention (passive deponents)
    if sv and t[5] in 'ampe' and t[5] not in sv and not (sv != 'a' and t[5] != 'a' and t[3] in 'af' and 'passive' in h): return 'voice'
    sd = site_deg(h)
    if sd and t[8] in 'cs' and t[8] != sd: return 'degree'
    return None
def differs(card_lem, card_parse, g_lem, g_tag): return diff_kind(card_lem, card_parse, g_lem, g_tag) is not None
ALT = {}
for l in open(os.path.join(ROOT, 'tools/alt_context.tsv'), encoding='utf8'):
    if l.startswith('#') or not l.strip(): continue
    x = l.rstrip('\n').split('|'); ALT.setdefault(x[0], []).append(x)
TNOTE = {}   # textual notes on a word (variant readings): tools/text_notes.tsv text|page.section|form[#n]|en|ru|ka -> d['TN'] {token number: [en, ru, ka]}
for l in open(os.path.join(ROOT, 'tools/text_notes.tsv'), encoding='utf8'):
    if l.startswith('#') or not l.strip(): continue
    x = l.rstrip('\n').split('|'); TNOTE.setdefault(x[0], []).append(x)
REVIEWED = {}   # text -> procedure (whole-text card reviews actually carried out)
for l in open(os.path.join(ROOT, 'tools/review_log.tsv'), encoding='utf8'):
    if l.strip() and not l.startswith('#'):
        x = l.rstrip('\n').split('|')
        if x[1] == 'all' and x[2] == 'ai': REVIEWED[x[0]] = x
FIXLINES = [l.rstrip('\n').split('|') for l in open(os.path.join(ROOT, 'tools/token_fixes.tsv'), encoding='utf8') if l.strip() and not l.startswith('#')]
FORCE = {}   # text -> {token: (line, lemma, parse)} single-token corrections decided one by one, last line in force
def _force(text, d):
    FORCE[text] = {i: v for (t, i), v in last_fixes([x for x in FIXLINES if x[0] == text], {text: d}).items()}
HUMAN = set()
_hp = os.path.join(ROOT, 'tools/review_human.tsv')
if os.path.exists(_hp):
    for l in open(_hp, encoding='utf8'):
        if l.strip() and not l.startswith('#'): x = l.rstrip('\n').split('|'); HUMAN.add((x[0], x[1], x[2]))
def named(text, d):
    """[(token, line)] of alt_context, review_human and text_notes: each line means one word (a repeated form needs #n), else the run stops"""
    out = []
    for f, rows in (('alt_context', ALT.get(text, [])), ('review_human', [x for x in sorted(HUMAN) if x[0] == text]), ('text_notes', TNOTE.get(text, []))):
        try: out.append([(one_in(d, x[1], x[2]), x) for x in rows])
        except ValueError as e: sys.exit(f'{f}.tsv, {text}: {e}; nothing written')
    return out

def gorman(text, d, S, Q):
    """Anabasis I and III: compare each card with Gorman's original tree (tokens Gorman covers; 1.10 is not in her files)."""
    W = d['W']; BW = [plain(w[0]) for w in W]; wi = 0; n = 0
    for f in GORMAN_FILES[text]:
        for m in re.finditer(r'<word ([^>]*)/>', open(GORMAN + f, encoding='utf8').read()):
            a = dict(re.findall(r'(\w+)="([^"]*)"', m.group(1)))
            if not a.get('form') or not a.get('postag') or a.get('artificial') or a['form'] == '[0]' or a['postag'][0] == 'u': continue
            fm = plain(nfc(a['form']))
            for j in range(wi, min(wi + 6, len(W))):
                if BW[j] == fm:
                    wi = j + 1; n += 1
                    lem = nfc(re.sub(r'\d+$', '', a.get('lemma', '')))
                    S[j] = 'G' if differs(d['L'][W[j][1]][0], d['P'][W[j][2]][0] if W[j][2] is not None else '', lem, a['postag']) else 'g'
                    Q[j] = 'm' if S[j] == 'g' else 'a'
                    break
    return n
def confirmed(text, d):
    """word numbers (from 1) of the sections whose reading holds for the cards as they are now"""
    import card_read as c
    if not os.path.exists(c.ledger(text)): return []
    E = c.evaluate(text, d); out = []
    for k, _, a, b in c.sections(d):
        if E[k]['state'] != 'confirmed' or b <= a: continue
        if out and out[-1][1] == a: out[-1][1] = b
        else: out.append([a + 1, b])
    return out
def read(text, d, Q):
    AR = confirmed(text, d)
    for a, b in AR: Q[a - 1:b] = ['r' if q == 'a' else q for q in Q[a - 1:b]]
    if AR: d['AR'] = AR
    else: d.pop('AR', None)
def status(text, d, sec, S, Q):
    """Q from procedures actually carried out: review_log (whole text), token_fixes (one by one), review_human."""
    W = d['W']; _force(text, d)
    if text in REVIEWED: Q[:] = ['i' if q == 'a' else q for q in Q]
    # the token's own decision (the last line naming it) counts only while the card still agrees with it
    # (tools/token_select.py: equivalent); a card changed since then is no longer the checked analysis
    for (i, (n, lem, en)) in FORCE[text].items():
        w = W[i]; nb = (W[i - 1][0] if i else '', W[i + 1][0] if i + 1 < len(W) else '')
        ok = equivalent(lem, en, d['L'][w[1]][0], d['L'][w[1]][2], d['P'][w[2]][0] if w[2] is not None else '', w[0], nb)
        if Q[i] != 'd': Q[i] = 'i' if ok else 'a'
def word_notes(text, d, notes):
    """TN and GC: what the card says under the analysis of one word, in a study text too"""
    for k, v in (('TN', {str(i + 1): x[3:6] for i, x in notes}), ('GC', comparison(text, d))):
        if v: d[k] = v
        else: d.pop(k, None)

def run_study(text):
    """Study texts without a treebank: the site's own tagging (DEVELOPMENT.md, Study materials)."""
    dataf = os.path.join(ROOT, 'data', text + '.json'); d = json.load(open(dataf, encoding='utf8'))
    S = ['e'] * len(d['W']); Q = ['a'] * len(d['W']); sec = {}
    for p, ss in d['pages']:
        for s_ in ss:
            for i in range(s_[2][0] - 1, s_[2][1]): sec.setdefault(f'{p}.{s_[0]}', []).append(i)
    status(text, d, sec, S, Q); read(text, d, Q)
    d['S'] = ''.join(S); d['Q'] = ''.join(Q); word_notes(text, d, named(text, d)[2])
    json.dump(d, open(dataf, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    import collections
    print(text, dict(collections.Counter(Q)))
STUDY = ['cherny-1', 'cherny-2', 'cherny-3', 'kuehner', 'rouse', 'white', 'yanzina']

def run(text):
    xf, book = TEXTS[text]; xmlf = GX + xf + '.xml'; dataf = os.path.join(ROOT, 'data', text + '.json')
    toks = []; man = {}; sid = 0
    for m in re.finditer(r'<sentence ([^>]*)>|<word ([^>]*)/>', open(xmlf, encoding='utf8').read()):
        if m.group(2) is None: sid += 1; man[sid] = 'analysis="manual"' in m.group(1); continue
        a = dict(re.findall(r'(\w+)="([^"]*)"', m.group(2)))
        if book and a.get('div_book') != book: continue
        a['man'] = man[sid]; a['form'] = nfc(a['form']); a['lemma'] = nfc(a.get('lemma', '')); toks.append(a)
    words = [t for t in toks if (t.get('postag') or 'u')[0] != 'u' and t['form'] not in ('', '·', ',', '.', ';')]
    d = json.load(open(dataf, encoding='utf8')); W = d['W']; put = restored(text, d); NO = [i for i in range(len(W)) if i not in put]; BW = [plain(W[i][0]) for i in NO]   # restored words are not in GLAUx
    S = ['-'] * len(W); Q = ['a'] * len(W); wi = 0
    for k, t in enumerate(words):
        f = plain(t['form'].lstrip(';·')); f = G2W.get(f, f); cand = None
        for j in range(wi, min(wi + 6, len(BW))):
            if BW[j] == f: cand = j; break
        if cand is None:   # as in tools/constructions.py: a longer look-ahead, confirmed by the next two words
            nx = [plain(x['form'].lstrip(';·')) for x in words[k + 1:k + 3]]
            for j in range(wi, min(wi + 400, len(BW) - 2)):
                if BW[j] == f and BW[j + 1:j + 1 + len(nx)] == nx: cand = j; break
        for j in ([cand] if cand is not None else []):
            if True:
                wi = j + 1; j = NO[j]
                s = TREEBANK.get(xf, 'x') if t['man'] else 'x'
                if differs(d['L'][W[j][1]][0], d['P'][W[j][2]][0] if W[j][2] is not None else '', t['lemma'], t.get('postag', '')):
                    s = s.upper()
                S[j] = s; Q[j] = 'm' if s in 'apg' else 'a'
    if text in GORMAN_FILES: gorman(text, d, S, Q)
    sec = {}
    for p, ss in d['pages']:
        for s_ in ss:
            for i in range(s_[2][0] - 1, s_[2][1]): sec.setdefault(f'{p}.{s_[0]}', []).append(i)
    status(text, d, sec, S, Q)
    AC = {}
    alt, human, notes = named(text, d)
    for i, x in alt: AC.setdefault(str(i + 1), []).append([x[3], x[4], x[5] if len(x) > 5 else ''] + (x[6:10] if len(x) >= 10 else [])); Q[i] = 'd'
    for i, _ in human:
        if Q[i] != 'd': Q[i] = 'h'
    read(text, d, Q)
    d['S'] = ''.join(S); d['Q'] = ''.join(Q)
    if AC: d['AC'] = AC
    else: d.pop('AC', None)
    word_notes(text, d, notes)
    TA = added(text)
    if TA: d['TA'] = TA
    else: d.pop('TA', None)
    TX = under(text)
    if TX: d['TX'] = TX
    else: d.pop('TX', None)
    json.dump(d, open(dataf, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    import collections
    print(text, dict(collections.Counter(S)), dict(collections.Counter(Q)), 'alternatives', len(AC))

def intact(f):
    """is the source there and whole: an XML file with words that ends with its closing tag (an empty or cut-off download would give every word the status "no source")"""
    if not os.path.isfile(f): return False
    with open(f, 'rb') as x: t = x.read()
    return b'<word' in t and re.search(rb'</[A-Za-z_]+>\s*\Z', t[-200:]) is not None and t.count(b'<sentence') == t.count(b'</sentence>')
ALL = sys.argv[1:] or list(TEXTS) + STUDY
# The sources of all texts asked for are looked for first. A missing one is BLOCKED (exit code 3) and nothing is written for any text: a text passed over in silence would keep the statuses of an older state of its cards.
BLOCK = [(t, f) for t in ALL if t not in STUDY for f in ([GX + TEXTS[t][0] + '.xml'] if t in TEXTS else ['(unknown text)']) + [GORMAN + g for g in GORMAN_FILES.get(t, [])] if not intact(f)]
if BLOCK:
    for t, f in BLOCK: print(f'BLOCKED {t}: source missing, empty or cut off: {f}')
    print(f'provenance: BLOCKED, {len({t for t, _ in BLOCK})} of {len(ALL)} texts without their source; nothing written, the statuses in data/ are those of the last run. Get the sources (DATA_SOURCES.md), or name the texts that have theirs.'); sys.exit(3)
for t in ALL:      # the hand tables of all texts first: a wrong line stops the run before anything is written
    f = os.path.join(ROOT, 'data', t + '.json')
    if os.path.exists(f): named(t, json.load(open(f, encoding='utf8')))
for t in ALL: run_study(t) if t in STUDY else run(t)
