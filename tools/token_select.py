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
