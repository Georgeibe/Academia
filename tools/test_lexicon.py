#!/usr/bin/env python3
"""The dictionary page: additional entries (tools/lexicon_extra.tsv), search words (tools/lexicon_words.tsv) and the order of what the search finds (lexFind in js/app.js, run by node)."""
import json, os, subprocess, sys, unicodedata as ud
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); n = bad = 0
def ok(name, c):
    global n, bad
    n += 1
    if not c: bad += 1; print('FAIL', name)
ROW = lambda f: [l.rstrip('\n').split('\t') for l in open(os.path.join(R, 'tools', f), encoding='utf8') if l.strip() and l[0] != '#']
J = lambda f: json.load(open(os.path.join(R, 'data', f + '.json'), encoding='utf8'))
X = J('lexicon'); H = {h[0]: h for h in X['h']}; N = J('nouns'); E = ROW('lexicon_extra.tsv'); S = ROW('lexicon_words.tsv')
bare = lambda s: ''.join(c for c in ud.normalize('NFD', s) if not ud.combining(c))
def find(qs):
    p = subprocess.run(['node', os.path.join(R, 'tools', 'lexicon_search_node.js')], input='\n'.join(qs), capture_output=True, text=True)
    if p.returncode: raise SystemExit('FAIL node: ' + p.stderr[-500:])
    return [l.split() for l in p.stdout.split('\n')[:len(qs)]]
used = set()
for f in os.listdir(os.path.join(R, 'data')):
    if f.endswith('.json') and f not in ('lexicon.json', 'lexex.json'):
        d = J(f[:-5])
        if isinstance(d, dict) and 'W' in d and 'L' in d: used |= {d['L'][w[1]][0] for w in d['W']}
for r in E:
    l = r[0]; h = H.get(l); x = (X.get('x') or {}).get(l)
    ok(f'{l}: ten columns', len(r) == 10)
    ok(f'{l}: is in the lexicon with its meanings', h and h[1:6] == r[1:6])
    ok(f'{l}: no use in the texts is claimed', h and h[6] == 0 and l not in used)
    ok(f'{l}: a source is named', 'LSJ s.v.' in r[9])
    ok(f'{l}: the page is told that the entry is an additional one, with its source and the state of the Georgian', x and x['src'] == r[9] and x['ka'] == r[7])
    pl = lambda v: bare(v).lower().replace('ς', 'σ')
    for v in r[6].split(): ok(f'{l}: the variant {v} leads to it', v == '-' or pl(v) == pl(l) or l in [X['h'][i][0] for i in X['f'].get(pl(v), [])])
    if r[2] == 'noun':
        t = N.get(l); ok(f'{l}: has a table', t and t[3].split('|')[0].split('/')[0] == l)
        ok(f'{l}: a form made by the pattern is not called attested', t and set(t[4]) <= set('gdusp-'))
Q = [('αἴλουρος', 'αἴλουρος', 1), ('αιλουρος', 'αἴλουρος', 1), ('ΑΙΛΟΥΡΟΣ', 'αἴλουρος', 1), ('αἰέλουρος', 'αἴλουρος', 1), ('αιελουρος', 'αἴλουρος', 1), ('ailouros', 'αἴλουρος', 1), ('кошка', 'αἴλουρος', 1), ('кот', 'αἴλουρος', 1), ('Кошка', 'αἴλουρος', 1), ('cat', 'αἴλουρος', 1), ('კატა', 'αἴλουρος', 1),
     ('γαλέη', 'γαλῆ', 1), ('γαλῆ', 'γαλῆ', 1), ('ласка', 'γαλῆ', 5), ('weasel', 'γαλῆ', 1), ('окно', 'θυρίς', 1), ('window', 'θυρίς', 1), ('бабушка', 'τήθη', 2), ('grandmother', 'τήθη', 2), ('курица', 'ἀλεκτορίς', 3), ('hen', 'ἀλεκτορίς', 5),
     ('sun', 'ἥλιος', 2), ('ant', 'μύρμηξ', 1), ('hand', 'χείρ', 2), ('eye', 'ὀφθαλμός', 2), ('hare', 'λαγώς', 2), ('egg', 'ᾠόν', 2),                    # an English word before the Greek words that only begin with the same letters
     ('дедушка', 'πάππος', 1), ('ბაბუა', 'πάππος', 2), ('кровать', 'κλίνη', 1), ('meat', 'κρέας', 1), ('чашка', 'ποτήριον', 1), ('ფინჯანი', 'ποτήριον', 1), ('ჩიტი', 'ὄρνις', 1), ('лампа', 'λύχνος', 1),
     ('logos', 'λόγος', 1), ('oikos', 'οἶκος', 1), ('lego', 'λέγω', 2), ('храбро', 'ἀνδρείως', 3), ('собака', 'κύων', 1), ('брат', 'ἀδελφός', 1), ('горе', 'λύπη', 1)]
for (q, l, k), got in zip(Q, find([q for q, _, _ in Q])): ok(f'{q} → {l} among the first {k}: {" ".join(got[:4])}', l in got[:k])
ok('кошка does not lead to γαλῆ: the dictionaries keep the two animals apart', 'γαλῆ' not in find(['кошка'])[0][:3])
for r in S: ok(f'search words of {r[0]}: four columns, a word of the lexicon, a language, a reason', len(r) == 4 and r[0] in H and r[1] in ('ru', 'en', 'ka') and len(r[3]) > 10)
print(f'lexicon: {len(E)} additional entries, {len(S)} lines of search words, {n} checks; FAIL: {bad}'); sys.exit(bad > 0)
