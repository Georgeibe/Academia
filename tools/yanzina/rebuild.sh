# Phrases to the lessons of E. V. Yanzina's textbook (tools/yanzina/phrases.json) -> data/yanzina.json
cd /home/claude/academia
python3 tools/yanzina/mktext.py && python3 tools/yanzina/tag_yz.py >/dev/null && python3 tools/yanzina/mkxml.py
GNTSP_DB=/tmp/ch/tmpl.db python3 tools/build.py /tmp/yz/w/yanzina.xml yanzina /tmp/yz/w/out >/dev/null 2>&1 || echo FAIL
python3 tools/export_site.py /tmp/yz/w/out/yanzina.db tools/glosses_ru.tsv - - data/yanzina.json yanzina section | tail -1
python3 tools/apply_glosses.py | grep yanzina
python3 tools/yanzina/finish.py
