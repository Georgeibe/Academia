"""Verb paradigm generator for Attic Greek.
Forms are generated from the lemma (present system) and from stems learned from
forms attested in the GLAUx corpus (Attic prose: Thucydides, Isocrates, Demosthenes,
Xenophon, Plato, Lysias). Generated forms are checked against the attested ones."""
import json, unicodedata as U, collections, re
from greek_accentuation.accentuation import recessive, syllabify
nfc = lambda s: U.normalize('NFC', s)
nfd = lambda s: U.normalize('NFD', s)
ACU, CIR, GRV, MAC, BRV = '́', '͂', '̀', '̄', '̆'
SMO, ROU, ISUB, DIA = '̓', '̔', 'ͅ', '̈'

def strip(w):
    return nfc(''.join(c for c in nfd(w) if c not in (ACU, CIR, GRV, MAC, BRV)))
def bare(w):  # no diacritics at all except iota subscript, lowercase
    return nfc(''.join(c for c in nfd(w) if c not in (ACU, CIR, GRV, MAC, BRV, SMO, ROU, DIA))).lower()
def plain(w):
    return nfc(''.join(c for c in nfd(w) if not U.combining(c))).lower()
def g2a(w):
    return nfc(nfd(w).replace(GRV, ACU))
def nacc(w):
    return sum(1 for c in nfd(w) if c in (ACU, CIR))
def drop_breath(w):
    return nfc(''.join(c for c in nfd(w) if c not in (SMO, ROU)))

def rec(w, optlong=False):
    try:
        return nfc(recessive(w, treat_final_AI_OI_short=not optlong, default_short=True))
    except Exception:
        return None
def unmac(w):
    return nfc(''.join(c for c in nfd(w) if c not in (MAC, BRV))) if w else w

def stripk(w):
    return nfc(''.join(c for c in nfd(w) if c not in (ACU, CIR, GRV)))
def accent_at(w, syl_from_end, circ=False):
    """put an accent on the given syllable (1 = ultima) of an unaccented word"""
    s = syllabify(stripk(w))
    i = len(s) - syl_from_end
    if i < 0: return None
    syl = nfd(s[i])
    # find nucleus: last vowel char of the vowel cluster
    vows = 'αεηιουω'
    idx = [k for k, c in enumerate(syl) if c.lower() in vows]
    if not idx: return None
    # diphthong: accent on second vowel
    k = idx[-1]
    # skip combining chars after vowel (breathings, subscript); accent goes after them
    j = k + 1
    while j < len(syl) and U.combining(syl[j]) and syl[j] not in (ISUB,):
        j += 1
    syl = syl[:j] + (CIR if circ else ACU) + syl[j:]
    s[i] = nfc(syl)
    return nfc(''.join(s))

# ---------- contraction ----------
ETA_CONTRACT = [False]
ETA_VERBS = {'ζαω', 'διψαω', 'πειναω', 'χραομαι', 'κναω', 'σμαω', 'ψαω', 'χραω'}
def contract(stem, cv, end, accented_uncontracted):
    """stem ends before contract vowel cv ('α','ε','ο'); end = ending (unaccented).
    accented_uncontracted = recessive accentuation of stem+cv+end. Returns contracted form."""
    # locate accent in the uncontracted word relative to the end
    u = nfd(accented_uncontracted)
    base = nfd(strip(stem + cv + end))
    # position of the accent: index of first base char after which the accent mark sits
    pos = None; bi = 0; acc_kind = None
    for c in u:
        if c in (ACU, CIR):
            pos = bi; acc_kind = c; continue
        if c == MAC or c == BRV: continue
        bi += 1
    L = len(nfd(strip(stem)))
    # the contract vowel occupies base[L], ending starts at L+1
    E = nfd(end)
    # ending's leading vowel group (with iota subscript)
    m = re.match('^([ᾳῃῳ]|[αεηιουω][ιυ]?)', end)
    lead = nfc(m.group(1)) if m else ''
    rest = end[len(lead):]
    tbl = {
        'ε': {'ε': 'ει', 'ει': 'ει', 'η': 'η', 'ῃ': 'ῃ', 'ο': 'ου', 'ου': 'ου', 'οι': 'οι', 'ω': 'ω', 'ειν': 'ειν'},
        'α': {'ε': 'α', 'ει': 'ᾳ', 'η': 'α', 'ῃ': 'ᾳ', 'ο': 'ω', 'ου': 'ω', 'οι': 'ῳ', 'ω': 'ω', 'ειν': 'αν'},
        'ο': {'ε': 'ου', 'ει': 'οι', 'η': 'ω', 'ῃ': 'οι', 'ο': 'ου', 'ου': 'ου', 'οι': 'οι', 'ω': 'ω', 'ειν': 'ουν'},
    }
    key = lead
    if end == 'ειν': key, rest = 'ειν', ''
    if key not in tbl[cv]:
        return None
    res = tbl[cv][key]
    if cv == 'α' and ETA_CONTRACT[0]:
        res = {'α': 'η', 'ᾳ': 'ῃ', 'αν': 'ην'}.get(res, res)
    # accent: where was it?  L = contract vowel index; L+1.. = ending lead
    acc = None
    if pos is not None:
        if pos == L + 1:            # accent on the contract vowel (mark follows it)
            acc = 'C'
        elif L + 1 < pos <= L + 1 + len(nfd(lead)):  # on the ending vowel
            acc = 'A'
    out = stem + res + rest
    if acc is None:
        # accent elsewhere: keep from uncontracted (it is before the contraction)
        pre = nfc(''.join(c for c in u))  # recompute: take the accented stem part
        # rebuild: accented uncontracted minus the contract vowel+lead → replace
        ua = nfc(accented_uncontracted)
        # simpler: re-apply recessive on contracted with default short  (accent is before → same syllable)
        o2 = stem + {'α': 'ᾱ', 'ᾳ': 'ᾳ'}.get(res, res) + rest
        return rec(o2)
    # put accent on the contracted syllable
    # contracted syllable index from end
    sy = syllabify(strip(out))
    # number of syllables in rest
    nrest = len(re.findall('[αεηιουω]+', bare(rest))) if rest else 0
    syl_from_end = nrest + 1
    if acc == 'C':
        return accent_at(out, syl_from_end, circ=True)
    # acute on a long vowel in penult with short ultima would be circumflex — but in contraction
    # the rule says acute stays acute only if accent on second element; resulting syllable long:
    # if it is penult and the ultima is short, acute would be wrong → circumflex (e.g. ποιούμενος is antepenult fine)
    return accent_at(out, syl_from_end, circ=False)

# ---------- endings ----------
PRES_A = {
    'i': ['ω', 'εις', 'ει', 'ομεν', 'ετε', 'ουσι'],
    's': ['ω', 'ῃς', 'ῃ', 'ωμεν', 'ητε', 'ωσι'],
    'o': ['οιμι', 'οις', 'οι', 'οιμεν', 'οιτε', 'οιεν'],
    'm': [None, 'ε', 'ετω', None, 'ετε', 'οντων'],
}
IMPF_A = ['ον', 'ες', 'ε', 'ομεν', 'ετε', 'ον']
PRES_M = {
    'i': ['ομαι', 'ῃ', 'εται', 'ομεθα', 'εσθε', 'ονται'],
    's': ['ωμαι', 'ῃ', 'ηται', 'ωμεθα', 'ησθε', 'ωνται'],
    'o': ['οιμην', 'οιο', 'οιτο', 'οιμεθα', 'οισθε', 'οιντο'],
    'm': [None, 'ου', 'εσθω', None, 'εσθε', 'εσθων'],
}
IMPF_M = ['ομην', 'ου', 'ετο', 'ομεθα', 'εσθε', 'οντο']
CONTR_OPT_A = {'ε': ['οιην', 'οιης', 'οιη', 'οιμεν', 'οιτε', 'οιεν'],
               'ο': ['οιην', 'οιης', 'οιη', 'οιμεν', 'οιτε', 'οιεν'],
               'α': ['ῳην', 'ῳης', 'ῳη', 'ῳμεν', 'ῳτε', 'ῳεν']}
