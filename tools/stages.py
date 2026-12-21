#!/usr/bin/env python3
"""Stage journal and publication gate (see .claude/skills/anagnosis-publication/SKILL.md, tools/stages/registry.json).

A work that is 'managed' (tools/stages/works.tsv) can be published only when every stage its profile requires is PASS
and still describes the data being published. Nothing here trusts a status somebody wrote down: the gate re-derives
every status from the evidence files and from fingerprints of the data.

  stages.py status [WORK]            what is done, what is stale, what comes next (use this to resume)
  stages.py run WORK STAGE           automatic stage: run its check, record PASS/FAIL from the exit code
  stages.py items WORK STAGE [--changed]   write the list of items to review (new lemmas; or sections changed since the last PASS)
  stages.py record WORK STAGE [--type ai|human] [--sources "..."]   reviewed stage: evaluate items + decisions, record
  stages.py na WORK STAGE --reason "..."   only where the profile allows it
  stages.py gate                     exit 1 if anything blocks publication (called by tools/publish.sh)
Evidence of a reviewed stage: tools/stages/evidence/WORK/STAGE.items.tsv (id<TAB>…, made by a program) and
STAGE.decisions.tsv (id<TAB>fixed|accepted|unresolved<TAB>reference<TAB>note). found = fixed + accepted + unresolved;
PASS needs unresolved = 0, a reference for every 'fixed' and a note for every 'accepted'."""
import argparse, datetime, glob, hashlib, json, os, re, subprocess, sys

