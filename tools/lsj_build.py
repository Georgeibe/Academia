#!/usr/bin/env python3
"""Build data/lsj.json: condensed LSJ definitions (English renderings marked <tr> in
the Perseus LSJ TEI, grouped by sense) for every lemma used on the site.

Source: Perseus Digital Library, LSJ (CC BY-SA), https://github.com/PerseusDL/lexica
Usage: lsj_build.py <path to .../pdllex/grc/lsj>
"""
import sys, os, re, glob, json, unicodedata as ud
from betacode.conv import beta_to_uni

here = os.path.dirname(os.path.abspath(__file__))
src = sys.argv[1]
N = lambda s: ud.normalize('NFC', s)
strip = lambda s: ''.join(c for c in ud.normalize('NFD', s) if not ud.combining(c)).lower()

# lemmas used on the site
need = set()
for f in glob.glob(os.path.join(here, '..', 'data', '*.json')):
    try:
        d = json.load(open(f, encoding='utf8'))
    except Exception:
        continue
    if isinstance(d, dict) and 'L' in d:
        for l in d['L']:
            need.add(N(l[0]))
need_strip = {}
for l in need:
    need_strip.setdefault(strip(l), []).append(l)

STOP = {'for', 'to', 'the', 'a', 'an', 'of', 'in', 'on', 'with', 'by', 'and', 'or', 'your', 'my',
        'had', 'has', 'have', 'having', 'was', 'is', 'be', 'been', 'against', 'from', 'at', 'as',
        'to be', 'i am', 'be', 'he', 'she', 'his', 'her', 'their', 'it', 'its', 'one', 'not', 'down', 'up', 'set', 'me', 'him', 'them'}
LATIN = {'sum','alius','aliud','ille','ipse','idem','sed','et','ibo','bona','dea','quantum','illis','esset','scala','naturae','hoc','est','sunt','qui','quae','quod','ubi','sc','scil','cf','ut','vel','atque','sive','etc','i.e','e.g','al','ib','ibid','id','eo','ea','res','vis','ius','eius','sui','se','ne','non','quam','quasi','nisi','enim','autem','ergo','ita','sic','tum','tunc','iam','modo'}
VOICE = {'Med.': 'mid.', 'Pass.': 'pass.', 'Act.': 'act.', 'Med. and Pass.': 'mid./pass.',
         'Pass. and Med.': 'mid./pass.'}

def clean(t):
    t = re.sub(r'<[^>]+>', '', t)
    t = re.sub(r'\s+', ' ', t).strip(' ,;:.')
    return t

def condense(entry):
    parts = re.split(r'(<sense [^>]*>)', entry)
    out, seen, total = [], set(), 0
    for k in range(1, len(parts), 2):
        n = re.search(r' n="([^"]*)"', parts[k])
        lvl = re.search(r'level="(\d)"', parts[k])
        body = parts[k + 1]
        head = clean(re.sub(r'<(cit|bibl)\b.*?</\1>', '', body[:400], flags=re.S))[:60]
        voice = ''
        for v in VOICE:
            if head.startswith(v) or re.match(r'^[^a-z]{0,12}' + re.escape(v), head):
                voice = VOICE[v]
                break
        trs = []
        cut = re.search(r'<(cit|bibl|foreign)\b', body)
        cut = cut.start() if cut else len(body)
        for j, m in enumerate(re.finditer(r'<tr\b[^>]*>(.*?)</tr>', body, re.S)):
            if j > 0 and m.start() > cut:
                break
            for t in clean(m.group(1)).split(', '):
                t = t.strip(' ,;:.')
                if len(t) < 3 or t.lower() in STOP or re.search(r'[a-z]\)|[/=\\]|[A-Z][a-z]*\.[A-Z]|[áéíóú]|Prooem|Proëm', t):
                    continue
                if any(w.lower().strip("'?!") in LATIN for w in t.split()) and len(t.split()) < 5:
                    continue
                if t.lower() in seen:
                    continue
                seen.add(t.lower())
                trs.append(t)
            if len(trs) >= 4:
                break
        if not trs:
            continue
        lab = n.group(1) if n else ''
        if lab in ('A',) and k == 1:
            lab = ''
        seg = (lab + '. ' if lab else '') + ('(' + voice + ') ' if voice else '') + ', '.join(trs)
        out.append(seg)
        total += len(seg)
        if total > 700:
            out.append('…')
            break
    return '; '.join(out).replace('; …', ' …')

res = {}
for f in sorted(glob.glob(os.path.join(src, 'grc.lsj.perseus-eng*.xml'))):
    x = open(f, encoding='utf8').read()
    for m in re.finditer(r'<entryFree\b[^>]*?key="([^"]+)"[^>]*>(.*?)</entryFree>', x, re.S):
        key = re.sub(r'\d+$', '', m.group(1).split(',')[0].strip())
        try:
            uni = N(beta_to_uni(key))
        except Exception:
            continue
        cands = [uni] if uni in need else [c for c in need_strip.get(strip(uni), []) if len(strip(c)) > 3 and c[:1].isupper() == uni[:1].isupper()]
        if not cands:
            continue
        txt = condense(m.group(2))
        if not txt:
            continue
        for c in cands:
            if c != uni and c in res and res[c][1]:
                continue  # exact match already found
            if c in res and res[c][1] == (c == uni):
                if c != uni:
                    continue  # accent-insensitive match: keep only the first entry
                if txt not in res[c][0]:
                    res[c][0].append(txt)
            else:
                res[c] = [[txt], c == uni]

SKIP = {'ὁ', 'ἄν', 'εἰ', 'μή', 'οὐ', 'ὅς', 'γάρ', 'τε', 'ὡς', 'εἰμί'}  # function words: LSJ entries too composite to condense (only example phrases survive)
out = {k: ' ‖ '.join(v[0][:3]) for k, v in sorted(res.items()) if k not in SKIP}
json.dump(out, open(os.path.join(here, '..', 'data', 'lsj.json'), 'w', encoding='utf8'),
          ensure_ascii=False, separators=(',', ':'))
print(len(need), 'lemmas;', len(out), 'with LSJ;', sum(map(len, out.values())) // 1024, 'KB')
