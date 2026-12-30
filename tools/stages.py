#!/usr/bin/env python3
"""Stage journal and publication gate (see .claude/skills/anagnosis-publication/SKILL.md, tools/stages/registry.json).

Nothing here trusts a status somebody wrote down. A stage is PASS only if
  - the comparison programs it names were run by this tool on the data as they are now (receipt: program and its hash,
    command, hash of every source, exit code, hash of the report, how much was checked against how much there is);
  - every difference they reported has one decision, made for the present state of that passage;
  - nothing the stage depends on has changed since: the data, the program, the stage's rules, the external corpus.
No source, no program, no report = BLOCKED. Zero differences count only after a complete, successful run.

  stages.py status [WORK]                 what is done, what is stale, what comes next (use this to resume)
  stages.py run WORK STAGE                automatic stage
  stages.py exec WORK STAGE [--full]      reviewed stage: run its programs, write the item list and the receipt
                                          (a legacy text: only what changed since the baseline, unless --full)
         [--book N[,N]] [--fresh]         a work in several files: run only these books now; the stage stays open until every book was run.
                                          A run whose program, inputs, source and data are unchanged is taken over, not repeated
                                          (registry.json "reuse"); --fresh runs everything again
  stages.py decide WORK STAGE (--id ID | --match GLOB) --verdict fixed|accepted|unresolved [--ref FILE:KEY] [--note …] [--replace]
  stages.py record WORK STAGE [--type ai|human]
  stages.py token WORK STAGE              the code a person puts into his own line of tools/stages/human_signoff.tsv
  stages.py pin SOURCE [WORK]             accept the present version of an external source (stales the stages that used the old one)
  stages.py rehash [--migrate]            read the large sources again byte by byte and compare them with what is recorded for the pinned versions
                                          (every publication); --migrate records the full hash of a pin made with the old, partial one
  stages.py na WORK STAGE --reason …      only where the profile allows it
  stages.py gate [--checks REPORT [--commit SHA] [--allow-not-run]]   exit 1 if anything blocks publication (called by tools/publish.sh).
                                          REPORT is what tools/check.sh wrote: every required test ran and passed on this very state of the
                                          files. Without it the gate says that the tests are not proved. --allow-not-run: GitHub, no sources
  stages.py state                         the state of all files (git tree) check.sh and the gate compare
Reports of the programs stay outside the repository ($ANAGNOSIS_OUT, default /tmp/anagnosis_stages): they may quote
sources that must not be published; the repository keeps ids, our own readings and hashes."""
import argparse, ast, datetime, fnmatch, functools, glob, hashlib, inspect, json, os, re, subprocess, sys, tempfile, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import safe_store as store

