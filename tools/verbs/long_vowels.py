#!/usr/bin/env python3
"""A long α, ι, υ that spelling does not show: under the accent, before a short last syllable, it takes the circumflex (Smyth § 170: τρῖβον, κρῖναι, πρᾶττον).
The generator knew only the uncompounded verbs, so the tables had κατακλίνον beside κλῖνον (class hidden-long-vowel in tools/stages/error_classes.tsv).
STEMS = the end of the stem with a vowel long by nature (LSJ); only these are touched. Cells: neuter of the active participles, active infinitive of the aorist, two-syllable imperatives.
usage: long_vowels.py [--check]   run after merge.py / apply_hand.py; idempotent"""
import glob, json, os, re, sys, unicodedata as U
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); nfd = lambda s: U.normalize('NFD', s); nfc = lambda s: U.normalize('NFC', s); A, C = '\u0301', '\u0342'
STEMS = """τριβ θλιβ πνιγ χρι πρι μηνι βριθ πιπτ ριπτ οικτιρ τριψ θλιψ ριψ χρισ πρισ μηνισ
 ερυκ ερυξ φυρ συρ ψυχ ψυξ κηρυττ κηρυσσ κηρυξ κωλυ κωλυσ λυσ θυσ δυσ ισχυ ισχυσ δακρυ δακρυσ μηνυ μηνυσ ιδρυ ιδρυσ υνον:υν υναι:υν υναν:υν υνε:υν
 πραττ πρασσ πραξ κραζ κραξ θρασσ θραξ γηρασκ γηρασ ηβασκ ηβασ διδρασκ δρασ πιπρασκ περασ εδρασ ερυθριασ ιλιγγιασ δειλιασ θεασ φωρασ θηρασ πειρασ
 ξηραν περαν υγιαν μωραν κοιλαν πεπαν αρ:κατ κλιν κριν πιν ωδιν λυ θυ δυ""".split()
SHORT = re.compile('(ἀν|ἁν|ἀρ|πλ|κατιλ)υσ?$|ἐλιπαν')   # ἀνύω, ἀρύω: short υ
PL = {'λυ', 'λυσ', 'θυ', 'θυσ', 'δυ', 'δυσ', 'πιν', 'πρι', 'πρισ', 'χρι', 'χρισ'}   # short stems: only alone or after a preposition
PRE = {''} | {a + b for a in 'ανα απο απ αφ δια δι εισ εκ εξ εν εμ εγ επι επ εφ κατα κατ καθ μετα παρα παρ περι προ προσ συν συμ συγ συλ υπο υπ υπερ αντι αντ'.split() for b in ['', *'ανα απο δια εκ εν επι κατα παρα περι προ συν υπο εισ'.split()]}
def bare(s): return ''.join(c for c in nfd(s) if not U.combining(c)).lower().replace('ς', 'σ')
def long(w, end):
    """w with the circumflex if its accented penult is one of STEMS, else w"""
    d = nfd(w); m = re.search('([αιυ])((?:\u0313|\u0314|\u0308)?)' + A + '([^αεηιουω' + A + C + ']*)' + end + '$', d)
    if not m or (m.start() and d[m.start() - 1] in 'αεηο' and m.group(1) != 'α'): return w
    b = bare(d[:len(d) - len(end)])
    for s in STEMS:
        s, _, only = s.partition(':')
        if only and s == 'αρ': ok = b == 'καταρ' and end != 'ον'
        elif only: ok = b.endswith(only) and s == only + end
        elif s in ('περασ',): ok = b in ('περασ', 'διαπερασ', 'εκπερασ')
        elif s in PL: ok = b.endswith(s) and b[:-len(s)] in PRE
        else: ok = b.endswith(s)
        if ok and not (s in ('γηρασ', 'ηβασ') and False): return nfc(d[:m.start(1)] + m.group(1) + m.group(2) + C + m.group(3) + end)
    return w
CELLS = dict(ppa=('ον',), fpa=('ον',), apa=('αν',), ana=('αι',), pma=('ε',), ama=('ον',))
def cell(g, v):
    """the value of a group with its hidden long vowels shown"""
    if g not in CELLS or not isinstance(v, str): return v
    sep = ',' if g in ('ppa', 'fpa', 'apa') else '|' if g != 'ana' else None; P = v.split(sep) if sep else [v]; i = {',': 2, '|': 1, None: 0}[sep]
    if len(P) > i:
        def one(x):
            st = '*' if x.startswith('*') else ''; y = x[len(st):]
            if g in ('pma', 'ama') and len(re.findall('ου|αι|ει|οι|υι|αυ|ευ|[αεηιουω]', bare(y))) != 2: return x   # longer imperatives draw the accent back
            for e in CELLS[g]: y = long(y, e)
            return st + y
        P[i] = '/'.join(one(x) for x in P[i].split('/'))
    return (sep or '').join(P)
def main(check):
    n = 0
    for f in sorted(glob.glob(os.path.join(R, 'data', 'verbs', '*.json'))):
        D = json.load(open(f, encoding='utf8')); c = 0
        for lem, T in D.items():
            for g in T:
                v = cell(g, T[g])
                if v != T[g]:
                    c += 1; print(lem, g, T[g], '→', v) if check or '-v' in sys.argv else None; T[g] = v
        n += c
        if c and not check: json.dump(D, open(f, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
    print(f'hidden long vowels: {n} cells {"wrong" if check else "corrected"}'); return 1 if check and n else 0
if __name__ == '__main__': sys.exit(main('--check' in sys.argv))
