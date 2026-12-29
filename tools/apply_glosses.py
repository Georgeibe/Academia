#!/usr/bin/env python3
"""Inject Georgian glosses (tools/gloss_ka.json), Russian gloss corrections
(tools/gloss_ru_fixes.json) and English gloss corrections (tools/gloss_en_fixes.json)
into the lemma tables of data/*.json. Also shows GLAUx's gap marker "G?" as "[…]".

L entry: [lemma, display, pos, glossEN, glossRU, count, glossKA]
Run after export_site.py:  python3 tools/apply_glosses.py
"""
import collections, json, glob, os, re
here = os.path.dirname(os.path.abspath(__file__))
ka = json.load(open(os.path.join(here, 'gloss_ka.json'), encoding='utf-8'))
import sys as _sys; _sys.path.insert(0, here)
from lemma_entries import EIMI_HOMOGRAPH as _EIMI_HOMOGRAPH
from token_select import number
for _l in open(os.path.join(here, 'token_fixes.tsv'), encoding='utf-8'):      # a number that is none (#0, #-1) stops the run before anything is written
    if _l.strip() and _l[0] != '#': number(_l.split('|')[2])
_NEWKA = json.load(open(os.path.join(here, 'lemma_new.json'), encoding='utf-8'))
ru = json.load(open(os.path.join(here, 'gloss_ru_fixes.json'), encoding='utf-8'))
en = json.load(open(os.path.join(here, 'gloss_en_fixes.json'), encoding='utf-8'))
for f in sorted(glob.glob(os.path.join(here, '..', 'data', '*.json'))):
    d = json.load(open(f, encoding='utf-8'))
    if 'L' not in d or 'W' not in d:
        continue
    nka = nru = 0
    for w in d['W']:
        if w[0] == 'G?':
            w[0] = '[…]'
    # drop stray punctuation tokens (e.g. ',' that inherited a neighbour's lemma and parse);
    # the punctuation stays in the section text. Remaps section ranges, constructions (C) and idioms (I).
    drop = [i for i, w in enumerate(d['W']) if w[0] != '[…]' and not any(c.isalpha() for c in w[0])
            or w[0] == 'γ' and d['L'][w[1]][0] == 'γ'    # GLAUx's stray "γ" (a line mark of its source, Phaedo 57a …)
            or w[0].startswith('SPEAKER=')]              # GLAUx's speaker marks taken as words (Alcibiades I 115e …)
    if any(w[0].startswith('SPEAKER=') for w in d['W']):
        for pg in d['pages']:
            for sec in pg[1]: sec[1] = re.sub(r'\s*SPEAKER=\S+', '', sec[1]).strip()
    if any(w[0] == 'γ' and d['L'][w[1]][0] == 'γ' for w in d['W']):
        for pg in d['pages']:
            for sec in pg[1]: sec[1] = re.sub(r'(?<=[\s;·.,])γ\s+', '', sec[1])
    if drop:
        import bisect
        nw = lambda i: i - bisect.bisect_left(drop, i)          # 0-based index -> new 0-based index
        dset = set(drop)
        for pg in d['pages']:
            for sec in pg[1]:
                a, b = sec[2]
                keep = [i for i in range(a - 1, b) if i not in dset]
                sec[2] = [nw(keep[0]) + 1, nw(keep[-1]) + 1] if keep else [nw(a - 1) + 1, nw(a - 1)]
        for c in d.get('C', []):
            c[0] = nw(c[0]); c[2] = [nw(x) for x in c[2] if x not in dset]; c[3] = [nw(x) for x in c[3] if x not in dset]
        for m in d.get('I', []):
            m[0] = [nw(x) for x in m[0] if x not in dset]
        d['W'] = [w for i, w in enumerate(d['W']) if i not in dset]
        cnt = {}
        for w in d['W']:
            cnt[w[1]] = cnt.get(w[1], 0) + 1
        for li, l in enumerate(d['L']):
            l[5] = cnt.get(li, 0)
        print(os.path.basename(f), 'dropped punctuation tokens', len(drop))
    qopen = False
    for pg in d['pages']:
        for sec in pg[1]:
            if 'G?' in sec[1]:
                sec[1] = sec[1].replace('G?', '[…]')
            if 'quot;' in sec[1]:   # HTML entity left in the source text: real quotation marks, paired across the whole text
                parts = re.split(r'\s*&(?:amp;)?quot;\s*', sec[1])
                out = parts[0]
                for part in parts[1:]:
                    nxt, prv = part[:1], out.rstrip()[-1:]
                    if not nxt or nxt in '.,;·:!?—)' or re.match(r'(φη|φασ|φαί|ἔφη|ἔφην|ἦ δ’|ἦν δ’|εἶπ)', part):
                        close = True
                    elif not prv or prv in '·:—(' or re.search(r'(^|\s)ὅτι$', out.rstrip()):
                        close = False
                    else:
                        close = qopen
                    out = out.rstrip() + '”' + (' ' if nxt.isalnum() else '') + part if close else out + (' ' if out else '') + '“' + part
                    qopen = not close
                sec[1] = out.strip().replace('ἐγὼ” ἀπὸ δρυὸς οὐδ’ ἀπὸ πέτρης “πέφυκα', 'ἐγὼ ‘ἀπὸ δρυὸς οὐδ’ ἀπὸ πέτρης’ πέφυκα')   # Apol. 34d: Homer inside a quotation
    for l in d['L']:
        if l[0] in en:
            l[3] = en[l[0]]
        if l[0] in ru and l[4] != ru[l[0]]:
            l[4] = ru[l[0]]; nru += 1
        g = ka.get(l[0], '')
        if not g and l[0].endswith(' (εἶμι)') and l[0][:-7] not in _EIMI_HOMOGRAPH:
            g = ka.get(l[0][:-7], '')          # πρόειμι (εἶμι): the Georgian of πρόειμι
        if not g and l[0] in _NEWKA:
            g = _NEWKA[l[0]][4]                  # new lemma: its Georgian from lemma_new.json
        if not g and len(l) > 6:
            g = l[6]
        if len(l) < 7:
            l.append(g)
        else:
            l[6] = g
        nka += bool(g)
    json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print(os.path.basename(f), 'lemmas', len(d['L']), 'ka', nka, 'ru fixed', nru)

# ---------- homonyms: δέω "bind" (δήσω, ἔδησα, δέδεκα, δέδεμαι, ἐδέθην) vs δέω "need" ----------
# GLAUx gives both the lemma δέω; unambiguous "bind" forms get their own lemma 'δέω²'.
import re, unicodedata
def _plain(s):
    return ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if not unicodedata.combining(c))
_BIND = re.compile(r'^(ε?δησ|ε?δεδε[μνσθκ]|ε?δεθ)')
HOMO = {'δέω': ('δέω²', 'δέω, δήσω, ἔδησα, δέδεκα, δέδεμαι, ἐδέθην', _BIND),
        # GLAUx lemmatises ἀπεῖπον / ἀπείρηκα as ἀπολέγω; they are the aorist / perfect of ἀπαγορεύω
        'ἀπολέγω': ('ἀπαγορεύω', 'ἀπαγορεύω, ἀπερῶ, ἀπεῖπον, ἀπείρηκα', re.compile(r'^απ(ειρ|ειπ|ερ)'))}
for f in sorted(glob.glob(os.path.join(here, '..', 'data', '*.json'))):
    d = json.load(open(f, encoding='utf-8'))
    if 'L' not in d or 'W' not in d:
        continue
    ch = False
    for src, (dst, head, rx) in HOMO.items():
        li = next((i for i, l in enumerate(d['L']) if l[0] == src), None)
        if li is None:
            continue
        ws = [w for w in d['W'] if w[1] == li and rx.match(_plain(w[0]))]
        if not ws:
            continue
        ni = next((i for i, l in enumerate(d['L']) if l[0] == dst), None)
        if ni is None:
            ni = len(d['L']); d['L'].append([dst, head, d['L'][li][2], en.get(dst, ''), ru.get(dst, ''), 0, ka.get(dst, '')])
        for w in ws:
            w[1] = ni
        d['L'][li][5] = sum(1 for w in d['W'] if w[1] == li)
        d['L'][ni][5] = sum(1 for w in d['W'] if w[1] == ni)
        ch = True
    if ch:
        json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
        print(os.path.basename(f), 'homonyms split')

# ---------- lemma corrections (tools/lemma_fixes.tsv; found by cross-checking GLAUx with Morpheus) ----------
_LF = []
for line in open(os.path.join(here, 'lemma_fixes.tsv'), encoding='utf-8'):
    if line.strip() and not line.startswith('#'):
        _LF.append(tuple(unicodedata.normalize('NFC', x) for x in line.strip().split('|')))
_NEW = json.load(open(os.path.join(here, 'lemma_new.json'), encoding='utf-8'))
_ALL = {}
for f in sorted(glob.glob(os.path.join(here, '..', 'data', '*.json'))):
    d = json.load(open(f, encoding='utf-8'))
    if not isinstance(d, dict): continue   # data/sources.json is a list
    for l in d.get('L', []):
        _ALL.setdefault(unicodedata.normalize('NFC', l[0]), l)
