"""Tests of the stage journal and the publication gate (tools/stages.py) on a made-up text in a temporary folder.
The site data are not touched. usage: python3 tools/test_stages.py"""
import json, os, shutil, subprocess, sys, tempfile
here = os.path.dirname(os.path.abspath(__file__)); fails = []; T = tempfile.mkdtemp(prefix='stages_')
def w(rel, s):
    p = os.path.join(T, rel); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf8').write(s)
def run(*a):
    p = subprocess.run([sys.executable, os.path.join(here, 'stages.py'), *a], env=dict(os.environ, ANAGNOSIS_ROOT=T), capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr
N = [0]
def ok(name, cond, out=''):
    N[0] += 1
    if not cond: fails.append(f'{name}: {out.strip()[-300:]}')
def data(**ch):
    d = {'id': 'demo', 'scheme': 'stephanus', 'W': [['τί', 0, 0], ['ἐστι', 1, 1], ['νόμος', 2, 2], ['καλός', 3, 3]],
         'L': [['τίς', 'τίς, τί', 'pronoun', 'who? what?', 'кто? что?', 1, 'ვინ? რა?'], ['εἰμί', 'εἰμί', 'verb', 'be', 'быть', 1, 'ყოფნა'],
               ['νόμος', 'νόμος, ου, ὁ', 'noun', 'law', 'закон', 1, 'კანონი'], ['καλός', 'καλός, ή, όν', 'adjective', 'beautiful', 'прекрасный', 1, 'ლამაზი']],
         'P': [['interrogative pronoun: nominative singular neuter'], ['verb: present active indicative, 3rd person singular'], ['noun: nominative singular masculine'], ['adjective: nominative singular masculine']],
         'pages': [[17, [[1, 'τί ἐστι νόμος;', [1, 3]]]], [18, [[1, 'καλός.', [4, 4]]]]], 'tr': {'en': {'17a': 'What is law?', '18a': 'Fine.'}}, 'S': 'xxxx', 'Q': 'aaia'}
    d.update(ch); w('data/demo.json', json.dumps(d, ensure_ascii=False))
REG = {'required_checks': ['tools/test_data.py'], 'stages': {
    'A02': {'title': 'text', 'kind': 'reviewed', 'depends': ['greek'], 'items_from': 'compare tool'},
    'A04': {'title': 'sections', 'kind': 'auto', 'depends': ['sections', 'greek'], 'builtin': ['sections']},
    'A05': {'title': 'translations', 'kind': 'reviewed', 'depends': ['tr'], 'items_from': 'speaker tool'},
    'A07': {'title': 'error classes', 'kind': 'auto', 'depends': ['cards'], 'commands': ['test -f tools/ok.flag']},
    'A08': {'title': 'lemmas', 'kind': 'reviewed', 'depends': ['lemmas'], 'builtin': ['glosses'], 'items_from': 'builtin:new_lemmas'},
    'A09': {'title': 'provenance', 'kind': 'auto', 'depends': ['prov', 'cards'], 'builtin': ['provenance']}},
    'profiles': {'plato': {}, 'study': {'na': {'A05': 'no translation'}, 'na_allowed': ['A02']}}}
def ev(stage, items, dec=None):
    w(f'tools/stages/evidence/demo/{stage}.items.tsv', '#id\twhat\n' + ''.join(f'{i}\tx\n' for i in items))
    if dec is not None: w(f'tools/stages/evidence/demo/{stage}.decisions.tsv', ''.join('\t'.join(r) + '\n' for r in dec))
def all_pass():
    data(); w('tools/ok.flag', '')
    ev('A02', ['d1', 'd2'], [['d1', 'fixed', 'text_corrections.tsv: demo|17.1', ''], ['d2', 'accepted', '', 'Burnet prints it so (p. 17)']])
    ev('A05', [], []); run('items', 'demo', 'A08')
    w('tools/stages/evidence/demo/A08.decisions.tsv', ''.join(f'lemma:{l}\taccepted\t\tchecked in LSJ\n' for l in ('τίς', 'εἰμί', 'νόμος', 'καλός')))
    return [run(c, 'demo', s) for c, s in (('record', 'A02'), ('run', 'A04'), ('record', 'A05'), ('run', 'A07'), ('record', 'A08'), ('run', 'A09'))]
try:
    w('js/app.js', "const TEXTS = [\n  { id: 'demo', file: 'data/demo.json' },\n];\n"); w('tools/check.sh', 'python3 tools/test_data.py\n')
    w('tools/stages/registry.json', json.dumps(REG)); w('tools/stages/works.tsv', 'demo|plato|managed|\n'); w('tools/stages/human_signoff.tsv', '')
    data()
    rc, out = run('gate'); ok('1 comparison with Burnet skipped → blocked', rc == 1 and 'demo A02' in out and 'PENDING' in out, out)
    res = all_pass(); ok('0 a fully checked text passes', all(r[0] == 0 for r in res), str(res)); rc, out = run('gate'); ok('0 gate passes', rc == 0, out)
    j = json.load(open(os.path.join(T, 'tools/stages/journal/demo.json'))); c = j['stages']['A02']['counts']
    ok('0 found = fixed + accepted + unresolved', c == {'found': 2, 'fixed': 1, 'accepted': 1, 'unresolved': 0}, str(c))
    # 2 an unresolved difference
    ev('A02', ['d1', 'd2'], [['d1', 'fixed', 'ref', ''], ['d2', 'unresolved', '', 'scan unreadable']]); rc, out = run('record', 'demo', 'A02')
    ok('2 unresolved difference → FAIL', rc == 1 and 'FAIL' in out, out); ok('2 gate blocked', run('gate')[0] == 1)
    ev('A02', ['d1', 'd2'], [['d1', 'fixed', '', '']]); rc, out = run('record', 'demo', 'A02'); ok('2b "fixed" without a reference refused', rc == 1 and 'without a reference' in out, out)
    # 3 wrong lemma: the flagged card has no decision; then the corrected card makes the earlier checks stale
    all_pass(); ev('A02', ['d1', 'd2', 'lemma:νόμος≠νομός'], [['d1', 'fixed', 'r', ''], ['d2', 'accepted', '', 'ok']]); rc, out = run('record', 'demo', 'A02')
    ok('3 flagged lemma without a decision → not PASS', rc == 1 and 'IN_PROGRESS' in out, out)
    all_pass(); d = json.load(open(os.path.join(T, 'data/demo.json'))); d['L'][2][0] = 'νομός'; data(L=d['L']); rc, out = run('gate')
    ok('3b lemma changed after the check → A07/A08/A09 stale', rc == 1 and 'A07' in out and 'A08' in out and 'STALE' in out, out)
    # 4 a meaning missing in one language
    d = json.load(open(os.path.join(T, 'data/demo.json'))); d['L'][3][6] = ''; data(L=d['L']); rc, out = run('record', 'demo', 'A08')
    ok('4 no Georgian meaning → FAIL', rc == 1 and 'no Georgian meaning' in out, out)
    # 5 a historical translation changed without a record
    all_pass(); data(tr={'en': {'17a': 'What is the law?', '18a': 'Fine.'}}); rc, out = run('gate'); ok('5 translation changed → blocked', rc == 1 and 'A05' in out and 'tr ×1' in out, out)
    # 6 pagination
    all_pass(); data(pages=[[17, [[1, 'τί ἐστι νόμος;', [1, 3]]]], [19, [[1, 'καλός.', [4, 4]]]]]); rc, out = run('run', 'demo', 'A04'); ok('6 missing Stephanus page → FAIL', rc == 1 and 'gap' in out, out)
    data(pages=[[17, [[1, 'τί ἐστι νόμος;', [1, 3]], [1, 'καλός.', [4, 4]]]]]); rc, out = run('run', 'demo', 'A04'); ok('6b duplicate section → FAIL', rc == 1 and 'duplicate' in out, out)
    data(pages=[[17, [[1, 'τί ἐστι;', [1, 2]]]], [18, [[1, 'καλός.', [4, 4]]]]]); rc, out = run('run', 'demo', 'A04'); ok('6c lost word → FAIL', rc == 1 and 'not continuous' in out, out)
    # 7 "checked by a person"
    all_pass(); rc, out = run('record', 'demo', 'A02', '--type', 'human'); ok('7 human without sign-off refused', rc != 0 and 'refused' in out, out)
    data(Q='ahia'); rc, out = run('run', 'demo', 'A09'); ok('7b card marked human without review_human.tsv → FAIL', rc == 1 and 'checked by a person' in out, out)
    all_pass(); p = os.path.join(T, 'tools/stages/journal/demo.json'); j = json.load(open(p)); j['stages']['A02']['type'] = 'human'; json.dump(j, open(p, 'w')); rc, out = run('gate')
    ok('7c journal edited by hand to "human" → blocked', rc == 1 and 'sign-off' in out, out)
    # 8 the text changed after the check
    all_pass(); data(pages=[[17, [[1, 'τί ἔστι νόμος;', [1, 3]]]], [18, [[1, 'καλός.', [4, 4]]]]]); rc, out = run('gate'); ok('8 Greek changed after the check → blocked', rc == 1 and 'A02' in out and 'greek' in out, out)
    rc, out = run('items', 'demo', 'A02', '--changed'); rc2, out2 = run('record', 'demo', 'A02'); ok('8b only the changed section is listed for review', '1 items added' in out and 'IN_PROGRESS' in out2, out + out2)
    # 9 a journal file is missing
    all_pass(); os.remove(os.path.join(T, 'tools/stages/evidence/demo/A02.decisions.tsv')); rc, out = run('gate'); ok('9 decisions file deleted → blocked', rc == 1 and 'A02' in out, out)
    all_pass(); os.remove(os.path.join(T, 'tools/stages/evidence/demo/A02.items.tsv')); rc, out = run('gate'); ok('9b items file deleted → BLOCKED', rc == 1 and 'BLOCKED' in out, out)
    all_pass(); p = os.path.join(T, 'tools/stages/journal/demo.json'); j = json.load(open(p)); del j['stages']['A07']; j['stages']['A09']['status'] = 'PASS'; json.dump(j, open(p, 'w')); ok('9c stage removed from the journal → blocked', run('gate')[0] == 1)
    # 10 an automatic test fails; a status cannot be written by hand
    all_pass(); os.remove(os.path.join(T, 'tools/ok.flag')); rc, out = run('run', 'demo', 'A07'); ok('10 failing automatic check → FAIL', rc == 1 and 'FAIL' in out, out); ok('10 gate blocked', run('gate')[0] == 1)
    rc, out = run('record', 'demo', 'A07'); ok('10b automatic stage cannot be recorded by hand', rc != 0 and 'automatic' in out, out)
    p = os.path.join(T, 'tools/stages/journal/demo.json'); j = json.load(open(p)); j['stages']['A07']['status'] = 'PASS'; json.dump(j, open(p, 'w')); os.remove(os.path.join(T, 'tools/stages/evidence/demo/A07.log'))
    rc, out = run('gate'); ok('10c PASS written by hand, no log → blocked', rc == 1 and 'A07' in out, out)
    all_pass(); w('tools/check.sh', '# tests removed\n'); rc, out = run('gate'); ok('10d a test removed from check.sh → blocked', rc == 1 and 'no longer runs' in out, out); w('tools/check.sh', 'python3 tools/test_data.py\n')
    # 11 interrupted and resumed
    all_pass(); ev('A02', ['d1', 'd2', 'd3'], [['d1', 'fixed', 'r', '']]); rc, out = run('record', 'demo', 'A02'); rc2, out2 = run('status', 'demo')
    ok('11 interrupted: IN_PROGRESS with the next item', 'IN_PROGRESS' in out and 'next: d2' in out2 and '→ next: A02' in out2, out + out2)
    ev('A02', ['d1', 'd2', 'd3'], [['d1', 'fixed', 'r', ''], ['d2', 'accepted', '', 'ok'], ['d3', 'accepted', '', 'ok']]); rc, out = run('record', 'demo', 'A02'); ok('11 resumed → PASS', rc == 0, out); ok('11 gate passes', run('gate')[0] == 0)
    # not applicable, unregistered and false legacy texts
    rc, out = run('na', 'demo', 'A02', '--reason', 'x'); ok('12 "not applicable" refused where the profile does not allow it', rc != 0 and 'refused' in out, out)
    w('tools/stages/works.tsv', ''); rc, out = run('gate'); ok('13 unregistered text → blocked', rc == 1 and 'not registered' in out, out)
    # exit codes through a pipe, as tools/check.sh does it
    p = subprocess.run(['bash', '-c', 'rc=0; false | tail -1; [ "${PIPESTATUS[0]}" = 0 ] || rc=1; exit $rc']); ok('14 a failure before "| tail" is not lost', p.returncode == 1)
finally: shutil.rmtree(T, ignore_errors=True)
print(f'stage gate: {"FAIL" if fails else "ok"} ({N[0]} cases)'); [print('  FAIL', f) for f in fails]; sys.exit(1 if fails else 0)
