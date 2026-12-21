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
  stages.py decide WORK STAGE (--id ID | --match GLOB) --verdict fixed|accepted|unresolved [--ref FILE:KEY] [--note …] [--replace]
  stages.py record WORK STAGE [--type ai|human]
  stages.py token WORK STAGE              the code a person puts into his own line of tools/stages/human_signoff.tsv
  stages.py pin SOURCE [WORK]             accept the present version of an external source (stales the stages that used the old one)
  stages.py na WORK STAGE --reason …      only where the profile allows it
  stages.py gate                          exit 1 if anything blocks publication (called by tools/publish.sh)
Reports of the programs stay outside the repository ($ANAGNOSIS_OUT, default /tmp/anagnosis_stages): they may quote
sources that must not be published; the repository keeps ids, our own readings and hashes."""
import argparse, datetime, fnmatch, glob, hashlib, inspect, json, os, re, subprocess, sys, unicodedata

ROOT = os.environ.get('ANAGNOSIS_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SD = os.path.join(ROOT, 'tools', 'stages'); OUT = os.environ.get('ANAGNOSIS_OUT', '/tmp/anagnosis_stages')
COMPS = ('greek', 'sections', 'tr', 'cards', 'lemmas', 'prov')
h = lambda s: hashlib.sha256(s.encode('utf8') if isinstance(s, str) else s).hexdigest()[:12]
jh = lambda o: h(json.dumps(o, ensure_ascii=False, sort_keys=True))
def fsha(p):
    if not os.path.exists(p): return None
    if os.path.isdir(p): return h('\n'.join(f'{f}:{os.path.getsize(os.path.join(p, f))}' for f in sorted(os.listdir(p))))
    n = os.path.getsize(p)
    if n < 200 << 20: return h(open(p, 'rb').read())
    with open(p, 'rb') as f:                                   # very large file (a database): size + both ends
        a = f.read(1 << 20); f.seek(n - (1 << 20)); return h(str(n).encode() + a + f.read())
def rows(p, sep='|'):
    if not os.path.exists(p): return []
    return [l.rstrip('\n').split(sep) for l in open(p, encoding='utf8') if l.strip() and not l.startswith('#')]
def registry(): return json.load(open(os.path.join(SD, 'registry.json'), encoding='utf8'))
def works(): return {r[0]: {'profile': r[1], 'state': r[2]} for r in rows(os.path.join(SD, 'works.tsv'))}
def site_texts(): return re.findall(r"^\s*\{ id: '([a-z0-9]+)'", open(os.path.join(ROOT, 'js', 'app.js'), encoding='utf8').read(), re.M)
def data_files(work):
    one = os.path.join(ROOT, 'data', work + '.json')
    return [one] if os.path.exists(one) else sorted(glob.glob(os.path.join(ROOT, 'data', work + '-[0-9]*.json')), key=lambda p: int(re.search(r'-(\d+)\.json$', p).group(1)))
def jpath(work): return os.path.join(SD, 'journal', work + '.json')
def journal(work): return json.load(open(jpath(work), encoding='utf8')) if os.path.exists(jpath(work)) else {'work': work, 'stages': {}}
def save(work, j):
    os.makedirs(os.path.dirname(jpath(work)), exist_ok=True)
    open(jpath(work), 'w', encoding='utf8').write(json.dumps(j, ensure_ascii=False, indent=1, sort_keys=True) + '\n')
def evp(work, stage, kind): return os.path.join(SD, 'evidence', work, f'{stage}.{kind}' + ('' if '.' in kind else '.tsv'))
def git(*a): return subprocess.run(['git', '-C', ROOT, *a], capture_output=True, text=True)
def head(): return git('rev-parse', '--short', 'HEAD').stdout.strip() or None

# ---------- fingerprints: one hash per section and component ----------
def load(work): return [((re.search(r'-(\d+)\.json$', f).group(1) + ':') if re.search(r'-\d+\.json$', f) else '', json.load(open(f, encoding='utf8'))) for f in data_files(work)]
def fingerprints(work, loaded=None):
    fp = {c: {} for c in COMPS}
    for pre, d in (loaded if loaded is not None else load(work)):
        W, L, P = d['W'], d['L'], d['P']; S, Q = d.get('S', ''), d.get('Q', ''); order = []
        for page, secs in d['pages']:
            for sec in secs:
                key = f'{pre}{page}.{sec[0]}'; order.append(key); a, b = sec[2][0] - 1, sec[2][1]   # word ranges are 1-based, inclusive
                fp['greek'][key] = h(sec[1])
                fp['cards'][key] = h('\x1f'.join(f'{w[0]}|{L[w[1]][0]}|{P[w[2]][0]}' for w in W[a:b]))
                fp['prov'][key] = h(S[a:b] + '/' + Q[a:b])
        fp['sections'][pre or '-'] = h(' '.join(order))
        for lang, t in (d.get('tr') or {}).items():
            for k, v in t.items(): fp['tr'][f'{pre}{lang}:{k}'] = h(v if isinstance(v, str) else json.dumps(v, ensure_ascii=False))
        for l in L: fp['lemmas'][pre + l[0]] = h('|'.join(str(x) for i, x in enumerate(l) if i != 5))
    return fp
def changed(snap, now, comps=None):
    return {c: sorted(k for k in set(snap.get(c, {})) | set(now.get(c, {})) if snap.get(c, {}).get(k) != now.get(c, {}).get(k)) for c in (comps or snap)}
def baseline(work, reg):
    """fingerprints of a legacy text as it was at the cutoff commit (content, not mere existence); None if it was not there"""
    c = reg.get('legacy_cutoff'); cache = os.path.join(OUT, 'baseline', f'{h(ROOT)}_{c}_{work}.json')
    if os.path.exists(cache): return json.load(open(cache))
    names = [n for n in git('ls-tree', '--name-only', c, 'data/').stdout.split() if re.fullmatch(rf'data/{work}(-\d+)?\.json', n)]
    if not names: return None
    names.sort(key=lambda n: int(re.search(r'-(\d+)\.json$', n).group(1)) if '-' in os.path.basename(n) else 0)
    fp = fingerprints(work, [((re.search(r'-(\d+)\.json$', n).group(1) + ':') if re.search(r'-\d+\.json$', n) else '', json.loads(git('show', f'{c}:{n}').stdout)) for n in names])
    os.makedirs(os.path.dirname(cache), exist_ok=True); json.dump(fp, open(cache, 'w')); return fp
def item_fp(fp, st, key):
    """hash of what a decision about this item was made on"""
    k, _, rest = key.partition(':')
    if k == 'sec': return h(''.join(fp[c].get(rest, '-') for c in ('greek', 'cards', 'prov') if c in st['depends']) or fp['greek'].get(rest, '-'))
    if k == 'tr': return fp['tr'].get(rest, '-')
    if k == 'lemma': return fp['lemmas'].get(rest, '-')
    return jh({c: fp[c] for c in st['depends']})
def steph(work, ref):          # '43d' → '43.4'
    m = re.fullmatch(r'(\d+)([a-e])', ref); return f'{m.group(1)}.{"abcde".index(m.group(2)) + 1}' if m else ref
def n_sections(work): return sum(len(p[1]) for _, d in load(work) for p in d['pages'])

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
        bad = set(Q) - set('miahd-')
        if bad: err.append(f'{pre}unknown review status {sorted(bad)}')
        if 'h' in Q and not ({work, name} & human): err.append(f'{pre}{Q.count("h")} cards marked "checked by a person" but tools/review_human.tsv has no line for this text')
        if Q and Q.count('i') > 0.9 * n and not ({work, name} & whole): err.append(f'{pre}whole text marked AI-reviewed without a line in tools/review_log.tsv')
    return err, tot
BUILTIN = {'sections': chk_sections, 'glosses': chk_glosses, 'provenance': chk_prov}

# ---------- external sources ----------
def sources(): p = os.path.join(SD, 'sources.json'); return json.load(open(p, encoding='utf8')) if os.path.exists(p) else {}
def src_path(name, work):
    s = sources().get(name)
    if not s: return None
    t = os.environ.get(s.get('env', '-')) or s.get('path', '')
    if '{f}' in t:
        f = s.get('files', {}).get(work)
        if not f: return None
        t = t.replace('{f}', f)
    p = os.path.join(t, s['probe']) if s.get('probe') else t
    return t if os.path.exists(p) else None
def src_sha(name, work):
    p = src_path(name, work); s = sources().get(name, {})
    return fsha(os.path.join(p, s['probe']) if s.get('probe') else p) if p else None
def pin_of(name, work): p = sources().get(name, {}).get('pin', {}); return p.get(work, p.get('*'))
def set_pin(name, work, sha):
    S = sources(); S[name].setdefault('pin', {})['*' if '{f}' not in S[name].get('path', '') else work] = sha
    open(os.path.join(SD, 'sources.json'), 'w', encoding='utf8').write(json.dumps(S, ensure_ascii=False, indent=1) + '\n')

# ---------- producers: the programs whose reports are the item lists. Each returns (items [(id, key, what)], checked, expected) ----------
def letters(s): return ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if c.isalpha()).replace('ς', 'σ')
def prod_align_glaux(work, src, out, log):
    """site tokens against the GLAUx tokens of the same work, in order (words lost, added or shifted in the import)"""
    import difflib
    import html   # GLAUx has artificial nodes for elided words (artificial="elliptic") and writes quotation marks as entities: neither is a word of the text
    xml = open(src['glaux'], encoding='utf8').read()
    g = [letters(html.unescape(m.group(1))) for m in re.finditer(r'<word [^>]*?form="([^"]*)"[^>]*>', xml) if 'artificial=' not in m.group(0)]; g = [x for x in g if x]
    (_, d), = load(work); sec = {}
    for page, secs in d['pages']:
        for s in secs:
            for i in range(s[2][0] - 1, s[2][1]): sec[i] = f'{page}.{s[0]}'
    w = [(letters(x[0]), i) for i, x in enumerate(d['W'])]; w = [x for x in w if x[0]]; items = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, [x[0] for x in w], g, autojunk=False).get_opcodes():
        if op == 'equal': continue
        k = sec.get(w[min(i1, len(w) - 1)][1], '?'); ours = ' '.join(d['W'][w[i][1]][0] for i in range(i1, i2)); theirs = ' '.join(g[j1:j2])
        items.append((f'align:{k}:{w[min(i1, len(w) - 1)][1] + 1}:{h(ours + "|" + theirs)[:6]}', f'sec:{k}', f'{op}: site «{ours}» / GLAUx «{theirs}»'))
    open(os.path.join(out, 'align.tsv'), 'w', encoding='utf8').write(''.join('\t'.join(i) + '\n' for i in items))
    return items, len(w), sum(1 for x in d['W'] if letters(x[0]))
def prod_new_lemmas(work, src, out, log):
    mine = {l[0] for _, d in load(work) for l in d['L']}; other = set(); mf = set(data_files(work))
    for f in glob.glob(os.path.join(ROOT, 'data', '*.json')):
        if f in mf or os.path.realpath(f) in {os.path.realpath(x) for x in mf}: continue
        try: d = json.load(open(f, encoding='utf8'))
        except Exception: continue
        if isinstance(d, dict) and 'W' in d and 'L' in d: other |= {l[0] for l in d['L']}
    items = [(f'lemma:{l}', f'lemma:{l}', 'in no other text') for l in sorted(mine - other)]
    open(os.path.join(out, 'new_lemmas.tsv'), 'w', encoding='utf8').write(''.join('\t'.join(i) + '\n' for i in items)); return items, len(mine), len(mine)
def par_mtp(work, out, log):
    it = [(f'mtp:{r[1]}:{r[2]}:{h(r[3] + "|" + r[4])[:6]}', f'sec:{steph(work, r[1])}', f'{r[2]}: ours «{r[4]}»') for r in rows(os.path.join(out, 'mtp', 'diffs.tsv'), '\t')[1:] if r[0] == work and r[2] != 'case']
    c = json.load(open(os.path.join(out, 'mtp', 'summary.json'))).get('_checked', {}).get(work, [0, None]); return it, c[0], c[1]
def par_burnet(work, out, log):
    it = [(f'burnet:{r[1]}:{r[0].replace(" ", "_")}:{h("|".join(r[2:4]))[:6]}', f'sec:{steph(work, r[1])}', f'{r[0]}: site «{r[2]}» / Burnet «{r[3]}»') for r in rows(os.path.join(out, 'burnet.tsv'), '\t')[1:]]
    m = re.search(r'(\d+) site tokens', log); exp = sum(len([t for t in s[1].split() if re.search(r'\w', t)]) for _, d in load(work) for p in d['pages'] for s in p[1])
    return it, int(m.group(1)) if m else 0, exp
def par_signs(work, out, log):
    it = [(f'sign:{r[1]}:{r[2]}:{h(r[3])[:6]}', f'sec:{r[1]}', f'{r[2]}: «{r[3]}» — {r[4]}') for r in rows(os.path.join(ROOT, 'tools', 'critical_signs.tsv')) if r[0] == work]
    m = re.search(rf'CHECKED\t{work}\t(\d+)', log); return it, int(m.group(1)) if m else 0, n_sections(work)
def par_speakers(work, out, log):
    it = [(f'spk:{r[1]}:{r[2]}:{h("|".join(r[3:]))[:6]}', f'tr:{r[1]}:{r[2]}', ' / '.join(r[3:])) for r in (l.split('\t') for l in log.splitlines()) if len(r) >= 5 and r[0] == work]
    m = re.search(r'in (\d+) sections x (\d+) translations', log); (_, d), = load(work)
    return it, int(m.group(1)) * int(m.group(2)) if m else 0, n_sections(work) * len(d.get('tr') or {})
def par_morph(work, out, log):
    (_, d), = load(work); sec = {}
    for page, secs in d['pages']:
        for s in secs:
            for i in range(s[2][0], s[2][1] + 1): sec[i] = f'{page}.{s[0]}'
    it = [(f'morph:{r[0]}:{r[1]}', f'sec:{sec.get(int(r[0]), "?")}', f'{r[4].strip()}: {r[2]} · {r[3]}') for r in rows(os.path.join(out, 'morph.tsv'), '\t')]
    m = re.search(r'tokens (\d+) disagree', log); return it, int(m.group(1)) if m else 0, len(d['W'])
def par_lemming(work, out, log):
    r_ = rows(os.path.join(out, 'lem_flagged.tsv'), '\t'); cov = [r for r in rows(os.path.join(out, 'lem_coverage.tsv'), '\t') if r and r[0] == work]
    it = [(f'lem:{r[1]}:{r[2]}:{r[3]}', f'sec:{r[1]}', f'{r[8]}: {r[4]} · {r[5]}') for r in r_[1:] if r[0] == work]
    (_, d), = load(work); return it, int(cov[0][1]) if cov and cov[0][1].isdigit() else 0, len(d['W'])
def par_generic(work, out, log):
    """for programs that print their result themselves: lines ITEM<TAB>id<TAB>key<TAB>what and one line CHECKED<TAB>n (sections read)"""
    it = [tuple((l.split('\t') + ['', ''])[1:4]) for l in log.splitlines() if l.startswith('ITEM\t')]
    m = re.search(r'^CHECKED\t(\d+)', log, re.M); return it, int(m.group(1)) if m else 0, n_sections(work)
PRODUCERS = {'align_glaux': prod_align_glaux, 'new_lemmas': prod_new_lemmas}
PARSERS = {'mtp_diffs': par_mtp, 'burnet_tsv': par_burnet, 'critical_signs': par_signs, 'speaker_lines': par_speakers, 'morph_tsv': par_morph, 'lemming_flagged': par_lemming, 'generic': par_generic}

def algo(st):
    """hashes of everything that decides the outcome of the stage: programs, built-in functions, the stage's own definition"""
    a = {t: fsha(os.path.join(ROOT, t)) for t in st.get('tools', [])}
    for p in st.get('producers', []):
        if p.get('program'): a[p['program']] = fsha(os.path.join(ROOT, p['program']))
        for k, tab in (('builtin', PRODUCERS), ('parser', PARSERS)):
            if p.get(k): a[f'stages.py:{p[k]}'] = h(inspect.getsource(tab[p[k]]))
    for b in st.get('builtin', []): a[f'stages.py:{b}'] = h(inspect.getsource(BUILTIN[b]))
    a['stage definition'] = jh({k: v for k, v in st.items() if k not in ('title', 'ref')}); return a
