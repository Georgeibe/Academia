#!/usr/bin/env python3
"""Translations against the Greek, section by section, where no speaker labels help (Xenophon, narrated Plato). For every language.
Anchors are things that must reappear: proper names (stem of the meaning on the card), negation, length.

  cut        a name of this Greek section stands in the translation of the neighbouring section, whose Greek lacks it: the cut is off
  name       a name of the Greek is in none of the three sections (often a pronoun, or something left out)
  othername  a name the Greek has neither here nor next door, while a name of the Greek is missing: wrong person?
  negation   the Greek section is negated, the translation has no negative word at all
  length     much shorter or longer than this language usually is for so many Greek words: omission, addition, or a cut
  balance    shorter than usual while a neighbouring section is longer: a phrase may stand on the wrong side of the cut
  empty / script   empty section / letters of another alphabet inside a word

A LIST OF SUSPECTS, NOT A CHECK OF THE TRANSLATION. It sees no wrong verb, no swapped comparison, no opposite adjective
("heavier" for "lighter"). "0 items" never means the translation is right: that takes reading every section beside the Greek.
Measured on 185 cuts moved by one sentence on purpose (Smp., Cyr. I, Mem. I): it pointed at 108 (58 %). It misses four in ten.
usage: tr_anchor.py TEXT [lang …]     ITEM<TAB>id<TAB>tr:LANG:KEY<TAB>description, then CHECKED<TAB>sections. Changes nothing."""
import json, math, os, re, statistics as st, sys, unicodedata as U
ROOT = os.environ.get('ANAGNOSIS_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GCOL = {'en': 3, 'ru': 4, 'ru2': 4, 'ka': 6}
NEG_G = re.compile(r'^(οὐ|οὐδέ|οὔτε|οὐδείς|οὐδέν|οὐκέτι|οὔπω|οὐδέποτε|οὐδεπώποτε|οὐπώποτε|μή|μηδέ|μήτε|μηδείς|μηδέν|μηκέτι|μήποτε|οὐδαμοῦ|οὐδαμῶς|οὔκουν)$')
NEG = {'en': r"\b(not|no|nor|never|none|nothing|nobody|neither|without|cannot|unable|refus\w*|fail\w*|lest|un\w+|in\w+|im\w+|\w+less|hardly|scarcely|few|\w+n[’']t)\b",
       'ru': r'(\bне|\bни|\bнет|\bнель|\bбез|\bбес|\bникто|\bничто|\bвряд|\bедва|\bотказ|\bотриц)', 'ka': r'(არ|ვერ|ნუ|უ[ა-ჰ]+ო|გარეშე)'}
NEG['ru2'] = NEG['ru']
def fold(s): return ''.join(c for c in U.normalize('NFD', s.lower().replace('ё', 'е')) if not U.combining(c) or c == '̆')
def stem(gloss, pos=''):
    """first word of the meaning, cut to its stable part: Мелет (обвинитель) → мелет; Сократ → сокра"""
    m = re.match(r'[^\W\d_]+', fold(re.sub(r'^\W+', '', gloss or ''))); w = m.group(0) if m else ''
    return w[:4 if pos == 'adjective' else max(4, min(5, len(w) - 1))] if len(w) >= 4 else ''     # афинский / афиняне
def keys(d):
    out = []
    for p, ss in d['pages']:
        for s in ss: out.append((s, [f"{p}{'abcde'[s[0] - 1]}" if d.get('scheme') == 'stephanus' and isinstance(s[0], int) and s[0] <= 5 else f'{p}.{s[0]}', f'{p}.{s[0]}']))
    return out
def check(text, langs=None):
    d = json.load(open(os.path.join(ROOT, 'data', text + '.json'), encoding='utf8')); L, W = d['L'], d['W']; K = keys(d); items = []
    m = re.search(r'-(\d+)$', text); pre = m.group(1) + ':' if m else ''
    tr = {l: t for l, t in (d.get('tr') or {}).items() if t and l in GCOL and (not langs or l in langs)}
    if not tr: return None, 0
    lem = [[L[W[i][1]] for i in range(s[2][0] - 1, s[2][1])] for s, _ in K]
    for lang, T in tr.items():
        base = 'ru' if lang.startswith('ru') else lang
        tx = [next((T[k] for k in ks if k in T), '') for _, ks in K]; low = [fold(x) for x in tx]
        key = [next((k for k in ks if k in T), ks[0]) for _, ks in K]
        names = [{l[0]: stem(l[GCOL[lang]], l[2]) for l in ls if l[0][:1].isupper() and len(l) > GCOL[lang] and stem(l[GCOL[lang]])} for ls in lem]
        has = lambda i, s: 0 <= i < len(low) and bool(re.search(r'(?<![^\W\d_])' + re.escape(s), low[i]))
        # an anchor that this translator usually does not render by this word is no anchor (Κῦρος → "the prince")
        seen, total = {}, {}
        for i, N in enumerate(names):
            for l, s in N.items(): total[l] = total.get(l, 0) + 1; seen[l] = seen.get(l, 0) + (has(i, s) or has(i - 1, s) or has(i + 1, s))
        good = {l for l in total if seen[l] >= 0.5 * total[l] or total[l] == 1}
        allst = {l: s for N in names for l, s in N.items() if l in good}
        ratio = [math.log(len(t.split()) / len(ls)) if t.strip() and len(ls) >= 5 else None for t, ls in zip(tx, lem)]; R = [r for r in ratio if r is not None]
        med = st.median(R) if R else 0; mad = max(0.12, 1.4826 * st.median([abs(r - med) for r in R])) if R else 1
        def hit(kind, i, tag, what): items.append((f'tr:{text}:{kind}:{lang}:{key[i]}' + (f':{tag}' if tag else ''), f'tr:{pre}{lang}:{key[i]}', f'{kind}: {what}'))
        for i, N in enumerate(names):
            if not tx[i].strip(): hit('empty', i, '', 'no translation of this section'); continue
            miss = []
            for l, s in N.items():
                if l not in good or has(i, s): continue
                j = next((j for j in (i + 1, i - 1) if has(j, s) and 0 <= j < len(names) and l not in names[j]), None)
                if j is not None: hit('cut', i, l, f'{l} is in the Greek here, "{s}…" stands in the translation of {key[j]}')
                elif not has(i + 1, s) and not has(i - 1, s): miss.append(l); hit('name', i, l, f'{l} ("{s}…") is not in the translation here or next door')
            if miss:
                near = {s for j in (i - 1, i, i + 1) if 0 <= j < len(names) for s in names[j].values()}
                for l, s in allst.items():
                    if s not in near and has(i, s): hit('othername', i, l, f'"{s}…" ({l}) is in the translation, the Greek has {", ".join(miss)}')
            if any(NEG_G.match(l[0]) for l in lem[i]) and not re.search(NEG[lang], low[i] if base != 'ka' else tx[i]): hit('negation', i, '', 'the Greek is negated, the translation has no negative word')
            if ratio[i] is not None and abs(ratio[i] - med) > max(0.45, 3 * mad): hit('length', i, '', f'{len(tx[i].split())} words for {len(lem[i])} Greek words; usual here: {round(len(lem[i]) * math.exp(med))}')
            z = lambda j: (ratio[j] - med) / mad if 0 <= j < len(ratio) and ratio[j] is not None else 0
            for j in (i + 1, i - 1):          # short here, long next door: a phrase of this section may stand there
                if z(i) < -1.2 and z(j) > 1.2 and abs(z(i)) + z(j) > 3: hit('balance', i, key[j] if 0 <= j < len(key) else '', f'shorter than usual while {key[j]} is longer: is a phrase of this section there?')
            bad = [w for w in re.findall(r'[^\W\d_]+', tx[i]) if len({'L' if 'LATIN' in U.name(c, '') else 'C' if 'CYRILLIC' in U.name(c, '') else 'G' if 'GEORGIAN' in U.name(c, '') else 'E' if 'GREEK' in U.name(c, '') else '?' for c in w}) > 1]
            if bad: hit('script', i, '', 'mixed alphabets in: ' + ', '.join(bad[:4]))
    return items, len(K)
if __name__ == '__main__':
    if len(sys.argv) < 2: sys.exit(__doc__)
    items, n = check(sys.argv[1], sys.argv[2:])
    if items is None: print(f'{sys.argv[1]}: no translation to check'); sys.exit(1)
    for it in items: print('ITEM\t' + '\t'.join(it))
    print(f'suspects only, not a check of the translation: {len(items)}'); print(f'CHECKED\t{n}')
