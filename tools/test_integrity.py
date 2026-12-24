#!/usr/bin/env python3
"""Tests of the three guards added on 22 December 2026: origin of the Greek text (base_check.origin), changes in other texts
(semdiff.compare / --strict), ledger of checks (checks.problems). Each with cases that must pass and cases that must be refused."""
import json, os, shutil, subprocess, sys, tempfile
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import base_check as B, semdiff as D
bad = 0
def ok(name, c, info=''):
    global bad
    if not c: bad += 1; print('FAIL', name, info)
T = tempfile.mkdtemp()
def w(p, t): os.makedirs(os.path.dirname(os.path.join(T, p)), exist_ok=True); open(os.path.join(T, p), 'w', encoding='utf8').write(t)
def text(g='τί ἐστι νόμος;', **k):
    d = {'id': 'demo', 'W': [['τί', 0, 0], ['ἐστι', 1, 1], ['νόμος', 2, 2]], 'L': [['τίς', 'τίς, τί', 'pronoun', 'who?', 'кто?', 1, 'ვინ?'], ['εἰμί', 'εἰμί', 'verb', 'be', 'быть', 1, 'ყოფნა'], ['νόμος', 'νόμος, ου, ὁ', 'noun', 'law', 'закон', 1, 'კანონი']],
         'P': [['p0'], ['p1'], ['p2']], 'pages': [[17, [[1, g, [1, 3]]]]], 'tr': {'en': {'17a': 'What is law?'}}, 'R': 'nps', 'C': [], 'PC': {}, 'I': [], 'S': 'xxx', 'Q': 'iii', 'AF': {}, 'AP': []}
    d.update(k); return d
# --- origin of the text
w('data/demo.json', json.dumps(text())); w('tools/text_corrections.tsv', '')
o = lambda: B.origin('demo', T)
ok('no declaration → refused', 'not declared' in ' '.join(o()))
w('tools/stages/text_base.tsv', 'demo|glaux|new rule|\n'); ok('a new dialogue built on GLAUx → refused', 'must be built on MTP' in ' '.join(o()))
w('tools/stages/text_base.tsv', 'demo|glaux|earlier|\n'); ok('an old dialogue honestly declared as GLAUx → accepted', o() == [], o())
w('tools/stages/text_base.tsv', 'demo|mtp|new rule|\n'); ok('"mtp" without the receipt of mtp_base.py → refused', 'no receipt' in ' '.join(o()))
w('tools/stages/evidence/demo/base.json', json.dumps({'sections': {'17.1': B.sha('τί ἐστι νόμος;')}})); ok('"mtp" with the receipt → accepted', o() == [], o())
w('data/demo.json', json.dumps(text('τί ἐστιν νόμος;'))); ok('text changed after the receipt without a correction line → refused', '17.1' in ' '.join(o()))
w('tools/text_corrections.tsv', 'demo|17.1|ἐστι|ἐστιν|letters|Burnet|print\n'); ok('the same change with its correction line → accepted', o() == [], o())
# --- comparison by kind of difference
ok('punctuation is a difference', B.kind('νόμος,', 'νόμος') == 'punctuation'); ok('accent is a difference', B.kind('ὥς', 'ὡς') == 'diacritics')
ok('a bracket is a difference', B.kind('[νόμος]', 'νόμος') == 'critical sign'); ok('a capital at a speech opening is none', B.kind('πῶς', 'Πῶς') == '')
# --- other texts
a = text(); c = lambda **k: set(D.compare(a, text(**k)))
ok('same text → nothing', c() == set()); ok('renumbered lemmas are no change', c(W=[['τί', 1, 0], ['ἐστι', 0, 1], ['νόμος', 2, 2]], L=[a['L'][1], a['L'][0], a['L'][2]]) == set())
ok('derived analyses are counted apart', c(AF={'τι': []}) == {'other analyses'}); ok('a meaning', c(L=[a['L'][0], a['L'][1], ['νόμος', 'νόμος, ου, ὁ', 'noun', 'custom', 'закон', 1, 'კანონი']]) == {'meanings'})
ok('an analysis', c(P=[['p0'], ['p1'], ['pX']]) == {'analysis'}); ok('a translation', c(tr={'en': {'17a': 'Law?'}}) == {'translation en'}); ok('a sentence member', c(R='npo') == {'sentence members'})
ok('the Greek', 'section text and borders' in c(g='τί ἐστι νόμος')); ok('review status', c(Q='iia') == {'source and review status'})
G = os.path.join(T, 'repo'); g = lambda *x: subprocess.run(['git', '-c', 'user.name=t', '-c', 'user.email=t@t', *x], cwd=G, capture_output=True, text=True)
os.makedirs(os.path.join(G, 'data')); os.makedirs(os.path.join(G, 'tools/stages')); [shutil.copy(os.path.join(H, x), os.path.join(G, 'tools')) for x in ('semdiff.py', 'provenance_tables.py', 'key_check.py', 'insert_tokens.py', 'token_select.py', 'tr_moves.py', 'tr_check.py')]
wr = lambda f, x: open(os.path.join(G, f), 'w', encoding='utf8').write(x if isinstance(x, str) else json.dumps(x)); wr('data/demo.json', a); wr('data/nouns.json', {'νόμος': [2]}); g('init', '-q'); g('add', '-A'); g('commit', '-qm', 'x')
run = lambda: subprocess.run([sys.executable, 'tools/semdiff.py', 'HEAD', '--strict'], cwd=G, capture_output=True, text=True).returncode
wr('data/new.json', text()); wr('data/nouns.json', {'νόμος': [2], 'ἅψις': [3]}); ok('a new text and a new table entry → accepted', run() == 0)
wr('data/demo.json', text(R='npo')); ok('another text changed → refused', run() == 1); wr('tools/stages/changes.tsv', 'demo|sentence members|r|d\n'); ok('… a line for the whole text allows nothing', run() == 1); wr('tools/stages/token_changes.tsv', 'demo|17.1|νόμος#1|sentence member|s|o|r|d\n'); ok('… declared for this word and value → accepted', run() == 0)
wr('data/nouns.json', {'νόμος': [1], 'ἅψις': [3]}); ok('a shared table entry altered → refused', run() == 1)
# --- a translation: only its cuts move, and every move is logged
def two(a, b, g=('τί ἐστι νόμος;', 'νόμος τί;')):
    x = text(); x['pages'] = [[17, [[1, g[0], [1, 3]], [2, g[1], [4, 5]]]]]; x['W'] = x['W'] + [['νόμος', 2, 2], ['τί', 0, 0]]
    for k in ('R', 'Q', 'S', 'C'):
        if isinstance(x.get(k), str): x[k] = x[k][:3] + x[k][:1] * 2
    x['tr'] = {'en': {'17a': a, '17b': b}}; return x