def rules(st, work):
    """the lines of the stage's rule files that belong to this text (a fix in another text does not touch this one)"""
    out = {}
    for f in st.get('rules', []):
        ls = [l for l in open(os.path.join(ROOT, f), encoding='utf8')] if os.path.exists(os.path.join(ROOT, f)) else []
        out[f] = h(''.join(l for l in ls if work in re.split(r'[|\t]', l.rstrip('\n'))[:2] or work + '-' in l[:len(work) + 3]))
    return out
def stale_tools(e, st, work):
    now = algo(st); ch = [k for k in set(now) | set(e.get('algo', {})) if now.get(k) != e.get('algo', {}).get(k)]
    if ch: return 'the check itself changed since it was run: ' + ', '.join(sorted(ch))
    rn = rules(st, work); ch = [k for k in rn if rn[k] != e.get('rules', {}).get(k)]
    if ch: return "this text's lines in the rule files changed: " + ', '.join(ch)
    for p in e.get('producers', []):
        for n, s in p.get('sources', {}).items():
            if pin_of(n, work) and pin_of(n, work) != s['sha']: return f'external source {n} was run in another version than the one pinned in sources.json'
    return ''

# ---------- evaluation of a reviewed stage, from the evidence only ----------
def read_items(work, sid): return [dict(zip(('id', 'key', 'fp', 'source', 'what'), r + [''] * 5)) for r in rows(evp(work, sid, 'items'), '\t')]
def ref_ok(ref):
    f, _, key = ref.partition(':'); p = os.path.join(ROOT, f.strip()); key = key.strip()
    return bool(key) and os.path.isfile(p) and os.path.realpath(p).startswith(os.path.realpath(ROOT)) and any(l.startswith(key) for l in open(p, encoding='utf8'))