ROOT = os.environ.get('ANAGNOSIS_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SD = os.path.join(ROOT, 'tools', 'stages'); OUT = os.environ.get('ANAGNOSIS_OUT', '/tmp/anagnosis_stages')
COMPS = ('greek', 'sections', 'tr', 'cards', 'lemmas', 'prov', 'syntax', 'roles', 'prep', 'idioms', 'alt', 'gov', 'paradigms')
h = lambda s: hashlib.sha256(s.encode('utf8') if isinstance(s, str) else s).hexdigest()[:12]
jh = lambda o: h(json.dumps(o, ensure_ascii=False, sort_keys=True))
def fsha(p):
    """hash of the whole content; a large file or a folder through the memory of safe_store.py"""
    if not os.path.exists(p): return None
    return store.content(p)[:12] if os.path.isdir(p) or os.path.getsize(p) >= store.BIG else h(open(p, 'rb').read())
def rows(p, sep='|'):
    if not os.path.exists(p): return []
    return [l.rstrip('\n').split(sep) for l in open(p, encoding='utf8') if l.strip() and not l.startswith('#')]
def registry(): return json.load(open(os.path.join(SD, 'registry.json'), encoding='utf8'))
def stage(reg, work, sid):
    """the stage as it applies to this text: a profile may replace programs and dependencies (registry.json profiles.PROFILE.stages)"""
    prof = works().get(work, {}).get('profile'); return dict(reg['stages'][sid], **reg['profiles'].get(prof, {}).get('stages', {}).get(sid, {}))
def works(): return {r[0]: {'profile': r[1], 'state': r[2]} for r in rows(os.path.join(SD, 'works.tsv'))}
def site_texts(): return re.findall(r"^\s*\{ id: '([a-z0-9]+)'", open(os.path.join(ROOT, 'js', 'app.js'), encoding='utf8').read(), re.M)
def data_files(work):
    one = os.path.join(ROOT, 'data', work + '.json')
    return [one] if os.path.exists(one) else sorted(glob.glob(os.path.join(ROOT, 'data', work + '-[0-9]*.json')), key=lambda p: int(re.search(r'-(\d+)\.json$', p).group(1)))
def jpath(work): return os.path.join(SD, 'journal', work + '.json')
def journal(work): return json.load(open(jpath(work), encoding='utf8')) if os.path.exists(jpath(work)) else {'work': work, 'stages': {}}
GOOD = ('PASS', 'PARTIAL')          # PARTIAL = proved except the reading for the sense, in a work that was on the site before that rule; it is never shown or counted as PASS
def save(work, j):
    store.put(jpath(work), json.dumps(j, ensure_ascii=False, indent=1, sort_keys=True) + '\n')
def enter(work, sid, e):
    """one stage into the journal as it is now: another process may have entered another stage meanwhile"""
    with store.lock(jpath(work)): j = journal(work); j['stages'][sid] = e; save(work, j)
def evp(work, stage, kind): return os.path.join(SD, 'evidence', work, f'{stage}.{kind}' + ('' if '.' in kind else '.tsv'))
def git(*a): return subprocess.run(['git', '-C', ROOT, *a], capture_output=True, text=True)
def head(): return git('rev-parse', '--short', 'HEAD').stdout.strip() or None

# ---------- fingerprints: one hash per section and component ----------
def load(work): return [((re.search(r'-(\d+)\.json$', f).group(1) + ':') if re.search(r'-\d+\.json$', f) else '', json.load(open(f, encoding='utf8'))) for f in data_files(work)]
def parts(work):
    """(prefix of the section keys, name of the data file without .json, data) for every file of the work"""
    return [((re.search(r'-(\d+)\.json$', f).group(1) + ':') if re.search(r'-\d+\.json$', f) else '', os.path.basename(f)[:-5], json.load(open(f, encoding='utf8'))) for f in data_files(work)]
_TAB = {}
def tables(root_loader=None):
    """the shared tables a card links to: verb government and the paradigms (one hash per lemma)"""
    get = root_loader or (lambda rel: open(os.path.join(ROOT, rel), encoding='utf8').read() if os.path.exists(os.path.join(ROOT, rel)) else None)
    key = id(root_loader) if root_loader else ROOT
    if key in _TAB: return _TAB[key]
    t = {'gov': {}, 'par': {}}
    def J(rel):
        x = get(rel); return json.loads(x) if x else {}
    for l, v in J('data/gov.json').items(): t['gov'][l] = jh(v)
    for rel in ('data/nouns.json', 'data/adjs.json', 'data/ptc.json', 'data/prons.json'):
        for l, v in (J(rel) or {}).items(): t['par'][l] = h(t['par'].get(l, '') + jh(v))
    names = root_loader.verb_files() if root_loader else sorted(glob.glob(os.path.join(ROOT, 'data', 'verbs', '*.json')))
    for f in names:
        for l, v in (J(os.path.relpath(f, ROOT) if not root_loader else f) or {}).items(): t['par'][l] = h(t['par'].get(l, '') + jh(v))
    _TAB[key] = t; return t
def fingerprints(work, loaded=None, tab=None):
    fp = {c: {} for c in COMPS}; tab = tab or tables()
    for pre, d in (loaded if loaded is not None else load(work)):
        W, L, P = d['W'], d['L'], d['P']; S, Q = d.get('S', ''), d.get('Q', ''); order = []; R = d.get('R', ''); where = {}
        AP = d.get('AP', [])
        for page, secs in d['pages']:
            for sec in secs:
                key = f'{pre}{page}.{sec[0]}'; order.append(key); a, b = sec[2][0] - 1, sec[2][1]   # word ranges are 1-based, inclusive
                fp['greek'][key] = h(sec[1])
                fp['cards'][key] = h('\x1f'.join(f'{w[0]}|{L[w[1]][0]}|{P[w[2]][0]}' for w in W[a:b]))
                fp['prov'][key] = h(S[a:b] + '/' + Q[a:b])
                if R: fp['roles'][key] = h(R[a:b])
                for i in range(a, b): where[i] = key
        fp['sections'][pre or '-'] = h(' '.join(order))
        for lang, t in (d.get('tr') or {}).items():
            for k, v in t.items(): fp['tr'][f'{pre}{lang}:{k}'] = h((v if isinstance(v, str) else json.dumps(v, ensure_ascii=False)) + ('\x1fadded by an AI' if k in (d.get('TA') or {}).get(lang, []) else ''))
        for l in L:
            fp['lemmas'][pre + l[0]] = h('|'.join(str(x) for i, x in enumerate(l) if i != 5))
            if not l[5]: continue
            b = re.sub(r'[¹²³⁴]', '', l[0]).split(' (')[0]
            if b in tab['gov']: fp['gov'][pre + l[0]] = tab['gov'][b]
            if b in tab['par']: fp['paradigms'][pre + l[0]] = tab['par'][b]
        # syntax marks, prepositions and idioms: one hash per section (a mark belongs to the section of its first word)
        acc = {}
        for c in d.get('C', []): acc.setdefault(('syntax', where.get(c[0] if isinstance(c[0], int) else -1, '?')), []).append(c)
        for i in d.get('CP', []): acc.setdefault(('syntax', where.get(i, '?')), []).append(['CP', i])   # aci whose subject is left out (tools/infinitives.py)
        for k, v in (d.get('PC') or {}).items(): acc.setdefault(('prep', where.get(int(k), '?')), []).append([k, v])
        for it in d.get('I', []): acc.setdefault(('idioms', where.get(it[0][0] if it and it[0] else -1, '?')), []).append(it)
        for (c, k), v in acc.items(): fp[c][k if k == '?' else k] = jh(v)
        for form, alts in (d.get('AF') or {}).items(): fp['alt'][pre + form] = jh([[a[0], a[1], AP[a[3]][0] if isinstance(a[3], int) and a[3] < len(AP) else a[3], a[4] if len(a) > 4 else ''] for a in alts])
    return fp
def changed(snap, now, comps=None):
    return {c: sorted(k for k in set(snap.get(c, {})) | set(now.get(c, {})) if snap.get(c, {}).get(k) != now.get(c, {}).get(k)) for c in (comps or snap)}
def baseline(work, reg):
    """fingerprints of a legacy text as it was at the cutoff commit (content, not mere existence); None if it was not there"""
    c = reg.get('legacy_cutoff'); cache = os.path.join(OUT, 'baseline', f'{h(ROOT)}_{c}_{work}_v2.json')
    if os.path.exists(cache): return json.load(open(cache))
    if git('cat-file', '-e', f'{c}^{{commit}}').returncode: sys.exit(f'the cutoff commit {c} is not in this clone (a shallow clone?): git fetch --depth=1000 origin main')
    names = [n for n in git('ls-tree', '--name-only', c, 'data/').stdout.split() if re.fullmatch(rf'data/{work}(-\d+)?\.json', n)]
    if not names: return None
    names.sort(key=lambda n: int(re.search(r'-(\d+)\.json$', n).group(1)) if '-' in os.path.basename(n) else 0)
    class Old:        # the shared tables as they were at the cutoff
        def __call__(self, rel): r = git('show', f'{c}:{rel}'); return r.stdout if r.returncode == 0 else None
        def verb_files(self): return [n for n in git('ls-tree', '--name-only', c, 'data/verbs/').stdout.split() if n.endswith('.json')]
    global _OLD
    _OLD = globals().get('_OLD') or Old()
    fp = fingerprints(work, [((re.search(r'-(\d+)\.json$', n).group(1) + ':') if re.search(r'-\d+\.json$', n) else '', json.loads(git('show', f'{c}:{n}').stdout)) for n in names], tables(_OLD))
    os.makedirs(os.path.dirname(cache), exist_ok=True); json.dump(fp, open(cache, 'w')); return fp
def item_fp(fp, st, key):
    """hash of what a decision about this item was made on"""
    k, _, rest = key.partition(':')
    if k == 'sec': return h(''.join(fp[c].get(rest, '-') for c in ('greek', 'cards', 'prov', 'syntax', 'roles', 'prep', 'idioms') if c in st['depends']) or fp['greek'].get(rest, '-'))
    if k == 'tr': return fp['tr'].get(rest, '-')
    if k == 'lemma': return h(''.join(fp[c].get(rest, '-') for c in ('lemmas', 'gov', 'paradigms') if c in st['depends']))
    if k == 'form': return fp['alt'].get(rest, '-')
    return jh({c: fp[c] for c in st['depends']})

# ---------- built-in automatic checks: (errors, how many objects were checked) ----------
def chk_sections(work):
    err = []; allow = registry().get('section_order_allowed', {}).get(work, {}); n = 0
    for pre, d in load(work):
        seen, last, pos = set(), None, 0
        for page, secs in d['pages']:
            if last is not None and page <= last: err.append(f'{pre}page {page} after {last}: order')
            if d.get('scheme') == 'stephanus' and last is not None and page != last + 1: err.append(f'{pre}page {page} after {last}: gap')
            last = page; nums = [s[0] for s in secs]; ex = allow.get(f'{pre}{page}')
            if ex is not None:       # one documented sequence, exactly; anything else in this chapter is an error
                if nums != ex['order']: err.append(f'{pre}{page}: sections {nums} are neither ascending nor the one documented order {ex["order"]}')
            elif nums != sorted(set(nums)): err.append(f'{pre}{page}: section order {nums}')
            for sec in secs:
                key = f'{page}.{sec[0]}'; n += 1
                if key in seen: err.append(f'{pre}{key}: duplicate section')
                seen.add(key)
                if not sec[1].strip(): err.append(f'{pre}{key}: empty section')
                if sec[2][0] != pos + 1: err.append(f'{pre}{key}: words {sec[2]} do not continue from {pos} (text not continuous)')
                pos = sec[2][1]
        if pos != len(d['W']): err.append(f'{pre}sections end at word {pos}, text has {len(d["W"])}')
    return err, n
def chk_glosses(work):
    L = [(pre, l) for pre, d in load(work) for l in d['L'] if l[5]]
    return [f'{pre}{l[0]}: no {n} meaning' for pre, l in L for i, n in ((3, 'English'), (4, 'Russian'), (6, 'Georgian')) if len(l) <= i or not str(l[i]).strip()], len(L)
def chk_prov(work):
    err = []; human = {r[0] for r in rows(os.path.join(ROOT, 'tools', 'review_human.tsv'))}; whole = {r[0] for r in rows(os.path.join(ROOT, 'tools', 'review_log.tsv'))}; tot = 0
    for pre, d in load(work):
        n = len(d['W']); tot += n; S, Q = d.get('S', ''), d.get('Q', ''); name = work + '-' + pre.rstrip(':') if pre else work
        if len(S) != n or len(Q) != n: err.append(f'{pre}S/Q do not cover every word ({len(S)}/{len(Q)}/{n})'); continue
        bad = set(Q) - set('miahdr-'); AR = {i for a, b in d.get('AR', []) for i in range(a - 1, b)}
        if bad: err.append(f'{pre}unknown review status {sorted(bad)}')
        if AR != {i for i in AR if i < n} or any(q == 'r' and i not in AR for i, q in enumerate(Q)): err.append(f'{pre}cards marked "read by AI" outside the sections that count as read')
        if AR and not os.path.exists(evp(work, 'cards', 'read')): err.append(f'{pre}cards marked "read by AI" without a ledger of readings')          # that each section is proved: tools/test_provenance.py (this stage runs it)
        if 'h' in Q and not ({work, name} & human): err.append(f'{pre}{Q.count("h")} cards marked "checked by a person" but tools/review_human.tsv has no line for this text')
        if Q and Q.count('i') > 0.9 * n and not ({work, name} & whole): err.append(f'{pre}whole text marked AI-reviewed without a line in tools/review_log.tsv')
    return err, tot
def chk_syntax(work):
    """syntax marks, sentence members, preposition marks, idioms and other analyses point at real words and known codes"""
    err = []; n = 0; jl = lambda rel: json.load(open(os.path.join(ROOT, rel), encoding='utf8')) if os.path.exists(os.path.join(ROOT, rel)) else {}
    idi = jl('data/idioms.json'); preps = jl('data/preps.json')
    for pre, d in load(work):
        N = len(d['W']); ok = lambda i: isinstance(i, int) and 0 <= i < N; R = d.get('R')
        if R is not None:
            n += len(R)
            if len(R) != N: err.append(f'{pre}sentence members: {len(R)} codes for {N} words')
            if set(R) - set('spnoiadSPct-'): err.append(f'{pre}sentence members: unknown codes {sorted(set(R) - set("spnoiadSPct-"))}')
        for c in d.get('C', []):
            n += 1
            if not (ok(c[0]) and isinstance(c[1], str) and all(ok(i) for i in c[2]) and all(ok(i) for i in (c[3] if len(c) > 3 else []))): err.append(f'{pre}syntax mark {str(c)[:60]}: outside the text')
        for k, v in (d.get('PC') or {}).items():
            n += 1
            if not ok(int(k)) or v not in ('g', 'd', 'a', ''): err.append(f'{pre}preposition mark {k}:{v!r}'); continue
            if preps and re.sub(r'[¹²³⁴]', '', d['L'][d['W'][int(k)][1]][0]) not in preps and 'preposition' not in d['P'][d['W'][int(k)][2]][0]: err.append(f'{pre}preposition mark on {d["W"][int(k)][0]}, which is not a preposition')
        for it in d.get('I', []):
            n += 1
            if not all(ok(i) for i in it[0]) or (idi and it[1] not in idi): err.append(f'{pre}idiom {str(it)[:60]}: outside the text or unknown')
        AP = d.get('AP', [])
        for form, alts in (d.get('AF') or {}).items():
            n += 1
            if any(isinstance(a[3], int) and not 0 <= a[3] < len(AP) for a in alts): err.append(f'{pre}other analyses of {form}: parse index outside AP')
    return err[:40], n
def chk_paradigms(work):
    """the tables the cards of this text link to are well formed (their content is tested by test_ptc.py and the verb tests)"""
    err = []; n = 0; jl = lambda rel: json.load(open(os.path.join(ROOT, rel), encoding='utf8')) if os.path.exists(os.path.join(ROOT, rel)) else {}
    nouns, adjs, gov = jl('data/nouns.json'), jl('data/adjs.json'), jl('data/gov.json'); CODES = set('0 g d a aa ag ad ai di gi i p ap dp gp dg nd'.split())
    for l in sorted({re.sub(r'[¹²³⁴]', '', l[0]).split(' (')[0] for _, d in load(work) for l in d['L'] if l[5]}):
        if l in nouns:
            n += 1; e = nouns[l]
            if len(e) >= 4 and e[1] == 'indecl' and e[3] == '': continue      # an indeclinable noun: a note, no cells
            if not (len(e) >= 4 and isinstance(e[3], str) and e[3].count('|') == 9): err.append(f'noun table of {l}: not 10 cells')
        if l in adjs:
            n += 1
            if adjs[l] == 'indecl': continue          # indeclinable (ἑβδομήκοντα): no table by design
            if not isinstance(adjs[l], list) or not all(isinstance(x, str) and x.count('|') == 9 for x in adjs[l][:3]): err.append(f'adjective table of {l}: not 3 × 10 cells')
        for g in gov.get(l, []):
            n += 1
            if not g or g[0] not in CODES: err.append(f'government of {l}: unknown code {g[:1]}')
    return err[:40], n
def chk_text_base(work):
    """a Plato dialogue: the declared origin of its Greek is true (tools/base_check.py, tools/stages/text_base.tsv)"""
    if works().get(work, {}).get('profile') != 'plato': return [], 0
    from base_check import origin
    return origin(work, ROOT), 1
def chk_tr_read(work):
    """every section of every translation read beside the Greek in its present state (tools/tr_read.py, the owner's rule of Dec 22, 2026)"""
    import tr_read
    return tr_read.check(work)
def sense_errors(work):
    import tr_read
    return tr_read.blocking(work)
def sense_debt(work):
    import tr_read
    return tr_read.debt(work)
FULL_ONLY = {'tr_read'}        # belongs to the full check of a work; in a published text not yet checked in full only the changed passages are reviewed
def chk_cuts_read(work):
    """programs see a wrong cut inside a speech about every second time, so for a managed text every cut of the historical translations
    (en, ru) must have been read against the Greek, and the ledger (checks.tsv, object "section cuts LANG") must say by whom. The site's
    own translations (ru2, ka) are written section by section; a legacy text is asked for the sections that changed, one by one"""
    if works().get(work, {}).get('state') == 'legacy': return [], 0
    import tr_read
    cut_state = tr_read.survey(work, 'cut'); led = rows(os.path.join(SD, 'checks.tsv')); err = []; n = 0
    for pre, name, d in parts(work):
        c = sum(len(p[1]) for p in d['pages']) - 1
        for lang in (l for l in ('en', 'ru') if (d.get('tr') or {}).get(l)):
            n += 1
            unread = [k for x, l, q in cut_state if (x, l) == (name, lang) for k, v in q.items() if v != 'read']
            if unread: err.append(f'{name} {lang}: {len(unread)} of {c} cuts have no valid reading (tr_read.py, scope cut): {", ".join(unread[:4])}')
            if not any(len(r) == 7 and r[:2] == [name, f'section cuts {lang}'] and r[2] in ('agents-full', 'main-full', 'human') and r[3] == r[4] == str(c) for r in led): err.append(f'{name}: no line in tools/stages/checks.tsv says that all {c} section cuts of the translation {lang} were read against the Greek')
    return err, n
BUILTIN = {'tr_read': chk_tr_read, 'cuts_read': chk_cuts_read, 'text_base': chk_text_base, 'sections': chk_sections, 'glosses': chk_glosses, 'provenance': chk_prov, 'syntax': chk_syntax, 'paradigms': chk_paradigms}

# ---------- external sources ----------
def sources(): p = os.path.join(SD, 'sources.json'); return json.load(open(p, encoding='utf8')) if os.path.exists(p) else {}
def src_path(name, work):
    """path of an external source for a text (work = the name of a data file, e.g. anabasis-5), or None if it is not there"""
    s_ = sources().get(name)
    if not s_: return None
    t = os.environ.get(s_.get('env', '-')) or s_.get('path', '')
    if '{f}' in t:
        f = s_.get('files', {}).get(work)
        if not f: return None
        t = t.replace('{f}', f)
    elif '{f}' in s_.get('path', ''):                     # the environment names only the folder: the file of this text in it
        f = s_.get('files', {}).get(work)
        if not f: return None
        t = os.path.join(t, f)
    if s_.get('suffix'):       # a folder with the files of several texts: all files named for this one must be there
        return t if s_.get('files', {}).get(work) and all(os.path.exists(os.path.join(t, x + s_['suffix'])) for x in s_['files'][work].split('+')) else None
    p = os.path.join(t, s_['probe']) if s_.get('probe') else t
    return t if os.path.exists(p) else None
def src_parts(name, p):
    """what of a source has to be hashed in full, through the memory: a large file, a folder, or the parts named under "content"; None = a small file"""
    s_ = sources().get(name, {}); q = os.path.join(p, s_['probe']) if s_.get('probe') else p
    return [[x, os.path.join(p, x)] for x in s_['content']] if s_.get('content') else q if os.path.isdir(q) or os.path.getsize(q) >= store.BIG else None
def src_sha(name, work, fresh=False):
    p = src_path(name, work); s_ = sources().get(name, {})
    if not p: return None
    if name == 'glaux_dir' and glaux_of(work): return fsha(os.path.join(p, glaux_of(work)[0] + '.xml'))    # the one file this text is read from
    if s_.get('suffix'): return h('+'.join(fsha(os.path.join(p, x + s_['suffix'])) for x in s_['files'][work].split('+')))
    q = src_parts(name, p)
    if not q: return fsha(os.path.join(p, s_['probe']) if s_.get('probe') else p)
    full = store.content(q, fresh)          # a version pinned by the old partial hash keeps that name as long as the whole content is the one recorded for it
    return full and next((i for i, v in s_.get('versions', {}).items() if v['full'] == full), full[:12])
def pin_of(name, work):
    """the version (hash) checks of this text are made with: its own, its work's (anabasis for anabasis-3), or the common one"""
    p = sources().get(name, {}).get('pin', {}); return p.get(work) or p.get(re.sub(r'-\d+$', '', work)) or p.get('*')
def set_pin(name, work, sha):
    # per_work: a program built from source or a database (Morpheus, Lemming). That another build gives the same reports on some works
    # proves nothing for other words, so a build is accepted for the works it is run on, and the records of the others stay with theirs.
    p = src_path(name, work); q = p and src_parts(name, p); full = q and store.content(q)
    with store.lock(os.path.join(SD, 'sources.json')):
        S = sources(); S[name].setdefault('pin', {})['*' if not (S[name].get('per_work') and work != '*') and '{f}' not in S[name].get('path', '') and name != 'glaux_dir' and not S[name].get('suffix') else work] = sha
        if full and sha not in S[name].get('versions', {}): S[name].setdefault('versions', {})[sha] = {'full': full, 'date': datetime.date.today().isoformat(), 'how': 'whole content read when it was pinned'}
        save_sources(S)
def save_sources(S): store.put(os.path.join(SD, 'sources.json'), json.dumps(S, ensure_ascii=False, indent=1) + '\n')

# ---------- producers: the programs whose reports are the item lists ----------
# A producer runs once per data file of the work (a work in several books = several runs). X = the file being checked:
# X.name (data/NAME.json), X.pre (prefix of its section keys, '5:' for book 5), X.d (its data), X.out (folder for reports).
# Each returns (items [(id, key, what)], checked, expected): how much it compared against how much there is.
class Part:
    def __init__(self, pre, name, d, out): self.pre, self.name, self.d, self.out = pre, name, d, out
    def sec_of(self):
        m = {}
        for page, secs in self.d['pages']:
            for s_ in secs:
                for i in range(s_[2][0] - 1, s_[2][1]): m[i] = f'{self.pre}{page}.{s_[0]}'
        return m
    def nsec(self): return sum(len(p[1]) for p in self.d['pages'])
    def steph(self, ref):          # '43d' → '43.4'
        m = re.fullmatch(r'(\d+)([a-e])', ref); return self.pre + (f'{m.group(1)}.{"abcde".index(m.group(2)) + 1}' if m else ref)
def letters(s): return ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if c.isalpha()).replace('ς', 'σ')
def glaux_of(name):
    """GLAUx file and book of a text, from the table the site's own tools use (tools/roles.py TEXTS)"""
    src = open(os.path.join(ROOT, 'tools', 'roles.py'), encoding='utf8').read(); m = re.search(r'TEXTS = (\{.*?\})\n', src, re.S)
    if not m: return None
    T = eval(m.group(1))
    for line in re.findall(r'TEXTS\.update\((.*)\)\n', src): T.update(eval(line))
    return T.get(name)