A1_A = {'i': ['α', 'ας', 'ε', 'αμεν', 'ατε', 'αν'],
        's': ['ω', 'ῃς', 'ῃ', 'ωμεν', 'ητε', 'ωσι'],
        'o': ['αιμι', 'ειας', 'ειε', 'αιμεν', 'αιτε', 'ειαν'],
        'm': [None, 'ον', 'ατω', None, 'ατε', 'αντων']}
A1_M = {'i': ['αμην', 'ω', 'ατο', 'αμεθα', 'ασθε', 'αντο'],
        's': ['ωμαι', 'ῃ', 'ηται', 'ωμεθα', 'ησθε', 'ωνται'],
        'o': ['αιμην', 'αιο', 'αιτο', 'αιμεθα', 'αισθε', 'αιντο'],
        'm': [None, 'αι', 'ασθω', None, 'ασθε', 'ασθων']}
AP_I = ['ην', 'ης', 'η', 'ημεν', 'ητε', 'ησαν']
RA_I = ['α', 'ας', 'ε', 'αμεν', 'ατε', 'ασι']
LA_I = ['η', 'ης', 'ει', 'εμεν', 'ετε', 'εσαν']
RM_I = ['μαι', 'σαι', 'ται', 'μεθα', 'σθε', 'νται']
LM_I = ['μην', 'σο', 'το', 'μεθα', 'σθε', 'ντο']
PN = ['1s', '2s', '3s', '1p', '2p', '3p']
OXY2 = {'εἰπ', 'ἐλθ', 'εὑρ', 'ἰδ', 'λαβ'}

PREV = [('ἀντι', 'ἀντε'), ('ἀμφι', 'ἀμφε'), ('ἀπο', 'ἀπε'), ('ἀπ', 'ἀπ'), ('ἀφ', 'ἀφ'), ('ἀνα', 'ἀνε'), ('ἀν', 'ἀν'),
        ('δια', 'διε'), ('δι', 'δι'), ('ἐπι', 'ἐπε'), ('ἐπ', 'ἐπ'), ('ἐφ', 'ἐφ'), ('κατα', 'κατε'), ('κατ', 'κατ'), ('καθ', 'καθ'),
        ('μετα', 'μετε'), ('μετ', 'μετ'), ('μεθ', 'μεθ'), ('παρα', 'παρε'), ('παρ', 'παρ'), ('περι', 'περιε'),
        ('ὑπερ', 'ὑπερε'), ('ὑπο', 'ὑπε'), ('ὑπ', 'ὑπ'), ('ὑφ', 'ὑφ'), ('προσ', 'προσε'), ('προ', 'προε'),
        ('εἰσ', 'εἰσε'), ('ἐκ', 'ἐξε'), ('ἐξ', 'ἐξ'), ('ἐμ', 'ἐνε'), ('ἐγ', 'ἐνε'), ('ἐν', 'ἐνε'),
        ('συμ', 'συνε'), ('συλ', 'συνε'), ('συγ', 'συνε'), ('συν', 'συνε'), ('συ', 'συνε'),
        ('ἀντ', 'ἀντ'), ('ἀνθ', 'ἀνθ'), ('ἀμφ', 'ἀμφ'), ('ἐπ', 'ἐπ'), ('ὑπ', 'ὑπ'), ('μετ', 'μετ')]
FULLV = {'ἀπο', 'ἀνα', 'δια', 'ἐπι', 'κατα', 'μετα', 'παρα', 'ὑπο', 'ἀντι', 'ἀμφι'}

def simple_augment(st):
    """syllabic/temporal augment of an unaccented stem without a preverb"""
    d = nfd(st)
    b = bare(st)
    if not b: return None
    if b[0] in 'βγδζθκλμνξπστφχψ':
        return nfc('ἐ' + st)
    if b[0] == 'ρ':
        return nfc('ἐρ' + st)
    pb = plain(st)
    for x in ('εχ', 'εα', 'εθιζ', 'ελκ', 'επομ', 'επεσθ', 'εργαζ', 'ερπ', 'εστια', 'ελισσ', 'ελιττ'):
        if pb.startswith(x):
            d0 = nfd(st); i = 1
            while i < len(d0) and U.combining(d0[i]): i += 1
            br = ROU if ROU in d0[:i] else SMO
            return nfc('ε' + 'ι' + br + d0[i:])
    breath = ROU if ROU in d[:4] else SMO
    lead2 = b[:2]; lead1 = b[:1]
    m2 = {'αι': 'ῃ', 'αυ': 'ηυ', 'οι': 'ῳ', 'ευ': 'ηυ', 'ει': 'ῃ', 'ου': 'ου'}
    m1 = {'α': 'η', 'ε': 'η', 'ο': 'ω', 'ι': 'ι', 'υ': 'υ', 'η': 'η', 'ω': 'ω'}
    rest_b = None
    if lead2 in m2:
        new, n = m2[lead2], 2
    elif lead1 in m1:
        new, n = m1[lead1], 1
    else:
        return None
    # strip leading n vowels (with their diacritics) from st
    chars = []
    cnt = 0; i = 0
    while i < len(d) and cnt < n:
        if not U.combining(d[i]): cnt += 1
        i += 1
    while i < len(d) and U.combining(d[i]) and d[i] != ISUB: i += 1
    if i < len(d) and d[i] == ISUB: i += 1
    rest = d[i:]
    nd = nfd(new)
    # put breathing after first vowel of new if monophthong / after second if diphthong (ηυ)
    if len([c for c in nd if not U.combining(c)]) == 2:
        nn = nd[0] + nd[1] + breath + nd[2:]
    else:
        base = nd[0]; tail = nd[1:]
        nn = base + breath + tail
    return nfc(nn + rest)

def prefix_augment(st):
    b = strip(st)
    for p, q in PREV:
        if b.startswith(p) and len(bare(b)) > len(bare(p)) + 1:
            rest = b[len(p):]
            br = bare(rest)
            if q.endswith('ε') or q == 'ἐξε' or q == 'συνε' or q == 'ἐνε' or q == 'περιε' or q == 'προε':
                if plain(br)[0] in 'αεηιουω':
                    return None  # double compound or irregular: leave to the corpus
                if p == 'προ':
                    return None  # προ + ε contracts unpredictably (προὔ-); leave to corpus
                aug = q + (rest if br[0] != 'ρ' else 'ρ' + rest)
                return nfc(aug)
            else:
                # elided preverb before a vowel-initial stem: temporal augment of the rest
                r2 = simple_augment(drop_breath(rest) if False else rest)
                if r2 is None: return None
                return nfc(p + drop_breath(r2))
    return None

def augment(st, has_prev):
    if has_prev:
        return prefix_augment(st)
    return simple_augment(st)

def has_preverb(lemma):
    b = strip(lemma)
    for p, q in PREV:
        if b.startswith(p) and len(bare(b)) > len(bare(p)) + 2:
            return True
    return False

# ================= builder =================
VOW = 'αεηιουω'
def syl_count(w):
    try: return len(syllabify(strip(w)))
    except Exception: return 0
def is_long_syl(s):
    d = nfd(s); b = ''.join(c for c in d if not U.combining(c) or c in (MAC, ISUB, CIR))
    bb = bare(s)
    v = ''.join(c for c in bb if c in VOW)
    if not v: return False
    if len(v) >= 2: return True
    if v in 'ηω' or ISUB in d or MAC in d: return True
    return False