def evaluate(work, sid, st, fp=None, legacy=False):
    rp = evp(work, sid, 'receipt.json')
    if not os.path.exists(rp): return {'status': 'BLOCKED', 'why': f'no receipt: run "stages.py exec {work} {sid}" (its programs must run; a hand-made list does not count)'}
    rc = json.load(open(rp, encoding='utf8'))
    if rc.get('blocked'): return {'status': 'BLOCKED', 'why': rc['blocked']}
    if rc.get('items_sha') != fsha(evp(work, sid, 'items')): return {'status': 'FAIL', 'why': 'the item list is not the one the programs wrote (edited or missing): run exec again'}
    if rc['mode'] == 'full':
        want = [p['name'] for p in st.get('producers', [])]; got = {p['name']: p for p in rc.get('producers', [])}
        for n in want:
            p = got.get(n)
            if not p: return {'status': 'BLOCKED', 'why': f'program {n} was not run'}
            if p['exit'] != 0: return {'status': 'FAIL', 'why': f'program {n} ended with exit code {p["exit"]}'}
            if not p.get('expected') or p['checked'] != p['expected']: return {'status': 'FAIL', 'why': f'program {n} covered {p["checked"]} of {p.get("expected")} objects: not the whole text'}
    elif not legacy: return {'status': 'BLOCKED', 'why': 'only the changes were reviewed; a managed text needs the full run (exec --full)'}
    fp = fp or fingerprints(work)
    if any(changed(rc['snapshot'], fp).values()): return {'status': 'STALE', 'why': 'the data changed after the programs ran: run exec again (decisions for unchanged passages stay valid)'}
    items = read_items(work, sid); byid = {i['id']: i for i in items}; dec = {}; bad = []; old = 0
    for r in rows(evp(work, sid, 'decisions'), '\t'):
        r += [''] * (5 - len(r)); i = byid.get(r[0])
        if not i: continue                                          # decision about an item that no longer exists: ignored
        if r[4] != i['fp']: old += 1; continue                      # made for an earlier state of the passage: does not count
        if r[0] in dec: bad.append(f'{r[0]}: more than one decision' + ('' if dec[r[0]] == r[1] else f' ({dec[r[0]]} and {r[1]})')); continue
        if r[1] not in ('fixed', 'accepted', 'unresolved'): bad.append(f'{r[0]}: verdict {r[1]!r}'); continue
        if r[1] == 'fixed' and not ref_ok(r[2]): bad.append(f'{r[0]}: "fixed" needs FILE:KEY naming an existing line of a file in the repository, got {r[2]!r}')
        if r[1] == 'accepted' and not r[3].strip(): bad.append(f'{r[0]}: accepted without a reason')
        dec[r[0]] = r[1]
    c = {'found': len(items), 'fixed': 0, 'accepted': 0, 'unresolved': 0}
    for v in dec.values(): c[v] += 1
    todo = [i['id'] for i in items if i['id'] not in dec]; pre = [e for b in st.get('builtin', []) for e in BUILTIN[b](work)[0]]
    res = {'counts': c, 'undecided': len(todo), 'next': todo[:5], 'mode': rc['mode'], 'receipt_sha': fsha(rp), 'items_sha': rc['items_sha'], 'decisions_sha': fsha(evp(work, sid, 'decisions')),
           'checked': {p['name']: p['checked'] for p in rc.get('producers', [])}}
    if bad or pre: res.update(status='FAIL', why='; '.join((bad + pre)[:6]) + (f' … ({len(bad + pre)} in all)' if len(bad + pre) > 6 else ''))
    elif todo: res.update(status='IN_PROGRESS', why=f'{len(todo)} of {len(items)} items not decided' + (f' ({old} earlier decisions no longer apply: the passage changed)' if old else '') + f'; next: {", ".join(todo[:3])}')
    elif c['unresolved']: res.update(status='FAIL', why=f'{c["unresolved"]} unresolved')
    else: res['status'] = 'PASS'
    assert c['found'] == c['fixed'] + c['accepted'] + c['unresolved'] + len(todo)
    return res