def prod_align_glaux(X, src):
    """site tokens against the GLAUx tokens of the same text, in order (words lost, added or shifted in the import)"""
    import difflib, html
    g_ = glaux_of(X.name)
    if not g_: raise RuntimeError(f'{X.name}: no GLAUx file in tools/roles.py TEXTS')
    path = os.path.join(src['glaux_dir'], g_[0] + '.xml')
    if not os.path.exists(path): raise FileNotFoundError(path)
    xml = open(path, encoding='utf8').read(); g = []
    for m in re.finditer(r'<word [^>]*?form="([^"]*)"[^>]*>', xml):       # artificial nodes (elided words) are not words of the text
        if 'artificial=' in m.group(0): continue
        if g_[1] is not None and f'div_book="{g_[1]}"' not in m.group(0): continue
        x = letters(html.unescape(m.group(1)))
        if x: g.append(x)
    d = X.d; sec = X.sec_of(); w = [(letters(x[0]), i) for i, x in enumerate(d['W'])]; w = [x for x in w if x[0]]; items = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, [x[0] for x in w], g, autojunk=False).get_opcodes():
        if op == 'equal': continue
        at = w[min(i1, len(w) - 1)][1]; k = sec.get(at, '?'); ours = ' '.join(d['W'][w[i][1]][0] for i in range(i1, i2)); theirs = ' '.join(g[j1:j2])
        items.append((f'align:{X.name}:{k}:{at + 1}:{h(ours + "|" + theirs)[:6]}', f'sec:{k}', f'{op}: site «{ours}» / GLAUx «{theirs}»'))
    open(os.path.join(X.out, 'align.tsv'), 'w', encoding='utf8').write(''.join('\t'.join(i) + '\n' for i in items))
    return items, len(w), sum(1 for x in d['W'] if letters(x[0]))
def prod_new_lemmas(X, src):
    mine = {X.d['L'][i][0] for i in {w[1] for w in X.d['W']}}; other = set();   # lemmas the text's words actually have: entries left without tokens (after a lemma correction) are shown nowhere
    me = os.path.realpath(os.path.join(ROOT, 'data', X.name + '.json')); fam = re.sub(r'-\d+$', '', X.name)
    for f in glob.glob(os.path.join(ROOT, 'data', '*.json')):
        if os.path.realpath(f) == me: continue
        try: d = json.load(open(f, encoding='utf8'))
        except Exception: continue
        if isinstance(d, dict) and 'W' in d and 'L' in d and not (re.sub(r'-\d+$', '', os.path.basename(f)[:-5]) == fam and os.path.basename(f)[:-5] > X.name): other |= {l[0] for l in d['L']}
    items = [(f'lemma:{X.pre}{l}', f'lemma:{X.pre}{l}', 'in no other text (nor in an earlier book of this one)') for l in sorted(mine - other)]
    open(os.path.join(X.out, 'new_lemmas.tsv'), 'w', encoding='utf8').write(''.join('\t'.join(i) + '\n' for i in items)); return items, len(mine), len(mine)
def par_mtp(X, log):
    it = [(f'mtp:{X.name}:{r[1]}:{r[2]}:{h(r[3] + "|" + r[4])[:6]}', f'sec:{X.steph(r[1])}', f'{r[2]}: ours «{r[4]}»') for r in rows(os.path.join(X.out, 'mtp', 'diffs.tsv'), '\t')[1:] if r[0] == X.name and r[2] != 'case']
    c = json.load(open(os.path.join(X.out, 'mtp', 'summary.json'))).get('_checked', {}).get(X.name, [0, None]); return it, c[0], c[1]
def par_burnet(X, log):
    it = [(f'burnet:{X.name}:{r[1]}:{r[0].replace(" ", "_")}:{h("|".join(r[2:4]))[:6]}', f'sec:{X.steph(r[1])}', f'{r[0]}: site «{r[2]}» / Burnet «{r[3]}»') for r in rows(os.path.join(X.out, 'burnet.tsv'), '\t')[1:]]
    m = re.search(r'(\d+) site tokens', log); return it, int(m.group(1)) if m else 0, sum(len([t for t in s_[1].split() if re.search(r'\w|…\]', t)]) for p in X.d['pages'] for s_ in p[1])   # […] = a verse broken off, a token of its own
def nth(it):
    """the same difference twice in one section: number the second one, so that each place keeps a decision of its own"""
    n = {}; out = []
    for i, k, w_ in it: n[i] = n.get(i, 0) + 1; out.append((i if n[i] == 1 else f'{i}~{n[i]}', k, w_))
    return out
def par_edition(X, log):
    """burnet_compare.py for an edition in books, chapters and sections (Marchant's Xenophon as typed by Perseus)"""
    it = [(f'edition:{X.name}:{r[1]}:{r[0].replace(" ", "_")}:{h("|".join(r[2:4]))[:6]}', f'sec:{X.pre}{r[1]}', f'{r[0]}: site «{r[2]}» / Perseus «{r[3]}»') for r in rows(os.path.join(X.out, 'edition.tsv'), '\t')[1:]]
    return nth(it), *count_words(X, log, True)
def count_words(X, log, gaps=False):
    m = re.search(r'(\d+) site tokens', log) or re.search(r', (\d+) looked up', log); return int(m.group(1)) if m else 0, sum(len([t for t in s_[1].split() if re.search(r'\w|…\]' if gaps else r'\w', t)]) for p in X.d['pages'] for s_ in p[1])      # […] = a gap: burnet_compare.py counts the token, print_compare.py only words
def par_print(X, log):
    it = [(f'print:{X.name}:{r[1]}:{r[0].replace(" ", "_")}:{h("|".join(r[2:4]))[:6]}', f'sec:{X.pre}{r[1]}', f'{r[0]}: site «{r[2]}» / print (OCR) «{r[3]}» · word {r[4]} · {r[5]}') for r in rows(os.path.join(X.out, 'print.tsv'), '\t')[1:]]
    return nth(it), *count_words(X, log)
def par_punct(X, log):
    it = [(f'mark:{X.name}:{r[1]}:{re.sub(r"[ ?]", "_", r[0])}:{h("|".join(r[2:4]))[:6]}', f'sec:{X.pre}{r[1]}', f'{r[0]}: site «{r[2]}» / print (OCR) «{r[3]}» · word {r[4]} · {r[5]}') for r in rows(os.path.join(X.out, 'punct.tsv'), '\t')[1:]]
    return nth(it), *count_words(X, log)
def par_speech_cuts(X, log):
    it = [(f'speech:{X.name}:{r[1]}:{r[2]}:{h("|".join(r[3:]))[:6]}', f'tr:{X.pre}{r[1]}:{r[2]}', f'{r[3]} {r[4]} words: now «{r[5]}» / speech «{r[6]}»') for r in (l.split('\t') for l in log.splitlines()) if len(r) == 7 and r[0] == X.name]
    m = re.search(r'^CHECKED\t(\d+)', log, re.M); return it, int(m.group(1)) if m else 0, X.nsec() * len(X.d.get('tr') or {})
def par_cuts(X, log):
    it = [(f'cut:{X.name}:{r[1]}:{r[2]}:{h("|".join(r[3:]))[:6]}', f'tr:{X.pre}{r[1]}:{r[2]}', f'{r[3]} words (gain {r[4]}): {r[5]}') for r in (l.split('\t') for l in log.splitlines()) if len(r) == 6 and r[0] == X.name]
    m = re.search(r'^CHECKED\t(\d+)', log, re.M); return it, int(m.group(1)) if m else 0, X.nsec() * len(X.d.get('tr') or {})
def par_signs(X, log):
    it = [(f'sign:{X.name}:{r[1]}:{r[2]}:{h(r[3])[:6]}', f'sec:{X.pre}{r[1]}', f'{r[2]}: «{r[3]}» — {r[4]}') for r in rows(os.path.join(ROOT, 'tools', 'critical_signs.tsv')) if r[0] == X.name]
    m = re.search(rf'CHECKED\t{X.name}\t(\d+)', log); return it, int(m.group(1)) if m else 0, X.nsec()
def par_speakers(X, log):
    it = [(f'spk:{X.name}:{r[1]}:{r[2]}:{h("|".join(r[3:]))[:6]}', f'tr:{X.pre}{r[1]}:{r[2]}', ' / '.join(r[3:])) for r in (l.split('\t') for l in log.splitlines()) if len(r) >= 5 and r[0] == X.name]
    m = re.search(r'in (\d+) sections x (\d+) translations', log); return it, int(m.group(1)) * int(m.group(2)) if m else 0, X.nsec() * len(X.d.get('tr') or {})
def par_morph(X, log):
    sec = X.sec_of(); it = [(f'morph:{X.name}:{r[0]}:{r[1]}', f'sec:{sec.get(int(r[0]) - 1, "?")}', f'{r[4].strip()}: {r[2]} · {r[3]}') for r in rows(os.path.join(X.out, 'morph.tsv'), '\t')]
    m = re.search(r'tokens (\d+) disagree', log); return it, int(m.group(1)) if m else 0, len(X.d['W'])
def par_lemming(X, log):
    r_ = rows(os.path.join(X.out, 'lem_flagged.tsv'), '\t'); cov = [r for r in rows(os.path.join(X.out, 'lem_coverage.tsv'), '\t') if r and r[0] == X.name]
    it = [(f'lem:{X.name}:{r[1]}:{r[2]}:{r[3]}', f'sec:{X.pre}{r[1]}', f'{r[8]}: {r[4]} · {r[5]}') for r in r_[1:] if r[0] == X.name]
    return it, int(cov[0][1]) if cov and cov[0][1].isdigit() else 0, len(X.d['W'])
def par_generic(X, log):
    """for programs that print their result themselves: lines ITEM<TAB>id<TAB>key<TAB>what and one line CHECKED<TAB>n (sections read)"""
    it = []
    for l in log.splitlines():
        if l.startswith('ITEM\t'):
            i, k, w_ = (l.split('\t') + ['', ''])[1:4]; kk, _, rest = k.partition(':'); it.append((i, f'{kk}:{X.pre}{rest}' if kk in ('sec', 'lemma', 'form') else k, w_))
    m = re.search(r'^CHECKED\t(\d+)', log, re.M); return it, int(m.group(1)) if m else 0, X.nsec()
def study_diff(X):
    """a study text (profile study: our own transcription of a printed book, in neither GLAUx nor Perseus) against its declared base, the transcription as it was at the
    legacy cutoff commit (registry.json legacy_cutoff): every word that differs, compared exactly (accents, breathings, iota subscript), with its section"""
    import difflib
    c = registry().get('legacy_cutoff'); r = git('show', f'{c}:data/{X.name}.json')
    if r.returncode: raise FileNotFoundError(f'data/{X.name}.json at the cutoff commit {c} (a shallow clone? git fetch --depth=1000 origin main)')
    base = json.loads(r.stdout); old = [unicodedata.normalize('NFC', w[0]) for w in base['W']]; now = [unicodedata.normalize('NFC', w[0]) for w in X.d['W']]; sec = X.sec_of(); out = []
    seen = {f'{p_}.{s_[0]}': study_words(s_[1]) for p_, ss in base['pages'] for s_ in ss}; back = {f'{p_}.{s_[0]}' for p_, ss in X.d['pages'] for s_ in ss if study_words(s_[1]) == seen.get(f'{p_}.{s_[0]}') == study_words(' '.join(now[s_[2][0] - 1:s_[2][1]])) and set(now[s_[2][0] - 1:s_[2][1]]) <= set(old)}
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, old, now, autojunk=False).get_opcodes():
        if op == 'equal': continue
        k = sec.get(min(j1, len(now) - 1), '?')
        if k.split(':')[-1] in back: continue      # the visible text of the section is that of the base, and the word list now says the same: a word list put right (words of the base moved to their place, none of them new), not a change of the Greek
        if i1 == i2 or j1 == j2:                   # a word put in or left out: named with the word before it (at the beginning: after it), so that the place can be found
            if i1 and j1: i1 -= 1; j1 -= 1
            else: i2 += 1; j2 += 1
        out.append((sec.get(min(j1, len(now) - 1), '?'), ' '.join(old[i1:i2]), ' '.join(now[j1:j2]), min(j1, len(now) - 1) + 1, i1 + 1))
    return out, len(now)
def study_words(t):
    """the words of a phrase, exactly as written (accents, breathings, iota subscript, capitals); only stops, quotation marks, brackets at the edges the stroke between two verses and a closing single quotation mark after a stop are left out. Anything else inside a word stays, and makes it another word"""
    w = [x.strip('.,·;:!?()[]<>⟨⟩{}«»"“”„‘…†*-') for x in re.split(r'[\s—–/]+', re.sub(r'(?<=[.,·;!?])’(?=[»”]?(?:\s|$))', '', re.sub("[\u02bc\u1fbd\u1fbf']", '’', unicodedata.normalize('NFC', t))))]; return [x for x in w if x]
def study_editions(): p = os.path.join(SD, 'study_editions.json'); return json.load(open(p, encoding='utf8')) if os.path.exists(p) else {}
def study_context(X):
    """(words of the base transcription, words now, {section: [first, last] word of the base, from 0}) for study_evidence"""
    c = registry().get('legacy_cutoff'); base = json.loads(git('show', f'{c}:data/{X.name}.json').stdout); N = lambda d: [' '.join(study_words(w[0])) or w[0] for w in d['W']]; R = {}
    for i, k in Part(X.pre, X.name, base, '').sec_of().items(): r = R.setdefault(k.split(':')[-1], [i, i]); r[0] = min(r[0], i); r[1] = max(r[1], i)
    return N(base), N(X.d), R
