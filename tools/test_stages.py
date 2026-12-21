"""Tests of the stage journal and the publication gate (tools/stages.py, tools/publish.sh) on a made-up text in a
temporary git repository. The site data are not touched. usage: python3 tools/test_stages.py [-v]
Groups: B basic scenarios of the first specification · R1–R8 the defects of the code review of Dec 21, 2026
(each reproduced on the first version by tools/stages/repro_fbbd1b6.py)."""
import json, os, shutil, subprocess, sys, tempfile
here = os.path.dirname(os.path.abspath(__file__)); fails = []; N = [0]; T = tempfile.mkdtemp(prefix='stages_'); V = '-v' in sys.argv
ENV = dict(os.environ, ANAGNOSIS_ROOT=T, ANAGNOSIS_OUT=os.path.join(T, '_out'), GIT_AUTHOR_NAME='t', GIT_AUTHOR_EMAIL='t@t', GIT_COMMITTER_NAME='t', GIT_COMMITTER_EMAIL='t@t')
def w(rel, s, root=None):
    p = os.path.join(root or T, rel); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf8').write(s); return p
def rm(rel): os.path.exists(os.path.join(T, rel)) and os.remove(os.path.join(T, rel))
def run(*a):
    p = subprocess.run([sys.executable, os.path.join(here, 'stages.py'), *a], env=ENV, capture_output=True, text=True); return p.returncode, p.stdout + p.stderr
def git(*a, d=None): return subprocess.run(['git', '-C', d or T, *a], env=ENV, capture_output=True, text=True).stdout.strip()
def ok(name, cond, out=''):
    N[0] += 1
    if V: print(('ok   ' if cond else 'FAIL ') + name)
    if not cond: fails.append(f'{name}: {str(out).strip()[-400:]}')
G1, G2 = 'τί ἐστι νόμος;', 'καλός.'
def data(g1=G1, g2=G2, **ch):
    d = {'id': 'demo', 'scheme': 'stephanus', 'W': [['τί', 0, 0], ['ἐστι', 1, 1], ['νόμος', 2, 2], ['καλός', 3, 3]],
         'L': [['τίς', 'τίς, τί', 'pronoun', 'who? what?', 'кто? что?', 1, 'ვინ? რა?'], ['εἰμί', 'εἰμί', 'verb', 'be', 'быть', 1, 'ყოფნა'],
               ['νόμος', 'νόμος, ου, ὁ', 'noun', 'law', 'закон', 1, 'კანონი'], ['καλός', 'καλός, ή, όν', 'adjective', 'beautiful', 'прекрасный', 1, 'ლამაზი']],
         'P': [['interrogative pronoun: nominative singular neuter'], ['verb: present active indicative, 3rd person singular'], ['noun: nominative singular masculine'], ['adjective: nominative singular masculine']],
         'pages': [[17, [[1, g1, [1, 3]]]], [18, [[1, g2, [4, 4]]]]], 'tr': {'en': {'17a': 'What is law?', '18a': 'Fine.'}}, 'S': 'xxxx', 'Q': 'aaia'}
    d.update(ch); w('data/demo.json', json.dumps(d, ensure_ascii=False))
