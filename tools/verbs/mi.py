#!/usr/bin/env python3
"""The paradigms of the verbs in -μι and of their compounds, from the tables of Smyth: τίθημι, ἵστημι, δίδωμι (416, 417, synopses at 418), verbs in -νυμι, present system (418), ἵημι (777), compounds of εἰμί "be" (768; εἶμι "go": eimi.py).
build_all.py guesses such verbs from the corpus and mixed their stems (*καταστῆσαι alone, ἄπεισι under ἄπειμι "be away"). Here every group is the model's; apply_hand.py writes them before hand_groups.tsv.
Compounds: the preposition in the shape the simple form asks for (ἀφ-ίστημι, ἀπ-έστησα, ἀπο-στῆσαι); the accent of the simple form, but recessive in the imperative, not beyond the last syllable of the preposition
(426 b, c: ἀπόδος, προδοῦ but ἀπόδου), and in the present of εἰμί (ἄπεστι). Two forms of one cell: '/' (Smyth gives both); forms marked "?" are second forms that a verb shows only if it has them in the texts.
The participles are not here (ptc_fix.tsv, ptc_att.py)."""
import os, re, sys, unicodedata as U
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
nfc = lambda s: U.normalize('NFC', s); nfd = lambda s: U.normalize('NFD', s); BR = '\u0313\u0314'; ACC = '\u0301\u0342\u0300'
drop = lambda s, m: nfc(''.join(c for c in nfd(s) if c not in m))
def fut(A, N):
    """regular future active and middle: A = stem with its accent, N = without"""
    return {'fia': f'{A}ω|{A}εις|{A}ει|{A}ομεν|{A}ετε|{A}ουσι', 'foa': f'{A}οιμι|{A}οις|{A}οι|{A}οιμεν|{A}οιτε|{A}οιεν', 'fna': f'{A}ειν',
            'fim': f'{A}ομαι|{A}ῃ|{A}εται|{N}όμεθα|{A}εσθε|{A}ονται', 'fom': f'{N}οίμην|{A}οιο|{A}οιτο|{N}οίμεθα|{A}οισθε|{A}οιντο', 'fnm': f'{A}εσθαι'}
def passive(aug, st):
    """aorist passive ἐτέθην and future passive τεθήσομαι: st = τεθ; augA with its accent"""
    P = {'aip': '|'.join(aug + e for e in ('ην', 'ης', 'η', 'ημεν', 'ητε', 'ησαν')), 'asp': '|'.join(st + e for e in ('ῶ', 'ῇς', 'ῇ', 'ῶμεν', 'ῆτε', 'ῶσι')),
         'aop': '|'.join(st + e for e in ('είην', 'είης', 'είη', 'εῖμεν', 'εῖτε', 'εῖεν')), 'anp': st + 'ῆναι', 'fip': '|'.join(st + e for e in ('ήσομαι', 'ήσῃ', 'ήσεται', 'ησόμεθα', 'ήσεσθε', 'ήσονται')), 'fnp': st + 'ήσεσθαι',
         'fop': '|'.join(st + e for e in ('ησοίμην', 'ήσοιο', 'ήσοιτο', 'ησοίμεθα', 'ήσοισθε', 'ήσοιντο'))}
    acc = lambda s: nfc(re.sub('([εαο])(?!.*[εαο])', lambda m: m[1] + '\u0301', s)); P['amp'] = f'|{acc(st)}ητι|{st}ήτω||{acc(st)}ητε|{st}έντων'
    return P
