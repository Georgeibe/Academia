"""Targeted tests for the Lemming/Morpheus comparison of the six dialogues (Dec 2026).
1. coverage: tools/eval/lemming_six_coverage.tsv (written by lemming_six_flag.py) has every token of each dialogue
   (data/<text>.json W) — tokens GLAUx alignment misses are compared too;
2. the strict comparison: a missing feature is not a confirmation, part of speech and degree count, a different lemma
   is not accepted because the morphology matches, explicit conventions are, Morpheus pronoun stems ('indeclform') are
   nominal;
3. lemming_six.py writes candidate lists in full (no [:300] truncation);
4. its cache: several processes at once, a spoiled file, another version of the sources, Morpheus breaking off (made-up text, analyser and
   database in a temporary folder; the real cache is not touched)."""
import os, sys, json, shutil, sqlite3, subprocess, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'eval'))
import lemming_six_flag as F
fail = []
cov = {l.split('\t')[0]: l.split('\t') for l in open(os.path.join(ROOT, 'tools/eval/lemming_six_coverage.tsv'), encoding='utf8').read().splitlines()[1:]}
for t in F.TEXTS:
    n = len(json.load(open(os.path.join(ROOT, 'data', t + '.json'), encoding='utf8'))['W'])
    if t not in cov or int(cov[t][1]) != n: fail.append(f'coverage {t}: compared {cov.get(t, ["", "0"])[1]} of {n} tokens')
def row(form, lem, parse, lemming='', morpheus=''):
    return dict(form=form, a_lem=lem, a_parse=parse, lemming=lemming, morpheus=morpheus)
cases = [
    (row('λόγον', 'λόγος', 'noun: accusative singular masculine', 'λόγος n-s---ma-'), 'agree'),
    (row('λόγον', 'λόγος', 'noun: accusative singular masculine', 'λόγος n-s----a-'), 'morph'),          # gender missing in the tool
    (row('λόγον', 'λόγος', 'noun: accusative singular', 'λόγος n-s---ma-'), 'morph'),                    # gender missing on the site
    (row('σιδηρίων', 'σιδήριος', 'adjective: genitive plural neuter', 'σιδήριον n-p---ng-'), 'lemma'),  # other lemma, same morphology
    (row('βελτίων', 'ἀγαθός', 'adjective: nominative singular masculine (comparative)', 'βελτίων a-s---mn-'), 'agree'),
    (row('βελτίων', 'ἀγαθός', 'adjective: nominative singular masculine', 'βελτίων a-s---mn-'), 'degree'),
    (row('καλόν', 'καλός', 'adjective: accusative singular masculine', 'καλός v-s---ma-'), 'pos'),
    (row('τοῦτο', 'οὗτος', 'demonstrative pronoun: nominative singular neuter', '', 'ουτοσ: neut nom/voc/acc sg indeclform pron_adj1'), 'agree'),
    (row('τοῦ', 'ὁ', 'definite article: genitive singular masculine', 'ὁ p-s---mg-'), 'agree'),
    (row('ξύλον', 'ξύλον', 'noun: nominative singular neuter'), 'unknown'),
]
for r, want in cases:
    got = F.verdict(r)[0]
    if got != want: fail.append(f'verdict {r["form"]} {r["a_parse"]} / {r["lemming"] or r["morpheus"]}: {got}, expected {want}')
src = open(os.path.join(ROOT, 'tools/eval/lemming_six.py'), encoding='utf8').read()
if '[:300]' in src: fail.append('lemming_six.py truncates candidate lists')
if 'no_glaux' not in src: fail.append('lemming_six.py does not keep tokens without a GLAUx analysis')
T = tempfile.mkdtemp(prefix='lemsix_'); N = 6; own = lambda k: ['λόγος' + 'αβγδεζ'[k] + 'αβγδεζ'[i] for i in range(6)] + ['καί', 'χψω']     # words of its own for every text, two in all of them, one unknown to Morpheus
def w(rel, x, mode=0o644): p = os.path.join(T, rel); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf8').write(x); os.chmod(p, mode); return p
for f in ('tools/eval/lemming_six.py', 'tools/safe_store.py'):
    if os.path.exists(os.path.join(ROOT, f)): w(f, open(os.path.join(ROOT, f), encoding='utf8').read().replace("GX = '/tmp/gt/glaux/xml/'", f"GX = {T + '/xml/'!r}"))
