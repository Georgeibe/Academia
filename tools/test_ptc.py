#!/usr/bin/env python3
"""Participle tests (run by tools/check.sh).

1. Morphology: js/ptc.js against the independent reference paradigms (tools/ptc_reference.json, written by hand from
   Smyth §§300–310, Goodwin, CGCG, Янзина, Штеле; not from the generator): every cell of 48 participles.
2. The control sequences of the specification (λύουσα → λυούσης → λυουσῶν …).
3. Dictionary base: every participle in data/verbs declines; its stored nominatives are reproduced or are variants;
   masks and notes are well formed; no mixed alphabets.
4. Corpus: data/verbs and data/ptco are up to date (tools/verbs/ptc_att.py --check, tools/ptc_occ.py --check, when the
   GLAUx attestation is present), and the site's participle tokens are covered by their paradigms (≥ 99 %).
Exit 1 on failure.
"""
import json, os, subprocess, sys, glob, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'verbs'))
import ptc_att as PA

fails = []
def node(jobs):
    r = subprocess.run(['node', os.path.join(ROOT, 'tools/ptc_node.js')], input=json.dumps(jobs, ensure_ascii=False), capture_output=True, text=True, check=True)
    return json.loads(r.stdout)
show = lambda w: w + '(ν)' if w.endswith('σι') else w

# 1. reference
REF = json.load(open(os.path.join(ROOT, 'tools/ptc_reference.json'), encoding='utf8'))
GIVEN = {'ἑστώς': ['ἑστώς', 'ἑστῶσα', 'ἑστός'], 'τιμῶν': ['τιμῶν', 'τιμῶσα', ''], 'ποιῶν': ['ποιῶν', 'ποιοῦσα', ''], 'δηλῶν': ['δηλῶν', 'δηλοῦσα', ''],
         'λύων': ['λύων', 'λύουσα', 'λῦον'], 'λύσας': ['λύσας', 'λύσασα', 'λῦσαν'], 'λύσων': ['λύσων', 'λύσουσα', 'λῦσον']}
names = list(REF)
res = node([(GIVEN.get(k) or [k, '', '']) + ['', '', []] for k in names])
cells = 0
for k, R in zip(names, res):
    if not R: fails.append(f'reference {k}: no paradigm'); continue
    for g in 'mfn':
        for nm in ('sg', 'pl', 'du'):
            for i, x in enumerate(REF[k][g][nm]):
                cells += 1; y = show(R[g][nm][i])
                if y not in re.split(r'\s*/\s*|,\s*| or ', x) and y != x:
                    fails.append(f'reference {k} {g}.{nm}.{i}: {y} ≠ {x}')
print(f'reference: {len(names)} participles, {cells} cells')

# 2. control sequences
CTRL = [('λύων', 'f', [('sg', 0, 'λύουσα'), ('sg', 1, 'λυούσης'), ('pl', 1, 'λυουσῶν')]),
        ('λύων', 'm', [('sg', 0, 'λύων'), ('sg', 1, 'λύοντος'), ('pl', 2, 'λύουσι')]),
        ('λαβών', 'm', [('sg', 0, 'λαβών'), ('sg', 1, 'λαβόντος'), ('pl', 2, 'λαβοῦσι')]),
        ('λυθείς', 'm', [('sg', 0, 'λυθείς'), ('sg', 1, 'λυθέντος'), ('pl', 2, 'λυθεῖσι')]),
        ('λελυκώς', 'm', [('sg', 0, 'λελυκώς'), ('sg', 1, 'λελυκότος'), ('pl', 2, 'λελυκόσι')]),
        ('λελυκώς', 'f', [('sg', 0, 'λελυκυῖα'), ('sg', 1, 'λελυκυίας')]),
        ('ὤν', 'm', [('sg', 0, 'ὤν'), ('sg', 1, 'ὄντος'), ('pl', 2, 'οὖσι')]),
        ('ὤν', 'f', [('sg', 0, 'οὖσα'), ('sg', 1, 'οὔσης'), ('pl', 1, 'οὐσῶν')]),
        ('εἰδώς', 'm', [('sg', 0, 'εἰδώς'), ('sg', 1, 'εἰδότος'), ('pl', 2, 'εἰδόσι')])]