ROOT = os.environ.get('ANAGNOSIS_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SD = os.path.join(ROOT, 'tools', 'stages')
h = lambda s: hashlib.sha256(s.encode('utf8') if isinstance(s, str) else s).hexdigest()[:12]
def fsha(p): return h(open(p, 'rb').read()) if os.path.exists(p) else None
def rows(p, sep='|'):
    if not os.path.exists(p): return []
    return [l.rstrip('\n').split(sep) for l in open(p, encoding='utf8') if l.strip() and not l.startswith('#')]
def registry(): return json.load(open(os.path.join(SD, 'registry.json'), encoding='utf8'))
def works(): return {r[0]: {'profile': r[1], 'state': r[2], 'note': r[3] if len(r) > 3 else ''} for r in rows(os.path.join(SD, 'works.tsv'))}
def site_texts():
    js = open(os.path.join(ROOT, 'js', 'app.js'), encoding='utf8').read()
    return re.findall(r"^\s*\{ id: '([a-z0-9]+)'", js, re.M)
def data_files(work):
    one = os.path.join(ROOT, 'data', work + '.json')
    return [one] if os.path.exists(one) else sorted(glob.glob(os.path.join(ROOT, 'data', work + '-[0-9]*.json')), key=lambda p: int(re.search(r'-(\d+)\.json$', p).group(1)))
def jpath(work): return os.path.join(SD, 'journal', work + '.json')
def journal(work): return json.load(open(jpath(work), encoding='utf8')) if os.path.exists(jpath(work)) else {'work': work, 'stages': {}}
def save(work, j):
    os.makedirs(os.path.dirname(jpath(work)), exist_ok=True)
    json.dump(j, open(jpath(work), 'w', encoding='utf8'), ensure_ascii=False, indent=1, sort_keys=True); open(jpath(work), 'a').write('\n')
def evp(work, stage, kind): return os.path.join(SD, 'evidence', work, f'{stage}.{kind}.tsv')

# ---------- fingerprints: one hash per section and component, so a check goes stale only where its own data changed ----------
def load(work):
    out = []
    for f in data_files(work):
        b = re.search(r'-(\d+)\.json$', f); out.append((b.group(1) + ':' if b else '', json.load(open(f, encoding='utf8'))))
    return out
def fingerprints(work):
    fp = {c: {} for c in ('greek', 'sections', 'tr', 'cards', 'lemmas', 'prov')}
    for pre, d in load(work):
        W, L, P = d['W'], d['L'], d['P']; S, Q = d.get('S', ''), d.get('Q', '')
        order = []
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
def changed(snap, now):
    return {c: sorted(k for k in set(snap.get(c, {})) | set(now.get(c, {})) if snap.get(c, {}).get(k) != now.get(c, {}).get(k)) for c in snap}

# ---------- built-in automatic checks ----------
def chk_sections(work):
    err = []; allow = registry().get('section_order_allowed', {}).get(work, {})
    for pre, d in load(work):
        seen, last, pos = set(), None, 0
        for page, secs in d['pages']:
            if last is not None and page <= last: err.append(f'{pre}page {page} after {last}: order')
            if d.get('scheme') == 'stephanus' and last is not None and page != last + 1: err.append(f'{pre}page {page} after {last}: gap')
            last = page; ls = 0
            for sec in secs:
                key = f'{page}.{sec[0]}'
                if key in seen: err.append(f'{pre}{key}: duplicate section')
                seen.add(key)
                if sec[0] <= ls and f'{pre}{page}' not in allow: err.append(f'{pre}{key}: section order')
                ls = sec[0]
                if not sec[1].strip(): err.append(f'{pre}{key}: empty section')
                if sec[2][0] != pos + 1: err.append(f'{pre}{key}: words {sec[2]} do not continue from {pos} (text not continuous)')
                pos = sec[2][1]
        if pos != len(d['W']): err.append(f'{pre}sections end at word {pos}, text has {len(d["W"])}')
    return err
def chk_glosses(work):
    return [f'{pre}{l[0]}: no {n} meaning' for pre, d in load(work) for l in d['L'] if l[5] for i, n in ((3, 'English'), (4, 'Russian'), (6, 'Georgian')) if len(l) <= i or not str(l[i]).strip()]
def chk_prov(work):
    err = []; human = {r[0] for r in rows(os.path.join(ROOT, 'tools', 'review_human.tsv'))}
    whole = {r[0] for r in rows(os.path.join(ROOT, 'tools', 'review_log.tsv'))}
    for pre, d in load(work):
        n = len(d['W']); S, Q = d.get('S', ''), d.get('Q', ''); name = work + '-' + pre.rstrip(':') if pre else work
        if len(S) != n or len(Q) != n: err.append(f'{pre}S/Q do not cover every word ({len(S)}/{len(Q)}/{n})'); continue
        bad = set(Q) - set('miahd-')
        if bad: err.append(f'{pre}unknown review status {sorted(bad)}')
        if 'h' in Q and not ({work, name} & human): err.append(f'{pre}{Q.count("h")} cards marked "checked by a person" but tools/review_human.tsv has no line for this text')
        if Q and Q.count('i') > 0.9 * n and not ({work, name} & whole): err.append(f'{pre}whole text marked AI-reviewed without a line in tools/review_log.tsv')
    return err
BUILTIN = {'sections': chk_sections, 'glosses': chk_glosses, 'provenance': chk_prov}

# ---------- evaluation ----------
def evaluate(work, sid, st):
    """status of a reviewed stage from its evidence only"""
    ip, dp = evp(work, sid, 'items'), evp(work, sid, 'decisions')
    if not os.path.exists(ip): return {'status': 'BLOCKED', 'why': f'no items file {os.path.relpath(ip, ROOT)} (the list must come from a program: {st.get("items_from", "?")})'}
    items = [r[0] for r in rows(ip, '\t')]
    if len(set(items)) != len(items): return {'status': 'FAIL', 'why': 'duplicate ids in the items file'}
    dec = {}; bad = []
    for r in rows(dp, '\t'):
        r += [''] * (4 - len(r))
        if r[0] not in items: bad.append(f'{r[0]}: decision for an item that is not in the list'); continue
        if r[1] not in ('fixed', 'accepted', 'unresolved'): bad.append(f'{r[0]}: verdict {r[1]!r}'); continue
        if r[1] == 'fixed' and not r[2].strip(): bad.append(f'{r[0]}: fixed without a reference to the correction')
        if r[1] == 'accepted' and not r[3].strip(): bad.append(f'{r[0]}: accepted without a reason')
        dec[r[0]] = r[1]
    c = {'found': len(items), 'fixed': 0, 'accepted': 0, 'unresolved': 0}
    for v in dec.values(): c[v] += 1
    todo = [i for i in items if i not in dec]
    pre = [e for b in st.get('builtin', []) for e in BUILTIN[b](work)]
    res = {'counts': c, 'undecided': len(todo), 'next': todo[:5], 'items_sha': fsha(ip), 'decisions_sha': fsha(dp)}
    if bad or pre: res.update(status='FAIL', why='; '.join((bad + pre)[:6]) + (f' … ({len(bad + pre)} in all)' if len(bad + pre) > 6 else ''))
    elif todo: res.update(status='IN_PROGRESS', why=f'{len(todo)} of {len(items)} items not decided; next: {", ".join(todo[:3])}')
    elif c['unresolved']: res.update(status='FAIL', why=f'{c["unresolved"]} unresolved')
    else: res['status'] = 'PASS'
    assert c['found'] == c['fixed'] + c['accepted'] + c['unresolved'] + len(todo)
    return res
def tool_versions(st): return {t: fsha(os.path.join(ROOT, t)) for t in st.get('tools', [])}
def head():
    try: return subprocess.run(['git', '-C', ROOT, 'rev-parse', '--short', 'HEAD'], capture_output=True, text=True).stdout.strip() or None
    except Exception: return None
def stamp(work, st, extra):
    fp = fingerprints(work)
    return dict(extra, date=datetime.date.today().isoformat(), commit=head(), data={os.path.basename(f): fsha(f) for f in data_files(work)},
                tools=tool_versions(st), snapshot={c: fp[c] for c in st['depends']})
def required(reg, prof): return [s for s in reg['stages'] if s not in reg['profiles'][prof].get('na', {})]
def verify(work, sid, reg, j, fp=None):
    """(status, reason): the recorded entry checked again against evidence and data"""
    st = reg['stages'][sid]; e = j['stages'].get(sid)
    if not e: return 'PENDING', 'not done'
    if e.get('status') == 'NOT_APPLICABLE':
        prof = works()[work]['profile']
        return ('NOT_APPLICABLE', e.get('reason', '')) if sid in reg['profiles'][prof].get('na_allowed', []) and e.get('reason', '').strip() else ('FAIL', 'not applicable is not allowed for this stage and profile, or has no reason')
    if st['kind'] == 'reviewed':
        r = evaluate(work, sid, st)
        if r['status'] != 'PASS': return r['status'], r['why']
        if (r['items_sha'], r['decisions_sha']) != (e.get('items_sha'), e.get('decisions_sha')): return 'STALE', 'evidence files changed after the stage was recorded: record it again'
        if e.get('type') == 'human' and not any(x[:2] == [work, sid] for x in rows(os.path.join(SD, 'human_signoff.tsv'))): return 'FAIL', 'recorded as checked by a person without a sign-off line'
    elif e.get('status') != 'PASS': return 'FAIL', e.get('why', 'check failed')
    elif e.get('log_sha') != fsha(os.path.join(SD, 'evidence', work, sid + '.log')): return 'STALE', 'the log of the automatic check is missing or changed: run it again'
    ch = changed(e.get('snapshot', {}), fp or fingerprints(work)); n = sum(map(len, ch.values()))
    if n: return 'STALE', 'data changed after the check: ' + ', '.join(f'{c} ×{len(v)}' for c, v in ch.items() if v)
    return 'PASS', ''

# ---------- commands ----------
def cmd_status(a):
    reg, wk = registry(), works(); rc = 0
    for work in ([a.work] if a.work else [w for w, v in wk.items() if v['state'] == 'managed']):
        if work not in wk: print(f'{work}: not in tools/stages/works.tsv'); continue
        j = journal(work); fp = fingerprints(work) if data_files(work) else None; nxt = None
        print(f'{work}  [{wk[work]["profile"]}, {wk[work]["state"]}]' + ('' if fp else '  (no data file yet)'))
        for sid in reg['stages']:
            if sid in reg['profiles'][wk[work]['profile']].get('na', {}): print(f'  {sid} NOT_APPLICABLE  {reg["stages"][sid]["title"]}: {reg["profiles"][wk[work]["profile"]]["na"][sid]}'); continue
            s, why = verify(work, sid, reg, j, fp) if fp else ('PENDING', 'no data')
            e = j['stages'].get(sid, {})
            print(f'  {sid} {s:<14} {reg["stages"][sid]["title"]}' + (f' — {why}' if why else '') + (f'  [{e.get("type")}, {e.get("date")}, {json.dumps(e["counts"])}]' if s == 'PASS' and 'counts' in e else f'  [{e.get("type")}, {e.get("date")}]' if s == 'PASS' else ''))
            if s not in ('PASS', 'NOT_APPLICABLE') and not nxt: nxt = sid
        print(f'  → next: {nxt} ({reg["stages"][nxt]["kind"]}; reference: {reg["stages"][nxt].get("ref", "")})' if nxt else '  → every stage is PASS and current')
    return rc
def cmd_run(a):
    reg = registry(); st = reg['stages'][a.stage]
    if st['kind'] != 'auto': sys.exit(f'{a.stage} is a reviewed stage: use "record"')
    out, ok = [], True
    for b in st.get('builtin', []):
        err = BUILTIN[b](a.work); out.append(f'== builtin {b}: {"ok" if not err else "FAIL"}'); out += err; ok &= not err
    for c in st.get('commands', []):
        p = subprocess.run(c.replace('{work}', a.work), shell=True, cwd=ROOT, capture_output=True, text=True)
        out.append(f'== {c}: exit {p.returncode}'); out.append((p.stdout + p.stderr)[-3000:]); ok &= p.returncode == 0
    lp = os.path.join(SD, 'evidence', a.work, a.stage + '.log'); os.makedirs(os.path.dirname(lp), exist_ok=True)
    open(lp, 'w', encoding='utf8').write('\n'.join(out) + '\n')
    j = journal(a.work); j['stages'][a.stage] = stamp(a.work, st, {'status': 'PASS' if ok else 'FAIL', 'type': 'auto', 'log_sha': fsha(lp), 'evidence': os.path.relpath(lp, ROOT),
        'why': '' if ok else '; '.join(l for l in out if not l.startswith('=='))[:300]}); save(a.work, j)
    print(f'{a.work} {a.stage}: {"PASS" if ok else "FAIL"}' + ('' if ok else '\n' + '\n'.join(out[:15]))); return 0 if ok else 1
def cmd_items(a):
    reg = registry(); st = reg['stages'][a.stage]; ip = evp(a.work, a.stage, 'items'); os.makedirs(os.path.dirname(ip), exist_ok=True)
    have = {r[0] for r in rows(ip, '\t')}; new = []
    if a.changed:
        e = journal(a.work)['stages'].get(a.stage) or sys.exit('no earlier record of this stage: nothing to compare with')
        new = [(f'chg:{e["date"]}:{c}:{k}', 'changed since the last check') for c, ks in changed(e['snapshot'], fingerprints(a.work)).items() for k in ks]
    elif st.get('items_from') == 'builtin:new_lemmas':
        mine = {l[0] for _, d in load(a.work) for l in d['L']}; other = set()
        for f in glob.glob(os.path.join(ROOT, 'data', '*.json')):
            if f in data_files(a.work): continue
            try: d = json.load(open(f, encoding='utf8'))
            except Exception: continue
            if isinstance(d, dict) and 'W' in d and 'L' in d: other |= {l[0] for l in d['L']}
        new = [('lemma:' + l, 'not in any other text') for l in sorted(mine - other)]
    else: sys.exit(f'the items of {a.stage} come from: {st.get("items_from")}. Save that list as {os.path.relpath(ip, ROOT)} (first column = id).')
    add = [x for x in new if x[0] not in have]
    with open(ip, 'a', encoding='utf8') as f:
        if not have and not os.path.getsize(ip): f.write('#id\twhat\n')
        f.writelines(f'{i}\t{w}\n' for i, w in add)
    print(f'{len(add)} items added to {os.path.relpath(ip, ROOT)} ({len(have) + len(add)} in all)'); return 0
def cmd_record(a):
    reg = registry(); st = reg['stages'][a.stage]
    if st['kind'] != 'reviewed': sys.exit(f'{a.stage} is automatic: its status comes from "run", not from a person or a model')
    if a.type == 'human' and not any(x[:2] == [a.work, a.stage] for x in rows(os.path.join(SD, 'human_signoff.tsv'))):
        sys.exit('refused: "human" needs a line WORK|STAGE|name|date in tools/stages/human_signoff.tsv written by that person. A check by Claude is recorded as ai.')
    r = evaluate(a.work, a.stage, st); j = journal(a.work)
    if r['status'] == 'BLOCKED': print(f'{a.work} {a.stage}: BLOCKED — {r["why"]}'); return 1
    j['stages'][a.stage] = stamp(a.work, st, {'status': r['status'], 'type': a.type, 'sources': a.sources or st.get('sources', ''), 'counts': r['counts'], 'undecided': r['undecided'],
        'items_sha': r['items_sha'], 'decisions_sha': r['decisions_sha'], 'why': r.get('why', ''), 'evidence': os.path.relpath(evp(a.work, a.stage, 'decisions'), ROOT)}); save(a.work, j)
    print(f'{a.work} {a.stage}: {r["status"]}  {json.dumps(r["counts"])}' + (f' — {r["why"]}' if r.get('why') else '')); return 0 if r['status'] == 'PASS' else 1
def cmd_na(a):
    reg = registry(); prof = works()[a.work]['profile']
    if a.stage not in reg['profiles'][prof].get('na_allowed', []) or not a.reason.strip(): sys.exit(f'refused: {a.stage} cannot be "not applicable" for profile {prof} (or no reason given)')
    j = journal(a.work); j['stages'][a.stage] = {'status': 'NOT_APPLICABLE', 'reason': a.reason, 'date': datetime.date.today().isoformat(), 'type': 'ai'}; save(a.work, j); return 0
def cmd_gate(a):
    reg, wk = registry(), works(); block = []
    for t in site_texts():
        if not data_files(t): continue                       # announced, not on the site yet
        if t not in wk: block.append(f'{t}: on the site but not registered in tools/stages/works.tsv'); continue
        if wk[t]['state'] == 'legacy':
            c = reg.get('legacy_cutoff')
            if c and head() and subprocess.run(['git', '-C', ROOT, 'cat-file', '-e', f'{c}:{os.path.relpath(data_files(t)[0], ROOT)}'], capture_output=True).returncode != 0:
                block.append(f'{t}: listed as legacy but its data was not in the repository at the cutoff commit {c}')
            continue
        j = journal(t); fp = fingerprints(t)
        for sid in required(reg, wk[t]['profile']):
            s, why = verify(t, sid, reg, j, fp)
            if s not in ('PASS', 'NOT_APPLICABLE'): block.append(f'{t} {sid} ({reg["stages"][sid]["title"]}): {s} — {why}')
    chk = open(os.path.join(ROOT, 'tools', 'check.sh'), encoding='utf8').read() if os.path.exists(os.path.join(ROOT, 'tools', 'check.sh')) else ''
    block += [f'tools/check.sh no longer runs {c}' for c in reg.get('required_checks', []) if c not in chk]
    if block: print('PUBLICATION BLOCKED by the stage gate:'); print('\n'.join('  ' + b for b in block)); return 1
    n = sum(1 for t in site_texts() if wk.get(t, {}).get('state') == 'managed' and data_files(t))
    print(f'stage gate: ok ({n} managed text{"s" if n != 1 else ""} fully checked; legacy texts carry no stage credit)'); return 0

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest='cmd', required=True)
    p = sub.add_parser('status'); p.add_argument('work', nargs='?')
    for n in ('run', 'record', 'na', 'items'):
        p = sub.add_parser(n); p.add_argument('work'); p.add_argument('stage')
        if n == 'record': p.add_argument('--type', choices=['ai', 'human'], default='ai'); p.add_argument('--sources', default='')
        if n == 'na': p.add_argument('--reason', required=True)
        if n == 'items': p.add_argument('--changed', action='store_true')
    sub.add_parser('gate')
    a = ap.parse_args(); sys.exit(globals()['cmd_' + a.cmd](a))
