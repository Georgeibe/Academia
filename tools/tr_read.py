#!/usr/bin/env python3
"""What of a translation was READ beside the Greek, and for what, in the state it is in now (stage A05).
The owner's rule (Dec 22, 2026): every translation (Plato, Xenophon, other prose) is read whole, section by section, for its sense. Later only what
changed, what was never read well enough, and the context that depends on it. Programs (cuts, speakers, counts) do not replace it.
Two scopes, never one for the other:
  sense   the section says what the Greek section says (answers question 6 of references/translations.md)
  cut     only that the section BEGINS at the right word (question 5). It says nothing about the sense of what follows
Completeness, the translator's words and the speakers (questions 1-4) are the business of programs and are not recorded here.

One line per section and scope in tools/stages/evidence/WORK/A05.read.tsv: file, language, section, scope, verdict, reader, date, note, hash of what
was read. sense: the Greek and the translation of the section and, where a Greek sentence runs over a border, the neighbour on the other side of it, also
in the next file of a work in several books. What the hash covers must have been shown: take compares the sheet's own hash, context included, with the text of now.
cut: the last and first 15 words on both sides of the border, Greek and translation (the beginning of a book is a heading in print, no cut). If the text behind the hash changes, this line no longer
counts, and no other.
usage: tr_read.py coverage [WORK]                    all works: cuts and sections with valid proof, by language: what is left
       tr_read.py translator [WORK]                  the verdicts "translator" by work, language and kind (a guess where the line does not say it): how many name the page seen
       tr_read.py excuses [--apply yes]              languages in registry.json (sense_reading.published_before) whose reading is complete; with --apply they are taken off, so that a later hole blocks
       tr_read.py status WORK [LANG]                 sense: read / to read again (changed) / never read, per file and language
       tr_read.py changes [WORK]                      what stops a publication: changed words, moved cuts, new translations not read; old proof; open errors
       tr_read.py todo TEXT LANG [N]                  the next N sections to read: Greek and translation side by side, with their context
       tr_read.py record TEXT LANG LINES.tsv --by READER [--scope cut]
                                                      LINES: section<TAB>ok|translator|error<TAB>note. READER = main-ai, agent, human:NAME
       tr_read.py pack DIR TEXT LANG [TEXT LANG …] [--size 80] [--only changed]     changed: only what stops a publication, not the rest of an unread translation
                                                      sheets for agents (skill anagnosis-translation-review): only sections without valid proof, Greek and translation, neighbours as context
       tr_read.py take SHEET ANSWER.tsv --by READER   the agent's answer to a sheet: text|language|section, verdict, small words, finding; and one line CODE, the code of the sheet. Taken only whole and only if the text is still the sheet's
       tr_read.py import LINES.tsv --by READER --date DATE --evidence FILE --at COMMIT
                                                      earlier proof kept in another journal. LINES: file<TAB>language<TAB>section<TAB>cut|sense. A line is taken
                                                      over only if the text read (the state of COMMIT) is the text of now, and only if FILE says of this very section that it was read and right: in a line text,
                                                      language, section, scope, ok (a cut also: moved, stays), or by a line of tools/stages/evidence_map.tsv that quotes the words of FILE; READER may be "ai" (which: see FILE)
Weaker than a reading, never counted as one: "taken over without a section list" (FILE does not name the section); "no signature" (human:NAME without his own line).
Verdicts. ok: the section says what the Greek says. translator: a HISTORICAL translator left out, added or understood something otherwise himself; the note
names the Greek words and its kind, "kind: omission" (words left out), "kind: addition", "kind: altered" (another word, perhaps a misprint of the copy) or
"kind: understanding"; nothing is changed. For the first three the page of his edition must have been seen, otherwise it may be a fault of the digital copy:
"page: SCAN nLEAF", SCAN as in the third column of tools/stages/tr_scans.tsv, in a line whose first column names this text and language (or "page: print_checks.tsv:TEXT|PLACE", this text and a place in this section). Older lines without it are shown as "page not named". error: a fault of this site (its own translation) or of the digital copy, still to be corrected.
A line is written for each section named, never for "all". "error" and "translator" need a note; "error" keeps the stage open until the section is corrected and
read again. A "human" line counts only with that person's own line in tools/stages/human_signoff.tsv: TEXT|A05.read|NAME|DATE|LANG SCOPE|CODES, one code for each
section (text, verdict, note, name and what was read). Neither Claude nor a program writes that line."""
import collections, datetime, difflib, functools, json, os, re, secrets, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import stages as s
READERS = ('main-ai', 'agent'); HUMAN = r'human:[^|\t]*[^|\t\s]'; SCOPES = ('sense', 'cut'); HISTORICAL = collections.defaultdict(lambda: ('en', 'ru'), apology=('en', 'ru', 'ka'), anabasis=('en',), memorabilia=('en',), xapology=('en',), symposium=('en',), oeconomicus=('en',)); EDGE = 15; HEAD = '#file\tlanguage\tsection\tscope\tverdict\tread by\tdate\tnote\thash of what was read\n'
def path(work): return s.evp(work, 'A05', 'read')
def family(text): return re.sub(r'-\d+$', '', text)
def tr_of(T, page, n):
    for k in (f"{page}{'abcde'[n - 1]}" if isinstance(n, int) and 1 <= n <= 5 else None, f'{page}.{n}'):
        if k and k in T: return T[k] if isinstance(T[k], str) else json.dumps(T[k], ensure_ascii=False)
    return ''