def study_evidence(name, key, old, new, at, i, ctx, files=None):
    """(line of text_corrections.tsv, line of study_prints.tsv, what is missing) for ONE change of the Greek of a study text, as study_diff gives it: the words old of the base (the first is word i there)
    became the words new (the first is word at of the text now); numbers from 1. Words are compared whole and exactly, never as parts of words, and only at this place.
    The correction: this text, this section; its two phrases contain this change and no other, and the first stands at this very place of the base; a phrase that the section has twice proves nothing (make it longer).
    The page: this text, section and place (n-th occurrence of the old reading in the section of the base), the same old and new reading; the edition declared for the text (study_editions.json), or a further one declared there under its own name, and one of its scans,
    a page number and a leaf; the words read there are a run of the text at this place, the reading with a neighbour at least; seen on the IMAGE of the page: a reading of an OCR text is kept but is no proof.
    A correction of a misprint of the edition itself (kind 'misprint …'): the page shows the old reading, or, where the digital text had a third one, the reading that the kind names: 'misprint …: the page has «…»'."""
    base, now, ranges = ctx; k = key.split(':')[-1]; O, N = study_words(old), study_words(new); j = at - 1; i -= 1; why = []; files = files or (os.path.join(ROOT, 'tools', 'text_corrections.tsv'), os.path.join(SD, 'study_prints.tsv'))
    if not O or not N or i < 0 or j < 0 or now[j:j + len(N)] != N or base[i:i + len(O)] != O: return None, None, ['the change is not what the two texts have at this place']
    lo, hi = ranges.get(k, (0, -1)); occ = lambda A: [q for q in range(lo, hi - len(A) + 2) if A and base[q:q + len(A)] == A]; hit = occ(O); tc = pc = None
    if i not in hit: return None, None, ['the word is not in this section of the base']
    n = hit.index(i) + 1
    for r in rows(files[0]):
        if len(r) < 6 or r[0] != name or r[1] != k or not r[4].strip() or not r[5].strip(): continue
        A, B = study_words(r[2]), study_words(r[3]); w = occ(A)
        if len(w) != 1: continue
        d = i - w[0]
        if 0 <= d <= len(A) - len(O) and A[:d] + N + A[d + len(O):] == B: tc = r; break
    if not tc: why.append('no line in text_corrections.tsv that changes exactly these words at this place')
    mis = bool(tc) and tc[4].lower().startswith('misprint'); V, T_, v0 = (O, base, i) if mis else (N, now, j)
    third = re.fullmatch(r'misprint[^«»]*: the page has «([^«»]+)»', tc[4], re.I) if mis else None
    if third: V = study_words(third[1]); T_ = base[:i] + V + base[i + len(O):]
    ed = study_editions().get(name) or {}; seen = []
    for r in rows(files[1]):
        if len(r) < 13 or r[0] != name or r[1] != k: continue
        _, _, m, o, w, e, scan, page, leaf, kind, words, who, day = r[:13]; bad = []; S_ = study_words(words)
        if study_words(o) != O: bad.append('another old reading')
        if study_words(w) != N: bad.append('another new reading')
        if m != str(n): bad.append(f'another place (occurrence {m}, not {n})')
        dec = [x for x in [ed, *ed.get('more', [])] if e and x.get('edition') == e]      # the edition of the text, or a further one declared for it under its own name ('more')
        if not dec: bad.append('another edition than the one declared in study_editions.json' if ed else 'no edition declared for this text in study_editions.json')
        elif scan not in dec[0].get('scans', []): bad.append('a scan that is not declared for this edition')
        if not re.fullmatch(r'[1-9][0-9]{0,3}', page) or not re.search(r'\w', leaf): bad.append('no page')
        if kind != 'image' or leaf.lower().endswith('.txt'): bad.append('only the OCR was read, not the image of the page' if kind in ('ocr', 'image') else 'how it was read is not said (image or ocr)')
        if len(S_) <= len(V) or not any(v0 - d >= 0 and T_[v0 - d:v0 - d + len(S_)] == S_ for d in range(len(S_) - len(V) + 1)): bad.append('the words read on the page are not the text at this place, the reading with its neighbours')
        if not re.search(r'[^\W\d_]{2}', who) or not _isday(day): bad.append('who looked, and when, is not said')
        if not bad: pc = r; break
        seen.append(', '.join(bad))
    if not pc: why.append('no page of the print in study_prints.tsv' + (f' ({"; ".join(seen)})' if seen else ''))
    return tc, pc, why
def _isday(x):
    try: return re.fullmatch(r'\d{4}-\d\d-\d\d', x) is not None and bool(datetime.date.fromisoformat(x))
    except ValueError: return False
def prod_study_base(X, src):
    """A01 of a study text: every word that differs from the base transcription (study_diff)"""
    D, n = study_diff(X)
    items = [(f'base:{X.name}:{k}:{at}:{h(a + "|" + b)[:6]}', f'sec:{k}', f'base «{a}» / now «{b}»') for k, a, b, at, _ in D]
    open(os.path.join(X.out, 'study_base.tsv'), 'w', encoding='utf8').write(''.join('\t'.join(i) + '\n' for i in items)); return items, n, n
def prod_study_print(X, src):
    """A02 of a study text: every word that differs from the base, with the proof the stage asks for: a line of text_corrections.tsv (original, corrected, kind, edition)
    and a reading of the image of the printed page in study_prints.tsv (study_evidence). What lacks either is said in the item: it is decided unresolved, never accepted"""
    D, n = study_diff(X); items = []; ctx = study_context(X) if D else None
    for k, a, b, at, i in D:
        tc, pc, why = study_evidence(X.name, k, a, b, at, i, ctx)
        what = f'base «{a}» / now «{b}» · correction: ' + ('|'.join(tc[:4]) if tc else 'NONE') + ' · page: ' + (f'{pc[5]}, p. {pc[7]}, scan {pc[6]} {pc[8]}, image' if pc else 'NOT SEEN') + (' · ' + '; '.join(why) if why else '')
        items.append((f'print:{X.name}:{k}:{at}:{h(a + "|" + b)[:6]}', f'sec:{k}', what))
    open(os.path.join(X.out, 'study_print.tsv'), 'w', encoding='utf8').write(''.join('\t'.join(i) + '\n' for i in items)); return items, n, n
def chk_study_print(work):
    """a study text: no word differs from the base transcription without its correction line and the image of the printed page seen (study_evidence); errors, words compared"""
    if works().get(work, {}).get('profile') != 'study': return [], 0
    err = []; n = 0
    for pre, name, d in parts(work):
        X = Part(pre, name, d, ''); D, m = study_diff(X); n += m; ctx = study_context(X) if D else None
        for k, a, b, at, i in D:
            tc, pc, why = study_evidence(name, k, a, b, at, i, ctx)
            if not tc or not pc: err.append(f'{name} {k} word {at}: «{a}» → «{b}»: ' + '; '.join(why))
    return err[:40], n
BUILTIN['study_print'] = chk_study_print
PRODUCERS = {'align_glaux': prod_align_glaux, 'new_lemmas': prod_new_lemmas, 'study_base': prod_study_base, 'study_print': prod_study_print}
SUPPORT = {'study_base': (study_diff, study_words), 'study_print': (study_diff, study_words, study_editions, study_context, _isday, study_evidence)}      # what a built-in check calls: another version of it is another check too
PARSERS = {'mtp_diffs': par_mtp, 'burnet_tsv': par_burnet, 'critical_signs': par_signs, 'speaker_lines': par_speakers, 'morph_tsv': par_morph, 'lemming_flagged': par_lemming, 'generic': par_generic, 'edition_tsv': par_edition, 'print_tsv': par_print, 'punct_tsv': par_punct, 'cuts': par_cuts, 'speech_cuts': par_speech_cuts}

def algo(st):
    """hashes of everything that decides the outcome of the stage: programs, built-in functions, the stage's own definition"""
    a = {t: fsha(os.path.join(ROOT, t)) for t in st.get('tools', [])}
    for p in st.get('producers', []):
        if p.get('program'): a[p['program']] = fsha(os.path.join(ROOT, p['program']))
        for k, tab in (('builtin', PRODUCERS), ('parser', PARSERS)):
            if p.get(k): a[f'stages.py:{p[k]}'] = h(inspect.getsource(tab[p[k]]) + ''.join(inspect.getsource(f) for f in SUPPORT.get(p[k], ()) if k == 'builtin'))
    for b in st.get('builtin', []):      # a check may have the name of a producer (study_print): both count, neither hides the other
        k, v = f'stages.py:{b}', inspect.getsource(BUILTIN[b]) + (''.join(inspect.getsource(f) for f in SUPPORT[b]) if b in SUPPORT else ''); a[k] = h(a[k] + v) if k in a else h(v)
    a['stage definition'] = jh({k: v for k, v in st.items() if k not in ('title', 'ref')}); return a
_IMP = {}
def imported(prog):
    """the program and every module of tools/ it imports, directly or not"""
    if prog not in _IMP:
        seen, todo = set(), [prog]
        while todo:
            r = todo.pop(); p = os.path.join(ROOT, r)
            if r in seen or not os.path.isfile(p): continue
            seen.add(r)
            try: T_ = ast.parse(open(p, encoding='utf8').read())
            except SyntaxError: continue
            names = {a.name.split('.')[0] for n in ast.walk(T_) if isinstance(n, ast.Import) for a in n.names} | {n.module.split('.')[0] for n in ast.walk(T_) if isinstance(n, ast.ImportFrom) and n.module}
            todo += [f'{d}/{x}.py' for x in names for d in {os.path.dirname(r), 'tools', 'tools/eval', 'tools/verbs'}]
        _IMP[prog] = sorted(seen)
    return _IMP[prog]
def imports(st, progs=None):
    """hashes of the modules the programs of a stage import and that algo() does not name: another version of them is another check. stages.py is left out: what of it decides is hashed function by function"""
    progs = progs or [p['program'] for p in st.get('producers', []) if p.get('program')] + [x for c in st.get('commands', []) for x in c.split() if x.endswith('.py')]; named = set() if st is None else set(st.get('tools', [])) | {p.get('program') for p in st.get('producers', [])}
    return {m: fsha(os.path.join(ROOT, m)) for p in progs for m in imported(p) if m not in named and m != 'tools/stages.py'}
_SAME = {}
def imports_changed(rec, commit, now):
    """modules that are not the ones of the recorded run. A record made before they were kept (Dec 23, 2026) names its commit: the history tells"""
    if rec is not None: return sorted(k for k in set(now) | set(rec) if now.get(k) != rec.get(k))
    def same(f):
        if (commit, f) not in _SAME: _SAME[commit, f] = not git('diff', '--quiet', commit or 'none', '--', f).returncode
        return _SAME[commit, f]
    return sorted(f for f in now if not same(f))
def rules(st, work):
    """the lines of the stage's rule files that belong to this text (a fix in another text does not touch this one)"""
    out = {}
    for f in st.get('rules', []):
        ls = [l for l in open(os.path.join(ROOT, f), encoding='utf8')] if os.path.exists(os.path.join(ROOT, f)) else []
        out[f] = h(''.join(l for l in ls if work in re.split(r'[|\t]', l.rstrip('\n'))[:2] or work + '-' in l[:len(work) + 3]))
    return out
def stale_tools(e, st, work):
    now = algo(st); ch = [k for k in set(now) | set(e.get('algo', {})) if now.get(k) != e.get('algo', {}).get(k)]
    ch = ch or imports_changed(e.get('imports'), e.get('commit'), imports(st))
    if ch: return 'the check itself changed since it was run: ' + ', '.join(sorted(ch))
    rn = rules(st, work); ch = [k for k in rn if rn[k] != e.get('rules', {}).get(k)]
    if ch: return "this text's lines in the rule files changed: " + ', '.join(ch)
    for p in e.get('producers', []):
        for n, s in p.get('sources', {}).items():
            n, _, f = n.partition(':'); f = f or work             # a work in several files: SOURCE:FILE
            if pin_of(n, f) and pin_of(n, f) != s['sha']: return f'external source {n} was run in another version than the one pinned in sources.json'
    return ''

# ---------- evaluation of a reviewed stage, from the evidence only ----------
def read_items(work, sid): return [dict(zip(('id', 'key', 'fp', 'source', 'what'), r + [''] * 5)) for r in rows(evp(work, sid, 'items'), '\t')]
def what_sha(i):
    """what the program reported about an item, without what may move by itself (number of the word and leaves of the scans, a note that it was corrected); the reason of a chg: item is in its id"""
    return h('' if i['source'] == 'change' else re.sub(r' · word \d+.*$', '', i['what'].replace('no longer reported after the correction: ', '')))
DEC_HEAD = '#id\tverdict\treference (FILE:KEY)\tnote\tfp of the passage when decided\twhat the program reported then (hash)\trun after which it was decided\n'
LISTS = ('signs', 'new_lemmas')          # programs that list what is there; the others report what is different
_LINES, _SECS = {}, {}
def lines_of(p):
    k = (p, os.stat(p).st_mtime_ns)
    if k not in _LINES: _LINES[k] = open(p, encoding='utf8').read().split('\n')
    return _LINES[k]
def secs_of(work):
    """file name → {section 'page.section': (the next one, [(form, lemma)])}, and the languages of the translations"""
    k = (work, *(os.stat(f).st_mtime_ns for f in data_files(work)))
    if k not in _SECS:
        _SECS[k] = out, langs = {}, set()
        for f, (_, d) in zip(data_files(work), load(work)):
            L = [(f'{p}.{s[0]}', s[2]) for p, ss in d['pages'] for s in ss]; langs |= set(d.get('tr') or {})
            out[os.path.basename(f)[:-5]] = {q: (nx, [(letters(x[0]), letters(d['L'][x[1]][0])) for x in d['W'][r[0] - 1:r[1]]]) for (q, r), nx in zip(L, [q for q, _ in L[1:]] + [''])}
    return _SECS[k]
