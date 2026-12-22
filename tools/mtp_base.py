#!/usr/bin/env python3
"""Put the Modern Translation Project's Greek under a newly exported Plato dialogue (DEVELOPMENT.md, "Adding a text", 5).
The exported file holds GLAUx's words and cards. This step replaces the reading text of every section by the MTP text and
aligns the tokens with it: a token whose spelling differs takes the MTP spelling; a word GLAUx does not have (above all
Burnet's [ ] words, which GLAUx and Perseus drop) gets a token of its own, which MUST get a card in tools/token_fixes.tsv.
Run once, right after export_site.py and before constructions.py / apply_glosses.py. Burnet's print corrects the result
afterwards through tools/text_corrections.tsv.
Site conventions kept: a speech opening is not capitalised (names are); ⟦ ⟧ is shown as [ ], ⟨ ⟩ as printed.
usage: mtp_base.py MTP_JSON data/TEXT.json [--dashes FROM:WORD]     FROM = section from which Burnet runs the speeches on,
       WORD = the first speech opening that has a dash (every later speech opening gets " — " before it)
Writes the receipt tools/stages/evidence/TEXT/base.json (tools/base_check.py: proof that the text was built on MTP).
Prints one line per change of a word (NEW / FORM) and LOST for a GLAUx word the MTP text does not have; LOST = exit 1."""
import difflib, hashlib, json, os, re, sys, unicodedata as U
from collections import Counter
APOS = dict.fromkeys(map(ord, "ʼ'‘`᾽"), '’')
nfc = lambda s: U.normalize('NFC', s.translate(APOS))
core = lambda w: re.sub(r'^[^\w]+|[^\w’]+$', '', w)
# Burnet's capital with iota adscript (Ἧι, Ὧι at a speech opening) is ᾗ, ᾧ in lower case
low = lambda w: U.normalize('NFC', re.sub(r'^([ηωα]\u0314?\u0313?[\u0300\u0301\u0342]?)ι$', '\\1\u0345', U.normalize('NFD', w[:1].lower() + w[1:]))) if len(U.normalize('NFC', w)) == 2 and w[:1] != w[:1].lower() else U.normalize('NFC', w[:1].lower() + w[1:])
key = lambda w: nfc(core(w)).lower()
# line numbers left in the MTP text (Tht. 180e "98") and speaker names (ΣΩ., ΘΕΑΙ., ⟨ΑΛ. Ναί.⟩) are not part of the reading text of the site
LAB = re.compile(r'(^|(?<=[\s⟨“”—]))[ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩ]{2,5}\.(?=[\s⟩]|$)')
MAP = {'alcibiades': 'alcibiades-1', 'hippiasmajor': 'hippias-major', 'psymposium': 'symposium'}

