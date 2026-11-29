cd /home/claude/academia
GNTSP_DB=/tmp/ch/tmpl.db python3 tools/build.py /tmp/wh/white.xml white /tmp/wh/out >/dev/null 2>&1 || echo FAIL
python3 tools/export_site.py /tmp/wh/out/white.db tools/glosses_ru.tsv - - data/white.json white section | tail -1
python3 tools/apply_glosses.py | grep white
python3 -c "
import json;d=json.load(open('data/white.json'));T=json.load(open('/tmp/wh/titles.json'))
d['titles']={str(p[0]):T[str(p[0])] for p in d['pages']};json.dump(d,open('data/white.json','w'),ensure_ascii=False,separators=(',',':'))"
