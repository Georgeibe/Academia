#!/usr/bin/env python3
"""Joins the text files data/*.json of two branches part by part (they are one line each, git cannot): during a `git merge` that stopped at them.
Of every part (cards W, L, P …, translations tr) the side is taken that changed it since the common state; a translation is joined section by section.
Changed on both sides in two ways = refused, nothing is written for that file: decide by hand.
usage: join_data.py [FILE …]       without a name: every data/*.json git calls unmerged; writes, and adds them to the index
       join_data.py --test"""
import json, subprocess, sys
def join(o, a, b, path=''):
    """three states of one object → (joined, [what cannot be joined])"""
    if a == b or b == o: return a, []
    if a == o: return b, []
    if path in ('', '.tr') or path.startswith('.tr.') and path.count('.') == 2:
        if all(isinstance(x, dict) for x in (o, a, b)):
            out, bad, NO = {}, [], object()
            for k in list(a) + [k for k in b if k not in a]:
                v, e = join(o.get(k, NO), a.get(k, NO), b.get(k, NO), f'{path}.{k}'); bad += e
                if v is not NO: out[k] = v
            return out, bad
    return a, [path]
def side(n, f):
    r = subprocess.run(['git', 'show', f':{n}:{f}'], capture_output=True); return json.loads(r.stdout) if r.returncode == 0 else None
def count(o, a, b):
    """the word cards are numbered: if one side changed their number, the parts with word numbers (all but the translations) must come from that side alone"""
    n = [len(x.get('W', [])) for x in (o, a, b)]
    return [f'W: {n[0]} words became {n[1]} / {n[2]}, and the other side changed .{k}, which counts words' for k in o if k not in ('W', 'tr') and (n[1] != n[0] and b.get(k) != o[k] and b.get(k) != a.get(k) or n[2] != n[0] and a.get(k) != o[k] and a.get(k) != b.get(k))]
if __name__ == '__main__':
    if '--test' in sys.argv:
        o = {'W': [1, 2], 'L': [1], 'tr': {'ru': {'1.1': 'a', '1.2': 'b'}, 'ka': {'1.1': 'x'}}}; import copy
        a, b = copy.deepcopy(o), copy.deepcopy(o); a['W'] = [1, 3]; b['tr']['ru']['1.2'] = 'B'; a['tr']['ru']['1.1'] = 'A'
        r, e = join(o, a, b); ok = r == {'W': [1, 3], 'L': [1], 'tr': {'ru': {'1.1': 'A', '1.2': 'B'}, 'ka': {'1.1': 'x'}}} and not e
        b['W'] = [2, 2]; ok &= join(o, a, b)[1] == ['.W']; b['W'] = [1, 2]; b['tr']['ru']['1.1'] = 'C'; ok &= join(o, a, b)[1] == ['.tr.ru.1.1']; b['tr']['ru']['1.1'] = 'a'; b['tr']['ka2'] = {}; ok &= 'ka2' in join(o, a, b)[0]['tr'] and not join(o, a, b)[1]
        a, b = copy.deepcopy(o), copy.deepcopy(o); b['W'] = [0, 1, 2]; a['L'] = [2]; ok &= bool(count(o, a, b)); a['L'] = [1]; a['tr']['ru']['1.1'] = 'Z'; ok &= not count(o, a, b)
        print('join_data self-test:', 'pass' if ok else 'FAIL'); sys.exit(not ok)
    F = sys.argv[1:] or [f for f in subprocess.run(['git', 'diff', '--name-only', '--diff-filter=U'], capture_output=True, text=True).stdout.split() if f.startswith('data/') and f.endswith('.json')]; rc = 0
    for f in F:
        S = [side(n, f) for n in (1, 2, 3)]
        if None in S: print('NOT JOINED', f, 'one of the three states does not exist (new or deleted file)'); rc = 1; continue
        r, bad = join(*S); bad += count(*S)
        if bad: print('NOT JOINED', f, bad[:8]); rc = 1; continue
        raw = subprocess.run(['git', 'show', f':2:{f}'], capture_output=True, text=True).stdout
        open(f, 'w', encoding='utf8').write(json.dumps(r, ensure_ascii=False, separators=(',', ':')) + ('\n' if raw.endswith('\n') else '')); subprocess.run(['git', 'add', f], check=True); print('joined', f)
    sys.exit(rc)