wr('data/nouns.json', {'νόμος': [2]}); wr('data/demo.json', two('Soc. What is law? Hipp. A rule.', 'Soc. Law?')); g('add', '-A'); g('commit', '-qm', 'tr'); ok('translations: nothing changed → accepted', run() == 0)
MV = 'demo\ten\t17b now starts «Hipp. A rule.» (+3 words)\n'
wr('data/demo.json', two('Soc. What is law?', 'Hipp. A rule. Soc. Law?')); ok('a cut moved without a line → refused', run() == 1); wr('tools/tr_section_moves.tsv', MV); ok('… with its line → accepted', run() == 0)
wr('tools/tr_section_moves.tsv', MV.replace('A rule', 'A custom')); ok('… a line for another cut allows nothing', run() == 1); wr('tools/tr_section_moves.tsv', MV.replace('\ten\t', '\tru\t')); ok('… nor a line for another language', run() == 1); wr('tools/tr_section_moves.tsv', MV)
for name, q in (('a word lost with the move', two('Soc. What is law?', 'Hipp. Rule. Soc. Law?')), ('a comma changed', two('Soc. What is law?', 'Hipp. A rule, Soc. Law?')), ('a speech doubled', two('Soc. What is law? Hipp. A rule.', 'Hipp. A rule. Soc. Law?')), ('two speeches exchanged', two('Soc. What is law?', 'Soc. Law? Hipp. A rule.'))):
    wr('data/demo.json', q); ok(f'{name} → refused', run() == 1)