def table(d, lang): T = d['tr'][lang]; return [(f'{p[0]}.{x[0]}', x[1].strip(), tr_of(T, p[0], x[0]).strip()) for p in d['pages'] for x in p[1]]
def edges(d, lang):
    """{section: hash of the words round its beginning}; the first section has no cut"""
    S = table(d, lang); last, first = lambda t: ' '.join(t.split()[-EDGE:]), lambda t: ' '.join(t.split()[:EDGE])
    return {k: s.h('\x1f'.join((last(g0), last(t0), first(g), first(t)))) for (_, g0, t0), (k, g, t) in zip(S, S[1:])}
def hashes(d, lang, scope, near=None): return edges(d, lang) if scope == 'cut' else {k: v[0] for k, v in state(d, lang, near).items()}
def ends(g): return bool(re.search(r'[.;!·:][\s\]⟩†”"»)]*$', g))                    # the Greek sentence (or colon) ends with the section
def covered(prev, cur, after): return ([prev] if prev and not ends(prev[1]) else []) + [cur] + ([after] if after and not ends(cur[1]) else [])
def sig(dep): return s.h('\x1f'.join(g + '\x1e' + t for _, g, t in dep))
def near(P, i, lang):
    """the section before (-1) or after (1) file i of a work, in the file beside it: (TEXT|section, Greek, translation) or None"""
    def get(step):
        j = i + step; S = table(P[j][2], lang) if 0 <= j < len(P) and (P[j][2].get('tr') or {}).get(lang) else None
        return (f'{P[j][1]}|{S[0 if step > 0 else -1][0]}', *S[0 if step > 0 else -1][1:]) if S else None
    return get
def state(d, lang, near=None): return state_of(table(d, lang), near)
def state_of(S, near=None):
    """{section: (hash, [sections the hash covers])} of one translation"""
    at = lambda j: S[j] if 0 <= j < len(S) else near(-1 if j < 0 else 1) if near else None
    D = {S[i][0]: covered(at(i - 1), S[i], at(i + 1)) for i in range(len(S))}; return {k: (sig(v), [x[0] for x in v]) for k, v in D.items()}
def place(text): P = s.parts(family(text)); return P, next((i for i, x in enumerate(P) if x[1] == text), None)
def beside(text, lang): P, i = place(text); return near(P, i, lang)
def lines(work, scope='sense'):
    """the last line of each (file, language, section) for this scope"""
    return {tuple(r[:3]): r for r in s.rows(path(work), '\t') if len(r) == 9 and r[3] == scope}
def survey(work, scope='sense'):
    """[(file, language, {section: 'read' | 'error' | 'changed' | 'never' | 'unlisted' | 'unsigned' | 'unknown'})]"""
    L = lines(work, scope); out = []; P = s.parts(work)
    for i, (_, name, d) in enumerate(P):
        for lang in (l for l, t in (d.get('tr') or {}).items() if t):
            out.append((name, lang, {k: standing(L.get((name, lang, k)), hash_) for k, hash_ in hashes(d, lang, scope, near(P, i, lang)).items()}))
    return out
def standing(r, hash_):
    if not r: return 'never'
    if r[8] != hash_: return 'changed'
    if r[4] not in ('ok', 'translator'): return 'error'
    return flaw(r) or 'read'
def flaw(r):
    """why a line is no reading at all, whatever its text and verdict: nobody who may read, a person without his signature, proof that does not name the section; None = valid"""
    if r[5] not in READERS + ('ai',) and not re.fullmatch(HUMAN, r[5]): return 'unknown'
    if r[5].startswith('human:') and not signed(r): return 'unsigned'
    return 'unlisted' if (r[5] == 'ai' or re.fullmatch(r'tools/\S+\.\w+', r[7])) and not supported(r[7], *r[:4]) else None
def code(r): return s.h('\x1f'.join((*r[:6], r[7], r[8])))
def signed(r):
    """the person's own line for exactly this reading (tools/stages/human_signoff.tsv); a line for another state, verdict or name does not serve"""
    return any(len(x) >= 6 and x[:3] == [r[0], 'A05.read', r[5][6:]] and x[3].strip() and x[4].split() == [r[1], r[3]] and code(r) in x[5].split() for x in s.rows(os.path.join(s.SD, 'human_signoff.tsv')))
