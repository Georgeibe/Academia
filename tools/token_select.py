"""Which tokens a line of tools/token_fixes.tsv means (shared by apply_glosses.py and provenance.py).
form: 'ἅρματα' = every match in the section; 'ἅρματα#1' = only the 1st; 'ἐστιν τὸ' = the τὸ right after ἐστιν."""
import unicodedata
nfc = lambda s: unicodedata.normalize('NFC', s)
def token_hits(d, sec, form):
    ch, sn = sec.split('.')
    rng = next((sc[2] for pg in d['pages'] if str(pg[0]) == ch for sc in pg[1] if str(sc[0]) == sn), None)
    if rng is None: return []
    form = nfc(form); nth = None
    if '#' in form: form, nth = form.split('#'); nth = int(nth)
    prev, _, form1 = form.rpartition(' ')
    hits = [i for i in range(rng[0] - 1, rng[1]) if nfc(d['W'][i][0]) == form1 and (not prev or nfc(d['W'][i - 1][0]) == prev)]
    return hits[nth - 1:nth] if nth else hits

# ---------- an individual decision and the final card: documented admissible transformations ----------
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
    k = h.split(':')[0]
    if k in ('noun', 'adjective') and lpos in ('noun', 'adjective'): h = lpos + h[len(k):]   # kind follows the lemma
    if base == 'ὅστις' and otti(form, nb): h = re.sub(r'^(indefinite|relative) pronoun', 'relative pronoun', h)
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
