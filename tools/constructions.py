"""Detect syntactic constructions from treebank XML and add them to a site data file.
usage: constructions.py treebank.xml data/xxx.json [book]
Writes data['C'] = [[token_index, code, [member indices], [governor indices]], ...]  (token indices are 0-based into W)"""
import sys, re, json, unicodedata as U
xmlf, dataf = sys.argv[1], sys.argv[2]
book = sys.argv[3] if len(sys.argv) > 3 else None
def nfc(s): return U.normalize('NFC', s)
G2W = {'ηι': 'η', 'ωι': 'ω'}      # GLAUx keeps the iota adscript of Burnet's capitals (Ἧι): ᾗ on the site; a question mark can be glued to its next word
def base(s): return nfc(''.join(c for c in U.normalize('NFD', s) if not U.combining(c))).lower()
toks = []; sid = 0; MANUAL = set()
for m in re.finditer(r'<sentence ([^>]*)>|<word ([^>]*)/>', open(xmlf, encoding='utf8').read()):
    if m.group(2) is None:
        sid += 1
        if 'analysis="manual"' in m.group(1): MANUAL.add(sid)
        continue
    m = type('M', (), {'group': lambda self, i, g=m.group(2): g})()
    a = dict(re.findall(r'(\w+)="([^"]*)"', m.group(1)))
    if book and a.get('div_book') != book: continue
    a['sid'] = sid; toks.append(a)
for n, t in enumerate(toks): t['n'] = n
SENT = {}
for t in toks: SENT.setdefault(t['sid'], []).append(t)
T = {t['id']: t for t in toks}
for t in toks:
    t['form'] = nfc(t['form']); t['lemma'] = nfc(t.get('lemma', ''))
    pt = t.get('postag', '---------').ljust(9, '-'); t['pt'] = pt
    r = t.get('relation', ''); t['rel'] = r.split('_')[0]
    t['kids'] = []
for t in toks:
    h = T.get(t.get('head'))
    if h: h['kids'].append(t)
def pos(t): return t['pt'][0]
def mood(t): return t['pt'][4]
def case(t): return t['pt'][7]
def tense(t): return t['pt'][3]
COORDISH = {'COORD', 'APOS', 'AuxX', 'AuxY', 'AuxG'}
def parent(t):
    """effective governor: climb over coordination nodes"""
    h = T.get(t.get('head'))
    while h is not None and h['rel'] in COORDISH and h['pt'][0] in 'cdu-' :
        h = T.get(h.get('head'))
    return h
def children(t):
    out = []
    for k in t['kids']:
        if k['rel'] in COORDISH and k['pt'][0] in 'cdu-':
            out += [x for x in k['kids'] if '_CO' in x.get('relation', '')]
        else: out.append(k)
    # shared dependents of a coordination this token belongs to
    h = T.get(t.get('head'))
    if '_CO' in t.get('relation', '') and h is not None:
        out += [x for x in h['kids'] if '_CO' not in x.get('relation', '') and x['pt'][0] not in 'u']
    return out
def kids(t, rel=None, c=None, lem=None):
    return [k for k in children(t) if (rel is None or k['rel'] in rel) and (c is None or case(k) in c) and (lem is None or k['lemma'] in lem)]
def phrase(t):
    """token + its attributive/article dependents (for highlighting a noun phrase)"""
    out = [t]
    for k in t['kids']:
        if k['rel'] in ('ATR',) and pos(k) in 'lanp' and pos(k) != 'v': out += phrase(k)
    return out
