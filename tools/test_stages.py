"""Tests of the stage journal and the publication gate (tools/stages.py, tools/publish.sh) on a made-up text in a
temporary git repository. The site data are not touched. usage: python3 tools/test_stages.py [-v] [--new: only group H and publish.sh]
Groups: B basic scenarios of the first specification · R1–R8 the defects of the code review of Dec 21, 2026
(each reproduced on the first version by tools/stages/repro_fbbd1b6.py) · H the audit of Dec 23, 2026: whole content of large
sources, what a decision was made about, imported modules, two writers, proof that the tests ran; R12 publish.sh; I5, I7, M3 the independent
review of the same day: who checked, what "fixed" proves, which changed files are committed."""
import datetime, json, os, re, shutil, subprocess, sys, tempfile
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
         'pages': [[17, [[1, g1, [1, 3]]]], [18, [[1, g2, [4, 4]]]]], 'tr': {'en': {'17a': 'What is law?', '18a': 'Fine.'}}, 'S': 'xxxx', 'Q': 'aaia',
         'R': 'dpsn', 'C': [[1, 'nom_pred', [2], []]], 'PC': {}, 'I': [], 'AF': {'τι': [['τί', 'τίς', 'τίς, τί', 0, 'c']]}, 'AP': [['p', 'p', 'p', 'p']]}
    name = ch.pop('name', 'demo'); d.update(ch); w(f'data/{name}.json', json.dumps(d, ensure_ascii=False))
def source(s1='τί ἐστιν νόμος;', s2='καλόν.'): w('src/print.txt', f'17.1\t{s1}\n18.1\t{s2}\n')     # the "printed edition": differs from the site in both sections
CMP = '''import json, os, sys
R = os.environ['ANAGNOSIS_ROOT']; name = sys.argv[2]; d = json.load(open(R + '/data/' + name + '.json')); src = dict(l.rstrip('\\n').split('\\t') for l in open(sys.argv[1], encoding='utf8'))
if os.path.exists(R + '/tools/crash.flag'): sys.exit(3)
secs = [(f'{p}.{s[0]}', s[1]) for p, ss in d['pages'] for s in ss]
if os.path.exists(R + '/tools/partial.flag'): secs = secs[:1]
for k, t in secs:
    if src.get(k) != t: print(f'ITEM\\tdiff:{name}:{k}\\tsec:{k}\\tsite «{t}» / print «{src.get(k)}»')
print(f'CHECKED\\t{len(secs)}')
'''
SPK = "import json, os, sys\nd = json.load(open(os.environ['ANAGNOSIS_ROOT'] + '/data/' + sys.argv[1] + '.json')); print('CHECKED\\t%d' % sum(len(p[1]) for p in d['pages']))\n"
def REG(cutoff=None, order=None, a02_extra=None):
    r = {'legacy_cutoff': cutoff, 'required_checks': ['tools/test_data.py'], 'stages': {
        'A02': {'title': 'text', 'kind': 'reviewed', 'depends': ['greek'], 'rules': ['tools/text_corrections.tsv'],
                'producers': [{'name': 'cmp', 'program': 'tools/cmp.py', 'cmd': 'python3 tools/cmp.py {src:print} {work}', 'sources': ['print'], 'parser': 'generic'}]},
        'A04': {'title': 'sections', 'kind': 'auto', 'depends': ['sections', 'greek'], 'builtin': ['sections']},
        'A05': {'title': 'translations', 'kind': 'reviewed', 'depends': ['tr'], 'producers': [{'name': 'spk', 'program': 'tools/spk.py', 'cmd': 'python3 tools/spk.py {work}', 'parser': 'generic'}]},
        'A07': {'title': 'error classes', 'kind': 'auto', 'depends': ['cards'], 'commands': ['test -f tools/ok.flag']},
        'A08': {'title': 'lemmas', 'kind': 'reviewed', 'depends': ['lemmas'], 'builtin': ['glosses'], 'producers': [{'name': 'new_lemmas', 'builtin': 'new_lemmas'}]},
        'A09': {'title': 'provenance', 'kind': 'auto', 'depends': ['prov', 'cards'], 'builtin': ['provenance']},
        'A10': {'title': 'syntax', 'kind': 'auto', 'depends': ['syntax', 'roles', 'prep', 'idioms', 'alt'], 'builtin': ['syntax']},
        'A11': {'title': 'tables', 'kind': 'auto', 'depends': ['gov', 'paradigms'], 'builtin': ['paradigms']}},
        'profiles': {'plato': {}, 'study': {'na': {'A05': 'no translation'}, 'na_allowed': ['A02']}}}
    if order: r['section_order_allowed'] = {'demo': {'17': {'order': order}}}
    if a02_extra: r['stages']['A02'].update(a02_extra)
    w('tools/stages/registry.json', json.dumps(r)); return r
def setup(state='managed'):
    for f in ('tools/stages/journal', 'tools/stages/evidence', '_out', 'tools/crash.flag', 'tools/partial.flag'):
        p = os.path.join(T, f); shutil.rmtree(p, ignore_errors=True) if os.path.isdir(p) else rm(f)
    w('js/app.js', "const TEXTS = [\n  { id: 'demo', file: 'data/demo.json' },\n];\n"); w('tools/check.sh', 'python3 tools/test_data.py\n'); w('tools/cmp.py', CMP); w('tools/spk.py', SPK)
    w('tools/text_corrections.tsv', '# text|section|original|corrected\ndemo|17.1|ἐστιν|ἐστι|letters|print|ν movable\nother|1.1|α|β\n'); w('tools/ok.flag', '')
    w('data/gov.json', json.dumps({'εἰμί': [['d', 'у кого есть']], 'λύω': [['a', 'развязывать']]}, ensure_ascii=False)); w('data/nouns.json', json.dumps({'νόμος': [2, 'λόγος', 'm', 'νόμος|νόμου|νόμῳ|νόμον|νόμε|νόμοι|νόμων|νόμοις|νόμους|νόμοι', 'aaaaaaaaaa']}, ensure_ascii=False))
    w('tools/stages/sources.json', json.dumps({'print': {'path': os.path.join(T, 'src/print.txt')}})); w('tools/stages/works.tsv', f'demo|plato|{state}|\n'); w('tools/stages/human_signoff.tsv', '')
    data(); source(); REG(git('rev-parse', 'HEAD') if state == 'legacy' else None)
FIX = ['--verdict', 'fixed', '--ref', 'tools/text_corrections.tsv:demo|17.1|ἐστιν']; ACC = ['--verdict', 'accepted', '--note', 'the print has the neuter here; our reading is the manuscript reading (p. 18)']
def a02(one=ACC): return [run('exec', 'demo', 'A02'), run('decide', 'demo', 'A02', '--id', 'diff:demo:17.1', *one), run('decide', 'demo', 'A02', '--id', 'diff:demo:18.1', *ACC), run('record', 'demo', 'A02')]
def all_pass(state="managed", one=ACC):          # one=ACC where the programs run again: a difference that is still reported was not fixed
    setup(state); r = a02(one); r += [run('run', 'demo', 'A04'), run('exec', 'demo', 'A05'), run('record', 'demo', 'A05'), run('run', 'demo', 'A07'), run('exec', 'demo', 'A08'),
        run('decide', 'demo', 'A08', '--match', 'lemma:*', '--verdict', 'accepted', '--note', 'headword and meanings read against LSJ'), run('record', 'demo', 'A08'), run('run', 'demo', 'A09'), run('run', 'demo', 'A10'), run('run', 'demo', 'A11')]; return r