def token(work, sid, st, fp=None):
    fp = fp or fingerprints(work); return jh([{c: fp[c] for c in st['depends']}, fsha(evp(work, sid, 'items')), fsha(evp(work, sid, 'decisions'))])
def signed(work, sid, st, fp=None):
    t = token(work, sid, st, fp); return any(x[:2] == [work, sid] and len(x) >= 6 and x[5].strip() == t and x[2].strip() for x in rows(os.path.join(SD, 'human_signoff.tsv')))
def required(reg, prof): return [s for s in reg['stages'] if s not in reg['profiles'][prof].get('na', {})]
def verify(work, sid, reg, j, fp=None, legacy=False):
    """(status, reason): the recorded entry checked again against evidence, data, programs and sources"""
    st = reg['stages'][sid]; e = j['stages'].get(sid); fp = fp or fingerprints(work)
    if not e:
        if st['kind'] == 'reviewed' and os.path.exists(evp(work, sid, 'receipt.json')):      # programs ran, nothing recorded yet: say how far the review is
            r = evaluate(work, sid, st, fp, legacy); return ('IN_PROGRESS' if r['status'] == 'PASS' else r['status']), (r.get('why') or 'every item decided: record the stage')
        return 'PENDING', 'not done'
    if e.get('status') == 'NOT_APPLICABLE':
        prof = works()[work]['profile']
        return ('NOT_APPLICABLE', e.get('reason', '')) if sid in reg['profiles'][prof].get('na_allowed', []) and e.get('reason', '').strip() else ('FAIL', 'not applicable is not allowed for this stage and profile, or has no reason')
    if st['kind'] == 'reviewed':
        r = evaluate(work, sid, st, fp, legacy)
        if r['status'] != 'PASS': return r['status'], r['why']
        if any(r[k] != e.get(k) for k in ('items_sha', 'decisions_sha', 'receipt_sha')): return 'STALE', 'evidence changed after the stage was recorded: record it again'
        if e.get('type') == 'human' and not signed(work, sid, st, fp): return 'FAIL', 'recorded as checked by a person, but there is no sign-off line for this version of the data and decisions'
    else:
        if e.get('status') != 'PASS': return 'FAIL', e.get('why', 'check failed')
        if e.get('log_sha') != fsha(os.path.join(SD, 'evidence', work, sid + '.log')): return 'STALE', 'the log of the automatic check is missing or changed: run it again'
        if any(x != 0 for x in e.get('exits', {}).values()) or not e.get('checked'): return 'FAIL', 'the recorded run did not succeed or checked nothing'
    ch = changed(e.get('snapshot', {}), fp)
    if any(ch.values()) or set(e.get('snapshot', {})) != set(st['depends']): return 'STALE', 'data changed after the check: ' + ', '.join(f'{c} ×{len(v)}' for c, v in ch.items() if v)
    if not legacy:
        s = stale_tools(e, st, work)
        if s: return 'STALE', s
    return 'PASS', ''