for f in sorted(glob.glob(os.path.join(here, '..', 'data', '*.json'))):
    d = json.load(open(f, encoding='utf-8'))
    if 'L' not in d or 'W' not in d:
        continue
    idx = {unicodedata.normalize('NFC', l[0]): i for i, l in enumerate(d['L'])}
    n = 0
    for w in d['W']:
        lem = unicodedata.normalize('NFC', d['L'][w[1]][0]); fm = unicodedata.normalize('NFC', w[0])
        for (ff, a, b) in _LF:
            if a == lem and (ff == '*' or ff == fm):
                if b not in idx:
                    if b in _NEW:
                        h, pos, e, r, k = _NEW[b]
                        d['L'].append([b, h, pos, en.get(b, e), ru.get(b, r), 0, ka.get(b, k)])
                    else:
                        src = _ALL[b]
                        d['L'].append(list(src[:5]) + [0] + list(src[6:]))
                    idx[b] = len(d['L']) - 1
                w[1] = idx[b]; n += 1
                break
    if n:
        cnt = {}
        for w in d['W']:
            cnt[w[1]] = cnt.get(w[1], 0) + 1
        for i, l in enumerate(d['L']):
            l[5] = cnt.get(i, 0)
        json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
        print(os.path.basename(f), 'lemma fixes', n)

# ---------- verbal adjectives in -τέος ("one must ...") ----------
# GLAUx often gives the verb (ποιέω) as lemma of ποιητέον; such forms get the -τέος lemma, glossed "надо ..." in the fix files.
_VA = re.compile(r'τε(ον|α|ος|οι|αι|ας|ου|ων)$')
for f in sorted(glob.glob(os.path.join(here, '..', 'data', '*.json'))):
    d = json.load(open(f, encoding='utf-8'))
    if 'L' not in d or 'P' not in d or 'W' not in d:
        continue
    idx = {l[0]: i for i, l in enumerate(d['L'])}
    n = 0
    for w in d['W']:
        L = d['L'][w[1]]
        if not d['P'][w[2]][1].startswith('прилагательное') or L[2] != 'verb' and not L[0].endswith('ω') and not L[0].endswith('ομαι'):
            continue
        pw = _plain(w[0])
        m = _VA.search(pw)
        if not m or len(pw) < 6:
            continue
        nf = unicodedata.normalize('NFC', w[0][0].lower() + w[0][1:])
        new = nf[:len(nf) - len(m.group(0)) - 1] + nf[len(nf) - len(m.group(0)) - 1] + 'ος' if False else None
        base = unicodedata.normalize('NFD', nf)
        k = base.rfind('ε')            # the ε of -τε-: keep its accent, replace the ending
        new = unicodedata.normalize('NFC', base[:k + 1] + ''.join(c for c in base[k + 1:] if unicodedata.combining(c) and False) )
        new = unicodedata.normalize('NFC', base[:k] + 'έος') if '\u0301' not in base[k:k + 2] else unicodedata.normalize('NFC', base[:k + 2] + 'ος')
        if new not in ru:
            continue
        if new not in idx:
            idx[new] = len(d['L']); d['L'].append([new, new, 'adjective', en.get(new, ''), ru.get(new, ''), 0, ka.get(new, '')])
        w[1] = idx[new]; n += 1
    if n:
        for i, l in enumerate(d['L']):
            l[5] = 0
        for w in d['W']:
            d['L'][w[1]][5] += 1
        json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
        print(os.path.basename(f), 'verbal adjectives', n)


# ---------- Georgian parse labels: P entry [en, ru] -> [en, ru, ka] ----------
POS = {'verb': 'ზმნა', 'noun': 'არსებითი სახელი', 'adjective': 'ზედსართავი სახელი', 'adverb': 'ზმნიზედა',
       'preposition': 'წინდებული', 'conjunction': 'კავშირი', 'particle': 'ნაწილაკი', 'interjection': 'შორისდებული',
       'definite article': 'არტიკლი', 'numeral': 'რიცხვითი სახელი', 'personal pronoun': 'პირის ნაცვალსახელი',
       'demonstrative pronoun': 'ჩვენებითი ნაცვალსახელი', 'relative pronoun': 'მიმართებითი ნაცვალსახელი',
       'interrogative pronoun': 'კითხვითი ნაცვალსახელი', 'indefinite pronoun': 'განუსაზღვრელობითი ნაცვალსახელი',
       'reflexive pronoun': 'უკუქცევითი ნაცვალსახელი', 'reciprocal pronoun': 'ურთიერთობითი ნაცვალსახელი'}
CASE = {'nominative': 'სახ. ბრ.', 'genitive': 'ნათ. ბრ.', 'dative': 'მიც. ბრ.', 'accusative': 'ბრალდ. ბრ.', 'vocative': 'წოდ. ბრ.'}
NUM = {'singular': 'მხ. რ.', 'plural': 'მრ. რ.', 'dual (dualis)': 'ორობითი რიცხვი (dualis)', 'dual': 'ორობითი რიცხვი (dualis)'}
GEN = {'masculine': 'მამრ. სქ.', 'feminine': 'მდედრ. სქ.', 'neuter': 'საშ. სქ.', 'common': 'საერთო სქ.'}
DEG = {'(comparative)': '(შედარებითი ხარისხი)', '(superlative)': '(აღმატებითი ხარისხი)', '(indeclinable)': '(უბრუნველი)'}
TENSE = {'present': 'აწმყო', 'imperfect': 'იმპერფექტი', 'future': 'მყოფადი', 'aorist': 'აორისტი', 'perfect': 'პერფექტი',
         'pluperfect': 'პლუსკვამპერფექტი', 'future perfect': 'მყოფად-პერფექტი'}
VOICE = {'active': 'მოქმედებითი გვარი', 'middle': 'საშუალი გვარი', 'passive': 'ვნებითი გვარი', 'middle/passive': 'საშუალ-ვნებითი გვარი'}
MOOD = {'indicative': 'თხრობითი კილო', 'subjunctive': 'კავშირებითი კილო (კონიუნქტივი)', 'optative': 'ნატვრითი კილო (ოპტატივი)',
        'imperative': 'ბრძანებითი კილო', 'infinitive': 'ინფინიტივი', 'participle': 'მიმღეობა'}
PERS = {'1st': 'I პირი', '2nd': 'II პირი', '3rd': 'III პირი'}


def nominal(s):
    """'accusative dual (dualis) masculine (comparative)' -> Georgian"""
    out, s = [], ' ' + s + ' '
    for src in (CASE, NUM, GEN, DEG):
        for k, v in src.items():
            if ' ' + k + ' ' in s:
                out.append((s.index(' ' + k + ' '), v)); s = s.replace(' ' + k + ' ', ' ' * (len(k) + 2), 1)
    if s.strip():
        raise ValueError('unparsed nominal: ' + s)
    return ' '.join(v for _, v in sorted(out))


def verbal(s):
    """'future perfect middle infinitive' -> Georgian"""
    w = s.split()
    vi = next(i for i, x in enumerate(w) if x in VOICE)
    return f"{TENSE[' '.join(w[:vi])]}, {VOICE[w[vi]]}, {MOOD[' '.join(w[vi + 1:])]}"


def person(s):
    w = s.split()
    return PERS[w[0]] + ' ' + NUM[' '.join(w[2:])]


def parse_ka(en):
    if en.startswith('crasis of '):
        a, b = en[len('crasis of '):].split(' · ', 1)
        return 'კრაზისი: ' + a + ' · ' + parse_ka(b)
    if ':' not in en:
        for k, v in DEG.items():
            if en.endswith(' ' + k):
                return POS[en[:-len(k) - 1]] + ' ' + v
        return POS[en]
    head, rest = en.split(': ', 1)
    parts = [x.strip() for x in rest.split(', ')]
    if head == 'verb':
        out = [verbal(parts[0])]
        for x in parts[1:]:
            out.append(person(x) if x[:3] in ('1st', '2nd', '3rd') else nominal(x))
        return POS[head] + ': ' + ', '.join(out)
    return POS[head] + ': ' + ', '.join(nominal(x) for x in parts)


# ᾖα / ᾔειν / ᾖσαν (εἶμι, suppletive past of ἔρχομαι) are imperfects in Attic; GLAUx sometimes tags them pluperfect.
for f in sorted(glob.glob(os.path.join(here, '..', 'data', '*.json'))):
    d = json.load(open(f, encoding='utf-8'))
    if 'P' not in d or 'W' not in d:
        continue
    ch = 0
    for w in d['W']:
        if d['L'][w[1]][0] in ('ἔρχομαι', 'εἶμι') and 'pluperfect' in d['P'][w[2]][0]:
            en, ru = d['P'][w[2]][0].replace('pluperfect', 'imperfect'), d['P'][w[2]][1].replace('плюсквамперфект', 'имперфект')
            idx = next((i for i, q in enumerate(d['P']) if q[0] == en), None)
            if idx is None:
                d['P'].append([en, ru]); idx = len(d['P']) - 1
            w[2] = idx; w[3] = 'I'; ch += 1
    if ch:
        json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
        print(os.path.basename(f), 'εἶμι pluperfect -> imperfect', ch)

# ---------- ἡ βασίλεια "queen" vs τὰ βασίλεια "palace" (plural of τὸ βασίλειον) ----------
# The tagger files both under βασίλεια; neuter-tagged tokens go to βασίλειον, and βασίλειον tokens tagged
# feminine singular (Κύρῳ βασίλεια ἦν) are neuter plural.
for f in sorted(glob.glob(os.path.join(here, '..', 'data', '*.json'))):
    d = json.load(open(f, encoding='utf-8'))
    if 'L' not in d or 'W' not in d:
        continue
    idx = {l[0]: i for i, l in enumerate(d['L'])}
    if 'βασίλεια' not in idx and 'βασίλειον' not in idx:
        continue
    n = 0
    for w in d['W']:
        lem, p = d['L'][w[1]][0], d['P'][w[2]][0]
        if lem == 'βασίλεια' and 'neuter' in p:
            if 'βασίλειον' not in idx:
                src = _ALL['βασίλειον']; d['L'].append(list(src[:5]) + [0] + list(src[6:])); idx['βασίλειον'] = len(d['L']) - 1
            w[1] = idx['βασίλειον']; n += 1
        elif lem == 'βασίλειον' and 'feminine' in p:
            q = p.replace('singular feminine', 'plural neuter')
            w[2] = next((i for i, x in enumerate(d['P']) if x[0] == q), w[2]); n += 1
    for l in d['L']:
        if l[0] == 'βασίλεια':
            l[1] = 'βασίλεια, ας, ἡ'
        elif l[0] == 'βασίλειον':
            l[1] = 'βασίλειον, τό (мн. τὰ βασίλεια)'
    cnt = {}
    for w in d['W']:
        cnt[w[1]] = cnt.get(w[1], 0) + 1
    for i, l in enumerate(d['L']):
        l[5] = cnt.get(i, 0)
    json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    if n:
        print(os.path.basename(f), 'βασίλεια/βασίλειον', n)