@functools.lru_cache(None)
def body_of(evidence): p = os.path.join(s.ROOT, evidence); return open(p, encoding='utf8').read() if os.path.isfile(p) else ''
@functools.lru_cache(None)
def named(body):
    """{(text, language, section, scope or ''): verdict}: what an evidence file says itself, one line for each section: text, language, section[, scope], verdict; the last line
    counts. The id of an item (cut:TEXT:…) is a question of a program, no reading"""
    out = {}
    for l in body.split('\n'):
        c = [x.strip() for x in re.split(r'[\t|]', l)] + ['', '']
        if l.startswith('#') or len(c) < 5 or not re.fullmatch(r'\d+(\.\d+|[a-e])', c[2]): continue
        out[(*c[:2], norm(c[2], ()), c[3] if c[3] in SCOPES else '')] = c[4] if c[3] in SCOPES else c[3]
    return out
def supported(evidence, t, l, k, scope, body=None):
    """does the evidence file say that THIS section was read in this scope and found right? By its own list, or by a line of evidence_map.tsv whose quoted words stand
    in the file; no sentence about many sections outweighs another verdict in the line of this one"""
    body = body_of(evidence) if body is None else body; k = norm(k, ()); own, bare = (named(body).get((t, l, k, x)) for x in (scope, '')); good = ('ok',) + ('moved', 'stays') * (scope == 'cut')
    if own in good: return True
    if own is not None or bare not in (None, *good): return False
    for m in s.rows(os.path.join(s.SD, 'evidence_map.tsv'), '\t'):
        if len(m) != 7 or m[0] != evidence or m[4] != scope or len(m[5]) < 20 or m[5] not in body: continue
        if m[3] == 'rows': yes = bare is not None and m[1] in ('*', t) and m[2] in ('*', l)
        else: yes = m[1:3] == [t, l] and (m[3] == 'all' or within(t, k, m[3]))
        if yes: return True
    return False
@functools.lru_cache(None)
def order(text): return [f'{p[0]}.{x[0]}' for p in data(text)['pages'] for x in p[1]]
def within(text, k, spec):
    """spec: sections and ranges a-b, with commas"""
    O = order(text)
    for part in spec.split(','):
        e = [norm(x.strip(), ()) for x in part.split('-')]
        if k in O and all(x in O for x in e) and O.index(e[0]) <= O.index(k) <= O.index(e[-1]): return True
    return False
KINDS = ('omission', 'addition', 'altered', 'understanding')
def kind_of(note): m = re.search(r'\bkind: (\w+)', note); return m[1] if m and m[1] in KINDS else None
def holds(k, place):
    """a place of print_checks.tsv (43d4, 3.20, 3.13-19) lies in section k"""
    m = re.match(r'(\d+)(?:([a-e])|\.(\d+)(?:-(\d+))?)(?!\.)', place); a = m and ('abcde'.index(m[2]) + 1 if m[2] else int(m[3])); return bool(m) and k in [f'{m[1]}.{n}' for n in range(a, int(m[4] or a) + 1)]
def page_ok(note, text, k, lang):
    """the page seen, in a form that names an existing scan of THIS text and translation: page: SCAN nLEAF"""
    m = re.search(r'\bpage: ([^;]+)', note); v = m[1].strip() if m else ''; root = lambda f: s.rows(os.path.join(s.SD, f)); names_it = lambda c: c[-1] == lang and bool({text, family(text)} & set(c[:-1]))
    scans = [r[2] for r in root('tr_scans.tsv') if len(r) > 2 and names_it(re.split(r'[,\s]+', r[0].lower()))]
    if m := re.fullmatch(r"translator's own file § (\S+)", v): return norm(m[1], ()) == k and "translator's own file" in scans     # a living translator's file takes the place of the print
    if v.startswith('print_checks.tsv:'): return any('|'.join(r[:2]) == v[17:] and r[0] == text and holds(k, r[1]) for r in root('print_checks.tsv'))
    m = re.fullmatch(r'(.*\S) n\d+[ab]?', v); names = (m[1], re.sub(r'^Том \d+', 'Том N', m[1])) if m and len(m[1]) > 5 and re.search(r'\d', m[1]) else ()
    return any(re.search(r'(?<![\w-])' + re.escape(x) + r'(?![\w-])', r) for x in names for r in scans)
def page_named(note, text, k, lang):
    """also the older ways of naming ONE page: "print seen: Brownson …, p. 315", "so in the print, leaf 159", "(168b)". A range for a whole text is no page"""
    return page_ok(note, text, k, lang) or bool(re.search(r'\bprint(ed)?\b', note) and re.search(r'(?<!\w)(p\.|leaf) n?\d|\bprint[^;.]*?\b\d{3}[ab]\b', note) and not re.search(r'not seen the (printed )?page', note))
def guess(note):
    """a guess of a program at the kind of an older line, never written into it"""
    return 'omission' if re.search(r'left out|omit|leaves out|not (rendered|translated|said|in the Russian)|without (an )?answer|no answer|has no|is lost|are lost|is missing|lost in|пропущ|опущ|нет ', note) else 'addition' if re.search(r'\badd(ed|s|ition)\b|not in the Greek|добав', note) else 'understanding'
def translators(work):
    """[(line, kind or None, page named)] of the verdicts "translator" in force"""
    return [(r, kind_of(r[7]), page_named(r[7], r[0], r[2], r[1])) for r in lines(work).values() if r[4] == 'translator']