TI = {'pia': 'τίθημι|τίθης/?τιθεῖς|τίθησι|τίθεμεν|τίθετε|τιθέασι', 'psa': 'τιθῶ|τιθῇς|τιθῇ|τιθῶμεν|τιθῆτε|τιθῶσι', 'poa': 'τιθείην|τιθείης|τιθείη|τιθεῖμεν|τιθεῖτε|τιθεῖεν', 'pma': '|τίθει|τιθέτω||τίθετε|τιθέντων/?τιθέτωσαν', 'pna': 'τιθέναι',
      'iia': 'ἐτίθην|ἐτίθεις|ἐτίθει|ἐτίθεμεν|ἐτίθετε|ἐτίθεσαν', 'pim': 'τίθεμαι|τίθεσαι|τίθεται|τιθέμεθα|τίθεσθε|τίθενται', 'psm': 'τιθῶμαι|τιθῇ|τιθῆται|τιθώμεθα|τιθῆσθε|τιθῶνται',
      'pom': 'τιθείμην|τιθεῖο|τιθεῖτο/?τιθοῖτο|τιθείμεθα/?τιθοίμεθα|τιθεῖσθε/?τιθοῖσθε|τιθεῖντο/?τιθοῖντο', 'pmm': '|τίθεσο|τιθέσθω||τίθεσθε|τιθέσθων', 'pnm': 'τίθεσθαι', 'iim': 'ἐτιθέμην|ἐτίθεσο|ἐτίθετο|ἐτιθέμεθα|ἐτίθεσθε|ἐτίθεντο',
      'aia': 'ἔθηκα|ἔθηκας|ἔθηκε|ἔθεμεν/?ἐθήκαμεν|ἔθετε/?ἐθήκατε|ἔθεσαν/?ἔθηκαν', 'asa': 'θῶ|θῇς|θῇ|θῶμεν|θῆτε|θῶσι', 'aoa': 'θείην|θείης|θείη|θεῖμεν|θεῖτε|θεῖεν', 'ama': '|θές|θέτω||θέτε|θέντων/?θέτωσαν', 'ana': 'θεῖναι',
      'aim': 'ἐθέμην|ἔθου|ἔθετο|ἐθέμεθα|ἔθεσθε|ἔθεντο', 'asm': 'θῶμαι|θῇ|θῆται|θώμεθα|θῆσθε|θῶνται', 'aom': 'θείμην|θεῖο|θεῖτο/?θοῖτο|θείμεθα/?θοίμεθα|θεῖσθε/?θοῖσθε|θεῖντο/?θοῖντο', 'amm': '|θοῦ|θέσθω||θέσθε|θέσθων', 'anm': 'θέσθαι',
      'ria': 'τέθηκα/?τέθεικα|τέθηκας/?τέθεικας|τέθηκε/?τέθεικε|τεθήκαμεν/?τεθείκαμεν|τεθήκατε/?τεθείκατε|τεθήκασι/?τεθείκασι', 'rna': 'τεθηκέναι/?τεθεικέναι', 'rim': 'τέθειμαι|τέθεισαι|τέθειται|τεθείμεθα|τέθεισθε|τέθεινται', 'rnm': 'τεθεῖσθαι', **fut('θήσ', 'θησ'), **passive('ἐτέθ', 'τεθ')}
