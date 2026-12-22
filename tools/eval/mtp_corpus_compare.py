"""Compare the site's Greek text of Plato with the corrected corpus of the Modern Translation Project (Dec 2026).

The MTP corpus (JSON from the project, used with permission, NOT part of this repository and NOT under its licence)
is read from a path given on the command line. Nothing of it is written into the repository: the detailed result
goes to OUT (outside the repository); only our own decisions are recorded in tools/text_corrections.tsv.

usage: mtp_corpus_compare.py MTP_JSON OUT_DIR [TEXT …]
Output: OUT_DIR/diffs.tsv  text, section, category, MTP, ours, context (MTP)
        OUT_DIR/summary.json  counts per text and category
Categories: omission (word in MTP, not ours), addition (ours, not MTP), letters, accent, breathing, iota_subscript,
diaeresis, case (counted only: Burnet capitalises the first word of a speech, GLAUx does not), split_join, mtp_stray (digits in the MTP text), elision, punctuation, speaker (labels: MTP vs Perseus/Burnet where known), boundary
(Stephanus section starts at a different word), variant (different word), critical_deleted (⟦ ⟧ words that our
text has), critical_added (⟨ ⟩ words our text lacks), crux (†).
Unicode: both sides NFC; ’ ʼ ' ‘ unified; grave and acute kept apart (an accent difference is reported as such)."""
import json, os, re, sys, difflib, unicodedata as U, collections
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MAP = {'alcibiades': 'alcibiades-1', 'hippiasmajor': 'hippias-major', 'psymposium': 'symposium'}
PLATO = ['apology', 'euthyphro', 'crito', 'phaedo', 'alcibiades', 'hippiasmajor', 'laches', 'charmides', 'ion',
         'protagoras', 'meno', 'gorgias', 'phaedrus', 'psymposium', 'theaetetus', 'sophist', 'statesman', 'parmenides']
APOS = dict.fromkeys(map(ord, "ʼ'‘`᾽"), '’')
LAB = re.compile(r'(?:(?<=^)|(?<=\s)|(?<=[“”]))([ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩ]{2,5})\.(?=\s|$)')
PUN = '.,;·:!?—–-“”«»()|'
ACC = {'́', '̀', '͂'}; BR = {'̓', '̔'}; IOTA = 'ͅ'; DIA = '̈'

def nfc(s): return U.normalize('NFC', s.translate(APOS))
def strip(s, marks): return U.normalize('NFC', ''.join(c for c in U.normalize('NFD', s) if c not in marks))
def toks(text, mtp):
    """[(word, punctuation after it, flag)] flag: '' / 'del' (inside ⟦⟧) / 'add' (inside ⟨⟩) / '†'"""
    text = nfc(text).replace('\n', ' ')
    out, mode = [], ''
    text = text.replace('[', '⟦').replace(']', '⟧')      # the site shows Burnet's ⟦ ⟧ as [ ]
    for m in re.finditer(r'[⟦⟧⟨⟩†]|[^\s⟦⟧⟨⟩†' + re.escape(PUN) + r']+|[' + re.escape(PUN) + ']', text):
        t = m.group()
        if t == '⟦': mode = 'del'
        elif t == '⟧': mode = ''
        elif t == '⟨': mode = 'add'
        elif t == '⟩': mode = ''
        elif t == '†':
            if out: out[-1][2] = (out[-1][2] + '†')
        elif t in PUN:
            if out: out[-1][1] += t
        else: out.append([t, '', mode])
    return out
def fold(w):
    """lower case; Burnet's capital with iota adscript (Ἧι, Ὧι) = ᾗ, ᾧ"""
    d = U.normalize('NFD', w.lower())
    return U.normalize('NFC', d[:-1] + IOTA) if len(U.normalize('NFC', w)) == 2 and w[:1].isupper() and d[0] in 'ηωα' and d.endswith('ι') and len(d) > 2 else w.lower()
def kind(a, b):
    if a == b: return None
    if fold(a) == fold(b): return 'case'
    if strip(a, ACC) == strip(b, ACC): return 'accent'
    if strip(a, BR) == strip(b, BR) or strip(a, BR | ACC) == strip(b, BR | ACC) and strip(a, ACC) != strip(b, ACC): return 'breathing'
    if strip(a, {IOTA}) == strip(b, {IOTA}) or strip(a, {IOTA} | ACC) == strip(b, {IOTA} | ACC): return 'iota_subscript'
    if strip(a, {DIA}) == strip(b, {DIA}): return 'diaeresis'
    if a.rstrip('’') == b.rstrip('’') or (a.endswith('’') or b.endswith('’')) and strip(a, ACC | BR)[:-2] == strip(b, ACC | BR)[:-2]: return 'elision'
    pa, pb = strip(a, ACC | BR | {IOTA, DIA}).lower(), strip(b, ACC | BR | {IOTA, DIA}).lower()
    return 'letters' if difflib.SequenceMatcher(None, pa, pb).ratio() >= 0.7 else 'variant'

def labels_mtp(text): return [m.group(1) for m in LAB.finditer(nfc(text))]

