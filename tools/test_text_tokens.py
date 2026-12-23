"""Tests of tools/text_tokens.py, then the check itself over the whole site. usage: python3 tools/test_text_tokens.py"""
import json, os, subprocess, sys, tempfile
here = os.path.dirname(os.path.abspath(__file__)); fails = []
def run(text, W):
    t = tempfile.mkdtemp(prefix='tt_'); os.makedirs(t + '/data'); json.dump({'pages': [[1, [[1, text, [1, len(W)]]]]], 'W': [[w, 0, 0] for w in W]}, open(t + '/data/demo.json', 'w'))
    p = subprocess.run([sys.executable, os.path.join(here, 'text_tokens.py'), 'demo'], env=dict(os.environ, ANAGNOSIS_ROOT=t), capture_output=True, text=True); return p.returncode, p.stdout.count('ITEM'), p.stdout + p.stderr
for name, a, want in (('same, οὔτε in two tokens, signs and elision', run('Σ. οὔτ’ ἔφη [ταῦτα] — καὶ ⟨τὸ⟩ τέλος;', ['οὔ', 'τ’', 'ἔφη', 'ταῦτα', 'καὶ', 'τὸ', 'τέλος']), 0),
                      ('a sign inside a word: the card of the word the editor reads', run('ὅτι [ἀνα]λεγόμενον, ἔφη', ['ὅτι', 'λεγόμενον', 'ἔφη']), 0), ('a sign inside a word: letters added, a breathing that comes back', run('δὲ ⟨κατα⟩καινόντων· ἂν [παρ]έχοιμι.', ['δὲ', 'κατακαινόντων', 'ἂν', 'ἔχοιμι']), 0), ('a whole word in brackets still counts', run('ὅτι [ἀνα] λεγόμενον', ['ὅτι', 'λεγόμενον']), 1),
                      ('word lost in the text', run('ἂν ἄλλως ἕλοις ἢ', ['ἂν', 'ἄλλως', 'μᾶλλον', 'ἕλοις', 'ἢ']), 1), ('word changed in one of the two', run('καὶ κακὸν ἔργον', ['καὶ', 'ἀγαθὸν', 'ἔργον']), 1),
                      ('accent changed in one of the two', run('καὶ νομὸς ἔστι', ['καὶ', 'νόμος', 'ἔστι']), 1)):
    if a[1] != want or a[0] != want: fails.append(f'{name}: {a[2][-300:]}')
p = subprocess.run([sys.executable, os.path.join(here, 'text_tokens.py')], capture_output=True, text=True); known = {l.split('|')[0] for l in open(os.path.join(here, 'text_tokens_known.tsv'), encoding='utf8') if l[0] != '#'}
items = [l for l in p.stdout.splitlines() if l.startswith('ITEM')]; real = [l for l in items if l.split('\t')[1] not in known]
if len(known) > len(items): fails.append('text_tokens_known.tsv names a place that is corrected: remove the line')
if 'CHECKED' not in p.stdout or real: fails += real[:10] or [p.stderr[-300:]]
print('\n'.join(fails)); print(f'section text against word list: 7 cases, {p.stdout.split()[-1]} sections of the site; known and open: {len(items) - len(real)}; FAIL: {len(fails)}'); sys.exit(1 if fails else 0)