def words(s): return {letters(x) for x in re.findall(r"[^\W\d_]+", unicodedata.normalize('NFC', s))}
def ref_bad(ref, work, item):
    """'' if FILE:KEY names a line that is about this item, else what is wrong. The line names the text and the section (and the language of a translation), or, in a table of a
    whole class (lemma_merge.json, word_class.tsv, glosses, verbs/ …), the lemma or word of the item. A line '# …' that stands once in the file stands for the lines below it."""
    f, _, key = ref.partition(':'); f = f.strip(); p = os.path.realpath(os.path.join(ROOT, f)); key = key.strip().replace('\t', ' '); one = lambda s: getattr(re.search(r'\w[\w.’-]*', s), 'group', str)()
    if not os.path.isfile(p) or not p.startswith(os.path.realpath(ROOT) + os.sep): return 'no such file in the repository'
    if p.startswith(os.path.join(os.path.realpath(ROOT), 'data') + os.sep): return 'the data show the result; name the line of the table that made the correction'
    A = lines_of(p); hit = [n for n, l in enumerate(A) if key and l.strip().replace('\t', ' ').startswith(key)]
    if not hit: return 'names no existing line'
    hit = [n for n in hit if one(key) and one(A[n]) == one(key)]
    if not hit: return 'the key holds no whole word'
    if key[0] == '#':
        if len(hit) > 1: return 'the heading stands more than once'
        e = hit[0] + 1
        while e < len(A) and A[e][:1] != '#': e += 1
        hit = range(hit[0] + 1, e)
    kind, _, rest = item['key'].partition(':'); m = re.match(r'(\d+):(.+)', rest); out, langs = secs_of(work); text = f'{work}-{m.group(1)}' if m and f'{work}-{m.group(1)}' in out else work; rest = m.group(2) if text != work else rest
    lang, sec = rest.split(':', 1) if kind == 'tr' and ':' in rest else ('', rest); steph = lambda q: re.sub(r'^(\d+)([a-e])$', lambda x: f'{x[1]}.{"abcde".index(x[2]) + 1}', q); sec = steph(sec); nx, toks = out.get(text, {}).get(sec, ('', []))
    want = {sec, nx} if f.endswith('tr_section_moves.tsv') else {sec}          # the end of a section moves with the beginning of the next one
    known = works(); said = words(item['id'] + ' ' + item['what']); W = {letters(re.sub(r'[¹²³⁴]', '', rest))} if kind in ('lemma', 'form') else {x for t in [t for t in toks if said & set(t)] or toks for x in t} if kind == 'sec' else set()
    for n in hit:
        F = [x[:200] for x in re.split(r'[\t|]', A[n].strip())[:4]]; place = re.sub(r'-\d+$', '', F[0]) in known; w = words(' '.join(F[:3] if key[0] == '#' or not place else F))
        if W & w and (not place or kind in ('lemma', 'form') and F[0] in (text, work)): return ''
        if text not in F or kind in ('lemma', 'form'): continue
        ls = set(F[1].split()) if len(F) > 1 else set()
        if lang and ls and ls <= langs and lang not in ls: continue
        if kind == 'text' or lang and f.endswith('tr_replaced.tsv') or want & {steph(q) for x in F[1:] for q in re.findall(r'\d+(?:[a-e](?![a-z])|(?:\.\d+)+)', x)}: return ''
    return f'its line names neither this place ({text} {rest}) nor the lemma or word of the item'
def reports_state(work, sid, rc):
    """'ok' if every report of the recorded run is on disk, unchanged and written by that run; else what is wrong"""
    run = os.path.join(OUT, h(ROOT), work, sid, 'RUN.json')
    if rc.get('producers') and all((p.get('parts', {}).get(n) or {}).get('confirmed') for p in rc['producers'] for n in p.get('reports', {'?': 0})): return 'ok'
    if not os.path.exists(run): return 'missing: the reports of the run are not on disk'
    if json.load(open(run)).get('run_id') != rc.get('run_id'): return 'changed: the reports on disk belong to another run than the receipt'
    for p in rc.get('producers', []):
        for name, r in p.get('reports', {}).items():
            if (p.get('parts', {}).get(name) or {}).get('confirmed'): continue        # taken over from a recorded PASS: its report was confirmed then (see reusable)
            if not os.path.exists(r['path']): return f'missing: report of {p["name"]} ({name})'
            if fsha(r['path']) != r['sha']: return f'changed: report of {p["name"]} ({name}) is not the one the run wrote'
    return 'ok'
@functools.lru_cache(None)
def fixed_before():
    """decisions "fixed" from before December 23, 2026 on items still reported: WORK|STAGE|item|state of the passage. No line is ever added"""
    p = os.path.join(SD, 'fixed_before_2026-12-23.tsv'); return {l.rstrip('\n') for l in open(p, encoding='utf8') if l[0] != '#'} if os.path.exists(p) else set()
def evaluate(work, sid, st, fp=None, legacy=False, strict=False):
    rp = evp(work, sid, 'receipt.json')
    if not os.path.exists(rp): return {'status': 'BLOCKED', 'why': f'no receipt: run "stages.py exec {work} {sid}" (its programs must run; a hand-made list does not count)'}
    rc = json.load(open(rp, encoding='utf8'))
    if rc.get('blocked'): return {'status': 'BLOCKED', 'why': rc['blocked']}
    if rc.get('items_sha') != fsha(evp(work, sid, 'items')): return {'status': 'FAIL', 'why': 'the item list is not the one the programs wrote (edited or missing): run exec again'}
    want = [p['name'] for p in st.get('producers', [])]; got = {p['name']: p for p in rc.get('producers', [])}
    names = [os.path.basename(f)[:-5] for f in data_files(work)]; norun = {n: [x for x in names if x not in got[n].get('reports', {})] for n in want if n in got}
    for n in want:          # in both modes: the comparison must have run, over the whole text
        p = got.get(n)
        if not p: return {'status': 'BLOCKED', 'why': f'program {n} was not run'}
        if p['exit'] != 0: return {'status': 'FAIL', 'why': f'program {n} ended with exit code {p["exit"]}: {p.get("error", "")[-160:]}'}
        if not p.get('expected') or p['checked'] != p['expected']: return {'status': 'FAIL', 'why': f'program {n} covered {p["checked"]} of {p.get("expected")} objects: not the whole text'}
        if not p.get('reports') or not all(r.get('sha') for r in p['reports'].values()): return {'status': 'BLOCKED', 'why': f'program {n} left no report'}
    if rc['mode'] != 'full' and not legacy: return {'status': 'BLOCKED', 'why': 'only the changes were reviewed; a managed text needs the full run (exec --full)'}
    rs = reports_state(work, sid, rc)
    if rs.startswith('changed') or (strict and rs != 'ok'): return {'status': 'BLOCKED' if rs.startswith('missing') else 'FAIL', 'why': f'reports {rs}: run exec again (an old or altered report is not evidence)'}
    fp = fp or fingerprints(work)
    if any(changed(rc['snapshot'], fp).values()): return {'status': 'STALE', 'why': 'the data changed after the programs ran: run exec again (decisions for unchanged passages stay valid)'}
    items = read_items(work, sid); byid = {i['id']: i for i in items}; dec = {}; bad = []; still = []; old = 0
    for r in rows(evp(work, sid, 'decisions'), '\t'):
        r += [''] * (5 - len(r)); i = byid.get(r[0])
        if not i: continue                                          # decision about an item that no longer exists: ignored
        if r[4] != i['fp'] or (len(r) > 5 and r[5] and r[5] != what_sha(i)): old += 1; continue        # made for an earlier state of the passage, or about another report of the program: does not count
        if r[0] in dec: bad.append(f'{r[0]}: more than one decision' + ('' if dec[r[0]] == r[1] else f' ({dec[r[0]]} and {r[1]})')); continue
        if r[1] not in ('fixed', 'accepted', 'unresolved'): bad.append(f'{r[0]}: verdict {r[1]!r}'); continue
        if r[1] == 'fixed' and (x := ref_bad(r[2], work, i)): bad.append(f'{r[0]}: "fixed" needs FILE:KEY naming the line that corrected this item, got {r[2]!r}: {x}')
        if r[1] == 'fixed' and i['source'] not in ('change', 'fixed earlier', *LISTS):          # reported now, with the passage as it was when it was decided
            if len(r) < 7 and '|'.join((work, sid, r[0], r[4])) in fixed_before(): still.append(r[0])          # decided before December 23, 2026 (closed list): only said
            else: bad.append(f'{r[0]}: decided "fixed", and the program still reports it, the passage unchanged: correct it and run exec again, or decide "accepted" with the reason (--replace)')
        if r[1] == 'accepted' and not r[3].strip(): bad.append(f'{r[0]}: accepted without a reason')
        dec[r[0]] = r[1]
    c = {'found': len(items), 'fixed': 0, 'accepted': 0, 'unresolved': 0}
    for v in dec.values(): c[v] += 1
    todo = [i['id'] for i in items if i['id'] not in dec]; pre = [e for b in st.get('builtin', []) if rc['mode'] == 'full' or b not in FULL_ONLY for e in BUILTIN[b](work)[0]]
    if 'tr_read' in st.get('builtin', []): pre += [e for e in sense_errors(work) if e not in pre]       # whatever the mode, and also in a work published before the rule
    res = {'counts': c, 'undecided': len(todo), 'next': todo[:5], 'mode': rc['mode'], 'receipt_sha': fsha(rp), 'items_sha': rc['items_sha'], 'decisions_sha': fsha(evp(work, sid, 'decisions')),
           'checked': {p['name']: p['checked'] for p in rc.get('producers', [])}}
    if still: res['still'] = f'{len(still)} decided "fixed" and still reported, the passage unchanged (say "accepted" where the difference is to remain): {", ".join(still[:3])}'
    if len(names) > 1:            # per book: found, not decided; or not run yet
        of = lambda n: re.search(r'-(\d+)$', n).group(1); res['books'] = {of(n): 'not run' if any(n in v for v in norun.values()) else [0, 0] for n in names}
        for i in items:
            b = re.split(r':', i['key'] + '::')[1] if i['key'] != 'text' else ''
            if isinstance(res['books'].get(b), list): res['books'][b][0] += 1; res['books'][b][1] += i['id'] not in dec
    if any(norun.values()): res['not_run'] = [n for n in names if any(n in v for v in norun.values())]
    if bad or pre: res.update(status='FAIL', why='; '.join((bad + pre)[:6]) + (f' … ({len(bad + pre)} in all)' if len(bad + pre) > 6 else ''))
    elif res.get('not_run'): res.update(status='IN_PROGRESS', why=f'not run yet for {", ".join(res["not_run"])}; of the rest {len(todo)} of {len(items)} items not decided' + (f'; next: {", ".join(todo[:3])}' if todo else ''))
    elif todo: res.update(status='IN_PROGRESS', why=f'{len(todo)} of {len(items)} items not decided' + (f' ({old} earlier decisions no longer apply: the passage or the report of the program changed)' if old else '') + f'; next: {", ".join(todo[:3])}')
    elif c['unresolved']: res.update(status='FAIL', why=f'{c["unresolved"]} unresolved')
    else:
        res['status'] = 'PASS'; owed = sense_debt(work) if 'tr_read' in st.get('builtin', []) else ''        # in both modes: reviewing the changes of a published text is no reading of the rest
        if owed: res.update(status='PARTIAL', why=owed)          # a work published before the rule: everything else is proved, the reading for the sense is not complete
    assert c['found'] == c['fixed'] + c['accepted'] + c['unresolved'] + len(todo)
    return res
def token(work, sid, st, fp=None):
    fp = fp or fingerprints(work); return jh([{c: fp[c] for c in st['depends']}, fsha(evp(work, sid, 'items')), fsha(evp(work, sid, 'decisions'))])
def signed(work, sid, st, fp=None):
    t = token(work, sid, st, fp); return any(x[:2] == [work, sid] and len(x) >= 6 and x[5].strip() == t and x[2].strip() for x in rows(os.path.join(SD, 'human_signoff.tsv')))
def required(reg, prof): return [s for s in reg['stages'] if s not in reg['profiles'][prof].get('na', {})]
def verify(work, sid, reg, j, fp=None, legacy=False):
    """(status, reason): the recorded entry checked again against evidence, data, programs and sources"""
    st = stage(reg, work, sid); e = j['stages'].get(sid); fp = fp or fingerprints(work)
    if not e:
        if st['kind'] == 'reviewed' and os.path.exists(evp(work, sid, 'receipt.json')):      # programs ran, nothing recorded yet: say how far the review is
            r = evaluate(work, sid, st, fp, legacy); return ('IN_PROGRESS' if r['status'] in GOOD else r['status']), (r.get('why') or 'every item decided: record the stage')
        return 'PENDING', 'not done'
    kinds = ('ai',) if e.get('status') == 'NOT_APPLICABLE' else ('ai', 'human') if st['kind'] == 'reviewed' else ('auto',)
    if e.get('type') not in kinds: return 'FAIL', f'checked by {e.get("type")!r}: unknown, only {" or ".join(kinds)} counts here (a person: "human", with his line in human_signoff.tsv)'
    if e.get('status') == 'NOT_APPLICABLE':
        prof = works()[work]['profile']
        return ('NOT_APPLICABLE', e.get('reason', '')) if sid in reg['profiles'][prof].get('na_allowed', []) and e.get('reason', '').strip() else ('FAIL', 'not applicable is not allowed for this stage and profile, or has no reason')
    if st['kind'] == 'reviewed':
        r = evaluate(work, sid, st, fp, legacy)
        if r['status'] not in GOOD: return r['status'], r['why']
        if any(r[k] != e.get(k) for k in ('items_sha', 'decisions_sha', 'receipt_sha')): return 'STALE', 'evidence changed after the stage was recorded: record it again'
        if not e.get('reports_confirmed'): return 'FAIL', 'the reports of the programs were not confirmed when the stage was recorded'
        if e.get('type') == 'human' and not signed(work, sid, st, fp): return 'FAIL', 'recorded as checked by a person, but there is no sign-off line for this version of the data and decisions'
    else:
        if e.get('status') != 'PASS': return 'FAIL', e.get('why', 'check failed')
        if e.get('log_sha') != fsha(os.path.join(SD, 'evidence', work, sid + '.log')): return 'STALE', 'the log of the automatic check is missing or changed: run it again'
        if any(x != 0 for x in e.get('exits', {}).values()) or not e.get('exits') or not e.get('checked'): return 'FAIL', 'the recorded run did not succeed or checked nothing'
    ch = changed(e.get('snapshot', {}), fp)
    if any(ch.values()) or set(e.get('snapshot', {})) != set(st['depends']): return 'STALE', 'data changed after the check: ' + ', '.join(f'{c} ×{len(v)}' for c, v in ch.items() if v)
    s = stale_tools(e, st, work)            # also for a changed legacy text: its review was made with these programs and rules
    if s: return 'STALE', s
    return ('PARTIAL', r['why']) if st['kind'] == 'reviewed' and r['status'] == 'PARTIAL' else ('PASS', '')