def is_inf(t): return pos(t) == 'v' and mood(t) == 'n'
def is_ptc(t): return pos(t) == 'v' and mood(t) == 'p'
TYGX = {'τυγχάνω', 'λανθάνω', 'φθάνω', 'διατελέω'}
PERC = {'οἶδα', 'ὁράω', 'αἰσθάνομαι', 'ἀκούω', 'πυνθάνομαι', 'γιγνώσκω', 'ἐπίσταμαι', 'μανθάνω', 'εὑρίσκω', 'ἐπιλανθάνομαι', 'μέμνημαι', 'ἀγγέλλω'}
ACCABS = {'ἔξεστι', 'ἔξειμι', 'δεῖ', 'πάρειμι', 'δοκέω', 'προσήκω', 'μέλω', 'πρέπω'}
# verbs whose infinitive shares the subject of the main verb (no accusative subject of their own)
SAMESUBJ = {'βούλομαι', 'ἐθέλω', 'θέλω', 'φυλάσσω', 'φυλάττω', 'πειράω', 'δύναμαι', 'ἐπιχειρέω', 'μέλλω', 'τολμάω', 'ἐπίσταμαι', 'ἄρχω', 'παύω', 'ὀκνέω', 'σπεύδω', 'σπουδάζω', 'ἐπιθυμέω', 'φοβέω', 'αἰσχύνω', 'διανοέομαι', 'προθυμέομαι', 'μανθάνω', 'οἶδα', 'ὄμνυμι', 'ἔρχομαι', 'ἦλθον', 'ἥκω', 'εἶμι', 'πορεύομαι', 'δέομαι', 'ὁρμάω'}
IMPERS_DAT = {'δοκέω', 'ἔξεστι', 'ἔξειμι', 'πρέπω', 'προσήκω', 'συμφέρω', 'ἀρέσκω'}
# personal constructions with nominative + infinitive
NCI_PASS = {'λέγω', 'ἀγγέλλω', 'νομίζω', 'ὁμολογέω', 'κρίνω', 'ὀνομάζω', 'καλέω', 'ἀπαγγέλλω', 'δείκνυμι'}
NCI_ACT = {'δοκέω', 'φαίνω', 'ἡγέομαι', 'οἴομαι', 'νομίζω', 'φημί', 'ὁμολογέω'}
GENV = {'ἀκούω', 'συνακούω', 'ἐπακούω', 'κατακούω', 'εἰσακούω', 'ἀκροάομαι', 'αἰσθάνομαι', 'πυνθάνομαι', 'ἐράω', 'ἐπιθυμέω', 'ἐπιμελέομαι', 'μέμνημαι', 'μιμνήσκω', 'ἄρχω', 'ἀμελέω', 'φείδομαι', 'ἅπτω', 'ἀντέχω', 'καταγιγνώσκω', 'κατηγορέω', 'ἀπέχω', 'τυγχάνω', 'δέομαι', 'δέω', 'μετέχω', 'ἐπιλανθάνομαι', 'φροντίζω', 'κρατέω', 'ἡγέομαι', 'θαυμάζω', 'ἀνέχω'}
SAY = {'λέγω', 'εἶπον', 'φημί', 'ἀγγέλλω', 'ἀπαγγέλλω', 'διαβάλλω', 'ἀποκρίνομαι', 'οἶδα', 'ἀκούω', 'νομίζω', 'αἰσθάνομαι', 'πυνθάνομαι', 'γιγνώσκω', 'ὁράω', 'δηλόω', 'ἐρωτάω', 'ὑπισχνέομαι', 'ἐπίσταμαι', 'ὀμνύω', 'οἴομαι', 'κηρύττω', 'κηρύσσω', 'ἐπιδείκνυμι', 'ἐννοέω', 'θαυμάζω', 'πείθω', 'ἀναπείθω', 'ἀπομνημονεύω', 'ἐμποιέω', 'διδάσκω', 'δείκνυμι', 'ἀποδείκνυμι', 'μανθάνω', 'λογίζομαι', 'ἡγέομαι', 'ἐλπίζω', 'μέμνημαι', 'πιστεύω', 'διηγέομαι', 'γράφω', 'ἐξαγγέλλω'}
ASKV = {'σκοπέω', 'σκέπτομαι', 'ἐρωτάω', 'ἐπισκοπέω', 'βουλεύω', 'ἐλέγχω', 'ὁράω', 'πυνθάνομαι', 'ζητέω', 'ἐξετάζω', 'οἶδα', 'θαυμάζω', 'ἐπισκέπτομαι', 'διασκοπέω', 'βασανίζω', 'ἀπορέω', 'λογίζομαι', 'ἐρομαι', 'ἔρομαι', 'ἀνερωτάω', 'ἐπανερωτάω', 'εἶπον', 'λέγω', 'ἀκούω', 'γιγνώσκω', 'μανθάνω', 'πειράω', 'φροντίζω', 'δοκιμάζω', 'ἐπίσταμαι'}
EPEX = {'ἱκανός', 'δεινός', 'οἷος', 'ἄξιος', 'ἐπιτήδειος', 'δυνατός', 'ἀδύνατος', 'ῥᾴδιος', 'χαλεπός', 'ἕτοιμος', 'πρόθυμος', 'καλός', 'ἡδύς', 'αἴτιος'}
SOUNDN = {'κραυγή', 'βοή', 'φωνή', 'θόρυβος', 'ψόφος', 'κτύπος'}
TIMEN = {'νύξ', 'ἡμέρα', 'μήν', 'χειμών', 'θέρος', 'ἔτος', 'ὥρα', 'ἑσπέρα'}
FEAR = {'φοβέω', 'δέδοικα', 'δείδω', 'ὀκνέω', 'ὀρρωδέω', 'εὐλαβέομαι', 'φυλάσσω', 'φυλάττω'}
ORDER = {'κελεύω', 'συντίθημι', 'ἐπιστέλλω', 'παραγγέλλω', 'προστάσσω', 'προστάττω', 'δέομαι', 'σκώπτω', 'κατηγορέω', 'αἰτιάομαι', 'ἐγκαλέω', 'θρυλέω', 'διαθρυλέω', 'διδάσκω'}
ACI_GOV = {'λέγω', 'εἶπον', 'φημί', 'νομίζω', 'οἴομαι', 'ἡγέομαι', 'δοκέω', 'κελεύω', 'βούλομαι', 'ἐθέλω', 'ἀξιόω', 'δεῖ', 'χρή', 'ἀγγέλλω', 'ἀπαγγέλλω', 'ὁμολογέω', 'ἐλπίζω', 'ὑποπτεύω', 'πιστεύω', 'πείθω', 'φάσκω', 'ἐάω', 'ἀπαγορεύω', 'παραγγέλλω', 'προστάσσω', 'προστάττω', 'δέομαι', 'εὔχομαι', 'ὄμνυμι', 'ὑπισχνέομαι', 'ἀκούω', 'πυνθάνομαι', 'γιγνώσκω', 'κρίνω', 'λογίζομαι', 'ἐπιτρέπω', 'κωλύω', 'συμβαίνει', 'συμβαίνω', 'ἔξεστι', 'ἔξειμι', 'προσήκω', 'πρέπω', 'ἀνάγκη', 'εἰκός', 'φαίνω', 'διανοέομαι', 'βουλεύω', 'ψηφίζομαι', 'δικαιόω', 'αἰτέω', 'προαγορεύω', 'ἀποκρίνομαι', 'διισχυρίζομαι', 'ἰσχυρίζομαι', 'μαρτυρέω', 'αἰτιάομαι', 'κατηγορέω', 'δηλόω', 'σημαίνω', 'γράφω', 'ἀποφαίνω', 'τεκμαίρομαι', 'εἰκάζω'}
THINKV = {'φημί', 'οἴομαι', 'ἡγέομαι', 'νομίζω', 'δοκέω', 'λέγω', 'εἶπον', 'ἐλπίζω'}
PARENTH = {'οἶμαι', 'οἴομαι', 'δοκέω', 'φημί', 'οἶδα'}
OPTEND = re.compile(r'(οιμι|οιο|οιτο|οιμεν|οιτε|οιεν|αιμι|ειας|ειε|ειεν|ειη|ειην|ίη|ιην|οῖεν|οίη|αῖεν|αιεν|οίμην)$')
def gov_of(x):
    """governor for display: climb over conjunctions/particles to the real head"""
    while x is not None and pos(x) in 'cdg' and x['lemma'] not in ('δεῖ', 'χρή'):
        x = parent(x)
    return x
