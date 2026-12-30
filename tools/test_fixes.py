#!/usr/bin/env python3
"""Regression tests for single fixes of the tools (each case names the defect it guards against).
The stage journal has its own tests (test_stages.py), alt_forms.py its own (test_alt_forms.py)."""
import importlib.util, json, os, re, shutil, subprocess, sys, tempfile
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here); fails = []; N = [0]
def ok(name, cond, out=''):
    N[0] += 1
    if not cond: fails.append(f'{name}  {str(out)[-300:]}')
T = tempfile.mkdtemp(prefix='fix_')
def w(rel, s):
    p = os.path.join(T, rel); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf8').write(s if isinstance(s, str) else json.dumps(s, ensure_ascii=False))
try:
    # a text of 4 words; lemma 2 has no token (left over after a lemma correction)
    L = [['ἑβδομήκοντα', 'ἑβδομήκοντα', 'numeral', 'seventy', 'семьдесят', 1, 'სამოცდაათი'], ['ἔτος', 'ἔτος, ους, τό', 'noun', 'year', 'год', 1, 'წელი'],
         ['ἄγνωστος', 'ἄγνωστος', 'verb', '', '', 0, ''], ['μέρος', 'μέρος, ους, τό', 'noun', 'part', 'часть', 1, 'ნაწილი'], ['ὁ', 'ὁ, ἡ, τό', 'definite article', 'the', '', 1, '']]
    D = {'W': [['ἑβδομήκοντα', 0, 0], ['ἔτη', 1, 0], ['τὸ', 4, 0], ['μέρος', 3, 0]], 'L': L, 'P': [['x', 'x', 'x']], 'pages': [['1', [['1', 'ἑβδομήκοντα ἔτη τὸ μέρος', [1, 4]]]]], 'R': '----', 'Rsrc': 'manual'}
    w('data/demo.json', D); w('data/adjs.json', {'ἑβδομήκοντα': 'indecl'}); w('data/nouns.json', {}); w('data/gov.json', {})
    w('tools/stages/works.tsv', 'demo|study|managed|\n'); w('tools/stages/registry.json', {'stages': {}, 'profiles': {'study': []}})
    os.environ['ANAGNOSIS_ROOT'] = T; os.environ['ANAGNOSIS_OUT'] = os.path.join(T, 'out')
    sp = importlib.util.spec_from_file_location('stages', os.path.join(here, 'stages.py')); S = importlib.util.module_from_spec(sp); sp.loader.exec_module(S)
    err, n = S.chk_paradigms('demo'); ok('F1 an indeclinable word (adjs.json: "indecl") is not a broken table (A11 failed on ἑβδομήκοντα, Crito)', not err and n >= 1, err)
    w('data/adjs.json', {'ἑβδομήκοντα': ['a|b', 'a|b', 'a|b']}); err, n = S.chk_paradigms('demo'); ok('F1 a table with the wrong number of cells is still reported', any('not 3 × 10' in e for e in err), err)
    os.makedirs(os.path.join(T, 'o'), exist_ok=True); X = S.Part('', 'demo', D, os.path.join(T, 'o')); items, a, b = S.prod_new_lemmas(X, None)
    ids = {i[0] for i in items}; ok('F2 new lemmas: an entry no word of the text has is not listed (εἰστερέω, ἐξάγνυμι in the Crito)', 'lemma:ἄγνωστος' not in ids and 'lemma:ἔτος' in ids and a == 4, (ids, a))
    # roles.py: hand corrections of sentence members
    os.makedirs(os.path.join(T, 'tools'), exist_ok=True); src = open(os.path.join(here, 'roles.py'), encoding='utf8').read()
    xml = os.path.join(T, 'gx') + '/'; os.makedirs(xml)
    open(os.path.join(xml, '9999-001.xml'), 'w', encoding='utf8').write('<sentence id="1" analysis="manual">\n' + ''.join(
        f'<word id="{i}" form="{f}" postag="{pt}" relation="{rel}" head="{h}"/>\n' for i, (f, pt, rel, h) in enumerate(
            [('ἑβδομήκοντα', 'm--------', 'ATR', 2), ('ἔτη', 'n-p---na-', 'SBJ', 0), ('τὸ', 'l-s---na-', 'ATR', 4), ('μέρος', 'n-s---na-', 'SBJ', 0)], 1)))
    src = src.replace("GX = '/tmp/gt/glaux/xml/'", f'GX = {xml!r}').replace("TEXTS = {", "TEXTS = {'demo': ('9999-001', None), ", 1)
    open(os.path.join(T, 'tools', 'roles.py'), 'w', encoding='utf8').write(src)
    [shutil.copy(os.path.join(here, x), os.path.join(T, 'tools', x)) for x in ('insert_tokens.py', 'token_select.py')]; w('tools/role_fixes.tsv', '# none\n')
    def roles(): r = subprocess.run([sys.executable, os.path.join(T, 'tools', 'roles.py'), 'demo'], capture_output=True, text=True); return r.returncode, r.stdout + r.stderr, json.load(open(os.path.join(T, 'data/demo.json')))['R']
    rc, out, R = roles(); ok('F3 roles.py without corrections: the member comes from the tree', rc == 0 and R[3] == 's', (out, R))
    w('tools/role_fixes.tsv', '# c\ndemo|1.1|μέρος|d|adverbial accusative\n'); rc, out, R = roles()
    ok('F3 roles.py applies tools/role_fixes.tsv (τὸ σὸν μέρος, Crit. 45d, was shown as a subject)', rc == 0 and R[3] == 'd' and R[1] == 's' and 'hand corrections: 1' in out, (out, R))
    w('tools/role_fixes.tsv', 'demo|1.1|μέρος#2|d|x\n'); rc, out, R = roles(); ok('F3 a correction that names no word of the section stops the run', rc != 0 and 'no such word' in out, out)
    w('tools/role_fixes.tsv', 'demo|1.1|μέρος|z|x\n'); rc, out, R = roles(); ok('F3 an unknown member code stops the run', rc != 0, out)
    # words put back into a published text (Burnet's [ ]): what is tied to the others moves along, GLAUx is aligned past them
    sp = importlib.util.spec_from_file_location('it', os.path.join(here, 'insert_tokens.py')); IT = importlib.util.module_from_spec(sp); sp.loader.exec_module(IT)
    d = {'W': [[x, 0, 0, '', ''] for x in 'abcd'], 'pages': [['1', [[1, 'a b', [1, 2]], [2, 'c d', [3, 4]]]]], 'R': 'sopd', 'S': 'xXxx', 'Q': 'iaia', 'C': [[2, 'k', [3], [1]]], 'I': [[[1, 2], 'e']], 'PC': {'2': 'g'}, 'AC': {'3': 1}, 'TN': {'1': 2}}
    IT.insert_tokens(d, 2, ['y', 'z'], d['pages'][0][1][1])
    ok('F10 insert_tokens at the start of a section', [x[0] for x in d['W']] == list('abyzcd') and [q[2] for q in d['pages'][0][1]] == [[1, 2], [3, 6]] and d['R'] == 'so--pd' and d['S'] == 'xX--xx' and d['Q'] == 'ia--ia' and d['C'] == [[4, 'k', [5], [1]]] and d['I'] == [[[1, 4], 'e']] and d['PC'] == {'4': 'g'} and d['AC'] == {'5': 1} and d['TN'] == {'1': 2}, d)
    IT.insert_tokens(d, 2, ['q'], d['pages'][0][1][0]); ok('F10 insert_tokens at the end of a section', [q[2] for q in d['pages'][0][1]] == [[1, 3], [4, 7]] and d['R'] == 'so---pd', d)
    # signs inside a word, and a section border put where the print has it (Cyr. 4.2.24, 6.1.39, 4.4.3)
    ok('F11 strip_signs: the word the editor reads', [IT.strip_signs(x) for x in ('[ἀνα]λεγόμενον,', '⟨κατα⟩καινόντων·', '[παρ]έχοιμι.', 'Ἀγάθων⟨ος⟩', '[καὶ]', 'ἄρα[,', 'ὁρᾷς;')] == ['λεγόμενον', 'κατακαινόντων', 'ἔχοιμι', 'Ἀγάθωνος', 'καὶ', 'ἄρα', 'ὁρᾷς'])
    bl = ['demo', '4.2', 'καλὰ', 'καλὰ ἔλεγον.', 'section border', 's', 'r', 'border: the first 1 word of 4.3 belong here']; B0 = lambda: {'W': [[x, 0, 0, '', ''] for x in ('τὰ', 'καλὰ', 'ἔλεγον', 'ὁ', 'δὲ')], 'L': [['x', 'x', 'noun', '', '', 5, '']], 'P': [['p']], 'pages': [[4, [[2, 'τὰ καλὰ', [1, 2]], [3, 'ἔλεγον. ὁ δὲ', [3, 5]]]]]}
    d = B0(); first = IT.move_border(d, bl); again = IT.move_border(d, bl)
    ok('F11 move_border: once, text and numbers together', first is True and again is None and d['pages'][0][1] == [[2, 'τὰ καλὰ ἔλεγον.', [1, 3]], [3, 'ὁ δὲ', [4, 5]]] and [x[0] for x in d['W']] == [x[0] for x in B0()['W']], d)
    import collections, key_check as KC
    ctx = type('X', (), dict(corr=[bl], signs=[], allow={}, used=set(), old=collections.defaultdict(str), new=collections.defaultdict(str))); none = type('Y', (ctx,), dict(corr=[]))
    ok('F11 key_check: a moved border with its line → accepted, without it → refused', KC.compare('demo', B0(), d, ctx)['bad'] == [] and KC.compare('demo', B0(), d, none)['bad'] != [], KC.compare('demo', B0(), d, ctx))
    if shutil.which('node'):
        js = open(os.path.join(here, '..', 'js', 'app.js'), encoding='utf8').read(); fn = js[js.index('function sectionHTML('):js.index('function vocabHTML(')]
        def spans(txt, words):
            r = subprocess.run(['node', '-e', f"const S={{on:{{}}}},esc=x=>x;let sameLem=null;const D={{W:{json.dumps([[x, 0, 0, '', ''] for x in words], ensure_ascii=False)}}};{fn};console.log(sectionHTML({json.dumps(txt, ensure_ascii=False)},[1,{len(words)}]))"], capture_output=True, text=True); return re.findall(r'<span[^>]*>(.*?)</span>', r.stdout), re.sub('<[^>]*>', '', r.stdout.rstrip('\n')), r.stderr
        for txt, words, want in (('οὗτοι δὲ ⟨κατα⟩καινόντων· τοῦτο', ['οὗτοι', 'δὲ', 'κατακαινόντων', 'τοῦτο'], ['οὗτοι', 'δὲ', '⟨κατα⟩καινόντων', 'τοῦτο']), ('λόγον ἂν [παρ]έχοιμι.', ['λόγον', 'ἂν', 'ἔχοιμι'], ['λόγον', 'ἂν', 'έχοιμι']),
                                 ('χρόνον [ἀνα]λεγόμενον', ['χρόνον', 'λεγόμενον'], ['χρόνον', 'λεγόμενον']), ('ὁ Ἀγάθων⟨ος⟩. ταῦτ’ ἄρα[, ἔφη,] ἐγὼ', ['ὁ', 'Ἀγάθωνος', 'ταῦτ’', 'ἄρα', 'ἔφη', 'ἐγὼ'], ['ὁ', 'Ἀγάθων⟨ος⟩', 'ταῦτ’', 'ἄρα', 'ἔφη', 'ἐγὼ'])):
            g = spans(txt, words); ok(f'F11 app.js: every word with a sign inside keeps its card ({txt[-14:]})', g[0] == want and g[1] == txt, g)
    D3 = json.loads(json.dumps(D)); D3['W'].insert(2, ['τὸ', 0, 0, '', '']); D3['pages'] = [['1', [[1, 'ἑβδομήκοντα ἔτη [τὸ] τὸ μέρος', [1, 5]]]]]; w('data/demo.json', D3)
    w('tools/role_fixes.tsv', "demo|1.1|τὸ#1|t|word in Burnet's [ ] restored 2026-12-22\n"); rc, out, R = roles(); ok('F10 roles.py: a restored word does not take the place of the word GLAUx has', rc == 0 and len(R) == 5 and R[3] == 't' and R[4] == 's' and 'aligned 4 of 4' in out, (out, R))
    w('data/demo.json', D)
    # speaker_check.py: a label that only repeats the speaker of the section before is not a change of speaker
    shutil.copy(os.path.join(here, 'speaker_check.py'), os.path.join(T, 'tools'))
    D2 = dict(D, pages=[['1', [[1, 'α β', [1, 2]], [2, 'γ δ', [3, 4]]]]], tr={'en': {'1a': 'Soc. One. Crito. Two. Soc. Three goes on', '1b': 'Soc. and on. Crito. Four.'}})
    w('data/crito.json', D2); w('spk.json', {'1a': [['ΣΩ.', 1], ['ΚΡ.', 2], ['ΣΩ.', 2]], '1b': [['ΚΡ.', 4]]})
    def spk(t='crito'): r = subprocess.run([sys.executable, os.path.join(T, 'tools', 'speaker_check.py'), t, os.path.join(T, 'spk.json')], capture_output=True, text=True); spk.rc = r.returncode; return r.stdout, r.stderr
    o, e = spk(); ok('F4 speaker_check.py: a label repeating the speaker who was speaking at the end of the section before is no difference (6 false alarms in the Crito)', o.strip() == '' and '0 differences' in e, o + e)
    D2['tr']['en']['1b'] = 'Crito. and on. Soc. Four.'; w('data/crito.json', D2); o, e = spk(); ok('F4 a really different speaker is still reported', 'crito\ten\t1b' in o, o + e)
    # speaker_check.py: it says so when it cannot see a speaker (Theaetetus, Sophist, Statesman, Alcibiades, Hippias Major were 'compared' without their speakers)
    SC_ = importlib.util.spec_from_file_location('speaker_check', os.path.join(here, 'speaker_check.py')); SC = importlib.util.module_from_spec(SC_); SC_.loader.exec_module(SC)
    w('spk.json', {'1a': [['ΣΩ.', 1], ['ΕΡΜ.', 2]], '1b': [['ΣΩ.', 4]]}); o, e = spk(); ok("F13 a speaker of Burnet's not in the table → exit 2, not '0 differences'", spk.rc == 2 and 'NOT COVERED' in e and 'differences' not in e, o + e)
    w('spk.json', {'1a': [['ΣΩ.', 1], ['ΚΡ.', 2]], '1b': [['ΣΩ.', 4]]}); D2['tr']['en'] = {'1a': 'Soc. One. Kriton. Two.', '1b': 'Soc. Four.'}; w('data/crito.json', D2); o, e = spk(); ok('F13 a speaker whose name in the translation is unknown → exit 2', spk.rc == 2 and 'never found' in e, o + e)
    w('data/unknown.json', D2); o, e = spk('unknown'); ok('F13 a dialogue without a table → stops', spk.rc != 0 and 'no table' in e, o + e)
    w('spk.json', {}); o, e = spk(); ok('F13 no speakers at all in a dialogue that is not narrated → exit 2', spk.rc == 2, o + e); w('data/parmenides.json', D2); o, e = spk('parmenides'); ok('F13 a narrated dialogue: said plainly that nothing is compared', spk.rc == 0 and 'nothing compared' in e, o + e)
    lab = lambda t, x: (SC.use(t), ' '.join(SC.labels(x)))[1]
    ok('F13 two-word names', lab('statesman', 'Str. Yes? Y. Soc. No. Soc. Why? Theo. So.') == 'ΞΕ. ΝΕ. ΣΩ. ΣΩ. ΘΕΟ.' and lab('statesman', 'Сокр. Мл. Да. Ин. Так. Сокр. Нет. უმცროსი სოკრატე: კი.') == 'ΝΕ. ΣΩ. ΞΕ. ΣΩ. ΝΕ. ΣΩ.', lab('statesman', 'Сокр. Мл. Да. Ин. Так. Сокр. Нет.'))
    ok('F13 capitals', lab('theaetetus', 'SOC. One. THEAET. Two.') == 'ΣΩ. ΘΕΑΙ.'); ok('F13 a name inside a sentence is no label', lab('theaetetus', 'Сократ: как говорил Феодор: да, Теэтет: нет.') == 'ΣΩ.' and lab('crito', 'Socrates. Why, Crito. Crito. Yes, Socrates.') == 'ΣΩ. ΚΡ.')
    ok('F13 an abbreviation after a sentence printed without its stop', lab('sophist', 'come into existence Theaet. What do you mean?') == 'ΘΕΑΙ.')
    # speaker_align.py: a cut in the middle of the speech before, which leaves the names of the section unchanged (Crito 43c, Fowler)
    shutil.copy(os.path.join(here, 'speaker_align.py'), os.path.join(T, 'tools')); GW = [[x, 0, 0] for x in 'α β γ δ ε ζ η θ'.split()]
    def cut(a, b):
        w('data/crito.json', dict(D, W=GW, pages=[['1', [[1, 'α β γ δ', [1, 4]], [2, 'ε ζ η θ', [5, 8]]]]], tr={'en': {'1a': a, '1b': b}})); w('spk.json', {'1a': [['ΣΩ.', 1]], '1b': [['ΚΡ.', 5]]})
        return subprocess.run([sys.executable, os.path.join(T, 'tools', 'speaker_align.py'), 'crito', os.path.join(T, 'spk.json')], capture_output=True, text=True).stdout.replace('CHECKED\t2\n', '')
    ok('F14 the cut at the speech → nothing', cut('Soc. It would be absurd if at my age I minded.', 'Crito. Other men mind.') == ''); o = cut('Soc. It would be absurd', 'if at my age I minded. Crito. Other men mind.'); ok('F14 the cut before the speech → found, with the words to move', 'crito\ten\t1b\tspeech\t-6' in o, o)
    o = cut('Soc. It would be absurd if at my age I minded. Crito. Other', 'men mind.'); ok('F14 the cut after the beginning of the speech → found', 'crito\ten\t1b\tspeech\t2' in o, o)
    def inner(a, b):      # the Greek section begins INSIDE Crito's speech
        w('data/crito.json', dict(D, W=GW, pages=[['1', [[1, 'α β γ δ', [1, 4]], [2, 'ε ζ η θ', [5, 8]]]]], tr={'en': {'1a': a, '1b': b}})); w('spk.json', {'1a': [['ΣΩ.', 1], ['ΚΡ.', 3]], '1b': []})
        return subprocess.run([sys.executable, os.path.join(T, 'tools', 'speaker_align.py'), 'crito', os.path.join(T, 'spk.json')], capture_output=True, text=True).stdout.replace('CHECKED\t2\n', '')
    ok('F14 a section beginning inside a speech, cut inside it → nothing', inner('Soc. Law? Crito. Other men', 'mind it too.') == ''); o = inner('Soc. Law', 'is what? Crito. Other men mind it too.'); ok('F14 … cut in the speech before → found', 'crito\ten\t1b' in o, o)
    # tr_align.py --greek: a sentence moved over a border without any speaker's name (real text, moved on purpose)
    TA_ = importlib.util.spec_from_file_location('tr_align', os.path.join(here, 'tr_align.py')); TA = importlib.util.module_from_spec(TA_); TA_.loader.exec_module(TA)
    env = os.environ.pop('ANAGNOSIS_ROOT', None); BK = TA.books('apology'); BK['apology'] = json.loads(json.dumps(BK['apology'])); TT = BK['apology']['tr']['en']; kk = [k for k, _ in TA.greek(BK['apology'])]; mv = []
    was = {x[1] for x in TA.cuts('apology', ['en'], D=BK)[0]}
    for a, b in zip(kk[10::4], kk[11::4]):
        w_ = TT[b].split(); c_ = next((n for n, x in enumerate(w_[:45]) if n > 6 and x[-1] in '.;?'), None)
        if c_ and b not in was: TT[a] += ' ' + ' '.join(w_[:c_ + 1]); TT[b] = ' '.join(w_[c_ + 1:]); mv.append(b)
    now_ = {x[1] for x in TA.cuts('apology', ['en'], D=BK)[0]}; hit = sum(b in now_ for b in mv); ok(f'F15 tr_align.py --greek finds at least a third of the clauses moved on purpose in a text without speakers ({hit} of {len(mv)})', len(mv) >= 12 and hit * 3 >= len(mv), (hit, len(mv)))
    os.environ['ANAGNOSIS_ROOT'] = T; D4 = dict(D, W=GW, scheme='stephanus', pages=[['1', [[1, 'α β γ δ', [1, 4]], [2, 'ε ζ η θ', [5, 8]]]]], tr={'en': {'1a': 'One two. Three', '1b': 'four. Five six.'}}); w('data/crito.json', D4); lg_ = os.path.join(T, 'mv.tsv'); rd = lambda: json.load(open(os.path.join(T, 'data', 'crito.json'), encoding='utf8'))['tr']['en']
    o = TA.move([('crito|en|1b', 'MOVE', 'Three four.')], lg_); ok('F16 a cut is moved to the words named, with its line in the log', rd() == {'1a': 'One two.', '1b': 'Three four. Five six.'} and 'crito\ten\t1b now starts «Three four. Five six.» (+1 words)' in open(lg_, encoding='utf8').read(), (rd(), o))
    def stops(rows):
        b_ = rd()
        try: TA.move(rows, lg_)
        except SystemExit: return rd() == b_
        return False
    ok('F16 words that are not there, an undecided place, an empty section → nothing written', stops([('crito|en|1b', 'MOVE', 'Seven')]) and stops([('crito|en|1b', 'UNSURE', '')]) and stops([('crito|en|1b', 'MOVE', 'One two.')])); TA.move([('crito|en|1b', 'KEEP', '')], lg_)
    os.environ.pop('ANAGNOSIS_ROOT')
    if env: os.environ['ANAGNOSIS_ROOT'] = env
    pl = [l.split('|')[0] for l in open(os.path.join(here, 'stages', 'works.tsv'), encoding='utf8') if l.strip() and l[0] != '#' and l.split('|')[1] == 'plato']
    ok('F13 every dialogue of Plato on the site has its speakers in the table or is named as narrated', pl and all(x in SC.SPEAKERS or x in SC.NARRATED for x in pl), [x for x in pl if x not in SC.SPEAKERS and x not in SC.NARRATED])
    adjs = json.load(open(os.path.join(os.path.dirname(here), 'data', 'adjs.json'), encoding='utf8'))
    badt = [k for k, v in adjs.items() if v != 'indecl' and not (isinstance(v, list) and len(v) >= 6 and all(isinstance(x, str) and x.count('|') == 9 for x in v[:3]) and all(isinstance(x, str) and len(x) == 10 for x in v[3:6]))]
    ok('F6 every adjective table has 3 × 10 cells and 3 × 10 marks, or is "indecl" (ἄχρως had 11 empty cells)', not badt, badt[:5])
    ok('F6 ἄχρως: Attic declension, the attested ἄχρων marked', adjs['ἄχρως'][2].split('|')[3] == 'ἄχρων' and adjs['ἄχρως'][5][3] == 'a' and adjs['ἄχρως'][0].split('|')[1] == 'ἄχρω')
    # mtp_base.py: the MTP text becomes the reading text, GLAUx's tokens are aligned with it
    def mod(name, path): sp = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
    MB = mod('mtp_base', os.path.join(here, 'mtp_base.py'))
    def base(text, forms, mtp, dashes=None):
        d = {'W': [[f, 0, 0, '', ''] for f in forms], 'pages': [['1', [[1, text, [1, len(forms)]]]]]}; log = []; c = MB.rebuild(d, {'1a': mtp}, dashes, log); return d['pages'][0][1][0], [x[0] for x in d['W']], c, log
    sc, W2, c, log = base('βοήθειά τις ταῦτα τῷ λόγῳ.', ['βοήθειά', 'τις', 'ταῦτα', 'τῷ', 'λόγῳ'], 'Βοήθειά τις ταῦτα ⟦τὰ γράμματα⟧ τῷ λόγῳ.')
    ok('F7 mtp_base: words Burnet brackets come into the text in [ ] and get tokens of their own', sc[1] == 'βοήθειά τις ταῦτα [τὰ γράμματα] τῷ λόγῳ.' and W2 == ['βοήθειά', 'τις', 'ταῦτα', 'τὰ', 'γράμματα', 'τῷ', 'λόγῳ'] and sc[2] == [1, 7] and c['new'] == 2, (sc, W2))
    sc, W2, c, log = base('οὔτε ἕν. ἧι δὲ μή;', ['οὔ', 'τε', 'ἕν', 'ἧι', 'δὲ', 'μή'], 'Οὔτε ἕν. Ἧι δὲ μή;', ('1a', 'Ἧι'))
    ok('F7 mtp_base: a split token stays split, Ἧι → ᾗ, a dash before a speech opening', sc[1] == 'οὔτε ἕν. — ᾗ δὲ μή;' and W2 == ['οὔ', 'τε', 'ἕν', 'ᾗ', 'δὲ', 'μή'], (sc, W2))
    sc, W2, c, log = base('ὁ Ζήνων λέγει νῦν', ['ὁ', 'Ζήνων', 'λέγει', 'νῦν'], 'Ὁ Ζήνων λέγει'); ok('F7 mtp_base: a word the MTP text does not have is reported as LOST, a name keeps its capital', c['lost'] == 1 and any(l.startswith('LOST') and 'νῦν' in l for l in log) and 'Ζήνων' in sc[1], log)
    CC = mod('mcc', os.path.join(here, 'eval', 'mtp_corpus_compare.py')); CC.ROOT = T
    import collections
    def cmp(ours, theirs):
        w('data/demo.json', {'W': [], 'pages': [['1', [[1, ours, [1, 1]]]]]}); rows = []; CC.compare('demo', {'parts': [{'sections': [{'ref': '1a', 'text': theirs}]}]}, rows, collections.defaultdict(collections.Counter)); return [r[2] for r in rows]
    M = 'τοῦ μὴ εἶναι ὄν, οὐσίας δὲ τοῦ ⟨μὴ⟩ εἶναι ⟦εἴδους⟧ ὄν.'
    ok('F8 comparison with MTP: brackets shown in the same places are no difference', cmp('τοῦ μὴ εἶναι ὄν, οὐσίας δὲ τοῦ ⟨μὴ⟩ εἶναι [εἴδους] ὄν.', M) == [], cmp('τοῦ μὴ εἶναι ὄν, οὐσίας δὲ τοῦ ⟨μὴ⟩ εἶναι [εἴδους] ὄν.', M))
    ok('F8 a sign at the wrong one of two identical places is reported (Prm. 162a)', cmp('τοῦ ⟨μὴ⟩ εἶναι ὄν, οὐσίας δὲ τοῦ μὴ εἶναι [εἴδους] ὄν.', M) == ['sign', 'sign'])
    ok('F8 a bracketed word missing on the site is reported', 'critical_deleted' in cmp('τοῦ μὴ εἶναι ὄν, οὐσίας δὲ τοῦ ⟨μὴ⟩ εἶναι ὄν.', M))
    ok('F8 Ἧι = ᾗ', cmp('ᾗ ἄρα', 'Ἧι ἄρα') == [])
    MS = mod('ms', os.path.join(here, 'eval', 'missing_signs.py')); ok('F9 missing_signs.py lists absent bracketed words and displaced signs', [x[2] for x in MS.audit('α β ⟨γ⟩ δ', 'α ⟦κ⟧ β γ ⟨δ⟩')] == ['absent', 'no sign', 'sign at another place'], MS.audit('α β ⟨γ⟩ δ', 'α ⟦κ⟧ β γ ⟨δ⟩'))
    ag = open(os.path.join(here, 'apply_glosses.py'), encoding='utf8').read(); ok('F5 heading of ὀρφανία has its genitive', "'ὀρφανία': 'ὀρφανία, ας, ἡ'" in ag)
    # mark_fixes.py and every tool that resolves FORM#n (audit of December 23, 2026, finding 10): a line means one word or nothing is written
    [shutil.copy(os.path.join(here, x), os.path.join(T, 'tools', x)) for x in ('mark_fixes.py', 'token_select.py', 'hortative.py', 'provenance.py', 'insert_tokens.py', 'constructions_rules.py', 'constructions.py', 'prep_cases.py', 'word_class.py', 'provenance_tables.py')]
    def text(C, s='α β α γ ἂν β', **k): f = s.split(); return dict({'W': [[x, 0, 0, '', ''] for x in f], 'L': [['x', 'x', 'verb', '', '', 1, '']], 'P': [['x', 'x', 'x']], 'pages': [['1', [[1, s, [1, len(f)]]]]], 'C': C}, **k)
    def tool(prog, *a): r = subprocess.run([sys.executable, os.path.join(T, 'tools', prog), *a], capture_output=True, text=True); return r.returncode, r.stdout + r.stderr
    raw = lambda t: open(os.path.join(T, f'data/{t}.json'), encoding='utf8').read()
    def marks(C, *lines, other=None):
        """one run over two texts: demo with these marks and lines, zeta with `other`; → code, output, marks of demo, was anything written"""
        w('data/demo.json', text(C)); w('data/alpha.json', text([])); w('data/zeta.json', text([])); was = raw('demo'), raw('alpha'), raw('zeta')
        w('tools/mark_fixes.tsv', '# c\n' + ''.join('\t'.join(('demo', '1.1') + l) + '\n' for l in lines) + (other or '')); rc, out = tool('mark_fixes.py')
        return rc, out, json.loads(raw('demo'))['C'], was != (raw('demo'), raw('alpha'), raw('zeta'))
    M = lambda *a: (*a, *[''] * (5 - len(a)), 'a reason'); K = [0, 'aci', [1], [3]]; LF = os.listdir(os.path.join(T, 'data'))
    rc, out, C, ch = marks([], M('add', 'aci', 'γ', 'α#2', 'β#1')); ok('F20 a line with numbers: the mark stands on that word', rc == 0 and C == [[3, 'aci', [2], [1]]], (out, C))
    for name, l in (('the marked word', M('add', 'aci', 'α', 'γ')), ('a member', M('add', 'aci', 'γ', 'α')), ('the governor', M('add', 'aci', 'γ', '', 'β'))):
        rc, out, C, ch = marks([], l); ok(f'F20 {name} stands twice in the section and has no #n → refused, nothing written (ὥστε, An. 2.2.17, 4.1.17: the wrong one was taken)', rc == 1 and not ch and '#n' in out, (out, C))
    for bad in ('α#0', 'α#-1', 'α#+1', 'α#1x', 'α#', 'α#01', 'α#1#2', 'α#²'):
        rc, out, C, ch = marks([], M('add', 'aci', bad)); ok(f'F20 {bad}: no such number (js[-1] was the last word)', rc == 1 and not ch and 'Traceback' not in out, (out, C))
    rc, out, C, ch = marks([], M('add', 'aci', 'α#3')); ok('F20 a number beyond the last word', rc == 1 and not ch, out)
    rc, out, C, ch = marks([K], M('add', 'aci', 'α#1', 'γ')); ok('F21 add on a word that has another mark of this code → refused (ἂν λειφθείη, An. 3.1.2, lost its own ἄν)', rc == 1 and not ch and 'drop' in out, (out, C))
    rc, out, C, ch = marks([K], M('drop', 'aci', 'α#1', 'β#1', 'γ'), M('add', 'aci', 'α#1', 'γ')); ok('F21 drop + add replaces', rc == 0 and C == [[0, 'aci', [3], []]], (out, C))
    rc, out = tool('mark_fixes.py'); rc2, o2 = tool('mark_fixes.py', '--check'); ok('F21 … and a second run changes nothing', rc == rc2 == 0 and json.loads(raw('demo'))['C'] == [[0, 'aci', [3], []]], out + o2)
    rc, out, C, ch = marks([], M('add', 'aci', 'α#1', 'γ'), M('add', 'aci', 'α#1', 'β#2')); ok('F21 two add lines for one word and code → refused (the later one won in silence, An. 6.3.19)', rc == 1 and not ch, (out, C))
    rc, out, C, ch = marks([], M('add', 'aci', 'α#1', 'γ'), M('also', 'aci', 'α#1', 'β#2')); rc2, o2 = tool('mark_fixes.py', '--check'); ok('F21 "also": two constructions of one word and code, on purpose', rc == rc2 == 0 and C == [[0, 'aci', [3], []], [0, 'aci', [5], []]], (out, o2, C))
    rc, out, C, ch = marks([K], M('also', 'aci', 'α#1', 'β#2')); ok('F21 "also" keeps the mark of the tree', rc == 0 and len(C) == 2 and K in C, (out, C))
    rc, out, C, ch = marks([], M('add', 'aci', 'α#1', 'γ'), M('add', 'aci', 'α#1', 'γ')); ok('F21 the same line twice → refused', rc == 1 and not ch, out)
    K2 = [0, 'aci', [1], [4]]
    rc, out, C, ch = marks([K, K2], M('drop', 'aci', 'α#1', 'β#1', 'ἂν')); ok('F22 drop looks at the governor', rc == 0 and C == [K], (out, C))
    rc, out, C, ch = marks([K, K2], M('drop', 'aci', 'α#1')); ok('F22 drop that would hit two marks → refused', rc == 1 and not ch, (out, C))
    rc, out, C, ch = marks([K], M('drop', 'aci', 'α#1', 'β#1', 'ἂν')); ok('F22 drop naming another governor than the mark has → refused, not passed over', rc == 1 and not ch, (out, C))
    rc, out, C, ch = marks([K], M('drop', 'aci', 'α#1', '-')); ok('F22 "-" = a mark without members', rc == 1 and not ch, (out, C))
    rc, out, C, ch = marks([K], M('drop', 'aci', 'α#1')); ok('F22 drop without members, one mark', rc == 0 and C == [], (out, C))
    good = lambda t: '\t'.join((t, '1.1') + M('add', 'aci', 'γ', 'α#1')) + '\n'
    for name, bad in (('a wrong word', M('add', 'aci', 'ζ')), ('an unknown code', M('add', 'acii', 'γ')), ('an unknown action', M('put', 'aci', 'γ')), ('no reason', ('add', 'aci', 'γ', '', '', ''))):
        rc, out, C, ch = marks([], bad, other=good('alpha') + good('zeta')); ok(f'F23 {name} in one text → no text is written', rc == 1 and not ch, out)
    rc, out, C, ch = marks([], M('add', 'aci', 'γ'), other=good('alpha') + good('nosuch')); ok('F23 a text that does not exist → said so, no text is written', rc == 1 and not ch and 'Traceback' not in out, out)
    ok('F23 no temporary file is left in data/', set(os.listdir(os.path.join(T, 'data'))) - set(LF) <= {'alpha.json', 'zeta.json'}, os.listdir(os.path.join(T, 'data')))
    import token_select as TS
    if hasattr(TS, 'write_all'):
        P = [os.path.join(T, f'data/{t}.json') for t in ('alpha', 'zeta')]; was = [open(p).read() for p in P]
        try: TS.write_all({P[0]: {'a': 1}, P[1]: {'a': {1}}}); r = 0
        except TypeError: r = 1
        ok('F23 write_all: an object that cannot be written → no file changed, no rest', r and was == [open(p).read() for p in P] and not [x for x in os.listdir(os.path.join(T, 'data')) if x.endswith('.tmp')])
        # a real failure while the second file is written (a limit for the size of files, like a full disk), however write_all writes
        r = subprocess.run([sys.executable, '-c', 'import resource, sys; sys.path.insert(0, sys.argv[1]); import token_select as t; resource.setrlimit(resource.RLIMIT_FSIZE, (5000, 5000)); t.write_all({sys.argv[2]: {"a": 1}, sys.argv[3]: {"a": "x" * 50000}})', here, *P], capture_output=True, text=True)
        ok('F23 write_all: the second file cannot be written to its end → both are as they were, no rest', r.returncode == 1 and 'File too large' in r.stderr and was == [open(p).read() for p in P] and not [x for x in os.listdir(os.path.join(T, 'data')) if x.endswith('.tmp')], r.stderr)
    else: ok('F23 write_all exists', False)
    # check.sh: "not run" is what a program says itself, not the exit code 2 python gives for a script that is missing
    CS = os.path.join(T, 'chk'); os.makedirs(os.path.join(CS, 'tools')); os.makedirs(os.path.join(CS, 'bin')); shutil.copy(os.path.join(here, 'check.sh'), os.path.join(CS, 'tools')); RP = os.path.join(CS, 'rep.tsv')
    def chk(body):
        p = os.path.join(CS, 'bin', 'python3'); open(p, 'w').write('#!/bin/bash\n' + body + '\nexit 0\n'); os.chmod(p, 0o755)
        r = subprocess.run(['bash', 'tools/check.sh'], cwd=CS, env=dict(os.environ, PATH=os.path.join(CS, 'bin') + ':' + os.environ['PATH'], ANAGNOSIS_CHECK_REPORT=RP), capture_output=True, text=True); return r.returncode, r.stdout, {l.split('\t')[0]: l.split('\t')[1:3] for l in open(RP, encoding='utf8')}
    rc, out, r = chk(f'[[ "$1" == *test_ptc* ]] && exec {sys.executable} tools/test_ptc.py'); ok('M2 check.sh: a script that is not there (exit 2, no SKIP line) → FAILED', rc == 1 and r['participles'][0] == 'FAILED' and 'exit code 2' in r['participles'][1] and 'CHECKS FAILED' in out, (rc, r.get('participles')))
    rc, out, r = chk('[[ "$1" == *test_ptc* ]] && { echo "SKIPPED: no corpus"; exit 2; }'); ok('M2 … exit 2 with a SKIP line → not run, with its reason', rc == 3 and r['participles'] == ['not run', 'no corpus'], (rc, r.get('participles')))
    # the sister tools
    d = text([], 'α β α')
    def hits(form):
        try: return TS.token_hits(d, '1.1', form)
        except ValueError: return 'refused'
    ok('F24 token_select: #0, #-1 are no words (#-1 was the last but one)', [hits(x) for x in ('α#1', 'α#2', 'α#3', 'α#0', 'α#-1', 'α#x')] == [[0], [2], [], 'refused', 'refused', 'refused'], [hits(x) for x in ('α#1', 'α#2', 'α#3', 'α#0', 'α#-1', 'α#x')])
    ok('F24 token_select: "the word after X" does not take the last word of the text for the word before the first', hits('α α') == [], hits('α α'))
    w('data/demo.json', D); was = raw('demo')
    for f in ('μέρος#0', 'μέρος#-1'):
        w('data/demo.json', D); w('tools/role_fixes.tsv', f'demo|1.1|{f}|d|x\n'); rc, out, R = roles(); ok(f'F24 roles.py: {f} stops the run', rc != 0 and raw('demo') == was, out)
    D4 = json.loads(json.dumps(D)); D4['W'][1][0] = 'μέρος'; w('data/demo.json', D4); w('tools/role_fixes.tsv', 'demo|1.1|μέρος|d|x\n'); rc, out, R = roles(); ok('F24 roles.py: a repeated word without #n stops the run', rc != 0 and '#n' in out, out)
    w('data/demo.json', D); w('data/demo2.json', D); was = raw('demo'); s2 = src.replace("'demo': ('9999-001', None), ", "'demo': ('9999-001', None), 'demo2': ('9999-001', None), "); open(os.path.join(T, 'tools', 'roles.py'), 'w', encoding='utf8').write(s2)
    w('tools/role_fixes.tsv', 'demo|1.1|μέρος|d|x\ndemo2|1.1|ζ|d|x\n'); rc, out = tool('roles.py', 'demo', 'demo2'); ok('F24 roles.py: a wrong line of the second text → the first is not written either', rc != 0 and raw('demo') == was, out)
    H = 'τί οὐ λέγει τί οὐ λέγει'
    for name, tsv in (('#0', 'demo|1.1|λέγει#0\n'), ('#-1', 'demo|1.1|λέγει#-1\n'), ('no #n', 'demo|1.1|λέγει\n'), ('a wrong line beside a right one', 'demo|1.1|λέγει#1\ndemo|1.1|ζ\n')):
        w('data/demo.json', text([], H)); was = raw('demo'); w('tools/hortative.tsv', tsv); rc, out = tool('hortative.py'); ok(f'F24 hortative.py: {name} → nothing written', rc == 1 and raw('demo') == was and 'Traceback' not in out, out)
    w('data/demo.json', text([], H)); w('tools/hortative.tsv', 'demo|1.1|λέγει#2\n'); rc, out = tool('hortative.py'); ok('F24 hortative.py: λέγει#2', rc == 0 and json.loads(raw('demo'))['C'] == [[5, 'hort_q', [3, 4], []]], out)
    psrc = open(os.path.join(here, 'provenance.py'), encoding='utf8').read(); mk = "STUDY = ['cherny-1',"; assert mk in psrc; open(os.path.join(T, 'tools', 'provenance.py'), 'w', encoding='utf8').write(psrc.replace(mk, "STUDY = ['demo', 'cherny-1',"))
    pt = open(os.path.join(T, 'tools', 'roles.py'), encoding='utf8').read(); [w('tools/' + f, '# none\n') for f in ('alt_context.tsv', 'text_notes.tsv', 'review_log.tsv', 'token_fixes.tsv', 'gen_comp.tsv')]; w('tools/role_fixes.tsv', '# none\n')
    ps = importlib.util.spec_from_file_location('prov_t', os.path.join(T, 'tools', 'provenance.py')); av = sys.argv; sys.argv = ['provenance.py', 'demo']; w('data/demo.json', text([], 'α β α'))
    import contextlib, io
    PV = importlib.util.module_from_spec(ps)
    with contextlib.redirect_stdout(io.StringIO()): ps.loader.exec_module(PV)
    sys.argv = av
    if hasattr(PV, 'named'):
        for name, tab, row in (('alternative reading', 'alt_context.tsv', 'demo|1.1|{}|x|y|z'), ('textual note', 'text_notes.tsv', 'demo|1.1|{}|x|y|z'), ('"checked by a person"', 'review_human.tsv', 'demo|1.1|{}')):
            for form in ('α', 'α#0', 'α#-1', 'ζ'):
                w('data/demo.json', text([], 'α β α')); was = raw('demo'); w('tools/' + tab, row.format(form) + '\n'); rc, out = tool('provenance.py', 'demo'); ok(f'F24 provenance.py, {name}: {form} names no single word → stops, nothing written', rc != 0 and raw('demo') == was and 'Traceback' not in out, out)
            w('tools/' + tab, '# none\n')
    else: ok('F24 provenance.py resolves its tables in one place', False)
    import insert_tokens as IT2
    def place(s, ins):
        d = text([], s)
        try: return IT2.place(d, d['pages'][0][1][0], ins)
        except ValueError: return 'refused'
    ok('F25 text_corrections "after FORM#n: words": #0 is not the last word, a repeated FORM needs #n', hasattr(IT2, 'place') and [place('α β α', x) for x in ('after α#2: γ δ', 'after β: γ', 'at the start: γ', 'after α: γ', 'after α#0: γ', 'after ζ: γ', 'after β γ')] == [(3, ['γ', 'δ']), (2, ['γ']), (0, ['γ']), 'refused', 'refused', 'refused', 'refused'])
    def add_marks(line, C=()):
        w('tools/syntax_marks.tsv', line + '\n'); d = text(list(C), 'α β α γ'); r = subprocess.run([sys.executable, '-c', f'import json, sys; sys.path.insert(0, {os.path.join(T, "tools")!r}); import insert_tokens as I; d = json.loads(sys.stdin.read()); I.add_marks("demo", d); print(json.dumps(d["C"]))'], input=json.dumps(d), capture_output=True, text=True); return r.returncode, r.stdout
    ok('F25 syntax_marks.tsv: a mark counted from its head', add_marks('demo|1.1|β|aci|-1|+2|r') == (0, '[[1, "aci", [0], [3]]]\n'), add_marks('demo|1.1|β|aci|-1|+2|r'))
    ok('F25 syntax_marks.tsv: a member before the text (β -2 = the last word) or a head standing twice → stops', add_marks('demo|1.1|β|aci|-2||r')[0] != 0 and add_marks('demo|1.1|β|aci|+3||r')[0] != 0 and add_marks('demo|1.1|α|aci|||r')[0] != 0)
    CR_ = importlib.util.spec_from_file_location('cr', os.path.join(T, 'tools', 'constructions_rules.py')); CR = importlib.util.module_from_spec(CR_); CR_.loader.exec_module(CR)
    def rev(*lines, C=()):
        w('tools/syntax_review.tsv', ''.join(l + '\n' for l in lines)); d = text([], 'α β α γ')
        try: return CR.review(d, 'demo', [list(c) for c in C])
        except (ValueError, SystemExit): return 'refused'
    ok('F25 syntax_review.tsv: fix and add', rev('demo|1.1|β#1|aci\tadd\tr\tα#2', 'demo|1.1|γ#1|aci\tfix\tr\tα#1,β#1', C=[[3, 'aci', [2], []]]) == [[3, 'aci', [0, 1], []], [1, 'aci', [2], []]], rev('demo|1.1|β#1|aci\tadd\tr\tα#2'))
    ok('F25 syntax_review.tsv: a member that is not there was left out in silence', [rev(f'demo|1.1|β#1|aci\tadd\tr\t{m}') for m in ('ζ#1', 'α#3', 'α#0')] == ['refused'] * 3)
    ok('F25 syntax_review.tsv: two lines for one word and code → refused (the later one won)', rev('demo|1.1|β#1|aci\tadd\tr\tα#2', 'demo|1.1|β#1|aci\tadd\tr\tα#1') == 'refused')
    w('data/preps.json', {'ἐπί': {'g': 1, 'd': 1, 'a': 1}})
    for name, tsv in (('#0', 'demo|1.1|ἐπὶ#0|g\n'), ('#-1', 'demo|1.1|ἐπὶ#-1|g\n'), ('a number too high', 'demo|1.1|ἐπὶ#2|g\n'), ('two lines for one word', 'demo|1.1|ἐπὶ#1|g\ndemo|1.1|ἐπὶ#1|a\n')):
        w('data/demo.json', text([], 'ἐπὶ β')); was = raw('demo'); w('tools/prep_case_fixes.tsv', tsv); rc, out = tool('prep_cases.py'); ok(f'F25 prep_cases.py: {name} → stops, nothing written', rc != 0 and raw('demo') == was and 'Traceback' not in out, out)
    # F26 EDITORIAL §17: a correction of a historical translation under §17 needs its line in tr_editions.tsv and a note in three languages (owner, 25 Dec 2026)
    F26 = tempfile.mkdtemp(prefix='f26_')
    def f26(ed, notes, reason='EDITORIAL §17: error of the translator corrected', old='he himself and Antisthenes and the rest', new='he himself and Aristoteles and the rest'):
        for rel, x in (('data/parmenides.json', json.dumps({'id': 'parmenides', 'tr': {'en': {'136e': 'Zeno said, he himself and Antisthenes and the rest.'}}}, ensure_ascii=False)), ('tools/tr_editions.tsv', ed), ('tools/tr_notes.tsv', notes), ('tools/tr_typos.tsv', '')):
            q = os.path.join(F26, rel); os.makedirs(os.path.dirname(q), exist_ok=True); open(q, 'w', encoding='utf8').write(x)
        open(os.path.join(F26, 'l.tsv'), 'w', encoding='utf8').write(f'parmenides|en|136e\t{old}\t{new}\t{reason}\n')
        r = subprocess.run([sys.executable, os.path.join(here, 'tr_fix.py'), os.path.join(F26, 'l.tsv')], capture_output=True, text=True, env=dict(os.environ, ANAGNOSIS_ROOT=F26))
        return r.returncode, r.stdout + r.stderr, json.load(open(os.path.join(F26, 'data/parmenides.json'), encoding='utf8'))['tr']['en']['136e'], open(os.path.join(F26, 'tools/tr_typos.tsv'), encoding='utf8').read()
    ED = ['parmenides', 'en', '136e', 'H. N. Fowler', 'Plato VI, 1926: "he himself and Antisthenes and the rest", p. 235, scan_id n248', 'none', 'Antisthenes', 'Aristoteles (corrected)', 'error of the translator; editorial correction of Anagnosis', 'corrected, with a note; owner, 25 December 2026', 'the Greek has τὸν Ἀριστοτέλη, and the translator names him Aristoteles elsewhere']
    NOTE = 'parmenides|136e|en|Editorial note: the first edition prints Antisthenes; corrected.|Редакционное примечание: в первом издании Antisthenes; исправлено.|სარედაქციო შენიშვნა: პირველ გამოცემაში Antisthenes; შესწორებულია.\n'
    def ed(ch=None): r = list(ED); [r.__setitem__(i, v) for i, v in (ch or {}).items()]; return '|'.join(r) + '\n'
    rc, out, txt, log = f26(ed(), NOTE); ok('F26 §17: a complete line and a note in three languages → corrected and logged', rc == 0 and 'Aristoteles' in txt and 'EDITORIAL §17' in log, out)
    for name, e_, n_ in (('no line in tr_editions.tsv', '', NOTE), ('no reading of the first edition quoted', ed({4: 'Plato VI, 1926: p. 235, scan_id n248'}), NOTE),
                         ('no year of the first edition', ed({4: 'Plato VI: "he himself and Antisthenes and the rest", p. 235, scan_id n248'}), NOTE),
                         ('no page', ed({4: 'Plato VI, 1926: "he himself and Antisthenes and the rest", scan_id n248'}), NOTE),
                         ('no scan leaf', ed({4: 'Plato VI, 1926: "he himself and Antisthenes and the rest", p. 235'}), NOTE),
                         ('the site is to show another reading', ed({7: 'Aristotle'}), NOTE), ('no class of §17.3', ed({8: 'a slip'}), NOTE),
                         ('no decision', ed({9: ''}), NOTE), ('no ground', ed({10: ''}), NOTE), ('no decision of the owner', ed({9: 'corrected, with a note'}), NOTE),
                         ('no note to the reader', ed(), ''), ('the note lacks Georgian', ed(), NOTE.rsplit('|', 1)[0] + '|\n'), ('the note lacks Russian', ed(), NOTE.replace('Редакционное примечание: в первом издании Antisthenes; исправлено.', ''))):
        rc, out, txt, log = f26(e_, n_); ok(f'F26 §17 refused: {name} → nothing written', rc != 0 and 'Antisthenes' in txt and not log.strip() and 'EDITORIAL §17: missing' in out, out)
    rc, out, txt, log = f26('', '', reason='print: Plato VI, 1926, p. 235'); ok('F26 a fault of the digital copy (reason print:) needs no §17 line', rc == 0 and 'Aristoteles' in txt, out)
    rc, out, txt, log = f26('', '', reason='editorial: better'); ok('F26 a historical translation: another reason → refused', rc != 0 and 'Antisthenes' in txt, out)
    shutil.rmtree(F26, ignore_errors=True)
    import tr_fix as TF
    for t_, s_, o_, n_ in (('parmenides', '136e', 'he himself and Antisthenes and the rest', 'he himself and Aristoteles and the rest'), ('phaedo', '99a', 'For, by the Dog, I fancy', 'For, by Dog, I fancy')):
        ok(f'F26 the real register: {t_} {s_} complete under §17', TF.editorial(t_, 'en', s_, o_, n_, os.path.dirname(here)) == [], TF.editorial(t_, 'en', s_, o_, n_, os.path.dirname(here)))
finally: shutil.rmtree(T, ignore_errors=True)
print(f'tool fixes: {"FAIL" if fails else "ok"} ({N[0]} cases)'); [print('  FAIL', f) for f in fails]; sys.exit(1 if fails else 0)
