#!/usr/bin/env python3
"""Is the reading text of a Plato dialogue really the text of the Modern Translation Project (MTP)?
Compares section by section, character by character: words, accents, breathings, elision, punctuation, brackets. The site's own
conventions are not differences: a speech opening is not capitalised, ⟦ ⟧ is [ ], Ἧι is ᾗ, the dash before a speech.
A difference is explained only by a line of tools/text_corrections.tsv for that section (Burnet's page decided).
Equality alone does not say where a text came from. The origin is declared in tools/stages/text_base.tsv, and "mtp" is accepted
only with the receipt tools/mtp_base.py wrote when it put the MTP text under the tokens (evidence/TEXT/base.json: hash of the
source, hash of every section it wrote); every section must still be what the receipt says or have a correction line.
usage: base_check.py TEXT [--list FILE] [--data FILE.json]    exit 1 if a difference is not explained; needs $MTP_JSON or /tmp/mtp2/src/plato-greek.json
tools/stages.py (A01) calls origin()."""
import collections, difflib, hashlib, json, os, re, sys, unicodedata as U
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mtp_base import MAP, nfc, low, core
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LABEL = re.compile(r'^[Α-Ω][Α-Ωα-ω]{0,5}\.$')      # ΣΩ., ΘΕΟ.: speakers; the site shows them from the translations, compared apart by speaker_check.py
SRC = os.environ.get('MTP_JSON', '/tmp/mtp2/src/plato-greek.json')
def norm(t):
    t = nfc(t).replace('⟦', '[').replace('⟧', ']').replace('\u037e', ';').replace('\u0387', '·').replace('—', ' ').replace('–', ' ')
    return [x for x in t.split() if x and not LABEL.match(x)]
def kind(a, b):
    if a == b: return ''
    x, y = core(a), core(b)
    if x == y or low(x) == low(y) and x and y: 
        br = lambda s: re.sub(r'[^\[\]⟨⟩]', '', s)
        return 'critical sign' if br(a) != br(b) else '' if re.sub(r'[\w’]', '', a) == re.sub(r'[\w’]', '', b) and low(x) == low(y) else 'punctuation'
    p = lambda s: ''.join(c for c in U.normalize('NFD', s) if not U.combining(c)).lower()
    return 'diacritics' if p(x) == p(y) else 'word'
def mtp(name):
    M = {}
    for p in json.load(open(SRC, encoding='utf8'))['works'][MAP.get(name, name)]['parts']:
        for s in p['sections']: M[s['ref']] = (M.get(s['ref'], '') + ' ' + s['text']).strip()
    return M
def check(name, d=None):
    d = d or json.load(open(os.path.join(R, 'data', name + '.json'), encoding='utf8')); M = mtp(name); out = []; words = 0
    cor = collections.Counter(tuple(l.split('|')[:2]) for l in open(os.path.join(R, 'tools/text_corrections.tsv'), encoding='utf8') if l.startswith(name + '|'))
    seen = set()
    for pg in d['pages']:
        for sc in pg[1]:
            ref = f"{pg[0]}{'abcde'[sc[0] - 1]}"; seen.add(ref); a, b = norm(sc[1]), norm(M.get(ref, '')); words += len(b)
            A, B = [core(low(x)) for x in a], [core(low(x)) for x in b]
            for t, i, j, k, l in difflib.SequenceMatcher(None, A, B, autojunk=False).get_opcodes():
                if t == 'equal' or j - i == l - k:
                    for x, y in zip(a[i:j], b[k:l]):
                        q = kind(x, y)
                        if q: out.append((ref, q, x, y, bool(cor[(name, f'{pg[0]}.{sc[0]}')])))
                else: out.append((ref, 'word', ' '.join(a[i:j]) or '-', ' '.join(b[k:l]) or '-', bool(cor[(name, f'{pg[0]}.{sc[0]}')])))
    for ref in sorted(set(M) - seen): out.append((ref, 'section missing on the site', '-', M[ref][:40], False))
    return out, words
def sha(t): return hashlib.sha256(t.encode('utf8')).hexdigest()[:12]
def origin(name, root=R):
    """errors in the declared origin of a dialogue's text (built into stage A01)"""
    f = os.path.join(root, 'tools/stages/text_base.tsv'); rows = {l.split('|')[0]: l.rstrip('\n').split('|') for l in open(f, encoding='utf8') if l.strip() and l[0] != '#'} if os.path.exists(f) else {}
    if name not in rows: return ['the origin of the Greek text is not declared in tools/stages/text_base.tsv']
    base, new = rows[name][1], rows[name][2] == 'new rule'
    if base == 'mtp':
        r = os.path.join(root, 'tools/stages/evidence', name, 'base.json')
        if not os.path.exists(r): return ['declared as built on MTP, but tools/mtp_base.py left no receipt (evidence/%s/base.json): an import on GLAUx is not an import on MTP' % name]
        rec = json.load(open(r, encoding='utf8')); d = json.load(open(os.path.join(root, 'data', name + '.json'), encoding='utf8')); err = []
        cor = {tuple(l.split('|')[:2]) for l in open(os.path.join(root, 'tools/text_corrections.tsv'), encoding='utf8') if l.strip()}
        for pg in d['pages']:
            for sc in pg[1]:
                k = f'{pg[0]}.{sc[0]}'
                if rec['sections'].get(k) != sha(sc[1]) and (name, k) not in cor: err.append(f'{k}: the text is not the one mtp_base.py wrote and no line of text_corrections.tsv explains it')
        return err
    if base in ('glaux', 'other') and not new: return []
    return [f'the text is built on {base}: a Plato dialogue imported since 2026-12-22 must be built on MTP (DEVELOPMENT.md, "Adding a text", 5)']
if __name__ == '__main__':
    n = sys.argv[1]; d = json.load(open(sys.argv[sys.argv.index('--data') + 1], encoding='utf8')) if '--data' in sys.argv else None
    out, words = check(n, d); un = [x for x in out if not x[4]]
    if '--list' in sys.argv: open(sys.argv[sys.argv.index('--list') + 1], 'w', encoding='utf8').write(''.join('\t'.join(map(str, x)) + '\n' for x in out))
    print(n, words, 'words of MTP;', len(out), 'differences', dict(collections.Counter(x[1] for x in out)), '; not explained by a correction:', len(un))
    err = origin(n) if not d else []; [print('ORIGIN', e) for e in err[:10]]; sys.exit(1 if un or err else 0)