def art_child(t): return any(k['lemma'] == 'ὁ' and k['rel'] in ('ATR', 'AuxY', 'AuxZ') for k in t['kids'])
def rawhead(t):
    h = T.get(t.get('head'))
    while h is not None and h['rel'] in COORDISH and h['pt'][0] in 'cdu-': h = T.get(h.get('head'))
    return h
def prep_before(t, span=6):
    """a preposition governs this word group: look left from the group's first word"""
    grp = [t] + [x for s in kids(t, {'SBJ'}) for x in phrase(s)]
    first = min(x['n'] for x in grp)
    for x in reversed(toks[max(0, first - span):first]):
        if x['sid'] != t['sid']: break
        if pos(x) == 'v' or x['form'] in (',', '·', '.', ';'): return False
        if pos(x) == 'r': return True
    return False
def sent(t): return SENT[t['sid']]
def an_ok(t, a):
    # ἄν right after ὅσπερ/ἅπερ/ὥσπερ/ἤ goes with an elided finite verb
    prv = toks[a['n'] - 1] if a['n'] else None
    if prv is not None and prv['lemma'] in ('ὅσπερ', 'ὥσπερ', 'ἤ', 'ὅς'): return False
    # a later optative / past indicative without its own ἄν in the same sentence takes this ἄν
    for v in sent(t):
        if v['n'] > a['n'] and v is not t and pos(v) == 'v' and (mood(v) in 'os' or (mood(v) == 'i' and tense(v) in 'ial')):
            between = [x for x in toks[a['n'] + 1:v['n']] if x['lemma'] in ('ὅτι', 'ὡς', 'εἰ', 'ἐπεί', 'ὅτε', 'ὅς', 'ἵνα', 'ὅπως')]
            if not between: return False
    return True
