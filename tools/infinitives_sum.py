# infinitives_sum.py BASE HEAD TEXT…: what the reading of the infinitives changed between two commits, counted from data/*.json and the register
# (tools/infinitives.tsv of HEAD): marks that are the same, have other words or another governing word ("corrected"), are new or gone,
# each with the state of its infinitive in the register. The reports take their numbers from here, not from the logs of the entering programs.
import json, subprocess, sys, os, collections
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(R, 'tools'))
import infinitives as inf
K = ('aci', 'nci', 'an_inf', 'art_inf', 'hoste_inf', 'prin')
def show(c, f): return subprocess.run(['git', 'show', f'{c}:{f}'], cwd=R, capture_output=True, text=True, check=True).stdout
def compare(a, b, reg):
    """a, b: data before and after; reg: {number of the infinitive: state}"""
    f = lambda d: {(c[0], c[1]): (tuple(sorted(c[2])), tuple(c[3])) for c in d['C'] if c[1] in K and c[0] in reg}; x, y = f(a), f(b); n = collections.Counter()
    for k in x: n['same' if y.get(k) == x[k] else ('corrected' if k in y else 'gone') + ', ' + reg[k[0]]] += 1
    for k in y: n['new, ' + reg[k[0]]] += k not in x
    return +n
def main(base, head, texts):
    rows = [l.split('\t') for l in show(head, 'tools/infinitives.tsv').split('\n') if l and l[0] != '#']; tot = collections.Counter(); st = collections.Counter()
    for t in texts:
        a, b = (json.loads(show(c, f'data/{t}.json')) for c in (base, head)); assert len(a['W']) == len(b['W']); S = inf.sections(b)
        reg = {inf.one(b['W'], *S[r[1]], r[2]): r[7] for r in rows if r[0] == t}; n = compare(a, b, reg); s = collections.Counter(reg.values()); tot += n; st += s; print(t, len(reg), dict(s), dict(n), sep='\t')
    print('all', sum(st.values()), dict(st), dict(tot), sep='\t')
if __name__ == '__main__': main(sys.argv[1], sys.argv[2], sys.argv[3:])