def J(): return json.load(open(os.path.join(T, 'tools/stages/journal/demo.json')))
def edit_journal(f): j = J(); f(j); json.dump(j, open(os.path.join(T, 'tools/stages/journal/demo.json'), 'w'))
try:
    subprocess.run(['git', 'init', '-q', '-b', 'main', T], env=ENV); setup(); git('add', '-A'); git('commit', '-qm', 'baseline')
    # ---------- H: the audit of Dec 23, 2026 ----------
    ex = lambda *a: run('exec', 'demo', 'A02', *a); SRC = lambda f=None: json.load(open(os.path.join(T, 'tools/stages/sources.json'))) if f is None else w('tools/stages/sources.json', json.dumps(f)); items = lambda: [l.rstrip('\n').split('\t') for l in open(os.path.join(T, 'tools/stages/evidence/demo/A02.items.tsv'), encoding='utf8') if l[0] != '#']
    def aged(p, b, at):            # other bytes, the same size and date
        st = os.stat(p); f = open(p, 'r+b'); f.seek(at); f.write(b); f.close(); os.utime(p, ns=(st.st_atime_ns, st.st_mtime_ns))
    def with_source(path, **more): setup(); S = SRC(); S['db'] = dict({'path': path}, **more); SRC(S); r = REG(); r['stages']['A02']['producers'][0]['sources'] = ['print', 'db']; r['reuse'] = {'tools/cmp.py': {}}; w('tools/stages/registry.json', json.dumps(r))
    big = os.path.join(T, 'src', 'big.db'); os.makedirs(os.path.dirname(big), exist_ok=True); f_ = open(big, 'wb'); f_.truncate(201 << 20); f_.close(); with_source(big); r1 = ex(); aged(big, b'other', 100 << 20); r2 = ex('--fresh')
    ok('H1 a large source changed in the middle, size and date the same → another version, blocked', r1[0] == 0 and r2[0] == 1 and 'not the pinned version' in r2[1], r1[1] + r2[1])
    run('pin', 'db'); ok('H1 … accepted by pin: its whole content is recorded', ex('--fresh')[0] == 0 and any(len(v['full']) == 64 for v in SRC()['db'].get('versions', {}).values()), SRC()['db'])
    import hashlib; wk = lambda p: hashlib.sha256(str(os.path.getsize(p)).encode() + open(p, 'rb').read(1 << 20) + (lambda f: (f.seek(-(1 << 20), 2), f.read())[1])(open(p, 'rb'))).hexdigest()[:12]
    S = SRC(); S['db'].update(pin={'*': wk(big)}); S['db'].pop('versions', 0); SRC(S); r0 = run('rehash'); rm_ = run('rehash', '--migrate'); r1 = run('rehash'); r2 = ex('--fresh'); ok('H2 a pin made with the old partial hash: said so, migrated only on request, its name stays', r0[0] == 1 and 'partial hash and fits' in r0[1] and rm_[0] == 0 and r1[0] == 0 and r2[0] == 0 and SRC()['db']['pin']['*'] == wk(big) and 'partial hash' in SRC()['db']['versions'][wk(big)]['how'], r0[1] + rm_[1] + r1[1] + r2[1])
    aged(big, b'third', 100 << 20); r1 = run('rehash'); r2 = run('rehash', '--migrate'); ok('H2 … the partial hash fits, the content is not the recorded one → refused, also with --migrate', r1[0] == 1 and 'CHANGED INSIDE' in r1[1] and r2[0] == 1, r1[1] + r2[1])
    S = SRC(); S['db'].update(pin={'*': 'somethingelse'}); S['db'].pop('versions', 0); SRC(S); r1 = run('rehash', '--migrate'); ok('H2 … a pin that does not fit is not migrated', 'another version' in r1[1] and 'versions' not in SRC()['db'], r1[1]); os.remove(big)
    w('src/dir/a.txt', 'aaaa'); with_source(os.path.join(T, 'src/dir')); r1 = ex(); w('src/dir/a.txt', 'bbbb'); r2 = ex('--fresh'); ok('H3 a source that is a folder: a file changed, name and size the same → blocked', r1[0] == 0 and r2[0] == 1 and 'not the pinned version' in r2[1], r2[1])
    w('src/prog/bin/x', 'x'); w('src/prog/lib/words', 'one'); with_source(os.path.join(T, 'src/prog'), probe='bin/x', content=['bin/x', 'lib']); r1 = ex(); w('src/prog/lib/words', 'two'); r2 = ex('--fresh'); ok('H3 a program: its dictionaries count, not only the binary', r1[0] == 0 and r2[0] == 1 and 'not the pinned version' in r2[1], r2[1])
    setup(); w('tools/cmp.py', CMP + "open(sys.argv[1], 'a').write('19.1\\tx\\n')\n"); r1 = ex(); ok('H4 a source changed while the program ran → no evidence', r1[0] == 1 and 'changed while the program ran' in r1[1], r1[1])
    # what a decision was made about
    a02_ = lambda: (setup(), a02(ACC)); a02_(); source(s2='κακόν.'); run('pin', 'print'); r1 = ex(); r2 = run('record', 'demo', 'A02'); ok('H5 the same item, the program now reports something else → the old decision does not count', 'IN_PROGRESS' in r2[1] and '1 of 2 items not decided' in r2[1] and 'diff:demo:18.1' in r2[1], r1[1] + r2[1])
    dp = os.path.join(T, 'tools/stages/evidence/demo/A02.decisions.tsv'); five = lambda: open(dp, 'r+', encoding='utf8') and w('tools/stages/evidence/demo/A02.decisions.tsv', ''.join('\t'.join(l.rstrip('\n').split('\t')[:5]) + '\n' for l in open(dp, encoding='utf8').read().splitlines()))
    a02_(); five(); r1 = ex('--fresh'); r2 = run('record', 'demo', 'A02'); ok('H5 decisions of the old form stand while the report is the same', r2[0] == 0, r1[1] + r2[1])
    a02_(); five(); source(s2='κακόν.'); run('pin', 'print'); ex(); r2 = run('record', 'demo', 'A02'); ok('H5 … and are bound to what was reported before the list is replaced', '1 of 2 items not decided' in r2[1], r2[1])
    setup(); w('tools/cmp.py', CMP + "print('ITEM\\tdiff:demo:18.1\\tsec:18.1\\tanother finding'); print('ITEM\\tdiff:demo:18.1\\tsec:18.1\\tanother finding')\n"); ex(); ids = [i[0] for i in items()]; ok('H6 two findings under one id: neither is lost, the same line twice is one', len(ids) == 3 == len(set(ids)) and 'another finding' in str(items()), ids)
    a02_(); run('decide', 'demo', 'A02', '--id', 'diff:demo:18.1', '--verdict', 'accepted', '--note', 'one\ntwo\tthree', '--replace'); L_ = open(dp, encoding='utf8').read().splitlines(); g1 = run('status', 'demo')[1]; r2 = run('record', 'demo', 'A02')
    ok('H7 a note of two lines stays one decision; --replace asks for a new record', len(L_) == 3 and 'one two three' in L_[-1] and 'A02 STALE' in g1 and r2[0] == 0, str(L_) + g1 + r2[1])
    all_pass(); keep_ = {r_: open(os.path.join(d_, f), encoding='utf8').read() for d_, _, fs in os.walk(os.path.join(T, 'tools/stages')) for f in fs for r_ in [os.path.relpath(os.path.join(d_, f), T)] if '/evidence/' in r_ or '/journal/' in r_}
    data(g2='καλὸς.'); shutil.rmtree(os.path.join(T, 'tools/stages/evidence')); shutil.rmtree(os.path.join(T, 'tools/stages/journal')); shutil.rmtree(os.path.join(T, '_out')); [w(k, v) for k, v in keep_.items()]; r1 = run('gate'); r2 = run('record', 'demo', 'A02')
    ok('H8 journal and evidence of another branch, made for other data → blocked, cannot be recorded', r1[0] == 1 and all(x in r1[1] for x in ('A02', 'A04', 'STALE')) and r2[0] == 1, r1[1] + r2[1]); data(); ok('H8 … for the same data they stand; recording needs the reports', run('gate')[0] == 0 and 'missing' in run('record', 'demo', 'A02')[1])
    setup('legacy'); w('tools/cmp.py', CMP.replace('site «{t}» / ', '')); data(g2='καλή.'); ex(); run('decide', 'demo', 'A02', '--match', '*', *ACC); r1 = run('record', 'demo', 'A02'); data(g2='καλαί.'); ex(); n_ = [i for i in items() if i[0] == 'diff:demo:18.1']; r2 = run('record', 'demo', 'A02')
    ok('H8 only changes reviewed, the passage changed again, the program reports the same: the difference is open again', r1[0] == 0 and len(n_) == 1 and '2 of 3 items not decided' in r2[1], r1[1] + str(items()) + r2[1])
    # modules a program imports
    imp_ = lambda v: w('tools/helper_of_cmp.py', f'V = {v}\n'); setup(); imp_(1); w('tools/cmp.py', 'import helper_of_cmp\n' + CMP); r = REG(); r['reuse'] = {'tools/cmp.py': {}}; w('tools/stages/registry.json', json.dumps(r)); a02(ACC); t1 = ex()[1]; run('record', 'demo', 'A02'); imp_(2); g1 = run('status', 'demo')[1]; t2 = ex()[1]
    ok('H9 a module the program imports changed → stale, and the run is not taken over', 'taken over' in t1 and 'A02 STALE' in g1 and 'helper_of_cmp.py' in g1 and 'taken over' not in t2, t1 + g1 + t2)
    git('add', '-A'); git('commit', '-qm', 'with a helper'); ex(); run('record', 'demo', 'A02'); edit_journal(lambda j: j['stages']['A02'].pop('imports', 0)); g1 = run('status', 'demo')[1]; imp_(3); g2 = run('status', 'demo')[1]
    ok('H9 a record without them: the history of its commit tells', 'A02 PASS' in g1 and 'A02 STALE' in g2, g1 + g2); git('rm', '-qf', 'tools/helper_of_cmp.py'); setup(); git('add', '-A'); git('commit', '-qm', 'without')
    # the independent review of Dec 23, 2026: who checked, and what a reference proves
    all_pass(); was_ = json.dumps(J()); tp_ = {}
    for sid_, t_ in (('A02', 'Human'), ('A02', 'person: N. N.'), ('A02', 'auto'), ('A02', None), ('A04', 'human'), ('A04', 'George')): edit_journal(lambda j: j['stages'][sid_].update(type=t_)); tp_[sid_, t_] = run('gate'); w('tools/stages/journal/demo.json', was_)
    ok('I5 a stage checked by "Human", "person: N. N.", nobody, or an automatic one by a person → unknown, blocked', all(x[0] == 1 and f'demo {k_[0]}' in x[1] and 'unknown' in x[1] for k_, x in tp_.items()) and run('gate')[0] == 0, tp_)
    def refd(stage_, id_, ref_): rc, out = run('decide', 'demo', stage_, '--id', id_, '--verdict', 'fixed', '--ref', ref_, '--note', 'n', '--replace'); return rc == 0 or 'refused' not in out and out
    setup(); ex(); run('exec', 'demo', 'A08'); w('data/other-1.json', '{}'); TC_ = 'tools/text_corrections.tsv:'
    w('tools/text_corrections.tsv', 'demo|17.1|ἐστιν|ἐστι|letters|print|ν movable\ndemo|17.10|α|β\nother|18.1|καλός|κακός\nohne|1.1|α\n# words restored in 18\ndemo|18.1|α|β\n# words restored in 17\ndemo|17.1|α|β\n# twice\ndemo|18.1|α|β\n# twice\n'); w('tools/stages/works.tsv', 'demo|plato|managed|\nother|plato|managed|\n')
    w('tools/lemma_merge.json', '{\n"καλός": "κᾱλός",\n"λύω": "λύω"\n}\n'); w('tools/word_class.tsv', '# word|class\nτίς τί|pronoun|x|why καλός\nλύω|verb||why\n'); w('tools/verbs/hand.py', "RULE = {\n    'νόμος': two('νόμος'),\n}\n")
    r_ = {x: refd('A02', 'diff:demo:18.1', x) for x in (TC_ + 'demo|18.1|', TC_ + 'demo', TC_ + '# words restored in 18', 'tools/lemma_merge.json:"καλός"')}; ok('I7 "fixed": the line names the text and section, stands under the heading named, or is of the class of a word there → taken', all(x is True for x in r_.values()), r_)
    r_ = {x: refd('A02', 'diff:demo:18.1', x) for x in (TC_ + 'o', TC_ + 'd', TC_ + '#', TC_ + '|', TC_ + 'demo|17.1|ἐστιν', TC_ + 'demo|17.10', TC_ + 'other|18.1|', TC_ + '# words restored in 17', TC_ + '# twice', 'data/demo.json:{', 'data/demo.json:{"id"', 'tools/lemma_merge.json:{', 'tools/lemma_merge.json:"λύω"', 'tools/word_class.tsv:λύω', 'tools/word_class.tsv:τίς')}
    ok('I7 … a letter, a bracket, another section, another text, a word that is not there → refused', all(x is False for x in r_.values()), r_)
    r_ = [refd('A08', 'lemma:' + a_, b_) for a_, b_ in (('καλός', 'tools/lemma_merge.json:"καλός"'), ('τίς', 'tools/word_class.tsv:τίς'), ('νόμος', "tools/verbs/hand.py:'νόμος'"), ('καλός', 'tools/lemma_merge.json:"λύω"'), ('καλός', 'tools/word_class.tsv:τίς'), ('καλός', TC_ + 'other|18.1|καλός'), ('καλός', TC_ + 'demo|18.1|'))]; ok('I7 a lemma: its line in the table of its class; no line of another lemma or text', r_ == [True] * 3 + [False] * 4, r_)
    w('list.tsv', f'diff:demo:18.1\tfixed\t{TC_}demo|17.1|\tn\n'); r1 = run('decide', 'demo', 'A02', '--file', os.path.join(T, 'list.tsv'), '--replace'); ok('I7 … the same rule for a list', r1[0] != 0 and 'refused' in r1[1], r1[1]); [rm(x) for x in ('list.tsv', 'data/other-1.json', 'tools/lemma_merge.json', 'tools/word_class.tsv', 'tools/verbs/hand.py')]
    setup(); a02(FIX); edit_ = open(dp, encoding='utf8').read(); w('tools/stages/evidence/demo/A02.decisions.tsv', edit_.replace('demo|17.1|ἐστιν', 'other')); r1 = run('record', 'demo', 'A02'); ok('I7 … and a decision that stands there already is judged by it', r1[0] == 1 and 'FAIL' in r1[1] and 'names neither' in r1[1], r1[1])
    setup(); ex(); run('decide', 'demo', 'A02', '--id', 'diff:demo:17.1', *FIX, '--note', 'x'); run('decide', 'demo', 'A02', '--id', 'diff:demo:18.1', *ACC); r1 = ex(); r2 = run('record', 'demo', 'A02'); ok('I7 decided "fixed", the next run reports it still, the passage is unchanged → FAIL', r1[0] == r2[0] == 1 and all('diff:demo:17.1' in x[1] and 'still reports' in x[1] for x in (r1, r2)), r1[1] + r2[1])
    setup(); a02(FIX); r2 = run('record', 'demo', 'A02'); ok('I7 decided "fixed" in the very run that reports it, nothing corrected → FAIL', r2[0] == 1 and 'still reports' in r2[1], r2[1])
    five(); r1 = ex(); r2 = run('record', 'demo', 'A02'); ok('I7 … without a run and not in the closed list of older decisions → FAIL', r2[0] == 1 and 'still reports' in r2[1], r2[1]); fp_ = next(l.split('\t')[4] for l in open(dp, encoding='utf8') if l.startswith('diff:demo:17.1')); w('tools/stages/fixed_before_2026-12-23.tsv', f'demo|A02|diff:demo:17.1|{fp_}\n'); r1 = ex(); r2 = run('record', 'demo', 'A02'); ok('I7 … a decision made before this rule: said, not refused', r2[0] == 0 and all('still reported' in x and 'diff:demo:17.1' in x for x in (r1[1], run('status', 'demo')[1])), r1[1] + r2[1]); rm('tools/stages/fixed_before_2026-12-23.tsv')
    setup(); ex(); run('decide', 'demo', 'A02', '--id', 'diff:demo:17.1', *FIX); run('decide', 'demo', 'A02', '--id', 'diff:demo:18.1', *ACC); data(g1='τί ἐστιν νόμος;'); r1 = ex(); r2 = run('record', 'demo', 'A02'); ok('I7 … corrected indeed: it stays on record as fixed', r2[0] == 0 and '"fixed": 1' in r2[1] and 'fixed earlier' in str(items()), r1[1] + r2[1])
    data(); r1 = ex(); r2 = run('record', 'demo', 'A02'); ok('I7 … and the error come back is reported again', r2[0] == 1 and 'diff:demo:17.1' in r2[1] and 'still reports' in r2[1], r1[1] + r2[1])
    # two writers
    par = lambda L: [p.wait() for p in [subprocess.Popen([sys.executable, os.path.join(here, 'stages.py'), *a], env=ENV, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) for a in L]]
    setup(); run('exec', 'demo', 'A08'); LM = ['τίς', 'εἰμί', 'νόμος', 'καλός']; lost = 0
    for k_ in range(3): par([['decide', 'demo', 'A08', '--id', 'lemma:' + l_, '--verdict', 'accepted', '--note', f'n{k_}', '--replace'] for l_ in LM]); x_ = open(os.path.join(T, 'tools/stages/evidence/demo/A08.decisions.tsv'), encoding='utf8').read(); lost += 4 - x_.count(f'\tn{k_}\t')
    ok('H10 four agents decide at the same time: no decision is lost', lost == 0, lost)
    lost = 0
    for k_ in range(3): shutil.rmtree(os.path.join(T, 'tools/stages/journal'), ignore_errors=True); par([['run', 'demo', s_] for s_ in ('A04', 'A07', 'A09', 'A10', 'A11')]); lost += 5 - len(J()['stages'])
    ok('H10 five stages of one work recorded at the same time: all are in the journal', lost == 0, lost)
    # tests of the whole corpus remembered: files outside the repository
    ext = tempfile.mkdtemp(prefix='anagnosis_ext_'); setup(); os.makedirs(os.path.join(T, '_out'), exist_ok=True); r = json.load(open(os.path.join(T, 'tools/stages/registry.json'))); r['stages']['A07']['commands'] = ['python3 tools/whole.py']; w('tools/stages/registry.json', json.dumps(r)); w('tools/whole.py', "import os\nopen(os.environ['ANAGNOSIS_ROOT'] + '/_out/n', 'a').write('x')\n")
    w('tools/names_it.py', f"X = '{ext}/f'; Y = '{ext}/d'\n"); open(ext + '/f', 'w').write('aaaa'); os.mkdir(ext + '/d'); open(ext + '/d/x', 'w').write('aaaa'); cnt = lambda: len(open(os.path.join(T, '_out/n'), encoding='utf8').read()); r7 = lambda: (run('run', 'demo', 'A07'), cnt())[1]
    k1 = [r7(), r7()]; aged(ext + '/f', b'b', 1); k2 = r7(); aged(ext + '/d/x', b'b', 1); k3 = r7(); ok('H11 a file outside, or in a folder outside, changed with its size and date the same → the test runs again', k1 == [1, 1] and (k2, k3) == (2, 3), (k1, k2, k3)); shutil.rmtree(ext); rm('tools/names_it.py'); rm('tools/whole.py')
    # the proof that the tests ran
    all_pass(); w('.gitignore', '_out/\nrep.tsv\n__pycache__/\n'); git('add', '-A'); git('commit', '-qm', 'checked'); HEADT = git('rev-parse', 'HEAD^{tree}'); rep = os.path.join(T, 'rep.tsv')
    def proof(*R, state=(None, None), end=True, extra=()): t0, t1 = (x or HEADT for x in state); w('rep.tsv', ''.join('\t'.join(r_) + '\n' for r_ in R) + (f'#state\t{t0}\t{t1}\tnow\n' if end else '')); return run('gate', '--checks', rep, '--commit', 'HEAD', *extra)
    GOOD_ = ('data', 'passed', '', 'python3 tools/test_data.py', '0', 'now', '1'); NOTRUN = ('data', 'not run', 'no source', 'python3 tools/test_data.py', '2', 'now', '1'); r1 = run('state'); rc, out = run('gate')
    ok('H12 the state is the tree of the commit; the gate alone says that the tests are not proved', r1[1].strip() == HEADT and rc == 0 and 'NOT PROVED' in out, r1[1] + out); rc, out = proof(GOOD_); ok('H12 every required test ran on this state → ok', rc == 0 and 'all 1 required checks ran and passed' in out, out)
    ok('H12 a test missing in the report, failed, not run, an unfinished report, no report → blocked', all(x[0] == 1 and 'tests:' in x[1] for x in (proof(), proof(GOOD_[:1] + ('FAILED', '', GOOD_[3], '1')), proof(NOTRUN), proof(GOOD_, end=False), run('gate', '--checks', rep + 'x'))))
    ok('H12 a command that only names the test (true python3 …, echo …) → not run', all('was not run' in proof((*GOOD_[:3], p_ + GOOD_[3], *GOOD_[4:]))[1] for p_ in ('true ', 'echo ', ': ; ')))
    rc, out = proof(NOTRUN, extra=['--allow-not-run']); ok('H12 GitHub: not run for want of a source is named, not blocked; a failure still is', rc == 0 and 'NOT PROVED' in out and 'no source' in out and proof(GOOD_[:1] + ('FAILED', '', GOOD_[3], '1'), extra=['--allow-not-run'])[0] == 1, out)
    ok('H13 run on another state, or files changed meanwhile → blocked', 'another state' in proof(GOOD_, state=('a' * 40, 'a' * 40))[1] and 'files changed' in proof(GOOD_, state=(HEADT, 'a' * 40))[1]); w('css/x.css', 'x'); r1 = proof(GOOD_); rm('css/x.css'); ok('H13 a file added since → blocked', r1[0] == 1 and 'another state' in r1[1], r1[1])
    w('js/app.js', open(os.path.join(T, 'js/app.js')).read() + '// x\n'); git('update-index', '--assume-unchanged', 'js/app.js'); r1 = proof(GOOD_); git('update-index', '--no-assume-unchanged', 'js/app.js'); git('checkout', 'js/app.js'); ok('H13 a changed file hidden from git status → blocked', r1[0] == 1 and 'another state' in r1[1], r1[1])
    w('tools/check.sh', '#!/bin/bash\n# python3 tools/test_data.py\n'); rc, out = run('gate'); ok('H14 a test only named in a comment of check.sh → blocked', rc == 1 and 'no longer runs tools/test_data.py' in out, out); w('tools/check.sh', 'python3 tools/test_data.py\n'); w('tools/test_new.py', ''); w('tools/verbs/test_more.py', ''); rc, out = run('gate')
    ok('H14 a new test file that check.sh does not run → blocked, without an entry in a list', rc == 1 and 'no longer runs tools/test_new.py' in out and 'no longer runs tools/verbs/test_more.py' in out, out); rm('tools/test_new.py'); rm('tools/verbs/test_more.py')
    # the real check.sh with programs that do nothing: its report satisfies the gate for the real list of tests; one switched off does not
    real = json.load(open(os.path.join(here, 'stages', 'registry.json'), encoding='utf8'))['required_checks']; r = json.load(open(os.path.join(T, 'tools/stages/registry.json'))); r['required_checks'] = real; w('tools/stages/registry.json', json.dumps(r))
    w('bin/python3', f'#!/bin/bash\n[ "$1 $2" = "tools/stages.py state" ] && exec {sys.executable} {here}/stages.py state\nexit 0\n'); os.chmod(os.path.join(T, 'bin/python3'), 0o755); shutil.copy(os.path.join(here, 'check.sh'), os.path.join(T, 'tools/check.sh'))
    def real_run(): git('add', '-A'); git('commit', '-qm', 'check.sh'); p = subprocess.run(['bash', 'tools/check.sh'], cwd=T, env=dict(ENV, PATH=os.path.join(T, 'bin') + ':' + os.environ['PATH'], ANAGNOSIS_CHECK_REPORT=rep), capture_output=True, text=True); return p, run('gate', '--checks', rep, '--commit', 'HEAD')[1]
    p, out = real_run(); ok('H15 the report of the real check.sh proves all tests of the real list', p.returncode == 0 and f'all {len(real)} required checks ran and passed' in out, p.stdout[-300:] + out)
    x_ = open(os.path.join(T, 'tools/check.sh'), encoding='utf8').read().split('\n'); i_ = next(k for k, l in enumerate(x_) if l.startswith('t "decisions"')); x_[i_] = 'if false; then ' + x_[i_] + '; fi'; w('tools/check.sh', '\n'.join(x_)); p, out = real_run()
    ok('H15 a test switched off in check.sh (its name still stands there) → blocked', p.returncode == 0 and 'tools/test_decisions.py was not run' in out and 'no longer runs' not in out, out); shutil.rmtree(os.path.join(T, 'bin')); rm('.gitignore'); rm('rep.tsv'); setup(); git('add', '-A'); git('commit', '-qm', 'after H')
    if '--new' not in sys.argv:
        # ---------- B: basic scenarios ----------
        rc, out = run('gate'); ok('B1 nothing done → blocked (A02 pending)', rc == 1 and 'demo A02' in out and 'PENDING' in out, out)
        res = all_pass(); ok('B0 a fully checked text passes every stage', all(r[0] == 0 for r in res), res); rc, out = run('gate'); ok('B0 gate passes', rc == 0, out)
        c = J()['stages']['A02']['counts']; ok('B0 found = fixed + accepted + unresolved', c == {'found': 2, 'fixed': 0, 'accepted': 2, 'unresolved': 0}, c)
        run('decide', 'demo', 'A02', '--id', 'diff:demo:18.1', '--verdict', 'unresolved', '--note', 'scan unreadable', '--replace'); rc, out = run('record', 'demo', 'A02')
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
        all_pass(); cnt = lambda: len(open(os.path.join(T, '_out/n'), encoding='utf8').read()); r = json.load(open(os.path.join(T, 'tools/stages/registry.json'))); r['stages']['A07']['commands'] = ['python3 tools/whole.py']; w('tools/stages/registry.json', json.dumps(r))
        w('tools/whole.py', "import os, sys\nR = os.environ['ANAGNOSIS_ROOT']; open(R + '/_out/n', 'a').write('x'); sys.exit(not os.path.exists(R + '/tools/ok.flag'))\n"); rs = [run('run', 'demo', 'A07') for _ in range(2)]
        ok('B10b a test of the whole corpus runs once while no file changes', [x[0] for x in rs] == [0, 0] and cnt() == 1, rs); w('data/other.json', '{}'); ok('… a file changed: it runs again', run('run', 'demo', 'A07')[0] == 0 and cnt() == 2); rm('data/other.json')
        run('run', 'demo', 'A07'); k = cnt(); w('index.html', '<script src=js/x.js>'); run('run', 'demo', 'A07'); ok('… also a file of the root (index.html)', cnt() == k + 1, (k, cnt())); rm('index.html')
        ext = os.path.join(tempfile.gettempdir(), f'anagnosis_ext_{os.getpid()}'); w('tools/names_it.py', f"X = '{ext}'\n"); open(ext, 'w').write('a'); run('run', 'demo', 'A07'); k = cnt(); run('run', 'demo', 'A07'); s = cnt() == k; open(ext, 'w').write('bb'); run('run', 'demo', 'A07'); ok('… also a file outside that a program names', s and cnt() == k + 1, (k, cnt())); os.remove(ext); rm('tools/names_it.py')
        rm('tools/ok.flag'); K = cnt(); rs = [run('run', 'demo', 'A07')[0] for _ in range(2)]; ok('… a failed run is never remembered', rs == [1, 1] and cnt() == K + 2, (rs, cnt()))
        w('tools/ok.flag', ''); w('tools/whole.py', "# reads the evidence\nimport os\nopen(os.environ['ANAGNOSIS_ROOT'] + '/_out/n', 'a').write('x')\n"); K = cnt(); [run('run', 'demo', 'A07') for _ in range(2)]; ok('… nor a program that reads the evidence', cnt() == K + 2, cnt()); setup()
        all_pass(); rm('tools/ok.flag'); rc, out = run('run', 'demo', 'A07'); ok('B10 failing automatic check → FAIL, gate blocked', rc == 1 and run('gate')[0] == 1, out)
        rc, out = run('record', 'demo', 'A07'); ok('B10 automatic stage cannot be recorded by hand', rc != 0 and 'automatic' in out, out)
        edit_journal(lambda j: j['stages']['A07'].update(status='PASS')); rc, out = run('gate'); ok('B10 PASS typed into the journal → blocked', rc == 1 and 'A07' in out, out)
        all_pass(); w('tools/check.sh', '# tests removed\n'); rc, out = run('gate'); ok('B10 a test removed from check.sh → blocked', rc == 1 and 'no longer runs' in out, out)
        setup(); run('exec', 'demo', 'A02'); run('decide', 'demo', 'A02', '--id', 'diff:demo:17.1', *ACC); rc, out = run('record', 'demo', 'A02'); rc2, out2 = run('status', 'demo')
        ok('B11 interrupted: IN_PROGRESS, status names the next item', 'IN_PROGRESS' in out and 'diff:demo:18.1' in out2 and '→ next: A02' in out2, out + out2)
        run('decide', 'demo', 'A02', '--id', 'diff:demo:18.1', *ACC); rc, out = run('record', 'demo', 'A02'); ok('B11 resumed → PASS', rc == 0, out)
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
            all(p.get(k) not in (None, '') for k in ('program', 'program_sha', 'cmd', 'run_id')) and p['reports']['demo']['sha'] and os.path.exists(p['reports']['demo']['path']) and p['sources']['print']['sha'] and (p['exit'], p['checked'], p['expected'], p['found']) == (0, 2, 2, 0), p)
        all_pass(); w('tools/stages/evidence/demo/A02.items.tsv', '#id\n'); rc, out = run('record', 'demo', 'A02'); ok('R1 item list emptied after the run → FAIL', rc == 1 and 'not the one the programs wrote' in out, out)
        # ---------- R1b (review 2): the report of the run must be on disk, unchanged, and written by that run ----------
        OUTD = os.path.join(T, '_out'); repf = lambda: J_rc()['producers'][0]['reports']['demo']['path']; J_rc = lambda: json.load(open(os.path.join(T, 'tools/stages/evidence/demo/A02.receipt.json')))
        setup(); run('exec', 'demo', 'A02'); run('decide', 'demo', 'A02', '--id', 'diff:demo:17.1', *ACC); run('decide', 'demo', 'A02', '--id', 'diff:demo:18.1', *ACC); old_report = open(repf()).read()
        open(repf(), 'w').write('CHECKED\t2\n'); rc, out = run('record', 'demo', 'A02'); ok('R1b report altered after the run → FAIL', rc == 1 and 'not the one the run wrote' in out, out)
        open(repf(), 'w').write(old_report); ok('R1b … and with the untouched report → PASS', run('record', 'demo', 'A02')[0] == 0)
        os.remove(repf()); rc, out = run('record', 'demo', 'A02'); ok('R1b report missing when the result is confirmed → BLOCKED', rc == 1 and 'BLOCKED' in out and 'missing' in out, out)
        setup(); run('exec', 'demo', 'A02'); run('decide', 'demo', 'A02', '--id', 'diff:demo:17.1', *FIX); run('decide', 'demo', 'A02', '--id', 'diff:demo:18.1', *ACC); keep = (open(os.path.join(T, 'tools/stages/evidence/demo/A02.receipt.json')).read(), open(os.path.join(T, 'tools/stages/evidence/demo/A02.items.tsv')).read())
        data(g2='καλὸς.'); run('exec', 'demo', 'A02'); w('tools/stages/evidence/demo/A02.receipt.json', keep[0]); w('tools/stages/evidence/demo/A02.items.tsv', keep[1]); data(); rc, out = run('record', 'demo', 'A02')
        ok('R1b receipt of an earlier run put back over a newer run → refused', rc == 1 and 'another run' in out, out)
        # ---------- R2: old decisions do not cover new data ----------
        all_pass(one=ACC); data(g2='καλὸς.'); rc, out = run('record', 'demo', 'A02'); ok('R2 data changed, record again with the old evidence → refused (STALE)', rc == 1 and 'STALE' in out, out)
        rc, out = run('exec', 'demo', 'A02'); rc2, out2 = run('record', 'demo', 'A02')
        ok('R2 after a new run: the decision for the unchanged section stands, the changed one is open', 'IN_PROGRESS' in out2 and '1 of 2' in out2 and 'diff:demo:18.1' in out2 and 'no longer apply' in out2, out + out2)
        run('decide', 'demo', 'A02', '--id', 'diff:demo:18.1', *ACC); rc, out = run('record', 'demo', 'A02'); ok('R2 … and one new decision completes it (incremental)', rc == 0, out)
        rc, out = run('decide', 'demo', 'A02', '--id', 'diff:demo:18.1', '--verdict', 'fixed', '--ref', 'tools/text_corrections.tsv:demo|99.9|nothing', '--replace'); ok('R2 "fixed" with a reference to a line that does not exist → refused', rc != 0 and 'refused' in out, out)
        rc, out = run('decide', 'demo', 'A02', '--id', 'diff:demo:18.1', '--verdict', 'fixed', '--ref', '/etc/passwd:root', '--replace'); ok('R2 reference outside the repository → refused', rc != 0, out)
        fp = [l.split('\t')[2] for l in open(os.path.join(T, 'tools/stages/evidence/demo/A02.items.tsv')) if l.startswith('diff:demo:18.1')][0]
        open(os.path.join(T, 'tools/stages/evidence/demo/A02.decisions.tsv'), 'a').write(f'diff:demo:18.1\tfixed\ttools/nothing.tsv:x\t\t{fp}\n'); rc, out = run('record', 'demo', 'A02')
        ok('R2 hand-written second, contradicting decision → FAIL', rc == 1 and 'more than one decision' in out, out)
        all_pass(one=FIX); data(g1='τί ἐστιν νόμος;', W=[['τί', 0, 0], ['ἐστιν', 1, 1], ['νόμος', 2, 2], ['καλός', 3, 3]]); rc, out = run('exec', 'demo', 'A02'); rc2, out2 = run('record', 'demo', 'A02')
        ok('R2 a corrected difference disappears from the report but stays counted as fixed', rc2 == 0 and J()['stages']['A02']['counts'] == {'found': 2, 'fixed': 1, 'accepted': 1, 'unresolved': 0} and 'found 1' in out, out + out2)
        rc, out = run('decide', 'demo', 'A02', '--id', 'diff:demo:17.1', *ACC); ok('R2 deciding an item twice → refused without --replace', rc != 0 and 'already decided' in out, out)
        tsv = os.path.join(T, 'dec.tsv'); wt = lambda t: open(tsv, 'w', encoding='utf8').write(t)
        wt('diff:demo:17.1\taccepted\t\treason\ndiff:demo:99.9\taccepted\t\treason\n'); rc, out = run('decide', 'demo', 'A02', '--file', tsv, '--replace'); ok('R2 a file of decisions with an unknown item → nothing written', rc != 0 and 'nothing written' in out, out)
        wt('diff:demo:17.1\taccepted\t\t\n'); rc, out = run('decide', 'demo', 'A02', '--file', tsv, '--replace'); ok('R2 a file of decisions without a reason → refused', rc != 0 and 'no reason' in out, out)
        wt('diff:demo:17.1\tfixed\ttools/text_corrections.tsv:demo|99.9|nothing\tx\n'); rc, out = run('decide', 'demo', 'A02', '--file', tsv, '--replace'); ok('R2 a file of decisions with a reference to no line → refused', rc != 0 and 'reference' in out, out)
        # ---------- X: a work in several books, stages of a profile, runs taken over (Dec 22, 2026) ----------
        setup(); rm('data/demo.json'); G = {'1': ('τί ἐστι νόμος;', 'καλός.'), '2': (G1, 'καλόν.'), '10': ('τί ἐστιν νόμος;', 'καλός.')}     # against the print: 2, 1 and 1 differences
        [data(*G[b], name=f'demo-{b}') for b in G]; CNT = os.path.join(T, 'runs.log'); w('tools/cmp.py', CMP + f"open({CNT!r}, 'a').write(name + chr(10))\n")
        def runs(): x = open(CNT).read().split() if os.path.exists(CNT) else []; os.path.exists(CNT) and os.remove(CNT); return x
        r = REG(); r['reuse'] = {'tools/cmp.py': {'data': ['pages']}}; w('tools/stages/registry.json', json.dumps(r)); X2 = lambda *a: run('exec', 'demo', 'A02', *a)
        rc, out = X2('--book', '1'); ok('X1 one book run: the stage is open and names the books not run', rc == 0 and 'IN_PROGRESS' in out and 'not run yet for demo-2, demo-10' in out and runs() == ['demo-1'], out)
        run('decide', 'demo', 'A02', '--match', 'diff:demo-1:*', *ACC); rc, out = run('record', 'demo', 'A02'); ok('X1 every item of one book decided → still not PASS', rc == 1 and 'IN_PROGRESS' in out, out)
        rc, out = run('gate'); ok('X1 … and the gate stays closed', rc == 1 and 'demo A02' in out, out)
        rc, out = X2('--book', '2,10'); R2 = runs(); ok('X2 the other books: book 1 is taken over, its decisions stand', R2 == ['demo-2', 'demo-10'] and 'not run' not in out and '1 of 3 taken over' in out and '2 of 4 items not decided' in out, (R2, out))
        rc, out = X2('--book', '3'); ok('X2 a book the work does not have → refused', rc != 0 and 'no book' in out, out)
        run('decide', 'demo', 'A02', '--match', 'diff:demo-2:*', *ACC); run('decide', 'demo', 'A02', '--match', 'diff:demo-10:*', *ACC); rc, out = run('record', 'demo', 'A02'); ok('X2 all books run and decided → PASS', rc == 0, out)
        rc, out = X2(); ok('X3 nothing changed: no program runs', runs() == [] and '3 of 3 taken over' in out and 'PASS' in out, out)
        rc, out = X2('--fresh'); ok('X3 --fresh runs all', runs() == ['demo-1', 'demo-2', 'demo-10'], out)
        data(G1, 'καλόν!', name='demo-2'); rc, out = X2(); ok('X4 one book changed: only that book runs, only its item is open', runs() == ['demo-2'] and 'IN_PROGRESS' in out and '1 of 5 items not decided' in out and 'demo-1:' not in out.split('next:')[-1], out)
        data(*G['2'], name='demo-2'); rc, out = X2(); run('record', 'demo', 'A02'); runs()
        rep = os.path.join(json.load(open(os.path.join(T, 'tools/stages/evidence/demo/A02.receipt.json')))['producers'][0]['reports']['demo-1']['path']); keep = open(rep).read(); open(rep, 'a').write('x')
        os.rename(os.path.join(T, 'tools/stages/journal'), os.path.join(T, 'j_')); rc, out = X2(); ok('X5 an altered report of an unrecorded stage is not taken over', runs() == ['demo-1'], out); shutil.rmtree(os.path.join(T, 'j_'))
        run('record', 'demo', 'A02'); shutil.rmtree(os.path.join(T, '_out')); rc, out = X2(); ok('X6 reports gone (another machine), stage recorded as PASS: taken over', runs() == [] and rc == 0 and 'PASS' in out, out)
        rc, out = run('record', 'demo', 'A02'); ok('X6 … and it can be recorded', rc == 0, out)
        shutil.rmtree(os.path.join(T, 'tools/stages/journal')); shutil.rmtree(os.path.join(T, '_out'), ignore_errors=True); w('tools/stages/evidence/demo/A02.receipt.json', open(os.path.join(T, 'tools/stages/evidence/demo/A02.receipt.json')).read().replace('"confirmed"', '"x"')); rc, out = X2()
        ok('X6 reports gone and the stage not recorded: everything runs again', len(runs()) == 3, out)
        run('record', 'demo', 'A02'); w('tools/cmp.py', CMP + f"open({CNT!r}, 'a').write(name + chr(10))  # new version\n"); rc, out = X2(); ok('X7 the program changed → runs again', len(runs()) == 3, out)
        source(s1='τί ἐστιν νόμος'); run('pin', 'print'); rc, out = X2(); ok('X7 the source changed → runs again', len(runs()) == 3, out); source()
        r['reuse'] = {}; w('tools/stages/registry.json', json.dumps(r)); run('pin', 'print'); X2(); runs(); X2(); ok('X7 a program the registry does not describe is never taken over', len(runs()) == 3)
        [rm(f'data/demo-{b}.json') for b in G]; setup(); r = REG(); r['profiles']['plato'] = {'stages': {'A05': {'title': 'cuts', 'producers': [{'name': 'cmp', 'program': 'tools/cmp.py', 'cmd': 'python3 tools/cmp.py {src:print} {work}', 'sources': ['print'], 'parser': 'generic'}]}}}; w('tools/stages/registry.json', json.dumps(r))
        rc, out = run('exec', 'demo', 'A05'); ok('X8 a profile replaces the programs of a stage', 'cmp exit 0' in out and 'spk' not in out, out)
        # ---------- R3: legacy texts ----------
        all_pass('legacy'); shutil.rmtree(os.path.join(T, 'tools/stages/journal')); shutil.rmtree(os.path.join(T, 'tools/stages/evidence')); rc, out = run('gate'); ok('R3 unchanged legacy text: not blocked, nothing credited', rc == 0 and '0 changed legacy' in out, out)
        w('css/style.css', 'body{color:red}'); w('js/app.js', "const TEXTS = [\n  { id: 'demo', file: 'data/demo.json' },\n];\n// new design code\n"); ok('R3 design change → no philological re-check', run('gate')[0] == 0)
        data(g2='καλόν.'); rc, out = run('gate'); ok('R3 content of a legacy text changed → blocked for the stages that cover it', rc == 1 and 'A02' in out and 'A04' in out and 'A05' not in out and 'A08' not in out, out)
        rc, out = run('exec', 'demo', 'A02'); it = [l for l in open(os.path.join(T, 'tools/stages/evidence/demo/A02.items.tsv')) if not l.startswith('#')]
        ok('R3 only the changed section is listed for review', rc == 0 and len(it) == 1 and it[0].startswith('chg:greek:18.1:') and '[delta]' in out, out + str(it))
        run('decide', 'demo', 'A02', '--match', 'chg:*', '--verdict', 'accepted', '--note', 'corrected to the reading of the print, p. 18'); r1 = run('record', 'demo', 'A02'); r2 = run('run', 'demo', 'A04'); rc, out = run('gate')
        ok('R3 change reviewed + automatic stage rerun → publishable', r1[0] == 0 and r2[0] == 0 and rc == 0 and '1 changed legacy' in out, str(r1) + out)
        data(g2='καλή.'); rc, out = run('gate'); ok('R3 a further change → blocked again', rc == 1 and 'A02' in out, out)
        all_pass('legacy'); shutil.rmtree(os.path.join(T, 'tools/stages/journal')); shutil.rmtree(os.path.join(T, 'tools/stages/evidence')); data(g2='καλή.'); rc, out = run('exec', 'demo', 'A02'); it = [l.split('\t')[0] for l in open(os.path.join(T, 'tools/stages/evidence/demo/A02.items.tsv')) if not l.startswith('#')]
        ok('R3b delta: the comparison program runs on the changed text and its finding in the changed section is listed', 'cmp exit 0, checked 2/2' in out and 'diff:demo:18.1' in it and any(i.startswith('chg:greek:18.1') for i in it) and 'diff:demo:17.1' not in it, out + str(it))
        os.rename(os.path.join(T, 'src/print.txt'), os.path.join(T, 'src/away.txt')); rc, out = run('exec', 'demo', 'A02'); rc2, out2 = run('gate'); ok('R3b delta without the source → BLOCKED, gate blocked', rc == 1 and 'BLOCKED' in out and 'source print' in out and rc2 == 1, out + out2)
        os.rename(os.path.join(T, 'src/away.txt'), os.path.join(T, 'src/print.txt')); w('tools/crash.flag', ''); rc, out = run('exec', 'demo', 'A02'); ok('R3b delta with a failing program → FAIL', rc == 1 and 'exit code 3' in out, out); rm('tools/crash.flag')
        all_pass('legacy'); shutil.rmtree(os.path.join(T, 'tools/stages/journal')); shutil.rmtree(os.path.join(T, 'tools/stages/evidence')); data(PC={'1': 'x'}); rc, out = run('gate'); r2 = run('run', 'demo', 'A10')
        ok('R3b legacy: a changed preposition mark requires the syntax stage, which finds the bad value', rc == 1 and 'A10' in out and 'A02' not in out and r2[0] == 1 and 'preposition mark' in r2[1], out + r2[1])
        all_pass('legacy'); shutil.rmtree(os.path.join(T, 'tools/stages/journal')); shutil.rmtree(os.path.join(T, 'tools/stages/evidence')); data(g2='καλή.'); run('exec', 'demo', 'A02')
        run('decide', 'demo', 'A02', '--match', '*', '--verdict', 'accepted', '--note', 'read on the page'); r1 = run('record', 'demo', 'A02'); s1 = [l for l in run('status', 'demo')[1].split('\n') if ' A02 ' in l]
        w('tools/cmp.py', CMP + '# another algorithm\n'); s2 = [l for l in run('status', 'demo')[1].split('\n') if ' A02 ' in l]; rc, out = run('gate')
        ok('R3c legacy: the review of a changed text goes stale when the comparison program changes (no exemption for legacy texts)', r1[0] == 0 and 'PASS' in s1[0] and 'STALE' in s2[0] and 'tools/cmp.py' in s2[0] and rc == 1 and 'A02' in out, str(r1) + str(s1) + str(s2) + out)
        w('tools/cmp.py', CMP)
        w('data/extra.json', open(os.path.join(T, 'data/demo.json')).read()); w('js/app.js', "  { id: 'demo', file: 'data/demo.json' },\n  { id: 'extra', file: 'data/extra.json' },\n"); w('tools/stages/works.tsv', 'demo|plato|legacy|\nextra|plato|legacy|\n')
        rc, out = run('gate'); ok('R3 a new text declared legacy → blocked (not in the repository at the cutoff)', rc == 1 and 'extra: listed as legacy' in out, out); rm('data/extra.json')
        # ---------- R4: what makes a check stale, and what does not ----------
        all_pass(); w('tools/cmp.py', CMP + '# another algorithm\n'); rc, out = run('gate'); ok('R4 comparison program changed → its stage stale, the others untouched', rc == 1 and 'A02' in out and 'tools/cmp.py' in out and not any(x in out for x in ('A04', 'A05', 'A08', 'A09')), out)
        all_pass(); REG(a02_extra={'depends': ['greek'], 'rules': ['tools/text_corrections.tsv'], 'note': 'rule changed'}); rc, out = run('gate'); ok('R4 rules of the stage changed in the registry → only that stage stale', rc == 1 and 'A02' in out and 'stage definition' in out and 'A05' not in out, out)
        all_pass(); open(os.path.join(T, 'tools/text_corrections.tsv'), 'a').write('other|2.2|γ|δ\n'); ok("R4 another text's line in the rule file → nothing stale", run('gate')[0] == 0)
        open(os.path.join(T, 'tools/text_corrections.tsv'), 'a').write('demo|18.1|καλός|καλόν\n'); rc, out = run('gate'); ok("R4 this text's lines in the rule file changed → stale", rc == 1 and 'A02' in out and 'rule files' in out, out)
        all_pass(); source('τί ἐστιν νόμος;', 'καλὸν.'); rc, out = run('exec', 'demo', 'A02'); ok('R4 external corpus changed → not run silently: BLOCKED until the new version is accepted', rc == 1 and 'not the pinned version' in out, out)
        all_pass(); source('τί ἐστιν νόμος;', 'καλὸν.'); run('pin', 'print'); rc, out = run('gate'); ok('R4 new corpus version pinned → the stage that used the old one is stale', rc == 1 and 'A02' in out and 'external source' in out and 'A05' not in out, out)
        # ---------- P: which version of a source a run was made with ----------
        pin = lambda: json.load(open(os.path.join(T, 'tools/stages/sources.json')))['print'].get('pin')
        setup(); w('tools/crash.flag', ''); run('exec', 'demo', 'A02'); ok('P1 a failed run pins nothing', pin() is None, pin()); rm('tools/crash.flag'); run('exec', 'demo', 'A02'); ok('P1 a successful run pins the version', bool(pin()), pin())
        setup(); w('tools/stages/sources.json', json.dumps({'print': {'env': 'P2SRC', 'path': '/nowhere/{f}', 'files': {'demo': 'print.txt'}}})); ENV['P2SRC'] = os.path.join(T, 'src'); rc, out = run('exec', 'demo', 'A02'); del ENV['P2SRC']; ok('P2 the environment names the folder: the file of the work is looked for in it', rc == 0 and 'exit 0' in out, out)
        setup(); rm('data/demo.json'); [data(name=f'demo-{b}') for b in (1, 2)]; run('exec', 'demo', 'A02'); [run('decide', 'demo', 'A02', '--match', f'diff:demo-{b}:*', *ACC) for b in (1, 2)]; rc, out = run('record', 'demo', 'A02'); a = run('status', 'demo')[1]
        source(s1='τί ἐστιν νόμος'); run('pin', 'print'); b = run('status', 'demo')[1]; ok('P3 a work in several files: another version of the source pinned → stale', rc == 0 and 'A02 PASS' in a and 'A02 STALE' in b and 'external source' in b, a + b); [rm(f'data/demo-{b}.json') for b in (1, 2)]
        # an analyser rebuilt from source has another hash: accepted for one work at a time, never for all
        all_pass(); a = json.load(open(os.path.join(T, 'tools/stages/sources.json'))); a['print']['per_work'] = True; w('tools/stages/sources.json', json.dumps(a)); old = pin()['*']; j = J()
        data(name='other'); w('tools/stages/works.tsv', 'demo|plato|managed|\nother|plato|managed|\n'); source(s1='τί ἐστιν νόμος'); rc, out = run('exec', 'other', 'A02'); ok('P4 another build of an analyser → a new work is blocked and told how to accept it for itself', rc == 1 and 'pin print other' in out, out)
        run('pin', 'print', 'other'); ok('P4 accepted for this work only', pin()['*'] == old and pin().get('other') not in (None, old), pin()); rc, out = run('exec', 'other', 'A02'); ok('P4 now it runs', 'exit 0' in out, out)
        rc, out = run('status', 'demo'); ok('P4 the record of the first work stands: it was made with the old build', 'A02 PASS' in out, out); rc, out = run('pin', 'print'); ok('P4 accepting it for all works at once is refused', rc != 0 and pin()['*'] == old, out); rm('data/other.json')
        all_pass(); source(s1='τί ἐστιν νόμος'); rc, out = run('exec', 'demo', 'A02'); g = run('status', 'demo')[1]; ok('P5 exec without the pinned version: blocked, but the valid record of unchanged data is not destroyed', rc == 1 and 'BLOCKED' in out and 'A02 PASS' in g, out + g)
        data(g2='καλόν!'); rc, out = run('exec', 'demo', 'A02'); ok('P5 after a change of the data the block counts', rc == 1 and run('gate')[0] == 1 and 'A02 PASS' not in run('status', 'demo')[1], out)
        # ---------- T: A05, the translation read beside the Greek: whole at first, later what changed and its context ----------
        def tread(*a): p = subprocess.run([sys.executable, os.path.join(here, 'tr_read.py'), *a], env=ENV, capture_output=True, text=True); return p.returncode, p.stdout + p.stderr
        def reading(state='managed'): setup(state); r = REG(git('rev-parse', 'HEAD') if state == 'legacy' else None); r['stages']['A05']['builtin'] = ['tr_read']; w('tools/stages/registry.json', json.dumps(r))
        rd = lambda x, by='main-ai': (w('src/r.tsv', x), tread('record', 'demo', 'en', os.path.join(T, 'src/r.tsv'), '--by', by))[1]; TR = {'en': {'17a': 'What is law?', '18a': 'Fine.'}}
        reading(); rc, out = run('exec', 'demo', 'A05'); ok('T1 the program finds nothing, nobody read the translation → FAIL', rc == 1 and '2 of 2 sections never read' in out, out)
        rd('17.1\tok\n'); rc, out = run('exec', 'demo', 'A05'); ok('T2 half of it read → still open', rc == 1 and '1 of 2 sections never read' in out, out)
        ok('T3 an unknown section, an error without a note, an unknown reader → refused', rd('99.1\tok\n')[0] and rd('18.1\terror\n')[0] and rd('18.1\tok\n', 'somebody')[0]); rd('18.1\terror\tthe sense is reversed\n'); rc, out = run('exec', 'demo', 'A05'); ok('T3 an error found → open until corrected and read again', rc == 1 and 'error still open' in out, out)
        rd('18.1\tok\n'); rc, out = run('exec', 'demo', 'A05'); r2 = run('record', 'demo', 'A05'); ok('T4 every section read → PASS', rc == 0 and r2[0] == 0, out + r2[1])
        data(tr={'en': {'17a': 'What is law?', '18a': 'Beautiful.'}}); rc, out = run('exec', 'demo', 'A05'); ok('T5 one section changed (the Greek sentence before it is complete): only that one is to be read again', rc == 1 and '1 of 2 sections changed' in out and ': 18.1' in out, out)
        reading(); data(g1='τί ἐστι νόμος,', tr=TR); rd('17.1\tok\n18.1\tok\n'); data(g1='τί ἐστι νόμος,', tr={'en': {'17a': 'What is law?', '18a': 'Beautiful.'}}); rc, out = run('exec', 'demo', 'A05'); ok('T6 the Greek sentence runs over the border: the neighbour is read again too', '2 of 2 sections changed' in out, out)
        reading(); rd('17.1\tok\n18.1\tok\n'); d_ = json.load(open(os.path.join(T, 'data/demo.json'))); d_['W'][0][1] = 1; w('data/demo.json', json.dumps(d_, ensure_ascii=False)); rc, out = run('exec', 'demo', 'A05'); ok('T7 a card changed: the reading stands', rc == 0, out)
        reading(); git('add', '-A'); git('commit', '-qm', 'legacy with the reading rule'); reading('legacy'); data(tr={'en': {'17a': 'What is law?', '18a': 'Beautiful.'}}); rc, out = run('exec', 'demo', 'A05')
        ok('T8 a published text not yet checked in full: one changed section asks for its own review, not for the whole translation', 'IN_PROGRESS' in out and 'never read' not in out and '[delta]' in out, out); rc, out = run('exec', 'demo', 'A05', '--full'); ok('T8 its first full check asks for the whole', rc == 1 and '2 of 2 sections never read' in out, out)
        # packages for agents: a sheet holds only what is not proved; an answer is taken only whole, and only for the text the sheet shows
        reading(); rd('17.1\tok\n'); sh = os.path.join(T, 'src/sheets'); r1 = tread('pack', sh, 'demo', 'en', '--size', '1'); F = sorted(os.listdir(sh)) if os.path.isdir(sh) else []; tx = open(os.path.join(sh, F[0]), encoding='utf8').read() if F else ''
        ok('T30 pack: only the section without proof, its neighbour as context', r1[0] == 0 and len(F) == 1 and tx.count('### ') == 1 and '### demo|en|18.1' in tx and 'CONTEXT 17.1' in tx, r1[1] + tx)
        tk = lambda x: (w('src/a.tsv', x + 'CODE\t' + re.search(r'^CODE of this sheet: (\w+)', open(os.path.join(sh, F[0]), encoding='utf8').read(), re.M)[1] + '\n' if F else x), tread('take', os.path.join(sh, F[0]) if F else sh, os.path.join(T, 'src/a.tsv'), '--by', 'agent'))[1]
        r1 = tk(''); r2 = tk('demo|en|17.1\tok\tnone\t\n'); r3 = tk('demo|en|18.1\tok\tnone\t\ndemo|en|18.1\tok\tnone\t\n'); r4 = tk('demo|en|18.1\tok\n'); ok('T31 an answer with a section missing, foreign, twice, or without the small words → refused, nothing written', r1[0] and r2[0] and r3[0] and r4[0] and '1 of 2 sections never read' in run('exec', 'demo', 'A05')[1], r1[1] + r2[1] + r3[1] + r4[1])
        data(tr={'en': {'17a': 'What is law?', '18a': 'Beautiful.'}}); r1 = tk('demo|en|18.1\tok\tnone\t\n'); ok('T32 the text changed after the sheet was written → refused', r1[0] != 0 and 'changed' in r1[1], r1[1])
        data(tr=TR); r1 = tk('demo|en|18.1\terror\tnone\tκαλόν: "fine" is too weak\n'); rc, out = run('exec', 'demo', 'A05'); ok('T33 a finding is taken as an open error', r1[0] == 0 and rc == 1 and 'error still open' in out, r1[1] + out); r1 = tk('demo|en|18.1\tok\tnone\t\n'); rc, out = run('exec', 'demo', 'A05'); ok('T33 … and read again as right → complete', r1[0] == 0 and rc == 0, r1[1] + out)
        # cuts are not the sense; earlier proof is taken over only for the same text; a work published before the rule is PARTIAL, never PASS
        def before(): reg_ = json.load(open(os.path.join(T, 'tools/stages/registry.json'), encoding='utf8')); reg_['sense_reading'] = {'published_before': {'demo': ['en']}}; w('tools/stages/registry.json', json.dumps(reg_))
        reading(); w('src/r.tsv', '18.1\tok\n'); r1 = tread('record', 'demo', 'en', os.path.join(T, 'src/r.tsv'), '--by', 'agent', '--scope', 'cut'); rc, out = run('exec', 'demo', 'A05'); cov = tread('coverage')[1]
        ok('T9 every cut read: the sense is still "never read"', r1[0] == 0 and rc == 1 and '2 of 2 sections never read' in out and '1 of 1' in cov and '0 of 2' in cov, r1[1] + out + cov)
        before(); rc, out = run('exec', 'demo', 'A05'); r2 = run('record', 'demo', 'A05'); st_ = run('status', 'demo')[1]; ok('T10 published before the rule: PARTIAL with the number left, not PASS', rc == 0 and 'PARTIAL' in r2[1] and '0 of 2 sections' in r2[1] and 'A05 PARTIAL' in st_ and 'A05 PASS' not in st_, out + r2[1] + st_); g_ = run('gate')[1]; ok('T10 … and the gate names it', 'not complete' in g_ and 'demo A05: sense read beside the Greek: 0 of 2' in g_, g_)
        rd('17.1\tok\n18.1\terror\tthe sense is reversed\n'); rc, out = run('exec', 'demo', 'A05'); ok('T11 published before the rule: an error found keeps the stage open all the same', rc == 1 and 'error still open' in out, out)
        rd('18.1\tok\n'); run('exec', 'demo', 'A05'); r2 = run('record', 'demo', 'A05'); ok('T12 … and when all is read it is PASS', 'PASS' in r2[1] and 'PARTIAL' not in r2[1], r2[1])
        reading(); w('src/ev.md', 'demo\ten\t17.1\tsense\tok\ndemo\ten\t18a\tsense\tok\n'); git('add', '-A'); git('commit', '-qm', 'read here'); at = git('rev-parse', 'HEAD'); at = at if isinstance(at, str) else at.stdout.strip(); w('src/i.tsv', 'demo\ten\t17.1\tsense\ndemo\ten\t18a\tsense\n'); imp = lambda by='ai', date=datetime.date.today().isoformat(): tread('import', os.path.join(T, 'src/i.tsv'), '--by', by, '--date', date, '--evidence', 'src/ev.md', '--at', at)
        data(tr={'en': {'17a': 'What is law?', '18a': 'Beautiful.'}}); r1 = imp(); r2 = imp(); ok('T13 earlier proof: taken over for the unchanged section only, and once', '1 of 2 taken over' in r1[1] and '18.1' in r1[1] and '0 of 2 taken over' in r2[1], r1[1] + r2[1]); ok('T13 nobody signs for a person', imp('human:X')[0] != 0)
        ok('T14 a text younger than its reading, or evidence that was not there → refused', imp(date='2020-01-01')[0] != 0 and tread('import', os.path.join(T, 'src/i.tsv'), '--by', 'ai', '--date', '2099-01-01', '--evidence', 'src/i.tsv', '--at', at)[0] != 0)
        # only the changes of a published text reviewed: PARTIAL, not PASS; an open error stops it, also where nothing else is asked for
        reading(); git('add', '-A'); git('commit', '-qm', 'legacy with the reading rule 2'); reading('legacy'); before(); run('exec', 'demo', 'A05', '--full'); r0 = run('record', 'demo', 'A05'); run('exec', 'demo', 'A05'); r1 = run('record', 'demo', 'A05'); ok('T15 --full, then a run without it: still PARTIAL', 'PARTIAL' in r0[1] and 'PARTIAL' in r1[1], r0[1] + r1[1])
        rd('18.1\terror\tthe sense is reversed\n'); rc, out = run('exec', 'demo', 'A05'); g_ = run('gate'); ok('T16 an open error stops a published text, unchanged as it is', 'error still open' in out and g_[0] == 1 and 'error still open' in g_[1], out + g_[1])
        reading(); before(); rd('17.1\tok\n18.1\tok\n'); data(tr={'en': {'17a': 'What is law?', '18a': 'Beautiful.'}}); rc, out = run('exec', 'demo', 'A05'); ok('T17 published before the rule: a section read and changed since is asked for', rc == 1 and 'changed since it was read' in out, out)
        reading(); before(); data(tr={'en': {'17a': 'What is law?', '18a': 'Fine.'}, 'ru': {'17a': 'Что есть закон?', '18a': 'Прекрасно.'}}); rc, out = run('exec', 'demo', 'A05'); ok('T18 a new translation of an old work must be read', rc == 1 and 'demo ru: 2 of 2 sections never read' in out, out)
        reading(); before(); w('src/r.tsv', '18.1\terror\tcut one word late\n'); tread('record', 'demo', 'en', os.path.join(T, 'src/r.tsv'), '--by', 'agent', '--scope', 'cut'); rc, out = run('exec', 'demo', 'A05'); ok('T19 an open error of a cut counts too', rc == 1 and 'error still open' in out, out)
        # a review of changes recorded half-way must not wipe out the record that says since when changes are asked for
        published_ = git('rev-parse', 'HEAD'); setup('legacy'); REG(published_ if isinstance(published_, str) else published_.stdout.strip()); data(tr={'en': {'17a': 'What is law?', '18a': 'One.'}}); run('exec', 'demo', 'A05'); run('decide', 'demo', 'A05', '--match', 'chg:*', '--verdict', 'accepted', '--note', 'read'); r1 = run('record', 'demo', 'A05')
        data(tr={'en': {'17a': 'What is law?', '18a': 'Two.'}}); run('exec', 'demo', 'A05'); j0 = open(os.path.join(T, 'tools/stages/journal/demo.json'), encoding='utf8').read(); r2 = run('record', 'demo', 'A05'); ok('T29 half-way: said so, the good record stays', r1[0] == 0 and r2[0] == 1 and 'Not recorded' in r2[1] and j0 == open(os.path.join(T, 'tools/stages/journal/demo.json'), encoding='utf8').read(), r1[1] + r2[1])
        # what stops a publication in a work published before the rule (the owner, Dec 22, 2026): measured against the published state
        def published(state='legacy'):
            reading(); git('add', '-A'); git('commit', '-qm', 'published'); ref = git('rev-parse', 'HEAD'); ref = ref if isinstance(ref, str) else ref.stdout.strip(); reading(state); before(); reg_ = json.load(open(os.path.join(T, 'tools/stages/registry.json'), encoding='utf8')); reg_['sense_reading']['published_at'] = ref; w('tools/stages/registry.json', json.dumps(reg_))
        a05 = lambda: [l for l in run('gate')[1].split('\n') if 'demo A05' in l]; stops = lambda what: any(what in l for l in a05())
        for state in ('legacy', 'managed'):
            published(state); ok(f'T20 {state}: nothing changed → nothing of the reading stops it', not any('not read' in l or 'open' in l or 'out of date' in l for l in a05()), a05())
            data(tr={'en': {'17a': 'What is law?', '18a': 'Beautiful.'}}); ok(f'T21 {state}: words of a translation changed and not read → stopped, only that section', stops('en: 1 sections with changed words not read for their sense: 18.1'), a05()); rc, out = run('exec', 'demo', 'A05'); ok(f'T21 {state}: the stage says so too', rc == 1 and 'changed words not read' in out, out)
            w('src/r.tsv', '18.1\tok\n'); tread('record', 'demo', 'en', os.path.join(T, 'src/r.tsv'), '--by', 'agent', '--scope', 'cut'); ok(f'T22 {state}: reading the cut is no reading of the changed words', stops('changed words not read')); rd('18.1\tok\n'); ok(f'T22 {state}: read for the sense → free', not stops('changed words not read'), a05())
            data(tr={'en': {'17a': 'What is law?', '18a': 'Splendid.'}}); ok(f'T23 {state}: read, then changed again → the proof is out of date', stops('the proof is out of date'), a05())
            published(state); data(tr={'en': {'17a': 'What is', '18a': 'law? Fine.'}}); ok(f'T24 {state}: a cut moved, the words the same → its own rule, no reading for the sense asked', stops('en: 1 cuts moved and not read (scope cut): 18.1') and not stops('changed words'), a05())
            tread('record', 'demo', 'en', os.path.join(T, 'src/r.tsv'), '--by', 'agent', '--scope', 'cut'); ok(f'T24 {state}: the moved cut read → free', not stops('cuts moved'), a05())
            published(state); data(tr={'en': {'17a': 'What is law?', '18a': 'Fine.'}, 'ru': {'17a': 'Что есть закон?', '18a': 'Прекрасно.'}}); ok(f'T25 {state}: a new translation not read → stopped', stops('ru: 2 sections of a new translation not read'), a05())
            published(state); rd('18.1\terror\twrong\n'); ok(f'T26 {state}: an error found and not corrected → stopped', stops('error still open'), a05())
        published(); w('tools/stages/tr_scans.tsv', 'Demo en|A. Translator, 1900|archive.org demo_scan-1|leaf = page|\n'); w('src/r.tsv', '18.1\ttranslator\t\n'); r1 = tread('record', 'demo', 'en', os.path.join(T, 'src/r.tsv'), '--by', 'agent'); w('src/r.tsv', '18.1\ttranslator\tkind: omission; page: archive.org demo_scan-1 n7; καλόν left out\n'); r2 = tread('record', 'demo', 'en', os.path.join(T, 'src/r.tsv'), '--by', 'agent')
        ok('T27 the translator\'s own deviation: needs its note, counts as read', r1[0] != 0 and r2[0] == 0 and '1 read' in tread('status', 'demo', 'en')[1], r1[1] + r2[1]); data(tr={'en': {'17a': 'What is law?', '18a': 'Fine.'}, 'ka': {'17a': 'ა?', '18a': 'ბ.'}}); r3 = tread('record', 'demo', 'ka', os.path.join(T, 'src/r.tsv'), '--by', 'agent'); ok('T27 in a translation of this site it is an error, not a decision of a translator', r3[0] != 0 and 'translation of this site' in r3[1], r3[1])
        setup(); r_ = REG(None); r_['stages']['A05']['builtin'] = ['tr_read']; w('tools/stages/registry.json', json.dumps(r_)); ok('T28 a new work, not named among the published ones, stands or falls with the whole reading', run('exec', 'demo', 'A05')[0] == 1 and 'never read' in run('status', 'demo')[1])
        # ---------- S: a shallow clone ----------
        setup('legacy'); REG('0123abc'); shutil.rmtree(os.path.join(T, '_out'), ignore_errors=True); rc, out = run('gate'); ok('S1 the cutoff commit is not in the clone: said so, no text is blamed', rc != 0 and 'shallow clone' in out and 'git fetch' in out and 'was not in the repository' not in out, out)
        rc, out = run('status', 'demo'); ok('S1 the same for status', rc != 0 and 'shallow clone' in out and 'Traceback' not in out, out)
        # ---------- C: syntax marks, sentence members, prepositions, idioms, other analyses, government, paradigms ----------
        all_pass(); data(C=[[1, 'nom_pred', [3], []]]); rc, out = run('gate'); ok('C syntax mark changed → only the syntax stage is stale', rc == 1 and 'A10' in out and 'syntax ×1' in out and not any(x in out for x in ('A02', 'A07', 'A09', 'A11')), out)
        all_pass(); data(R='dpsa'); rc, out = run('gate'); ok('C sentence member changed → syntax stage stale', rc == 1 and 'A10' in out and 'roles ×1' in out and 'A07' not in out, out)
        all_pass(); data(I=[[[0, 1], 'ti_esti']]); rc, out = run('gate'); ok('C idiom added → syntax stage stale', rc == 1 and 'A10' in out and 'idioms' in out, out)
        all_pass(); data(AF={'τι': [['τί', 'τίς', 'τίς, τί', 0, 't']]}); rc, out = run('gate'); ok('C other analysis changed → syntax stage stale', rc == 1 and 'A10' in out and 'alt ×1' in out, out)
        data(C=[[1, 'nom_pred', [99], []]]); rc, out = run('run', 'demo', 'A10'); ok('C syntax mark pointing outside the text → FAIL', rc == 1 and 'outside the text' in out, out)
        data(R='dps'); rc, out = run('run', 'demo', 'A10'); ok('C sentence members not covering every word → FAIL', rc == 1 and '3 codes for 4 words' in out, out)
        all_pass(); w('data/gov.json', json.dumps({'εἰμί': [['g', 'принадлежать']], 'λύω': [['a', 'развязывать']]}, ensure_ascii=False)); rc, out = run('gate'); ok("C government of a verb of the text changed → the tables stage is stale", rc == 1 and 'A11' in out and 'gov ×1' in out and 'A10' not in out, out)
        all_pass(); w('data/gov.json', json.dumps({'εἰμί': [['d', 'у кого есть']], 'λύω': [['g', 'x']]}, ensure_ascii=False)); ok('C government of a verb that is not in the text changed → nothing stale', run('gate')[0] == 0)
        all_pass(); w('data/nouns.json', json.dumps({'νόμος': [2, 'λόγος', 'm', 'νόμος|νόμου', 'aa']}, ensure_ascii=False)); r1 = run('gate'); r2 = run('run', 'demo', 'A11'); ok('C paradigm of a noun of the text changed → stale, and the broken table fails', r1[0] == 1 and 'paradigms ×1' in r1[1] and r2[0] == 1 and 'not 10 cells' in r2[1], r1[1] + r2[1])
        # ---------- M: a work in several files ----------
        setup(); rm('data/demo.json'); w('js/app.js', "  { id: 'multi', books: 2 },\n"); w('tools/stages/works.tsv', 'multi|plato|managed|\n'); data(name='multi-1'); data(name='multi-2', g2='καλόν.')
        rc, out = run('exec', 'multi', 'A02'); it = [l.split('\t')[:2] for l in open(os.path.join(T, 'tools/stages/evidence/multi/A02.items.tsv')) if not l.startswith('#')]
        ok('M every file is compared; keys carry the book', 'checked 4/4' in out and sorted(it) == [['diff:multi-1:17.1', 'sec:1:17.1'], ['diff:multi-1:18.1', 'sec:1:18.1'], ['diff:multi-2:17.1', 'sec:2:17.1']], out + str(it))
        run('decide', 'multi', 'A02', '--match', 'diff:*', *ACC); r1 = run('record', 'multi', 'A02'); data(name='multi-2', g2='καλή.'); r2 = run('exec', 'multi', 'A02'); r3 = run('record', 'multi', 'A02')
        ok('M a change in book 2 reopens only what the programs report there', r1[0] == 0 and '1 of 4 items not decided' in r3[1] and 'diff:multi-2:18.1' in r3[1], r1[1] + r2[1] + r3[1])
        r = [run('run', 'multi', 'A04'), run('exec', 'multi', 'A08'), run('run', 'multi', 'A09'), run('run', 'multi', 'A10'), run('run', 'multi', 'A11')]; it = [l.split('\t')[0] for l in open(os.path.join(T, 'tools/stages/evidence/multi/A08.items.tsv')) if not l.startswith('#')]
        ok('M automatic stages and the lemma list cover both books (a lemma is new only in the first book it occurs in)', all(x[0] == 0 for x in r) and 'checked 8/8' in r[1][1] and all(i.startswith('lemma:1:') for i in it) and len(it) == 4, str(r) + str(it))
        os.remove(os.path.join(T, 'data/multi-2.json')); data(name='multi-2', pages=[[17, [[1, G1, [1, 3]]]], [17, [[2, G2, [4, 4]]]]]); rc, out = run('run', 'multi', 'A04'); ok('M a pagination error in book 2 is found and named', rc == 1 and '2:page 17' in out, out)
        # ---------- D: grammar detectors (they list, they do not correct) ----------
        def det(W, L, P, R=''):
            w('data/det.json', json.dumps({'W': W, 'L': [[l, l, 'x', 'a', 'b', 1, 'c'] for l in L], 'P': [[p_] for p_ in P], 'pages': [[1, [[1, 'x', [1, len(W)]]]]], 'R': R}, ensure_ascii=False))
            p = subprocess.run([sys.executable, os.path.join(here, 'detect_grammar.py'), 'det'], env=ENV, capture_output=True, text=True); return [l.split('\t')[1].split(':')[1] for l in p.stdout.splitlines() if l.startswith('ITEM')], p.stdout
        VB = 'verb: present active %s, 3rd person singular'
        k, o = det([['ἐὰν', 0, 0], ['λύει', 1, 1]], ['ἐάν', 'λύω'], ['conjunction', VB % 'indicative']); ok('D ἐάν + indicative → listed', k == ['ean_mood'], o)
        k, o = det([['ἐὰν', 0, 0], ['λύῃ', 1, 1]], ['ἐάν', 'λύω'], ['conjunction', VB % 'subjunctive']); ok('D ἐάν + subjunctive → not listed', k == [], o)
        k, o = det([['εἰ', 0, 0], ['λύει', 1, 1]], ['εἰ', 'λύω'], ['conjunction', VB % 'indicative']); ok('D εἰ + indicative → not listed', k == [], o)
        w('data/verbs/1.json', json.dumps({'κρίνω': {'iia': '*ἔκρινον|*ἔκρινες|ἔκρινε|*ἐκρίνομεν|*ἐκρίνετε|*ἔκρινον', 'aia': '*ἔκρινα|*ἔκρινας|ἔκρινε|*ἐκρίναμεν|*ἐκρίνατε|*ἔκριναν'}, 'λύω': {'iia': 'ἔλυον|ἔλυες|ἔλυε|ἐλύομεν|ἐλύετε|ἔλυον', 'aia': 'ἔλυσα|ἔλυσας|ἔλυσε|ἐλύσαμεν|ἐλύσατε|ἔλυσαν'}}, ensure_ascii=False))
        k, o = det([['ἔκρινεν', 0, 0]], ['κρίνω'], ['verb: imperfect active indicative, 3rd person singular']); ok('D form that is imperfect and aorist in the paradigm → listed', k == ['impf_aor'], o)
        k, o = det([['ἔλυε', 0, 0]], ['λύω'], ['verb: imperfect active indicative, 3rd person singular']); ok('D form that is only imperfect → not listed', k == [], o)
        k, o = det([['ὦ', 0, 0], ['Σώκρατες', 1, 1]], ['ὦ', 'Σωκράτης'], ['interjection', 'noun: nominative singular masculine']); ok('D noun after ὦ not vocative → listed', k == ['voc'], o)
        k, o = det([['ὦ', 0, 0], ['Σώκρατες', 1, 1]], ['ὦ', 'Σωκράτης'], ['interjection', 'noun: vocative singular masculine']); ok('D vocative after ὦ → not listed', k == [], o)
        k, o = det([['ἔργον', 0, 0], ['ἐστί', 1, 1]], ['ἔργον', 'εἰμί'], ['noun: accusative singular neuter', VB % 'indicative'], 'sp'); ok('D subject of a finite verb parsed accusative → listed', k == ['case_role'], o)
        k, o = det([['ἔργον', 0, 0], ['ἐστί', 1, 1]], ['ἔργον', 'εἰμί'], ['noun: nominative singular neuter', VB % 'indicative'], 'sp'); ok('D subject parsed nominative → not listed', k == [], o)
        k, o = det([['τὸ', 0, 0], ['ἔργον', 1, 1], ['ἐστί', 2, 2]], ['ὁ', 'ἔργον', 'εἰμί'], ['definite article: accusative singular neuter', 'noun: accusative singular neuter', VB % 'indicative'], 'tsp'); ok('D with an article: left to the article tests, not listed here', k == [], o)
        k, o = det([['ζῷα', 0, 0], ['τρέχουσι', 1, 1]], ['ζῷον', 'τρέχω'], ['noun: nominative plural neuter', 'verb: present active indicative, 3rd person plural'], 'sp'); ok('D neuter plural subject + plural verb → listed', k == ['neut_pl'], o)
        k, o = det([['ζῷα', 0, 0], ['τρέχει', 1, 1]], ['ζῷον', 'τρέχω'], ['noun: nominative plural neuter', VB % 'indicative'], 'sp'); ok('D neuter plural subject + singular verb → not listed', k == [], o)
        before = open(os.path.join(T, 'data/det.json')).read(); det([['ἐὰν', 0, 0], ['λύει', 1, 1]], ['ἐάν', 'λύω'], ['conjunction', VB % 'indicative']); after = json.load(open(os.path.join(T, 'data/det.json')))
        ok('D a detector never changes a card', after['P'][1][0] == VB % 'indicative')
        # ---------- R5: human sign-off ----------
        all_pass(); rc, out = run('record', 'demo', 'A02', '--type', 'human'); ok('R5 "human" without a sign-off line → refused', rc != 0 and 'refused' in out, out)
        w('tools/stages/human_signoff.tsv', 'demo|A02|N. N.|2026-12-01\n'); rc, out = run('record', 'demo', 'A02', '--type', 'human'); ok('R5 a line without the version code → refused', rc != 0, out)
        tok = run('token', 'demo', 'A02')[1].strip().split('|')[-1]; w('tools/stages/human_signoff.tsv', f'demo|A02|N. N.|2026-12-21|both sections|{tok}\n'); rc, out = run('record', 'demo', 'A02', '--type', 'human')
        ok('R5 sign-off for this version of data and decisions → accepted', rc == 0 and run('gate')[0] == 0 and J()['stages']['A02']['type'] == 'human', out)
        data(g2='καλὸς.'); run('exec', 'demo', 'A02'); run('decide', 'demo', 'A02', '--id', 'diff:demo:18.1', *ACC); rc, out = run('record', 'demo', 'A02', '--type', 'human'); ok('R5 the old signature does not confirm changed data', rc != 0 and 'refused' in out, out)
        all_pass(); edit_journal(lambda j: j['stages']['A02'].update(type='human')); rc, out = run('gate'); ok('R5 journal edited to "human" → blocked', rc == 1 and 'sign-off' in out, out)
        # ---------- R6: one documented section order, nothing else ----------
        setup(); REG(order=[1, 3, 2]); P3 = lambda o: [[17, [[n, x, [i + 1, i + 1]] for i, (n, x) in enumerate(zip(o, ('τί', 'ἐστι', 'νόμος;')))]], [18, [[1, G2, [4, 4]]]]]
        data(pages=P3([1, 3, 2])); ok('R6 the documented order passes', run('run', 'demo', 'A04')[0] == 0)
        data(pages=P3([3, 1, 2])); rc, out = run('run', 'demo', 'A04'); ok('R6 another permutation in the same chapter → FAIL', rc == 1 and 'documented order' in out, out)
        data(pages=[[17, [[1, G1, [1, 3]]]], [18, [[2, 'καλός', [4, 4]], [1, '.', [5, 4]]]]]); rc, out = run('run', 'demo', 'A04'); ok('R6 the exception does not switch the check off elsewhere', rc == 1 and 'section order' in out, out)
    # ---------- R8: publish.sh pushes exactly what was checked ----------
    PT = lambda x: json.dumps({'W': [[x, 0, 0, '', '']], 'L': [['λόγος', 'λόγος, ου, ὁ', 'noun', 'word', 'слово', 1, '']], 'P': [['noun: nominative singular masculine', '', '']], 'pages': [[1, [[1, x, [1, 1]]]]]}, ensure_ascii=False)
    def repo():
        d = tempfile.mkdtemp(prefix='pub_', dir=T); rem, A, B = (os.path.join(d, x) for x in ('remote.git', 'A', 'B')); subprocess.run(['git', 'init', '-q', '--bare', '-b', 'main', rem], env=ENV); subprocess.run(['git', 'clone', '-q', rem, A], env=ENV, capture_output=True)
        w('tools/check.sh', '#!/bin/bash\n[ -x tools/hook.sh ] && tools/hook.sh\n! test -f BROKEN\n', A); w('tools/stages.py', 'import sys; sys.exit(0)\n', A); w('index.html', '<script src="js/app.js?v=c1"></script><link href="css/style.css?v=s1">', A); w('js/app.js', '', A)
        w('data/t.json', PT('λόγος'), A); w('.gitignore', '__pycache__/\n', A); [shutil.copy(os.path.join(here, x), os.path.join(A, 'tools', x)) for x in ('publish.sh', 'semdiff.py', 'key_check.py', 'insert_tokens.py', 'token_select.py', 'tr_moves.py', 'tr_check.py')]; [os.chmod(os.path.join(A, 'tools', f), 0o755) for f in ('check.sh', 'publish.sh')]
        git('checkout', '-q', '-B', 'main', d=A); git('add', '-A', d=A); git('commit', '-qm', 'init', d=A); git('push', '-q', '-u', 'origin', 'main', d=A); subprocess.run(['git', 'clone', '-q', rem, B], env=ENV, capture_output=True); return rem, A, B
    def pub(A, name=True):
        w('note.txt', 'x', A); new = ['--all', *(x for f in git('ls-files', '-o', '--exclude-standard', d=A).split('\n') for x in ('--with', f))] if name is True else name or []
        p = subprocess.run(['bash', 'tools/publish.sh', *new, 'my change'], cwd=A, env=dict(ENV, ANAGNOSIS_ROOT=A), capture_output=True, text=True); return p.returncode, p.stdout + p.stderr
    hook = lambda A, x: (w('tools/hook.sh', '#!/bin/bash\n' + x + '\n', A), os.chmod(os.path.join(A, 'tools/hook.sh'), 0o755))
    tip = lambda rem: git('log', '-1', '--format=%s', 'main', d=rem)
    rem, A, B = repo(); rc, out = pub(A); ok('R8 clean publication: the checked commit is pushed', rc == 0 and tip(rem) == 'my change' and git('rev-parse', 'main', d=rem) == git('rev-parse', 'HEAD', d=A), out)
    rem, A, B = repo(); w('BROKEN', 'x', B); git('add', '-A', d=B); git('commit', '-qm', 'breaks the checks', d=B); git('push', '-q', d=B); rc, out = pub(A)
    ok('R8 the remote brought in something that fails the checks → nothing pushed', rc == 1 and tip(rem) == 'breaks the checks' and 'Not published' in out, out)
    rem, A, B = repo(); w('tools/hook.sh', '#!/bin/bash\necho changed-by-a-test >> index.html\n', A); os.chmod(os.path.join(A, 'tools/hook.sh'), 0o755); rc, out = pub(A)
    ok('R8 a file changed while the checks ran → nothing pushed', rc == 1 and tip(rem) == 'init' and 'files changed while the checks ran' in out, out)
    rem, A, B = repo(); w('tools/hook.sh', f'#!/bin/bash\n[ -f {B}/done ] && exit 0\ntouch {B}/done; echo y > {B}/other.txt; git -C {B} add other.txt; git -C {B} commit -qm "pushed meanwhile"; git -C {B} push -q\n', A); os.chmod(os.path.join(A, 'tools/hook.sh'), 0o755)
    rc, out = pub(A); ok('R8 the remote moved while the checks ran → synchronised, checked again, then pushed', rc == 0 and 'checking again' in out and tip(rem) == 'my change' and 'pushed meanwhile' in git('log', '--format=%s', 'main', d=rem), out)
    # ---------- R12: the audit of Dec 23, 2026 ----------
    rem, A, B = repo(); w('someone_elses.txt', 'x', A); i0 = open(os.path.join(A, 'index.html')).read(); rc, out = pub(A, False); ok('R12 a new file nobody named → nothing committed, nothing changed, nothing pushed', rc == 1 and tip(rem) == 'init' == git('log', '-1', '--format=%s', d=A) and 'someone_elses.txt' in out and open(os.path.join(A, 'index.html')).read() == i0, out)
    for x_ in ('.', '', 'js', './'):
        rem, A, B = repo(); w('js/app.js', 'stranger', A); w('someone_elses.txt', 'x', A); rc, out = pub(A, ['--with', x_]); ok(f'M3 --with {x_!r} is no name of a file → stops, nothing committed', rc == 1 and tip(rem) == 'init' == git('log', '-1', '--format=%s', d=A) and 'needs the name of one file' in out, out)
    N_ = ['--with', 'note.txt']; rem, A, B = repo(); w('old.txt', 'x', A); git('add', 'old.txt', d=A); git('commit', '-qm', 'init', d=A); git('push', '-q', d=A); w('js/app.js', 'mine', A); w('data/ὅρος.txt', 'x', A); git('add', 'data', d=A); os.remove(os.path.join(A, 'old.txt')); i0 = open(os.path.join(A, 'index.html')).read(); rc, out = pub(A, N_)
    ok('M3 tracked files changed, one deleted, one added with git add, not named → each is named, nothing committed, nothing changed', rc == 1 and tip(rem) == 'init' == git('log', '-1', '--format=%s', d=A) and all(x in out for x in ('js/app.js', 'data/ὅρος.txt', 'old.txt')) and 'note.txt' not in out and open(os.path.join(A, 'index.html')).read() == i0, out)
    rc, out = pub(A, [*N_, '--with', 'js/app.js', '--with', 'old.txt']); ok('M3 … one of them left unnamed → still stops', rc == 1 and tip(rem) == 'init' and 'data/ὅρος.txt' in out and 'js/app.js' not in out, out); rc, out = pub(A, [*N_, '--with', 'js/app.js', '--with', 'old.txt', '--with', 'data/ὅρος.txt']); ok('M3 … all named → pushed', rc == 0 and tip(rem) == 'my change' and git('show', 'main:js/app.js', d=rem) == 'mine', out)
    rem, A, B = repo(); w('js/app.js', 'mine', A); w('other.txt', 'x', A); rc, out = pub(A, ['--all', *N_]); ok('M3 --all does not cover a file git does not know', rc == 1 and tip(rem) == 'init' and 'other.txt' in out, out); os.remove(os.path.join(A, 'other.txt')); rc, out = pub(A, [*N_, '--all']); ok('M3 --all: published, and the list is printed', rc == 0 and tip(rem) == 'my change' and 'js/app.js' in out, out)
    rem, A, B = repo(); hook(A, 'echo z > slipped.txt; git add slipped.txt; git commit -qm "slipped in"'); rc, out = pub(A); ok('R12 a commit made while the checks ran → not pushed', rc == 1 and tip(rem) == 'init' and 'HEAD moved' in out, out)
    rem, A, B = repo(); hook(A, 'echo z >> js/app.js; git add js/app.js'); rc, out = pub(A); ok('R12 the index changed while the checks ran → not pushed', rc == 1 and tip(rem) == 'init' and 'files changed' in out, out)
    rem, A, B = repo(); git('config', 'remote.origin.pushurl', rem, d=A); hook(A, 'git config remote.origin.url /nowhere/at/all'); rc, out = pub(A); ok('R12 the remote cannot be asked before the push → stop, although pushing would work', rc == 1 and tip(rem) == 'init' and 'could not be fetched' in out, out)
    rem, A, B = repo(); w('js/app.js', 'theirs', B); git('commit', '-qam', 'theirs', d=B); git('push', '-q', d=B); w('js/app.js', 'ours', A); rc, out = pub(A); ok('R12 a conflict with the remote → stop, no rebase left half-way, the commit is there', rc == 1 and tip(rem) == 'theirs' and git('log', '-1', '--format=%s', d=A) == 'my change' and git('symbolic-ref', '--short', 'HEAD', d=A) == 'main', out)
    rem, A, B = repo(); w('tools/stages.py', "import sys; sys.exit(sys.argv[1] == 'rehash')\n", A); rc, out = pub(A); ok('R12 a source altered inside → nothing pushed', rc == 1 and tip(rem) == 'init' and 'a source is not the one' in out, out)
    rem, A, B = repo(); w('tools/stages.py', "import os, subprocess, sys\nif sys.argv[1] == 'gate': a = sys.argv; sys.exit(not (os.path.exists(a[a.index('--checks') + 1]) and a[a.index('--commit') + 1] == subprocess.run(['git', 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip()))\n", A); rc, out = pub(A); ok('R12 the gate gets the report of the tests and the SHA', rc == 0 and tip(rem) == 'my change', out)
    # R9–R11: a change in a published text is allowed for one word, one field and one old → new value, never for a whole text
    CORR = 't|1.1|λόγος|νόμος|letters|Burnet|print\n'; LED = lambda *x: '# c\n' + ''.join(l + '\n' for l in x)
    rem, A, B = repo(); w('data/t.json', PT('νόμος'), A); rc, out = pub(A); ok('R9 a published text changed and nobody declared it → nothing pushed', rc == 1 and tip(rem) == 'init' and 'nobody declared' in out and 'UNDECLARED t 1.1' in out, out)
    rem, A, B = repo(); w('data/t.json', PT('νόμος'), A); w('tools/text_corrections.tsv', CORR, A); w('tools/stages/token_changes.tsv', LED('t|1.1|νόμος#1|form|λόγος|νόμος|a test|d'), A); rc, out = pub(A); ok('R9 the same change, declared for this word → pushed', rc == 0 and tip(rem) == 'my change', out)
    rem, A, B = repo(); w('data/t.json', PT('νόμος'), A); w('tools/stages/changes.tsv', 't|word forms|a test|d\nt|section text and borders|a test|d\n', A); rc, out = pub(A); ok('R9 a line for the whole text allows nothing', rc == 1 and tip(rem) == 'init', out)
    PT2 = lambda ws, R, txt=None: json.dumps({'W': [[x, 0, 0, '', ''] for x in ws], 'L': [['λόγος', 'λόγος, ου, ὁ', 'noun', 'word', 'слово', 1, '']], 'P': [['noun: nominative singular masculine', '', '']], 'R': R, 'pages': [[1, [[1, txt or ' '.join(ws), [1, len(ws)]]]]]}, ensure_ascii=False)
    def base(ws, R, tf=''):
        rem, A, B = repo(); w('data/t.json', PT2(ws, R), A); w('tools/token_fixes.tsv', tf, A); git('add', '-A', d=A); git('commit', '-qm', 'init', d=A); git('push', '-q', d=A); return rem, A
    TF = 't|1.1|ὁ#2||definite article: nominative singular masculine\n'; INS = 't|1.1|ὁ λόγος|ὁ [ὁ] λόγος|omission|Burnet|print|after ὁ#1: ὁ\n'
    def ins(R, tf, corr=INS):
        rem, A = base(['ὁ', 'λόγος', 'ὁ'], 'tst', TF); w('data/t.json', PT2(['ὁ', 'ὁ', 'λόγος', 'ὁ'], R, 'ὁ [ὁ] λόγος ὁ'), A); w('tools/token_fixes.tsv', tf, A); w('tools/text_corrections.tsv', corr, A); rc, out = pub(A); return rc, out, tip(rem)
    rc, out, tp = ins('t-st', TF.replace('#2', '#3')); ok('R10 a word inserted, everything else moved along → pushed', rc == 0 and tp == 'my change' and 'changes unexplained 0; words inserted 1; words lost 0' in out, out)
    rc, out, tp = ins('tst-', TF.replace('#2', '#3')); ok('R10 a mark left on the wrong word → nothing pushed', rc == 1 and tp == 'init' and 'sentence member' in out, out)
    rc, out, tp = ins('t-st', TF); ok('R10 a decision by number now means the inserted word → nothing pushed', rc == 1 and tp == 'init' and 'token_fixes.tsv' in out, out)
    rc, out, tp = ins('t-st', TF.replace('#2', '#3'), ''); ok('R10 a word inserted without a correction line → nothing pushed', rc == 1 and tp == 'init' and 'inserted words without a line' in out, out)
    # the owner's case (22 December 2026): one change is allowed, a second one of the same kind in the same text slipped in
    ONE = 't|1.1|λόγος#2|sentence member|s|o|the object here|d'
    def mem(R, *led):
        rem, A = base(['λόγος', 'καί', 'λόγος', 'καί', 'λόγος'], 'scscs'); w('data/t.json', PT2(['λόγος', 'καί', 'λόγος', 'καί', 'λόγος'], R), A); w('tools/stages/token_changes.tsv', LED(*led), A); rc, out = pub(A); return rc, out, tip(rem)
    rc, out, tp = mem('scocs', ONE); ok('R11 the allowed change alone → pushed', rc == 0 and tp == 'my change' and 'changes meant 1; changes unexplained 0' in out, out)
    rc, out, tp = mem('scoco', ONE); ok('R11 a second change of the same kind in the same text → nothing pushed', rc == 1 and tp == 'init' and 'UNDECLARED t 1.1 λόγος#3 sentence member s o' in out and 'λόγος#2' not in out.split('UNDECLARED')[-1], out)
    rc, out, tp = mem('ocscs', ONE); ok('R11 the same change at another word of the same form → nothing pushed', rc == 1 and tp == 'init', out)
    rc, out, tp = mem('scdcs', ONE); ok('R11 the allowed word, another new value → nothing pushed', rc == 1 and tp == 'init', out)
    rc, out, tp = mem('scocs', ONE.replace('|the object here|', '||')); ok('R11 a line without a reason allows nothing', rc == 1 and tp == 'init', out)
    # the number of the word is counted in the new text: a word of the same form inserted before it
    def insmem(R, *led):
        rem, A = base(['λόγος', 'καί', 'λόγος'], 'scs'); w('data/t.json', PT2(['λόγος', 'λόγος', 'καί', 'λόγος'], R, 'λόγος [λόγος] καί λόγος'), A); w('tools/text_corrections.tsv', 't|1.1|λόγος καί|λόγος [λόγος] καί|omission|Burnet|print|after λόγος#1: λόγος\n', A); w('tools/stages/token_changes.tsv', LED(*led), A); rc, out = pub(A); return rc, out, tip(rem)
    rc, out, tp = insmem('s-co', ONE.replace('#2', '#3')); ok('R11 repeated form, a word inserted before it: the line names the third → pushed', rc == 0 and tp == 'my change', out)
    rc, out, tp = insmem('s-co', ONE); ok('R11 … a line with the old number allows nothing', rc == 1 and tp == 'init', out)
    # S study texts (Dec 24, 2026): their Greek is in neither GLAUx nor Perseus; A01 and A02 compare it with the base transcription (the text at the
    # legacy cutoff) and every word that differs needs a line of text_corrections.tsv and the printed page in print_checks.tsv. Read-only on the site's data.
    if '--new' not in sys.argv:
        os.environ.pop('ANAGNOSIS_ROOT', None); sys.path.insert(0, here); import importlib; ST = importlib.import_module('stages')
        if ST.git('cat-file', '-e', f"{ST.registry().get('legacy_cutoff')}^{{commit}}").returncode: print('SKIP group S: the cutoff commit is not in this clone')
        else:
            d0 = json.load(open(os.path.join(here, '..', 'data', 'cherny-2.json'), encoding='utf8')); X0 = ST.Part('2:', 'cherny-2', d0, ''); CT = ST.study_context(X0); AT, I0 = next((at, i) for _, a, b, at, i in ST.study_diff(X0)[0] if b == 'ἀπῄει')
            ev = lambda old='ἀπήει', new='ἀπῄει', sec='2:120.1', at=AT, i=None, ctx=CT, files=None, name='cherny-2': ST.study_evidence(name, sec, old, new, at, (I0 if at == AT else at) if i is None else i, ctx, files)
            tc, pc, why = ev(); ok('S a change proved by its correction line and the image of the printed page', bool(tc and pc) and not why, why)
            TC = 'cherny-2|120.1|ἀπήει πάλιν|ἀπῄει πάλιν|digital transcription (OCR)|Cherny ed. 6, p. 154|reason'; PC = 'cherny-2|120.1|1|ἀπήει|ἀπῄει|Cherny ed. 6|Chernyi|154|component 154|image|ἂν μὴ πείθωνται, ἀπῄει πάλιν|Claude (AI)|2026-12-24'
            def fl(tc_=TC, pc_=PC):
                q = os.path.join(T, 'tc.tsv'), os.path.join(T, 'pc.tsv'); [open(f, 'w', encoding='utf8').write(x + '\n') for f, x in zip(q, (tc_, pc_))]; return q
            tc, pc, why = ev(files=fl()); ok('S the same proof from files of the test', bool(tc and pc), why)
            E12 = PC.replace('Cherny ed. 6|Chernyi', 'Cherny ed. 12 (1998)|Cherny-1998-owner'); tc, pc, why = ev(files=fl(pc_=E12)); ok('S a further edition declared under its own name (more) proves the reading', bool(tc and pc), why)
            for what, b_ in (('the further scan called the 6th edition', PC.replace('|Chernyi|', '|Cherny-1998-owner|')), ('the scan of the 6th edition called the 12th', E12.replace('Cherny-1998-owner', 'Chernyi'))): tc, pc, why = ev(files=fl(pc_=b_)); ok(f'S {what}: refused', tc and not pc, (pc, why))
            for what, a_, b_ in (('a wrong old reading in the correction', TC.replace('ἀπήει πάλιν', 'ἀπῆει πάλιν'), PC), ('the new reading only as a part of a longer word in the correction', TC.replace('|ἀπῄει πάλιν', '|ἀπῄειν πάλιν'), PC),
                                 ('a correction that changes the next word too', TC.replace('|ἀπῄει πάλιν', '|ἀπῄει πάλι'), PC), ('a correction of another section', TC.replace('120.1', '120.2'), PC), ('a correction whose phrase is not in the text', TC.replace('ἀπήει πάλιν|ἀπῄει πάλιν', 'ἀπήει αὖθις|ἀπῄει αὖθις'), PC), ('a correction of another text', TC.replace('cherny-2', 'cherny-3'), PC)):
                tc, pc, why = ev(files=fl(a_, b_)); ok(f'S {what}: no correction, the page alone is not enough', not tc and pc and why, (tc, why))
            for what, b_ in (('a wrong old reading', PC.replace('|ἀπήει|', '|ἀπῆει|')), ('the new reading only as a part of a longer word', PC.replace('|ἀπῄει|', '|ἀπῄειν|')), ('the words of the page have it only as a part of a word', PC.replace('πείθωνται, ἀπῄει πάλιν', 'πείθωνται, ἀπῄειν πάλιν')),
                             ('the words of the page show the old reading', PC.replace('πείθωνται, ἀπῄει πάλιν', 'πείθωνται, ἀπήει πάλιν')), ('the page shows the word without its context', PC.replace('ἂν μὴ πείθωνται, ἀπῄει πάλιν', 'ἀπῄει')), ('another occurrence of the word', PC.replace('|120.1|1|', '|120.1|2|')), ('no occurrence named', PC.replace('|120.1|1|', '|120.1||')), ('another section', PC.replace('120.1', '120.2')),
                             ('another edition', PC.replace('Cherny ed. 6', 'Cherny ed. 5')), ('a scan of another book', PC.replace('|Chernyi|', '|chernyi1|')), ('no page', PC.replace('|154|', '||')), ('no leaf', PC.replace('component 154', '')), ('only the OCR read', PC.replace('|image|', '|ocr|')), ('not said how it was read', PC.replace('|image|', '||')),
                             ('nobody named', PC.replace('Claude (AI)', '')), ('no line at all', '# nothing'), ('an old line of print_checks.tsv, free text', 'cherny-2|120.1|ἀπῄει πάλιν — our text has ἀπήει|Cherny, p. 154|Claude (AI)|2026-12-24')):
                tc, pc, why = ev(files=fl(pc_=b_)); ok(f'S {what}: the page proves nothing', tc and not pc and why, (pc, why))
            tc, pc, why = ev(files=fl(pc_=PC.replace('|image|', '|ocr|'))); ok('S OCR and image are told apart in the message', 'OCR' in ' '.join(why), why)
            tc, pc, why = ev(new='ἀπῄε'); ok('S a part of the word is not the word', not tc and not pc, why)
            tc, pc, why = ev(sec='2:121.1'); ok('S the same reading in another section: no proof', not tc and not pc)
            # the same word twice in a section: the proof of the first is no proof for the second
            B2 = ['ὁ', 'μὲν', 'ἀπήει', 'πάλιν', 'οἱ', 'δὲ', 'εἶπον', 'καὶ', 'ἀπήει', 'πάλιν', 'εὐθύς']
            N1 = B2[:2] + ['ἀπῄει'] + B2[3:]; N2 = B2[:8] + ['ἀπῄει'] + B2[9:]; ctx2 = lambda n_, b_=B2: (b_, n_, {'1.1': [0, len(b_) - 1]})
            t2, p2 = 'cherny-2|1.1|μὲν ἀπήει|μὲν ἀπῄει|k|Cherny ed. 6|r', PC.replace('120.1', '1.1').replace('ἂν μὴ πείθωνται, ἀπῄει πάλιν', 'ὁ μὲν ἀπῄει πάλιν')
            tc, pc, why = ev(sec='1.1', at=3, ctx=ctx2(N1), files=fl(t2, p2)); ok('S a repeated word: the first place is proved by its own lines', tc and pc, why)
            tc, pc, why = ev(sec='1.1', at=9, ctx=ctx2(N2), files=fl(t2, p2)); ok('S … and they prove nothing for the second place', not tc and not pc, why)
            tc, pc, why = ev(sec='1.1', at=9, ctx=ctx2(N2), files=fl(t2.replace('μὲν ', ''), p2.replace('|1.1|1|', '|1.1|2|').replace('ὁ μὲν ἀπῄει', 'καὶ ἀπῄει'))); ok('S a phrase that the section has twice names no place', not tc and pc, why)
            for what, w_ in (('the word beside another word', 'ὄνος ἀπῄει'), ('words of another place', 'ἀπῄει πάλιν ἵππος'), ('the old reading beside the new', 'ἀπήει (corr. ἀπῄει)'), ('signs inside the word', 'πείθωνται, xἀπῄει'), ('a word joined to it', 'πείθωνται, ἀπῄει_πάλιν')):
                tc, pc, why = ev(files=fl(pc_=PC.replace('ἂν μὴ πείθωνται, ἀπῄει πάλιν', w_))); ok(f'S the words read on the page are not the text at this place ({what})', tc and not pc, (pc, why))
            for what, b_ in (('page 0', PC.replace('|154|', '|0|')), ('a leaf that is an OCR file', PC.replace('component 154', 'Chernyi_djvu.txt')), ('no such day', PC.replace('2026-12-24', '2026-13-99')), ('nobody', PC.replace('Claude (AI)', '?'))):
                tc, pc, why = ev(files=fl(pc_=b_)); ok(f'S {what}: refused', tc and not pc, (pc, why))
            tc, pc, why = ev(files=fl(TC.replace('digital transcription (OCR)', 'misprint of the edition'))); ok('S a misprint of the edition: a page that shows the new reading contradicts it', tc and not pc, why)
            tc, pc, why = ev(files=fl(TC.replace('digital transcription (OCR)', 'misprint of the edition'), PC.replace('πείθωνται, ἀπῄει', 'πείθωνται, ἀπήει'))); ok('S … and one that shows the old reading proves it', tc and pc, why)
            # the page has a third reading, neither the old digital one nor ours (Cherny 79.7: ὤμωξε, the page ᾤμοξε, ours ᾤμωξε): the correction names it, and the words read on the page must have exactly it
            TH = TC.replace('digital transcription (OCR)', 'misprint of the printed edition: the page has «ἀπήιει»'); P3 = lambda w_: PC.replace('πείθωνται, ἀπῄει', 'πείθωνται, ' + w_)
            tc, pc, why = ev(files=fl(TH, P3('ἀπήιει'))); ok('S a misprint with a third reading, named in the correction: the page that has it proves it', tc and pc, why)
            for what, a_, b_ in (('the page shows our reading', TH, PC), ('the page shows the old digital reading', TH, P3('ἀπήει')), ('the page shows a reading that the correction does not name', TH, P3('ἀπίει')), ('the third reading is not named in the correction', TH.replace(': the page has «ἀπήιει»', ''), P3('ἀπήιει')), ('no misprint is claimed', TH.replace('misprint of the printed edition: ', ''), P3('ἀπήιει'))):
                tc, pc, why = ev(files=fl(a_, b_)); ok(f'S third reading, {what}: refused', tc and not pc, (pc, why))
            # neighbours changed too: the place comes from the comparison, it is not guessed
            B3 = 'α ρ β χ γ σ δ ο ο ο α π β χ γ τ δ'.split(); N3 = 'α π β Χ γ τ δ ο ο ο α π β χ γ τ δ'.split(); q3 = fl('cherny-2|1.1|π β χ γ τ|π β Χ γ τ|k|Cherny ed. 6|r', 'cherny-2|1.1|2|χ|Χ|Cherny ed. 6|Chernyi|154|component 154|image|β Χ γ|Claude (AI)|2026-12-24')
            tc, pc, why = ev('χ', 'Χ', '1.1', 4, 4, ctx2(N3, B3), q3); ok('S the proof of the second place is refused for the first though the words around it are now the same', not tc and not pc, why)
            q3 = fl('cherny-2|1.1|ρ β χ γ|ρ β Χ γ|k|Cherny ed. 6|r', 'cherny-2|1.1|1|χ|Χ|Cherny ed. 6|Chernyi|154|component 154|image|π β Χ γ τ|Claude (AI)|2026-12-24'); tc, pc, why = ev('χ', 'Χ', '1.1', 4, 4, ctx2(N3, B3), q3); ok('S … and its own proof is accepted though two neighbours were corrected too', tc and pc, why)
            # a word put in
            N4 = B2[:3] + ['αὖ'] + B2[3:]; q4 = fl('cherny-2|1.1|μὲν ἀπήει|μὲν ἀπήει αὖ|k|Cherny ed. 6|r', 'cherny-2|1.1|1|ἀπήει|ἀπήει αὖ|Cherny ed. 6|Chernyi|154|component 154|image|μὲν ἀπήει αὖ πάλιν|Claude (AI)|2026-12-24')
            tc, pc, why = ev('ἀπήει', 'ἀπήει αὖ', '1.1', 3, 3, ctx2(N4), q4); ok('S a word put in, named with the word before it, can be proved', tc and pc, why)
            tc, pc, why = ev('ἀπήει', 'ἀπήει αὖ', '1.1', 3, 3, ctx2(N4), fl('# -', '# -')); ok('S … and is refused without proof', not tc and not pc)
            ok('S every study text: nothing without proof at present', not [e for t_, v_ in ST.works().items() if v_['profile'] == 'study' for e in ST.chk_study_print(t_)[0]])
            gs = __import__('inspect').getsource(ST.cmd_gate); ok('S the gate asks for the proof of every study text, whatever part of it changed', gs.index("== 'study': block +=") < gs.index('if not need: continue'))
            ED = ST.study_editions; ST.study_editions = lambda: {}
            try: tc, pc, why = ev(); ok('S a text without a declared edition: the page proves nothing', tc and not pc and 'no edition declared' in ' '.join(why), why)
            finally: ST.study_editions = ED
            A_ = ST.algo(ST.stage(ST.registry(), 'cherny', 'A02')); SV = ST.SUPPORT['study_print']; ST.SUPPORT['study_print'] = SV[:-1]
            try: ok('S another version of study_evidence is another check: the stage goes stale', ST.algo(ST.stage(ST.registry(), 'cherny', 'A02')) != A_)
            finally: ST.SUPPORT['study_print'] = SV
            d = json.load(open(os.path.join(here, '..', 'data', 'cherny-2.json'), encoding='utf8')); X = ST.Part('2:', 'cherny-2', d, '')
            D, n = ST.study_diff(X); ok('S the iota subscript is a difference of its own (ἀπήει → ἀπῄει found)', any(a == 'ἀπήει' and b == 'ἀπῄει' for _, a, b, *_ in D) and n == len(d['W']), D)
            i = next(k for k, x in enumerate(d['W']) if x[0] == 'πάλιν'); d['W'][i][0] = 'πάλιν·'; d['W'][i + 6][0] = d['W'][i + 6][0] + 'ς'
            D2, _ = ST.study_diff(X); ok('S two words changed without proof are both found', len(D2) == len(D) + 2, D2)
            old = ST.parts; ST.parts = lambda w_: [('2:', 'cherny-2', d)]
            try: err, m = ST.chk_study_print('cherny')
            finally: ST.parts = old
            ok('S the gate check refuses a change without correction line and page, and only that', len(err) == 2 and all('ἀπῄει' not in e for e in err), err)
            err, m = ST.chk_study_print('cherny'); ok('S the corrections of Cherny II 120.1 and III 16.1 pass the gate check', not err and m > 0, err)
            ok('S a text of another profile is not asked', ST.chk_study_print('anabasis') == ([], 0))
finally: shutil.rmtree(T, ignore_errors=True)
print(f'stage gate: {"FAIL" if fails else "ok"} ({N[0]} cases)'); [print('  FAIL', f) for f in fails]; sys.exit(1 if fails else 0)