C = []
DONE = set()
def add(t, code, members, govs=(), key=None):
    if key is not None:
        if (code, key) in DONE: return
        DONE.add((code, key))
    C.append((t, code, [m for m in members if m is not t], [g for g in (gov_of(x) for x in govs) if g is not None and pos(g) == 'v']))
for t in toks:
    if pos(t) != 'v': continue
    p = parent(t)
    pl = p['lemma'] if p else ''
    sub = kids(t, {'SBJ'})
    # --- infinitives
    if is_inf(t):
        art = [k for k in t['kids'] if k['lemma'] == 'ὁ' and k['pt'][6] == 'n' and k['pt'][2] == 's']
        if p is not None and p['lemma'] == 'πρίν':
            add(t, 'prin', [p] + [x for s in sub for x in phrase(s)], [parent(p)] if parent(p) else [], key=p['id']); continue
        if p is not None and p['lemma'] == 'ὥστε':
            add(t, 'hoste_inf', [p] + [x for s in sub for x in phrase(s)], [parent(p)] if parent(p) else [], key=p['id']); continue
        if art:
            add(t, 'art_inf', art + [x for s in sub for x in phrase(s)]); continue
        # εἶναι under another infinitive / participle / adjective is not itself the head of the construction
        p = gov_of(p); pl = p['lemma'] if p else ''
        accs0 = [s for s in sub if case(s) == 'a']
        if p is not None and ((pos(p) == 'a' and p['lemma'] in EPEX) or (t['lemma'] == 'εἰμί' and pos(p) == 'v' and mood(p) in 'np' and not accs0)): pass
        else:
            accs = [s for s in sub if case(s) == 'a']
            same = pl in SAMESUBJ
            impers_dat = p is not None and pl in IMPERS_DAT and p['pt'][1] == '3' and p['pt'][2] == 's' and bool(kids(p, None, 'd'))
            # automatically parsed sentences: only with a known governing verb (saying, thinking, wishing, ordering, impersonals)
            if accs and t['sid'] not in MANUAL and pl not in ACI_GOV: accs = []
            if accs and not same and not impers_dat:
                pn = kids(t, {'PNOM'}, 'a')
                add(t, 'aci', [x for s in accs for x in phrase(s)] + pn, [p] if p else []); continue
            pnn = kids(t, {'PNOM'}, 'n')
            personal = p is not None and (p['pt'][1] in '12' or p['pt'][2] in 'pd' or bool(kids(p, {'SBJ'}, 'n')))
            if not accs and personal and mood(p) in 'iomsnp' and ((pl in NCI_PASS and p['pt'][5] == 'p') or pl == 'δοκέω' or pl == 'φαίνω' and p['pt'][5] in 'mp' or (pl in NCI_ACT and pnn)):
                add(t, 'nci', pnn + [x for s in kids(p, {'SBJ'}, 'n') for x in phrase(s)], [p]); continue
        anx = [k for k in t['kids'] if k['lemma'] == 'ἄν']
        if anx and an_ok(t, anx[0]): add(t, 'an_inf', anx, [p] if p else []); continue
        continue
    # --- participles
    if is_ptc(t):
        if p is not None and pl in TYGX and t['rel'] in ('ADV', 'ATV', 'AtvV', 'OBJ', 'PNOM') and not art_child(t):
            # τυγχάνω + genitive = 'obtain'; the participle must agree with the subject of the verb (nominative for a finite verb)
            if pl == 'τυγχάνω' and (any(case(k) == 'g' and pos(k) in 'npa' for k in children(p)) or any(case(x) == 'g' and pos(x) == 'n' for x in toks[p['n'] + 1:p['n'] + 4] if x['sid'] == p['sid'])): continue
            if mood(p) in 'ioms' and case(t) != 'n': continue
            add(p, 'tygx', [t], [p], key=p['id']); continue
        if p is not None and pl in PERC and t['rel'] in ('OBJ', 'ATV', 'AtvV', 'OCOMP') and not art_child(t):
            sub = [s for s in sub if case(s) == 'a'] or [s for s in sub if case(s) == case(t)]
            ss = [s for s in sub if s['pt'][2] == t['pt'][2] and (s['pt'][6] == t['pt'][6] or pos(s) == 'p')] or sub
            add(t, 'perc', [x for s in ss[:1] for x in phrase(s)], [p]); continue
        has_art = art_child(t)
        if case(t) == 'g' and t['rel'] in ('ADV',) and not has_art and (p is None or pos(p) == 'v'):
            if p is not None and pl in GENV: continue
            rh = rawhead(t)
            if rh is not None and pos(rh) in 'nr': continue
            if prep_before(t): continue
            nx = toks[t['n'] + 1] if t['n'] + 1 < len(toks) else None
            if nx is not None and is_ptc(nx) and case(nx) == 'g' and nx['pt'][2] == t['pt'][2]: continue   # stacked participles: the last one heads
            grp0 = min([t['n']] + [s['n'] for s in sub])
            if any(x['lemma'] in SOUNDN for x in toks[max(0, grp0 - 4):grp0] if x['sid'] == t['sid']): continue
            if t['n'] and toks[t['n'] - 1]['lemma'] == 'ὁ' and case(toks[t['n'] - 1]) == 'g': continue      # τοῦ … ἄρξαντος: attributive
            if any(x['lemma'] in GENV and pos(x) == 'v' for x in toks[t['n'] + 1:t['n'] + 5] if x['sid'] == t['sid']): continue
            gs = [s for s in sub if case(s) == 'g' and not (s['lemma'] in TIMEN and (s['pt'][2], s['pt'][6]) != (t['pt'][2], t['pt'][6])) and not any(pos(k) == 'm' for k in s['kids'])]
            add(t, 'gen_abs', [x for s in gs for x in phrase(s)] + kids(t, {'PNOM'}, 'g')); continue
        art_near = any(x['lemma'] == 'ὁ' and x['pt'][6] == 'n' for x in toks[max(0, t['n'] - 5):t['n']] if x['sid'] == t['sid'] and not any(pos(y) == 'v' for y in toks[x['n'] + 1:t['n']]))
        if case(t) == 'a' and t['rel'] == 'ADV' and t['lemma'] in ACCABS and t['pt'][2] == 's' and t['pt'][6] == 'n' and not has_art and not art_near and not prep_before(t, 3):
            add(t, 'acc_abs', []); continue
        neg_ou = any(k['lemma'] == 'οὐ' for k in t['kids'])
        h0 = T.get(t.get('head'))
        co_art = '_CO' in t.get('relation', '') and h0 is not None and any(is_ptc(k) and art_child(k) for k in h0['kids'])
        if tense(t) == 'f' and t['rel'] in ('ADV', 'ATV', 'AtvV') and not has_art and t['pt'][6] != 'n' and not neg_ou and not co_art \
                and t['lemma'] not in ('καλέω', 'τελέω') and not (p is not None and p['lemma'] in ('δῆλος', 'φανερός')) \
                and not (p is not None and p['lemma'] == 'εἰμί' and any(k['lemma'] in ('δῆλος', 'φανερός') for k in children(p))):
            hos = [k for k in t['kids'] if k['lemma'] == 'ὡς']
            add(t, 'fut_ptc', hos, []); continue
        anx = [k for k in t['kids'] if k['lemma'] == 'ἄν']
        if anx and an_ok(t, anx[0]):
            infk = [k for k in children(t) if is_inf(k)]
            if t['lemma'] in THINKV and infk: add(infk[0], 'an_inf', anx, [t])
            else: add(t, 'an_inf', anx, [p] if p else [])
            continue
        continue
    # --- finite verbs
    anx = [k for k in t['kids'] if k['lemma'] == 'ἄν']
    m = mood(t)
    if m == 'i' and OPTEND.search(base(t['form'])) and anx: m = 'o'     # optative mis-tagged as indicative
    if m == 'o':
        if anx: add(t, 'pot_opt', anx); continue
        if p is not None and (p['rel'] == 'AuxC' or pos(p) in 'c'):
            cj = p['lemma']; gov = gov_of(parent(p))
            gl = gov['lemma'] if gov else ''
            past = gov is not None and pos(gov) == 'v' and mood(gov) == 'i' and tense(gov) in 'ial'
            first_opt = min((x for x in children(p) if pos(x) == 'v' and mood(x) == 'o'), key=lambda x: x['n'], default=t)
            if cj in ('ἵνα', 'ὅπως'):
                if gl in FEAR: continue
                if cj == 'ὅπως' and (gl in SAY or gl in ASKV) and any(k['lemma'] == 'ἄν' for k in children(p) + t['kids']): continue
                if cj == 'ὅπως' and t['lemma'] in ('νομίζω', 'δοκέω', 'δύναμαι', 'βούλομαι'): continue
                add(first_opt, 'final_opt', [p], [gov] if gov else [], key=p['id']); continue
            if cj in ('ἐπεί', 'ἐπειδή', 'ὅτε', 'ὁπότε', 'ὁπόσος', 'ὅστις'):
                if past and gl not in SAY and gl not in ORDER and gl != 'δοκέω' and not any(k['lemma'] == 'ἄν' and mood(gov) == 'o' for k in gov['kids']):
                    add(first_opt, 'iter_opt', [p], [gov], key=p['id'])
                continue
            nxt = toks[p['n'] + 1] if p['n'] + 1 < len(toks) else None
            if cj == 'ὅτι' and nxt is not None and (nxt['pt'][8] == 's' or nxt['lemma'] in ('μάλιστα', 'τάχιστα')): continue
            if cj == 'ὅτι' or (cj == 'ὡς' and (gl in SAY or gl in ORDER)):
                if gov is not None and (past or (pos(gov) == 'v' and mood(gov) in 'np')):
                    add(first_opt, 'obl_opt', [p], [gov], key=p['id'])
                continue
            if cj == 'ὡς':
                nx2 = toks[p['n'] + 1] if p['n'] + 1 < len(toks) else None
                if gov is not None and gl not in FEAR and nx2 is not None and nx2['lemma'] in ('μή', 'ἄν') and not any(k['lemma'] in ('οὕτω', 'οὕτως') for k in gov['kids']):
                    add(first_opt, 'final_opt', [p], [gov], key=p['id'])
                continue
            if cj == 'εἰ':
                if gl in ASKV or any(k['lemma'] == 'ἤ' for k in children(p)) or any(x['lemma'] == 'ἤ' for x in children(t)): continue
                add(first_opt, 'ei_opt', [p], [gov] if gov else [], key=p['id']); continue
        i0 = toks.index(t)
        near = [x for x in toks[max(0, i0 - 6):i0 + 3] if x['lemma'] == 'ἄν' and x['sid'] == t['sid']]
        if near and not any(pos(x) == 'v' and mood(x) in 'ios' for x in toks[toks.index(near[0]) + 1:i0] if x is not t):
            add(t, 'pot_opt', near[:1]); continue
        wish = [k for k in t['kids'] if k['lemma'] in ('εἴθε',)] or [x for x in toks[max(0, i0 - 4):i0] if x['lemma'] == 'εἴθε']
        if wish: add(t, 'wish_opt', wish); continue
        continue
    if m == 'i' and anx and tense(t) in 'ial':
        # ἄν really belongs to an infinitive governed by a verb of saying/thinking
        if t['lemma'] in THINKV and any(is_inf(k) for k in children(t)): continue
        S_ = sent(t)
        cond = [x for x in S_ if x['lemma'] == 'εἰ' and not (x['n'] and toks[x['n'] - 1]['lemma'] in ('ἤ', 'ὡς', 'ὥσπερ')) and any(pos(v) == 'v' and mood(v) == 'i' and tense(v) in 'ial' for v in children(x))]
        iterative = any(x['lemma'] in ('ὁπότε', 'ὅτε', 'ἐπεί', 'ὅστις') for x in S_) and any(pos(v) == 'v' and mood(v) == 'o' for v in S_)
        optcond = any(x['lemma'] == 'εἰ' and x['n'] < t['n'] and any(pos(v) == 'v' and mood(v) == 'o' for v in children(x)) for x in S_)
        if cond and not iterative and not optcond:
            add(t, 'unreal', anx + cond[:1]); continue
        continue
    if m == 'i' and p is not None and p['lemma'] == 'ὥστε':
        if t['lemma'] in PARENTH and t['pt'][1] == '1': continue
        heads = sorted((x for x in children(p) if pos(x) == 'v' and mood(x) in 'i' and not (x['lemma'] in PARENTH and x['pt'][1] == '1')), key=lambda x: x['n'])
        h = heads[0] if heads else t
        if any(is_inf(x) and x['n'] < h['n'] and not (parent(x) is not None and parent(x)['lemma'] in ('ἔξεστι', 'ἔξειμι', 'δεῖ', 'δύναμαι')) for x in children(p)): continue
        add(h, 'hoste_ind', [p], [parent(p)] if parent(p) else [], key=p['id']); continue
