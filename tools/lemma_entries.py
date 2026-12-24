"""Morphological lemma vs. main dictionary entry (editorial rule of Dec 2026, see EDITORIAL.md).

Forms of εἶμι 'go' and its compounds keep their own morphological lemma (ἰών → εἶμι, προϊόντες → πρόειμι,
ἀπιών → ἄπειμι) but are linked to the main dictionary entry of the suppletive ἔρχομαι verb
(ἔρχομαι, προέρχομαι, ἀπέρχομαι), so that vocabulary and dictionary stay unified.

In the data a lemma entry L may have an 8th field: the key of its main dictionary entry.
Keys of εἶμι compounds carry the tag ' (εἶμι)' (ἄπειμι (εἶμι)), because the same spelling is also
a compound of εἰμί 'be' (ἄπειμι 'be away'); LSJ separates them as two homonyms in the same way.

The form decides: the stem after the prefixes must be a form of εἶμι (ἰ-/ᾐ-: ἰέναι, ἰών, ἴωμεν, ᾔει, ᾖσαν …).
Forms that are spelt alike in εἶμι and εἰμί (ἄπεισι, πάρει, ἄπειμι) keep the tagger's choice:
under an ἔρχομαι compound they count as εἶμι, under an εἰμί compound they stay εἰμί.

apply(d, gloss_of) changes one text-like dict {W, L, P} in place and returns the number of changed tokens.
gloss_of(key) -> [display, pos, en, ru, ka] or None, for main entries the text does not contain yet.
"""
import re, unicodedata as U

N = lambda s: U.normalize('NFC', s)


def plain(s):
    """lower case, no accents or breathings, iota subscript kept as ῃ / ᾳ / ῳ"""
    s = U.normalize('NFD', N(s).lower().replace('’', '').replace("'", ''))
    out = ''.join(c for c in s if c == 'ͅ' or not U.combining(c))
    return N(out).replace('ῃ', 'ῃ').replace('ᾳ', 'ᾳ').replace('ῳ', 'ῳ')


PRE = ['συνδιεξ', 'αντεπεξ', 'αντιπροσ', 'αντιπαρ', 'επιπαρ', 'προσαν', 'επεισ', 'συναπ', 'συνεξ', 'διεξ', 'επεξ', 'υπεξ',
       'αντεξ', 'επαν', 'προσ', 'περι', 'εισ', 'παρ', 'προ', 'συν', 'κατ', 'μετ', 'εξ', 'απ', 'επ', 'δι', 'αν', 'υπ', 'αντ']
STEM_IBO = re.compile(r'^(ιμεν|ιτε|ιασιν?|ιω|ιῃς|ιῃ|ιωμεν|ιητε|ιωσιν?|ιοιμι|ιοις|ιοι|ιοιμεν|ιοιτε|ιοιεν|ιοιην|ιθι|ιτω|ιοντων'
                      r'|ιεναι|ιων|ιον|ιουσ\w*|ιοντ\w*|ῃα|ῃειν|ῃεις|ῃει|ῃμεν|ῃτε|ῃεσαν|ῃσαν|ηειν|ηεις|ηει|ηεσαν)$')
STEM_AMB = re.compile(r'^(ειμι|ει|εισιν?)$')     # εἶμι / εἰμί alike once accents are gone


def stem_kind(form):
    """'ibo' (only εἶμι), 'amb' (εἶμι or εἰμί) or None"""
    p = plain(form)
    found = set()
    def rec(s, depth):
        if STEM_IBO.match(s):
            found.add('ibo')
        elif STEM_AMB.match(s):
            found.add('amb')
        for pr in PRE:
            if s.startswith(pr) and len(s) > len(pr):
                rec(s[len(pr):], depth + 1)
    rec(p, 0)
    return 'ibo' if 'ibo' in found else 'amb' if 'amb' in found else None


