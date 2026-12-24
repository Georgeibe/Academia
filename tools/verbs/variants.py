#!/usr/bin/env python3
"""The second endings of the Attic optative (Smyth 393, 460, 668), made by rule from the form the table has, never taken from the corpus as they stand:
  1st aorist active      -ειας -ειε(ν) -ειαν         and -αις -αι -αιεν
  contracted -οιη-, -ῳη- -οίην -οίης -οίη, -ῴην …    and -οῖμι -οῖς -οῖ, -ῷμι …      not in verbs in -μι (460 c: διδοίην only)
  plural                 -οῖμεν -οῖτε -οῖεν (-ῷ-, -εῖ-, -αῖ-)   and -οίημεν -οίητε -οίησαν …
apply_hand.py writes such a form beside the other one only where the verb has it in this very cell, in the texts of the site (the card's lemma and parse) or in the corpus:
the rare forms of verbs that do not show them would only fill the table."""
import re, unicodedata as U
nfc = lambda s: U.normalize('NFC', s)
def pairs():
    for a, b in (('ειας', 'αις'), ('ειε', 'αι'), ('ειεν', 'αι'), ('ειαν', 'αιεν')): yield 'aoa', a, b
    for v in ('οί', 'ῴ'):
        c = {'οί': 'οῖ', 'ῴ': 'ῷ'}[v]
        for g in ('poa', 'foa'):
            for a, b in ((v + 'ην', c + 'μι'), (v + 'ης', c + 'ς'), (v + 'η', c)): yield g, a, b
    for v, c in (('οί', 'οῖ'), ('ῴ', 'ῷ'), ('εί', 'εῖ'), ('αί', 'αῖ')):
        for g in ('poa', 'foa', 'aoa', 'aop'):
            for a, b in (('ημεν', 'μεν'), ('ητε', 'τε'), ('ησαν', 'εν')): yield g, v + a, c + b
PAIRS = {}
for g, a, b in pairs(): PAIRS.setdefault(g, []).append((nfc(a), nfc(b)))
def alternatives(form, group, lemma=''):
    """the other forms of the same cell, by the rules above"""
    f = nfc(form); out = []
    for a, b in PAIRS.get(group, ()):
        if a[-1] in 'νςη' and len(a) <= 4 and group in ('poa', 'foa') and lemma.endswith('μι') and a[-2:] in ('ην', 'ης', 'ίη', 'ῴη'): continue
        for x, y in ((a, b), (b, a)):
            if x == 'ειεν' or y == 'ειεν': continue
            if f.endswith(x) and len(f) > len(x): out.append(f[:-len(x)] + y)
    return [o for i, o in enumerate(out) if o != f and o not in out[:i]]