IS = {'pia': 'ἵστημι|ἵστης|ἵστησι|ἵσταμεν|ἵστατε|ἱστᾶσι', 'psa': 'ἱστῶ|ἱστῇς|ἱστῇ|ἱστῶμεν|ἱστῆτε|ἱστῶσι', 'poa': 'ἱσταίην|ἱσταίης|ἱσταίη|ἱσταῖμεν|ἱσταῖτε|ἱσταῖεν', 'pma': '|ἵστη|ἱστάτω||ἵστατε|ἱστάντων', 'pna': 'ἱστάναι',
      'iia': 'ἵστην|ἵστης|ἵστη|ἵσταμεν|ἵστατε|ἵστασαν', 'pim': 'ἵσταμαι|ἵστασαι|ἵσταται|ἱστάμεθα|ἵστασθε|ἵστανται', 'psm': 'ἱστῶμαι|ἱστῇ|ἱστῆται|ἱστώμεθα|ἱστῆσθε|ἱστῶνται', 'pom': 'ἱσταίμην|ἱσταῖο|ἱσταῖτο|ἱσταίμεθα|ἱσταῖσθε|ἱσταῖντο',
      'pmm': '|ἵστασο|ἱστάσθω||ἵστασθε|ἱστάσθων', 'pnm': 'ἵστασθαι', 'iim': 'ἱστάμην|ἵστασο|ἵστατο|ἱστάμεθα|ἵστασθε|ἵσταντο',
      'aia': 'ἔστησα/ἔστην|ἔστησας/ἔστης|ἔστησε/ἔστη|ἐστήσαμεν/ἔστημεν|ἐστήσατε/ἔστητε|ἔστησαν', 'asa': 'στήσω/στῶ|στήσῃς/στῇς|στήσῃ/στῇ|στήσωμεν/στῶμεν|στήσητε/στῆτε|στήσωσι/στῶσι',
      'aoa': 'στήσαιμι/σταίην|στήσειας/σταίης|στήσειε/σταίη|στήσαιμεν/σταῖμεν|στήσαιτε/σταῖτε|στήσειαν/σταῖεν', 'ama': '|στῆσον/στῆθι|στησάτω/στήτω||στήσατε/στῆτε|στησάντων/στάντων', 'ana': 'στῆσαι/στῆναι',
      'aim': 'ἐστησάμην|ἐστήσω|ἐστήσατο|ἐστησάμεθα|ἐστήσασθε|ἐστήσαντο', 'asm': 'στήσωμαι|στήσῃ|στήσηται|στησώμεθα|στήσησθε|στήσωνται', 'aom': 'στησαίμην|στήσαιο|στήσαιτο|στησαίμεθα|στήσαισθε|στήσαιντο', 'amm': '|στῆσαι|στησάσθω||στήσασθε|στησάσθων', 'anm': 'στήσασθαι',
      'ria': 'ἕστηκα|ἕστηκας|ἕστηκε|ἑστήκαμεν/ἕσταμεν|ἑστήκατε/ἕστατε|ἑστήκασι/ἑστᾶσι', 'rsa': 'ἑστήκω/ἑστῶ|ἑστήκῃς/ἑστῇς|ἑστήκῃ/ἑστῇ|ἑστήκωμεν/ἑστῶμεν|ἑστήκητε/ἑστῆτε|ἑστήκωσι/ἑστῶσι', 'roa': 'ἑστήκοιμι/ἑσταίην|ἑστήκοις/ἑσταίης|ἑστήκοι/ἑσταίη|ἑστήκοιμεν/ἑσταῖμεν|ἑστήκοιτε/ἑσταῖτε|ἑστήκοιεν/ἑσταῖεν',
      'rma': '|ἕσταθι|ἑστάτω||ἕστατε|ἑστάντων', 'rna': 'ἑστηκέναι/ἑστάναι', 'lia': 'εἱστήκη|εἱστήκης|εἱστήκει|ἕσταμεν|ἕστατε|ἕστασαν/εἱστήκεσαν', **fut('στήσ', 'στησ'), **passive('ἐστάθ', 'σταθ')}