def source(s1='τί ἐστιν νόμος;', s2='καλόν.'): w('src/print.txt', f'17.1\t{s1}\n18.1\t{s2}\n')     # the "printed edition": differs from the site in both sections
CMP = '''import json, os, sys
R = os.environ['ANAGNOSIS_ROOT']; d = json.load(open(R + '/data/demo.json')); src = dict(l.rstrip('\\n').split('\\t') for l in open(sys.argv[1], encoding='utf8'))
if os.path.exists(R + '/tools/crash.flag'): sys.exit(3)
secs = [(f'{p}.{s[0]}', s[1]) for p, ss in d['pages'] for s in ss]
if os.path.exists(R + '/tools/partial.flag'): secs = secs[:1]
for k, t in secs:
    if src.get(k) != t: print(f'ITEM\\tdiff:{k}\\tsec:{k}\\tsite «{t}» / print «{src.get(k)}»')
print(f'CHECKED\\t{len(secs)}')
'''
SPK = "import json, os\nd = json.load(open(os.environ['ANAGNOSIS_ROOT'] + '/data/demo.json')); print('CHECKED\\t%d' % sum(len(p[1]) for p in d['pages']))\n"
def REG(cutoff=None, order=None, a02_extra=None):
    r = {'legacy_cutoff': cutoff, 'required_checks': ['tools/test_data.py'], 'stages': {
        'A02': {'title': 'text', 'kind': 'reviewed', 'depends': ['greek'], 'rules': ['tools/text_corrections.tsv'],
                'producers': [{'name': 'cmp', 'program': 'tools/cmp.py', 'cmd': 'python3 tools/cmp.py {src:print}', 'sources': ['print'], 'parser': 'generic'}]},
        'A04': {'title': 'sections', 'kind': 'auto', 'depends': ['sections', 'greek'], 'builtin': ['sections']},
        'A05': {'title': 'translations', 'kind': 'reviewed', 'depends': ['tr'], 'producers': [{'name': 'spk', 'program': 'tools/spk.py', 'cmd': 'python3 tools/spk.py', 'parser': 'generic'}]},
        'A07': {'title': 'error classes', 'kind': 'auto', 'depends': ['cards'], 'commands': ['test -f tools/ok.flag']},
        'A08': {'title': 'lemmas', 'kind': 'reviewed', 'depends': ['lemmas'], 'builtin': ['glosses'], 'producers': [{'name': 'new_lemmas', 'builtin': 'new_lemmas'}]},
        'A09': {'title': 'provenance', 'kind': 'auto', 'depends': ['prov', 'cards'], 'builtin': ['provenance']}},
        'profiles': {'plato': {}, 'study': {'na': {'A05': 'no translation'}, 'na_allowed': ['A02']}}}
    if order: r['section_order_allowed'] = {'demo': {'17': {'order': order}}}
    if a02_extra: r['stages']['A02'].update(a02_extra)
    w('tools/stages/registry.json', json.dumps(r)); return r
def setup(state='managed'):
    for f in ('tools/stages/journal', 'tools/stages/evidence', '_out', 'tools/crash.flag', 'tools/partial.flag'):
        p = os.path.join(T, f); shutil.rmtree(p, ignore_errors=True) if os.path.isdir(p) else rm(f)
    w('js/app.js', "const TEXTS = [\n  { id: 'demo', file: 'data/demo.json' },\n];\n"); w('tools/check.sh', 'python3 tools/test_data.py\n'); w('tools/cmp.py', CMP); w('tools/spk.py', SPK)
    w('tools/text_corrections.tsv', '# text|section|original|corrected\ndemo|17.1|ἐστιν|ἐστι|letters|print|ν movable\nother|1.1|α|β\n'); w('tools/ok.flag', '')
    w('tools/stages/sources.json', json.dumps({'print': {'path': os.path.join(T, 'src/print.txt')}})); w('tools/stages/works.tsv', f'demo|plato|{state}|\n'); w('tools/stages/human_signoff.tsv', '')
    data(); source(); REG(git('rev-parse', 'HEAD') if state == 'legacy' else None)
FIX = ['--verdict', 'fixed', '--ref', 'tools/text_corrections.tsv:demo|17.1|ἐστιν']; ACC = ['--verdict', 'accepted', '--note', 'the print has the neuter here; our reading is the manuscript reading (p. 18)']
def a02(): return [run('exec', 'demo', 'A02'), run('decide', 'demo', 'A02', '--id', 'diff:17.1', *FIX), run('decide', 'demo', 'A02', '--id', 'diff:18.1', *ACC), run('record', 'demo', 'A02')]
def all_pass(state='managed'):
    setup(state); r = a02(); r += [run('run', 'demo', 'A04'), run('exec', 'demo', 'A05'), run('record', 'demo', 'A05'), run('run', 'demo', 'A07'), run('exec', 'demo', 'A08'),
        run('decide', 'demo', 'A08', '--match', 'lemma:*', '--verdict', 'accepted', '--note', 'headword and meanings read against LSJ'), run('record', 'demo', 'A08'), run('run', 'demo', 'A09')]; return r