def rebuild(d, mtp, dashes=None, log=None):
    """d = the site's text (changed in place), mtp = {ref: text}; returns the counts"""
    log = log if log is not None else []; cnt = Counter(); W = []; on = False; last = ''
    dref, dword = dashes if dashes else (None, None)
    for pg in d['pages']:
        for sc in pg[1]:
            ref = f"{pg[0]}{'abcde'[sc[0] - 1]}"; a, b = sc[2]; T = d['W'][a - 1:b]
            if ref not in mtp: raise SystemExit(f'{ref}: not in the MTP text')
            # words of our text and the tokens each one consists of (GLAUx splits οὔτε into οὔ + τε)
            ours = []; k = 0
            for w in nfc(sc[1]).split():
                c = core(w)
                if not c: continue
                got = ''; idx = []
                while k < len(T) and nfc(got) != c:
                    got += nfc(core(T[k][0])); idx.append(k); k += 1
                    if len(got) > len(c) + 2: raise SystemExit(f'{ref}: tokens do not spell {c!r}')
                ours.append((c, idx))
            if k != len(T): raise SystemExit(f'{ref}: {len(T) - k} tokens left over')
            raw = re.sub(r'([⟨“])\s+', r'\1', LAB.sub('', re.sub(r'(?<!\S)\d+(?!\S)', '', nfc(mtp[ref])))).replace('\n', ' ').replace('⟦', '[').replace('⟧', ']')
            parts = re.findall(r'[^\s—]+|—', raw); M = [(i, core(p)) for i, p in enumerate(parts) if core(p)]
            sm = difflib.SequenceMatcher(None, [key(c) for _, c in M], [key(c) for c, _ in ours], autojunk=False)
            new = [None] * len(M)
            for op, i1, i2, j1, j2 in sm.get_opcodes():
                if op == 'insert' or (op == 'replace' and i2 - i1 != j2 - j1):
                    log.append(f"LOST\t{ref}\t{' '.join(c for c, _ in ours[j1:j2])}\tMTP: {' '.join(c for _, c in M[i1:i2])}"); cnt['lost'] += j2 - j1
                if op in ('equal', 'replace') and i2 - i1 == j2 - j1:
                    for x, y in zip(range(i1, i2), range(j1, j2)): new[x] = ours[y]
            start = len(W); depth = ''
            for n, (i, c) in enumerate(M):
                p = parts[i]; pre = p[:p.index(c)]
                if '[' in pre or '⟨' in pre: depth = '[' if '[' in pre else '⟨'
                cap = c[:1] != c[:1].lower()
                if new[n] is None:
                    form = low(c); W.append([form, T[0][1], T[0][2], '', '']); cnt['new'] += 1
                    log.append(f'NEW\t{ref}\t{form}\t{"in brackets " + depth if depth else "NOT in brackets"}')
                    opening = cap
                else:
                    ow, idx = new[n]; toks = [T[k] for k in idx]
                    name = ow[:1] != ow[:1].lower(); form = c if name else low(c) if low(c) != c or c != ow else c; opening = cap and not name
                    if form != ow:
                        log.append(f'FORM\t{ref}\t{ow}\t{form}'); cnt['form'] += 1
                        if len(toks) == 1: toks[0] = [form] + toks[0][1:]
                    W += toks
                if form != c: parts[i] = p.replace(c, form, 1)
                if ']' in p or '⟩' in p: depth = ''
                if dref == ref and key(c) == key(dword or ''): on = True
                prev = parts[i - 1] if i else last
                if on and opening and not prev.endswith('—'): parts[i] = '— ' + parts[i]; cnt['dash'] += 1
            last = parts[-1]; sc[1] = ' '.join(parts); sc[2] = [start + 1, len(W)]
    d['W'] = W
    return cnt

if __name__ == '__main__':
    src, f = sys.argv[1], sys.argv[2]; name = os.path.basename(f)[:-5]
    ds = sys.argv[sys.argv.index('--dashes') + 1].split(':') if '--dashes' in sys.argv else None
    M = {}
    for p in json.load(open(src, encoding='utf8'))['works'][MAP.get(name, name)]['parts']:
        for s in p['sections']: M[s['ref']] = (M.get(s['ref'], '') + ' ' + s['text']).strip()
    d = json.load(open(f, encoding='utf8')); log = []; c = rebuild(d, M, ds, log)
    json.dump(d, open(f, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    rec = sys.argv[sys.argv.index('--receipt') + 1] if '--receipt' in sys.argv else os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'tools/stages/evidence', name, 'base.json')
    os.makedirs(os.path.dirname(rec), exist_ok=True); H = lambda b: hashlib.sha256(b).hexdigest()
    json.dump({'program': 'tools/mtp_base.py', 'base': 'mtp', 'source_sha256': H(open(src, 'rb').read()), 'counts': dict(c), 'sections': {f'{pg[0]}.{sc[0]}': H(sc[1].encode('utf8'))[:12] for pg in d['pages'] for sc in pg[1]}}, open(rec, 'w', encoding='utf8'), indent=0)
    print('\n'.join(log)); print(name, dict(c), len(d['W']), 'tokens'); sys.exit(1 if c['lost'] else 0)