# ---------- dictionary headings the tagger got wrong ----------
_HEAD_FIX = {'Ἀγλαϊτάς': 'Ἀγλαϊτάδας, ου, ὁ', 'Φοῖνιξ': 'Φοῖνιξ, ικος, ὁ', 'ὀρφανία': 'ὀρφανία, ας, ἡ', 'ἄχρως': 'ἄχρως, ων', 'ἅψις': 'ἅψις, εως, ἡ', 'ἑτεροῖος': 'ἑτεροῖος, α, ον', 'δεσποτεία': 'δεσποτεία, ας, ἡ', 'ἐπιδημία': 'ἐπιδημία, ας, ἡ', 'Κλαζομεναί': 'Κλαζομεναί, ῶν, αἱ'}
_POS_FIX = {'ἕ': 'personal pronoun', 'ἦκα': 'adverb'}
for _l in open(os.path.join(here, 'heading_fixes.tsv'), encoding='utf-8'):   # lemma|heading|part of speech
    if _l.strip() and _l[0] != '#':
        _k, _h, _p = _l.rstrip('\n').split('|')
        if _h: _HEAD_FIX[_k] = _h
        if _p: _POS_FIX[_k] = _p
for f in sorted(glob.glob(os.path.join(here, '..', 'data', '*.json'))):
    d = json.load(open(f, encoding='utf-8'))
    if not isinstance(d, dict): continue   # data/sources.json is a list
    ch = [l for l in d.get('L', []) if (l[0] in _HEAD_FIX and l[1] != _HEAD_FIX[l[0]]) or (l[0] in _POS_FIX and l[2] != _POS_FIX[l[0]])]
    for l in ch:
        l[1] = _HEAD_FIX.get(l[0], l[1]); l[2] = _POS_FIX.get(l[0], l[2])
    if ch:
        json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

# ---------- a conversion error of the digital text: ᾁ (rough breathing, no accent) for ᾄ in ᾄδω, ᾆσμα, ᾄσσω ----------
# (Prt. ᾁσματος, Grg. ᾁσεται, Hp. Ma. ᾁσας …): a word beginning with ᾁ that has no accent of its own gets ᾄ.
def _fix_adi(w):
    n = unicodedata.normalize('NFC', w)
    if n.startswith('\u1f81') and not any(c in unicodedata.normalize('NFD', n[1:]) for c in '\u0301\u0300\u0342'):
        return '\u1f84' + n[1:]
    return w
for f in sorted(glob.glob(os.path.join(here, '..', 'data', '*.json'))):
    d = json.load(open(f, encoding='utf-8'))
    if not isinstance(d, dict) or 'W' not in d or 'pages' not in d: continue
    ch = 0
    for w in d['W']:
        nw = _fix_adi(w[0])
        if nw != w[0]: w[0] = nw; ch += 1
    if ch:
        for pg in d['pages']:
            for sc in pg[1]:
                sc[1] = re.sub(r'(?<![^\s«“(—])\u1f81[^\s,.;·:!?»”)’]*', lambda m: _fix_adi(m.group(0)), unicodedata.normalize('NFC', sc[1]))
        json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
        print('ᾁ → ᾄ', os.path.basename(f), ch)

# ---------- Burnet's critical signs in the reading text (tools/critical_signs.tsv; from the Modern Translation Project
# corpus, checked against our text): words the editor deletes are shown in [ ], words he adds in ⟨ ⟩. Only the section
# text changes; the word tokens and their cards stay. Applied once (a bracketed passage is not bracketed again).
# Words that a line of text_corrections.tsv puts into the text come with their sign: they are left to that line (below).
_BROUGHT = [unicodedata.normalize('NFC', x).split('|')[:4] for x in open(os.path.join(here, 'text_corrections.tsv'), encoding='utf-8') if '|after ' in x or '|at the start: ' in x]
# Run twice: "after ὅταν#2" may count a place that only the corrections below bring into the text (Phdr. 276d).
def _critical_signs(report):
  for line in open(os.path.join(here, 'critical_signs.tsv'), encoding='utf-8'):
      if line.startswith('#') or not line.strip(): continue
      t, sec, sign, words, status = [unicodedata.normalize('NFC', x) for x in line.rstrip('\n').split('|')]
      if sign not in ('deleted', 'added') or not status.startswith('in our text'): continue
      f = os.path.join(here, '..', 'data', t + '.json')
      if not os.path.exists(f): continue
      d = json.load(open(f, encoding='utf-8'))
      ch, sn = sec.split('.')
      sc = next((sc for pg in d['pages'] if str(pg[0]) == ch for sc in pg[1] if str(sc[0]) == sn), None)
      if sc is None: continue
      op, cl = ('[', ']') if sign == 'deleted' else ('⟨', '⟩')
      if ' within ' in status:                                        # part of a word added: Ἀγάθων⟨ος⟩ (Smp. 176b), ἂ⟨ν⟩ (Prt. 316c)
          form, nth = number(status.split(' within ')[1]); assert form.endswith(words)
          ms = list(re.finditer(r'(?<![\w’])' + re.escape(form) + r'(?![\w’])', sc[1])); marked = form[:-len(words)] + op + words + cl
          if marked in sc[1]: continue
          if len(ms) < int(nth or 1): print('critical sign: not found', t, sec, sign, words) if report else None; continue
          m = ms[int(nth or 1) - 1]; sc[1] = sc[1][:m.start()] + marked + sc[1][m.end():]
          json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':')); continue
      if any(x[0] == t and x[1] == sec and op + words + cl in x[3] and op + words + cl not in x[2] for x in _BROUGHT): continue
      prev = status[len('in our text after '):] if 'after' in status else ''
      prev, nth = number(prev) if prev else ('', 1); nth = nth or 1       # "after τοῦ#2" = the 2nd place of the section with the same words
      txt = unicodedata.normalize('NFC', sc[1])
      _w = r'[\[⟨]?' + re.escape(words) + r'[\]⟩]?'                    # the words with or without the sign already shown
      ms = list(re.finditer((r'(?<!\S)' + re.escape(prev) + r'\s+' if prev else r'^\s*') + r'(' + _w + r')(?![\w’])', txt))
      if len(ms) < nth: print('critical sign: not found', t, sec, sign, words) if report else None; continue
      m = ms[nth - 1]
      if m.group(1) == op + words + cl: continue
      sc[1] = txt[:m.start(1)] + op + words + cl + txt[m.end(1):]
      json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
_critical_signs(False)

# ---------- corrections of the Greek text itself (tools/text_corrections.tsv; EDITORIAL.md) ----------
from insert_tokens import insert_tokens, insert_section, add_marks, place, strip_signs, move_border
for line in open(os.path.join(here, 'text_corrections.tsv'), encoding='utf-8'):
    if not line.strip() or line.startswith('#'):
        continue
    parts = line.rstrip('\n').split('|')
    t, sec, orig, corr = [unicodedata.normalize('NFC', x) for x in parts[:4]]
    ins = unicodedata.normalize('NFC', parts[7]) if len(parts) > 7 else ''   # "after FORM[#n]: form form …" — words to add as tokens
    f = os.path.join(here, '..', 'data', t + '.json')
    d = json.load(open(f, encoding='utf-8'))
    ch, sn = sec.split('.')
    sc = next((sc for pg in d['pages'] if str(pg[0]) == ch for sc in pg[1] if str(sc[0]) == sn), None)
    if ins.startswith('new section before '):                     # a whole section the site lacks: "new section before 1.2: words"
        bef, _, ws = ins[len('new section before '):].partition(': ')
        if sc is None: insert_section(d, int(ch), int(sn), corr, ws.split(), bef); json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':')); print('new section', t, sec)
        elif corr not in sc[1]: print('text correction: not found', t, sec, orig)
        continue
    if ins.startswith('border: '):                               # "border: the first 1 words of 4.3 belong here"
        if move_border(d, [t, sec, orig, corr] + parts[4:7] + [ins]): json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':')); print('section border', t, sec)
        continue
    txt = unicodedata.normalize('NFC', sc[1])
    if orig in txt and not (orig in corr and corr in txt):   # applied once: a correction that extends its own text is not repeated
        sc[1] = txt.replace(orig, corr, 1)
        ow, cw = orig.split(), corr.split()
        a, b = sc[2]
        if ins:
            # words missing from the text get tokens of their own (their cards: tools/token_fixes.tsv);
            # every later word index (sections, PC) moves along
            pos, new_words = place(d, sc, ins)      # a repeated form needs #n
            insert_tokens(d, pos, new_words, sc)
        json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
        print('text correction', t, sec, orig, '->', corr)
    elif corr not in txt:
        print('text correction: not found', t, sec, orig)
        continue
    # punctuation glued to a word in the source (ζητητήν ·ἐπεὶ, Charm. 175e): the token is the word alone
    for w in d['W']:
        if len(w[0]) > 1 and w[0][0] in '·;' and w[0] != unicodedata.normalize('NFC', w[0][1:]):
            w[0] = w[0][1:]
    json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    # the word tokens follow the corrected spelling (καί τοι → καίτοι: the tokens καί + τοι stay, inside the one word)
    _st = lambda x: strip_signs(re.sub(r'^[«“]?‘|(?<=[.,·;!?])’(?=[»”]?$)', '', x))      # a closing single quotation mark after the stop (δεῦρο.’) is no elision, an opening one no part of the word
    ow, cw = [_st(x) for x in orig.split()], [_st(x) for x in corr.split()]
    if not ins and len(ow) == len(cw) and ow != cw:
        a, b = sc[2]
        for i in range(a - 1, b - len(ow) + 1):
            if [unicodedata.normalize('NFC', d['W'][i + k][0]) for k in range(len(ow))] == ow:
                for k in range(len(ow)):
                    d['W'][i + k][0] = cw[k]
                json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
                break

