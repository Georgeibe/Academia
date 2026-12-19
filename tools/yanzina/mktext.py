# tools/yanzina/phrases.json -> /tmp/yz/w/text.json (input of tag_yz.py)
import json, os
H = os.path.dirname(os.path.abspath(__file__)); os.makedirs('/tmp/yz/w', exist_ok=True)
P = json.load(open(os.path.join(H, 'phrases.json'), encoding='utf8'))
T = {'yz': [[int(l), P['titles'][l], [[n, g] for n, g, *_ in P['lessons'][l]]] for l in P['lessons']]}
json.dump(T, open('/tmp/yz/w/text.json', 'w'), ensure_ascii=False)