# main entry (ἔρχομαι verb) -> morphological lemma (εἶμι verb)
MAIN2IBO = {
    'ἔρχομαι': 'εἶμι', 'ἀπέρχομαι': 'ἄπειμι', 'εἰσέρχομαι': 'εἴσειμι', 'ἐξέρχομαι': 'ἔξειμι', 'ἐπέρχομαι': 'ἔπειμι',
    'προσέρχομαι': 'πρόσειμι', 'παρέρχομαι': 'πάρειμι', 'προέρχομαι': 'πρόειμι', 'περιέρχομαι': 'περίειμι',
    'συνέρχομαι': 'σύνειμι', 'κατέρχομαι': 'κάτειμι', 'διέρχομαι': 'δίειμι', 'διεξέρχομαι': 'διέξειμι',
    'μετέρχομαι': 'μέτειμι', 'ἀνέρχομαι': 'ἄνειμι', 'ἐπανέρχομαι': 'ἐπάνειμι', 'ἐπεξέρχομαι': 'ἐπέξειμι',
    'ἀντεπεξέρχομαι': 'ἀντεπέξειμι', 'συνεξέρχομαι': 'συνέξειμι', 'συνδιεξέρχομαι': 'συνδιέξειμι',
    'ἐπιπαρέρχομαι': 'ἐπιπάρειμι', 'ἀντεξέρχομαι': 'ἀντέξειμι', 'ὑπεξέρχομαι': 'ὑπέξειμι',
    'ἀντιπαρέρχομαι': 'ἀντιπάρειμι', 'ἀντιπροσέρχομαι': 'ἀντιπρόσειμι', 'συναπέρχομαι': 'σύναπειμι',
    'ἐπεισέρχομαι': 'ἐπείσειμι', 'ὑπέρχομαι': 'ὕπειμι', 'περιέρχομαι': 'περίειμι',
}
IBO2MAIN = {v: k for k, v in MAIN2IBO.items()}
# εἰμί compounds spelt like an εἶμι compound: their clear εἶμι forms (συνῄει, παριοῦσι) move to the εἶμι lemma
EIMI_HOMOGRAPH = {'ἄπειμι', 'δίειμι', 'πάρειμι', 'ἔπειμι', 'πρόσειμι', 'σύνειμι', 'μέτειμι', 'περίειμι', 'ἔξειμι', 'ὕπειμι', 'κάτειμι', 'ἄνειμι'}
TAG = ' (εἶμι)'


def ibo_key(base):
    return base if base == 'εἶμι' else base + TAG


def base_of(key):
    return key[:-len(TAG)] if key.endswith(TAG) else key


def apply(d, gloss_of):
    W, L = d['W'], d['L']
    idx = {N(l[0]): i for i, l in enumerate(L)}

    def ensure(key, main):
        """index of the εἶμι-lemma entry linked to main, created if needed"""
        m = L[idx[main]] if main in idx else None
        g = gloss_of(main) or ((m[1:5] + [m[6]]) if m else None)
        if key in idx:
            l = L[idx[key]]
            if len(l) < 8:
                l.append(main)
            else:
                l[7] = main
            for k, gi in ((3, 2), (4, 3), (6, 4)):       # empty meanings: take the main entry's
                if g and not str(l[k]).strip():
                    l[k] = g[gi]
            return idx[key]
        en, ru, ka = (g[2], g[3], g[4]) if g else ('go', 'идти', 'სვლა')
        L.append([key, key, 'verb', en, ru, 0, ka, main])
        idx[key] = len(L) - 1
        return idx[key]

    def ensure_main(main):
        if main in idx:
            return
        g = gloss_of(main)
        if g:
            L.append([main, g[0], g[1], g[2], g[3], 0, g[4]])
            idx[main] = len(L) - 1

    # εἶμι-only lemmas already in the text (πρόειμι, εἴσειμι): rename in place, keep their own meaning
    for i, l in enumerate(L):
        b = N(l[0])
        if b in IBO2MAIN and b not in EIMI_HOMOGRAPH and b != 'εἶμι' and ibo_key(b) not in idx:
            l[0] = l[1] = ibo_key(b)
            del idx[b]; idx[l[0]] = i
    n = 0
    for w in W:
        lem = N(L[w[1]][0])
        if lem.endswith(TAG) or (lem == 'εἶμι'):
            base = base_of(lem)       # already an εἶμι lemma: make sure of the link
            main = IBO2MAIN.get(base)
        elif lem in MAIN2IBO:
            if not stem_kind(w[0]):
                continue      # ἐλθεῖν, ἀπελθών …: forms of ἔρχομαι itself
            base, main = MAIN2IBO[lem], lem
        elif lem in IBO2MAIN and lem not in EIMI_HOMOGRAPH:
            base, main = lem, IBO2MAIN[lem]           # πρόειμι, εἴσειμι: εἶμι-only lemmas
        elif lem in EIMI_HOMOGRAPH and stem_kind(w[0]) == 'ibo':
            base, main = lem, IBO2MAIN.get(lem)       # συνῄει under σύνειμι 'be with'
            if not main:
                continue
        else:
            continue
        ensure_main(main)
        if main not in idx:
            continue          # no main entry anywhere: leave the lemma as it is
        k = ensure(ibo_key(base), main)
        if w[1] != k:
            w[1] = k
            n += 1
    return n


def recount(d):
    cnt = {}
    for w in d['W']:
        cnt[w[1]] = cnt.get(w[1], 0) + 1
    for i, l in enumerate(d['L']):
        l[5] = cnt.get(i, 0)