wr('data/demo.json', two('Soc. What is law? Hipp. A rule.', 'Socrates. Law?')); ok('a changed word without a line → refused', run() == 1); wr('tools/tr_typos.tsv', 'demo\ten\t17b\tSoc. Law?\tSocrates. Law?\ttypo\n'); ok('… the move is still logged, but the cut fell back → refused', run() == 1); wr('tools/tr_section_moves.tsv', ''); ok('… with its line in tr_typos.tsv → accepted', run() == 0)
y_ = two('Soc. What is law? Hipp. A rule.', 'Socrates. Law?'); y_['TA'] = {'en': ['17b']}; wr('data/demo.json', y_); wr('tools/tr_added.tsv', '# none\n'); ok('a section marked as added by an AI without a line → refused', run() == 1); wr('tools/tr_added.tsv', 'demo|en|17b|x\n'); ok('… with its line → accepted', run() == 0)
wr('data/demo.json', two('Socrates. What is law? Hipp. A rule.', 'Socrates. Law?')); ok('… the line covers its own section only', run() == 1)
wr('data/demo.json', two('Soc. What is law? Hipp. A rule.', 'Soc. Law?')); wr('tools/tr_typos.tsv', 'demo\ten\t17b\tLaw?\tSoc. Law?\tthe name was missing, published long ago\n'); ok('an old line that only added words, already in the published text → not applied again', run() == 0)
wr('data/demo.json', two('Soc. What is law? Hipp. The rule.', 'Soc. Law?')); wr('tools/tr_typos.tsv', 'demo\ten\t17b\tLaw?\tSoc. Law?\told\ndemo\ten\t17a\tA rule\tThe rule\tnew\n'); ok('… nor when another word of the translation changes', run() == 0); wr('tools/tr_typos.tsv', 'demo\ten\t17b\tSoc. Law?\tSocrates. Law?\ttypo\n')
x = two('Soc. What is law? Hipp. A rule.', 'Soc. Law?'); x['tr'] = {}; wr('data/demo.json', x); ok('a translation removed → refused', run() == 1)
# --- the Russian Crito is what the transcription of the print of 1903 gives, on the site too
import extract_solovyov1903 as X3
x3 = X3.sections(); rd = lambda f: json.load(open(os.path.join(H, '..', f), encoding='utf8'))
ok('Crito ru: transcription = tools/rus_crito.json = data/crito.json', x3 == rd('tools/rus_crito.json') == rd('data/crito.json')['tr']['ru'] and len(x3) == 59)
x4 = X3.apology(); ok('Apology ru: transcription = tools/rus_solovyov_apology.json = data/apology.json, 125 sections', x4 == rd('tools/rus_solovyov_apology.json') == rd('data/apology.json')['tr']['ru'] and len(x4) == 125, len(x4))
ok('spelling rules: endings, ѣ і ѳ, together and apart', X3.modern('всякаго хорошія дѣла, еслибы онѣ, въ Ѳивы; разсчетъ, чужаго') == 'всякого хорошие дела, если бы они, в Фивы; расчет, чужого', X3.modern('всякаго хорошія дѣла, еслибы онѣ, въ Ѳивы; разсчетъ, чужаго'))
ok('… words and odd commas of the print stay', X3.modern('что ты наше, порожденіе, бывши обязанъ') == 'что ты наше, порождение, бывши обязан'); ok('… чтò keeps its stress mark', X3.modern('чтò сдѣлаешь ты') == 'что\u0301 сделаешь ты')
# --- a translation replaced as a whole (Crito, December 23, 2026: the text was not the one of the named translator)
import hashlib
wr('tools/tr_typos.tsv', ''); wr('tools/tr_added.tsv', '# none\n'); wr('tools/tr_section_moves.tsv', MV); N_ = two('Socr. The law, what is it?', 'Socr. A law is what?'); src = N_['tr']['en']; wr('tools/new.json', src); wr('data/demo.json', N_)
hs = hashlib.sha256(' '.join(src.values()).encode('utf8')).hexdigest(); RP = lambda h, n=1, l='en': f'demo\t{l}\t{h}\ttools/new.json\t2026-12-23\twhy\t{n}\n'
ok('another translation without a declaration → refused', run() == 1); wr('tools/tr_replaced.tsv', RP(hs)); ok('… declared with its hash and source → accepted; the old moves are history', run() == 0)
wr('tools/tr_replaced.tsv', RP(hs, 0)); ok('… old moves not counted as history → refused', run() == 1); wr('tools/tr_replaced.tsv', RP(hs, 1, 'ru')); ok('… declared for another language → refused', run() == 1); wr('tools/tr_replaced.tsv', RP(hs))
wr('data/demo.json', two('Socr. The law, what is it?', 'Socr. A law is that?')); ok('… one word other than declared → refused', run() == 1)
wr('data/demo.json', two('Socr. The law, what is it? Socr.', 'A law is what?')); ok('… the same words, cut otherwise than in the source file → refused', run() == 1)
wr('tools/tr_replaced.tsv', ''); wr('tools/tr_section_moves.tsv', '')
# --- a translation taken off the site for its rights (December 23, 2026)
gone = json.loads(json.dumps(two('Socr. The law, what is it?', 'Socr. A law is what?'))); gone['tr'] = {k: v for k, v in gone['tr'].items() if k != 'en'}; wr('data/demo.json', gone)
ok('a translation removed without a declaration → refused', run() == 1); wr('tools/tr_withdrawn.tsv', 'demo\ten\tsha\ttools/eng_x.json\tN. N.\t2026-12-23\trights\n'); ok('… declared as withdrawn → accepted', run() == 0); wr('tools/tr_withdrawn.tsv', 'demo\tru\tsha\ttools/x.json\tN. N.\t2026-12-23\trights\n'); ok('… another language declared → refused', run() == 1); wr('tools/tr_withdrawn.tsv', '')
RT = os.path.join(H, '..'); WD = [l.rstrip('\n').split('\t') for l in open(os.path.join(RT, 'tools/tr_withdrawn.tsv'), encoding='utf8') if l.strip() and l[0] != '#']
ok('what is withdrawn stands neither in data/ nor in tools/', not [r[0] for r in WD if json.load(open(os.path.join(RT, 'data', r[0] + '.json'), encoding='utf8'))['tr'].get(r[1]) or os.path.exists(os.path.join(RT, r[3]))], WD)
# --- words of a section put in their right place (Rouse 81.11): the same words, the text unchanged
import key_check as K
order = lambda o, **k: text(W=[text()['W'][i] for i in o], **k); al = lambda x, y: K.align(x, y)
ok('moved words are found again when the new order is the text', al(order([1, 2, 0]), text()) == ({0: 1, 1: 2, 2: 0}, []), al(order([1, 2, 0]), text()))
ok('words moved out of the order of the text → lost', al(text(), order([1, 2, 0]))[1] != [])
ok('words moved while the text changed too → lost', al(order([1, 2, 0], g='τί ἐστιν ὁ νόμος;'), text())[1] != [])
# --- ledger
os.environ['ANAGNOSIS_ROOT'] = T; import checks as C
C.R = T
def led(*l): w('tools/stages/checks.tsv', '\n'.join(l) + '\n'); return ' '.join(C.problems()[0])
w('tools/stages/works.tsv', 'demo|plato|managed|\n')
ok('a full check of all words', led('demo|word cards|agents-full|3|3|d|n') == '', led('demo|word cards|agents-full|3|3|d|n'))
ok('"full" with a part → refused', 'sample' in led('demo|word cards|main-full|2|3|d|n')); ok('a sample stays a sample', led('demo|word cards|sample|2|3|d|n') == '')
ok('wrong total → refused', 'another state' in led('demo|word cards|agents-full|9|9|d|n')); ok('human without a signature → refused', 'signed' in led('demo|word cards|human|3|3|d|n'))
w('tools/review_log.tsv', 'demo|all|ai|d|every card\n'); ok('review_log "all" resting on a sample → refused', 'does not say by whom' in led('demo|word cards|sample|2|3|d|n')); ok('an unknown kind → refused', 'kind' in led('demo|word cards|ai|3|3|d|n'))
# --- one register of page images
import print_register as PR
PR.R = T; w('data/demo.json', json.dumps(text())); pc = 'demo|17a|τί [ἐστι] νόμος|Burnet; leaf n1|Claude (AI)|d\n'; rs = 'demo|17a|τί ⟦ἐστι⟧ νόμος|τί [ἐστι] νόμος|scan, n1|restored|r\n'
w('tools/text_corrections.tsv', 'demo|17.1|τί νόμος|τί [ἐστι] νόμος|omission|Burnet|words Burnet prints in his text in [ ]: restored|after τί: ἐστι\n')
def reg(a, b): w('tools/stages/print_checks.tsv', a); w('tools/stages/restored_signs.tsv', b); return ' '.join(PR.problems()[0])
ok('a restored word with its page in either file', reg(pc, '') == '' and reg('', rs) == '', reg('', rs)); ok('the same sign in both files → refused', 'both files' in reg(pc, rs))
ok('a restored word without a page → refused', 'no page is recorded' in reg('', '')); ok('a place that does not exist → refused', 'no such section' in reg('', rs + rs.replace('17a', '99b')))
# --- check.sh: what could not run is not a pass
S = os.path.join(T, 'chk'); os.makedirs(os.path.join(S, 'tools')); os.makedirs(os.path.join(S, 'bin')); shutil.copy(os.path.join(H, 'check.sh'), os.path.join(S, 'tools'))
def chk(body, *a):
    p = os.path.join(S, 'bin', 'python3'); open(p, 'w').write('#!/bin/bash\n' + body + '\n'); os.chmod(p, 0o755)
    r = subprocess.run(['bash', 'tools/check.sh', *a], cwd=S, env=dict(os.environ, PATH=os.path.join(S, 'bin') + ':' + os.environ['PATH']), capture_output=True, text=True); return r.returncode, r.stdout