def translator(only=None):
    C = collections.Counter()
    for w in ([only] if only else s.works()):
        for r, k, p in translators(w): C[w, r[1], k or guess(r[7]) + ' (guess)', p] += 1
    print(f'{"work":<14}{"lang":<6}{"kind":<24}{"page named":>11}{"page not named":>16}')
    for w, l, k in dict.fromkeys(x[:3] for x in C): print(f'{w:<14}{l:<6}{k:<24}{C[w, l, k, True]:>11}{C[w, l, k, False]:>16}')
    print(f'{"all":<44}{sum(c for x, c in C.items() if x[3]):>11}{sum(c for x, c in C.items() if not x[3]):>16}')
WHAT = {'never': 'never read beside the Greek', 'changed': 'changed since it was read (or its context did)', 'error': 'read, with an error still open',
        'unlisted': 'taken over without a section list: the evidence file does not name them', 'unsigned': 'recorded as read by a person who has not signed (human_signoff.tsv)',
        'unknown': 'recorded under an unknown reader (not agent, main-ai, ai or human:NAME)'}
def check(work):
    """for the stage: (what is missing, how many sections there are). An error found and left open always counts"""
    old = published(work); err = open_errors(work, 'cut'); n = 0
    for name, lang, st in survey(work):
        n += len(st)
        for v, what in WHAT.items():
            c = [k for k, x in st.items() if x == v]
            if c and not (v in ('never', 'unlisted') and lang in old): err.append(f'{name} {lang}: {len(c)} of {len(st)} sections {what}: {", ".join(c[:4])}{" …" if len(c) > 4 else ""}')
    return err, n
def published(work):
    """the languages in which this work was on the site before the rule; only a section NEVER read is excused there, not one read and changed since, and no new translation"""
    return s.registry().get('sense_reading', {}).get('published_before', {}).get(work, [])
def open_errors(work, *scopes):
    """errors found by a reading and not yet corrected: they stop every work, also a published one of which only the changes are reviewed"""
    if not os.path.exists(path(work)): return []
    return [f'{name} {lang}: {len(c)} sections read ({scope}), with an error still open: {", ".join(c[:4])}' for scope in scopes or SCOPES for name, lang, st in survey(work, scope) for c in [[k for k, x in st.items() if x == 'error']] if c]
@functools.lru_cache(None)
def base_file(ref, name): r = subprocess.run(['git', '-C', s.ROOT, 'show', f'{ref}:data/{name}.json'], capture_output=True); return json.loads(r.stdout) if r.returncode == 0 else None
def words(d, lang):
    """the words of the whole translation, and where each section begins. A dash stands by itself: a cut beside it changes no word"""
    out, start = [], {}
    for k, _, t in table(d, lang): start[k] = len(out); out += t.replace('—', ' — ').split()
    return out, start
def since_published(work):
    """[(file, language, {sections whose words changed}, {sections whose beginning moved})] against the last published state (registry.json,
    sense_reading.published_at). A move is no change of words, whatever the section looks like afterwards; None = the language or the text is new"""
    ref = s.registry().get('sense_reading', {}).get('published_at'); out = []
    if not ref: return out
    if subprocess.run(['git', '-C', s.ROOT, 'cat-file', '-e', ref + '^{commit}'], capture_output=True).returncode: sys.exit(f'commit {ref} (registry.json, sense_reading.published_at) is not in this clone: git fetch --unshallow')
    for _, name, d in s.parts(work):
        o = base_file(ref, name)
        for lang in (l for l, t in (d.get('tr') or {}).items() if t):
            if not o or not (o.get('tr') or {}).get(lang): out.append((name, lang, None, None)); continue
            (a, A), (b, B) = words(o, lang), words(d, lang); keys = list(B); at = lambda j: next(k for k in reversed(keys) if B[k] <= j)
            ops = [('equal', 0, len(a), 0, len(b))] if a == b else difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes()
            touched = set()
            for tag, i1, i2, j1, j2 in ops:
                if tag != 'equal': touched |= {at(j) for j in range(j1, j2)} or {at(min(j1, len(b) - 1)), at(max(j1 - 1, 0))}
            def to(i): return next((j1 + min(i - i1, j2 - j1) for tag, i1, i2, j1, j2 in ops if i1 <= i < i2 or i == i2 == len(a)), len(b))
            moved = {k for k in keys[1:] if k not in A or to(A[k]) != B[k]}
            out.append((name, lang, touched | {k for k in keys if k not in A}, moved))
    return out