DI = {'pia': 'δίδωμι|δίδως|δίδωσι|δίδομεν|δίδοτε|διδόασι', 'psa': 'διδῶ|διδῷς|διδῷ|διδῶμεν|διδῶτε|διδῶσι', 'poa': 'διδοίην|διδοίης|διδοίη|διδοῖμεν|διδοῖτε|διδοῖεν', 'pma': '|δίδου|διδότω||δίδοτε|διδόντων/?διδότωσαν', 'pna': 'διδόναι',
      'iia': 'ἐδίδουν|ἐδίδους|ἐδίδου|ἐδίδομεν|ἐδίδοτε|ἐδίδοσαν', 'pim': 'δίδομαι|δίδοσαι|δίδοται|διδόμεθα|δίδοσθε|δίδονται', 'psm': 'διδῶμαι|διδῷ|διδῶται|διδώμεθα|διδῶσθε|διδῶνται', 'pom': 'διδοίμην|διδοῖο|διδοῖτο|διδοίμεθα|διδοῖσθε|διδοῖντο',
      'pmm': '|δίδοσο|διδόσθω||δίδοσθε|διδόσθων/?διδόσθωσαν', 'pnm': 'δίδοσθαι', 'iim': 'ἐδιδόμην|ἐδίδοσο|ἐδίδοτο|ἐδιδόμεθα|ἐδίδοσθε|ἐδίδοντο',
      'aia': 'ἔδωκα|ἔδωκας|ἔδωκε|ἔδομεν/?ἐδώκαμεν|ἔδοτε/?ἐδώκατε|ἔδοσαν/?ἔδωκαν', 'asa': 'δῶ|δῷς|δῷ|δῶμεν|δῶτε|δῶσι', 'aoa': 'δοίην|δοίης|δοίη|δοῖμεν|δοῖτε|δοῖεν', 'ama': '|δός|δότω||δότε|δόντων/?δότωσαν', 'ana': 'δοῦναι',
      'aim': 'ἐδόμην|ἔδου|ἔδοτο|ἐδόμεθα|ἔδοσθε|ἔδοντο', 'asm': 'δῶμαι|δῷ|δῶται|δώμεθα|δῶσθε|δῶνται', 'aom': 'δοίμην|δοῖο|δοῖτο|δοίμεθα|δοῖσθε|δοῖντο', 'amm': '|δοῦ|δόσθω||δόσθε|δόσθων', 'anm': 'δόσθαι',
      'ria': 'δέδωκα|δέδωκας|δέδωκε|δεδώκαμεν|δεδώκατε|δεδώκασι', 'rna': 'δεδωκέναι', 'rim': 'δέδομαι|δέδοσαι|δέδοται|δεδόμεθα|δέδοσθε|δέδονται', 'rnm': 'δεδόσθαι', **fut('δώσ', 'δωσ'), **passive('ἐδόθ', 'δοθ')}
HI = {'pia': 'ἵημι|ἵης/?ἱεῖς|ἵησι|ἵεμεν|ἵετε|ἱᾶσι', 'psa': 'ἱῶ|ἱῇς|ἱῇ|ἱῶμεν|ἱῆτε|ἱῶσι', 'poa': 'ἱείην|ἱείης|ἱείη|ἱεῖμεν|ἱεῖτε/?ἵοιτε|ἱεῖεν/?ἵοιεν', 'pma': '|ἵει|ἱέτω||ἵετε|ἱέντων', 'pna': 'ἱέναι',
      'iia': 'ἵην|ἵεις|ἵει|ἵεμεν|ἵετε|ἵεσαν', 'pim': 'ἵεμαι|ἵεσαι|ἵεται|ἱέμεθα|ἵεσθε|ἵενται', 'psm': 'ἱῶμαι|ἱῇ|ἱῆται|ἱώμεθα|ἱῆσθε|ἱῶνται', 'pom': 'ἱείμην|ἱεῖο|ἱεῖτο/?ἱοῖτο|ἱείμεθα/?ἱοίμεθα|ἱεῖσθε/?ἱοῖσθε|ἱεῖντο/?ἱοῖντο', 'pmm': '|ἵεσο|ἱέσθω||ἵεσθε|ἱέσθων', 'pnm': 'ἵεσθαι',
      'iim': 'ἱέμην|ἵεσο|ἵετο|ἱέμεθα|ἵεσθε|ἵεντο', 'aia': 'ἧκα|ἧκας|ἧκε|εἷμεν/?ἥκαμεν|εἷτε/?ἥκατε|εἷσαν/?ἧκαν', 'asa': 'ὧ|ᾗς|ᾗ|ὧμεν|ἧτε|ὧσι', 'aoa': 'εἵην|εἵης|εἵη|εἷμεν|εἷτε|εἷεν', 'ama': '|ἕς|ἕτω||ἕτε|ἕντων', 'ana': 'εἷναι',
      'aim': 'εἵμην|εἷσο|εἷτο|εἵμεθα|εἷσθε|εἷντο', 'asm': 'ὧμαι|ᾗ|ἧται|ὥμεθα|ἧσθε|ὧνται', 'aom': 'εἵμην|εἷο|εἷτο/?οἷτο|εἵμεθα/?οἵμεθα|εἷσθε/?οἷσθε|εἷντο/?οἷντο', 'amm': '|οὗ|ἕσθω||ἕσθε|ἕσθων', 'anm': 'ἕσθαι',
      'ria': 'εἷκα|εἷκας|εἷκε|εἵκαμεν|εἵκατε|εἵκασι', 'rna': 'εἱκέναι', 'rim': 'εἷμαι|εἷσαι|εἷται|εἵμεθα|εἷσθε|εἷνται', 'rnm': 'εἷσθαι', **fut('ἥσ', 'ἡσ'), **passive('εἵθ', 'ἑθ')}
