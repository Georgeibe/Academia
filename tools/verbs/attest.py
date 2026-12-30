#!/usr/bin/env python3
"""Attested verb forms of the corpus: GLAUx (https://github.com/alekkeersmaekers/glaux; licence per source text, mostly CC BY-SA, see its metadata.txt), Attic prose texts
in the repository's XML (everything except Herodotus, 0016), counted per lemma, 9-character AGDT tag and form.
Writes tools/verbs/att.json.gz, which build_all.py and ptc_att.py read (/tmp/vb/att.json is used if it exists).
usage: attest.py [GLAUX_XML_DIR]   (default /tmp/gt/glaux/xml; git clone https://github.com/alekkeersmaekers/glaux)"""
import glob, re, unicodedata, json, collections, gzip, os, sys
src = sys.argv[1] if len(sys.argv) > 1 else '/tmp/gt/glaux/xml'
rx = re.compile(r'<word [^>]*?form="([^"]*)"[^>]*?lemma="([^"]*)"[^>]*?postag="(v[^"]{8})"')
A = collections.defaultdict(collections.Counter)
HEAD = dict(l.rstrip('\n').split('\t') for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'att_heads.tsv'), encoding='utf8') if l.strip() and l[0] != '#')   # one headword for one verb
for f in [f for f in glob.glob(os.path.join(src, '*.xml')) if '/0016-' not in f]:
    for m in rx.finditer(open(f, encoding='utf8').read()):
        form, lem, pt = m.groups()
        lem = unicodedata.normalize('NFC', lem); A[HEAD.get(lem, lem)][pt + '|' + unicodedata.normalize('NFC', form)] += 1
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'att.json.gz')
with gzip.open(out, 'wt', encoding='utf8') as fh: json.dump({k: dict(v) for k, v in A.items()}, fh, ensure_ascii=False)
print(len(A), 'lemmas →', out)
