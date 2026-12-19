# tagged phrases (/tmp/yz/w/tagged.json from tag_yz.py) -> /tmp/yz/w/yanzina.xml for tools/build.py (div_section = 1.<lesson>.<phrase no.>)
import json, html
T = json.load(open('/tmp/yz/w/tagged.json'))
out = ['<?xml version="1.0" encoding="UTF-8"?>', '<text>']; i = 0
for n, title, P in T['yz']:
    for sn, toks in P:
        for f, lem, tag in toks:
            i += 1
            if tag == 'punct': lem, tag = f, 'u--------'
            out.append(f'<word id="{i}" form="{html.escape(f)}" lemma="{html.escape(lem)}" postag="{tag}" div_section="1.{n}.{sn}"/>')
out.append('</text>')
open('/tmp/yz/w/yanzina.xml', 'w').write('\n'.join(out) + '\n')
print(i, 'tokens')
