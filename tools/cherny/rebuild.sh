cd /home/claude/academia
for b in 1 2 3; do GNTSP_DB=/tmp/ch/tmpl.db python3 tools/build.py /tmp/ch/cherny$b.xml cherny$b /tmp/ch/out >/dev/null 2>&1 || echo FAIL$b; python3 tools/export_site.py /tmp/ch/out/cherny$b.db tools/glosses_ru.tsv - - data/cherny-$b.json cherny section | tail -1; done
python3 tools/apply_glosses.py | grep cherny