def J(): return json.load(open(os.path.join(T, 'tools/stages/journal/demo.json')))
def edit_journal(f): j = J(); f(j); json.dump(j, open(os.path.join(T, 'tools/stages/journal/demo.json'), 'w'))
try:
    subprocess.run(['git', 'init', '-q', '-b', 'main', T], env=ENV); setup(); git('add', '-A'); git('commit', '-qm', 'baseline')
    # ---------- B: basic scenarios ----------
    rc, out = run('gate'); ok('B1 nothing done → blocked (A02 pending)', rc == 1 and 'demo A02' in out and 'PENDING' in out, out)
    res = all_pass(); ok('B0 a fully checked text passes every stage', all(r[0] == 0 for r in res), res); rc, out = run('gate'); ok('B0 gate passes', rc == 0, out)
    c = J()['stages']['A02']['counts']; ok('B0 found = fixed + accepted + unresolved', c == {'found': 2, 'fixed': 1, 'accepted': 1, 'unresolved': 0}, c)
    run('decide', 'demo', 'A02', '--id', 'diff:18.1', '--verdict', 'unresolved', '--note', 'scan unreadable', '--replace'); rc, out = run('record', 'demo', 'A02')
    ok('B2 unresolved difference → FAIL, gate blocked', rc == 1 and 'FAIL' in out and run('gate')[0] == 1, out)
    all_pass(); d = json.load(open(os.path.join(T, 'data/demo.json'))); d['L'][2][0] = 'νομός'; data(L=d['L']); rc, out = run('gate')
    ok('B3 lemma changed after the check → A07, A08, A09 stale', rc == 1 and all(x in out for x in ('A07', 'A08', 'A09', 'STALE')) and 'A02' not in out, out)
    d['L'][3][6] = ''; data(L=d['L']); run('exec', 'demo', 'A08'); rc, out = run('record', 'demo', 'A08'); ok('B4 no Georgian meaning → FAIL', rc == 1 and 'no Georgian meaning' in out, out)
    all_pass(); data(tr={'en': {'17a': 'What is the law?', '18a': 'Fine.'}}); rc, out = run('gate'); ok('B5 translation changed → A05 blocked, A02 not', rc == 1 and 'A05' in out and 'A02' not in out, out)
    all_pass(); data(pages=[[17, [[1, G1, [1, 3]]]], [19, [[1, G2, [4, 4]]]]]); rc, out = run('run', 'demo', 'A04'); ok('B6 missing Stephanus page → FAIL', rc == 1 and 'gap' in out, out)
    data(pages=[[17, [[1, G1, [1, 3]], [1, G2, [4, 4]]]]]); rc, out = run('run', 'demo', 'A04'); ok('B6 duplicate section → FAIL', rc == 1 and 'duplicate' in out, out)
    data(pages=[[17, [[1, 'τί ἐστι;', [1, 2]]]], [18, [[1, G2, [4, 4]]]]]); rc, out = run('run', 'demo', 'A04'); ok('B6 lost word → FAIL', rc == 1 and 'not continuous' in out, out)
    all_pass(); data(Q='ahia'); rc, out = run('run', 'demo', 'A09'); ok('B7 card marked "person" without review_human.tsv → FAIL', rc == 1 and 'checked by a person' in out, out)
    all_pass(); rm('tools/stages/evidence/demo/A02.decisions.tsv'); rc, out = run('gate'); ok('B9 decisions file deleted → blocked', rc == 1 and 'A02' in out, out)
    all_pass(); edit_journal(lambda j: j['stages'].pop('A07')); ok('B9 stage removed from the journal → blocked', run('gate')[0] == 1)
    all_pass(); rm('tools/ok.flag'); rc, out = run('run', 'demo', 'A07'); ok('B10 failing automatic check → FAIL, gate blocked', rc == 1 and run('gate')[0] == 1, out)
    rc, out = run('record', 'demo', 'A07'); ok('B10 automatic stage cannot be recorded by hand', rc != 0 and 'automatic' in out, out)
    edit_journal(lambda j: j['stages']['A07'].update(status='PASS')); rc, out = run('gate'); ok('B10 PASS typed into the journal → blocked', rc == 1 and 'A07' in out, out)
    all_pass(); w('tools/check.sh', '# tests removed\n'); rc, out = run('gate'); ok('B10 a test removed from check.sh → blocked', rc == 1 and 'no longer runs' in out, out)
    setup(); run('exec', 'demo', 'A02'); run('decide', 'demo', 'A02', '--id', 'diff:17.1', *FIX); rc, out = run('record', 'demo', 'A02'); rc2, out2 = run('status', 'demo')
    ok('B11 interrupted: IN_PROGRESS, status names the next item', 'IN_PROGRESS' in out and 'diff:18.1' in out2 and '→ next: A02' in out2, out + out2)
    run('decide', 'demo', 'A02', '--id', 'diff:18.1', *ACC); rc, out = run('record', 'demo', 'A02'); ok('B11 resumed → PASS', rc == 0, out)
    rc, out = run('na', 'demo', 'A02', '--reason', 'x'); ok('B12 "not applicable" refused where the profile does not allow it', rc != 0 and 'refused' in out, out)
    all_pass(); w('tools/stages/works.tsv', ''); rc, out = run('gate'); ok('B13 unregistered text → blocked', rc == 1 and 'not registered' in out, out)
    p = subprocess.run(['bash', '-c', 'rc=0; false | tail -1; [ "${PIPESTATUS[0]}" = 0 ] || rc=1; exit $rc']); ok('B14 a failure before "| tail" is not lost', p.returncode == 1)
    ag = open(os.path.join(here, 'apply_glosses.py'), encoding='utf8').read().split('\n'); bad = [i + 1 for i, l in enumerate(ag) if l.startswith('for f in') and "'data', '*.json'" in l and not any("'W'" in x or "'pages'" in x or 'd.get(' in x or 'rules = ' in x for x in ag[i + 1:i + 4])]
    ok('B15 apply_glosses.py: every pass over data/*.json skips files that are not texts (it crashed half-way on data/paradigm_luo.json, Dec 21)', not bad, bad)
    # ---------- R1: a result must come from a program that ran over the whole text ----------
    setup(); w('tools/stages/evidence/demo/A02.items.tsv', '#id\n'); w('tools/stages/evidence/demo/A02.decisions.tsv', ''); rc, out = run('record', 'demo', 'A02')
    ok('R1 empty hand-made item list, no run → BLOCKED', rc == 1 and 'BLOCKED' in out and 'receipt' in out, out)
    setup(); os.rename(os.path.join(T, 'src/print.txt'), os.path.join(T, 'src/away.txt')); rc, out = run('exec', 'demo', 'A02'); rc2, out2 = run('record', 'demo', 'A02')
    ok('R1 source missing → BLOCKED', rc == 1 and 'BLOCKED' in out and 'source print' in out and 'BLOCKED' in out2, out + out2)
    setup(); rm('tools/cmp.py'); rc, out = run('exec', 'demo', 'A02'); ok('R1 program missing → BLOCKED', rc == 1 and 'BLOCKED' in out and 'program' in out, out)
    setup(); w('tools/crash.flag', ''); rc, out = run('exec', 'demo', 'A02'); ok('R1 program exits with an error → FAIL', rc == 1 and 'exit code 3' in out, out)
    setup(); source(G1, G2); w('tools/partial.flag', ''); rc, out = run('exec', 'demo', 'A02'); rc2, out2 = run('record', 'demo', 'A02')
    ok('R1 zero differences but only half of the text read → FAIL', rc == 1 and '1 of 2' in out and rc2 == 1, out + out2)
    rm('tools/partial.flag'); rc, out = run('exec', 'demo', 'A02'); rc2, out2 = run('record', 'demo', 'A02'); ok('R1 zero differences after a complete run → PASS', rc == 0 and rc2 == 0 and '"found": 0' in out2, out + out2)
    p = J()['stages']['A02']['producers'][0]; ok('R1 receipt: program, hash, command, source hash, exit, report hash, checked, expected, found',
        all(p.get(k) not in (None, '') for k in ('program', 'program_sha', 'cmd', 'report_sha')) and p['sources']['print']['sha'] and (p['exit'], p['checked'], p['expected'], p['found']) == (0, 2, 2, 0), p)
    all_pass(); w('tools/stages/evidence/demo/A02.items.tsv', '#id\n'); rc, out = run('record', 'demo', 'A02'); ok('R1 item list emptied after the run → FAIL', rc == 1 and 'not the one the programs wrote' in out, out)
    # ---------- R2: old decisions do not cover new data ----------
    all_pass(); data(g2='καλὸς.'); rc, out = run('record', 'demo', 'A02'); ok('R2 data changed, record again with the old evidence → refused (STALE)', rc == 1 and 'STALE' in out, out)
    rc, out = run('exec', 'demo', 'A02'); rc2, out2 = run('record', 'demo', 'A02')
    ok('R2 after a new run: the decision for the unchanged section stands, the changed one is open', 'IN_PROGRESS' in out2 and '1 of 2' in out2 and 'diff:18.1' in out2 and 'no longer apply' in out2, out + out2)
    run('decide', 'demo', 'A02', '--id', 'diff:18.1', *ACC); rc, out = run('record', 'demo', 'A02'); ok('R2 … and one new decision completes it (incremental)', rc == 0, out)
    rc, out = run('decide', 'demo', 'A02', '--id', 'diff:18.1', '--verdict', 'fixed', '--ref', 'tools/text_corrections.tsv:demo|99.9|nothing', '--replace'); ok('R2 "fixed" with a reference to a line that does not exist → refused', rc != 0 and 'refused' in out, out)
    rc, out = run('decide', 'demo', 'A02', '--id', 'diff:18.1', '--verdict', 'fixed', '--ref', '/etc/passwd:root', '--replace'); ok('R2 reference outside the repository → refused', rc != 0, out)
    fp = [l.split('\t')[2] for l in open(os.path.join(T, 'tools/stages/evidence/demo/A02.items.tsv')) if l.startswith('diff:18.1')][0]
    open(os.path.join(T, 'tools/stages/evidence/demo/A02.decisions.tsv'), 'a').write(f'diff:18.1\tfixed\ttools/nothing.tsv:x\t\t{fp}\n'); rc, out = run('record', 'demo', 'A02')
    ok('R2 hand-written second, contradicting decision → FAIL', rc == 1 and 'more than one decision' in out, out)
    all_pass(); data(g1='τί ἐστιν νόμος;', W=[['τί', 0, 0], ['ἐστιν', 1, 1], ['νόμος', 2, 2], ['καλός', 3, 3]]); rc, out = run('exec', 'demo', 'A02'); rc2, out2 = run('record', 'demo', 'A02')
    ok('R2 a corrected difference disappears from the report but stays counted as fixed', rc2 == 0 and J()['stages']['A02']['counts'] == {'found': 2, 'fixed': 1, 'accepted': 1, 'unresolved': 0} and 'found 1' in out, out + out2)
    rc, out = run('decide', 'demo', 'A02', '--id', 'diff:17.1', *ACC); ok('R2 deciding an item twice → refused without --replace', rc != 0 and 'already decided' in out, out)
    # ---------- R3: legacy texts ----------
    all_pass('legacy'); shutil.rmtree(os.path.join(T, 'tools/stages/journal')); shutil.rmtree(os.path.join(T, 'tools/stages/evidence')); rc, out = run('gate'); ok('R3 unchanged legacy text: not blocked, nothing credited', rc == 0 and '0 changed legacy' in out, out)
    w('css/style.css', 'body{color:red}'); w('js/app.js', "const TEXTS = [\n  { id: 'demo', file: 'data/demo.json' },\n];\n// new design code\n"); ok('R3 design change → no philological re-check', run('gate')[0] == 0)
    data(g2='καλόν.'); rc, out = run('gate'); ok('R3 content of a legacy text changed → blocked for the stages that cover it', rc == 1 and 'A02' in out and 'A04' in out and 'A05' not in out and 'A08' not in out, out)
    rc, out = run('exec', 'demo', 'A02'); it = [l for l in open(os.path.join(T, 'tools/stages/evidence/demo/A02.items.tsv')) if not l.startswith('#')]
    ok('R3 only the changed section is listed for review', rc == 0 and len(it) == 1 and it[0].startswith('chg:greek:18.1:') and '[delta]' in out, out + str(it))
    run('decide', 'demo', 'A02', '--match', 'chg:*', '--verdict', 'accepted', '--note', 'corrected to the reading of the print, p. 18'); r1 = run('record', 'demo', 'A02'); r2 = run('run', 'demo', 'A04'); rc, out = run('gate')
    ok('R3 change reviewed + automatic stage rerun → publishable', r1[0] == 0 and r2[0] == 0 and rc == 0 and '1 changed legacy' in out, str(r1) + out)
    data(g2='καλή.'); rc, out = run('gate'); ok('R3 a further change → blocked again', rc == 1 and 'A02' in out, out)
    w('data/extra.json', open(os.path.join(T, 'data/demo.json')).read()); w('js/app.js', "  { id: 'demo', file: 'data/demo.json' },\n  { id: 'extra', file: 'data/extra.json' },\n"); w('tools/stages/works.tsv', 'demo|plato|legacy|\nextra|plato|legacy|\n')
    rc, out = run('gate'); ok('R3 a new text declared legacy → blocked (not in the repository at the cutoff)', rc == 1 and 'extra: listed as legacy' in out, out); rm('data/extra.json')
    # ---------- R4: what makes a check stale, and what does not ----------
    all_pass(); w('tools/cmp.py', CMP + '# another algorithm\n'); rc, out = run('gate'); ok('R4 comparison program changed → its stage stale, the others untouched', rc == 1 and 'A02' in out and 'tools/cmp.py' in out and not any(x in out for x in ('A04', 'A05', 'A08', 'A09')), out)
    all_pass(); REG(a02_extra={'depends': ['greek'], 'rules': ['tools/text_corrections.tsv'], 'note': 'rule changed'}); rc, out = run('gate'); ok('R4 rules of the stage changed in the registry → only that stage stale', rc == 1 and 'A02' in out and 'stage definition' in out and 'A05' not in out, out)
    all_pass(); open(os.path.join(T, 'tools/text_corrections.tsv'), 'a').write('other|2.2|γ|δ\n'); ok("R4 another text's line in the rule file → nothing stale", run('gate')[0] == 0)
    open(os.path.join(T, 'tools/text_corrections.tsv'), 'a').write('demo|18.1|καλός|καλόν\n'); rc, out = run('gate'); ok("R4 this text's lines in the rule file changed → stale", rc == 1 and 'A02' in out and 'rule files' in out, out)
    all_pass(); source('τί ἐστιν νόμος;', 'καλὸν.'); rc, out = run('exec', 'demo', 'A02'); ok('R4 external corpus changed → not run silently: BLOCKED until the new version is accepted', rc == 1 and 'not the pinned version' in out, out)
    all_pass(); source('τί ἐστιν νόμος;', 'καλὸν.'); run('pin', 'print'); rc, out = run('gate'); ok('R4 new corpus version pinned → the stage that used the old one is stale', rc == 1 and 'A02' in out and 'external source' in out and 'A05' not in out, out)
    # ---------- R5: human sign-off ----------
    all_pass(); rc, out = run('record', 'demo', 'A02', '--type', 'human'); ok('R5 "human" without a sign-off line → refused', rc != 0 and 'refused' in out, out)
    w('tools/stages/human_signoff.tsv', 'demo|A02|N. N.|2026-12-01\n'); rc, out = run('record', 'demo', 'A02', '--type', 'human'); ok('R5 a line without the version code → refused', rc != 0, out)
    tok = run('token', 'demo', 'A02')[1].strip().split('|')[-1]; w('tools/stages/human_signoff.tsv', f'demo|A02|N. N.|2026-12-21|both sections|{tok}\n'); rc, out = run('record', 'demo', 'A02', '--type', 'human')
    ok('R5 sign-off for this version of data and decisions → accepted', rc == 0 and run('gate')[0] == 0 and J()['stages']['A02']['type'] == 'human', out)
    data(g2='καλὸς.'); run('exec', 'demo', 'A02'); run('decide', 'demo', 'A02', '--id', 'diff:18.1', *ACC); rc, out = run('record', 'demo', 'A02', '--type', 'human'); ok('R5 the old signature does not confirm changed data', rc != 0 and 'refused' in out, out)
    all_pass(); edit_journal(lambda j: j['stages']['A02'].update(type='human')); rc, out = run('gate'); ok('R5 journal edited to "human" → blocked', rc == 1 and 'sign-off' in out, out)
    # ---------- R6: one documented section order, nothing else ----------
    setup(); REG(order=[1, 3, 2]); P3 = lambda o: [[17, [[n, x, [i + 1, i + 1]] for i, (n, x) in enumerate(zip(o, ('τί', 'ἐστι', 'νόμος;')))]], [18, [[1, G2, [4, 4]]]]]
    data(pages=P3([1, 3, 2])); ok('R6 the documented order passes', run('run', 'demo', 'A04')[0] == 0)
    data(pages=P3([3, 1, 2])); rc, out = run('run', 'demo', 'A04'); ok('R6 another permutation in the same chapter → FAIL', rc == 1 and 'documented order' in out, out)
    data(pages=[[17, [[1, G1, [1, 3]]]], [18, [[2, 'καλός', [4, 4]], [1, '.', [5, 4]]]]]); rc, out = run('run', 'demo', 'A04'); ok('R6 the exception does not switch the check off elsewhere', rc == 1 and 'section order' in out, out)
    # ---------- R8: publish.sh pushes exactly what was checked ----------
    def repo():
        d = tempfile.mkdtemp(prefix='pub_', dir=T); rem, A, B = (os.path.join(d, x) for x in ('remote.git', 'A', 'B')); subprocess.run(['git', 'init', '-q', '--bare', '-b', 'main', rem], env=ENV); subprocess.run(['git', 'clone', '-q', rem, A], env=ENV, capture_output=True)
        w('tools/check.sh', '#!/bin/bash\n[ -x tools/hook.sh ] && tools/hook.sh\n! test -f BROKEN\n', A); w('tools/stages.py', 'import sys; sys.exit(0)\n', A); w('index.html', '<script src="js/app.js?v=c1"></script><link href="css/style.css?v=s1">', A); w('js/app.js', '', A)
        shutil.copy(os.path.join(here, 'publish.sh'), os.path.join(A, 'tools/publish.sh')); [os.chmod(os.path.join(A, 'tools', f), 0o755) for f in ('check.sh', 'publish.sh')]
        git('checkout', '-q', '-B', 'main', d=A); git('add', '-A', d=A); git('commit', '-qm', 'init', d=A); git('push', '-q', '-u', 'origin', 'main', d=A); subprocess.run(['git', 'clone', '-q', rem, B], env=ENV, capture_output=True); return rem, A, B
    def pub(A): w('note.txt', 'x', A); p = subprocess.run(['bash', 'tools/publish.sh', 'my change'], cwd=A, env=ENV, capture_output=True, text=True); return p.returncode, p.stdout + p.stderr
    tip = lambda rem: git('log', '-1', '--format=%s', 'main', d=rem)
    rem, A, B = repo(); rc, out = pub(A); ok('R8 clean publication: the checked commit is pushed', rc == 0 and tip(rem) == 'my change' and git('rev-parse', 'main', d=rem) == git('rev-parse', 'HEAD', d=A), out)
    rem, A, B = repo(); w('BROKEN', 'x', B); git('add', '-A', d=B); git('commit', '-qm', 'breaks the checks', d=B); git('push', '-q', d=B); rc, out = pub(A)
    ok('R8 the remote brought in something that fails the checks → nothing pushed', rc == 1 and tip(rem) == 'breaks the checks' and 'Not published' in out, out)
    rem, A, B = repo(); w('tools/hook.sh', '#!/bin/bash\necho changed-by-a-test >> index.html\n', A); os.chmod(os.path.join(A, 'tools/hook.sh'), 0o755); rc, out = pub(A)
    ok('R8 a file changed while the checks ran → nothing pushed', rc == 1 and tip(rem) == 'init' and 'files changed while the checks ran' in out, out)
    rem, A, B = repo(); w('tools/hook.sh', f'#!/bin/bash\n[ -f {B}/done ] && exit 0\ntouch {B}/done; echo y > {B}/other.txt; git -C {B} add other.txt; git -C {B} commit -qm "pushed meanwhile"; git -C {B} push -q\n', A); os.chmod(os.path.join(A, 'tools/hook.sh'), 0o755)
    rc, out = pub(A); ok('R8 the remote moved while the checks ran → synchronised, checked again, then pushed', rc == 0 and 'checking again' in out and tip(rem) == 'my change' and 'pushed meanwhile' in git('log', '--format=%s', 'main', d=rem), out)
finally: shutil.rmtree(T, ignore_errors=True)
print(f'stage gate: {"FAIL" if fails else "ok"} ({N[0]} cases)'); [print('  FAIL', f) for f in fails]; sys.exit(1 if fails else 0)