def acc_pen(w):  # accent on penult: circumflex if penult long and ultima short
    s = syllabify(stripk(w))
    if len(s) < 2: return accent_at(w, 1)
    ult = s[-1]; pen = s[-2]
    ult_short = not is_long_syl(ult) or bare(ult).endswith(('αι', 'οι')) and len(ult) and True
    # final -αι/-οι short (infinitives)
    if bare(ult).endswith(('αι', 'οι')): ult_short = True
    circ = is_long_syl(pen) and ult_short
    return accent_at(w, 2, circ)

from greek_accentuation.accentuation import persistent
def pers(w, lem):
    try: return nfc(persistent(w, lem, default_short=True))
    except Exception: return None

import os as _os
ATT_EXCLUDE = [l.rstrip('\n').split('\t') for l in open(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'att_exclude.tsv'), encoding='utf8')
               if l.strip() and not l.startswith('#')]
SPECIAL_AUG = [('ἐνοχλ', 'ἠνωχλ'), ('ἀμφισβητ', 'ἠμφεσβητ')]   # Smyth 451 double augment
# ---- preverbs (Smyth 450-452: the augment stands after the last preposition of a compound) ----
PV_VOWFINAL = {'ἀμφι', 'ἀνα', 'ἀντι', 'ἀπο', 'δια', 'ἐπι', 'κατα', 'μετα', 'παρα', 'ὑπο'}      # elide before a vowel
PV_KEEPV = {'περι', 'προ'}                                                               # never elide
PV_ELIDED = {'ἀμφ', 'ἀν', 'ἀντ', 'ἀπ', 'δι', 'ἐπ', 'κατ', 'μετ', 'παρ', 'ὑπ'}              # before a vowel (smooth)
PV_ASP = {'ἀνθ': 'ἀντ', 'ἀφ': 'ἀπ', 'ἐφ': 'ἐπ', 'καθ': 'κατ', 'μεθ': 'μετ', 'ὑφ': 'ὑπ'}       # before a rough vowel
PV_CONS = {'εἰσ': '', 'ἐκ': 'cons', 'ἐξ': 'vow', 'ἐν': '', 'ἐμ': 'πβφψμ', 'ἐγ': 'κγχξ', 'ἐλ': 'λ', 'προσ': '', 'ὑπερ': '',
           'συν': '', 'συμ': 'πβφψμ', 'συγ': 'κγχξ', 'συλ': 'λ', 'συρ': 'ρ', 'συσ': 'σ', 'συ': 'σζ', 'ξυν': '', 'ξυμ': 'πβφψμ', 'ξυγ': 'κγχξ'}
PV_ALL = sorted(set(PV_VOWFINAL) | PV_KEEPV | PV_ELIDED | set(PV_ASP) | set(PV_CONS), key=lambda x: -len(x))
INIT2 = set('βλ βρ γλ γν γρ δρ θλ θν θρ κλ κν κρ κτ μν πλ πν πρ πτ σβ σθ σκ σμ σπ στ σφ σχ τλ τμ τρ φθ φλ φρ χλ χρ χθ'.split())
PV_EXCEPT = {'καθαιρω', 'καθευδω', 'καθημαι', 'καθιζω', 'αμφιεννυμι', 'αμφισβητεω', 'ενοχλεω', 'αντιβολεω', 'αναγκαζω',
             'απαταω', 'αποραω', 'επιστευω', 'διαιταω', 'επισταμαι', 'εγγυαω', 'εγκωμιαζω', 'εμπεδοω', 'ενδοιαζω', 'απορεω',
             'επειγω', 'επομαι', 'ελπιζω'}

def _pv_ok(pv, rest):
    """may the preverb pv stand before the (unaccented) rest of the word?"""
    if not rest or len(plain(rest)) < 3: return False
    r = plain(rest); r0 = r[0]; vow = r0 in VOW
    if pv in PV_VOWFINAL: return not vow
    if pv in PV_KEEPV: return True
    if pv in PV_ELIDED or pv in PV_ASP: return vow
    need = PV_CONS[pv]
    if need == 'cons': return not vow
    if need == 'vow': return vow
    if need: return r0 in need
    return True

def _simplex_known(rest, verbset):
    b = drop_breath(bare(rest))
    alts = {b, b.replace('ρρ', 'ρ', 1) if b.startswith('ρρ') else b}
    for x in list(alts):
        if x.endswith('ομαι'): alts.add(x[:-4] + 'ω')
        if x.endswith('ω'): alts.add(x[:-1] + 'ομαι')
    vs = {drop_breath(v) for v in verbset} if not hasattr(_simplex_known, 'vs') or _simplex_known.src is not verbset else _simplex_known.vs
    _simplex_known.vs, _simplex_known.src = vs, verbset
    return bool(alts & vs)

def _starts_well(rest):
    r = plain(rest)
    return r[0] in VOW or r[0] in 'ρζξψ' or r[:2] in INIT2 or (len(r) > 1 and r[1] in VOW)

def split_preverbs(L, verbset):
    """the chain of preverbs of a compound verb, e.g. συγκαταλαμβάνω → ['συγ', 'κατα'], or []"""
    b = strip(L)
    if drop_breath(bare(b)) in PV_EXCEPT: return []
    best = None
    def rec_(w, chain):
        nonlocal best
        for pv in PV_ALL:
            if (w.startswith(pv) or chain and drop_breath(w).startswith(drop_breath(pv))) and _pv_ok(pv, w[len(pv):]):
                rest = w[len(pv):]
                if _simplex_known(rest, verbset):
                    cand = (2, len(chain) + 1, chain + [pv])
                    if best is None or cand[:2] > best[:2]: best = cand
                if _simplex_known(rest, verbset) and drop_breath(bare(rest)) not in PV_EXCEPT: rec_(rest, chain + [pv])   # a double compound only through a known compound
                if not chain and best is None and (pv not in PV_ELIDED and pv not in PV_ASP) and _starts_well(rest) and len(plain(rest)) >= 4:
                    cand = (1, 1, [pv])
                    if best is None: best = cand
    rec_(b, [])
    return best[2] if best else []

def pv_join_aug(chain, rest):
    """the augmented form of a compound: preverbs + augment on the simplex (Smyth 450)"""
    head, last = [x[1] for x in chain[:-1]], chain[-1][0]
    base = PV_ASP.get(last, last)
    r0 = plain(rest)[0]
    if r0 in VOW:
        a = simple_augment(rest)
        if a is None: return None
        lp = last if last in PV_ASP or last in PV_ELIDED else ({'ἐξ': 'ἐξ'}.get(last) or (last[:-1] if last in PV_VOWFINAL else last))
        if last == 'προ': return None
        if head: lp = drop_breath(lp)
        return nfc(''.join(head) + lp + drop_breath(a))
    if last == 'προ': return None
    lp = {'ἐκ': 'ἐξ', 'ἐμ': 'ἐν', 'ἐγ': 'ἐν', 'ἐλ': 'ἐν', 'συμ': 'συν', 'συγ': 'συν', 'συλ': 'συν', 'συρ': 'συν', 'συσ': 'συν', 'συ': 'συν',
          'ξυμ': 'ξυν', 'ξυγ': 'ξυν'}.get(base, base)
    if lp in PV_VOWFINAL: lp = lp[:-1]
    if head: lp = drop_breath(lp)
    r = rest if not plain(rest).startswith('ρ') or plain(rest).startswith('ρρ') else 'ρ' + rest
    return nfc(''.join(head) + lp + 'ε' + r)

