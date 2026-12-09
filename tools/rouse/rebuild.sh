cd /tmp/ro && python3 tag_ro.py | head -c 200 && python3 xml.py
cd /home/claude/academia
GNTSP_DB=/tmp/ch/tmpl.db python3 tools/build.py /tmp/ro/rouse.xml rouse /tmp/ro/out | tail -1
python3 tools/export_site.py /tmp/ro/out/rouse.db tools/glosses_ru.tsv - - data/rouse.json rouse section | tail -1
python3 tools/apply_glosses.py | grep -c rouse
python3 -c "
import json;d=json.load(open('data/rouse.json'));T=open('/tmp/ro/titles.txt').read().split('\n')
d['titles']={str(p[0]):T[p[0]-1] for p in d['pages']};json.dump(d,open('data/rouse.json','w'),ensure_ascii=False,separators=(',',':'))"
