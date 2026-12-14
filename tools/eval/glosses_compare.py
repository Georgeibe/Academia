"""Stage 3 (Dec 2026): the site's English glosses (data/lexicon.json) beside Logeion shortdefs and Lexika glosses.
No gloss is replaced: the output lists candidates for a human check.
usage: glosses_compare.py OUT.tsv  (SHORTDEFS=…/shortdefsGreekEnglishLogeion, LEMDB=…/lemmatizer.sqlite for Lexika's glosses table)"""
import sys, os, re, json, sqlite3, unicodedata as U
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SD = os.environ.get('SHORTDEFS', '/tmp/ev/shortdefs/shortdefsGreekEnglishLogeion')
LEMDB = os.environ.get('LEMDB', '/tmp/ev/lemdb/lemmatizer.sqlite')
def nfc(s): return U.normalize('NFC', s)
def key(l): return nfc(re.sub(r'[¹²³⁴0-9]', '', l.split(' (')[0])).strip()
sd = {}
for ln in open(SD, encoding='utf8'):
    a = ln.rstrip('\n').split('\t')
    if len(a) >= 2: sd.setdefault(nfc(a[0]), a[1])
lx = {nfc(l): g for l, g in sqlite3.connect(LEMDB).execute('select lemma, gloss from glosses')}
STOP = set('a an of to in on by with or as be is are it its from at oneself someone something sb sth (mid. mid pass. act. poet. gen. dat. acc'.split())
def words(s): return {w for w in re.findall(r'[a-z]+', (s or '').lower()) if w not in STOP and len(w) > 1}
def stem(w): return w[:5]
H = json.load(open(os.path.join(ROOT, 'data/lexicon.json'), encoding='utf8'))['h']
rows = []
for h in H:
    lem, pos, en, cnt = h[0], h[2], h[3], h[6]
    k = key(lem); s, x = sd.get(k, ''), lx.get(k, '')
    se = {stem(w) for w in words(en)}
    ov_s = len(se & {stem(w) for w in words(s)}) if s else ''
    ov_x = len(se & {stem(w) for w in words(x)}) if x else ''
    flag = ''
    if not s and not x: flag = 'NOT_IN_OTHERS'
    elif (ov_s == 0 or ov_s == '') and (ov_x == 0 or ov_x == ''): flag = 'NO_OVERLAP'
    elif not en: flag = 'SITE_EMPTY'
    rows.append([lem, pos, str(cnt), en, s, x, str(ov_s), str(ov_x), flag])
rows.sort(key=lambda r: (-int(r[2] or 0)))
with open(sys.argv[1], 'w', encoding='utf8') as f:
    f.write('lemma\tpos\tsite_count\tsite_en\tshortdefs\tlexika\toverlap_shortdefs\toverlap_lexika\tflag\n')
    for r in rows: f.write('\t'.join(c.replace('\t', ' ').replace('\n', ' ') for c in r) + '\n')
import collections
print(collections.Counter(r[8] for r in rows), 'in shortdefs', sum(1 for r in rows if r[4]), 'in lexika', sum(1 for r in rows if r[5]), 'of', len(rows))
