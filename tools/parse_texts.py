"""Re-parse the study texts with stanza (grc, perseus model) and refresh the cache in tools/parse/.
Needs: pip install stanza; python3 -c "import stanza; stanza.download('grc', package='perseus')".
usage: python3 tools/parse_texts.py [text ...]   (default: all study texts); then run tools/apply_glosses.py"""
import sys, os, json
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
import constructions_rules as CR
import stanza
nlp = stanza.Pipeline('grc', package='perseus', processors='tokenize,pos,lemma,depparse', tokenize_pretokenized=True, verbose=False, use_gpu=False)
for t in sys.argv[1:] or CR.TEXTS:
    d = json.load(open(os.path.join(here, '..', 'data', t + '.json'), encoding='utf-8')); W = d['W']
    sents = {}
    for cl, s in CR.clauses(d): sents.setdefault(s, []).extend(cl)
    S = [v for _k, v in sorted(sents.items())]
    doc = nlp([[W[i][0] for i in s] for s in S]); res = {}
    for s, sent in zip(S, doc.sentences):
        for i, w in zip(s, sent.words): res[i] = (s[w.head - 1] if w.head > 0 else -1, w.deprel)
    out = {}
    for p, secs in d['pages']:
        for v, _txt, (a, b) in secs:
            out[f'{p}.{v}'] = [[W[i][0], (res[i][0] - i) if i in res and res[i][0] >= 0 else None, res.get(i, (0, ''))[1]] for i in range(a - 1, b)]
    json.dump(out, open(os.path.join(here, 'parse', t + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print(t, len(S), 'sentences')
