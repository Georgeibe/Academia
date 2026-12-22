"""Tests of tools/tr_anchor.py on a made-up text: every class fires where it should and is silent on a good translation.
usage: python3 tools/test_tr_anchor.py"""
import json, os, subprocess, sys, tempfile
here = os.path.dirname(os.path.abspath(__file__)); fails = []; n = 0
def ok(name, c, out=''):
    global n; n += 1
    if not c: fails.append(f'{name}: {str(out)[-500:]}')
L = [['Σωκράτης', '', 'noun', 'Socrates', 'Сократ', 9, 'სოკრატე'], ['Μέλητος', '', 'noun', "Meletus (accuser)", 'Мелет (обвинитель)', 9, 'მელეტოსი'], ['Ἄνυτος', '', 'noun', 'Anytus', 'Анит', 9, 'ანიტოსი'],
     ['Ἀθηναῖος', '', 'adjective', 'Athenian', 'афинский', 9, 'ათენელი'], ['οὐ', '', 'adverb', 'not', 'не', 9, 'არა'], ['λέγω', '', 'verb', 'say', 'говорить', 9, 'თქმა'], ['Ἑρμογένης', '', 'noun', 'Hermogenes', 'Гермоген', 9, 'ჰერმოგენესი']]
ix = {l[0]: i for i, l in enumerate(L)}
G = [['Σωκράτης', 'λέγω', 'λέγω', 'λέγω', 'λέγω', 'λέγω'], ['Μέλητος', 'οὐ', 'λέγω', 'λέγω', 'λέγω', 'λέγω'], ['Ἄνυτος', 'λέγω', 'λέγω', 'λέγω', 'λέγω', 'λέγω'], ['Ἀθηναῖος', 'λέγω', 'λέγω', 'λέγω', 'λέγω', 'λέγω'],
     ['Ἑρμογένης', 'λέγω', 'λέγω', 'λέγω', 'λέγω', 'λέγω'], ['Σωκράτης', 'Μέλητος', 'λέγω', 'λέγω', 'λέγω', 'λέγω']]
RU = ['Сократ говорит много разных слов сегодня.', 'Мелет не говорит много разных слов сегодня.', 'Анита слушают много разных людей сегодня.', 'Афиняне говорят много разных слов сегодня.', 'Гермоген говорит много разных слов сегодня.', 'Сократу говорит Мелет много разных слов.']
def run(tr, name='demo'):
    t = tempfile.mkdtemp(prefix='ta_'); os.makedirs(t + '/data'); W, secs = [], []
    for i, g in enumerate(G, 1): secs.append([i, ' '.join(g), [len(W) + 1, len(W) + len(g)]]); W += [[w, ix[w], 0] for w in g]
    json.dump({'id': 'demo', 'scheme': 'section', 'pages': [[1, secs]], 'W': W, 'L': L, 'P': [['x']], 'tr': tr}, open(f'{t}/data/{name}.json', 'w'), ensure_ascii=False)
    p = subprocess.run([sys.executable, os.path.join(here, 'tr_anchor.py'), name], env=dict(os.environ, ANAGNOSIS_ROOT=t), capture_output=True, text=True)
    return p, [l.split('\t') for l in p.stdout.splitlines() if l.startswith('ITEM\t')]
T = lambda v: {f'1.{i}': x for i, x in enumerate(v, 1)}
def ch(i, x): r = list(RU); r[i] = x; return T(r)
kinds = lambda it: sorted({i[1].split(':')[2] for i in it})
p, it = run({'ru': T(RU)}); ok('good translation, inflected names: silent', p.returncode == 0 and not it, p.stdout + p.stderr); ok('coverage', 'CHECKED\t6' in p.stdout, p.stdout)
p, it = run({'ru': ch(1, 'Он не говорит много разных слов сегодня.') | {'1.3': 'Мелет сказал. Анита слушают много разных людей.'}}); ok('name stands in the next section: cut', kinds(it) == ['cut'], it)
p, it = run({'ru': ch(4, 'Он говорит много разных слов сегодня.')}); ok('name nowhere near', kinds(it) == ['name'], it)
p, it = run({'ru': ch(4, 'Анит говорит много разных слов сегодня.')}); ok('another name in its place', 'othername' in kinds(it), it)
p, it = run({'ru': ch(1, 'Мелет говорит много разных слов сегодня.')}); ok('negation of the Greek lost', kinds(it) == ['negation'], it)
p, it = run({'ru': ch(0, 'Сократ.')}); ok('section far too short', 'length' in kinds(it), it)
p, it = run({'ru': ch(2, 'Анита слушают.') | {'1.4': 'Много разных людей сегодня. Афиняне говорят много разных слов сегодня.'}}); ok('short here, long next door', 'balance' in kinds(it), it)
p, it = run({'ru': ch(0, '')}); ok('empty section', kinds(it) == ['empty'], it)
p, it = run({'ru': ch(0, 'Сократ говорит много paзных слов сегодня.')}); ok('Latin letters inside a Russian word', kinds(it) == ['script'], it)
p, it = run({'ru': T(RU)}, 'demo-5'); ok('a book of a work: silent and readable', p.returncode == 0 and not it, p.stdout + p.stderr)
p, it = run({'ru': ch(0, '')}, 'demo-5'); ok('key carries the book (tr:5:ru:1.1)', it and it[0][2] == 'tr:5:ru:1.1', it)
p, it = run({}); ok('no translation at all: refused', p.returncode != 0 and 'CHECKED' not in p.stdout, p.stdout)
print(f'tr_anchor: {n} cases; FAIL: {len(fails)}'); print('\n'.join(fails)); sys.exit(1 if fails else 0)
