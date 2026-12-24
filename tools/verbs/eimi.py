#!/usr/bin/env python3
"""The present system of εἶμι "go" and of its compounds on this site, by the paradigm of Smyth 773-775 (Attic): it has no other tense and no middle.
Never the forms of εἰμί "be" (EDITORIAL.md 1): the tables stand under the keys of the site's lemmas, "εἶμι" and "ἄπειμι (εἶμι)".
apply_hand.py writes them as by-forms (byforms.tsv) of the ἔρχομαι verb the lemma leads to; a compound with no such verb in the lexicon has its table alone.
Compounds (Smyth 773 b): the infinitive and the participle keep the accent of the simple verb, the past tense cannot throw it back beyond the augment, the rest is recessive.
The 1st singular ἰοίην beside ἴοιμι (773) in the compounds too: ἐπιοίην.
Not given: ᾔειμεν, ᾔειτε (not classical, 775), ἴτωσαν except for the simple verb (rare, 773 a). The participle belongs to the ἔρχομαι verb's own tables (ptc_att.py)."""
import os, sys, unicodedata as U
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
TAG = ' (εἶμι)'
MAIN = {'εἶμι': 'ἔρχομαι', 'ἄπειμι': 'ἀπέρχομαι', 'πρόσειμι': 'προσέρχομαι', 'εἴσειμι': 'εἰσέρχομαι', 'ἔξειμι': 'ἐξέρχομαι', 'πρόειμι': 'προέρχομαι', 'ἔπειμι': 'ἐπέρχομαι', 'πάρειμι': 'παρέρχομαι',
        'περίειμι': 'περιέρχομαι', 'διέξειμι': 'διεξέρχομαι', 'μέτειμι': 'μετέρχομαι', 'δίειμι': 'διέρχομαι', 'σύνειμι': 'συνέρχομαι', 'ἐπάνειμι': 'ἐπανέρχομαι', 'ἐπέξειμι': 'ἐπεξέρχομαι',
        'ἐπιπάρειμι': 'ἐπιπαρέρχομαι', 'ὑπέξειμι': 'ὑπεξέρχομαι', 'ἀντέξειμι': 'ἀντεξέρχομαι', 'κάτειμι': 'κατέρχομαι', 'συνέξειμι': 'συνεξέρχομαι', 'ἀντεπέξειμι': 'ἀντεπεξέρχομαι',
        'συνδιέξειμι': 'συνδιεξέρχομαι', 'ἄνειμι': 'ἀνέρχομαι', 'ἀντιπρόσειμι': None, 'ἀντιπάρειμι': None, 'συνάπειμι': None}
SIMPLE = {'pia': 'εἶμι|εἶ|εἶσι|ἴμεν|ἴτε|ἴασι', 'psa': 'ἴω|ἴῃς|ἴῃ|ἴωμεν|ἴητε|ἴωσι', 'poa': 'ἴοιμι/ἰοίην|ἴοις|ἴοι|ἴοιμεν|ἴοιτε|ἴοιεν', 'pma': '|ἴθι|ἴτω||ἴτε|ἰόντων/ἴτωσαν',
          'iia': 'ᾖα/ᾔειν|ᾔεισθα/ᾔεις|ᾔειν/ᾔει|ᾖμεν|ᾖτε|ᾖσαν/ᾔεσαν', 'pna': 'ἰέναι'}
ACC = '\u0301\u0342\u0300'; BR = '\u0313\u0314'
nfc = lambda s: U.normalize('NFC', s); drop = lambda s, marks: nfc(''.join(c for c in U.normalize('NFD', s) if c not in marks))
def compound(prefix, form, keep, optlong=False):
    """prefix without accent: ἀπ, προ, δι. keep = the accent stays where the simple verb has it"""
    from gen import rec
    f = drop(form, BR)
    if U.normalize('NFD', f)[0] == 'ι' and prefix.endswith('προ'): f = nfc(U.normalize('NFD', f)[0] + '\u0308' + U.normalize('NFD', f)[1:])     # προϊέναι, not a diphthong
    return prefix + f if keep else rec(prefix + drop(f, ACC), optlong)
def table(lemma):
    """{group: cells} for εἶμι or a compound, spelt as the lemma without its tag"""
    if lemma == 'εἶμι': return dict(SIMPLE)
    p = drop(lemma, ACC); assert p.endswith('ειμι'); p = p[:-4]; T = {}
    for g, cells in SIMPLE.items():
        T[g] = '|'.join('/'.join(compound(p, f, g in ('pna', 'iia') or f in ('ἰόντων', 'ἰοίην'), g == 'poa') for f in c.split('/') if f != 'ἴτωσαν') if c else '' for c in cells.split('|'))
    return T
def rows():
    """(main verb or '-', key of the table, heading, group, cells, reference), as the lines of byforms.tsv"""
    for l, m in MAIN.items():
        for g, c in table(l).items(): yield m or '-', l if l == 'εἶμι' else l + TAG, l, g, c, 'Smyth 773-775'
if __name__ == '__main__':
    for r in rows(): print('\t'.join(r))
