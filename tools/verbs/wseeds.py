import re, json, unicodedata as U
import sys; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from gen import strip, plain, nfc
GR = r'[Ͱ-Ͽἀ-῿̀-ͯ]'
DIAL = {'эп.', 'ион.', 'поэт.', 'позд.', 'дор.', 'эол.', 'нов.', 'редко', 'лак.', 'гом.', 'тр.', 'неопр.', 'учащ.', 'прич.', 'д.', 'сосл.', 'жел.', 'пов.', 'неп.', 'инф.'}
def no_breath_vowel(part):
    d = U.normalize('NFD', part)
    return d[:1] and plain(d[0]) in 'αεηιουω' and not any(c in d[:3] for c in ('\u0313', '\u0314'))
def expand(lem, part, tag):
    if not part.startswith('-') and no_breath_vowel(part):
        # Weisman writes endings without a hyphen: "κοιμίζω, б. ίσω, атт. ιῶ" = κοιμίσω, κοιμιῶ
        if tag[3] != 'f': return None
        L = strip(lem); st = L[:-4] if L.endswith('ομαι') else L[:-1]
        if plain(st)[-1:] in 'αεο' and plain(L).endswith(('αω', 'εω', 'οω', 'αομαι', 'εομαι', 'οομαι')):
            return nfc(st[:-1] + part)   # contract verb: the ending replaces the stem vowel (πηδάω, ήσομαι)
        v = plain(part)[0]; k = plain(st).rfind(v)
        if k <= 0: return None
        return nfc(st[:k] + part)
    if not part.startswith('-'):
        return part
    if tag[3] != 'f': return None
    p = part.lstrip('-')
    L = strip(lem)
    for e in ('έομαι', 'άομαι', 'όομαι', 'έω', 'άω', 'όω', 'ομαι', 'ω'):
        if L.endswith(strip(e)): st = L[:-len(strip(e))]; break
    else: return None
    pp = plain(p)
    if pp[0] in 'αεηιουω':
        if plain(L).endswith(('εω', 'αω', 'οω', 'εομαι', 'αομαι', 'οομαι')): return nfc(st + p)
        return None
    if pp[0] == 'σ' and plain(st)[-1:] in 'αεηιουω': return nfc(st + p)
    if pp[0] == 'ψ':
        st2 = re.sub('(π|β|φ|πτ)$', '', st)
        return nfc(st2 + p) if st2 != st else None
    if pp[0] == 'ξ':
        st2 = re.sub('(κ|γ|χ|σσ|ττ)$', '', st)
        return nfc(st2 + p) if st2 != st else None
    return None
def seeds(lem, entry):
    head = entry[:320]
    # stop at the first numbered sense or the first long Russian word run after forms
    toks = re.findall(r'\(|\)|[^\s,;()]+', head)
    out = []; label = []; skip = False; depth = 0; i = 0; attic = False; last_lab = ''
    while i < len(toks):
        t = toks[i]
        if t == '(': depth += 1; i += 1; continue
        if t == ')': depth = max(0, depth - 1); i += 1; continue
        if re.fullmatch(GR + '+', t.lstrip('-')) and t.lstrip('-'):
            if (label or attic and last_lab) and depth == 0 and not skip:
                lab = ' '.join(label) if label else last_lab
                last_lab = lab
                tag = None
                f = t
                pf = plain(f)
                if 'стр' in lab and ('пр' in lab): tag = 'v1srim---'
                elif 'пр. с.' in lab or lab.startswith('пр.'): tag = 'v1srim---' if pf.endswith('μαι') else 'v1sria---'
                elif 'б.' in lab:
                    tag = 'v1sfip---' if 'стр' in lab else 'v1sfim---' if (pf.endswith('μαι') or 'ср' in lab) else 'v1sfia---'
                elif 'ао' in lab:
                    if 'стр' in lab or (pf.endswith('ην') and not pf.endswith('μην')): tag = 'v1saip---'
                    elif pf.endswith('μην') or 'ср' in lab: tag = 'v1saim---'
                    else: tag = 'v1saia---'
                if tag:
                    g = expand(lem, f, tag)
                    if g and len(plain(g)) > 2:
                        if attic: out.insert(0, (tag, g)); out.insert(0, (tag, g))   # Attic form preferred (counts twice)
                        else: out.append((tag, g))
                    attic = False
            label = []; skip = False
            i += 1; continue
        if t in DIAL: skip = True; label = []; i += 1; continue
        if re.fullmatch(r'[а-яё]{1,4}\.|αρ\.|\d\.?|[а-яё]{1,3}', t):
            if t in ('атт.',): attic = True; i += 1; continue
            label.append(t); i += 1; continue
        if re.search('[а-яё]{5,}', t): break   # meaning starts
        i += 1
    return out
if __name__ == '__main__':
    W = json.load(open(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))+'/data/weisman.json'))
    for l in ['λάμπω', 'πέμπω', 'λαμβάνω', 'τρέπω', 'ἄγω', 'κρίνω', 'εὐλαβέομαι', 'λύω', 'παιδεύω']:
        print(l, seeds(l, W.get(l, '')))