class Verb:
    def __init__(self, lemma, att, verbset, seeds=None):
        self.lemma = lemma
        self.L = strip(lemma).replace('²', '').replace('¹', '')
        if 'πραυν' in plain(self.L): self.L = nfc(nfd(self.L).replace('πραυ', 'πραυ' + DIA))   # πραΰνω: diaeresis lost in the lemma
        self.att = collections.defaultdict(collections.Counter)  # tag -> forms
        self.allforms = []
        erx = strip(lemma).endswith('ερχομαι') or strip(lemma) == 'ἔρχομαι'
        excl = [re.compile(x[1]) for x in ATT_EXCLUDE if x[0] == lemma]
        for k, c in att.items():
            tag, f = k.split('|', 1)
            if erx and not re.search(r'ερχ|ελθ|ηλθ|ηλυθ|ελευσ|ηρχ|ῆλθ|ἐλθ|ἐρχ|ἦλθ|ἠρχ', plain(f)): continue
            if any(r.search(plain(f)) for r in excl): continue
            if strip(lemma).startswith('συ') and plain(f).startswith('ξυ'): f = 'σ' + f[1:]   # Thucydidean ξυν-: the table is in Attic συν-
            if '’' in f or "'" in f or 'ʼ' in f: continue
            f = g2a(f)
            if nacc(f) != 1: continue
            self.att[tag][f] += c
            self.allforms.append(f)
        self.learn = collections.defaultdict(collections.Counter)
        for t, c in self.att.items(): self.learn[t].update(c)
        for t, f in (seeds or []):
            f = g2a(f)
            if any(r.search(plain(f)) for r in excl): continue
            self.learn[t][f] += 1; self.allforms.append(f)
        self.verbset = verbset
        self.prev = self.detect_prev()
        self.maps = []   # (a, b) augment mappings
        self.out = {}
        self.longs = set()

    def detect_prev(self):
        ch = split_preverbs(self.L, self.verbset)
        n = sum(len(x) for x in ch)
        self.chain = [(c, self.L[sum(len(x) for x in ch[:i]):sum(len(x) for x in ch[:i + 1])]) for i, c in enumerate(ch)]
        return self.L[:n] if ch else None

    def detect_prev_old(self):
        b = self.L
        for p, q in PREV:
            if b.startswith(p) and len(b) > len(p) + 2:
                rest = bare(b[len(p):])
                if plain(rest)[0] == 'ρ' and plain(p)[-1] in VOW and not plain(rest).startswith('ρρ'):
                    continue
                if rest in self.verbset or (rest.endswith('ομαι') and rest[:-4] + 'ω' in self.verbset) or (rest.endswith('ω') and rest[:-1] + 'ομαι' in self.verbset) or drop_breath(rest.replace('ρρ', 'ρ', 1)) in {drop_breath(x) for x in ()} or (plain(rest).startswith('ρρ') and plain(rest)[1:] in {plain(x) for x in self.verbset}):
                    return p
        return None

    # ---- attested access ----
    def forms(self, tense=None, mood=None, voice=None, pn=None):
        r = collections.Counter()
        for tag, c in self.learn.items():
            if tense and tag[3] not in tense: continue
            if mood and tag[4] not in mood: continue
            if voice and tag[5] not in voice: continue
            if pn and (tag[1] + tag[2]) not in pn: continue
            r.update(c)
        return r

    def stems_from(self, cnt, endings, nu=False):
        """candidate stems: strip each attested form by the endings; returns Counter"""
        res = collections.Counter()
        for f, c in cnt.items():
            s = strip(f)
            if nu and s.endswith('ν'): s2 = s[:-1]
            else: s2 = None
            for e in sorted(set(endings), key=len, reverse=True):
                if e and s.endswith(e) and len(s) > len(e):
                    res[s[:-len(e)]] += c; break
                if e and s2 and s2.endswith(e) and len(s2) > len(e):
                    res[s2[:-len(e)]] += c; break
        return res

    def best(self, ctr):
        return ctr.most_common(1)[0][0] if ctr else None

    # ---- quantities ----
    def mark_long(self, stem):
        """add macrons to ambiguous α ι υ of the stem known to be long from attested forms"""
        sb = nfd(stem); base = [c for c in sb]
        # indices (in base-letter count) of ambiguous single vowels
        letters = []; i = 0
        for k, c in enumerate(sb):
            if not U.combining(c): letters.append(k)
        bl = [sb[k] for k in letters]
        n = len(bl)
        longpos = set()
        for f in self.allforms + [self.lemma]:
            if not strip(f).startswith(strip(stem)): continue
            d = nfd(f); li = -1
            for k, c in enumerate(d):
                if not U.combining(c): li += 1
                elif c == CIR and li < n:
                    # vowel li (or diphthong ending at li)
                    if bl[li].lower() in 'αιυ' and not (li > 0 and bl[li - 1].lower() in 'αεου' and bl[li].lower() in 'ιυ'):
                        longpos.add(li)
        if not longpos: return stem
        out = []
        li = -1
        for k, c in enumerate(sb):
            if not U.combining(c):
                li += 1
                if li - 1 in longpos and li - 1 >= 0 and out:
                    pass
            out.append(c)
            # after a vowel letter and its combining marks, insert macron: do at next base or end
        # insert macrons
        res = []; li = -1
        for k, c in enumerate(sb):
            if not U.combining(c):
                if li in longpos: res.append(MAC)
                li += 1
            res.append(c)
        if li in longpos: res.append(MAC)
        return nfc(''.join(res))

    # ---- augment ----
    def learn_map(self, un, au):
        if not un or not au: return
        un, au = strip(un), strip(au)
        k = 0
        while k < min(len(un), len(au)) and un[-1 - k] == au[-1 - k]: k += 1
        if k == 0: return
        a, b = un[:len(un) - k], au[:len(au) - k]
        if len(a) > 7 or len(b) > 8: return
        if (a, b) not in self.maps: self.maps.append((a, b))
    def aug(self, st):
        if st is None: return None
        s = strip(st)
        for a, b in SPECIAL_AUG:
            if s.startswith(a): return b + s[len(a):]
        for a, b in self.maps:
            if s.startswith(a) and (a or True):
                return b + s[len(a):]
        ch = getattr(self, 'chain', None)
        if ch and s.startswith(self.prev):
            return pv_join_aug(ch, s[len(self.prev):])
        return augment(s, bool(self.prev))
    def unaug(self, st):
        if st is None: return None
        s = strip(st)
        for a, b in self.maps:
            if b and s.startswith(b):
                return a + s[len(b):]
        # rule inverse for simplex consonant stems
        if not self.prev and s.startswith('ἐ') and len(s) > 2 and bare(s)[1] not in VOW and not (strip(self.L).startswith('ἐ') and plain(self.L)[1:2] == plain(s)[1:2]):
            r = s[1:]
            return r
        return None

    # ---- accent helpers ----
    def consprefix(self):
        p = self.prev
        if not p: return None
        ch = getattr(self, 'chain', None)
        if ch and len(ch) > 1:
            last = ch[-1][0]; base = PV_ASP.get(last, last)
            lp = {'ἐκ': 'ἐξ', 'ἐμ': 'ἐν', 'ἐγ': 'ἐν', 'ἐλ': 'ἐν'}.get(base, 'συν' if base.startswith('συ') else base)
            lp = drop_breath(lp)
            return ''.join(x[1] for x in ch[:-1]) + (lp[:-1] if lp in {drop_breath(v) for v in PV_VOWFINAL} else lp)
        if p in ('ἐκ', 'ἐξ'): return 'ἐξ'
        if p in ('ἐν', 'ἐμ', 'ἐγ'): return 'ἐν'
        if p.startswith('συ'): return 'συν'
        if p.startswith('ξυ'): return 'ξυν'
        if p in ('προ', 'περι'): return p
        if p in FULLV: return p[:-1]
        return p
    def R(self, w, optlong=False, aug_stem=None):
        r = rec(w, optlong)
        if r and aug_stem and self.prev:
            cp = self.consprefix(); sw = strip(w)
            if cp and sw.startswith(cp) and len(sw) > len(cp):
                lim = syl_count(sw[len(cp):])
                s = syllabify(r); pos = None
                for i, sy in enumerate(s):
                    if ACU in nfd(sy) or CIR in nfd(sy): pos = len(s) - i
                if pos and lim and pos > lim:
                    ws = syllabify(stripk(w))
                    circ = lim == 2 and is_long_syl(ws[-2]) and (not is_long_syl(ws[-1]) or bare(ws[-1]).endswith(('αι', 'οι')) and not optlong)
                    r = accent_at(w, lim, circ)
        return unmac(r) if r else r

    def put(self, key, form, src='g'):
        if form and key not in self.out:
            self.out[key] = unmac(nfc(form))

    # ---- present system ----
    def present(self):
        L = self.L
        dep = L.endswith('μαι')
        if L.endswith('μι') or (dep and not L.endswith('ομαι')) or not (L.endswith('ω') or L.endswith('ομαι')):
            return
        stem = L[:-4] if dep else L[:-1]
        cv = None
        if bare(stem)[-1:] in ('α', 'ε', 'ο') and syl_count(L) >= 2:
            cv = stem[-1]; stem = stem[:-1]
            if bare(cv) not in 'αεο': cv = None
        rest = strip(stem)
        if self.prev and rest.startswith(self.prev): rest = rest[len(self.prev):]
        mono = cv == 'ε' and plain(rest) in ('πλ', 'πν', 'θ', 'ρ', 'ρρ', 'δ', 'χ', 'ν', 'ζ')
        ETA_CONTRACT[0] = drop_breath(bare(L)) in ETA_VERBS or any(drop_breath(bare(L)).endswith(x) for x in ('χραομαι',))
        # Attic spelling of the present stem from the corpus (ττ for σσ, ᾄδω, αἴρω …)
        pres = self.forms('p', 'isomnp', 'am')
        cand = self.stems_from(pres, ['ω', 'εις', 'ει', 'ομεν', 'ετε', 'ουσι', 'ειν', 'ων', 'ουσα', 'οντος', 'οντα', 'οντες', 'οντας', 'οντων', 'ομαι', 'εται', 'ονται', 'εσθαι', 'ομενος', 'ομενοι', 'ομενον', 'ομενους', 'ομενων'], nu=True) if not cv else collections.Counter()
        if cand:
            top, n = cand.most_common(1)[0]
            import difflib
            if top != strip(stem) and n >= 3 and cand.get(strip(stem), 0) * 3 <= n and difflib.SequenceMatcher(None, bare(top), bare(stem)).ratio() >= 0.6:
                stem = top
        self.pstem, self.pcv, self.pmono, self.dep = stem, cv, mono, dep
        stemL = self.mark_long(stem)
        # imperfect augmented stem: learn from attested
        if cv:
            ce = {'ε': (['ουν', 'εις', 'ει', 'ουμεν', 'ειτε'], ['ουμην', 'ειτο', 'ουμεθα', 'εισθε', 'ουντο']),
                  'α': (['ων', 'ας', 'α', 'ωμεν', 'ατε'], ['ωμην', 'ατο', 'ωμεθα', 'ασθε', 'ωντο']),
                  'ο': (['ουν', 'ους', 'ου', 'ουμεν', 'ουτε'], ['ουμην', 'ουτο', 'ουμεθα', 'ουσθε', 'ουντο'])}[bare(cv)]
            if mono: ce = (['εον', 'εις', 'ει', 'εομεν', 'ειτε'], ['εομην', 'ειτο', 'εομεθα', 'εισθε', 'εοντο'])
            impa = self.stems_from(self.forms('i', 'i', 'a'), ce[0], nu=False); impm = self.stems_from(self.forms('i', 'i', 'mp'), ce[1])
        else:
            impa = self.stems_from(self.forms('i', 'i', 'a'), IMPF_A, nu=True); impm = self.stems_from(self.forms('i', 'i', 'mp'), IMPF_M)
        tail = lambda x: plain(x)[-1:]
        flt = lambda C: collections.Counter({k: v for k, v in C.items() if len(plain(stem)) <= 2 or tail(k) == tail(stem)})
        impa, impm = flt(impa), flt(impm)
        imp = impa + impm
        ist = self.best(imp)
        istv = {'a': self.best(impa) or ist, 'm': self.best(impm) or ist}
        if ist: self.learn_map(stem, ist)
        self.imp_attested = bool(ist)
        ast = ist or self.aug(stem)
        voices = ['m'] if dep else ['a', 'm']
        for v in voices:
            E = PRES_A if v == 'a' else PRES_M
            for mood in 'isom':
                ends = E[mood]
                if v == 'a' and mood == 'o' and cv and not mono: ends = CONTR_OPT_A[bare(cv)]
                for i, e in enumerate(ends):
                    if e is None: continue
                    self.put(f'p{mood}{v}{PN[i]}', self.thematic(stemL, cv, e, optlong=(mood == 'o' and i == 2) , mono=mono, contr_opt=(v == 'a' and mood == 'o' and cv and not mono)))
            av = istv[v] or ast
            for i, e in enumerate(IMPF_A if v == 'a' else IMPF_M):
                if av: self.put(f'ii{v}{PN[i]}', self.thematic(self.mark_long(av), cv, e, mono=mono, aug=True))
            inf = 'ειν' if v == 'a' else 'εσθαι'
            self.put(f'pn{v}', self.thematic(stemL, cv, inf, mono=mono))
            if v == 'a':
                pt = self.ptc_them(stemL, cv, mono)
            else:
                pt = [self.thematic(stemL, cv, e, mono=mono) for e in ('ομενος', 'ομενη', 'ομενον')]
            if all(pt): self.put(f'pp{v}', ', '.join(unmac(x) for x in pt))

    def ptc_them(self, stem, cv, mono=False):
        m = rec(stem + (cv or '') + 'ων')
        if not m: return [None]
        unc = [m, pers(stem + (cv or '') + 'ουσα', m), pers(stem + (cv or '') + 'ον', m)]
        if not cv or mono: return [unmac(x) for x in unc]
        return [unmac(contract(stem, cv, e, u)) if u else None for e, u in zip(('ων', 'ουσα', 'ον'), unc)]

    def thematic(self, stem, cv, e, optlong=False, mono=False, contr_opt=False, aug=False):
        if contr_opt:
            return accent_at(stem + e, 2, circ=e.endswith(('μεν', 'τε', 'εν')) and not e.endswith('ην'))
        if not cv:
            return self.R(stem + e, optlong, aug_stem=aug)
        unc = rec(stem + cv + e, optlong)
        if unc is None: return None
        if mono:
            if not re.match('^(ε|ει)', e):
                return unmac(unc)
        r = contract(stem, cv, e, unc)
        if r and aug and self.prev:
            r = self.fix_prev_acc(r, stem)
        return unmac(r) if r else None

    def fix_prev_acc(self, r, stem):
        return r

    # ---- future ----
    CF_A = ['ω', 'εις', 'ει', 'ουμεν', 'ειτε', 'ουσι', 'ειν', 'ων', 'ουσα', 'ουν', 'οιην', 'οιης', 'οιη', 'οιμεν', 'οιτε', 'οιεν']
    CF_M = ['ουμαι', 'ῃ', 'ειται', 'ουμεθα', 'εισθε', 'ουνται', 'εισθαι', 'ουμενος', 'ουμενη', 'ουμενον', 'ουμενοι', 'ουμενους', 'ουμενων', 'οιμην', 'οιο', 'οιτο']
    def future(self):
        fa = self.forms('f', None, 'a'); fm = self.forms('f', None, 'm')
        # contract future? accent on ending
        def ending_accented(f):
            d = nfd(f); s = strip(f)
            return syllabify(s) and (CIR in nfd(syllabify(f)[-1]) or (len(syllabify(f)) > 1 and CIR in nfd(syllabify(f)[-2]) and bare(s).endswith(('ουμεν', 'ειτε', 'ουσι', 'ουσιν', 'ουνται', 'ουμαι', 'ειται', 'εισθε', 'ουσα', 'ουντες'))))
        allf = fa + fm
        nc = sum(c for f, c in allf.items() if ending_accented(f))
        contr = nc > 0 and nc >= sum(allf.values()) / 2
        self.fcontr = contr
        if contr:
            st = self.best(self.stems_from(fa, self.CF_A, nu=True) + self.stems_from(fm, self.CF_M))
        else:
            st = self.best(self.stems_from(fa, PRES_A['i'] + PRES_A['o'] + ['ειν', 'ων', 'οντος', 'οντα', 'οντες', 'οντας', 'οντων', 'ουσα', 'ουσι'], nu=True)
                           + self.stems_from(fm, PRES_M['i'] + PRES_M['o'] + ['εσθαι', 'ομενος', 'ομενον', 'ομενοι', 'ομενους', 'ομενων', 'ομενῳ', 'ομενη', 'ει']))
        if not st: return
        # guard: future stem should end in σ/ξ/ψ for sigmatic futures
        if not contr and bare(st)[-1:] not in 'σξψ':
            return
        stL = self.mark_long(st)
        cv = 'ε' if contr else None
        tot = sum(fa.values()) + sum(fm.values())
        for v, has in (('a', fa), ('m', fm)):
            n = sum(has.values())
            if not has or n < 2 and tot > 3 or n < 0.1 * tot: continue
            if v == 'a' and self.L.endswith('μαι'): continue
            E = PRES_A if v == 'a' else PRES_M
            for mood in 'io':
                ends = E[mood]
                if v == 'a' and mood == 'o' and contr: ends = CONTR_OPT_A['ε']
                for i, e in enumerate(ends):
                    self.put(f'f{mood}{v}{PN[i]}', self.thematic(stL, cv, e, optlong=(mood == 'o' and i == 2), contr_opt=(v == 'a' and mood == 'o' and contr)))
            self.put(f'fn{v}', self.thematic(stL, cv, 'ειν' if v == 'a' else 'εσθαι'))
            pt = self.ptc_them(stL, cv) if v == 'a' else [self.thematic(stL, cv, e) for e in ('ομενος', 'ομενη', 'ομενον')]
            if all(pt): self.put(f'fp{v}', ', '.join(pt))

    # ---- aorist ----
    IRREG = {'βαίνω', 'γιγνώσκω', 'φύω', 'δύω', 'ἁλίσκομαι', 'βιόω', 'διδράσκω', 'ἵστημι', 'δίδωμι', 'τίθημι', 'ἵημι', 'εἶμι', 'εἰμί', 'οἶδα', 'φημί',
             'ἔχω', 'εἶπον', 'ἐρῶ', 'ὁράω', 'ἔρχομαι', 'φέρω', 'αἱρέω', 'ἐσθίω', 'τρέχω', 'πίνω', 'σκέλλω', 'πέτομαι', 'κάμνω', 'πάσχω', 'πίπτω',
             'γηράσκω', 'σβέννυμι', 'τλάω', 'φθάνω', 'πλέω', 'πνέω', 'θέω', 'ῥέω', 'χέω', 'καίω', 'κλαίω', 'λέγω', 'ἀγορεύω', 'ὄλλυμι', 'ἀπόλλυμι'}
    def is_irreg_aor(self):
        L = self.L
        if L.endswith('μι') or L.endswith('μαι') and not L.endswith('ομαι'): return True
        if not (L.endswith('ω') or L.endswith('ομαι')): return True
        bl = drop_breath(bare(L))
        for x in self.IRREG:
            if bl.endswith(drop_breath(bare(x))): return True
        return False

    def aorist(self):
        if self.is_irreg_aor(): return
        A = self.forms('a', None, 'a'); M = self.forms('a', None, 'm'); P = self.forms('a', None, 'p')
        # passive aorist (θη / η)
        api = self.stems_from(self.forms('a', 'i', 'p'), AP_I)
        apu = self.stems_from(self.forms('a', 'snpom', 'p'), ['ηναι', 'εις', 'ω', 'ῃς', 'ῃ', 'ωμεν', 'ητε', 'ωσι', 'ειην', 'ειης', 'ειη', 'ειμεν', 'ειτε', 'ειεν', 'εντος', 'εντα', 'εντες', 'εντας', 'εντων', 'εισα', 'εισης', 'εισαν', 'εν'])
        # accept only stems where the inf/ptc has accent on η/ει (θῆναι, θείς)
        au, un = self.best(api), self.best(apu)
        if au and un: self.learn_map(un, au)
        if au or un:
            self.apstem = un or self.unaug(au)
            aug = au or self.aug(un)
            if aug:
                for i, e in enumerate(AP_I): self.put(f'aip{PN[i]}', self.R(self.mark_long(aug) + e, aug_stem=True))
            u = self.apstem
            if u:
                uL = self.mark_long(u)
                for i, e in enumerate(['ω', 'ῃς', 'ῃ', 'ωμεν', 'ητε', 'ωσι']):
                    self.put(f'asp{PN[i]}', accent_at(u + e, syl_count(e), circ=True))
                for i, e in enumerate(['ειην', 'ειης', 'ειη', 'ειμεν', 'ειτε', 'ειεν']):
                    self.put(f'aop{PN[i]}', accent_at(u + e, 2, circ=(i >= 3)))
                im = 'ητι' if bare(u).endswith('θ') else 'ηθι'
                for i, e in ((1, im), (2, 'ητω'), (4, 'ητε'), (5, 'εντων')):
                    self.put(f'amp{PN[i]}', self.R(uL + e))
                self.put('anp', accent_at(u + 'ηναι', 2, circ=True))
                self.put('app', ', '.join([accent_at(u + 'εις', 1), accent_at(u + 'εισα', 2, circ=True), accent_at(u + 'εν', 1)]))
                # future passive (not for deponents)
                if not self.L.endswith('μαι'):
                    fs = uL + 'ησ'
                    for mood in 'io':
                        for i, e in enumerate(PRES_M[mood]):
                            self.put(f'f{mood}p{PN[i]}', self.R(fs + e, optlong=False))
                    self.put('fnp', self.R(fs + 'εσθαι'))
                    self.put('fpp', ', '.join(self.R(fs + e) for e in ('ομενος', 'ομενη', 'ομενον')))
        # active / middle: 1st or 2nd aorist?
        AM = A + M
        def sig(f, kind):
            s = strip(f)
            return s
        a1 = 0; a2 = 0
        for tag, c in self.learn.items():
            if tag[3] != 'a' or tag[5] not in 'am': continue
            for f, n in c.items():
                s = bare(f); d = nfd(f)
                if tag[4] == 'n':
                    if s.endswith('ειν') and CIR in nfd(syllabify(f)[-1]): a2 += n
                    elif s.endswith('εσθαι') and ACU in nfd(syllabify(f)[-2]): a2 += n
                    elif s.endswith('ασθαι') or (s.endswith('αι') and not s.endswith('ηναι')): a1 += n
                elif tag[4] == 'i':
                    if (tag[1] + tag[2]) in ('1s',) and s.endswith('α'): a1 += n
                    if (tag[1] + tag[2]) == '1s' and s.endswith('ον'): a2 += n
                    if (tag[1] + tag[2]) == '1s' and s.endswith('αμην'): a1 += n
                    if (tag[1] + tag[2]) == '1s' and s.endswith('ομην'): a2 += n
                    if (tag[1] + tag[2]) == '3p' and s.endswith('αν'): a1 += n
                    if (tag[1] + tag[2]) == '3s' and s.endswith('ατο'): a1 += n
                    if (tag[1] + tag[2]) == '3s' and s.endswith('ετο'): a2 += n
                    if (tag[1] + tag[2]) in ('1p',) and s.endswith('ομεν'): a2 += n
                    if (tag[1] + tag[2]) == '3p' and s.endswith('οντο'): a2 += n
                elif tag[4] == 'p' and tag[6:8] == 'mn' and tag[2] == 's':
                    if s.endswith('ας') or s.endswith('αμενος'): a1 += n
                    if s.endswith('ων') and ACU in nfd(syllabify(f)[-1]): a2 += n
        if not (a1 or a2): return
        kind = 1 if a1 >= a2 else 2
        if a1 and a2 and min(a1, a2) > max(a1, a2) / 3: return  # mixed: leave to the corpus
        self.akind = kind
        if kind == 1:
            ia = self.stems_from(self.forms('a', 'i', 'a'), A1_A['i'], nu=True) + self.stems_from(self.forms('a', 'i', 'm'), A1_M['i'])
            ua = self.stems_from(self.forms('a', 'snpom', 'am'), ['αι', 'ασθαι', 'ας', 'ασα', 'αν', 'αντος', 'αντα', 'αντες', 'αντας', 'αντων', 'ασι', 'αμενος', 'αμενοι', 'αμενον', 'αμενους', 'αμενων', 'αμενη', 'ω', 'ῃς', 'ῃ', 'ωμεν', 'ητε', 'ωσι', 'ωμαι', 'ηται', 'ωνται', 'αιμι', 'ειας', 'ειε', 'αιμεν', 'ειαν', 'αιτο', 'ον', 'ατω', 'ατε', 'ασθε'])
        else:
            ia = self.stems_from(self.forms('a', 'i', 'a'), IMPF_A, nu=True) + self.stems_from(self.forms('a', 'i', 'm'), IMPF_M)
            ua = self.stems_from(self.forms('a', 'snpom', 'am'), ['ειν', 'εσθαι', 'ων', 'ουσα', 'ον', 'οντος', 'οντα', 'οντες', 'οντας', 'οντων', 'ουσι', 'ομενος', 'ομενοι', 'ομενον', 'ομενους', 'ομενων', 'ομενη', 'ω', 'ῃς', 'ῃ', 'ωμεν', 'ητε', 'ωσι', 'ωμαι', 'ηται', 'ωνται', 'οιμι', 'οις', 'οι', 'οιμεν', 'οιεν', 'οιτο', 'ε', 'ετω', 'ετε', 'ου'])
        au, un = self.best(ia), self.best(ua)
        if au and un: self.learn_map(un, au)
        un = un or self.unaug(au); au = au or self.aug(un)
        if au and un and plain(au)[-1:] != plain(un)[-1:]:
            return
        Eind = (A1_A['i'], A1_M['i']) if kind == 1 else (IMPF_A, IMPF_M)
        auv = {'a': self.best(self.stems_from(self.forms('a', 'i', 'a'), Eind[0], nu=True)) or au,
               'm': self.best(self.stems_from(self.forms('a', 'i', 'm'), Eind[1])) or au}
        if kind == 1:
            for s in (au, un):
                if s and bare(s)[-1:] in VOW and bare(s)[-1:] not in 'ιυ' and not bare(s).endswith(('ευ', 'αυ', 'ου')):
                    return   # suspicious stem
        voices = [v for v, c in (('a', A), ('m', M)) if c]
        for v in voices:
            if kind == 1:
                E = A1_A if v == 'a' else A1_M
                if auv[v]:
                    for i, e in enumerate(E['i']): self.put(f'ai{v}{PN[i]}', self.R(self.mark_long(auv[v]) + e, aug_stem=True))
                if un:
                    uL = self.mark_long(un)
                    for mood in 'som':
                        for i, e in enumerate(E[mood]):
                            if e is None: continue
                            self.put(f'a{mood}{v}{PN[i]}', self.R(uL + e))
                    if v == 'a':
                        self.put('ana', acc_pen(uL + 'αι'))
                        m = rec(uL + 'ᾱς')
                        if m: self.put('apa', ', '.join(unmac(x) for x in (m, pers(uL + 'ασα', m), pers(uL + 'αν', m))))
                    else:
                        self.put('anm', self.R(uL + 'ασθαι'))
                        self.put('apm', ', '.join(self.R(uL + e) for e in ('αμενος', 'αμενη', 'αμενον')))
            else:
                if auv[v]:
                    for i, e in enumerate(IMPF_A if v == 'a' else IMPF_M): self.put(f'ai{v}{PN[i]}', self.R(self.mark_long(auv[v]) + e, aug_stem=True))
                if un:
                    uL = self.mark_long(un)
                    E = PRES_A if v == 'a' else PRES_M
                    for mood in 'som':
                        for i, e in enumerate(E[mood]):
                            if e is None: continue
                            if mood == 'm' and v == 'a' and i == 1:
                                f = accent_at(un + 'ε', 1) if bare(un) in {bare(x) for x in OXY2} else self.R(uL + e)
                            elif mood == 'm' and v == 'm' and i == 1:
                                f = accent_at(un + 'ου', 1, circ=True)
                            else:
                                f = self.R(uL + e, optlong=(mood == 'o' and i == 2))
                            self.put(f'a{mood}{v}{PN[i]}', f)
                    if v == 'a':
                        self.put('ana', accent_at(un + 'ειν', 1, circ=True))
                        self.put('apa', ', '.join([accent_at(un + 'ων', 1), accent_at(un + 'ουσα', 2, circ=True), accent_at(un + 'ον', 1)]))
                    else:
                        self.put('anm', accent_at(un + 'εσθαι', 2))
                        self.put('apm', ', '.join(self.R(uL + e) for e in ('ομενος', 'ομενη', 'ομενον')))

    # ---- perfect ----
    def perfect(self):
        if self.is_irreg_aor() or self.L.endswith('α'): return
        ra = self.forms('r', None, 'a')
        st = self.best(self.stems_from(self.forms('r', 'i', 'a'), RA_I, nu=True) + self.stems_from(self.forms('r', 'n', 'a'), ['εναι'])
                       + self.stems_from(self.forms('r', 'p', 'a'), ['ως', 'οτος', 'οτα', 'οτες', 'οτας', 'οτων', 'υια', 'υιας', 'ος']))
        if st and bare(st)[-1:] in 'κχφα' or (st and bare(st)[-1:] not in VOW):
            if st:
                sL = self.mark_long(st)
                for i, e in enumerate(RA_I): self.put(f'ria{PN[i]}', self.R(sL + e))
                self.put('rna', accent_at(st + 'εναι', 2))
                self.put('rpa', ', '.join([accent_at(st + 'ως', 1), accent_at(st + 'υια', 2, circ=True), accent_at(st + 'ος', 1)]))
                pl = self.plpf_stem(st)
                if pl:
                    for i, e in enumerate(LA_I): self.put(f'lia{PN[i]}', self.R(self.mark_long(pl) + e, aug_stem=True))
        self.perfect_mp()

    # ---- perfect middle/passive ----
    # Consonant stems assimilate before the endings (Smyth §409): labial λέλειμμαι -ψαι -πται -μμεθα -φθε, inf. -φθαι;
    # velar πέπραγμαι -ξαι -κται -γμεθα -χθε, -χθαι; dental (and most -ζω) πέπεισμαι -σαι -σται -σμεθα -σθε, -σθαι;
    # liquid ἤγγελμαι -σαι -ται -μεθα -θε, -θαι. The 3rd plural is periphrastic (-μένοι εἰσί, -μένοι ἦσαν).
    # The stem type is read from the attested μ-forms (-σμένος, -μμένος, -γμένος); an infinitive in -σθαι alone does not
    # show it (ἠγοράσθαι, πεποιῆσθαι), so a -ζω verb with a σ-aorist/future counts as dental; a ζ-verb with ξ, as velar.
    CONS = {'lab': ('μμ', ['μμαι', 'ψαι', 'πται', 'μμεθα', 'φθε', None], ['μμην', 'ψο', 'πτο', 'μμεθα', 'φθε', None], 'φθαι'),
            'vel': ('γμ', ['γμαι', 'ξαι', 'κται', 'γμεθα', 'χθε', None], ['γμην', 'ξο', 'κτο', 'γμεθα', 'χθε', None], 'χθαι'),
            'den': ('σμ', ['σμαι', 'σαι', 'σται', 'σμεθα', 'σθε', None], ['σμην', 'σο', 'στο', 'σμεθα', 'σθε', None], 'σθαι'),
            'liq': ('μ', ['μαι', 'σαι', 'ται', 'μεθα', 'θε', None], ['μην', 'σο', 'το', 'μεθα', 'θε', None], 'θαι'),
            # stems in ν: -σμ- before μ only (πέφασμαι πέφανσαι πέφανται, πεφάνθαι); in γχ, γγ: the nasal stays except before μ (ἐλήλεγμαι ἐλήλεγξαι ἐλήλεγκται). Smyth 407
            'nas': ('σμ', ['σμαι', 'νσαι', 'νται', 'σμεθα', 'νθε', None], ['σμην', 'νσο', 'ντο', 'σμεθα', 'νθε', None], 'νθαι'),
            'gng': ('γμ', ['γμαι', 'γξαι', 'γκται', 'γμεθα', 'γχθε', None], ['γμην', 'γξο', 'γκτο', 'γμεθα', 'γχθε', None], 'γχθαι')}
    def perfect_mp(self):
        MEN = ['μενος', 'μενοι', 'μενον', 'μενου', 'μενους', 'μενων', 'μενη', 'μενα', 'μενοις', 'μενης', 'μενην', 'μεναι', 'μενας', 'μενῳ']
        fin = self.forms('r', 'i', 'm') + self.forms('r', 'i', 'p')
        mu = self.stems_from(fin, ['μαι', 'μεθα']) + self.stems_from(self.forms('r', 'p', 'mp'), MEN)
        inf = collections.Counter({f: c for f, c in self.forms('r', 'n', 'mp').items()
                                   if not bare(f).endswith(('σεσθαι', 'ψεσθαι', 'ξεσθαι'))})   # future perfect, not perfect
        # consonant stems: the μ-forms show the consonant (-σμαι, -μμαι, -γμαι, -λμαι / -ρμαι)
        cons = collections.Counter()
        for st, c in mu.items():
            b = bare(st)
            # the ending took one μ: κατακεκομ|μένα, πεπραγ|μένα, ἠγορασ|μένα, ἠγγελ|μένα
            k = ('lab', st[:-1]) if b.endswith('μ') else ('vel', st[:-1]) if b.endswith('γ') else ('den', st[:-1]) if b.endswith('σ') else \
                ('liq', st) if b.endswith(('λ', 'ρ')) else None
            if k: cons[k] += c
        vst = collections.Counter()
        for st, c in (self.stems_from(fin, RM_I) + self.stems_from(self.forms('r', 'p', 'mp'), MEN) + self.stems_from(inf, ['σθαι'])).items():
            if plain(st)[-1:] in VOW: vst[st] += c
        L = plain(self.L)
        if not cons and vst and re.search('ζ(ω|ομαι)$', L):   # ἠγοράσθαι: a ζ-verb has no vowel stem
            sig = self.forms('af', None, 'am')
            velar = sum(c for f, c in sig.items() if re.search('ξ', bare(f)))
            dental = sum(c for f, c in sig.items() if re.search('σ', bare(f)))
            if velar > dental: vst = collections.Counter()      # no μ-form, -χθαι would be expected: leave to the corpus
            else: cons[('den', self.best(vst))] += 1; vst = collections.Counter()
        if cons:
            kind, B = self.best(cons)
            if kind == 'den' and re.search('[αυ]ιν(ω|ομαι)$|υν(ω|ομαι)$', L): kind = 'nas'
            elif kind == 'vel' and re.search('γ[γχ](ω|ομαι)$', L): kind = 'gng'
            _, IE, LE, IN = self.CONS[kind]
            ptc = [accent_at(B + IE[0][:-3] + e, 2) for e in ('μενος', 'μενη', 'μενον')]   # -σμένος, -μμένος, -γμένος, -λμένος
            if None in ptc: return
            pl3 = unmac(accent_at(B + IE[0][:-3] + 'μενοι', 2))
            BL = self.mark_long(B)
            for i, e in enumerate(IE):
                self.put(f'rim{PN[i]}', self.R(BL + e, aug_stem=True) if e else pl3 + ' εἰσί')   # not before the reduplication: ἀφῖγμαι
            self.put('rnm', acc_pen(BL + IN))
            self.put('rpm', ', '.join(ptc))
            pl = self.plpf_stem(B)
            if pl:
                for i, e in enumerate(LE): self.put(f'lim{PN[i]}', self.R(self.mark_long(pl) + e, aug_stem=True) if e else pl3 + ' ἦσαν')
            return
        st = self.best(vst)
        if st:
            sL = self.mark_long(st)
            for i, e in enumerate(RM_I): self.put(f'rim{PN[i]}', self.R(sL + e, aug_stem=True))
            self.put('rnm', acc_pen(sL + 'σθαι'))
            self.put('rpm', ', '.join(accent_at(st + e, 2) for e in ('μενος', 'μενη', 'μενον')))
            pl = self.plpf_stem(st)
            if pl:
                for i, e in enumerate(LM_I): self.put(f'lim{PN[i]}', self.R(self.mark_long(pl) + e, aug_stem=True))

    def plpf_stem(self, st):
        s = strip(st)
        cp = self.consprefix()
        p = self.prev
        if cp and s.startswith(cp) and len(s) > len(cp) and plain(s[len(cp):])[0] in VOW and plain(self.L[len(cp):])[:1] not in VOW:
            return s   # the perfect stem already has a vowel after the preverb (συν-εσκεύασμαι): no second augment
        if p and s.startswith(p) and len(s) > len(p) and plain(s[len(p):])[0] not in VOW:
            if p in ('περι',): return 'περιε' + s[len(p):]
            if p == 'προ': return None
            return cp + 'ε' + s[len(p):]
        if cp and s.startswith(cp) and len(s) > len(cp):
            rest = s[len(cp):]
            if plain(rest)[0] in VOW: return s
        if plain(s)[0] in VOW: return s
        return 'ἐ' + s

    def build(self):
        for fn in (self.present, self.future, self.aorist, self.perfect):
            try: fn()
            except Exception as ex:
                self.out.setdefault('_err', []).append(f'{fn.__name__}: {ex!r}')
        if 'πραυ' in plain(self.L):   # πραΰνω: υ is a separate vowel in every form
            for k, v in list(self.out.items()):
                if isinstance(v, str): self.out[k] = nfc(re.sub('(πρα[̄]?υ)(' + ACU + '|' + CIR + ')?(?!' + DIA + ')', lambda m: m.group(1) + DIA + (m.group(2) or ''), nfd(v)))
        if strip(self.lemma).endswith('ερχομαι'):
            # Attic: ἔρχομαι only in the indicative (and ptc/inf); the other moods come from εἶμι (Smyth 774)
            for k in [k for k in self.out if k[:3] in ('psm', 'pom', 'pmm')]: del self.out[k]
        return self.out