_critical_signs(True)

# ---------- single-token corrections (tools/token_fixes.tsv) ----------
_TN = dict(present='P', imperfect='I', future='F', aorist='A', perfect='X', pluperfect='Y')
_MD = dict(indicative='I', subjunctive='S', optative='O', imperative='D', infinitive='N', participle='P')
_RT = {'future perfect': 'будущее совершенное'}; _RT.update(present='настоящее время', imperfect='имперфект', future='будущее время', aorist='аорист', perfect='перфект', pluperfect='плюсквамперфект')
_RV = {'active': 'действительный залог', 'middle': 'средний залог', 'passive': 'страдательный залог', 'middle/passive': 'средне-страдательный залог'}
_RVG = dict(active='действ. залога', middle='сред. залога', passive='страд. залога')
_RTG = {'future perfect': 'будущего совершенного'}; _RTG.update(present='настоящего времени', imperfect='имперфекта', future='будущего времени', aorist='аориста', perfect='перфекта', pluperfect='плюсквамперфекта')
_RM = dict(indicative='изъявительное наклонение', subjunctive='сослагательное наклонение (конъюнктив)', optative='желательное наклонение (оптатив)', imperative='повелительное наклонение')
_RN = {'singular': 'ед. ч.', 'plural': 'мн. ч.', 'dual': 'двойственное число (dualis)', 'dual (dualis)': 'двойственное число (dualis)'}
def _ru_verb(en):
    if en.startswith('crasis of '):
        x, y = en[len('crasis of '):].split(' · ', 1)
        return 'красис: ' + x + ' · ' + (_PRU.get(y) or _ru_verb(y))
    m = re.match(r'verb: (future perfect|\w+) (active|middle/passive|middle|passive) (indicative|subjunctive|optative|imperative), (\d)\w\w person (singular|plural|dual \(dualis\)|dual)$', en)
    if m:
        t, v, md, per, n = m.groups()
        return f'глагол: {_RT[t]}, {_RV[v]}, {_RM[md]}, {per}-е лицо {_RN[n]}'
    m = re.match(r'verb: (future perfect|\w+) (active|middle|passive|middle/passive) infinitive$', en)
    if m:
        return f"глагол: инфинитив {_RTG[m.group(1)]} {_RVG.get(m.group(2), 'средне-страд. залога')}"
    m = re.match(r'verb: (future perfect|\w+) (active|middle|passive|middle/passive) participle, (\w+) (singular|plural|dual \(dualis\)|dual) (masculine|feminine|neuter)$', en)
    if m:
        t, v, c, n, g = m.groups()
        vg = 'средне-страд. залога' if v == 'middle/passive' else _RVG[v]
        cs = dict(nominative='им. п.', genitive='род. п.', dative='дат. п.', accusative='вин. п.', vocative='зват. п.')[c]
        gs = dict(masculine='муж. р.', feminine='жен. р.', neuter='ср. р.')[g]
        return f'глагол: причастие {_RTG[t]} {vg}, {cs} {_RN[n]} {gs}'
    for k, v in ((' (superlative)', ' (превосходная степень)'), (' (comparative)', ' (сравнительная степень)')):
        if en.endswith(k):
            return _ru_verb(en[:-len(k)]) + v
    m = re.match(r'([a-z ]+): (nominative|genitive|dative|accusative|vocative) (singular|plural|dual \(dualis\)|dual)(?: (masculine|feminine|neuter|common))?$', en)
    if m:
        pos, c, n, g = m.groups()
        ps = next((v.split(':')[0] for k, v in _PRU.items() if k.startswith(pos + ': ')), None) or {'reflexive pronoun': 'возвратное местоимение', 'reciprocal pronoun': 'взаимное местоимение'}.get(pos)
        if not ps:
            raise ValueError(en)
        cs = dict(nominative='им. п.', genitive='род. п.', dative='дат. п.', accusative='вин. п.', vocative='зват. п.')[c]
        gs = {None: '', 'masculine': ' муж. р.', 'feminine': ' жен. р.', 'neuter': ' ср. р.', 'common': ' общ. р.'}[g]
        return f'{ps}: {cs} {_RN[n]}{gs}'
    raise ValueError(en)
def _pidx(d, en, ru=None):
    for i, p in enumerate(d['P']):
        if p[0] == en:
            return i
    d['P'].append([en, ru or _PRU.get(en) or _ru_verb(en)])
    return len(d['P']) - 1
_PRU = {}   # English parse -> Russian parse, from every text (for parses a text does not have yet)
for _f in glob.glob(os.path.join(here, '..', 'data', '*.json')):
    try:
        _d = json.load(open(_f, encoding='utf-8'))
    except Exception:
        continue
    if isinstance(_d, dict) and 'P' in _d:
        for _p in _d['P']:
            _PRU.setdefault(_p[0], _p[1])
from token_select import token_hits, equivalent
_TF = {}
for line in open(os.path.join(here, 'token_fixes.tsv'), encoding='utf-8'):
    if line.strip() and not line.startswith('#'):
        t, sec, form, lem, en_p = [unicodedata.normalize('NFC', x) for x in line.rstrip('\n').split('|')]
        _TF.setdefault(t, []).append((sec, form, lem, en_p))
def _apply_token_fixes(final=False):
  for t, fixes in _TF.items():
      f = os.path.join(here, '..', 'data', t + '.json')
      d = json.load(open(f, encoding='utf-8'))
      idx = {unicodedata.normalize('NFC', l[0]): i for i, l in enumerate(d['L'])}
      n = 0
      force = {}   # token -> number of the last line naming it (that decision is in force)
      for k, (sec, form, lem, en_p) in enumerate(fixes):
          for i in token_hits(d, sec, form): force[i] = k
      for k, (sec, form, lem, en_p) in enumerate(fixes):
          hits = token_hits(d, sec, form)
          if not hits:
              print('token fix: not found', t, sec, form); continue
          if final:   # only tokens where a later site-wide rule changed the decision beyond the documented conventions
              hits = [i for i in hits if force[i] == k and not equivalent(lem, en_p, d['L'][d['W'][i][1]][0], d['L'][d['W'][i][1]][2],
                      d['P'][d['W'][i][2]][0] if d['W'][i][2] is not None else '', d['W'][i][0],
                      (d['W'][i - 1][0] if i else '', d['W'][i + 1][0] if i + 1 < len(d['W']) else ''))]
              for i in hits: print('  individual decision restored:', t, sec, form, '|', d['L'][d['W'][i][1]][0], d['P'][d['W'][i][2]][0], '->', lem or '(lemma kept)', en_p)
          for i in hits:
              w = d['W'][i]
              if lem:
                  import lemma_entries as _le
                  if lem not in idx and _le.ibo_key(lem) in idx and lem in _le.IBO2MAIN and lem not in _le.EIMI_HOMOGRAPH:
                      lem = _le.ibo_key(lem)       # εἶμι-only lemma already renamed by lemma_entries
                  if lem not in idx:
                      if lem in _ALL:
                          src = _ALL[lem]; d['L'].append(list(src[:5]) + [0] + list(src[6:]))
                      else:
                          h, pos, e, r, k = _NEW[lem]
                          d['L'].append([lem, h, pos, en.get(lem, e), ru.get(lem, r), 0, ka.get(lem, k)])
                      idx[lem] = len(d['L']) - 1
                  w[1] = idx[lem]
              w[2] = _pidx(d, en_p)
              tm = re.match(r'verb: (\w+) [\w/]+ (\w+)', en_p)
              if tm:
                  w[3] = _TN.get(tm.group(1), w[3]); w[4] = _MD.get(tm.group(2).rstrip(','), w[4])
              n += 1
      if final and not n: continue
      cnt = {}
      for w in d['W']:
          cnt[w[1]] = cnt.get(w[1], 0) + 1
      for i, l in enumerate(d['L']):
          l[5] = cnt.get(i, 0)
      if final:
          for p_ in d['P']:
              if len(p_) < 3: p_.append(parse_ka(p_[0]))
      json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
      print(t, 'token fixes' + (' restored (final pass)' if final else ''), n)

# ---------- uninflected words with one class on the site (tools/word_class.tsv) ----------
from word_class import RULES as _WC, wrong as _wc_wrong
for f in sorted(glob.glob(os.path.join(here, '..', 'data', '*.json'))):
    d = json.load(open(f, encoding='utf-8'))
    if not isinstance(d, dict) or 'W' not in d: continue
    hits = list(_wc_wrong(d))
    for i, cls in hits: d['W'][i][2] = _pidx(d, cls)
    if hits: json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':')); print(os.path.basename(f), 'word classes', len(hits))

_apply_token_fixes()

