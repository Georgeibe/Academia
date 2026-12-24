#!/usr/bin/env python3
"""The ledger of checks, tools/stages/checks.tsv: who really looked at what, and at how much of it. Five kinds, never merged:
  agents-full   every object read by AI agents (subagents)
  main-full     every object read again by the main AI
  sample        only a part read (checked < of); says nothing about the rest
  program       compared or tested by a program; nobody read it
  human         read by a person; only with that person's own line in human_signoff.tsv, TEXT|checks|NAME|DATE|OBJECT|CODE, for exactly this object in its present
                state (the code: checks.py code TEXT OBJECT). A signature for something else of the same text, or for an earlier state, does not serve. No program and
                no AI writes that line
usage: checks.py --check            the ledger agrees with itself and with the data (part of tools/check.sh)
       checks.py code TEXT OBJECT   the version code of an object (word cards, translation ru …), for the person who signs
       checks.py TEXT               the table for a report"""
import glob, hashlib, json, os, re, sys
R = os.environ.get('ANAGNOSIS_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KINDS = ('agents-full', 'main-full', 'sample', 'program', 'human')
rows = lambda p, s='|': [l.rstrip('\n').split(s) for l in open(os.path.join(R, p), encoding='utf8') if l.strip() and l[0] != '#'] if os.path.exists(os.path.join(R, p)) else []
def code(text, obj):
    """version code of what a person signs: the cards; a translation with its Greek; for any other object the whole data of the text. None = there is no such text"""
    F = [p for p in (os.path.join(R, 'data', text + '.json'),) if os.path.exists(p)] or sorted(p for p in glob.glob(os.path.join(R, 'data', text + '-*.json')) if re.fullmatch(re.escape(text) + r'-\d+\.json', os.path.basename(p)))
    if not F: return None
    D = [json.load(open(p, encoding='utf8')) for p in F]; lang = obj.split()[1] if re.fullmatch(r'translation \S+', obj) else None
    what = [[d.get('W'), d.get('L'), d.get('P')] if obj == 'word cards' else [d.get('pages'), (d.get('tr') or {}).get(lang)] if lang else d for d in D]
    return hashlib.sha256(json.dumps([text, obj, what], ensure_ascii=False, sort_keys=True).encode('utf8')).hexdigest()[:12]
def signed(text, obj): c = code(text, obj); return bool(c) and any(len(r) >= 6 and r[:2] == [text, 'checks'] and r[2].strip() and r[3].strip() and r[4].strip() == obj and r[5].strip() == c for r in rows('tools/stages/human_signoff.tsv'))
def problems():
    err = []; led = rows('tools/stages/checks.tsv')
    for r in led:
        t = '|'.join(r[:3])
        if len(r) != 7: err.append(f'{t}: 7 columns expected (text|object|kind|checked|of|date|note)'); continue
        text, obj, kind, c, of, date, note = r
        if kind not in KINDS: err.append(f'{t}: kind {kind!r}'); continue
        if not (c.isdigit() and of.isdigit() and 0 < int(c) <= int(of)): err.append(f'{t}: numbers {c} of {of}'); continue
        if kind.endswith('-full') and c != of: err.append(f'{t}: "full" but {c} of {of}: that is a sample')
        if kind == 'sample' and c == of: err.append(f'{t}: a sample of everything? name who read it')
        if kind == 'human' and not signed(text, obj): err.append(f'{t}: no person has signed this (his own line in human_signoff.tsv for this object as it is now)')
        if not note.strip(): err.append(f'{t}: say what was done')
        p = os.path.join(R, 'data', text + '.json')
        if os.path.exists(p) and (obj == 'word cards' or obj.startswith('translation ')):
            d = json.load(open(p, encoding='utf8')); n = len(d['W']) if obj == 'word cards' else len(d.get('tr', {}).get(obj.split()[1], {}))
            if not n and obj.startswith('translation ') and [text, obj.split()[1]] in [r_[:2] for r_ in rows('tools/tr_withdrawn.tsv', '\t')]: continue      # taken off the site for its rights: the reading stays on record
            if int(of) != n: err.append(f'{t}: the text has {n}, the ledger says {of}: the check was made on another state')
    new = {r[0] for r in rows('tools/stages/works.tsv') if len(r) > 2 and r[2] == 'managed'}
    full = {r[0] for r in led if len(r) > 2 and r[1] == 'word cards' and r[2] in ('agents-full', 'main-full', 'human')}
    base = {r[0] for r in rows('tools/stages/text_base.tsv') if len(r) > 2 and r[2] == 'new rule'}
    for r in rows('tools/review_log.tsv'):
        if r[0] in new & base and r[1] == 'all' and r[0] not in full: err.append(f'{r[0]}: review_log.tsv says every card was read, the ledger does not say by whom')
    for t in new & base:
        if not any(r[0] == t for r in led): err.append(f'{t}: no line in the ledger of checks')
    return err, len(led)
if __name__ == '__main__':
    if sys.argv[1:] == ['--check']:
        e, n = problems(); print('\n'.join(e)); print(f'ledger of checks: {n} lines; FAIL: {len(e)}'); sys.exit(1 if e else 0)
    if sys.argv[1:2] == ['code'] and len(sys.argv) == 4: print(code(*sys.argv[2:]) or 'no such text'); sys.exit(0)
    if len(sys.argv) != 2: sys.exit(__doc__)
    for r in rows('tools/stages/checks.tsv'):
        if r[0] == sys.argv[1]: print(f'{r[1]:<34}{r[2]:<13}{r[3]:>6} of {r[4]:<7}{r[6]}')