def stamp(work, st, extra):
    fp = fingerprints(work)
    return dict(extra, date=datetime.date.today().isoformat(), commit=head(), data={os.path.basename(f): fsha(f) for f in data_files(work)}, algo=algo(st), imports=imports(st), rules=rules(st, work), snapshot={c: fp[c] for c in st['depends']})

# ---------- commands ----------
def cmd_status(a):
    reg, wk = registry(), works()
    for work in ([a.work] if a.work else [w for w, v in wk.items() if v['state'] == 'managed']):
        if work not in wk: print(f'{work}: not in tools/stages/works.tsv'); continue
        leg = wk[work]['state'] == 'legacy'; j = journal(work); fp = fingerprints(work) if data_files(work) else None; nxt = None; part = []
        print(f'{work}  [{wk[work]["profile"]}, {wk[work]["state"]}]' + ('' if fp else '  (no data file yet)'))
        need = None
        if leg and fp:
            b = baseline(work, reg); ch = changed(b, fp, COMPS) if b else {}; need = {c for c, v in ch.items() if v}
            print('  legacy: ' + ('unchanged since the baseline: nothing required' if not need else 'changed since the baseline: ' + ', '.join(f'{c} ×{len(ch[c])}' for c in sorted(need))))
        for sid in reg['stages']:
            st = stage(reg, work, sid)
            if sid in reg['profiles'][wk[work]['profile']].get('na', {}): print(f'  {sid} NOT_APPLICABLE  {st["title"]}: {reg["profiles"][wk[work]["profile"]]["na"][sid]}'); continue
            s, why = verify(work, sid, reg, j, fp, leg) if fp else ('PENDING', 'no data')
            req = need is None or bool(need & set(st['depends'])); e = j['stages'].get(sid, {})
            tail = f'  [{e.get("type")}, {e.get("mode", "full")}, {e.get("date")}' + (f', {json.dumps(e["counts"])}' if 'counts' in e else '') + (f', checked {json.dumps(e["checked"])}' if e.get('checked') else '') + ']' if s in GOOD else ''
            print(f'  {sid} {s:<14} {st["title"]}' + ('' if req else '  (not required: nothing it covers changed)') + (f' — {why}' if why and (req or s != "PENDING") else '') + tail)
            if s == 'PARTIAL': part.append(sid)
            if st['kind'] == 'reviewed' and os.path.exists(evp(work, sid, 'receipt.json')):
                v_ = evaluate(work, sid, st, fp, leg); bk = v_.get('books')
                if v_.get('still'): print('       ' + v_['still'])
                if bk: print('       books: ' + ', '.join(f'{b}: {v if v == "not run" else f"{v[0]} items, {v[1]} open"}' for b, v in bk.items()))
            if req and s not in (*GOOD, 'NOT_APPLICABLE') and not nxt: nxt = sid
        print(f'  → next: {nxt} ({reg["stages"][nxt]["kind"]}; reference: {reg["stages"][nxt].get("ref", "")})' if nxt else '  → nothing to do: every required stage is PASS and current' if not part else f'  → every required stage is current; NOT COMPLETE (published before the rule, to be finished step by step): {", ".join(part)}')
    return 0
def corpus_state():
    """hash of everything a test of the whole corpus can read: every file of the repository, the files outside it that a program names (/tmp/vb/att.json), the settings. Left out: the journal and the evidence (they grow while the stages run), so a program that reads them is never remembered"""
    L, outside = [], set(); skip = {os.path.join(ROOT, 'tools/stages/journal'), os.path.join(ROOT, 'tools/stages/evidence'), os.path.realpath(OUT), os.path.abspath(OUT)}
    for d, dirs, files in os.walk(ROOT):
        dirs[:] = [x for x in dirs if x not in ('.git', '__pycache__', 'node_modules') and os.path.join(d, x) not in skip]
        for f in files:
            q = os.path.join(d, f)
            if f == '.git' or not os.path.isfile(q): continue
            L.append((os.path.relpath(q, ROOT), fsha(q)))
            if f.endswith('.py'): outside |= set(re.findall(r"""['"](/(?:tmp|home|mnt)/[^'"{}*\n]+)['"]""", open(q, encoding='utf8', errors='replace').read()))
    def out_(q):          # outside: a small file by its content; a large one, and every file in a folder, by size, dates (ctime cannot be set back) and inode
        if os.path.isfile(q): return h(open(q, 'rb').read()) if os.path.getsize(q) < 20 << 20 else store.stat_key(q)
        return os.path.isdir(q) and jh(sorted([os.path.join(d, f), store.stat_key(os.path.join(d, f))] for d, dirs, files in os.walk(q) if not own(d, dirs) for f in files if os.path.isfile(os.path.join(d, f))))
    def own(d, dirs): r = os.path.realpath(d); dirs[:] = [x for x in dirs if x != '.git']; return (r + '/').startswith((os.path.realpath(OUT) + '/', os.path.realpath(ROOT) + '/'))
    L += [(q, out_(q)) for q in outside]
    return jh([sorted(L, key=lambda x: x[0]), sys.version, sorted((k, v) for k, v in os.environ.items() if k.startswith(('ANAGNOSIS', 'MTP', 'LEM', 'MORPH')) and k != 'ANAGNOSIS_CHECK_REPORT')])
def whole_corpus(c):
    """a command that tests all texts at once gives the same answer for each work as long as no file changes: it runs once and its passed run is shown to the other works. A failed or incomplete run is never remembered"""
    prog = next((x for x in c.split() if x.endswith('.py')), ''); src = open(os.path.join(ROOT, prog), encoding='utf8').read() if prog and os.path.isfile(os.path.join(ROOT, prog)) else 'evidence'
    state = None if '{work}' in c or re.search('evidence|journal', src) else corpus_state(); f = state and os.path.join(OUT, 'corpus', jh([ROOT, c, state]) + '.json')
    if f and os.path.exists(f): r = json.load(open(f, encoding='utf8')); return r['code'], r['text'], f' (run of {r["at"]}, no file changed since)'
    p = subprocess.run(c, shell=True, cwd=ROOT, capture_output=True, text=True); text = p.stdout + p.stderr; code = p.returncode or (2 if re.search(r'^SKIP', text, re.M) else 0)       # a part that could not run is no pass
    if f and code == 0 and corpus_state() == state: os.makedirs(os.path.dirname(f), exist_ok=True); json.dump({'code': 0, 'text': text, 'at': datetime.datetime.now().isoformat(' ', 'seconds')}, open(f + f'.{os.getpid()}', 'w', encoding='utf8'), ensure_ascii=False); os.replace(f + f'.{os.getpid()}', f)
    return code, text, ''
def cmd_run(a):
    reg = registry(); st = stage(reg, a.work, a.stage)
    if st['kind'] != 'auto': sys.exit(f'{a.stage} is a reviewed stage: use exec / decide / record')
    out, ok, exits, checked = [], True, {}, {}
    for b in st.get('builtin', []):
        err, n = BUILTIN[b](a.work); out.append(f'== builtin {b}: {"ok" if not err else "FAIL"} ({n} objects)'); out += err; ok &= not err; checked[b] = n; exits[b] = 1 if err else 0
    for c in st.get('commands', []):
        code, text, when = whole_corpus(c.replace('{work}', a.work) if '{work}' in c else c)
        out.append(f'== {c}: exit {code}{when}'); out += [l for l in text.split('\n') if l.startswith('SKIP')]; out.append(text[-3000:]); ok &= code == 0; exits[c] = code; checked[c] = 'whole corpus'
    lp = os.path.join(SD, 'evidence', a.work, a.stage + '.log'); os.makedirs(os.path.dirname(lp), exist_ok=True); open(lp, 'w', encoding='utf8').write('\n'.join(out) + '\n')
    enter(a.work, a.stage, stamp(a.work, st, {'status': 'PASS' if ok else 'FAIL', 'type': 'auto', 'log_sha': fsha(lp), 'evidence': os.path.relpath(lp, ROOT), 'exits': exits, 'checked': checked,
        'why': '' if ok else '; '.join(l for l in out if not l.startswith('=='))[:300]}))
    print(f'{a.work} {a.stage}: {"PASS" if ok else "FAIL"}' + ('' if ok else '\n' + '\n'.join(out[:15]))); return 0 if ok else 1
def changed_keys(base, fp, comps):
    """item keys of everything that differs between two fingerprints"""
    kind = {'tr': 'tr', 'lemmas': 'lemma', 'gov': 'lemma', 'paradigms': 'lemma', 'alt': 'form'}; out = {}
    for c, ks in changed(base, fp, comps).items():
        for k in ks: out.setdefault('text' if c == 'sections' else f'{kind.get(c, "sec")}:{k}', []).append((c, fp[c].get(k, 'gone')))
    return out
# ---------- runs that need not be repeated ----------
def run_key(p, name, work, reg):
    """everything the outcome of one program on one data file depends on, or None if the registry does not say what that is"""
    ru = reg.get('reuse', {}).get(p.get('program'))
    if ru is None: return None
    def mine(f):         # of a table of fixes only this text's lines count
        t = os.path.join(ROOT, f)
        if not f.endswith('.tsv') or not os.path.exists(t): return fsha(t)
        return h(''.join(l for l in open(t, encoding='utf8') if {name, work} & set(re.split(r'[|\t]', l.rstrip('\n'))[:2])))
    data = [d for _, n, d in parts(work) if n == name or ru.get('scope') == 'work']
    if ru.get('scope') == 'work' and works().get(work, {}).get('profile') == 'plato': data += [d for w_, v in sorted(works().items()) if v['profile'] == 'plato' and w_ != work for _, _, d in parts(w_)]      # tr_align.py learns from all of Plato
    ext = {n: src_or_pin(n, name) for n in [*p.get('sources', []), *ru.get('sources', [])]}
    if any(v is None for v in ext.values()): return None
    return jh({'program': fsha(os.path.join(ROOT, p['program'])), 'parser': h(inspect.getsource(PARSERS[p['parser']])), 'cmd': p['cmd'], 'sources': ext, 'inputs': {f: mine(f) for f in ru.get('inputs', [])},
               'data': [{k: d.get(k) for k in ru['data']} if ru.get('data') else d for d in data]})
def src_or_pin(n, name): return pin_of(n, name) or src_sha(n, name)                # a source that is not at hand: the version pinned is the one that was used
def reusable(p, X, work, sid, st, reg, multi):
    """an earlier run of this program on this data file that still holds: (old producer record, 'disk' | 'confirmed'), or None.
    disk: the reports of the last run are there, unchanged. confirmed: they are gone (another machine), but the stage was recorded as
    PASS while they were there, and receipt and item list are still the recorded ones."""
    rp = evp(work, sid, 'receipt.json')
    if not os.path.exists(rp): return None
    rc = json.load(open(rp, encoding='utf8')); old = next((q for q in rc.get('producers', []) if q['name'] == p['name']), None)
    if rc.get('blocked') or not old or X.name not in old.get('reports', {}) or rc.get('items_sha') != fsha(evp(work, sid, 'items')): return None
    e = journal(work)['stages'].get(sid, {}); part = old.get('parts', {}).get(X.name); key = run_key(p, X.name, work, reg)
    if imports_changed(old.get('imports'), rc.get('commit'), imports(None, [p['program']])): return None
    if part:
        if not key or part['key'] != key or part['exit'] or part['checked'] != part['expected']: return None
        rep = old['reports'][X.name]; run = os.path.join(OUT, h(ROOT), work, sid, 'RUN.json'); log = os.path.join(X.out, p['name'] + '.log')
        if not part.get('confirmed') and os.path.exists(run) and json.load(open(run)).get('run_id') == rc['run_id'] and fsha(rep['path']) == rep['sha'] and fsha(log) == part['log_sha']: return old, 'disk'
    else:             # a receipt written before parts were kept (2026-12-22): the recorded hashes must show that nothing it depends on changed
        ru = reg.get('reuse', {}).get(p.get('program')); al = e.get('algo', {}); f = X.name + '.json'
        if ru is None or multi or old['exit'] or old['checked'] != old['expected'] or not key: return None
        if old['program_sha'] != fsha(os.path.join(ROOT, p['program'])) or al.get(f'stages.py:{p["parser"]}') != h(inspect.getsource(PARSERS[p['parser']])) or al.get('stage definition') != algo(st)['stage definition']: return None
        if any(src_or_pin(n, X.name) != old['sources'].get(n, {}).get('sha') for n in p.get('sources', [])) or rc.get('data', {}).get(f) != fsha(os.path.join(ROOT, 'data', f)): return None
        if ru.get('sources') or (ru.get('inputs') and git('diff', '--quiet', rc.get('commit') or 'none', '--', *ru['inputs']).returncode): return None
    if rc['mode'] == 'full' and e.get('status') in GOOD and e.get('reports_confirmed') and e.get('receipt_sha') == fsha(rp) and e.get('items_sha') == rc['items_sha']: return old, 'confirmed'
    return None