def stamp(work, st, extra):
    fp = fingerprints(work)
    return dict(extra, date=datetime.date.today().isoformat(), commit=head(), data={os.path.basename(f): fsha(f) for f in data_files(work)}, algo=algo(st), rules=rules(st, work), snapshot={c: fp[c] for c in st['depends']})

# ---------- commands ----------
def cmd_status(a):
    reg, wk = registry(), works()
    for work in ([a.work] if a.work else [w for w, v in wk.items() if v['state'] == 'managed']):
        if work not in wk: print(f'{work}: not in tools/stages/works.tsv'); continue
        leg = wk[work]['state'] == 'legacy'; j = journal(work); fp = fingerprints(work) if data_files(work) else None; nxt = None
        print(f'{work}  [{wk[work]["profile"]}, {wk[work]["state"]}]' + ('' if fp else '  (no data file yet)'))
        need = None
        if leg and fp:
            b = baseline(work, reg); ch = changed(b, fp, COMPS) if b else {}; need = {c for c, v in ch.items() if v}
            print('  legacy: ' + ('unchanged since the baseline: nothing required' if not need else 'changed since the baseline: ' + ', '.join(f'{c} ×{len(ch[c])}' for c in sorted(need))))
        for sid in reg['stages']:
            st = reg['stages'][sid]
            if sid in reg['profiles'][wk[work]['profile']].get('na', {}): print(f'  {sid} NOT_APPLICABLE  {st["title"]}: {reg["profiles"][wk[work]["profile"]]["na"][sid]}'); continue
            s, why = verify(work, sid, reg, j, fp, leg) if fp else ('PENDING', 'no data')
            req = need is None or bool(need & set(st['depends'])); e = j['stages'].get(sid, {})
            tail = f'  [{e.get("type")}, {e.get("mode", "full")}, {e.get("date")}' + (f', {json.dumps(e["counts"])}' if 'counts' in e else '') + (f', checked {json.dumps(e["checked"])}' if e.get('checked') else '') + ']' if s == 'PASS' else ''
            print(f'  {sid} {s:<14} {st["title"]}' + ('' if req else '  (not required: nothing it covers changed)') + (f' — {why}' if why and (req or s != "PENDING") else '') + tail)
            if req and s not in ('PASS', 'NOT_APPLICABLE') and not nxt: nxt = sid
        print(f'  → next: {nxt} ({reg["stages"][nxt]["kind"]}; reference: {reg["stages"][nxt].get("ref", "")})' if nxt else '  → nothing to do: every required stage is PASS and current')
    return 0