def blocking(work):
    """what stops a publication in every work, also one published before the rule of which only the changes are reviewed:
    an error left open; proof that no longer fits the text; a new translation or changed words not read for their sense; a moved cut nobody read;
    a reading in the name of a person without his signature, or of nobody known; a hole in a translation not (or no longer) excused in registry.json"""
    err = open_errors(work); st = {(n, l, sc): q for sc in SCOPES for n, l, q in survey(work, sc)}
    say = lambda n, l, c, what: err.append(f'{n} {l}: {len(c)} {what}: {", ".join(c[:6])}{" …" if len(c) > 6 else ""}') if c else None
    for (n, l, sc), q in st.items():
        say(n, l, [k for k, v in q.items() if v == 'changed'], f'sections changed since they were read ({sc}): the proof is out of date')
        for w in ('unsigned', 'unknown'): say(n, l, [k for k, v in q.items() if v == w], f'sections {WHAT[w]} ({sc})')
    told = {}; old = published(work) if 'published_before' in s.registry().get('sense_reading', {}) else None
    for n, l, touched, moved in since_published(work):
        told[n, l] = touched; se, cu = st[n, l, 'sense'], st[n, l, 'cut']
        if touched is None: say(n, l, [k for k, v in se.items() if v != 'read'], 'sections of a new translation not read for their sense'); continue
        say(n, l, [k for k in se if k in touched and se[k] in ('never', 'unlisted')], 'sections with changed words not read for their sense')
        say(n, l, [k for k in cu if k in moved and cu[k] in ('never', 'unlisted') and se.get(k) != 'read'], 'cuts moved and not read (scope cut)')
    for (n, l, sc), q in st.items():
        if old is not None and sc == 'sense' and l not in old and told.get((n, l), ()) is not None: say(n, l, [k for k, v in q.items() if v in ('never', 'unlisted') and k not in told.get((n, l), ())], 'sections not read for their sense, in a translation that is not excused (registry.json, sense_reading)')
    return err
def complete():
    """{work: [languages]}: excused in registry.json although every section is read and no error, of the sense or of a cut, is open"""
    out = {}
    for w, langs in s.registry().get('sense_reading', {}).get('published_before', {}).items():
        se = survey(w); bad = {l for _, l, q in se if any(v != 'read' for v in q.values())} | {l for _, l, q in survey(w, 'cut') if 'error' in q.values()}; c = [l for l in langs if l not in bad and any(l == x[1] for x in se)]
        if c: out[w] = c
    return out
def excuses(apply=False):
    C = complete(); print('\n'.join(f'{w}: {", ".join(c)}' for w, c in C.items()) or 'none complete'); print(f'{sum(map(len, C.values()))} translations complete but still excused' + (': taken off the list' if apply and C else ''))
    if apply and C:
        p = os.path.join(s.SD, 'registry.json'); raw = open(p, encoding='utf8').read(); reg = json.loads(raw); old = reg['sense_reading']['published_before']; new = {w: [l for l in v if l not in C.get(w, ())] for w, v in old.items()}; new = {w: v for w, v in new.items() if v}
        text = re.sub(r'"published_before": *\{[^{}]*\}', lambda m: '"published_before": ' + json.dumps(new, ensure_ascii=False), raw); reg['sense_reading']['published_before'] = new
        if json.loads(text) != reg: sys.exit('refused: registry.json has another form than expected')
        open(p, 'w', encoding='utf8').write(text)
def debt(work):
    """a work on the site before the rule: what is still to be read for its sense, or ''. It keeps the stage at PARTIAL, never PASS"""
    n = r = 0
    for _, _, st in survey(work): n += len(st); r += sum(v == 'read' for v in st.values())
    return f'sense read beside the Greek: {r} of {n} sections; the rest is still to be read (tr_read.py coverage {work})' if r < n else ''
def coverage(only=None):
    print(f'{"work":<14}{"lang":<6}{"cuts read":>16}{"sense read":>18}   (valid proof for the text as it is now; programs are not counted)'); T = [0] * 4
    for work in ([only] if only else s.works()):
        agg = {}; weak = collections.Counter()
        for scope, at in (('cut', 0), ('sense', 2)):
            for _, lang, st in survey(work, scope):
                a = agg.setdefault(lang, [0] * 4); a[at] += sum(v == 'read' for v in st.values()); a[at + 1] += len(st)
                for v in ('unlisted', 'unsigned', 'unknown'): weak[lang, scope, v] += sum(x == v for x in st.values())
        TR = collections.Counter(r[1] for r, k, p in translators(work) if not p and k != 'understanding')
        for lang, a in agg.items(): print(f'{work:<14}{lang:<6}{a[0]:>8} of {a[1]:<5}{a[2]:>8} of {a[3]:<5}' + '; '.join([f'translator, page not named: {TR[lang]}'] * bool(TR[lang]) + [f'{c} {sc}: {WHAT[v]}' for (l, sc, v), c in weak.items() if l == lang and c])); T = [x + y for x, y in zip(T, a)]
    print(f'{"all":<20}{T[0]:>8} of {T[1]:<5}{T[2]:>8} of {T[3]:<5}')
def status(work, only=None):
    for name, lang, st in survey(work):
        if only and lang != only: continue
        c = lambda v: sum(x == v for x in st.values()); print(f'{name:<16}{lang:<5}{c("read"):>5} read  {c("changed"):>4} to read again  {c("never"):>4} never read  {c("error"):>3} with an open error   of {len(st)}' + ''.join(f'; {c(v)} {WHAT[v]}' for v in ('unlisted', 'unsigned', 'unknown') if c(v)))