EI = {'pia': 'εἰμί|εἶ|ἐστί|ἐσμέν|ἐστέ|εἰσί', 'psa': 'ὦ|ᾖς|ᾖ|ὦμεν|ἦτε|ὦσι', 'poa': 'εἴην|εἴης|εἴη|εἶμεν/?εἴημεν|εἶτε/?εἴητε|εἶεν/?εἴησαν', 'pma': '|ἴσθι|ἔστω||ἔστε|ἔστων/?ἔστωσαν', 'pna': 'εἶναι', 'iia': 'ἦ/ἦν|ἦσθα|ἦν|ἦμεν|ἦτε/?ἦστε|ἦσαν',
      'fim': 'ἔσομαι|ἔσῃ/?ἔσει|ἔσται|ἐσόμεθα|ἔσεσθε|ἔσονται', 'fom': 'ἐσοίμην|ἔσοιο|ἔσοιτο|ἐσοίμεθα|ἔσοισθε|ἔσοιντο', 'fnm': 'ἔσεσθαι'}
MODELS = [('τιθημι', TI, 'Smyth 416, 418'), ('ιστημι', IS, 'Smyth 416-418'), ('διδωμι', DI, 'Smyth 416, 418'), ('ιημι', HI, 'Smyth 777'), ('ειμι', EI, 'Smyth 768')]
# preposition: before the rough breathing, before a smooth vowel, before a consonant
PREP = {'ανα': ('αν', 'αν', 'ανα'), 'αντι': ('ανθ', 'αντ', 'αντι'), 'απο': ('αφ', 'απ', 'απο'), 'δια': ('δι', 'δι', 'δια'), 'εισ': ('εισ',) * 3, 'εκ': ('εξ', 'εξ', 'εκ'), 'εν': ('εν',) * 3, 'επι': ('εφ', 'επ', 'επι'), 'κατα': ('καθ', 'κατ', 'κατα'),
        'μετα': ('μεθ', 'μετ', 'μετα'), 'παρα': ('παρ', 'παρ', 'παρα'), 'περι': ('περι',) * 3, 'προ': ('προ',) * 3, 'προσ': ('προσ',) * 3, 'συν': ('συν',) * 3, 'υπερ': ('υπερ',) * 3, 'υπο': ('υφ', 'υπ', 'υπο')}
kind = lambda f: 2 if nfd(f)[0] not in 'αεηιουω' else 0 if '\u0314' in nfd(f)[:4] else 1
def split(lemma):
    """(outer prefixes as written, preposition, model, reference) of a compound; preposition '' = the simple verb; None = no verb of these models"""
    b = drop(lemma, ACC + BR + '\u0308'); w = drop(lemma, ACC + '\u0308')
    for end, M, ref in MODELS:
        if not b.endswith(end): continue
        simple = M['pia'].split('|')[0]; r = b[:-len(end)]
        if not r: return ('', '', M, ref) if M is not EI else None
        hits = [p for p, shapes in PREP.items() if r.endswith(shapes[kind(simple)])]
        if not hits: continue
        p = max(hits, key=lambda x: len(PREP[x][kind(simple)])); outer = w[:len(w) - len(end) - len(PREP[p][kind(simple)])]
        if outer and not any(drop(outer, BR) in (s, q) or drop(outer, BR).endswith(s) for q, S in PREP.items() for s in S): return None
        return outer, p, M, ref
