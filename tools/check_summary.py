"""The report of tools/check.sh (ANAGNOSIS_CHECK_REPORT) as a page for GitHub: which checks ran, which did not, and why.
usage: check_summary.py REPORT.tsv EXIT_CODE     prints Markdown, and for every check that did not run a ::warning:: line on stderr"""
import sys
rows = [l.rstrip('\n').split('\t') + [''] * 3 for l in open(sys.argv[1], encoding='utf8') if l.strip() and l[0] != '#']; code = sys.argv[2]
n = lambda s: sum(r[1] == s for r in rows); bad, part = n('FAILED'), n('not run') + n('partly run')
head = 'FAILED' if bad or code == '1' else 'INCOMPLETE: this is not a pass' if part or code != '0' or not rows else 'All checks ran and passed'
print(f'## {head}\n\n{n("passed")} passed · {bad} failed · {n("partly run")} partly run · {n("not run")} not run\n')
if part: print('A check that did not run proves nothing. Before a publication `tools/publish.sh` demands all of them on a machine that has the sources (`python3 tools/sources.py status`).\n')
print('| check | result | why |\n|---|---|---|')
for r in sorted(rows, key=lambda r: ('FAILED', 'not run', 'partly run', 'passed').index(r[1])): print(f'| {r[0]} | {"**" + r[1] + "**" if r[1] != "passed" else "passed"} | {r[2].replace("|", "/")} |')
for r in rows:
    if r[1] in ('not run', 'partly run'): print(f'::warning title=Check {r[1]}: {r[0]}::{r[2]}', file=sys.stderr)
