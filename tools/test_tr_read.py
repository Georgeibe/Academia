#!/usr/bin/env python3
"""Tests of the reading of translations (tr_read.py, tr_review.py settle) and of the "human" lines of checks.py, on a small artificial site; at the end the
real one: no complete translation is still excused in registry.json, and every proof taken over is named by its evidence file. Exit 1 on a failure."""
import datetime, hashlib, json, os, re, shutil, subprocess, sys, tempfile
H = os.path.dirname(os.path.abspath(__file__)); T = tempfile.mkdtemp(prefix='tr_read_'); ENV = dict(os.environ, ANAGNOSIS_ROOT=T, ANAGNOSIS_OUT=os.path.join(T, '_out')); BAD = []; TODAY = datetime.date.today().isoformat()
def ok(name, cond, info=''):
    if not cond: BAD.append(name); print('FAIL', name, '|', str(info)[:500])
def w(p, x): p = os.path.join(T, p); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf8').write(x)
def rd(p): p = os.path.join(T, p); return open(p, encoding='utf8').read() if os.path.exists(p) else ''
def prog(name, *a): p = subprocess.run([sys.executable, os.path.join(H, name), *a], env=ENV, capture_output=True, text=True); return p.returncode, p.stdout + p.stderr
def tr(*a): return prog('tr_read.py', *a)
def git(*a): return subprocess.run(['git', '-C', T, '-c', 'user.name=t', '-c', 'user.email=t@t', *a], capture_output=True, text=True).stdout.strip()
P = lambda *a: os.path.join(T, *a)
def text(name, secs, **trs): w(f'data/{name}.json', json.dumps({'id': name, 'W': [['α', 0, 0]], 'L': [['α']], 'P': [['x']], 'pages': [[1, [[i + 1, g, [1, 1]] for i, g in enumerate(secs)]]], 'tr': {l: {f'1.{i + 1}': x for i, x in enumerate(v)} for l, v in trs.items()}}, ensure_ascii=False))
G = ['τί ἐστι;', 'νόμος, ἔφη,', 'καλός.', 'οὔ.']; EN = ['What is it?', 'Law, he said,', 'is fine.', 'No.']
def reg(before): w('tools/stages/registry.json', json.dumps({'sense_reading': {'published_before': before}, 'stages': {}, 'profiles': {'prose': {}}}, ensure_ascii=False))
def site(before=None):
    shutil.rmtree(P('tools'), ignore_errors=True); shutil.rmtree(P('data'), ignore_errors=True); reg(before if before is not None else {'solo': ['en', 'ru'], 'duo': ['en']})
    w('tools/stages/works.tsv', 'solo|prose|legacy|\nduo|prose|legacy|\n'); w('tools/stages/human_signoff.tsv', '# none\n'); w('tools/stages/tr_scans.tsv', '# scans\nSolo en|A. Translator, 1900|archive.org bwb_X0-1|PDF leaf = page + 1|\nSolo ru|N. N., 1863|«Том N, 1863.pdf»|leaf = page|\n')
    text('solo', G, en=EN, ru=['Что это?', 'Закон, сказал,', 'прекрасен.', 'Нет.']); text('duo-1', ['ἦν ποτε.', 'ἔπειτα δὲ'], en=['There was.', 'Then']); text('duo-2', ['ἦλθεν.', 'τέλος.'], en=['he came.', 'End.'])
