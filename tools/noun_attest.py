#!/usr/bin/env python3
"""Attested noun forms of Attic prose: GLAUx (https://github.com/alekkeersmaekers/glaux; licence per source text, mostly CC BY-SA, see its metadata.txt), all XML files in the folder but Herodotus (0016) and
the works that the site itself has (tools/roles.py TEXTS): there the corrected cards of the site speak, not the automatic tag. Only words tagged as nouns, only lemmas of data/nouns.json and the other spellings in tools/noun_lemmas.tsv.
Writes tools/noun_att.json.gz: {lemma: {number gender case|form: [tokens in sentences annotated by hand, tokens annotated automatically, first place]}}; form: NFC, acute for grave.
Read by tools/noun_evidence.py. The XML is not needed for that.
usage: noun_attest.py [GLAUX_XML_DIR]   (default $ANAGNOSIS_GLAUX_DIR or /tmp/gt/glaux/xml)
       noun_attest.py --homonyms LSJ.pkl   writes tools/noun_homonyms.tsv and tools/adj_homonyms.tsv (the pickle of tools/lsj_build.py: a dict by the keys of the LSJ entries)
       noun_attest.py --adjs [DIR]         the same for the adjectives: tools/adj_att.json.gz for tools/adj_evidence.py. Words tagged as adjective, numeral, pronoun or noun; lemmas of data/adjs.json and tools/adj_lemmas.tsv;
                                           --prons: tools/pron_att.json.gz for tools/pron_evidence.py, data/prons.json and tools/pron_lemmas.tsv;
                                           key: number gender case, then c or s for a comparative or superlative, + for a word tagged as a noun, then |form
       noun_attest.py --degrees [DIR]      every adjective, numeral, pronoun or participle-like word tagged as a comparative or superlative, same keys, by the lemma of GLAUx: tools/deg_att.json.gz for tools/degree_tables.py
       noun_attest.py --duals [DIR]        every word tagged as a dual (noun, adjective, numeral, pronoun): tools/dual_att.json.gz, [[word id of GLAUx, file, place, form, lemma, tag, 1 annotated by hand | 0 automatic] …];
                                           so that each line of tools/dual_read.tsv can be checked against the very word it speaks of, and a hand annotation that was read and found wrong be taken out alone"""
import collections, glob, gzip, json, os, re, sys, unicodedata as U
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = os.path.join(R, 'tools', 'noun_att.json.gz'); nfc = lambda s: U.normalize('NFC', s)
def site_files():
    """GLAUx files of the works on the site"""
    src = open(os.path.join(R, 'tools', 'roles.py'), encoding='utf8').read(); T = eval(re.search(r'TEXTS = (\{.*?\})\n', src, re.S).group(1))
    for l in re.findall(r'TEXTS\.update\((.*)\)\n', src): T.update(eval(l))
    return {v[0] for v in T.values()}
def ne_rows(name): return [l.rstrip('\n').split('\t') for l in open(os.path.join(R, 'tools', name), encoding='utf8') if l.strip() and l[0] != '#']
def homonyms(pkl, table='nouns', out='noun_homonyms.tsv'):
    """words of a table of the site whose letters LSJ has in several numbered entries"""
    import pickle; lemma_names = names(table); from noun_evidence import D
    G = collections.defaultdict(list); B = dict(zip('αβγδεζηθικλμνξοπρσςτυφχψω', 'abgdezhqiklmncoprsstufxyw')); p = os.path.join(R, 'tools', out); head = open(p, encoding='utf8').readline(); n = 0
    for k in pickle.load(open(pkl, 'rb')):
        if re.search(r'\d$', k): G[re.sub('[^a-z*]', '', k)].append(k)
    with open(p, 'w', encoding='utf8') as f:
        f.write(head)
        for l in json.load(open(os.path.join(R, 'data', table + '.json'), encoding='utf8')):
            g = [k for m in lemma_names(l) for k in (lambda x: x if len(x) > 1 else [])(G.get(''.join(B.get(c, '') for c in D(m.lower())), []))]
            if len(g) > 1: f.write(f'{l}\t{" ".join(sorted(g))}\n'); n += 1
    print(n, 'homonyms', table)
def names(table):
    """the function lemma → its names in GLAUx for this table"""
    sys.path.insert(0, os.path.join(R, 'tools')); import noun_evidence, adj_evidence, pron_evidence; return {'adjs': adj_evidence, 'prons': pron_evidence, 'nouns': noun_evidence}[table].lemma_names
