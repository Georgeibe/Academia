#!/usr/bin/env python3
"""Is an infinitive filed as something else, so that the register (tools/infinitives.py takes the infinitives from the cards) never asks for it? Three witnesses that do not know our cards: the tag of GLAUx for this very word, all analyses of Morpheus for the form, all of Lemming for the form.
A list of candidates to look at in the Greek; no card is changed by it.
  strong: GLAUx has an infinitive, or every analysis of Morpheus or of Lemming is one · by form: the form can be one (καλέσαι, κλῖναι; the forms in -ην, -αν, -ων that are infinitives in Doric only, and those of ἦν, are counted; Attic -ᾶν, -ῆν are listed)
  and the other way round: a card with an infinitive where a witness has none
usage: infinitives_missed.py TEXT… (env GLAUX, MORPHEUS, LEMDB)"""
import collections, os, re, sqlite3, subprocess, sys, difflib, unicodedata as U
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import infinitives as inf, infinitives_pack as pk
MORPH = os.environ.get('MORPHEUS', '/home/claude/morpheus'); LEMDB = os.environ.get('LEMDB', '/tmp/ev/lemdb/lemmatizer.sqlite')
BETA = dict(zip('αβγδεζηθικλμνξοπρσςτυφχψω', 'abgdezhqiklmncoprsstufxyw')) | {'\u0313': ')', '\u0314': '(', '\u0301': '/', '\u0300': '/', '\u0342': '=', '\u0345': '|', '\u0308': '+'}
def plain(f):
    """the form as a dictionary of forms has it: acute for grave, without the second accent before an enclitic, without the sign of elision"""
    n = U.normalize('NFD', f).replace('\u0300', '\u0301').replace('’', '').replace('᾽', ''); k = [i for i, c in enumerate(n) if c in '\u0301\u0342']; return U.normalize('NFC', n[:k[-1]] + n[k[-1] + 1:] if len(k) > 1 else n)
def beta(f): return ''.join(BETA.get(c, '') for c in U.normalize('NFD', plain(f).lower()))
def say(v): return 'unknown' if not v else 'only' if all(v) else 'can' if any(v) else 'no'
def witnesses(forms):
    """{form: (Morpheus, Lemming)}: only, can, no, unknown"""
    r = subprocess.run([os.path.join(MORPH, 'bin/cruncher'), '-d'], input='\n'.join(map(beta, forms)) + '\n', capture_output=True, text=True, env={**os.environ, 'MORPHLIB': os.path.join(MORPH, 'stemlib')}); A, cur = collections.defaultdict(list), None
    if r.returncode or not r.stdout: sys.exit('Morpheus gives no answer')
    for l in r.stdout.split('\n'):
        if l.startswith(':raw '): cur = l[5:].strip()
        elif l.startswith(':end '): A[cur].append(' inf' in l)
    db = sqlite3.connect(f'file:{LEMDB}?mode=ro', uri=True); return {f: (say(A.get(beta(f), [])), say([p[4:5] == 'n' for (p,) in db.execute('select distinct pos from blt where form in (?,?)', (plain(f), plain(f).lower()))])) for f in forms}
def judge(ours, glaux, morpheus, lemming, form):
    """'strong', 'form', 'doric', 'refused' or None. ours, glaux: is it an infinitive there (None: no word there)"""
    if ours: return 'refused' if glaux is False or 'no' in (morpheus, lemming) else None
    if glaux or 'only' in (morpheus, lemming): return 'strong'
    b = pk.base(form); attic = U.normalize('NFD', plain(form))[-2:] == '\u0342ν' and b[-2:] in ('αν', 'ην') and b not in {v + 'ην' for v in ('', 'εν', 'παρ', 'περι', 'μετ', 'συν', 'εξ', 'απ', 'επ', 'προσ', 'υπ', 'κατ')}   # τιμᾶν, ζῆν; not ἦν and its compounds
    if 'can' in (morpheus, lemming): return 'doric' if b[-2:] in ('ην', 'αν', 'ων') and not attic else 'form'
def main(T):
    TR, o, n = pk.trees(), [], collections.Counter(); D = {t: inf.data(t) for t in T}; V = witnesses(sorted({w[0] for d in D.values() for w in d['W']}))
    for t, d in D.items():
        W = d['W']; f, book = TR.get(t, (None, None)); M = {}
        if f:
            S = [dict(re.findall(r'([\w:]+)="([^"]*)"', pk.nfc(l))) for l in open(os.path.join(pk.GL, f'{f}.xml'), encoding='utf8') if '<word' in l]; S = [a for a in S if (book is None or a.get('div_book') == book) and a.get('postag', '-')[:1] != 'u' and pk.base(a['form'])]
            for x, y, k in difflib.SequenceMatcher(None, [pk.base(w[0]) for w in W], [pk.base(a['form']) for a in S], autojunk=False).get_matching_blocks(): M.update({x + z: S[y + z] for z in range(k)})
        for sec, (a, b) in inf.sections(d).items():
            for j in range(a, b):
                p = d['P'][W[j][2]][0] if W[j][2] is not None else ''; g = M[j]['postag'][4:5] == 'n' if j in M else None; v = judge('infinitive' in p, g, *V[W[j][0]], W[j][0]); n['infinitive' if 'infinitive' in p else 'other'] += 1; n['without GLAUx'] += g is None
                if v: n[v] += 1
                if v and v != 'doric': o.append((v, t, sec, W[j][0], p or 'no analysis', f"GLAUx {'none' if g is None else 'infinitive' if g else 'other'}", 'Morpheus ' + V[W[j][0]][0], 'Lemming ' + V[W[j][0]][1]))
    return o, n
if __name__ == '__main__':
    if len(sys.argv) < 2: sys.exit(__doc__)
    o, n = main(sys.argv[1:]); [print(*x, sep='\t') for x in o]; print(dict(n))