# ---------- οὔτε / μήτε / οὐδέ / μηδέ split into two tokens by the tagger ----------
# The text has one word (οὔτε), the tagger made two (οὔ + τε), so the halves read "not" and "and".
# Both halves get the card of the whole word when the printed text has them joined.
_NEG = {('ου', 'τε'): 'οὔτε', ('ου', 'τ'): 'οὔτε', ('μη', 'τε'): 'μήτε', ('μη', 'τ'): 'μήτε',
        ('ου', 'δε'): 'οὐδέ', ('ου', 'δ'): 'οὐδέ', ('μη', 'δε'): 'μηδέ', ('μη', 'δ'): 'μηδέ'}
def _bare(s):
    s = unicodedata.normalize('NFD', s.replace('’', '').replace("'", ''))
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn' or c in '\u0313\u0314')
    return unicodedata.normalize('NFC', s.replace('\u0313', '').replace('\u0314', ''))
_negfix = 0
for f in sorted(glob.glob(os.path.join(here, '..', 'data', '*.json'))):
    d = json.load(open(f, encoding='utf-8'))
    if not isinstance(d, dict) or 'W' not in d or 'pages' not in d:
        continue
    W, L = d['W'], d['L']
    idx = {unicodedata.normalize('NFC', l[0]): i for i, l in enumerate(L)}
    n = 0
    for pg in d['pages']:
        for sc in pg[1]:
            txt, (a, b) = sc[1], sc[2]
            cur, pos = 0, {}
            for i in range(a - 1, b):
                k = txt.find(W[i][0], cur)
                if k >= 0:
                    pos[i] = k; cur = k + len(W[i][0])
            for i in range(a - 1, b - 1):
                key = (_bare(W[i][0]), _bare(W[i + 1][0]))
                lem = _NEG.get(key)
                if not lem or i not in pos or i + 1 not in pos or pos[i] + len(W[i][0]) != pos[i + 1]:
                    continue
                if lem not in idx:
                    src = _ALL.get(lem) if '_ALL' in globals() else None
                    if not src:
                        continue
                    L.append(list(src[:5]) + [0] + list(src[6:])); idx[lem] = len(L) - 1
                par = _pidx(d, 'conjunction' if lem.endswith('τε') else 'adverb')
                for j in (i, i + 1):
                    if W[j][1] != idx[lem] or W[j][2] != par:
                        W[j][1] = idx[lem]; W[j][2] = par; n += 1
    # μά and νή (in oaths) are not prepositions: "adverbs of swearing" (Smyth 1596 b), particles (LSJ s.v.)
    for _sw in ('μά', 'νή'):
        if _sw not in idx:
            continue
        par = None
        for w in W:
            if w[1] == idx[_sw] and d['P'][w[2]][0] != 'particle':
                par = par if par is not None else _pidx(d, 'particle')
                w[2] = par; n += 1
    # ἐπεί is a conjunction (temporal/causal), never a particle (LSJ s.v.); GLAUx sometimes tags it particle
    if 'ἐπεί' in idx:
        cj = None
        for w in W:
            if w[1] == idx['ἐπεί'] and d['P'][w[2]][0] == 'particle':
                cj = cj if cj is not None else _pidx(d, 'conjunction')
                w[2] = cj; n += 1
    if n:
        cnt = {}
        for w in W:
            cnt[w[1]] = cnt.get(w[1], 0) + 1
        for i, l in enumerate(L):
            l[5] = cnt.get(i, 0)
        json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
        _negfix += n
print('split οὔτε/μήτε/οὐδέ/μηδέ cards fixed', _negfix)

# ---------- ὅ τι (ὅστις printed as two words): both halves carry the card of ὅστις ----------
import re as _re
_osti = 0
for f in sorted(glob.glob(os.path.join(here, '..', 'data', '*.json'))):
    d = json.load(open(f, encoding='utf-8'))
    if not isinstance(d, dict) or 'W' not in d or 'pages' not in d:
        continue
    W, L = d['W'], d['L']
    idx = {unicodedata.normalize('NFC', l[0]): i for i, l in enumerate(L)}
    n = 0
    for i in range(len(W) - 1):
        a, b = unicodedata.normalize('NFC', W[i][0]), unicodedata.normalize('NFC', W[i + 1][0])
        if a not in ('ὅ', 'ὃ') or b not in ('τι', 'τί'):
            continue
        if L[W[i][1]][0] not in ('ὅς', 'ὁ', 'ὅστις') or L[W[i + 1][1]][0] not in ('τις', 'τίς', 'ὅστις'):
            continue
        if 'ὅστις' not in idx:
            src = _ALL.get('ὅστις')
            if not src:
                break
            L.append(list(src[:5]) + [0] + list(src[6:7])); idx['ὅστις'] = len(L) - 1
        m = _re.search(r'(nominative|genitive|dative|accusative)', d['P'][W[i][2]][0]) or _re.search(r'(nominative|genitive|dative|accusative)', d['P'][W[i + 1][2]][0])
        par = _pidx(d, f'relative pronoun: {m.group(1) if m else "accusative"} singular neuter')
        for j in (i, i + 1):
            if W[j][1] != idx['ὅστις'] or W[j][2] != par:
                W[j][1] = idx['ὅστις']; W[j][2] = par; n += 1
    if n:
        cnt = {}
        for w in W:
            cnt[w[1]] = cnt.get(w[1], 0) + 1
        for k, l in enumerate(L):
            l[5] = cnt.get(k, 0)
        json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
        _osti += n
print('ὅ τι cards set to ὅστις', _osti)

# ---------- ὅσπερ, ἥπερ, ὅπερ: every form of ὅς with -περ is the word ὅσπερ (owner, 29 December 2026; EDITORIAL.md 15a), also ᾗ περ printed apart: both parts carry its card ----------
_osper = 0
for f in sorted(glob.glob(os.path.join(here, '..', 'data', '*.json'))):
    d = json.load(open(f, encoding='utf-8'))
    if not isinstance(d, dict) or 'W' not in d or 'pages' not in d:
        continue
    W, L = d['W'], d['L']; idx = {unicodedata.normalize('NFC', l[0]): i for i, l in enumerate(L)}
    nx = [unicodedata.normalize('NFC', w[0]).lower() for w in W]; hit = []
    for i, x in enumerate(nx):
        if L[W[i][1]][0] == 'ὅς' and x.endswith(('περ', 'πέρ')) and x not in ('περ', 'πέρ'): hit.append((i, W[i][2]))
        elif x in ('περ', 'πέρ') and i and L[W[i - 1][1]][0] == 'ὅς': hit += [(i - 1, W[i - 1][2]), (i, W[i - 1][2])]
    if not hit: continue
    if 'ὅσπερ' not in idx:
        src = _ALL['ὅσπερ']; L.append(list(src[:5]) + [0] + list(src[6:7])); idx['ὅσπερ'] = len(L) - 1
    for i, q in hit: W[i][1] = idx['ὅσπερ']; W[i][2] = q
    cnt = {}
    for w in W: cnt[w[1]] = cnt.get(w[1], 0) + 1
    for k_, l in enumerate(L): l[5] = cnt.get(k_, 0)
    json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':')); _osper += len(hit)
print('forms in -περ set to ὅσπερ', _osper)

# ---------- duplicate lemmas (accent, breathing, case or dialect spelling of one word): tools/lemma_merge.json {old: new} ----------
_MG = {unicodedata.normalize('NFC', k): unicodedata.normalize('NFC', v) for k, v in json.load(open(os.path.join(here, 'lemma_merge.json'), encoding='utf-8')).items()}
_ALL = {}
for f in sorted(glob.glob(os.path.join(here, '..', 'data', '*.json'))):
    d = json.load(open(f, encoding='utf-8'))
    if not isinstance(d, dict): continue   # data/sources.json is a list
    for l in d.get('L', []):
        if l[5]:
            _ALL.setdefault(unicodedata.normalize('NFC', l[0]), l)
for f in sorted(glob.glob(os.path.join(here, '..', 'data', '*.json'))):
    d = json.load(open(f, encoding='utf-8'))
    if 'L' not in d or 'W' not in d:
        continue
    idx = {unicodedata.normalize('NFC', l[0]): i for i, l in enumerate(d['L'])}
    n = 0
    for w in d['W']:
        new = _MG.get(unicodedata.normalize('NFC', d['L'][w[1]][0]))
        if not new:
            continue
        if new not in idx:
            if new in _ALL:
                src = _ALL[new]; d['L'].append(list(src[:5]) + [0] + list(src[6:]))
            else:
                h, pos, e, r, k = _NEW[new]
                d['L'].append([new, h, pos, en.get(new, e), ru.get(new, r), 0, ka.get(new, k)])
            idx[new] = len(d['L']) - 1
        w[1] = idx[new]; n += 1
    if n:
        cnt = {}
        for w in d['W']:
            cnt[w[1]] = cnt.get(w[1], 0) + 1
        for i, l in enumerate(d['L']):
            l[5] = cnt.get(i, 0)
        json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
        print(os.path.basename(f), 'merged lemmas', n)

# ---------- ἕως is a conjunction in Attic prose (the tagger calls it a preposition) ----------
for f in sorted(glob.glob(os.path.join(here, '..', 'data', '*.json'))):
    d = json.load(open(f, encoding='utf-8'))
    if 'P' not in d or 'W' not in d:
        continue
    n = 0
    for w in d['W']:
        if w[0] in ('ἕως', 'Ἕως') and d['P'][w[2]][0] == 'preposition':
            w[2] = _pidx(d, 'conjunction'); n += 1
    if n:
        json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

