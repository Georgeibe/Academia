#!/usr/bin/env python3
"""Attested noun forms of Attic prose: GLAUx (https://github.com/alekkeersmaekers/glaux; licence per source text, mostly CC BY-SA, see its metadata.txt), all XML files in the folder but Herodotus (0016) and
the works that the site itself has (tools/roles.py TEXTS): there the corrected cards of the site speak, not the automatic tag. Only words tagged as nouns, only lemmas of data/nouns.json and the other spellings in tools/noun_lemmas.tsv.
Writes tools/noun_att.json.gz: {lemma: {number gender case|form: [tokens in sentences annotated by hand, tokens annotated automatically, first place]}}; form: NFC, acute for grave.
Read by tools/noun_evidence.py. The XML is not needed for that.
usage: noun_attest.py [GLAUX_XML_DIR]   (default $ANAGNOSIS_GLAUX_DIR or /tmp/gt/glaux/xml)
       noun_attest.py --homonyms LSJ.pkl   writes tools/noun_homonyms.tsv (the pickle of tools/lsj_build.py: a dict by the keys of the LSJ entries)"""
import collections, glob, gzip, json, os, re, sys, unicodedata as U
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = os.path.join(R, 'tools', 'noun_att.json.gz'); nfc = lambda s: U.normalize('NFC', s)
def site_files():
    """GLAUx files of the works on the site"""
    src = open(os.path.join(R, 'tools', 'roles.py'), encoding='utf8').read(); T = eval(re.search(r'TEXTS = (\{.*?\})\n', src, re.S).group(1))
    for l in re.findall(r'TEXTS\.update\((.*)\)\n', src): T.update(eval(l))
    return {v[0] for v in T.values()}
def homonyms(pkl):
    """nouns of the site whose letters LSJ has in several numbered entries"""
    import pickle; sys.path.insert(0, os.path.join(R, 'tools')); from noun_evidence import lemma_names, D
    G = collections.defaultdict(list); B = dict(zip('αβγδεζηθικλμνξοπρσςτυφχψω', 'abgdezhqiklmncoprsstufxyw')); p = os.path.join(R, 'tools', 'noun_homonyms.tsv'); head = open(p, encoding='utf8').readline(); n = 0
    for k in pickle.load(open(pkl, 'rb')):
        if re.search(r'\d$', k): G[re.sub('[^a-z*]', '', k)].append(k)
    with open(p, 'w', encoding='utf8') as f:
        f.write(head)
        for l in json.load(open(os.path.join(R, 'data', 'nouns.json'), encoding='utf8')):
            g = [k for m in lemma_names(l) for k in (lambda x: x if len(x) > 1 else [])(G.get(''.join(B.get(c, '') for c in D(m.lower())), []))]
            if len(g) > 1: f.write(f'{l}\t{" ".join(sorted(g))}\n'); n += 1
    print(n, 'homonyms')
def main(src):
    sys.path.insert(0, os.path.join(R, 'tools')); from noun_evidence import lemma_names
    want = {x for l in json.load(open(os.path.join(R, 'data', 'nouns.json'), encoding='utf8')) for x in lemma_names(l)}; skip = site_files(); A = collections.defaultdict(dict); n = 0
    rs = re.compile(r'<sentence [^>]*?analysis="(\w+)"'); rx = re.compile(r'<word [^>]*?form="([^"]*)"([^>]*?)lemma="([^"]*)"[^>]*?postag="(n[^"]{8})"')
    F = [f for f in sorted(glob.glob(os.path.join(src, '*.xml'))) if not os.path.basename(f).startswith('0016-') and os.path.basename(f)[:-4] not in skip]
    if not F: sys.exit(f'no GLAUx files in {src}')
    for f in F:
        hand = 0
        for ln in open(f, encoding='utf8'):
            m = rs.search(ln)
            if m: hand = m[1] == 'manual'; continue
            for form, div, lem, t in rx.findall(ln):
                lem = nfc(lem)
                if lem not in want or t[7] == '-' or t[2] == '-': continue
                k = t[2] + t[6] + t[7] + '|' + nfc(U.normalize('NFD', form).replace('\u0300', '\u0301')); d = re.findall(r'div_\w+="([^"]*)"', div); e = A[lem].setdefault(k, [0, 0, os.path.basename(f)[:-4] + ' ' + (d[-1] if d else '')]); e[0 if hand else 1] += 1; n += 1
    with open(OUT, 'wb') as g, gzip.GzipFile(filename='', mode='wb', fileobj=g, mtime=0) as z: z.write(json.dumps({k: A[k] for k in sorted(A)}, ensure_ascii=False, separators=(',', ':')).encode('utf8'))
    print(f'{len(F)} files of GLAUx ({len(skip)} works of the site left out), {n} words, {len(A)} lemmas → {os.path.relpath(OUT, R)}')
if __name__ == '__main__': homonyms(sys.argv[2]) if sys.argv[1:2] == ['--homonyms'] else main(sys.argv[1] if len(sys.argv) > 1 else os.environ.get('ANAGNOSIS_GLAUX_DIR', '/tmp/gt/glaux/xml'))