def compound(lemma, outer, prep, f, g, M):
    """one form of the compound"""
    from gen import rec, accent_at
    k = kind(f); s = PREP[prep][k]
    if s == 'συν' and re.match('στ|ζ', drop(f, ACC)): s = 'συ'
    first = drop(lemma, ACC); breathing = [c for c in nfd(first)[:4] if c in BR]
    pre = outer + s if outer else nfc(re.sub('^(αυ|ευ|ει|[αεηιουω])', lambda m: m[1] + (breathing[0] if breathing else ''), s))
    body = drop(f, BR); rest = drop(body, ACC)
    if pre.endswith('προ') and rest[0] == 'ι': body = nfc(re.sub('^ι', 'ι\u0308', nfd(body))); rest = drop(body, ACC)
    syl = len(re.findall('[αεο]υ|[αεου]ι|ηυ|[αεηιουω]', drop(rest, '\u0345\u0308')))
    if M is EI and g[0] == 'f': return pre + body          # ἀπέσται (426 e)
    if g[1] == 'm' or M is EI and g == 'pia':
        if g == 'amm' and syl == 1 and rest.endswith('ου'): return pre + body if len(re.findall('[αεο]υ|[αεου]ι|[αεηιουω]', drop(s, BR))) == 1 and not outer else rec(pre + rest)
        if syl == 1 and nfd(rest)[-1] != 'ι': return nfc(accent_at(pre + rest, 2))      # ἀπόδος, never *ἄποδος
        return rec(pre + rest)
    return pre + body
NU = {'pia': ('υμι', 'υς', 'υσι', 'υμεν', 'υτε', 'ύασι'), 'psa': ('ύω', 'ύῃς', 'ύῃ', 'ύωμεν', 'ύητε', 'ύωσι'), 'poa': ('ύοιμι', 'ύοις', 'ύοι', 'ύοιμεν', 'ύοιτε', 'ύοιεν'), 'pma': ('', 'υ', 'ύτω', '', 'υτε', 'ύντων'), 'pna': ('ύναι',),
      'pim': ('υμαι', 'υσαι', 'υται', 'ύμεθα', 'υσθε', 'υνται'), 'psm': ('ύωμαι', 'ύῃ', 'ύηται', 'υώμεθα', 'ύησθε', 'ύωνται'), 'pom': ('υοίμην', 'ύοιο', 'ύοιτο', 'υοίμεθα', 'ύοισθε', 'ύοιντο'), 'pmm': ('', 'υσο', 'ύσθω', '', 'υσθε', 'ύσθων'), 'pnm': ('υσθαι',),
      'iia': ('υν', 'υς', 'υ', 'υμεν', 'υτε', 'υσαν'), 'iim': ('ύμην', 'υσο', 'υτο', 'ύμεθα', 'υσθε', 'υντο')}
OM = {'pia': ('ύω', 'ύεις', 'ύει', 'ύομεν', 'ύετε', 'ύουσι'), 'pma': ('', 'υε', '', '', 'ύετε', ''), 'pna': ('ύειν',), 'iia': ('υον', 'υες', 'υε', 'ύομεν', 'ύετε', 'υον')}   # -νύω (746 a), only where a verb has it
def second(lemma, outer, prep, f, g, M):
    """what a compound may show besides: the accent thrown back in the middle subjunctive and optative (426 f, 746 c-d: πρόσθοιτο, κατάθηται); προ- contracted with the augment (449 b: προὔθηκε, printed also προύθηκε)"""
    from gen import rec
    x = f.lstrip('?')
    if g in ('asm', 'aom', 'pom'): yield rec(drop(compound(lemma, outer, prep, x, g, M), ACC), g != 'asm')
    if prep == 'προ' and not outer and g in ('aia', 'aim', 'aip', 'iia', 'iim') and drop(x, ACC + BR)[0] == 'ε':
        y = nfd(drop(x, BR))[1:]; a = y[0] if y[0] in ACC else ''; y = y[1:] if a else y
        for b in ('\u0313', ''): yield nfc('πρου' + b + a + y)