# ---------- -ήλαυνε(ν), -ήγγελλ- are imperfects of ἐλαύνω, ἀγγέλλω and compounds (aorists -ήλασε, -ήγγειλε) ----------
for f in sorted(glob.glob(os.path.join(here, '..', 'data', '*.json'))):
    d = json.load(open(f, encoding='utf-8'))
    if 'P' not in d or 'W' not in d:
        continue
    n = 0
    for w in d['W']:
        if re.search(r'ήλαυνεν?’?$|[ηή]γγελλ', unicodedata.normalize('NFC', w[0])) and d['P'][w[2]][0].startswith('verb: aorist active indicative'):
            en = d['P'][w[2]][0].replace('aorist', 'imperfect')
            w[2] = _pidx(d, en); w[3] = _TN.get('imperfect', w[3]); n += 1
        elif unicodedata.normalize('NFC', w[0]) in ('εἶτα', 'Εἶτα', 'εἶτ’') and d['P'][w[2]][0] in ('conjunction', 'particle'):
            w[2] = _pidx(d, 'adverb'); n += 1
        elif d['L'][w[1]][0] == 'πρίαμαι' and d['P'][w[2]][0].startswith('verb: present'):
            en = re.sub(r'present middle(/passive)?', 'aorist middle', d['P'][w[2]][0])   # πρίασθαι, πρίαιτο: aorist (ἐπριάμην)
            w[2] = _pidx(d, en); w[3] = _TN['aorist']; n += 1
        elif unicodedata.normalize('NFC', w[0]).rstrip('’') in ('ἧκε', 'ἧκεν') and d['L'][w[1]][0] == 'ἵημι' and any(l[0] == 'ἥκω' for l in d['L']) and d.get('id') != 'ion':
            # in the prose texts every ἧκε is "came" (ἥκω); the Homeric ἀπὸ ἕθεν ἧκε χαμᾶζε (Ion 539d) is the aorist of ἵημι
            w[1] = next(k for k, l in enumerate(d['L']) if l[0] == 'ἥκω')
            w[2] = _pidx(d, 'verb: imperfect active indicative, 3rd person singular'); w[3] = _TN['imperfect']; n += 1
        elif unicodedata.normalize('NFC', w[0]) in ('ἤρχοντο', 'ἤρχετο') and d['L'][w[1]][0] == 'ἔρχομαι':
            w[1] = next(k for k, l in enumerate(d['L']) if l[0] == 'ἄρχω'); n += 1   # the imperfect of ἔρχομαι is ᾔειν
        elif unicodedata.normalize('NFC', w[0]) in ('κἂν', 'κἄν', 'Κἂν', 'Κἄν') and d['L'][w[1]][0] == 'ἐάν' and d['P'][w[2]][0] == 'conjunction':
            w[2] = _pidx(d, 'crasis of καί + ἐάν · conjunction'); n += 1
        elif re.match(r'μαχ(εῖ|οῦ)', unicodedata.normalize('NFC', w[0])) and d['P'][w[2]][0].startswith('verb: present'):
            en = re.sub(r'present middle(/passive)?', 'future middle', d['P'][w[2]][0])   # μαχοῦμαι, μαχεῖσθαι: Attic future
            w[2] = _pidx(d, en); w[3] = _TN.get('future', w[3]); n += 1
    W = d['W']
    for i in range(len(W) - 1):
        if unicodedata.normalize('NFC', W[i][0]) in ('μέχρι', 'ἄχρι', 'μέχρις', 'ἄχρις', 'Μέχρι') and W[i + 1][0] in ('ἂν', 'ἄν') and d['P'][W[i][2]][0] == 'preposition':
            W[i][2] = _pidx(d, 'conjunction'); n += 1   # μέχρι ἄν + subj. "until"
    if n:
        json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

# ---------- case of neuter article groups (tools/np_case_fixes.tsv): τό/τά + following neuter words ----------
# Nominative and accusative neuter look alike, and the tagger often guesses differently for the article and the noun.
_NPF = {}
for line in open(os.path.join(here, 'np_case_fixes.tsv'), encoding='utf-8'):
    if line.strip() and not line.startswith('#'):
        t, sec, art, nxt, case = line.rstrip('\n').split('|')
        _NPF.setdefault(t, []).append((sec, art, nxt, case))
_NW = re.compile(r'^(noun|adjective|definite article): (nominative|accusative) (singular|plural) neuter(.*)$')
for t, items in _NPF.items():
    f = os.path.join(here, '..', 'data', t + '.json')
    d = json.load(open(f, encoding='utf-8'))
    loc = {}
    for ch, secs in d['pages']:
        for sc in secs:
            for i in range(sc[2][0], sc[2][1] + 1):
                loc[i - 1] = '%s.%s' % (ch, sc[0])
    W = d['W']
    for sec, art, nxt, case in items:
        hits = [i for i in range(len(W) - 1) if loc.get(i) == sec and W[i][0] == art and W[i + 1][0] == nxt]
        if not hits:
            print('np_case_fixes: not found', t, sec, art, nxt)
        for i in hits:
            j = i
            while j < len(W) and j <= i + 3:
                m = _NW.match(d['P'][W[j][2]][0])
                if not m:
                    break
                W[j][2] = _pidx(d, '%s: %s %s neuter%s' % (m.group(1), case, m.group(3), m.group(4)))
                j += 1
    json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

# ---------- sentences with a neuter subject the tagger read as accusative (tools/neut_subj_sections.tsv) ----------
_NSUB = re.compile(r'^([^:]+): accusative (singular|plural|dual) neuter(.*)$')
_NSUB_V = re.compile(r'^(verb: [^,]+ participle), accusative (singular|plural|dual) neuter(.*)$')
for line in open(os.path.join(here, 'neut_subj_sections.tsv'), encoding='utf-8'):
    if not line.strip() or line.startswith('#'):
        continue
    t, secs = line.rstrip('\n').split('|')
    secs = set(secs.split())
    f = os.path.join(here, '..', 'data', t + '.json')
    d = json.load(open(f, encoding='utf-8'))
    W = d['W']
    for ch, ss in d['pages']:
        for sc in ss:
            if '%s.%s' % (ch, sc[0]) not in secs:
                continue
            after_prep = False
            for i in range(sc[2][0] - 1, sc[2][1]):
                p = d['P'][W[i][2]][0]
                m = _NSUB_V.match(p) or _NSUB.match(p)
                if p.startswith('preposition'):
                    after_prep = True
                    continue
                if m and not after_prep:
                    W[i][2] = _pidx(d, '%s%s nominative %s neuter%s' % (m.group(1), ',' if m.re is _NSUB_V else ':', m.group(2), m.group(3)))
                elif not m and not p.startswith(('definite article', 'adjective', 'noun')):
                    after_prep = False
                if not m and p.startswith(('noun', 'adjective', 'definite article')) and 'neuter' not in p:
                    after_prep = False
    json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

# ---------- vocative after ὦ: the tagger often calls the addressed word nominative (ὦ στρατιῶται, ὦ Ξενοφῶν) ----------
# The word right after ὦ becomes vocative; following plural nouns/adjectives that agree with it are part of the
# address too (ὦ ἄνδρες Ἀθηναῖοι, ὦ φίλοι μαθηταί). Singular words after a vocative are left alone (ὦ Κλέαρχε, ἄλλος ...).
_VC = re.compile(r'^(noun|adjective): (nominative|vocative) (singular|plural|dual) (masculine|feminine|neuter|common)')
for f in sorted(glob.glob(os.path.join(here, '..', 'data', '*.json'))):
    d = json.load(open(f, encoding='utf-8'))
    if 'P' not in d or 'W' not in d:
        continue
    W, n = d['W'], 0
    for i, w in enumerate(W[:-1]):
        if w[0] not in ('ὦ', 'Ὦ') or d['L'][w[1]][2] != 'interjection':
            continue
        prev = None
        for j in range(i + 1, min(i + 5, len(W))):
            p = d['P'][W[j][2]][0]; m = _VC.match(p)
            if not m or 'comparative' in p or (prev and (prev[0] != 'plural' or m.group(3, 4) != prev)):
                break
            if m.group(2) == 'nominative':
                q = p.replace('nominative', 'vocative', 1)
                ru0 = _PRU.get(q) or d['P'][W[j][2]][1].replace('им. п.', 'зват. п.', 1)
                W[j][2] = _pidx(d, q, ru0); n += 1
            prev = m.group(3, 4)
    if n:
        json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
        print(os.path.basename(f), 'vocatives after ὦ', n)

# ---------- gender of an ambiguous article form (τῶν, τοῦ, τῷ, τοῖς) next to its noun ----------
# The tagger sometimes gives τῶν etc. a gender that disagrees with the noun right after it. When no later noun
# of the article's case/number/gender follows within 4 words (τοῦ Κύρου στρατεύματος), take the noun's gender
# (from the article in its dictionary heading when there is exactly one: ἐλαιῶν -> ἡ ἐλαία).
_AMB = {'τῶν': {'masculine', 'feminine', 'neuter'}, 'τοῦ': {'masculine', 'neuter'}, 'τῷ': {'masculine', 'neuter'}, 'τοῖς': {'masculine', 'neuter'}}
_HG = {'ὁ': 'masculine', 'οἱ': 'masculine', 'ἡ': 'feminine', 'αἱ': 'feminine', 'τό': 'neuter', 'τά': 'neuter'}
_SKIP_NOUN = {'σῖτος'}   # plural τὰ σῖτα is neuter
_GR = {'masculine': 'муж. р.', 'feminine': 'жен. р.', 'neuter': 'ср. р.'}
_CN = re.compile(r'(nominative|genitive|dative|accusative) (singular|plural|dual)')
_GN = re.compile(r'\b(masculine|feminine|neuter|common)\b')
_NOUNG = json.load(open(os.path.join(here, '..', 'data', 'nouns.json'), encoding='utf-8'))
def _common(l):   # nouns of both genders: 'mf' in data/nouns.json or ὁ/ἡ in the dictionary heading
    n = _NOUNG.get(unicodedata.normalize('NFC', l[0]))
    return (isinstance(n, list) and n[2] == 'mf') or bool(re.search(r'ὁ\s*/\s*ἡ|ὁ,\s*ἡ', l[1]))