# ---- align to W
data = json.load(open(dataf))
W = data['W']
idx = {}; wi = 0
words = [t for t in toks if pos(t) not in 'u' and t['form'] not in ('', '·', ',', '.', ';')]
BW = [base(w[0]) for w in W]
for k, t in enumerate(words):
    f = base(t['form'].lstrip(';·')); f = G2W.get(f, f)
    for j in range(wi, min(wi + 6, len(W))):
        if BW[j] == f:
            idx[t['id']] = j; wi = j + 1; break
    else:
        # resynchronise after a gap: the next three words must match in sequence
        nx = [base(x['form'].lstrip(';·')) for x in words[k + 1:k + 3]]
        for j in range(wi, min(wi + 400, len(W) - 2)):
            if BW[j] == f and BW[j + 1:j + 1 + len(nx)] == nx:
                idx[t['id']] = j; wi = j + 1; break
miss = sum(1 for t in words if t['id'] not in idx)
out = []
seen = set()
for t, code, mem, gov in C:
    if t['id'] not in idx: continue
    i = idx[t['id']]
    if (i, code) in seen: continue
    seen.add((i, code))
    out.append([i, code, sorted({idx[m['id']] for m in mem if m and m['id'] in idx}), sorted({idx[g['id']] for g in gov if g and g['id'] in idx})])
data['C'] = sorted(out)
json.dump(data, open(dataf, 'w'), ensure_ascii=False, separators=(',', ':'))
import collections
print(dataf, 'aligned', len(idx), 'of', len(words), 'miss', miss, collections.Counter(c[1] for c in out))