def cmd_run(a):
    reg = registry(); st = reg['stages'][a.stage]
    if st['kind'] != 'auto': sys.exit(f'{a.stage} is a reviewed stage: use exec / decide / record')
    out, ok, exits, checked = [], True, {}, {}
    for b in st.get('builtin', []):
        err, n = BUILTIN[b](a.work); out.append(f'== builtin {b}: {"ok" if not err else "FAIL"} ({n} objects)'); out += err; ok &= not err; checked[b] = n; exits[b] = 1 if err else 0
    for c in st.get('commands', []):
        p = subprocess.run(c.replace('{work}', a.work), shell=True, cwd=ROOT, capture_output=True, text=True)
        out.append(f'== {c}: exit {p.returncode}'); out.append((p.stdout + p.stderr)[-3000:]); ok &= p.returncode == 0; exits[c] = p.returncode; checked[c] = 'whole corpus'
    lp = os.path.join(SD, 'evidence', a.work, a.stage + '.log'); os.makedirs(os.path.dirname(lp), exist_ok=True); open(lp, 'w', encoding='utf8').write('\n'.join(out) + '\n')
    j = journal(a.work); j['stages'][a.stage] = stamp(a.work, st, {'status': 'PASS' if ok else 'FAIL', 'type': 'auto', 'log_sha': fsha(lp), 'evidence': os.path.relpath(lp, ROOT), 'exits': exits, 'checked': checked,
        'why': '' if ok else '; '.join(l for l in out if not l.startswith('=='))[:300]}); save(a.work, j)
    print(f'{a.work} {a.stage}: {"PASS" if ok else "FAIL"}' + ('' if ok else '\n' + '\n'.join(out[:15]))); return 0 if ok else 1