def _head_gender(l):
    arts = [a for a in re.split(r'[,\s]+', l[1]) if a in _HG]
    gs = {_HG[a] for a in arts}
    return gs.pop() if len(gs) == 1 and '/' not in l[1] else None
for f in sorted(glob.glob(os.path.join(here, '..', 'data', '*.json'))):
    d = json.load(open(f, encoding='utf-8'))
    if 'W' not in d or 'P' not in d:
        continue
    W, L, P = d['W'], d['L'], d['P']
    n = 0
    for i in range(len(W) - 1):
        a = unicodedata.normalize('NFC', W[i][0]).lower()
        if a not in _AMB or not P[W[i][2]][0].startswith('definite article'):
            continue
        pa = P[W[i][2]][0]; nx = W[i + 1]; pn = P[nx[2]][0]; ln = L[nx[1]]
        ca, cn = _CN.search(pa), _CN.search(pn)
        ga, gn = _GN.search(pa), _GN.search(pn)
        if ln[0] in _SKIP_NOUN or _common(ln):   # common gender (ὁ/ἡ αἴξ): the noun follows its context, not the reverse
            continue
        if not (pn.startswith('noun') and ln[2] == 'noun' and ca and cn and ca.group(0) == cn.group(0) and ga and gn):
            continue
        tgt = _head_gender(ln) or (gn.group(1) if gn.group(1) != 'common' else None)
        if not tgt or tgt == ga.group(1) or tgt not in _AMB[a]:
            continue
        later = any(P[W[j][2]][0].startswith(('noun', 'adjective')) and ca.group(0) in P[W[j][2]][0] and ga.group(1) in P[W[j][2]][0]
                    for j in range(i + 2, min(len(W), i + 6)))
        if later:
            continue
        en2 = pa.replace(ga.group(1), tgt)
        ru2 = P[W[i][2]][1].replace(_GR.get(ga.group(1), '@'), _GR[tgt])
        W[i][2] = _pidx(d, en2, ru2)
        if gn.group(1) != tgt:   # the noun's own label disagrees with its dictionary gender too (ἐλαιῶν)
            nx[2] = _pidx(d, pn.replace(gn.group(1), tgt), P[nx[2]][1].replace(_GR.get(gn.group(1), '@'), _GR[tgt]))
        n += 1
    if n:
        json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
        print(os.path.basename(f), 'article gender', n)

# ---------- glosses that depend on the text (Κῦρος in the Cyropaedia is Cyrus the Great) ----------
_TG = json.load(open(os.path.join(here, 'gloss_by_text.json'), encoding='utf-8'))
for f in sorted(glob.glob(os.path.join(here, '..', 'data', '*.json'))):
    name = os.path.basename(f)[:-5]
    rules = [v for k, v in _TG.items() if re.match(k, name)]
    if not rules:
        continue
    d = json.load(open(f, encoding='utf-8'))
    if 'L' not in d:
        continue
    for r in rules:
        for l in d['L']:
            if l[0] in r:
                l[3], l[4], l[6] = r[l[0]]
    json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))

for f in sorted(glob.glob(os.path.join(here, '..', 'data', '*.json'))):
    d = json.load(open(f, encoding='utf-8'))
    if 'P' not in d or 'W' not in d:
        continue
    for p in d['P']:
        g = parse_ka(p[0])
        if len(p) < 3:
            p.append(g)
        else:
            p[2] = g
    json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print(os.path.basename(f), 'parses', len(d['P']))

# ---------- ἥκιστα / ἧσσον are adverbs (the tagger sometimes calls ἥκιστα an adjective) ----------
for f in sorted(glob.glob(os.path.join(here, '..', 'data', '*.json'))):
    d = json.load(open(f, encoding='utf-8'))
    if 'P' not in d or 'W' not in d:
        continue
    n = 0
    for w in d['W']:
        if unicodedata.normalize('NFC', w[0]).lower() in ('ἥκιστα', 'ἥκιστ’') and d['P'][w[2]][0].startswith('adjective'):
            w[2] = _pidx(d, 'adverb (superlative)'); n += 1
    if n:
        json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
        print(os.path.basename(f), 'ἥκιστα → adverb', n)

# ---------- πρῶτος is the superlative of πρότερος (the tagger sometimes marks it "comparative") ----------
for f in sorted(glob.glob(os.path.join(here, '..', 'data', '*.json'))):
    d = json.load(open(f, encoding='utf-8'))
    if 'P' not in d or 'W' not in d:
        continue
    n = 0
    for w in d['W']:
        p = d['P'][w[2]][0]
        if _plain(w[0]).startswith('πρωτ') and p.endswith('(comparative)'):
            w[2] = _pidx(d, p.replace('(comparative)', '(superlative)')); n += 1
    if n:
        json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
        print(os.path.basename(f), 'πρῶτος → superlative', n)

# ---------- ἔφην/ἔφασαν etc. are imperfects of φημί; ἁμαρτεῖν is an aorist infinitive ----------
_FORMFIX = {'ἔφασαν': ('aorist', 'imperfect'), 'ἔφαμεν': ('aorist', 'imperfect'), 'ἔφατε': ('aorist', 'imperfect'),
            'ἔφην': ('aorist', 'imperfect'), 'ἔφησθα': ('aorist', 'imperfect'), 'ἁμαρτεῖν': ('present', 'aorist')}
for f in sorted(glob.glob(os.path.join(here, '..', 'data', '*.json'))):
    d = json.load(open(f, encoding='utf-8'))
    if 'P' not in d or 'W' not in d:
        continue
    n = 0
    for w in d['W']:
        fx = _FORMFIX.get(unicodedata.normalize('NFC', w[0]).lower())
        p = d['P'][w[2]][0]
        if fx and p.startswith('verb: ' + fx[0] + ' '):
            w[2] = _pidx(d, p.replace('verb: ' + fx[0], 'verb: ' + fx[1], 1)); w[3] = _TN[fx[1]]; n += 1
    if n:
        json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
        print(os.path.basename(f), 'φημί/ἁμαρτεῖν tense', n)

# ---------- headword display / part of speech corrections (tools/lemma_attr_fixes.json) ----------
_AF = json.load(open(os.path.join(here, 'lemma_attr_fixes.json'), encoding='utf-8'))
for f in sorted(glob.glob(os.path.join(here, '..', 'data', '*.json'))):
    d = json.load(open(f, encoding='utf-8'))
    if 'L' not in d or 'W' not in d:
        continue
    n = 0
    for l in d['L']:
        fx = _AF.get(unicodedata.normalize('NFC', l[0]))
        if fx:
            if 'display' in fx and l[1] != fx['display']: l[1] = fx['display']; n += 1
            if 'pos' in fx and l[2] != fx['pos']: l[2] = fx['pos']; n += 1
    if n:
        json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
        print(os.path.basename(f), 'lemma display/pos', n)


# ---------- one analysis for one thing in every text ----------
# 1. voice: present/imperfect/perfect/pluperfect middle and passive forms are the same, so they are "middle/passive"
#    (some texts said "middle" for deponents, e.g. βούλομαι);
# 2. ἐγώ, σύ (and ἡμεῖς, ὑμεῖς, σφεῖς) have no gender: "personal pronoun: dative singular" (texts said masculine/common/none);
#    the masculine/feminine forms of τις, τίς are "common";
# 3. a noun or adjective token gets the part of speech of its lemma (οἱ πολέμιοι is an adjective used as a noun,
#    Θρᾷκες πελτασταί a noun in apposition); degrees of comparison stay adjectival.
_VOX = re.compile(r'^(verb: (?:present|imperfect|perfect|pluperfect)) middle (?!/)')
_PPR = {'ἐγώ', 'σύ', 'σφεῖς', 'ἡμεῖς', 'ὑμεῖς'}
_NOUNS = json.load(open(os.path.join(here, '..', 'data', 'nouns.json'), encoding='utf-8'))
_GNM = {'m': 'masculine', 'f': 'feminine', 'n': 'neuter'}
_RUG = re.compile(r'\s*(муж\. р\.|жен\. р\.|ср\. р\.|общ\. р\.|общий род)$')
def _pk(d, en_p, ru_hint=None):
    for i, p in enumerate(d['P']):
        if p[0] == en_p:
            return i
    r = _PRU.get(en_p) or ru_hint
    if r is None:
        try:
            r = _ru_verb(en_p)
        except Exception:
            return None
    d['P'].append([en_p, r, parse_ka(en_p)])
    return len(d['P']) - 1
for f in sorted(glob.glob(os.path.join(here, '..', 'data', '*.json'))):
    d = json.load(open(f, encoding='utf-8'))
    if 'W' not in d or 'P' not in d:
        continue
    for p in d['P']:
        _PRU.setdefault(p[0], p[1])
