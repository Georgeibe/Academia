"""Which tokens a line of a hand table means, for every tool that reads FORM or FORM#n (n = 1, 2 …, counted in the section).
token_hits: tools/token_fixes.tsv (apply_glosses.py, provenance.py). 'ἅρματα' = every match in the section; 'ἅρματα#1' = only
            the 1st; 'ἐστιν τὸ' = the τὸ right after ἐστιν.
one:        the tables whose line means ONE word (mark_fixes, role_fixes, hortative, alt_context, text_notes, review_human,
            text_corrections "after …"): a form the section has more than once is refused without #n.
A number that is none (#0, #-1, #x) is refused everywhere: ValueError. write_all: files are written all or none."""
import json, os, re, unicodedata
nfc = lambda s: unicodedata.normalize('NFC', s)
def number(form):
    """'ὡς#2' → ('ὡς', 2), 'ὡς' → ('ὡς', None)"""
    f, sep, n = nfc(form).partition('#')
    if not f or sep and not re.fullmatch('[1-9][0-9]*', n): raise ValueError(f'{form!r}: a word is written FORM or FORM#n, n = 1, 2 …')
    return f, int(n) if sep else None
def one(W, a, b, form):
    """the token (0-based) that form means among W[a:b]"""
    f, n = number(form); js = [j for j in range(a, b) if nfc(W[j][0]) == f]
    if not n and len(js) > 1: raise ValueError(f'{f} stands {len(js)} times in the section: say which one, {f}#n')
    if len(js) < (n or 1): raise ValueError(f'no such word: {form}')
    return js[(n or 1) - 1]
def at(W, S, sec, form):
    """one() for a word of the section sec, or of another section named after @: 'ὥστε@50.5', 'δεῖ#2@43.3' (a sentence may run over the end of a section). S: {section: (a, b)}"""
    f, sep, s = form.partition('@')
    if sep and s not in S: raise ValueError(f'no such section: {form}')
    if s == sec: raise ValueError(f'{form}: the section of the line itself is not named')
    return one(W, *S[s or sec], f)
def one_in(d, sec, form):
    """the same for a section 'page.section' of a text"""
    x = next((s[2] for p in d['pages'] for s in p[1] if f'{p[0]}.{s[0]}' == sec), None)
    if x is None: raise ValueError(f'no such section: {sec}')
    return one(d['W'], x[0] - 1, x[1], form)
def write_all(new):
    """{path: data} → JSON files. Each is written beside its place first; they are put in place only when all are ready"""
    tmp = {p: os.path.join(os.path.dirname(p), f'.{os.path.basename(p)}.{os.getpid()}.tmp') for p in new}
    try:
        for p, d in new.items():
            with open(tmp[p], 'w', encoding='utf8') as f: json.dump(d, f, ensure_ascii=False, separators=(',', ':'))
        for p in new: os.replace(tmp[p], p)
    finally:
        for q in tmp.values():
            if os.path.exists(q): os.remove(q)
def token_hits(d, sec, form):
    ch, sn = sec.split('.')
    rng = next((sc[2] for pg in d['pages'] if str(pg[0]) == ch for sc in pg[1] if str(sc[0]) == sn), None)
    if rng is None: return []
    form, nth = number(form)
    prev, _, form1 = form.rpartition(' ')
    hits = [i for i in range(rng[0] - 1, rng[1]) if nfc(d['W'][i][0]) == form1 and (not prev or i and nfc(d['W'][i - 1][0]) == prev)]
    return hits[nth - 1:nth] if nth else hits

# ---------- an individual decision and the final card: documented admissible transformations ----------
# Noun vs adjective is never folded here: each decision states it (EDITORIAL.md §11).
# Site-wide conventions applied after tools/token_fixes.tsv that do not change the analysis (EDITORIAL.md,
# apply_glosses.py "one analysis for one thing", lemma_entries.py). Anything else is a real difference: the final
# pass of apply_glosses.py restores the individual decision, and tools/test_provenance.py fails on it.
import re, unicodedata as _U
LEMMA_SAME = {('εἶπον', 'λέγω'), ('ᾄδω', 'ἀείδω'), ('Νῖνος', 'Νίνος')}   # EDITORIAL.md; merged spellings (lemma_merge.json)
GENDERLESS = {'ἐγώ', 'σύ', 'ἡμεῖς', 'ὑμεῖς', 'σφεῖς', 'τίς', 'τις'}             # one form for all genders: label without/with 'common'
def _fold(s): return nfc(''.join(c for c in _U.normalize('NFD', s.lower()) if c != '̈'))   # capitals, diaeresis
def lemma_ok(fix, card, form, nb):
    """fix: lemma in token_fixes ('' = kept); card: final L[0]; nb: (previous, next) word"""
    if not fix: return True
    fix, card = nfc(fix), nfc(card); base = card.split(' (')[0]
    if fix in (card, base) or _fold(fix) == _fold(base) or (fix, base) in LEMMA_SAME: return True
    if card.endswith('(εἶμι)') or card == 'εἶμι':   # εἶμι forms keep their own morphological lemma (EDITORIAL.md)
        return fix.endswith('ρχομαι')
    if base == 'ὅστις' and fix in ('ὅς', 'τις'): return otti(form, nb)
    return False
def otti(form, nb):   # ὅ τι printed as two words: both halves are ὅστις (apply_glosses.py)
    f = nfc(form); return (f == 'ὅ' and nfc(nb[1]) == 'τι') or (f == 'τι' and nfc(nb[0]) == 'ὅ')
def parse_norm(p, lemma, lpos, form, nb):
    h = nfc(p).split(' · ')[-1]   # crasis prefix (κἄν, κἀγώ): the rules apply to the part after the dot
    if re.search(r'\b(present|imperfect|perfect|pluperfect)\b', h) and not re.search(r'\b(aorist|future)\b', h):
        h = h.replace(' middle ', ' middle/passive ')
    base = nfc(lemma).split(' (')[0]
    if base in GENDERLESS: h = re.sub(r' (masculine|feminine|common)\b', '', h)
    if base == 'ὅστις' and otti(form, nb): h = re.sub(r'^(indefinite|relative) pronoun', 'relative pronoun', h)
    if base == 'πρῶτος': h = re.sub(r' \(superlative\)$', '', h)        # every card of πρῶτος gets this degree by rule (EDITORIAL.md §16, degrees); an older single decision that does not name it says nothing else
    return h.strip()
def equivalent(fix_lem, fix_parse, card_lem, card_pos, card_parse, form, nb):
    if not lemma_ok(fix_lem, card_lem, form, nb): return False
    return parse_norm(fix_parse, card_lem, card_pos, form, nb) == parse_norm(card_parse, card_lem, card_pos, form, nb)
def last_fixes(lines, data):
    """{(text, token index): (line no., lemma, parse)} — the last line naming a token is the one in force"""
    out = {}
    for n, x in enumerate(lines):
        t, sec, form, lem, en = x[:5]
        if t in data and data[t] is not None:
            for i in token_hits(data[t], sec, form): out[(t, i)] = (n, nfc(lem), nfc(en))
    return out