def cmd_exec(a):
    reg = registry(); st = reg['stages'][a.stage]; wk = works()[a.work]
    if st['kind'] != 'reviewed': sys.exit(f'{a.stage} is automatic: use run')
    mode = 'full' if a.full or wk['state'] != 'legacy' else 'delta'
    out = os.path.join(OUT, h(ROOT), a.work, a.stage); os.makedirs(out, exist_ok=True); os.makedirs(os.path.dirname(evp(a.work, a.stage, 'items')), exist_ok=True)
    fp = fingerprints(a.work); items = []; prods = []; rp = evp(a.work, a.stage, 'receipt.json')
    def block(why):
        json.dump({'blocked': why, 'date': datetime.date.today().isoformat()}, open(rp, 'w'), indent=1); print(f'{a.work} {a.stage}: BLOCKED — {why}'); return 1
    if mode == 'full':
        if not st.get('producers'): return block('the stage names no program')
        for p in st['producers']:
            src = {}
            for s in p.get('sources', []):
                path = src_path(s, a.work)
                if not path: return block(f'source {s} is not available for {a.work} (tools/stages/sources.json; set ${sources().get(s, {}).get("env", "?")})')
                sha = src_sha(s, a.work)
                if pin_of(s, a.work) and pin_of(s, a.work) != sha: return block(f'source {s} is not the pinned version ({sha} ≠ {pin_of(s, a.work)}); accept it deliberately with "stages.py pin {s} {a.work}"')
                if not pin_of(s, a.work): set_pin(s, a.work, sha)
                src[s] = path
            if p.get('program') and not os.path.exists(os.path.join(ROOT, p['program'])): return block(f'program {p["program"]} is missing')
            log, code, cmd = '', 0, p.get('builtin', '')
            try:
                if p.get('builtin'): it, n, exp = PRODUCERS[p['builtin']](a.work, src, out, log)
                else:
                    cmd = p['cmd'].replace('{work}', a.work).replace('{out}', out)
                    for m in re.findall(r'\{out:(\w+)\}', cmd): cmd = cmd.replace('{out:%s}' % m, os.path.join(OUT, h(ROOT), a.work, m))
                    for s, path in src.items(): cmd = cmd.replace('{src:%s}' % s, path)
                    r = subprocess.run(cmd, shell=True, cwd=ROOT, capture_output=True, text=True); log, code = r.stdout + r.stderr, r.returncode
                    open(os.path.join(out, p['name'] + '.log'), 'w', encoding='utf8').write(log)
                    it, n, exp = PARSERS[p['parser']](a.work, out, log) if code == 0 else ([], 0, None)
            except Exception as ex: it, n, exp, code, log = [], 0, None, 99, f'{type(ex).__name__}: {ex}'
            rep = os.path.join(out, p.get('report', '').replace('{out}/', '')) if p.get('report') else None
            prods.append({'name': p['name'], 'program': p.get('program', 'tools/stages.py:' + p.get('builtin', '')), 'program_sha': fsha(os.path.join(ROOT, p['program'])) if p.get('program') else h(inspect.getsource(PRODUCERS[p['builtin']])),
                          'cmd': cmd, 'sources': {s: {'sha': src_sha(s, a.work)} for s in src}, 'exit': code, 'report_sha': fsha(rep) if rep else h(log), 'checked': n, 'expected': exp, 'found': len(it), 'error': log[-300:] if code else ''})
            items += [(i, k, item_fp(fp, st, k), p['name'], w) for i, k, w in it]
    else:
        e = journal(a.work)['stages'].get(a.stage); base = e['snapshot'] if e and e.get('status') == 'PASS' else baseline(a.work, reg)
        if base is None: return block('no baseline: the text was not in the repository at the cutoff commit')
        keep = {d[0] for d in rows(evp(a.work, a.stage, 'decisions'), '\t')}
        items = [(i['id'], i['key'], i['fp'], 'change', i['what']) for i in read_items(a.work, a.stage) if i['id'] in keep]          # earlier, decided changes stay on record
        for c, ks in changed(base, fp, st['depends']).items():
            for k in ks:
                key = {'tr': f'tr:{k}', 'lemmas': f'lemma:{k}', 'sections': 'text'}.get(c, f'sec:{k}'); nh = fp[c].get(k, 'gone')
                items.append((f'chg:{c}:{k}:{nh}', key, nh, 'change', f'{c} changed since {"the last check" if e and e.get("status") == "PASS" else "the baseline"}'))
    if mode == 'full':      # a difference that was corrected is no longer reported: it stays on record as fixed, so that found = fixed + accepted + unresolved holds over the whole life of the stage
        got = {i[0] for i in items}; was = {i['id']: i for i in read_items(a.work, a.stage)}
        for r in rows(evp(a.work, a.stage, 'decisions'), '\t'):
            if len(r) >= 5 and r[1] == 'fixed' and r[0] not in got and r[0] in was and ref_ok(r[2]):
                items.append((r[0], was[r[0]]['key'], r[4], 'fixed earlier', 'no longer reported after the correction: ' + was[r[0]]['what'].replace('no longer reported after the correction: ', ''))); got.add(r[0])
    seen = set(); items = [i for i in items if not (i[0] in seen or seen.add(i[0]))]
    open(evp(a.work, a.stage, 'items'), 'w', encoding='utf8').write('#id\tkey\tfp\tsource\twhat\n' + ''.join('\t'.join(map(str, i)) + '\n' for i in items))
    json.dump({'mode': mode, 'date': datetime.date.today().isoformat(), 'commit': head(), 'producers': prods, 'items_sha': fsha(evp(a.work, a.stage, 'items')), 'data': {os.path.basename(f): fsha(f) for f in data_files(a.work)},
               'snapshot': {c: fp[c] for c in st['depends']}}, open(rp, 'w', encoding='utf8'), ensure_ascii=False, indent=1, sort_keys=True)
    r = evaluate(a.work, a.stage, st, fp, wk['state'] == 'legacy')
    print(f'{a.work} {a.stage} [{mode}]: ' + '; '.join(f'{p["name"]} exit {p["exit"]}, checked {p["checked"]}/{p["expected"]}, found {p["found"]}' for p in prods) + (' ' if prods else '') + f'{len(items)} items → {r["status"]}' + (f' — {r["why"]}' if r.get('why') else ''))
    return 0 if r['status'] in ('PASS', 'IN_PROGRESS') else 1
def cmd_decide(a):
    items = read_items(a.work, a.stage); dp = evp(a.work, a.stage, 'decisions'); cur = rows(dp, '\t')
    hit = [i for i in items if (a.id and i['id'] == a.id) or (a.match and fnmatch.fnmatch(i['id'], a.match))]
    if not hit: sys.exit('no such item')
    if a.verdict == 'fixed' and not ref_ok(a.ref): sys.exit(f'refused: --ref must be FILE:KEY naming an existing line (file inside the repository, KEY = the start of the line); got {a.ref!r}')
    if a.verdict == 'accepted' and not a.note.strip(): sys.exit('refused: accepted needs --note with the reason')
    valid = {r[0] for r in cur if len(r) >= 5 and any(i['id'] == r[0] and i['fp'] == r[4] for i in items)}
    dup = [i['id'] for i in hit if i['id'] in valid]
    if dup and not a.replace: sys.exit(f'refused: already decided ({", ".join(dup[:3])}); use --replace to change a decision')
    ids = {i['id'] for i in hit}; cur = [r for r in cur if not (r[0] in ids and (a.replace or r[0] not in valid))]
    cur += [[i['id'], a.verdict, a.ref, a.note.replace('\t', ' '), i['fp']] for i in hit]
    open(dp, 'w', encoding='utf8').write('#id\tverdict\treference (FILE:KEY)\tnote\tfp of the passage when decided\n' + ''.join('\t'.join(r) + '\n' for r in cur)); print(f'{len(hit)} decided'); return 0