def compare(text, M, rows, cnt, speakers=None):
    d = json.load(open(os.path.join(ROOT, 'data', text + '.json'), encoding='utf8'))
    secs = {f"{pg[0]}{'abcde'[sc[0] - 1]}": sc[1] for pg in d['pages'] for sc in pg[1]}
    mt = {}
    for p in M['parts']:
        for s in p['sections']: mt[s['ref']] = mt.get(s['ref'], '') + ' ' + s['text']
    keys = [k for k in secs]
    for k in keys:
        if k not in mt: rows.append([text, k, 'boundary', '(section missing in MTP)', '', '']); cnt[text]['boundary'] += 1
    for k in mt:
        if k not in secs: rows.append([text, k, 'boundary', '', '(section missing on the site)', mt[k][:80]]); cnt[text]['boundary'] += 1
    for i, k in enumerate(keys):
        if k not in mt: continue
        mtext = LAB.sub(' ', nfc(mt[k]))
        A = toks(mtext, True); B = toks(secs[k], False)
        # speaker labels
        if speakers is not None:
            la = labels_mtp(mt[k]); lb = [x[0].rstrip('.') for x in speakers.get(k, [])]
            if la != lb and la != lb[1:] and lb != la[1:]:
                rows.append([text, k, 'speaker', ' '.join(la), ' '.join(lb) + ' (Perseus)', '']); cnt[text]['speaker'] += 1
        # critical signs
        for w in A:
            if '†' in w[2]: rows.append([text, k, 'crux', w[0] + ' †', '', '']); cnt[text]['crux'] += 1
        Aw = A                       # the words Burnet brackets stand on the site too, in [ ] (EDITORIAL.md)
        bw = [w[0] for w in B]
        sm = difflib.SequenceMatcher(None, [fold(w[0]) for w in Aw], [fold(w) for w in bw], autojunk=False)
        for op, i1, i2, j1, j2 in sm.get_opcodes():
            ctx = ' '.join(w[0] for w in Aw[max(0, i1 - 4):i2 + 4])
            if op == 'equal':
                for x, y in zip(Aw[i1:i2], B[j1:j2]):
                    if x[0] != y[0]: cnt[text]['case'] += 1       # Burnet capitalises the first word of a speech: counted only
                    if x[2].rstrip('†') != y[2].rstrip('†'):
                        cnt[text]['sign'] += 1; rows.append([text, k, 'sign', {'del': f'[{x[0]}]', 'add': f'⟨{x[0]}⟩'}.get(x[2].rstrip('†'), x[0]), {'del': f'[{y[0]}]', 'add': f'⟨{y[0]}⟩'}.get(y[2].rstrip('†'), y[0]), ctx])
                    if x[1].replace('—', '').replace('“', '').replace('”', '') != y[1].replace('—', '').replace('“', '').replace('”', '').replace('«', '').replace('»', ''):
                        cnt[text]['punctuation'] += 1; rows.append([text, k, 'punctuation', x[0] + x[1], y[0] + y[1], ctx])
                    if x[2] == 'add': pass
                continue
            a = [w[0] for w in Aw[i1:i2]]; b = bw[j1:j2]
            if op == 'delete' and all(re.fullmatch(r'\d+', x) for x in a): cat = 'mtp_stray'   # a digit in the MTP text (note number?)
            elif op == 'delete':
                cat = 'critical_added' if all(w[2] == 'add' for w in Aw[i1:i2]) else 'critical_deleted' if all(w[2] == 'del' for w in Aw[i1:i2]) else 'omission'
            elif op == 'insert':
                cat = 'addition'
            elif len(a) == len(b):
                for x, y in zip(a, b):
                    c = kind(x, y)
                    if c == 'case': cnt[text][c] += 1; continue   # Burnet capitalises the first word of a speech; GLAUx does not: counted only
                    if c: cnt[text][c] += 1; rows.append([text, k, c, x, y, ctx])
                continue
            elif ''.join(a) == ''.join(b) or strip(''.join(a), ACC) == strip(''.join(b), ACC): cat = 'split_join'
            else: cat = 'variant'
            cnt[text][cat] += 1; rows.append([text, k, cat, ' '.join(a), ' '.join(b), ctx])
        # boundary: the first MTP word of the section is not the first of ours
        if Aw and B and fold(nfc(Aw[0][0])) != fold(nfc(B[0][0])) and strip(Aw[0][0], ACC).lower() != strip(B[0][0], ACC).lower():
            nxt = toks(secs[keys[i - 1]], False)[-3:] if i else []
            rows.append([text, k, 'boundary', ' '.join(w[0] for w in Aw[:3]), ' '.join(w[0] for w in B[:3]), '']); cnt[text]['boundary'] += 1

def main():
    src, out = sys.argv[1], sys.argv[2]; texts = sys.argv[3:] or PLATO
    os.makedirs(out, exist_ok=True)
    W = json.load(open(src, encoding='utf8'))['works']
    rows, cnt = [], collections.defaultdict(collections.Counter)
    for t in texts:
        sp = None
        for c in (f'/tmp/plato6/b_{t}_speakers.json', f'/tmp/plato5/b_{t}_speakers.json'):
            if os.path.exists(c): sp = json.load(open(c, encoding='utf8')); break
        compare(t, W[MAP.get(t, t)], rows, cnt, sp)
    with open(os.path.join(out, 'diffs.tsv'), 'w', encoding='utf8') as f:
        f.write('text\tsection\tcategory\tMTP\tours\tcontext (MTP)\n')
        for r in rows: f.write('\t'.join(r) + '\n')
    summ = {t: dict(c) for t, c in cnt.items()}
    # scope of the comparison (for the stage journal, tools/stages.py): site sections that have an MTP section, of all site sections
    summ['_checked'] = {}
    for t in texts:
        d = json.load(open(os.path.join(ROOT, 'data', t + '.json'), encoding='utf8'))
        site = {f"{pg[0]}{'abcde'[sc[0] - 1]}" for pg in d['pages'] for sc in pg[1]}
        summ['_checked'][t] = [len(site & {s['ref'] for p in W[MAP.get(t, t)]['parts'] for s in p['sections']}), len(site)]
    json.dump(summ, open(os.path.join(out, 'summary.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    tot = collections.Counter()
    for c in cnt.values(): tot.update(c)   # (summ['_checked'] is not a category)
    print(dict(tot))

if __name__ == '__main__':
    main()