for f in sorted(glob.glob(os.path.join(here, '..', 'data', '*.json'))):
    d = json.load(open(f, encoding='utf-8'))
    if 'W' not in d or 'P' not in d:
        continue
    n = [0, 0, 0]
    for w in d['W']:
        L, P = d['L'][w[1]], d['P'][w[2]]
        p = P[0]
        pre = ''
        if p.startswith('crasis of ') and ' · ' in p:   # κἀγώ, ἐγᾦμαι: the rules apply to the part after the dot
            pre, p = p.split(' · ', 1)
            pre += ' · '
        if _VOX.match(p):
            q = _VOX.sub(r'\1 middle/passive ', p)
            k = _pk(d, pre + q, P[1].replace('средний залог', 'средне-страдательный залог').replace('сред. залога', 'средне-страд. залога'))
            if k is not None:
                w[2] = k; n[0] += 1
        elif L[0] in ('τις', 'τίς') and re.match(r'(indefinite|interrogative) pronoun: \w+ (singular|plural) (masculine|feminine)$', p):
            # τις, τινός, τινί, τινά, τινές … are one form for both genders ("common"), as most texts already say
            q = p.rsplit(' ', 1)[0] + ' common'
            k = _pk(d, pre + q, re.sub(r'(муж|жен)\. р\.$', 'общ. р.', P[1]))
            if k is not None:
                w[2] = k; n[1] += 1
        elif L[0] in _PPR and re.match(r'personal pronoun: \w+ (singular|plural|dual) (masculine|feminine|neuter|common)$', p):
            q = p.rsplit(' ', 1)[0]
            k = _pk(d, pre + q, _RUG.sub('', P[1]))
            if k is not None:
                w[2] = k; n[1] += 1
        elif L[2] in ('noun', 'adjective') and re.match(r'(noun|adjective): ', p):
            other = 'adjective' if L[2] == 'noun' else 'noun'
            # an adjectival token of a noun lemma becomes a noun only in the noun's own gender
            # (Θρᾷκες πελτασταί; but neuter αἰχμάλωτα, δοῦλα, ἀδελφά stay adjectives)
            ok = other == 'noun' or any(p.endswith(' ' + _GNM[c]) for c in _NOUNS.get(L[0], [0, 0, ''])[2] if c in _GNM)
            if ok and p.startswith(other + ': ') and not (other == 'adjective' and '(' in p):
                q = L[2] + p[len(other):]
                rh = P[1].replace('прилагательное', 'существительное', 1) if L[2] == 'noun' else P[1].replace('существительное', 'прилагательное', 1)
                k = _pk(d, pre + q, rh)
                if k is not None:
                    w[2] = k; n[2] += 1
    if any(n):
        for p in d['P']:
            if len(p) < 3:
                p.append(parse_ka(p[0]))
        json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
        print(os.path.basename(f), 'voice / pronoun gender / noun-adjective parses', n)

# ---------- case governed by prepositions with several cases (card mark "← here") ----------
import prep_cases
prep_cases.run()

# ---------- morphological lemma vs. main dictionary entry: εἶμι forms (tools/lemma_entries.py, EDITORIAL.md) ----------
import lemma_entries
_ALLE = {}
for f in sorted(glob.glob(os.path.join(here, '..', 'data', '*.json'))):
    d = json.load(open(f, encoding='utf-8'))
    if isinstance(d, dict):
        for l in d.get('L', []):
            k = unicodedata.normalize('NFC', l[0])
            if l[5] and not k.endswith(lemma_entries.TAG) and (k not in _ALLE or not all(_ALLE[k][j] for j in (3, 4, 6))):
                _ALLE[k] = l
_gl = lambda k: ([_ALLE[k][1], _ALLE[k][2], _ALLE[k][3], _ALLE[k][4], _ALLE[k][6]] if k in _ALLE else None)
_ie = 0
for f in sorted(glob.glob(os.path.join(here, '..', 'data', '*.json'))):
    d = json.load(open(f, encoding='utf-8'))
    if not isinstance(d, dict) or 'W' not in d or 'pages' not in d:
        continue
    before = json.dumps(d['L'], ensure_ascii=False)
    n = lemma_entries.apply(d, _gl)
    lemma_entries.recount(d)
    if n or json.dumps(d['L'], ensure_ascii=False) != before:
        json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    _ie += n
print('εἶμι forms linked to their ἔρχομαι main entry', _ie)

# ---------- gender of a common-gender noun (ὁ/ἡ αἴξ, βοῦς, ἔλαφος …) from its context ----------
# After the individual decisions: the noun takes the gender of a definite article right before it, or else of the
# nearest article / adjective / participle in the same case and number within 4 words after it (τῶν αἰγῶν τὰς πολλάς).
# No gender is assumed where the context does not show one.
_GRU = {'masculine': 'муж. р.', 'feminine': 'жен. р.'}
def _cn_g(p):
    m = re.search(r'(nominative|genitive|dative|accusative|vocative) (singular|plural|dual)', p); g = re.search(r'\b(masculine|feminine)\b', p)
    return (m.group(0) if m else None), (g.group(1) if g else None)
_cg = 0
for f in sorted(glob.glob(os.path.join(here, '..', 'data', '*.json'))):
    d = json.load(open(f, encoding='utf-8'))
    if not isinstance(d, dict) or 'W' not in d or 'P' not in d: continue
    W, L, P = d['W'], d['L'], d['P']; n = 0
    for i, w in enumerate(W):
        pn = P[w[2]][0] if w[2] is not None else ''
        if not pn.startswith('noun:') or L[w[1]][2] != 'noun' or not _common(L[w[1]]): continue
        cn, gn = _cn_g(pn)
        if not cn: continue
        tgt = None
        if i and W[i - 1][2] is not None and P[W[i - 1][2]][0].startswith('definite article'):
            ca, ga = _cn_g(P[W[i - 1][2]][0])
            if ca == cn: tgt = ga
        if not tgt:
            for j in range(i + 1, min(len(W), i + 5)):
                pj = P[W[j][2]][0] if W[j][2] is not None else ''
                if pj.startswith(('definite article', 'adjective', 'verb: ')) and ('participle' in pj or not pj.startswith('verb')):
                    cj, gj = _cn_g(pj)
                    if cj == cn and gj: tgt = gj; break
        if tgt and gn != tgt:
            en2 = re.sub(r'\b(masculine|feminine|common)\b', tgt, pn) if gn or 'common' in pn else pn + ' ' + tgt
            ru2 = re.sub(r'(муж|жен|общ)\. р\.', _GRU[tgt], P[w[2]][1])
            w[2] = _pidx(d, en2, ru2); n += 1
    if n:
        for p_ in d['P']:
            if len(p_) < 3: p_.append(parse_ka(p_[0]))
        json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':')); _cg += n
print('common-gender nouns given the gender of their context', _cg)

# ---------- individual decisions take priority over the site-wide rules above (tools/token_select.py: equivalent) ----------
_apply_token_fixes(final=True)

# ---------- degrees by rule (owner, 25 December 2026; EDITORIAL.md §16; Smyth 320): every πρῶτος is a superlative, also as "first" and as adverb; ὕστατος is a headword of its own, as πρῶτος beside πρότερος ----------
for f in sorted(glob.glob(os.path.join(here, '..', 'data', '*.json'))):
    d = json.load(open(f, encoding='utf-8'))
    if 'P' not in d or 'W' not in d or 'L' not in d: continue
    n = m = 0; ix = {unicodedata.normalize('NFC', l[0]): i for i, l in enumerate(d['L'])}
    for w in d['W']:
        if w[1] is None or w[2] is None: continue
        l, p = unicodedata.normalize('NFC', d['L'][w[1]][0]), d['P'][w[2]][0]
        if l == 'πρῶτος' and re.search(r'(^|· )(adverb$|adjective: )', p) and '(' not in p.replace('(dualis)', ''): w[2] = _pidx(d, p + ' (superlative)'); n += 1
        if l == 'ὕστερος' and _plain(w[0]).startswith('υστατ'):
            if 'ὕστατος' not in ix: src = _ALL['ὕστατος']; d['L'].append(list(src[:5]) + [0] + list(src[6:])); ix['ὕστατος'] = len(d['L']) - 1
            w[1] = ix['ὕστατος']; m += 1
    if not n and not m: continue
    cnt = collections.Counter(w[1] for w in d['W'])
    for i, l in enumerate(d['L']): l[5] = cnt.get(i, 0)
    for p_ in d['P']:
        if len(p_) < 3: p_.append(parse_ka(p_[0]))
    json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':')); print(os.path.basename(f), 'πρῶτος (superlative)', n, 'ὕστατος', m)

# ---------- meanings that hold for one text only (tools/text_glosses.tsv: text|lemma|en|ru|ka) ----------
# The same word can be a technical term in one dialogue (Prm.: οὐσία 'being', ἄπειρος 'unlimited'); the entry of the
# other texts and of the lexicon stays as it is.
_tg = {}
for line in open(os.path.join(here, 'text_glosses.tsv'), encoding='utf-8'):
    if line.startswith('#') or not line.strip(): continue
    c = [unicodedata.normalize('NFC', x) for x in line.rstrip('\n').split('|')]
    _tg.setdefault(c[0], {})[c[1]] = c[2:5]
for t, g in _tg.items():
    f = os.path.join(here, '..', 'data', t + '.json')
    if not os.path.exists(f): continue
    d = json.load(open(f, encoding='utf-8')); hit = set()
    for l in d['L']:
        if l[0] in g:
            l[3], l[4] = g[l[0]][0], g[l[0]][1]; hit.add(l[0])
            if len(l) > 6: l[6] = g[l[0]][2]
            else: l.append(g[l[0]][2])
    for k in set(g) - hit: print('text gloss: no such lemma', t, k)
    json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('text glosses', t, len(hit))

# syntax marks for the study texts (no treebank): rule-based, rebuilt after every change
import constructions_rules
for _t in constructions_rules.TEXTS:
    constructions_rules.run(os.path.join(here, '..', 'data', _t + '.json'))

# syntax marks of words put back into a published text (tools/syntax_marks.tsv)
for _t in sorted({l.split('|')[0] for l in open(os.path.join(here, 'syntax_marks.tsv'), encoding='utf-8') if l.strip() and l[0] != '#'}):
    _f = os.path.join(here, '..', 'data', _t + '.json'); _d = json.load(open(_f, encoding='utf-8')); print('syntax marks', _t, add_marks(_t, _d))
    json.dump(_d, open(_f, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