def norm(k, S):
    """107b and 107.2 are the same section"""
    m = re.fullmatch(r'(\d+)([a-e])', k); return f'{m[1]}.{"abcde".index(m[2]) + 1}' if m and k not in S else k
def write(work, new):
    key = {tuple(r[:4]) for r in new}
    with s.store.lock(path(work)): old = [r for r in s.rows(path(work), '\t') if tuple(r[:4]) not in key]; s.store.put(path(work), HEAD + ''.join('\t'.join(r) + '\n' for r in old + new))
def data(text): return next((d for _, n, d in s.parts(family(text)) if n == text), None) or sys.exit(f'no text {text}')
def todo(text, lang, n=10):
    d = data(text); st = next(x[2] for x in survey(family(text)) if x[:2] == (text, lang)); nb = beside(text, lang); S = state(d, lang, nb); G = {r[0]: r[1:] for r in (*table(d, lang), nb(-1), nb(1)) if r}
    for k in [k for k, v in st.items() if v != 'read'][:n]:
        print(f'=== {k}  ({st[k]})')
        for j in S[k][1]: print(('' if j == k else f'  [context {j}] ') + G[j][0] + '\n' + ('' if j == k else '    ') + G[j][1])
def record(text, lang, file, by, scope='sense'): keep(text, lang, by, scope, checked(text, lang, s.rows(file, '\t'), by, scope))
def keep(text, lang, by, scope, new): write(family(text), new); print(f'{text} {lang}: {len(new)} sections recorded as read by {by} ({scope})')
def checked(text, lang, new, by, scope='sense'):
    """the lines to be written for [(section, verdict, note)], or the end of the program: nothing is written if one of them is wrong"""
    if by not in READERS and not re.fullmatch(HUMAN, by): sys.exit(f'refused: --by {" | ".join(READERS)} | human:NAME')
    if scope not in SCOPES: sys.exit(f'refused: --scope {" | ".join(SCOPES)}')
    work = family(text); S = hashes(data(text), lang, scope, beside(text, lang)); text_of = {k: t for k, _, t in table(data(text), lang)}; err = []; seen = set(); before = lines(work, scope)
    for r in new:
        r += [''] * (3 - len(r)); r[0] = norm(r[0], S); r[2] = r[2].strip(); p = before.get((text, lang, r[0]))
        if r[0] not in S: err.append(f'{r[0]}: no such section')
        elif r[0] in seen: err.append(f'{r[0]}: twice')
        elif r[1] not in ('ok', 'translator', 'error'): err.append(f'{r[0]}: verdict {r[1]!r} (ok, translator or error)')
        elif r[1] != 'ok' and not r[2]: err.append(f'{r[0]}: {r[1]} needs a note')
        elif r[1] == 'translator' and lang not in HISTORICAL[work]: err.append(f'{r[0]}: {lang} of {work} is a translation of this site: a deviation there is an error')
        elif not text_of.get(r[0], '').strip() and r[1] != 'error': err.append(f'{r[0]}: there is no translation to read')
        elif r[1] == 'translator' and not (p and (p[4], p[7]) == (r[1], r[2])):         # a finding recorded before this rule is carried over as it stands (coverage: "page not named")
            if not kind_of(r[2]): err.append(f'{r[0]}: translator needs its kind in the note: kind: {" | ".join(KINDS)}')
            elif kind_of(r[2]) != 'understanding' and not page_ok(r[2], text, r[0], lang): err.append(f'{r[0]}: {kind_of(r[2])} without the page of the edition seen (page: SCAN nLEAF, a scan of this text and language in tools/stages/tr_scans.tsv): it may be a fault of the digital copy; until the page is seen the verdict is "error"')
        seen.add(r[0])
    if err or not new: sys.exit(f'refused, nothing written: {"; ".join(err[:5]) or "no lines"}')
    out = [[text, lang, r[0], scope, r[1], by, datetime.date.today().isoformat(), r[2], S[r[0]]] for r in new]
    if by.startswith('human:') and (c := [code(r) for r in out if not signed(r)]): sys.exit(f'refused, nothing written: {len(c)} of {len(out)} sections without the line of the person himself in tools/stages/human_signoff.tsv for exactly this reading:\n  {text}|A05.read|{by[6:]}|DATE|{lang} {scope}|{" ".join(c)}\nA reading by Claude is main-ai or agent; neither Claude nor a program writes that line.')
    return out