ok('check.sh: everything ran → 0', chk('exit 0')[0] == 0 and 'ALL CHECKS PASSED' in chk('exit 0')[1]); ok('check.sh: a failure → 1', chk('[[ "$1" == *test_corpus* ]] && exit 1; exit 0')[0] == 1)
q = chk('[[ "$1" == *verbs_vs_lemming* ]] && echo "SKIPPED: no Lemming database"; exit 0'); ok('check.sh: one check could not run → 3, not a pass', q[0] == 3 and 'ALL CHECKS PASSED' not in q[1] and 'INCOMPLETE' in q[1], q)
q = chk('if [[ "$1" == *test_ptc* ]]; then echo "SKIPPED: attestation"; seq 9; fi; exit 0'); ok('check.sh: a skipped part above the lines shown is not lost', q[0] == 3 and 'attestation' in q[1] and 'participles\tpartly run' in q[1], q)
rep = os.path.join(T, 'rep.tsv'); os.environ['ANAGNOSIS_CHECK_REPORT'] = rep; chk('[[ "$1" == *verbs_vs* ]] && { echo "SKIP: no database"; exit 2; }; [[ "$1" == *test_data* ]] && exit 1; exit 0'); del os.environ['ANAGNOSIS_CHECK_REPORT']; r = {l.split('\t')[0]: l.split('\t')[1] for l in open(rep)}
q = subprocess.run([sys.executable, os.path.join(H, "check_summary.py"), rep, "1"], capture_output=True, text=True); ok("summary for GitHub: failure on top, a check that did not run is named with a warning", q.stdout.startswith("## FAILED") and "| verb tables against Lemming | **not run** |" in q.stdout and "::warning title=Check not run: verb tables against Lemming" in q.stderr, q.stdout[:300])
ok('check.sh: the report names every check with its state', r['verb tables against Lemming'] == 'not run' and r['data structure'] == 'FAILED' and r['decisions'] == 'passed' and len(r) > 20, r)
q = chk('[[ "$1" == *test_browser* ]] && { echo "SKIP: no browser"; exit 2; }; exit 0'); ok('check.sh: no browser → 3', q[0] == 3, q); ok('check.sh --no-browser → 3', chk('exit 0', '--no-browser')[0] == 3)
# what the gate demands: a producer, a built-in check or a tool taken out of the registry must be taken out here too, on purpose
import stages as ST
ST.ROOT = os.path.dirname(H); ST.SD = os.path.join(ST.ROOT, 'tools', 'stages'); os.environ.pop('ANAGNOSIS_ROOT', None)       # the real site, not the demo above
DEMAND = {('plato', 'A02'): 'mtp burnet', ('plato', 'A03'): 'signs', ('plato', 'A05'): 'speakers speech_cuts cuts +cuts_read +tr_read', ('prose', 'A02'): 'edition print punct', ('prose', 'A05'): 'cuts +tr_read',
          ('plato', 'A06'): 'morpheus lemming', ('prose', 'A06'): 'morpheus lemming', ('plato', 'A01'): 'align', ('prose', 'A01'): 'align', ('plato', 'A08'): 'new_lemmas +glosses', ('prose', 'A08'): 'new_lemmas +glosses', ('plato', 'A12'): 'grammar', ('prose', 'A12'): 'grammar'}
