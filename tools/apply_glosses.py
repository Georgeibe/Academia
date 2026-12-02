#!/usr/bin/env python3
"""Inject Georgian glosses (tools/gloss_ka.json), Russian gloss corrections
(tools/gloss_ru_fixes.json) and English gloss corrections (tools/gloss_en_fixes.json)
into the lemma tables of data/*.json. Also shows GLAUx's gap marker "G?" as "[…]".

L entry: [lemma, display, pos, glossEN, glossRU, count, glossKA]
Run after export_site.py:  python3 tools/apply_glosses.py
"""
import json, glob, os
here = os.path.dirname(os.path.abspath(__file__))
ka = json.load(open(os.path.join(here, 'gloss_ka.json'), encoding='utf-8'))
ru = json.load(open(os.path.join(here, 'gloss_ru_fixes.json'), encoding='utf-8'))
en = json.load(open(os.path.join(here, 'gloss_en_fixes.json'), encoding='utf-8'))
for f in sorted(glob.glob(os.path.join(here, '..', 'data', '*.json'))):
    d = json.load(open(f, encoding='utf-8'))
    if 'L' not in d:
        continue
    nka = nru = 0
    for w in d['W']:
        if w[0] == 'G?':
            w[0] = '[…]'
    for pg in d['pages']:
        for sec in pg[1]:
            if 'G?' in sec[1]:
                sec[1] = sec[1].replace('G?', '[…]')
    for l in d['L']:
        if l[0] in en:
            l[3] = en[l[0]]
        if l[0] in ru and l[4] != ru[l[0]]:
            l[4] = ru[l[0]]; nru += 1
        g = ka.get(l[0], '')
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
    if 'L' not in d:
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
    if 'L' not in d or 'P' not in d:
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
       'interrogative pronoun': 'კითხვითი ნაცვალსახელი', 'indefinite pronoun': 'განუსაზღვრელობითი ნაცვალსახელი'}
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

for f in sorted(glob.glob(os.path.join(here, '..', 'data', '*.json'))):
    d = json.load(open(f, encoding='utf-8'))
    if 'P' not in d:
        continue
    for p in d['P']:
        g = parse_ka(p[0])
        if len(p) < 3:
            p.append(g)
        else:
            p[2] = g
    json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print(os.path.basename(f), 'parses', len(d['P']))