def nymi(lemma, V):
    """the present system of a verb in -νυμι, -λυμι; the augmented stem is read from the table the generator made (ἀπ-εδείκν-)"""
    from gen import rec
    st = drop(lemma, ACC)[:-3]; T = {}; past = [drop(x.lstrip('*'), ACC) for g in ('iia', 'iim') for c in V.get(g, '').split('|') for x in c.split('/') if x]
    past = [re.sub('(ν|λλ)υ.*$', r'\1', x) for x in past if re.search('(ν|λλ)υ', x)]; aug = max(set(past), key=past.count) if past and past.count(max(set(past), key=past.count)) * 2 > len(past) else None
    if aug and 'μειγ' in drop(st, BR): aug = aug.replace('μιγ', 'μειγ')      # the rule writes ει; ι only where a text has it (below)
    for g, E in NU.items():
        s = aug if g[0] == 'i' else st
        if s is None: continue
        cells = []
        for i, e in enumerate(E):
            if not e: cells.append(''); continue
            f = [s + e if re.search('[\u0301\u0342]', nfd(e)) else past_accent(s, e)]
            o = OM.get(g, ('',) * 6)[i] if g in OM else ''
            if o: f.append('?' + (s + o if '\u0301' in nfd(o) else past_accent(s, o)))
            if 'μειγ' in drop(st, BR): f += ['?' + x.lstrip('?').replace('μειγ', 'μιγ').replace('μείγ', 'μίγ') for x in f]     # μείγνυμι, printed also μίγνυμι (LSJ s.v.)
            cells.append('/'.join(f))
        T[g] = '|'.join(cells)
    return T
LONG = ('υς', 'υ', 'υν')      # δείκνῡς, δείκνῡ, ἐδείκνῡν: long, so the accent stays on the syllable before it
def past_accent(s, e):
    from gen import rec, accent_at
    return nfc(accent_at(s + e, 2)) if e in LONG else rec(s + e)
BE = {'ἄπειμι', 'ἔνειμι', 'ἔπειμι', 'μέτειμι', 'πάρειμι', 'περίειμι', 'πρόσειμι', 'συμπάρειμι', 'σύνειμι', 'ὕπειμι'}      # the compounds of εἰμί among the lemmas in -ειμι without the tag (εἶμι)
NOT = {'ἀνοίγνυμι', 'διοίγνυμι'}      # ἀνοίγω is the usual present: hand_groups.tsv
def table(lemma, V=None):
    """({group: cells}, reference) for a verb of the site, or None"""
    b = drop(lemma, ACC + BR)
    if lemma in NOT: return None
    if re.search('(νν|κν|γν|μν|λλ|ρν)υμι$', b): return nymi(lemma, V or {}), 'Smyth 418, 746 a'
    s = split(lemma)
    if not s or s[2] is EI and lemma not in BE: return None
    outer, prep, M, ref = s
    if not prep: return dict(M), ref
    one = lambda f, g: '?' * f.startswith('?') + compound(lemma, outer, prep, f.lstrip('?'), g, M)
    def cell(c, g):
        F = c.split('/'); out = [one(f, g) for f in F]
        for f in F: out += ['?' + y for y in second(lemma, outer, prep, f, g, M) if y and y not in out and '?' + y not in out]
        return '/'.join(out)
    return {g: '|'.join(cell(c, g) if c else '' for c in x.split('|')) for g, x in M.items()}, ref
