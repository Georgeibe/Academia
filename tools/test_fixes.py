#!/usr/bin/env python3
"""Regression tests for single fixes of the tools (each case names the defect it guards against).
The stage journal has its own tests (test_stages.py), alt_forms.py its own (test_alt_forms.py)."""
import importlib.util, json, os, shutil, subprocess, sys, tempfile
here = os.path.dirname(os.path.abspath(__file__)); fails = []; N = [0]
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
    def roles(): r = subprocess.run([sys.executable, os.path.join(T, 'tools', 'roles.py'), 'demo'], capture_output=True, text=True); return r.returncode, r.stdout + r.stderr, json.load(open(os.path.join(T, 'data/demo.json')))['R']
    rc, out, R = roles(); ok('F3 roles.py without corrections: the member comes from the tree', rc == 0 and R[3] == 's', (out, R))
    w('tools/role_fixes.tsv', '# c\ndemo|1.1|μέρος|d|adverbial accusative\n'); rc, out, R = roles()
    ok('F3 roles.py applies tools/role_fixes.tsv (τὸ σὸν μέρος, Crit. 45d, was shown as a subject)', rc == 0 and R[3] == 'd' and R[1] == 's' and 'hand corrections: 1' in out, (out, R))
    w('tools/role_fixes.tsv', 'demo|1.1|μέρος#2|d|x\n'); rc, out, R = roles(); ok('F3 a correction that names no word of the section stops the run', rc != 0 and 'no such word' in out, out)
    w('tools/role_fixes.tsv', 'demo|1.1|μέρος|z|x\n'); rc, out, R = roles(); ok('F3 an unknown member code stops the run', rc != 0, out)
    # speaker_check.py: a label that only repeats the speaker of the section before is not a change of speaker
    shutil.copy(os.path.join(here, 'speaker_check.py'), os.path.join(T, 'tools'))
    D2 = dict(D, pages=[['1', [[1, 'α β', [1, 2]], [2, 'γ δ', [3, 4]]]]], tr={'en': {'1a': 'Soc. One. Cri. Two. Soc. Three goes on', '1b': 'Soc. and on. Cri. Four.'}})
    w('data/demo.json', D2); w('spk.json', {'1a': [['ΣΩ.', 1], ['ΚΡ.', 2], ['ΣΩ.', 2]], '1b': [['ΚΡ.', 4]]})
    def spk(): r = subprocess.run([sys.executable, os.path.join(T, 'tools', 'speaker_check.py'), 'demo', os.path.join(T, 'spk.json')], capture_output=True, text=True); return r.stdout, r.stderr
    o, e = spk(); ok('F4 speaker_check.py: a label repeating the speaker who was speaking at the end of the section before is no difference (6 false alarms in the Crito)', o.strip() == '' and '0 differences' in e, o + e)
    D2['tr']['en']['1b'] = 'Cri. and on. Soc. Four.'; w('data/demo.json', D2); o, e = spk(); ok('F4 a really different speaker is still reported', 'demo\ten\t1b' in o, o + e)
    adjs = json.load(open(os.path.join(os.path.dirname(here), 'data', 'adjs.json'), encoding='utf8'))
    badt = [k for k, v in adjs.items() if v != 'indecl' and not (isinstance(v, list) and len(v) >= 6 and all(isinstance(x, str) and x.count('|') == 9 for x in v[:3]) and all(isinstance(x, str) and len(x) == 10 for x in v[3:6]))]
    ok('F6 every adjective table has 3 × 10 cells and 3 × 10 marks, or is "indecl" (ἄχρως had 11 empty cells)', not badt, badt[:5])
    ok('F6 ἄχρως: Attic declension, the attested ἄχρων marked', adjs['ἄχρως'][2].split('|')[3] == 'ἄχρων' and adjs['ἄχρως'][5][3] == 'a' and adjs['ἄχρως'][0].split('|')[1] == 'ἄχρω')
    ag = open(os.path.join(here, 'apply_glosses.py'), encoding='utf8').read(); ok('F5 heading of ὀρφανία has its genitive', "'ὀρφανία': 'ὀρφανία, ας, ἡ'" in ag)
finally: shutil.rmtree(T, ignore_errors=True)
print(f'tool fixes: {"FAIL" if fails else "ok"} ({N[0]} cases)'); [print('  FAIL', f) for f in fails]; sys.exit(1 if fails else 0)