def rec(lines, by='agent', t='solo', l='en', *o): w('src/r.tsv', lines); return tr('record', t, l, P('src/r.tsv'), '--by', by, *o)
def has(k, t='solo', l='en', work=None): return any(x.startswith(f'{t}\t{l}\t{k}\t') for x in rd(f'tools/stages/evidence/{work or re.sub("-[0-9]+$", "", t)}/A05.read.tsv').split('\n'))
def counts(t='solo', l='en'): return next((x for x in tr('status', re.sub(r'-\d+$', '', t), l)[1].split('\n') if x.startswith(t + ' ')), '')
ANS = lambda ks, t='solo': ''.join(f'{t}|en|{k}\tok\tnone\t\n' for k in ks)
try:
    subprocess.run(['git', 'init', '-q', T])
    # ---------- 12: an answer proves only what the sheet showed ----------
    def sheet(t='solo'): shutil.rmtree(P('sh'), ignore_errors=True); tr('pack', P('sh'), t, 'en'); return P('sh', f'{t}.en.01.txt')
    def take(f, ks, t='solo'): w('src/a.tsv', ANS(ks, t)); return tr('take', f, P('src/a.tsv'), '--by', 'agent')
    site(); rec('1.1\tok\n1.2\tok\n1.4\tok\n'); f = sheet(); body = open(f, encoding='utf8').read(); ok('12 the sheet shows the neighbours', body.count('###') == 1 and 'CONTEXT 1.2' in body and 'CONTEXT 1.4' in body, body)
    r = take(f, ['1.3']); ok('12 nothing changed → taken', r[0] == 0 and '4 read' in counts(), r[1])
    site(); rec('1.1\tok\n1.2\tok\n1.4\tok\n'); f = sheet(); text('solo', G, en=[EN[0], 'A law, he said,', *EN[2:]]); r = take(f, ['1.3']); ok('12 the neighbour across an open border changed, the section did not → refused, the neighbour named', r[0] != 0 and 'context' in r[1] and '1.2' in r[1] and not has('1.3'), r[1])
    site(); rec('1.1\tok\n1.2\tok\n1.4\tok\n'); f = sheet(); text('solo', G, en=[*EN[:3], 'Never.']); r = take(f, ['1.3']); ok('12 a neighbour behind a finished sentence changed: the hash does not cover it → taken', r[0] == 0 and has('1.3'), r[1])
    site(); rec('1.1\tok\n1.2\tok\n1.4\tok\n'); f = sheet(); text('solo', [G[0], 'νόμος, ἔφη.', *G[2:]], en=EN); r = take(f, ['1.3']); ok('12 the border was open on the sheet and is closed now: another state → refused', r[0] != 0 and not has('1.3'), r[1])
    site(); f = sheet(); s_ = open(f, encoding='utf8').read(); w('sh/cut.txt', s_[:s_.index('### solo|en|1.2')] + s_[s_.index('### solo|en|1.3'):]); r = take(P('sh/cut.txt'), ['1.1', '1.3', '1.4']); ok('12 a sheet that does not show the context the hash covers → refused', r[0] != 0 and not has('1.3'), r[1])
    # pack --only changed: the sections that stop a publication, not the whole unread translation
    site(); git('add', '-A'); git('commit', '-qm', 'p'); at_ = git('rev-parse', 'HEAD'); w('tools/stages/registry.json', json.dumps({'sense_reading': {'published_before': {'solo': ['en', 'ru'], 'duo': ['en']}, 'published_at': at_}, 'stages': {}, 'profiles': {'prose': {}}})); rec('1.4\tok\n'); text('solo', [*G[:3], 'οὔ, ἔφη.'], en=[EN[0], 'A custom, he said,', *EN[2:]])
    shutil.rmtree(P('sh'), ignore_errors=True); r = tr('pack', P('sh'), 'solo', 'en', '--only', 'changed'); body = rd('sh/solo.en.01.txt'); ok('pack --only changed: changed words and old proof only', re.findall(r'### solo.en.(\S+)', body) == ['1.2', '1.4'], r[1] + body); r = tr('pack', P('sh'), 'solo', 'en', '--only', 'all'); ok('pack --only: nothing but "changed"', r[0] != 0, r[1])
    # books of one work: a sentence that runs over the end of a file
    site(); f = sheet('duo-1'); body = open(f, encoding='utf8').read(); ok('12 books: the sheet shows the neighbour of the next file', 'CONTEXT duo-2|1.1 (not judged)' in body and 'he came.' in body, body)
    r = take(f, ['1.1', '1.2'], 'duo-1'); ok('12 books: taken', r[0] == 0, r[1]); f2 = sheet('duo-2'); ok('12 books: … and of the file before', 'CONTEXT duo-1|1.2' in open(f2, encoding='utf8').read()); r = take(f2, ['1.1', '1.2'], 'duo-2'); ok('12 books: all read', r[0] == 0 and '2 read' in counts('duo-2'), r[1])
    text('duo-2', ['ἦλθεν.', 'τέλος.'], en=['he went.', 'End.']); ok('12 books: the beginning of book 2 changed → the open end of book 1 is to be read again, nothing else of it', '1 read' in counts('duo-1') and '1 to read again' in counts('duo-1'), counts('duo-1')); r = tr('todo', 'duo-1', 'en'); ok('12 books: todo shows it', 'context duo-2|1.1' in r[1] and 'he went.' in r[1], r[1])
    site(); r = take(sheet('duo-1'), ['1.1', '1.2'], 'duo-1'); text('duo-2', ['ἦλθεν.', 'τέλος.'], en=['he came.', 'The end.']); ok('12 books: what is not beside the border touches no proof', r[0] == 0 and '2 read' in counts('duo-1'), counts('duo-1'))
    h = lambda *t: hashlib.sha256('\x1f'.join(t).encode('utf8')).hexdigest()[:12]; site(); rec('1.1\tok\n1.2\tok\n1.3\tok\n'); have = [l.split('\t')[8] for l in rd('tools/stages/evidence/solo/A05.read.tsv').split('\n')[1:] if l]; both = h(f'{G[1]}\x1e{EN[1]}', f'{G[2]}\x1e{EN[2]}')
    ok('12 the hashes are made as before (15,656 readings stand on them)', have == [h(f'{G[0]}\x1e{EN[0]}'), both, both], have)
    # settle: credit without a reading only for what the correction explains
    def settle(l): w('src/f.tsv', l); return prog('tr_review.py', 'settle', P('src/f.tsv'), 'note', '--by', 'agent')
    site(); rec('1.1\tok\n1.2\terror\twrong word\n1.3\tok\n1.4\tok\n'); text('solo', G, en=[EN[0], 'Custom, he said,', *EN[2:]]); r = settle('solo|en|1.2\tLaw\tCustom\twhy\n'); ok('12 settle: the correction and its neighbour', r[0] == 0 and '4 read' in counts(), r[1] + counts())
    site(); rec('1.1\tok\n1.2\terror\twrong word\n1.3\tok\n1.4\tok\n'); text('solo', G, en=[EN[0], 'Custom, he said,', 'is ugly.', EN[3]]); r = settle('solo|en|1.2\tLaw\tCustom\twhy\n'); ok('12 settle: the neighbour itself was changed too → not credited, said so', r[0] == 1 and '1.3' in r[1] and '2 to read again' in counts(), r[1] + counts())
    site(); text('solo', G, en=[EN[0], 'Custom, he said,', *EN[2:]]); r = settle('solo|en|1.2\tLaw\tCustom\twhy\n'); ok('12 settle: a section never read is not read by a correction of one word', r[0] == 1 and not has('1.2'), r[1])
    # ---------- 13: an evidence file must name the section ----------
    site(); w('src/list.tsv', '# read\nsolo\ten\t1.1\tsense\nsolo\ten\t1.2\tcut\nsolo\ten\t1.4\n'); w('src/prose.md', 'The English translation of Solo was read whole beside the Greek, by the main AI.\n'); git('add', '-A'); git('commit', '-qm', 'x'); at = git('rev-parse', 'HEAD')
    def imp(ks, ev, sc='sense', l='en'): w('src/i.tsv', ''.join(f'solo\t{l}\t{k}\t{sc}\n' for k in ks)); return tr('import', P('src/i.tsv'), '--by', 'ai', '--date', TODAY, '--evidence', ev, '--at', at)
    r = imp(['1.3'], 'src/list.tsv'); ok('13 the evidence file exists but does not name the section → refused', r[0] != 0 and '1.3' in r[1] and not has('1.3'), r[1]); r = imp(['1.2'], 'src/list.tsv'); ok('13 named, but for the cut, not the sense → refused', r[0] != 0 and not has('1.2'), r[1])
    r = imp(['1.4'], 'src/list.tsv'); ok('13 named without a scope and without a line of the map → refused', r[0] != 0, r[1]); r = imp(['1.1'], 'src/list.tsv'); ok('13 text, language, section and scope named → taken over', r[0] == 0 and has('1.1'), r[1])
    r = imp(['1.3'], 'src/prose.md'); ok('13 prose without a line of the map → refused', r[0] != 0, r[1]); M = lambda sec, words, sc='sense', l='en': w('tools/stages/evidence_map.tsv', f'src/prose.md\tsolo\t{l}\t{sec}\t{sc}\t{words}\twho\n')
    M('all', 'The Russian translation of Solo was read whole beside the Greek'); r = imp(['1.3'], 'src/prose.md'); ok('13 the map quotes words that do not stand in the file → refused', r[0] != 0, r[1]); Q_ = 'The English translation of Solo was read whole beside the Greek'
    M('1.1-1.2', Q_); r = imp(['1.3'], 'src/prose.md'); ok('13 outside the range of the map → refused', r[0] != 0, r[1]); M('all', Q_, 'cut'); r = imp(['1.3'], 'src/prose.md'); ok('13 the map for the other scope → refused', r[0] != 0, r[1]); M('1.2-1.3', Q_); r = imp(['1.3'], 'src/prose.md'); ok('13 the words stand there, the section is in the range → taken over', r[0] == 0 and has('1.3'), r[1])
    ok('13 both count', '2 read' in counts(), counts()); w('tools/stages/evidence_map.tsv', ''); c_ = tr('coverage', 'solo')[1]; ok('13 without the support: a weaker status, visible, not deleted, not counted', '1 read' in counts() and has('1.3') and 'taken over without a section list' in c_ and '1 of 4' in c_, counts() + c_)
    # ---------- 14: a person signs for himself ----------
    site(); r = rec('1.1\tok\n', 'human:N. N.'); ok('14 human without his line → refused', r[0] != 0 and not has('1.1'), r[1]); c_ = re.findall(r'\|en sense\|([0-9a-f ]+)', r[1]); ok('14 … the code is named, nothing is written into the file', c_ and rd('tools/stages/human_signoff.tsv') == '# none\n' and 'neither Claude nor a program' in r[1], r[1])
    sg = lambda c, n='N. N.', st='A05.read', sc='en sense': w('tools/stages/human_signoff.tsv', f'solo|{st}|{n}|2026-12-23|{sc}|{c}\n'); c_ = c_[0].strip() if c_ else 'x'
    sg('abcdef123456'); ok('14 another code → refused', rec('1.1\tok\n', 'human:N. N.')[0] != 0); sg(c_, 'M. M.'); ok('14 another name → refused', rec('1.1\tok\n', 'human:N. N.')[0] != 0); sg(c_); ok('14 another section with the same signature → refused', rec('1.2\tok\n', 'human:N. N.')[0] != 0)
    r = rec('1.1\tok\n', 'human:N. N.'); ok('14 his own line for this reading → recorded, counts', r[0] == 0 and '1 read' in counts(), r[1] + counts()); w('tools/stages/human_signoff.tsv', ''); ok('14 the line taken away → no proof, and it stops a publication', '0 read' in counts() and 'not signed' in tr('changes', 'solo')[1], counts())
    def led(*l): w('tools/stages/checks.tsv', '\n'.join(l) + '\n'); return prog('checks.py', '--check')
    L_ = 'solo|word cards|human|1|1|d|read'; site(); sg('x', st='A02', sc='all'); r = led(L_); ok('14 checks.py: a signature for something else of the text → refused', r[0] == 1 and 'signed' in r[1], r[1]); w('tools/review_human.tsv', 'solo|0|α\n'); ok('14 checks.py: a line in review_human.tsv signs no whole object', led(L_)[0] == 1)
    c_ = prog('checks.py', 'code', 'solo', 'word cards')[1].strip(); sg(c_, st='checks', sc='word cards'); r = led(L_); ok('14 checks.py: his line for this object and state → accepted', r[0] == 0, r[1]); ok('14 checks.py: not for another object', led('solo|translation en|human|4|4|d|read')[0] == 1)
    d_ = json.load(open(P('data/solo.json'))); d_['P'] = [['y']]; w('data/solo.json', json.dumps(d_)); ok('14 checks.py: the cards changed → the signature lapses', led(L_)[0] == 1)
    # ---------- 15: the translator's own words: kind, and the page seen ----------
    site(); r = rec('1.1\ttranslator\tτί left out\n'); ok('15 no kind → refused', r[0] != 0 and 'kind' in r[1], r[1])
    for k in ('omission', 'addition', 'altered'):
        r = rec(f'1.1\ttranslator\tkind: {k}; τί\n'); ok(f'15 {k} without a page → refused', r[0] != 0 and 'page' in r[1], r[1])
    for pg in ('print seen', 'archive.org n5', 'archive.org bwb_X0-1', 'archive.org bwb_Y9-9 n5', 'bwb_X0 n5'): r = rec(f'1.1\ttranslator\tkind: omission; page: {pg}; τί\n'); ok(f'15 "{pg}" names no page of a known scan → refused', r[0] != 0 and not has('1.1'), r[1])
    r = rec('1.1\ttranslator\tkind: omission; page: archive.org bwb_X0-1 n5; τί left out\n'); ok('15 scan and leaf → recorded', r[0] == 0 and '1 read' in counts(), r[1]); r = rec('1.1\ttranslator\tkind: omission; page: archive.org bwb_X0-1 n5; τί\n', l='ru'); ok('15 the scan of another translation → refused', r[0] != 0, r[1])
    r = rec('1.1\ttranslator\tkind: omission; page: Том 2, 1863.pdf n40; τί\n', l='ru'); ok('15 a volume of a series', r[0] == 0, r[1]); r = rec('1.2\ttranslator\tkind: understanding; νόμος taken as "custom"\n'); ok('15 another understanding needs no page', r[0] == 0, r[1])
    for l_, want in (('ru', True), ('en', False)): w('tools/stages/tr_scans.tsv', rd('tools/stages/tr_scans.tsv') + ("Solo ru|N. N., a living translator|translator's own file|compared word for word|\n" if want else '')); r = rec("1.3\ttranslator\tkind: altered; page: translator's own file § 1c; τί\n", l=l_); ok(f'15 the file a living translator gave, declared for his language only ({l_})', (r[0] == 0) == want, r[1])
    w('src/a.tsv', 'solo|en|1.3\ttranslator\tnone\tκαλός left out\nsolo|en|1.4\tok\tnone\t\n'); r = tr('take', sheet(), P('src/a.tsv'), '--by', 'agent'); ok('15 take asks for it too, and writes nothing', r[0] != 0 and not has('1.4'), r[1])
    e_ = P('tools/stages/evidence/solo/A05.read.tsv'); x_ = open(e_, encoding='utf8').read().replace('kind: omission; page: archive.org bwb_X0-1 n5; τί left out', 'τί left out'); open(e_, 'w', encoding='utf8').write(x_); c_ = tr('coverage', 'solo')[1]; ok('15 an older line without a page: read, and marked', 'translator, page not named: 1' in c_ and '2 of 4' in c_, c_)
    r = tr('translator', 'solo'); ok('15 … counted by a kind that is called a guess', re.search(r'solo +en +omission \(guess\) +0 +1', r[1]), r[1]); ok('15 … the same line carried over as it stands', rec('1.1\ttranslator\tτί left out\n')[0] == 0 and rec('1.1\ttranslator\tτί is left out\n')[0] != 0)
    # ---------- 16: who is read whole is excused no longer ----------
    all4 = '1.1\tok\n1.2\tok\n1.3\tok\n1.4\tok\n'; site(); before = rd('tools/stages/registry.json'); rec(all4); rec('1.1\tok\n', l='ru'); rec('1.1\tok\n1.2\tok\n', t='duo-1'); r = tr('excuses'); ok('16 the complete one is named, one book of two is not complete; nothing is written unasked', 'solo: en\n' in r[1] and 'duo' not in r[1] and rd('tools/stages/registry.json') == before, r[1])
    ok('16 an excused hole does not stop a publication', tr('changes', 'solo')[0] == 0); r = tr('excuses', '--apply', 'yes'); B = json.loads(rd('tools/stages/registry.json'))['sense_reading']['published_before']; ok('16 taken off, the rest stays', B == {'solo': ['ru'], 'duo': ['en']} and 'none complete' in tr('excuses')[1], B); ok('16 complete → nothing stops it', tr('changes', 'solo')[0] == 0, tr('changes', 'solo')[1])
    x_ = open(e_, encoding='utf8').read(); open(e_, 'w', encoding='utf8').write(''.join(l for l in x_.splitlines(True) if not l.startswith('solo\ten\t1.3'))); r = tr('changes', 'solo'); ok('16 a later hole blocks', r[0] == 1 and 'solo en: 1 sections not read' in r[1] and '1.3' in r[1], r[1])
    site(); rec(all4); rec('1.2\terror\tcut one word late\n', 'agent', 'solo', 'en', '--scope', 'cut'); ok('16 an open error of a cut: not complete', 'solo' not in tr('excuses')[1]); site(); rec(all4); w('src/x', ''); rec('1.2\terror\twrong\n'); ok('16 an open error of the sense: not complete', 'solo' not in tr('excuses')[1])
finally: shutil.rmtree(T, ignore_errors=True)
# ---------- the real site ----------
os.environ.pop('ANAGNOSIS_ROOT', None); sys.path.insert(0, H); import tr_read as R
if hasattr(R, 'complete'):
    ok('site: no translation read whole is still excused (tr_read.py excuses --apply yes)', not R.complete(), R.complete())
    ok('site: every line of evidence_map.tsv quotes words of its file', all(len(m) == 7 and m[5] in R.body_of(m[0]) for m in R.s.rows(os.path.join(R.s.SD, 'evidence_map.tsv'), '\t')))
    ok('site: "every one of the 1462 cuts" of the English Anabasis is the number there is', sum(len(R.edges(d, 'en')) for _, _, d in R.s.parts('anabasis')) == 1462)
else: ok('site: tr_read.py complete()', False)
print(f'{"FAILED: " + str(len(BAD)) if BAD else "reading of translations: all tests passed"}'); sys.exit(1 if BAD else 0)