def cmd_exec(a):
    reg = registry(); st = stage(reg, a.work, a.stage); wk = works()[a.work]
    if st['kind'] != 'reviewed': sys.exit(f'{a.stage} is automatic: use run')
    mode = 'full' if a.full or wk['state'] != 'legacy' else 'delta'
    out = os.path.join(OUT, h(ROOT), a.work, a.stage); os.makedirs(out, exist_ok=True); os.makedirs(os.path.dirname(evp(a.work, a.stage, 'items')), exist_ok=True)
    fp = fingerprints(a.work); items = []; prods = []; rp = evp(a.work, a.stage, 'receipt.json'); run_id = os.urandom(6).hex()
    def block(why):
        if a.stage in journal(a.work)['stages'] and verify(a.work, a.stage, reg, journal(a.work), fp, wk['state'] == 'legacy')[0] in GOOD:      # nothing it covers changed: the evidence of the recorded run stays
            print(f'{a.work} {a.stage}: BLOCKED, not run again — {why}. The recorded PASS stands: nothing it covers has changed.'); return 1
        json.dump({'blocked': why, 'date': datetime.date.today().isoformat()}, open(rp, 'w'), indent=1); print(f'{a.work} {a.stage}: BLOCKED — {why}'); return 1
    if not st.get('producers'): return block('the stage names no program')
    P = parts(a.work); only = set((getattr(a, 'book', None) or '').split(',')) - {''}; prev = read_items(a.work, a.stage)
    if only - {pre.rstrip(':') for pre, _, _ in P}: sys.exit(f'{a.work} has no book {", ".join(sorted(only - {pre.rstrip(":") for pre, _, _ in P}))}')
    # the programs run in both modes: a legacy text whose content changed is compared again, not only listed
    for p in st['producers']:
        if p.get('program') and not os.path.exists(os.path.join(ROOT, p['program'])): return block(f'program {p["program"]} is missing')
        agg = {'name': p['name'], 'program': p.get('program', 'tools/stages.py:' + p.get('builtin', '')), 'program_sha': fsha(os.path.join(ROOT, p['program'])) if p.get('program') else h(inspect.getsource(PRODUCERS[p['builtin']])),
               'cmd': [], 'sources': {}, 'exit': 0, 'reports': {}, 'checked': 0, 'expected': 0, 'found': 0, 'error': '', 'run_id': run_id, 'parts': {}, **({'imports': imports(None, [p['program']])} if p.get('program') else {})}
        for pre, name, d in P:
            X = Part(pre, name, d, os.path.join(out, name)); os.makedirs(X.out, exist_ok=True); src = {}
            old = reusable(p, X, a.work, a.stage, st, reg, len(P) > 1) if p.get('program') and not a.fresh else None
            if old:
                q, how = old; o = q.get('parts', {}).get(name) or {'checked': q['checked'], 'expected': q['expected'], 'exit': 0, 'date': json.load(open(rp))['date'], 'cmd': q['cmd'][0]}
                if how == 'disk': it, n, exp = PARSERS[p['parser']](X, open(os.path.join(X.out, p['name'] + '.log'), encoding='utf8').read())
                else: it, n, exp = [(i['id'], i['key'], i['what']) for i in prev if i['source'] == p['name'] and (not pre or i['key'].split(':', 1)[-1].startswith(pre))], o['checked'], o['expected']
                agg['parts'][name] = dict(o, key=run_key(p, name, a.work, reg), reused=how, **({'confirmed': journal(a.work)['stages'][a.stage]['reports_confirmed']} if how == 'confirmed' else {}))
                for sn in p.get('sources', []): agg['sources'][f'{sn}:{name}' if len(P) > 1 else sn] = {'sha': src_or_pin(sn, name)}
                agg['cmd'].append(o.get('cmd', '')); agg['checked'] += n; agg['expected'] = None if agg['expected'] is None else agg['expected'] + exp; agg['found'] += len(it); agg['reports'][name] = q['reports'][name]
                items += [(i, k, item_fp(fp, st, k), p['name'], w_) for i, k, w_ in it]; continue
            if only and pre.rstrip(':') not in only: continue                          # not run now and no earlier run holds: the stage stays open
            for sn in p.get('sources', []):
                path = src_path(sn, name)
                if not path or (sn == 'glaux_dir' and not src_sha(sn, name)): return block(f'source {sn} is not available for {name} (tools/stages/sources.json; ${sources().get(sn, {}).get("env", "?")})')
                sha = src_sha(sn, name)
                if pin_of(sn, name) and pin_of(sn, name) != sha: return block(f'source {sn} is not the pinned version for {name} ({sha} ≠ {pin_of(sn, name)}); accept it deliberately with "stages.py pin {sn} {name}"')
                src[sn] = path; agg['sources'][f'{sn}:{name}' if len(P) > 1 else sn] = {'sha': sha}
            rep = os.path.join(X.out, {'align_glaux': 'align.tsv', 'new_lemmas': 'new_lemmas.tsv', 'study_base': 'study_base.tsv', 'study_print': 'study_print.tsv'}[p['builtin']] if p.get('builtin') else (p['report'].replace('{out}/', '') if p.get('report') else p['name'] + '.log'))
            if os.path.exists(rep): os.remove(rep)                                  # an old report is never evidence of this run
            log, code, cmd = '', 0, p.get('builtin', '')
            try:
                if p.get('builtin'): it, n, exp = PRODUCERS[p['builtin']](X, src)
                else:
                    cmd = p['cmd'].replace('{work}', name).replace('{out}', X.out)
                    for m in re.findall(r'\{out:(\w+)\}', cmd): cmd = cmd.replace('{out:%s}' % m, os.path.join(OUT, h(ROOT), a.work, m, name))
                    for sn, path in src.items(): cmd = cmd.replace('{src:%s}' % sn, path)
                    r = subprocess.run(cmd, shell=True, cwd=ROOT, capture_output=True, text=True, env=dict(os.environ, ANAGNOSIS_ROOT=ROOT)); log, code = r.stdout + r.stderr, r.returncode
                    open(os.path.join(X.out, p['name'] + '.log'), 'w', encoding='utf8').write(log)
                    it, n, exp = PARSERS[p['parser']](X, log) if code == 0 else ([], 0, None)
            except Exception as ex: it, n, exp, code, log = [], 0, None, 99, f'{type(ex).__name__}: {ex}'
            if code == 0 and not os.path.exists(rep): code, log = 98, f'the program wrote no report ({rep})'
            moved = [sn for sn in src if src_sha(sn, name) != agg['sources'][f'{sn}:{name}' if len(P) > 1 else sn]['sha']]
            if code == 0 and moved: code, log = 97, f'source {", ".join(moved)} changed while the program ran'
            if code == 0:                                       # a version is pinned by a run that worked, never by one that failed
                for sn in src:
                    if not pin_of(sn, name): set_pin(sn, name, src_sha(sn, name))
            lg = os.path.join(X.out, p['name'] + '.log')
            if p.get('program'): agg['parts'][name] = {'key': run_key(p, name, a.work, reg), 'exit': code, 'checked': n, 'expected': exp, 'log_sha': fsha(lg), 'date': datetime.date.today().isoformat(), 'cmd': cmd}
            agg['cmd'].append(cmd); agg['exit'] = agg['exit'] or code; agg['checked'] += n; agg['expected'] = (agg['expected'] + exp) if exp is not None and agg['expected'] is not None else None
            agg['found'] += len(it); agg['reports'][name] = {'path': rep, 'sha': fsha(rep)}; agg['error'] = agg['error'] or (log[-300:] if code else '')
            items += [(i, k, item_fp(fp, st, k), p['name'], w_) for i, k, w_ in it]
        prods.append(agg)
    json.dump({'run_id': run_id, 'started': datetime.datetime.now().isoformat(timespec='seconds')}, open(os.path.join(out, 'RUN.json'), 'w'))
    if mode == 'delta':
        e = journal(a.work)['stages'].get(a.stage); since = 'the last check' if e and e.get('status') in GOOD else 'the baseline'
        base = e['snapshot'] if e and e.get('status') in GOOD else baseline(a.work, reg)
        if base is None: return block('no baseline: the text was not in the repository at the cutoff commit')
        ck = changed_keys(base, fp, st['depends']); keep = {d_[0] for d_ in rows(evp(a.work, a.stage, 'decisions'), '\t')}
        new = [i for i in items if i[1] in ck or (i[1] == 'text' and ck)]                                    # what the programs report in the changed passages
        nid = {i[0] for i in new}; old = [(i['id'], i['key'], i['fp'], i['source'], i['what']) for i in read_items(a.work, a.stage) if i['id'] in keep - nid and (i['id'].startswith('chg:') or i['id'] in {x[0] for x in items})]   # earlier, decided changes stay on record
        items = old + new + [(f'chg:{c}:{k.split(":", 1)[-1]}:{nh}', k, item_fp(fp, st, k), 'change', f'{c} changed since {since}') for k, v in ck.items() for c, nh in v]
    else:      # a difference that was corrected is no longer reported: it stays on record as fixed, so that found = fixed + accepted + unresolved holds over the whole life of the stage
        got = {i[0] for i in items}; was = {i['id']: i for i in read_items(a.work, a.stage)}
        for r in rows(evp(a.work, a.stage, 'decisions'), '\t'):
            if len(r) >= 5 and r[1] == 'fixed' and r[0] not in got and r[0] in was and not ref_bad(r[2], a.work, was[r[0]]):
                items.append((r[0], was[r[0]]['key'], r[4], 'fixed earlier', 'no longer reported after the correction: ' + was[r[0]]['what'].replace('no longer reported after the correction: ', ''))); got.add(r[0])
    seen = {}; out_ = []
    for i in items:      # the same line twice is one item; two different findings under one id are two, and the second needs a decision of its own
        x, n_, sig = i[0], 1, (i[1], str(i[4]))
        while x in seen and seen[x] != sig: n_ += 1; x = f'{i[0]}~~{n_}'
        if x not in seen: seen[x] = sig; out_.append((x, *i[1:]))
    items = out_; bind(a.work, a.stage)
    store.put(evp(a.work, a.stage, 'items'), '#id\tkey\tfp\tsource\twhat\n' + ''.join('\t'.join(map(str, i)) + '\n' for i in items))
    store.put(rp, json.dumps({'mode': mode, 'run_id': run_id, 'date': datetime.date.today().isoformat(), 'commit': head(), 'producers': prods, 'items_sha': fsha(evp(a.work, a.stage, 'items')), 'data': {os.path.basename(f): fsha(f) for f in data_files(a.work)},
               'snapshot': {c: fp[c] for c in st['depends']}}, ensure_ascii=False, indent=1, sort_keys=True))
    r = evaluate(a.work, a.stage, st, fp, wk['state'] == 'legacy', strict=True)
    print(f'{a.work} {a.stage} [{mode}]: ' + '; '.join(f'{p["name"]} exit {p["exit"]}, checked {p["checked"]}/{p["expected"]}, found {p["found"]}' + (f' ({r_} of {len(p["reports"])} taken over from an earlier run)' if (r_ := sum('reused' in x for x in p['parts'].values())) else '') for p in prods) + f' → {len(items)} items → {r["status"]}' + (f' — {r["why"]}' if r.get('why') else '') + (f'\n  {r["still"]}' if r.get('still') else ''))
    return 0 if r['status'] in (*GOOD, 'IN_PROGRESS') else 1
def bind(work, sid):
    """decisions written before Dec 23, 2026 do not say what the program had reported. Before a new item list replaces the one they were made for, that is added"""
    rp = evp(work, sid, 'receipt.json'); dp = evp(work, sid, 'decisions')
    if not os.path.exists(rp) or json.load(open(rp, encoding='utf8')).get('items_sha') != fsha(evp(work, sid, 'items')): return
    by = {i['id']: i for i in read_items(work, sid)}
    with store.lock(dp):
        cur = rows(dp, '\t'); new = [r + [what_sha(by[r[0]])] if len(r) == 5 and r[0] in by and by[r[0]]['fp'] == r[4] else r for r in cur]
        if new != cur: store.put(dp, DEC_HEAD + ''.join('\t'.join(r) + '\n' for r in new))
def cmd_decide(a):
    with store.lock(evp(a.work, a.stage, 'decisions')): return decide(a)          # two agents may decide items of one stage at the same time
def decide(a):
    items = read_items(a.work, a.stage); dp = evp(a.work, a.stage, 'decisions'); cur = rows(dp, '\t'); a.note, a.ref = (re.sub(r'\s*[\t\r\n]\s*', ' ', x) for x in (a.note, a.ref))
    run = json.load(open(evp(a.work, a.stage, 'receipt.json'), encoding='utf8')).get('run_id', '') if items else ''
    holds = lambda r, i: len(r) >= 5 and r[4] == i['fp'] and (len(r) == 5 or not r[5] or r[5] == what_sha(i))
    if getattr(a, 'file', None):          # many decisions, each with its own reason: ID, verdict, reference, note per line; all or nothing, same rules as one by one
        by = {i['id']: i for i in items}; new = [r + [''] * (4 - len(r)) for r in rows(a.file, '\t')]; err = []
        valid = {r[0] for r in cur if r[0] in by and holds(r, by[r[0]])}; seen = set()
        for i, v, ref, note in (r[:4] for r in new):
            if i not in by: err.append(f'no such item {i}')
            elif i in seen: err.append(f'twice in the file: {i}')
            elif i in valid and not a.replace: err.append(f'already decided: {i}')
            elif v not in ('fixed', 'accepted', 'unresolved'): err.append(f'{i}: verdict {v!r}')
            elif v == 'fixed' and (x := ref_bad(ref, a.work, by[i])): err.append(f'{i}: reference {ref!r}: {x}')
            elif not note.strip(): err.append(f'{i}: no reason')
            seen.add(i)
        if err: sys.exit(f'refused, nothing written ({len(err)}): ' + '; '.join(err[:5]))
        cur = [r for r in cur if r[0] not in seen] + [[i, v, ref, note, by[i]['fp'], what_sha(by[i]), run] for i, v, ref, note in (r[:4] for r in new)]
        store.put(dp, DEC_HEAD + ''.join('\t'.join(r) + '\n' for r in cur)); print(f'{len(seen)} decided'); return 0
    hit = [i for i in items if (a.id and i['id'] == a.id) or (a.match and fnmatch.fnmatch(i['id'], a.match))]
    if not hit: sys.exit('no such item')
    if not a.verdict: sys.exit('refused: --verdict is needed')
    for i in hit if a.verdict == 'fixed' else ():
        if x := ref_bad(a.ref, a.work, i): sys.exit(f'refused: --ref must be FILE:KEY naming the line that corrected {i["id"]} (file inside the repository, KEY = the start of the line, a tab written as a blank); got {a.ref!r}: {x}')
    if a.verdict == 'accepted' and not a.note.strip(): sys.exit('refused: accepted needs --note with the reason')
    by = {i['id']: i for i in items}; valid = {r[0] for r in cur if r[0] in by and holds(r, by[r[0]])}
    dup = [i['id'] for i in hit if i['id'] in valid]
    if dup and not a.replace: sys.exit(f'refused: already decided ({", ".join(dup[:3])}); use --replace to change a decision')
    ids = {i['id'] for i in hit}; cur = [r for r in cur if not (r[0] in ids and (a.replace or r[0] not in valid))]
    cur += [[i['id'], a.verdict, a.ref, a.note, i['fp'], what_sha(i), run] for i in hit]
    store.put(dp, DEC_HEAD + ''.join('\t'.join(r) + '\n' for r in cur)); print(f'{len(hit)} decided'); return 0