w('tools/roles.py', 'TEXTS = {' + ', '.join(f"'t{k}': ('x', None)" for k in range(N)) + '}\n'); w('xml/x.xml', '')
for k in range(N): W = own(k); w(f'data/t{k}.json', json.dumps({'W': [[x, 0, 0] for x in W], 'L': [['λόγος']], 'P': [['noun: nominative singular masculine']], 'pages': [[1, [[1, 'x', [1, len(W)]]]]]}))
MORPHEUS = '#!/usr/bin/env python3\nimport sys, time\nL = sys.stdin.read().split(); time.sleep(1.5)\nfor x in L:\n    if x == "xyw": print(x, file=sys.stderr)\n    else: print(f":raw {x}\\n:lem ANSWER\\n:end noun nom sg masc")\n'
w('morph/bin/cruncher', MORPHEUS.replace('ANSWER', 'lo/gos'), 0o755); w('morph/stemlib/words', 'x'); D = sqlite3.connect(T + '/lem.db')
for t, c in (('blt', 'lemma,pos,form'), ('lemma_to_pos_map', 'lemma,pos'), ('adverbs', 'form,lemma'), ('common_parses', 'form,lemma,pos')): D.execute(f'create table {t} ({c})')
D.executemany('insert into blt values (?,?,?)', [('λόγος', 'n-s---mn-', x) for k in range(N) for x in own(k)]); D.commit(); D.close(); CP = os.path.join(T, 'cache.json')
ENV = dict(os.environ, MORPHEUS=T + '/morph', LEMDB=T + '/lem.db', LEMCACHE=CP, ANAGNOSIS_GLAUX_DIR=T + '/xml', ANAGNOSIS_OUT=T + '/out')
start = lambda k: subprocess.Popen([sys.executable, T + '/tools/eval/lemming_six.py', f'{T}/o{k}.tsv'], env=dict(ENV, LEMSIX_TEXTS=f't{k}'), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
def go(*ks): P = [start(k) for k in ks]; O = [p.communicate()[0] for p in P]; return [p.returncode for p in P], ''.join(O)
def CJ():
    try: return {f: v for f, v in json.load(open(CP, encoding='utf8')).items() if f}
    except (OSError, ValueError): return {}
ALL = {x for k in range(N) for x in own(k)}; n_cache = 0
def okc(name, c, out=''):
    global n_cache
    n_cache += 1
    if not c: fail.append(f'cache: {name}: {str(out)[-300:]}')
r = go(*range(N)); okc('six processes at once: every form of every text is kept', set(r[0]) == {0} and set(CJ()) == ALL, (r, len(CJ()), len(ALL)))
r = go(0); okc('what is there is not looked up again', 'forms looked up now 0' in r[1], r); good = open(CP, encoding='utf8').read() if os.path.exists(CP) else ''
for name, bad in (('cut off', good[:len(good) // 2]), ('two files one after the other', good + good), ('of another form', '{"λόγος": 1}')):
    w('cache.json', bad); r = go(0, 1); okc(f'spoiled ({name}): said so, looked up again', r[0] == [0, 0] and 'the cache is not used' in r[1] and set(CJ()) == set(own(0) + own(1)) and all(v['l'] or f == 'χψω' for f, v in CJ().items()), r)
w('cache.json', good); w('morph/stemlib/words', 'y'); w('morph/bin/cruncher', MORPHEUS.replace('ANSWER', 'e)/pos'), 0o755); r = go(0); okc('another version of Morpheus: no old answer is used', r[0] == [0] and CJ().get('καί', {}).get('m', [['']])[0][0] == 'εποσ', (r, CJ().get('καί')))
os.path.exists(CP) and os.remove(CP); w('morph/bin/cruncher', MORPHEUS.replace('ANSWER', 'lo/gos').replace('for x in L:', 'for x in L[:3]:'), 0o755); r = go(0); okc('Morpheus breaks off: an error, nothing is remembered', r[0] == [1] and 'broke off' in r[1] and not CJ(), r); shutil.rmtree(T)
for x in fail: print('FAIL', x)
print(f'Lemming/Morpheus comparison: coverage of {len(F.TEXTS)} texts, {len(cases)} comparison cases, {n_cache} of the cache; FAIL: {len(fail)}')
sys.exit(1 if fail else 0)