res = node([[m, '', '', '', '', []] for m, _, _ in CTRL])
for (m, g, seq), R in zip(CTRL, res):
    for nm, i, want in seq:
        if not R or R[g][nm][i] != want: fails.append(f'control {m}: {g}.{nm}.{i} {R and R[g][nm][i]} ≠ {want}')
print(f'control sequences: {sum(len(s) for _, _, s in CTRL)} forms')

# 3. dictionary base
D = {}
for p in glob.glob(os.path.join(ROOT, 'data/verbs/*.json')): D.update(json.load(open(p, encoding='utf8')))
NOTES = {'', 'tr', 'intr', 'byf', 'supp', 'p2', 'unc', 'auto', 'imp', 'eimi'}
jobs, where = [], []
for lem, V in D.items():
    for k, val in V.items():
        if len(k) != 3 or k[1] != 'p': continue
        hints = [x for kk, s in V.items() if kk[0] == k[0] and len(kk) == 3 for y in re.split('[|,]', s) for x in y.split('/') if x]
        ms, fs, ns = [x.split('/') for x in (val.split(',') + ['', ''])[:3]]
        if not any(ms) and ns[0]: ms = [re.sub('ός$', 'ώς', re.sub('ον$', 'ων', re.sub('όν$', 'ών', ns[0])))]
        masks = V.get(k + '~', '').split('/')
        if len(masks) != len([m for m in ms if m]): fails.append(f'{lem} {k}: {len(masks)} masks for {len(ms)} variants')
        if any(not re.fullmatch('[0-9a-f]+', x) or int(x, 16) >= 1 << 36 for x in masks): fails.append(f'{lem} {k}~: bad mask {masks}')
        for n in V.get(k + '!', '').split('/'):
            if n not in NOTES: fails.append(f'{lem} {k}!: unknown note {n}')
        for i, m in enumerate(ms):
            if m: jobs.append([m, fs[i] if i < len(fs) else '', ns[i] if i < len(ns) else '', lem, k, hints]); where.append((lem, k, m))
res = node(jobs)
warn = 0
for (lem, k, m), R in zip(where, res):
    if R is None: fails.append(f'{lem} {k}: {m} has no paradigm'); continue
    warn += bool(R['warn'])
print(f'dictionary base: {len(D)} verbs, {len(jobs)} participle paradigms; stored nominatives differing from the generated: {warn}')
if warn > 10: fails.append(f"{warn} stored nominatives differ from the generated ones (more than the known old variants)")

# 4. corpus
if not os.path.exists(PA.ATT):
    print('SKIPPED: corpus attestation check — no', PA.ATT, '(rebuild: python3 tools/verbs/attest.py GLAUX_XML_DIR)')
else:
    print('corpus attestation from', os.path.relpath(PA.ATT, ROOT) if PA.ATT.startswith(ROOT) else PA.ATT)
    if subprocess.run([sys.executable, os.path.join(ROOT, 'tools/verbs/ptc_att.py'), '--check'], capture_output=True).returncode:
        fails.append('data/verbs is not up to date: run tools/verbs/ptc_att.py')
r = subprocess.run([sys.executable, os.path.join(ROOT, 'tools/ptc_occ.py'), '--check'], capture_output=True, text=True)
if r.returncode: fails.append('data/ptco is not up to date: run tools/ptc_occ.py')
m = re.search(r'coverage ([\d.]+)%', r.stdout)
print('site participles:', r.stdout.strip().split('\n')[-1][-60:])
if not m or float(m.group(1)) < 99: fails.append(f'site coverage below 99 %: {m and m.group(1)}')

for f in fails[:40]: print('FAIL', f)
print('participles:', 'FAIL ' + str(len(fails)) if fails else 'all passed')
sys.exit(1 if fails else 0)