def cmd_record(a):
    reg = registry(); st = stage(reg, a.work, a.stage); leg = works()[a.work]['state'] == 'legacy'
    if st['kind'] != 'reviewed': sys.exit(f'{a.stage} is automatic: its status comes from "run", not from a person or a model')
    r = evaluate(a.work, a.stage, st, None, leg, strict=True); j = journal(a.work)        # strict: the reports of the run must be on disk and unchanged now
    if r['status'] in ('BLOCKED', 'STALE') or 'counts' not in r: print(f'{a.work} {a.stage}: {r["status"]} — {r["why"]}'); return 1
    if a.type == 'human' and not signed(a.work, a.stage, st):
        sys.exit(f'refused: "human" needs the person\'s own line in tools/stages/human_signoff.tsv for exactly this version:\n  {a.work}|{a.stage}|NAME|DATE|SCOPE|{token(a.work, a.stage, st)}\nA check by Claude is recorded as ai; Claude does not write that line.')
    if r['status'] not in GOOD and r['mode'] == 'delta' and j['stages'].get(a.stage, {}).get('status') in GOOD:      # the good record says since when changes are asked for
        print(f'{a.work} {a.stage}: {r["status"]} — {r.get("why", "")}. Not recorded: the earlier record stays until this review is finished'); return 1
    rc = json.load(open(evp(a.work, a.stage, 'receipt.json'), encoding='utf8'))
    enter(a.work, a.stage, stamp(a.work, st, {'status': r['status'], 'type': a.type, 'mode': r['mode'], 'counts': r['counts'], 'undecided': r['undecided'], 'checked': r['checked'], 'producers': rc.get('producers', []),
        'items_sha': r['items_sha'], 'decisions_sha': r['decisions_sha'], 'receipt_sha': r['receipt_sha'], 'why': r.get('why', ''), 'reports_confirmed': datetime.datetime.now().isoformat(timespec='seconds'), 'evidence': os.path.relpath(evp(a.work, a.stage, 'decisions'), ROOT)}))
    print(f'{a.work} {a.stage}: {r["status"]}  {json.dumps(r["counts"])}' + (f' — {r["why"]}' if r.get('why') else '')); return 0 if r['status'] in GOOD else 1
def cmd_token(a): print(f'{a.work}|{a.stage}|NAME|DATE|SCOPE|{token(a.work, a.stage, stage(registry(), a.work, a.stage))}'); return 0
def cmd_pin(a):
    name, work = a.work, a.stage or '*'                                       # argparse: pin SOURCE [WORK]
    sha = src_sha(name, work, fresh=True)                                     # a version is accepted by its whole content, read now
    if not sha: sys.exit('source not available')
    if sources()[name].get('per_work') and work == '*': sys.exit(f'refused: name the work (stages.py pin {name} WORK). A build is accepted for one work at a time; the others keep the version their records were made with')
    set_pin(name, work, sha); print(f'{name}: pinned {sha}' + (f' for {work}' if work != '*' else '')); return 0
def cmd_rehash(a):
    """the sources of which a run only looks at size and dates (large files, folders): all bytes read again. What is pinned under a hash of the whole content must have it"""
    bad = 0; S = sources()
    for name, e in S.items():
        if name.startswith('_') or '{f}' in e.get('path', '') or e.get('suffix') or name == 'glaux_dir': continue      # small files: hashed whole at every use
        p = src_path(name, '*'); q = p and src_parts(name, p)
        if not p: print(f'{name}: not at hand, nothing compared'); continue
        if not q: continue
        t = datetime.datetime.now(); n0 = len(store.ALTERED); full = store.content(q, fresh=True); pins = set(e.get('pin', {}).values()); V = e.get('versions', {}); part = os.path.join(p, e['probe']) if e.get('probe') else p
        took = f'{(datetime.datetime.now() - t).total_seconds():.0f} s'; hit = [i for i, v in V.items() if v['full'] == full]; old = store.weak(part) if os.path.isfile(part) else None
        if full is None: print(f'{name}: a part named under "content" is missing'); bad = 1; continue
        if len(store.ALTERED) > n0: print(f'{name}: CHANGED while size, dates and inode stayed the same: the disk or a program altered it'); bad = 1
        if hit: print(f'{name}: {hit[0]}, whole content as recorded ({took})' + ('' if set(hit) & pins else '; not the version pinned')); continue
        if old in pins and old in V: print(f'{name}: CHANGED INSIDE: the old partial hash {old} still fits, the whole content is not the one recorded ({V[old]["full"][:12]} ≠ {full[:12]})'); bad = 1
        elif old in pins and a.migrate:
            with store.lock(os.path.join(SD, 'sources.json')):
                S2 = sources(); S2[name].setdefault('versions', {})[old] = {'full': full, 'date': datetime.date.today().isoformat(), 'how': 'pinned by a partial hash (large file: size and both ends; folder: one program). That hash still fitted on this day; the whole content was read only then. Records made before rest on the partial hash'}; save_sources(S2)
            print(f'{name}: {old}: the old partial hash fits, whole content recorded ({took})')
        elif old in pins: print(f'{name}: {old} is a partial hash and fits; the whole content was never recorded: stages.py rehash --migrate'); bad = 1
        else: print(f'{name}: another version than the pinned one ({full[:12]}, pinned {", ".join(sorted(pins)) or "nothing"}): the recorded stages keep theirs')
    return bad
def tree_state():
    """the git tree of all files as they are now (tracked and new, without the ignored ones); flags like assume-unchanged hide nothing. Nothing is written into the repository"""
    ob = git('rev-parse', '--path-format=absolute', '--git-path', 'objects').stdout.strip()
    if not ob: return None
    with tempfile.TemporaryDirectory(prefix='state_') as d:
        env = dict(os.environ, GIT_INDEX_FILE=os.path.join(d, 'index'), GIT_OBJECT_DIRECTORY=os.path.join(d, 'objects'), GIT_ALTERNATE_OBJECT_DIRECTORIES=ob); os.mkdir(os.path.join(d, 'objects'))
        for c in (['read-tree', 'HEAD'], ['add', '-A'], ['write-tree']):
            r = subprocess.run(['git', '-C', ROOT, *c], env=env, capture_output=True, text=True)
            if r.returncode: return None
        return r.stdout.strip()
def cmd_state(a): t = tree_state(); print(t or ''); return 0 if t else 1
def required_tests(reg):
    """the list of the registry and every test file that exists: a new test is demanded without being entered anywhere"""
    L = list(reg.get('required_checks', [])); have = {c.split()[0] for c in L}
    return L + [f for f in (os.path.relpath(p, ROOT) for p in sorted(glob.glob(os.path.join(ROOT, 'tools', '**', 'test_*.py'), recursive=True))) if f not in have and '__pycache__' not in f]
def runs(cmd, c): return re.search(r'(^|[\s;&|])python3 ' + re.escape(c) + r'(?![\w./-])', cmd)          # a line of check.sh
def ran(cmd, c): return re.match(r'(env( -u \w+| \w+=\S*)* )?python3 ' + re.escape(c) + r'(?![\w./-])', cmd.strip())          # the command of a report: this program itself, not "true python3 …"
def check_proof(reg, path, commit=None, allow=False):
    """(what blocks, what is not proved) from the report of tools/check.sh: did every required test run and pass, on this state of the files?"""
    if not path: return [], ['no report of tools/check.sh was given']
    if not os.path.exists(path): return [f'tests: no report {path}'], []
    R = [l.rstrip('\n').split('\t') + [''] * 7 for l in open(path, encoding='utf8') if l.strip()]; end = [r for r in R if r[0] == '#state']; bad, soft = [], []; now = tree_state()
    if len(end) != 1 or R[-1][0] != '#state': bad.append('tests: the report is not complete (tools/check.sh did not come to its end)')
    else:
        _, a, b = end[0][:3]; want = git('rev-parse', f'{commit}^{{tree}}').stdout.strip() if commit else now
        if not a or a != b: bad.append('tests: files changed while the checks ran, or their state is not known')
        elif not want or not a == want == now: bad.append(f'tests: they ran on another state of the files ({a[:10]}) than the one to be published ({(want or "?")[:10]}, files now {(now or "?")[:10]})')
    for c in required_tests(reg):
        r = [x for x in R if x[0][0] != '#' and ran(x[3], c)]
        if not r: bad.append(f'tests: {c} was not run')
        for x in r:
            if x[1] == 'FAILED' or x[1] == 'passed' and x[4] != '0' or x[1] not in ('passed', 'not run', 'partly run'): bad.append(f'tests: {c}: {x[1]} (exit code {x[4]})')
            elif x[1] != 'passed': (soft if allow else bad).append(f'tests: {c}: {x[1]}: {x[2]}')
    return bad, soft
def cmd_na(a):
    reg = registry(); prof = works()[a.work]['profile']
    if a.stage not in reg['profiles'][prof].get('na_allowed', []) or not a.reason.strip(): sys.exit(f'refused: {a.stage} cannot be "not applicable" for profile {prof} (or no reason given)')
    enter(a.work, a.stage, {'status': 'NOT_APPLICABLE', 'reason': a.reason, 'date': datetime.date.today().isoformat(), 'type': 'ai'}); return 0
def cmd_gate(a):
    reg, wk = registry(), works(); block = []; part = []; nm = nl = 0
    for t in site_texts():
        if not data_files(t): continue                       # announced, not on the site yet
        if t not in wk: block.append(f'{t}: on the site but not registered in tools/stages/works.tsv'); continue
        j = journal(t); fp = fingerprints(t); leg = wk[t]['state'] == 'legacy'; block += [f'{t} A05: {e}' for e in sense_errors(t)]
        if wk[t]['profile'] == 'study': block += [f'{t} A02: {e}' for e in chk_study_print(t)[0]]      # always, whatever changed: the word list alone may differ while the visible text is the same
        if leg:
            b = baseline(t, reg)
            if b is None: block.append(f'{t}: listed as legacy but its data was not in the repository at the cutoff commit {reg.get("legacy_cutoff")}'); continue
            need = {c for c, v in changed(b, fp, COMPS).items() if v}
            if not need: continue
            nl += 1
        else: nm += 1
        for sid in required(reg, wk[t]['profile']):
            if leg and not need & set(stage(reg, t, sid)['depends']): continue
            s, why = verify(t, sid, reg, j, fp, leg)
            if s == 'PARTIAL': part.append(f'{t} {sid}: {why}')
            elif s not in ('PASS', 'NOT_APPLICABLE'): block.append(f'{t} {sid} ({reg["stages"][sid]["title"]}): {s} — {why}' + (' [legacy text changed since the baseline]' if leg else ''))
    chk = open(os.path.join(ROOT, 'tools', 'check.sh'), encoding='utf8').read() if os.path.exists(os.path.join(ROOT, 'tools', 'check.sh')) else ''
    chk = [l for l in chk.split('\n') if not l.lstrip().startswith('#')]; block += [f'tools/check.sh no longer runs {c}' for c in required_tests(reg) if not any(runs(l, c) for l in chk)]
    bad, soft = check_proof(reg, a.checks, a.commit, a.allow_not_run); block += bad
    if soft: print('THE TESTS ARE NOT PROVED to have run on this state' + (' (this gate looked at the stages only):' if not a.checks else ' in full:')); print('\n'.join('  ' + x for x in soft))
    elif not bad: print(f'tests: all {len(required_tests(reg))} required checks ran and passed on this very state of the files')
    if part: print('not complete, published before the rule and allowed to be finished step by step (registry.json, sense_reading):\n' + '\n'.join('  ' + x for x in part))
    if block: print('PUBLICATION BLOCKED by the stage gate:'); print('\n'.join('  ' + b for b in block)); return 1
    print(f'stage gate: ok ({nm - len({x.split()[0] for x in part if wk[x.split()[0]]["state"] == "managed"})} managed text{"s" if nm != 1 else ""} fully checked{f", {len(part)} text{'s' if len(part) != 1 else ''} not complete (above)" if part else ""}; {nl} changed legacy text{"s" if nl != 1 else ""} with every change reviewed; unchanged legacy texts carry no stage credit)'); return 0

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest='cmd', required=True)
    p = sub.add_parser('status'); p.add_argument('work', nargs='?')
    for n in ('run', 'exec', 'decide', 'record', 'token', 'na', 'pin'):
        p = sub.add_parser(n); p.add_argument('work'); p.add_argument('stage', nargs='?' if n == 'pin' else None)
        if n == 'exec': p.add_argument('--full', action='store_true'); p.add_argument('--book', help='only these books of a work in several files, e.g. 1 or 1,2'); p.add_argument('--fresh', action='store_true', help='repeat runs that could be taken over')
        if n == 'decide':
            p.add_argument('--id'); p.add_argument('--match'); p.add_argument('--file', help='TSV: id, verdict, reference, note'); p.add_argument('--verdict', default='', choices=['', 'fixed', 'accepted', 'unresolved'])
            p.add_argument('--ref', default=''); p.add_argument('--note', default=''); p.add_argument('--replace', action='store_true')
        if n == 'record': p.add_argument('--type', choices=['ai', 'human'], default='ai')
        if n == 'na': p.add_argument('--reason', required=True)
    p = sub.add_parser('gate'); p.add_argument('--checks', help='the report of tools/check.sh (ANAGNOSIS_CHECK_REPORT)'); p.add_argument('--commit', help='the commit to be published'); p.add_argument('--allow-not-run', action='store_true')
    p = sub.add_parser('rehash'); p.add_argument('--migrate', action='store_true'); sub.add_parser('state')
    a = ap.parse_args(); sys.exit(globals()['cmd_' + a.cmd](a))