def cmd_record(a):
    reg = registry(); st = reg['stages'][a.stage]; leg = works()[a.work]['state'] == 'legacy'
    if st['kind'] != 'reviewed': sys.exit(f'{a.stage} is automatic: its status comes from "run", not from a person or a model')
    r = evaluate(a.work, a.stage, st, None, leg); j = journal(a.work)
    if r['status'] in ('BLOCKED', 'STALE') or 'counts' not in r: print(f'{a.work} {a.stage}: {r["status"]} — {r["why"]}'); return 1
    if a.type == 'human' and not signed(a.work, a.stage, st):
        sys.exit(f'refused: "human" needs the person\'s own line in tools/stages/human_signoff.tsv for exactly this version:\n  {a.work}|{a.stage}|NAME|DATE|SCOPE|{token(a.work, a.stage, st)}\nA check by Claude is recorded as ai; Claude does not write that line.')
    rc = json.load(open(evp(a.work, a.stage, 'receipt.json'), encoding='utf8'))
    j['stages'][a.stage] = stamp(a.work, st, {'status': r['status'], 'type': a.type, 'mode': r['mode'], 'counts': r['counts'], 'undecided': r['undecided'], 'checked': r['checked'], 'producers': rc.get('producers', []),
        'items_sha': r['items_sha'], 'decisions_sha': r['decisions_sha'], 'receipt_sha': r['receipt_sha'], 'why': r.get('why', ''), 'evidence': os.path.relpath(evp(a.work, a.stage, 'decisions'), ROOT)}); save(a.work, j)
    print(f'{a.work} {a.stage}: {r["status"]}  {json.dumps(r["counts"])}' + (f' — {r["why"]}' if r.get('why') else '')); return 0 if r['status'] == 'PASS' else 1
def cmd_token(a): print(f'{a.work}|{a.stage}|NAME|DATE|SCOPE|{token(a.work, a.stage, registry()["stages"][a.stage])}'); return 0
def cmd_pin(a):
    name, work = a.work, a.stage or '*'                                       # argparse: pin SOURCE [WORK]
    sha = src_sha(name, work)
    if not sha: sys.exit('source not available')
    set_pin(name, work, sha); print(f'{name}: pinned {sha}'); return 0
def cmd_na(a):
    reg = registry(); prof = works()[a.work]['profile']
    if a.stage not in reg['profiles'][prof].get('na_allowed', []) or not a.reason.strip(): sys.exit(f'refused: {a.stage} cannot be "not applicable" for profile {prof} (or no reason given)')
    j = journal(a.work); j['stages'][a.stage] = {'status': 'NOT_APPLICABLE', 'reason': a.reason, 'date': datetime.date.today().isoformat(), 'type': 'ai'}; save(a.work, j); return 0
def cmd_gate(a):
    reg, wk = registry(), works(); block = []; nm = nl = 0
    for t in site_texts():
        if not data_files(t): continue                       # announced, not on the site yet
        if t not in wk: block.append(f'{t}: on the site but not registered in tools/stages/works.tsv'); continue
        j = journal(t); fp = fingerprints(t); leg = wk[t]['state'] == 'legacy'
        if leg:
            b = baseline(t, reg)
            if b is None: block.append(f'{t}: listed as legacy but its data was not in the repository at the cutoff commit {reg.get("legacy_cutoff")}'); continue
            need = {c for c, v in changed(b, fp, COMPS).items() if v}
            if not need: continue
            nl += 1
        else: nm += 1
        for sid in required(reg, wk[t]['profile']):
            if leg and not need & set(reg['stages'][sid]['depends']): continue
            s, why = verify(t, sid, reg, j, fp, leg)
            if s not in ('PASS', 'NOT_APPLICABLE'): block.append(f'{t} {sid} ({reg["stages"][sid]["title"]}): {s} — {why}' + (' [legacy text changed since the baseline]' if leg else ''))
    chk = open(os.path.join(ROOT, 'tools', 'check.sh'), encoding='utf8').read() if os.path.exists(os.path.join(ROOT, 'tools', 'check.sh')) else ''
    block += [f'tools/check.sh no longer runs {c}' for c in reg.get('required_checks', []) if c not in chk]
    if block: print('PUBLICATION BLOCKED by the stage gate:'); print('\n'.join('  ' + b for b in block)); return 1
    print(f'stage gate: ok ({nm} managed text{"s" if nm != 1 else ""} fully checked; {nl} changed legacy text{"s" if nl != 1 else ""} with every change reviewed; unchanged legacy texts carry no stage credit)'); return 0

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest='cmd', required=True)
    p = sub.add_parser('status'); p.add_argument('work', nargs='?')
    for n in ('run', 'exec', 'decide', 'record', 'token', 'na', 'pin'):
        p = sub.add_parser(n); p.add_argument('work'); p.add_argument('stage', nargs='?' if n == 'pin' else None)
        if n == 'exec': p.add_argument('--full', action='store_true')
        if n == 'decide':
            p.add_argument('--id'); p.add_argument('--match'); p.add_argument('--verdict', required=True, choices=['fixed', 'accepted', 'unresolved'])
            p.add_argument('--ref', default=''); p.add_argument('--note', default=''); p.add_argument('--replace', action='store_true')
        if n == 'record': p.add_argument('--type', choices=['ai', 'human'], default='ai')
        if n == 'na': p.add_argument('--reason', required=True)
    sub.add_parser('gate')
    a = ap.parse_args(); sys.exit(globals()['cmd_' + a.cmd](a))