REGI = ST.registry()
for (prof, sid), want in DEMAND.items():
    w0 = next(w_ for w_, v in ST.works().items() if v['profile'] == prof); st_ = ST.stage(REGI, w0, sid); have = {p['name'] for p in st_.get('producers', [])} | {'+' + b for b in st_.get('builtin', [])}
    ok(f'registry: {prof} {sid} demands {want}', set(want.split()) <= have, sorted(have))
PB = {'apology': 'en ka ru', 'euthyphro': 'en ka ru ru2', 'crito': 'en ka ru', 'phaedo': 'en ka ru ru2', 'alcibiades': 'en ka ru ru2', 'hippiasmajor': 'en ka ru ru2', 'laches': 'en ka ru ru2', 'charmides': 'en ka ru ru2', 'ion': 'en ka ru ru2', 'protagoras': 'en ka ru ru2', 'meno': 'en ka ru ru2', 'gorgias': 'en ka ru ru2', 'phaedrus': 'en ka ru ru2', 'psymposium': 'en ka ru ru2', 'theaetetus': 'en ka ru ru2', 'sophist': 'en ka ru ru2', 'statesman': 'en ka ru ru2', 'anabasis': 'en ka ru', 'cyropaedia': 'en ka ru', 'memorabilia': 'en ka ru', 'xapology': 'en ka ru', 'symposium': 'en ka ru', 'oeconomicus': 'en ka ru', 'parmenides': 'en ka ru ru2'}
ok('registry: the works excused from the reading for the sense may only become fewer', all(w_ in PB and set(v) <= set(PB[w_].split()) for w_, v in REGI['sense_reading']['published_before'].items()), REGI['sense_reading']['published_before'])
ok('registry: Plato is compared with --dialogue, prose with the full sensitivity', '--dialogue' in next(p['cmd'] for p in ST.stage(REGI, 'crito', 'A05')['producers'] if p['name'] == 'cuts') and '--dialogue' not in next(p['cmd'] for p in ST.stage(REGI, 'anabasis', 'A05')['producers'] if p['name'] == 'cuts'))
import tr_align as TA_
full, talk = len(TA_.cuts('crito', ['en'])[0]), len(TA_.cuts('crito', ['en'], TA_.DIALOGUE_GAIN, ends=False)[0]); q = subprocess.run([sys.executable, os.path.join(H, 'tr_align.py'), '--greek', '--dialogue', 'crito', 'en'], capture_output=True, text=True).stdout
ok('tr_align --dialogue is the milder setting and is what the option gives', talk < full and f'reported {talk}\n' in q, (talk, full, q[-60:]))
keep = ST.rows; ST.rows = lambda p, sep='|': [] if p.endswith('checks.tsv') else keep(p, sep); e_ = ST.chk_cuts_read('crito')[0]; ST.rows = keep; ok('cuts_read: without its lines in the ledger a managed text is refused, with them it passes', len(e_) == 2 and not ST.chk_cuts_read('crito')[0], e_)
q = subprocess.run([sys.executable, os.path.join(H, 'tr_align.py'), '--sheet', 'crito', 'en', '43c'], capture_output=True, text=True).stdout; c43 = json.load(open(os.path.join(H, '..', 'data', 'crito.json'), encoding='utf8'))['tr']['en']['43c']; ok('tr_align --sheet: ◆ stands where the section begins', '◆ ' + ' '.join(c43.split()[:8]) in q, q[-300:])
class X_: name, pre, out, d = 'demo', '', T, {'pages': [['1', [[1, 'τί ἐστιν;', [1, 2]]]]]}
for n_, P_ in (('punct', ST.par_punct), ('print', ST.par_print), ('edition', ST.par_edition)):
    open(os.path.join(T, n_ + '.tsv'), 'w', encoding='utf8').write('kind\tsection\tsite\tprint\ttoken\tleaf\nk\t1.1\ta\tb\t1\tn1\nk\t1.1\ta\tb\t1\tn1\n'); i_ = P_(X_, '2 site tokens')[0]; ok(f'{n_}: every row of the report becomes an item of its own', len(i_) == 2 and i_[0][0] != i_[1][0], i_)