def item(text, lang, k, g, x, mark='###'): return f'{mark} {text}|{lang}|{k}\nGREEK: {g}\nTRANSLATION: {x}\n'
def pack(out, pairs, size=80, changed=False):
    os.makedirs(out, exist_ok=True); n = 0; new = {(n_, l): c for w in ({family(x) for x, _ in pairs} if changed else ()) for n_, l, c, _ in since_published(w)}
    ctx = lambda r: f'CONTEXT {r[0]} (not judged)\nGREEK: {r[1]}\nTRANSLATION: {r[2]}\n'
    for text, lang in pairs:
        S = table(data(text), lang); nb = beside(text, lang); st = next((x[2] for x in survey(family(text)) if x[:2] == (text, lang)), None) or sys.exit(f'no translation {lang} of {text}'); open_ = [i for i, r in enumerate(S) if st[r[0]] != 'read' and (not changed or st[r[0]] not in ('never', 'unlisted') or (c := new.get((text, lang), ())) is None or r[0] in c)]
        for a in range(0, len(open_), size):
            part = open_[a:a + size]; L = []
            for i in part:
                if i - 1 not in part and (r := S[i - 1] if i else nb(-1)): L.append(ctx(r))
                L.append(item(text, lang, *S[i]))
                if i + 1 not in part and (r := S[i + 1] if i + 1 < len(S) else nb(1)): L.append(ctx(r))
            f = os.path.join(out, f'{text}.{lang}.{a // size + 1:02d}.txt'); open(f, 'w', encoding='utf8').write('\n'.join(L) + f'\nCODE of this sheet: {secrets.token_hex(3)}\n'); n += 1; print(f'{f}: {len(part)} sections, {S[part[0]][0]}-{S[part[-1]][0]}')
    print(f'{n} sheets')
def take(sheet, answer, by):
    """an answer counts for what the sheet showed: the hash of each section is made from the sheet, neighbours included, and must be the hash of now"""
    body = open(sheet, encoding='utf8').read(); got = [l.rstrip('\n').split('\t') for l in open(answer, encoding='utf8') if l.strip()]
    c = re.findall(r'^CODE of this sheet: (\w+)$', body, re.M); own_code = [r for r in got if r[0] == 'CODE']; got = [r for r in got if r[0] != 'CODE']
    if len(c) != 1: sys.exit('refused: the sheet has no code (made before December 23, 2026): pack it again')
    if [r[1:] for r in own_code] != [c]: sys.exit('refused, nothing written: the answer needs one line CODE<TAB>code of the sheet, and this very code: it is not proved to be the answer to this sheet')
    if long := [r[0] for r in got if len(r) > 4 and any(x.strip() for x in r[4:]) and r[1:2] != ['error']]: sys.exit(f'refused, nothing written: more than 4 fields (old and new words belong to an error only): {", ".join(long[:6])}')
    E = [m.groups() for m in re.finditer(r'^(###|CONTEXT) (\S+)(?: \(not judged\))?\nGREEK: (.*)\nTRANSLATION: (.*)$', body, re.M)]; want = {}
    for i, (mark, name, g, x) in enumerate(E):
        side = lambda j: (E[j][1].split('|')[-1] if E[j][0] == '###' else E[j][1], *E[j][2:]) if 0 <= j < len(E) else None
        if mark == '###': want[tuple(name.split('|'))] = covered(side(i - 1), side(i), side(i + 1))
    keys = [tuple(r[0].split('|')) for r in got]; err = [f'{"|".join(k)}: no answer' for k in want if k not in keys] + [f'{"|".join(k)}: not in the sheet' for k in keys if k not in want] + [f'{"|".join(k)}: twice' for k, c in collections.Counter(keys).items() if c > 1] + [f'{r[0]}: the small words are not filled in' for r in got if len(r) < 3 or not r[2].strip()]
    pairs = list(dict.fromkeys(k[:2] for k in want)); T = {q: {r[0]: r for r in table(data(q[0]), q[1])} for q in pairs}; now = {q: state(data(q[0]), q[1], beside(*q)) for q in pairs}
    for (t, l, k), dep in want.items():
        own = next(x for x in dep if x[0] == k); h, names = now[t, l].get(k, ('', []))
        if T[t, l].get(k) != own: err.append(f'{t}|{l}|{k}: the text changed since the sheet was written')
        elif (sig(dep), [x[0] for x in dep]) != (h, names): err.append(f'{t}|{l}|{k}: its context ({", ".join(n for n in dict.fromkeys(names + [x[0] for x in dep]) if n != k)}) changed since the sheet was written, or the sheet does not show it: the Greek sentence runs over the border')
    if err or not want: sys.exit(f'refused, nothing written: {len(err)}: {"; ".join(err[:6]) or "no sections in the sheet"}')
    new = [(q, checked(*q, [[k[2], r[1], r[3] if len(r) > 3 else ''] for k, r in zip(keys, got) if k[:2] == q], by)) for q in pairs]
    for q, L in new: keep(*q, by, 'sense', L)
    if noted := [r for r in got if r[1] == 'ok' and len(r) > 3 and r[3].strip()]: print(f'{len(noted)} ok with a note: look at them, a finding is no ok:'); print('\n'.join(f'  {r[0]}: {r[3][:200]}' for r in noted))
