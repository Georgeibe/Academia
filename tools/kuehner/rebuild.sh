cd /home/claude/academia
GNTSP_DB=/tmp/ch/tmpl.db python3 tools/build.py /tmp/ku/kuehner.xml kuehner /tmp/ku/out >/dev/null 2>&1 || echo FAIL
python3 tools/export_site.py /tmp/ku/out/kuehner.db tools/glosses_ru.tsv - - data/kuehner.json kuehner section | tail -1
python3 tools/apply_glosses.py | grep kuehner