def main(src, table='nouns'):
    deg = table == 'degs'; lemma_names = names('adjs' if deg else table); adj = table != 'nouns'; OUT = os.path.join(R, 'tools', {'adjs': 'adj', 'prons': 'pron', 'nouns': 'noun', 'degs': 'deg'}[table] + '_att.json.gz')
    want = {x for r in ne_rows('degrees.tsv') for x in lemma_names(r[0])} if deg else {x for l in json.load(open(os.path.join(R, 'data', table + '.json'), encoding='utf8')) for x in lemma_names(l)}; skip = site_files(); A = collections.defaultdict(dict); n = 0
    rs = re.compile(r'<sentence [^>]*?analysis="(\w+)"'); rx = re.compile(r'<word [^>]*?form="([^"]*)"([^>]*?)lemma="([^"]*)"[^>]*?postag="(' + ('[ampn]' if adj else 'n') + r'[^"]{8})"')
    F = [f for f in sorted(glob.glob(os.path.join(src, '*.xml'))) if not os.path.basename(f).startswith('0016-') and os.path.basename(f)[:-4] not in skip]
    if not F: sys.exit(f'no GLAUx files in {src}')
    for f in F:
        hand = 0
        for ln in open(f, encoding='utf8'):
            m = rs.search(ln)
            if m: hand = m[1] == 'manual'; continue
            for form, div, lem, t in rx.findall(ln):
                lem = nfc(lem)
                if lem not in want or t[7] == '-' or t[2] == '-' or deg and t[8] not in 'cs': continue
                k = t[2] + t[6] + t[7] + ((t[8] if t[8] in 'cs' else '') + ('+' if t[0] == 'n' else '') if adj else '') + '|' + nfc(U.normalize('NFD', form).replace('\u0300', '\u0301')); d = re.findall(r'div_\w+="([^"]*)"', div); e = A[lem].setdefault(k, [0, 0, os.path.basename(f)[:-4] + ' ' + (d[-1] if d else '')]); e[0 if hand else 1] += 1; n += 1
    with open(OUT, 'wb') as g, gzip.GzipFile(filename='', mode='wb', fileobj=g, mtime=0) as z: z.write(json.dumps({k: A[k] for k in sorted(A)}, ensure_ascii=False, separators=(',', ':')).encode('utf8'))
    print(f'{len(F)} files of GLAUx ({len(skip)} works of the site left out), {n} words, {len(A)} lemmas → {os.path.relpath(OUT, R)}')
def duals(src):
    rs = re.compile(r'<sentence [^>]*?analysis="(\w+)"'); rx = re.compile(r'<word id="(\d+)" form="([^"]*)"([^>]*?)lemma="([^"]*)"[^>]*?postag="([ampn].d[^"]{6})"'); O = []; skip = site_files()
    for f in sorted(glob.glob(os.path.join(src, '*.xml'))):
        b = os.path.basename(f)[:-4]; hand = 0
        if b.startswith('0016-') or b in skip: continue
        for ln in open(f, encoding='utf8'):
            m = rs.search(ln)
            if m: hand = int(m[1] == 'manual'); continue
            for i, form, div, lem, t in rx.findall(ln): O.append([int(i), b, (re.findall(r'div_\w+="([^"]*)"', div) or [''])[-1], nfc(U.normalize('NFD', form).replace('\u0300', '\u0301')), nfc(lem), t, hand])
    if not O: sys.exit(f'no GLAUx files in {src}')
    with open(os.path.join(R, 'tools', 'dual_att.json.gz'), 'wb') as g, gzip.GzipFile(filename='', mode='wb', fileobj=g, mtime=0) as z: z.write(json.dumps(O, ensure_ascii=False, separators=(',', ':')).encode('utf8'))
    print(len(O), 'duals,', sum(x[6] for x in O), 'annotated by hand')
if __name__ == '__main__':
    if sys.argv[1:2] == ['--homonyms']: homonyms(sys.argv[2]); homonyms(sys.argv[2], 'adjs', 'adj_homonyms.tsv'); homonyms(sys.argv[2], 'prons', 'pron_homonyms.tsv')
    else: a = [x for x in sys.argv[1:] if x[:2] != '--']; (duals if '--duals' in sys.argv else main)(a[0] if a else os.environ.get('ANAGNOSIS_GLAUX_DIR', '/tmp/gt/glaux/xml'), *(() if '--duals' in sys.argv else ('degs' if '--degrees' in sys.argv else 'adjs' if '--adjs' in sys.argv else 'prons' if '--prons' in sys.argv else 'nouns',)))