ok('publish.sh: any exit code of check.sh but 0 stops the publication', any(l.strip().startswith('tools/check.sh || {') and 'exit 1' in l for l in open(os.path.join(H, 'publish.sh'), encoding='utf8')))
# sections of a translation added by an AI: the table, the data and the fingerprint
WANT = {}
for l in open(os.path.join(H, 'tr_added.tsv'), encoding='utf8'):
    if l.strip() and l[0] != '#': r_ = l.split('|'); WANT.setdefault(r_[0], {}).setdefault(r_[1], []).append(r_[2])
import glob
HAVE = {os.path.basename(f)[:-5]: d_['TA'] for f in glob.glob(os.path.join(H, '..', 'data', '*.json')) for d_ in [json.load(open(f, encoding='utf8'))] if isinstance(d_, dict) and d_.get('TA')}
for t_, v in WANT.items():
    d_ = json.load(open(os.path.join(H, '..', 'data', t_ + '.json'), encoding='utf8')); ok(f'sections added by an AI: {t_} has them, written as the page writes its keys', all(k in d_['tr'].get(l, {}) for l, ks in v.items() for k in ks))
ok('sections added by an AI: marked in the data as in tr_added.tsv', WANT == HAVE, (WANT, HAVE))
from provenance_tables import under
ALL = {os.path.basename(f)[:-5]: d_ for f in glob.glob(os.path.join(H, '..', 'data', '*.json')) for d_ in [json.load(open(f, encoding='utf8'))] if isinstance(d_, dict) and 'W' in d_}
ok('notes under a translation: in the data as in tr_notes.tsv, each under a section that exists', all((d_.get('TX') or {}) == under(t_) and all(k in d_['tr'][l] for l, v in under(t_).items() for k in v) for t_, d_ in ALL.items()) and any(d_.get('TX') for d_ in ALL.values()))
x_ = two('Soc. What is law?', 'Law.'); f0 = ST.fingerprints('demo', [('', x_)], {'gov': {}, 'par': {}})['tr']; x_['TA'] = {'en': ['17b']}; f1 = ST.fingerprints('demo', [('', x_)], {'gov': {}, 'par': {}})['tr']; ok('the mark belongs to the fingerprint of its section only', f0['en:17b'] != f1['en:17b'] and f0['en:17a'] == f1['en:17a'])
open(os.path.join(T, 'r3.tsv'), 'w').write('data\tpassed\t\nbrowser\tnot run\tno browser\n'); q = subprocess.run([sys.executable, os.path.join(H, 'check_summary.py'), os.path.join(T, 'r3.tsv'), '3'], capture_output=True, text=True); ok('summary: a check that did not run is no pass', q.stdout.startswith('## INCOMPLETE') and '1 passed' in q.stdout and '1 not run' in q.stdout, q.stdout[:200])
q = subprocess.run([sys.executable, os.path.join(H, 'check_summary.py'), os.path.join(T, 'r3.tsv'), '0'], capture_output=True, text=True); ok('summary: nor when the exit code is 0 by mistake', q.stdout.startswith('## INCOMPLETE'), q.stdout[:100])
# logged corrections must be in the data: a merge that falls back to main looks like "no change" to a comparison with main
Z = os.path.join(T, 'log'); LG = lambda greek, tr: (w('log/data/demo.json', json.dumps({'pages': [['1', [[1, 'α', [1, 1]], [2, greek, [2, 3]]]]], 'tr': {'en': {'1.1': 'a', '1.2': tr}}})), D.logged(Z))[1]
w('log/tools/tr_section_moves.tsv', 'demo\ten\t1.2 now starts «old» (+1 words)\ndemo\ten\t1.2 now starts «right words» (-2 words)\n'); w('log/tools/text_corrections.tsv', 'demo|1.2|x|τὸν βίον|k|s|r\ndemo|1.2|βίον|βίον [ὅλον]|k|s|r\n')
ok('logged: the data are what the logs say', LG('τὸν βίον [ὅλον]', 'right words here') == [], LG('τὸν βίον [ὅλον]', 'right words here')); ok('logged: a cut fallen back is seen', len(LG('τὸν βίον [ὅλον]', 'old right words')) == 1); ok('logged: a correction fallen back is seen', len(LG('τὸν βίων', 'right words')) >= 1)
real = D.logged(); ok('logged: every logged move and correction of the site is in the data', not real, real[:5])
shutil.rmtree(T); print(f'origin, other texts, ledger: FAIL {bad}'); sys.exit(1 if bad else 0)
