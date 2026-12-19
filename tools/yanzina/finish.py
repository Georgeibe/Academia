# lesson titles and the source line of every phrase (key SRC, shown under the phrase) from tools/yanzina/phrases.json
import json, os
H = os.path.dirname(os.path.abspath(__file__)); f = os.path.join(H, '..', '..', 'data', 'yanzina.json')
P = json.load(open(os.path.join(H, 'phrases.json'), encoding='utf8')); d = json.load(open(f, encoding='utf8'))
d['titles'] = {l: P['titles'][l] for l in P['lessons']}
SRC = {}
for l, items in P['lessons'].items():
    for n, g, ref, ok, note in items:
        s = ref + (f' · {note}' if note else '')
        SRC[f'{l}.{n}'] = s + ('' if ok else ' · ⚠ не сверено со свободным изданием: текст по учебнику')
d['SRC'] = SRC
json.dump(d, open(f, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
print(len(SRC), 'phrases')