def take_over(file, by, date, evidence, at):
    if by not in READERS + ('ai',): sys.exit('refused: earlier proof is by main-ai, agent or ai; a person signs for himself')
    if not re.fullmatch(r'\d{4}-\d\d-\d\d', date) or not os.path.exists(os.path.join(s.ROOT, evidence)): sys.exit('refused: --date YYYY-MM-DD and --evidence FILE of the repository')
    git = lambda *a: subprocess.run(['git', '-C', s.ROOT, *a], capture_output=True, text=True)
    if git('cat-file', '-e', f'{at}^{{commit}}').returncode: sys.exit(f'refused: no commit {at}')
    if git('cat-file', '-e', f'{at}:{evidence}').returncode: sys.exit(f'refused: {evidence} did not exist at {at}: name the commit whose text was read, with its evidence')
    if (day := git('show', '-s', '--format=%cs', at).stdout.strip()) > date: sys.exit(f'refused: {at} is of {day}, later than the reading ({date}): the text read must not be younger than its reading')
    proof = git('show', f'{at}:{evidence}').stdout; now, then, W, no, dumb = {}, {}, {}, [], []; rows_ = s.rows(file, '\t'); seen = set()
    if any(len(r) != 4 for r in rows_): sys.exit('refused: a line needs file, language, section, cut|sense')
    def H(cache, get, t, l, sc):
        if (t, l, sc) not in cache: P = get(family(t)); i = next((i for i, x in enumerate(P) if x[1] == t), None); d = P[i][2] if i is not None else None; cache[t, l, sc] = hashes(d, l, sc, near(P, i, l)) if d and (d.get('tr') or {}).get(l) else {}
        return cache[t, l, sc]
    old = functools.lru_cache(None)(lambda w: [('', n, d) for _, n, _ in s.parts(w) if (d := base_file(at, n))])
    for t, l, k, sc in rows_:
        if sc not in SCOPES: sys.exit(f'refused: scope {sc!r}')
        a, b = H(now, s.parts, t, l, sc), H(then, old, t, l, sc); k = norm(k, a)
        if (t, l, k, sc) in seen: continue
        seen.add((t, l, k, sc))
        if k not in a or a[k] != b.get(k): no.append(f'{t} {l} {k}'); continue
        if (x := lines(family(t), sc).get((t, l, k)) if (family(t), sc) not in W else W[family(t), sc].get((t, l, k))) and x[8] == a[k] and standing(x, a[k]) not in ('unlisted', 'unknown'): continue     # already proved for this state
        if not supported(evidence, t, l, k, sc, proof): dumb.append(f'{t} {l} {k}'); continue
        W.setdefault((family(t), sc), lines(family(t), sc)); W.setdefault(('new', family(t)), []).append([t, l, k, sc, 'ok', by, date, evidence, a[k]])
    if dumb: sys.exit(f'refused, nothing written: {evidence} does not name {len(dumb)} of these sections as read and right (language and scope as given): {", ".join(dumb[:6])}. That the file exists proves nothing: it must list text, language, section, scope, ok (a cut also: moved, stays), or a line of tools/stages/evidence_map.tsv must quote its words')
    n = 0
    for k, v in W.items():
        if k[0] == 'new': write(k[1], v); n += len(v)
    print(f'{n} of {len(rows_)} taken over; the text changed since, or no such section: {len(no)}' + (f' ({", ".join(no[:6])})' if no else ''))
if __name__ == '__main__':
    a = sys.argv[1:]; opt = {}
    while any(x.startswith('--') for x in a[:-1]): i = next(i for i, x in enumerate(a) if x.startswith('--')); opt[a[i][2:]] = a[i + 1]; del a[i:i + 2]
    if a[:1] == ['status'] and len(a) > 1: status(a[1], a[2] if len(a) > 2 else None)
    elif a[:1] == ['changes']: E = [x for w in (a[1:] or s.works()) for x in blocking(w)]; print('\n'.join(E) or 'nothing'); sys.exit(1 if E else 0)
    elif a[:1] == ['coverage']: coverage(a[1] if len(a) > 1 else None)
    elif a[:1] == ['translator']: translator(a[1] if len(a) > 1 else None)
    elif a == ['excuses'] and opt in ({}, {'apply': 'yes'}): excuses(bool(opt))
    elif a[:1] == ['todo'] and len(a) > 2: todo(a[1], a[2], int(a[3]) if len(a) > 3 else 10)
    elif a[:1] == ['pack'] and len(a) > 3 and len(a) % 2 == 0 and not set(opt) - {'size', 'only'} and opt.get('only', 'changed') == 'changed': pack(a[1], list(zip(a[2::2], a[3::2])), int(opt.get('size', 80)), 'only' in opt)
    elif a[:1] == ['take'] and len(a) == 3 and set(opt) == {'by'}: take(a[1], a[2], opt['by'])
    elif a[:1] == ['record'] and len(a) == 4 and 'by' in opt and not set(opt) - {'by', 'scope'}: record(a[1], a[2], a[3], opt['by'], opt.get('scope', 'sense'))
    elif a[:1] == ['import'] and len(a) == 2 and set(opt) == {'by', 'date', 'evidence', 'at'}: take_over(a[1], opt['by'], opt['date'], opt['evidence'], opt['at'])
    else: sys.exit(__doc__)
