#!/usr/bin/env python3
"""What the checks need, what is here, and how to get the rest. A new session (another machine, GitHub) starts with nearly none of it.
usage: sources.py env                  packages, programs and sources check.sh needs; a missing one is printed as "SKIPPED: …", and
                                       check.sh then ends as INCOMPLETE (exit 3)
       sources.py status [WORK]        every external source of the stages (tools/stages/sources.json): here, missing, or another version
                                       than the pinned one, with the command that gets it; exit 1 if something is missing or different
       sources.py fetch SOURCE [WORK]  perseus_grc, glaux_dir, print_scans (of the work named), morpheus (built), lemming_db (6 GB)
       sources.py compare SOURCE WORK  the program of another build against the rows recorded for WORK. It tells whether THIS text gives the
                                       same rows. It proves nothing for other texts and accepts nothing: a build is accepted
                                       for one work at a time, by "stages.py pin SOURCE WORK" and a run of the stage
The MTP text of Plato is private: the owner attaches it (DEVELOPMENT.md). Nothing here changes the repository."""
import importlib.util, json, os, shutil, subprocess, sys, urllib.request, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import stages as s
RAW = 'https://raw.githubusercontent.com/'
PACKAGES = (('greek_accentuation', 'verb, noun and participle tables'), ('playwright', 'browser test'))
def env():
    need = [(f'Python package {m} ({w}): pip install -r tools/requirements.txt', importlib.util.find_spec(m)) for m, w in PACKAGES]
    need += [('node (participle tables)', shutil.which('node')), ('history of the repository (cutoff commit of the legacy texts): git fetch --depth=1000 origin main', not s.git('cat-file', '-e', s.registry()['legacy_cutoff'] + '^{commit}').returncode)]
    get = lambda n: 'the owner attaches it' if n == 'mtp' else f'python3 tools/sources.py fetch {n}'
    need += [(f'{t}: {get(n)}', os.path.exists(where(n))) for n, t in (('lemming_db', 'Lemming database'), ('morpheus', 'Morpheus'), ('glaux_dir', 'GLAUx xml'), ('mtp', 'MTP text of Plato'))]
    for name, there in need: print(('available: ' if there else 'SKIPPED: not available: ') + (name.split(': ')[0] if there else name))
    return 0
def where(name): e = s.sources()[name]; return os.environ.get(e.get('env', '-')) or e['path']
def files(work): return [n for _, n, _ in s.parts(work)]
def status(work):
    bad = 0; reg = s.registry(); use = {}; W = [work] if work else list(s.works())
    for w in W:
        for sid in s.required(reg, s.works()[w]['profile']):
            for p in s.stage(reg, w, sid).get('producers', []):
                for n in p.get('sources', []): use.setdefault(n, ({}, set()))[0].setdefault(sid, 1); use[n][1].add(w)
    for n, (stages, ws) in use.items():
        here, miss, other = [], [], []
        for w in W:
            if w not in ws: continue
            for x in files(w):
                sha = s.src_sha(n, x); (here if sha else miss).append(x)
                if sha and s.pin_of(n, x) not in (None, sha): other.append(x)
        state = 'missing' if not here else 'other version' if other else 'here' if not miss else 'partly'; bad += state in ('missing', 'other version') or bool(work and miss)
        print(f'{state:<14}{n}  stages {", ".join(stages)}  {len(here)} of {len(here) + len(miss)} files' + ('' if not miss else '  → the owner attaches it' if n == 'mtp' else f'  → python3 tools/sources.py fetch {n}' + ('' if n in ('morpheus', 'lemming_db') else f' {work or "WORK"}'))
              + (f'  → to use this build for a work: python3 tools/stages.py pin {n} {work or "WORK"}, then exec' if other else ''))
    return 1 if bad else 0
def get(url, dst):
    if os.path.exists(dst): return print('already here:', dst)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    with urllib.request.urlopen(url, timeout=120) as r, open(dst + '.part', 'wb') as f: shutil.copyfileobj(r, f, 1 << 20)
    os.replace(dst + '.part', dst); print(dst, f'{os.path.getsize(dst):,} bytes')
def fetch(name, work):
    if name in ('perseus_grc', 'glaux_dir', 'print_scans') and not work: sys.exit(f'name the work: sources.py fetch {name} WORK')
    if name == 'perseus_grc':
        for x in files(work):
            f = s.sources()[name]['files'].get(x); print(f'{x}: no file named in sources.json') if not f else get(f'{RAW}PerseusDL/canonical-greekLit/master/data/{f}', where(name).replace('{f}', f) if '{f}' in where(name) else os.path.join(where(name), f))
    elif name == 'glaux_dir':
        for g in sorted({s.glaux_of(x)[0] for x in files(work) if s.glaux_of(x)}): get(f'{RAW}alekkeersmaekers/glaux/master/xml/{g}.xml', os.path.join(where(name), g + '.xml'))
    elif name == 'print_scans':
        for x in files(work): subprocess.run([sys.executable, os.path.join(s.ROOT, 'tools', 'print_compare.py'), 'fetch', x, where(name)], check=True)
    elif name == 'morpheus':
        for x in ('gcc', 'make', 'flex', 'git'):
            if not shutil.which(x): sys.exit(f'{x} is needed to build Morpheus')
        d = where(name)
        if not os.path.exists(d): subprocess.run(['git', 'clone', '-q', '--depth', '1', 'https://github.com/perseids-tools/morpheus', d], check=True)
        r = subprocess.run("make clean; CFLAGS='-std=gnu89 -fcommon' make && make install", shell=True, cwd=os.path.join(d, 'src'), capture_output=True, text=True, errors='replace')
        if not os.path.exists(os.path.join(d, 'bin', 'cruncher')): sys.exit('build failed: ' + r.stderr[-600:])
        print(d)
    elif name == 'lemming_db':
        d = where(name); get('https://lightandmatter.com/lemmatizer.sqlite.zip', d + '.zip')
        with zipfile.ZipFile(d + '.zip') as z: z.extract('lemmatizer.sqlite', os.path.dirname(d))
        os.remove(d + '.zip'); print(d)
    else: sys.exit(f'{name}: no public address' + (' (private: the owner attaches it)' if name == 'mtp' else ''))
def compare(name, work):
    sid = next((i for i in s.registry()['stages'] if any(name in p.get('sources', []) for p in s.stage(s.registry(), work, i).get('producers', []))), None); rp = s.evp(work, sid or '-', 'receipt.json')
    if not sid or not os.path.exists(rp): sys.exit(f'{work}: no recorded run that used {name}: nothing to compare with')
    rc = json.load(open(rp, encoding='utf8')); fp = s.fingerprints(work); same = True
    if rc.get('blocked') or rc.get('mode') != 'full': sys.exit(f'{work} {sid}: no full run is recorded')
    if s.changed(rc['snapshot'], fp).get('cards'): sys.exit(f'{work} {sid}: the cards changed since the recorded run: run the stage instead')
    for p in s.stage(s.registry(), work, sid)['producers']:
        if name not in p.get('sources', []): continue
        old = {i['id'] for i in s.read_items(work, sid) if i['source'] == p['name']}; new = set()
        for pre, n, d in s.parts(work):
            X = s.Part(pre, n, d, os.path.join(s.OUT, 'compare', work, n)); os.makedirs(X.out, exist_ok=True); cmd = p['cmd'].replace('{work}', n).replace('{out}', X.out)
            for sn in p['sources']: cmd = cmd.replace('{src:%s}' % sn, s.src_path(sn, n) or sys.exit(f'{sn} is not here'))
            r = subprocess.run(cmd, shell=True, cwd=s.ROOT, capture_output=True, text=True)
            if r.returncode: sys.exit(f'{p["name"]}: {r.stderr[-300:]}')
            new |= {i[0] for i in s.PARSERS[p['parser']](X, r.stdout + r.stderr)[0]}
        same &= old == new; print(f'{work} {p["name"]}: {len(new)} rows now, {len(old)} recorded, {len(old ^ new)} different')
    print(f'This is a statement about {work} only: other texts have other words. Nothing was accepted or recorded.'); return 0 if same else 1
if __name__ == '__main__':
    a = sys.argv[1:] + ['', '', '']
    if a[0] == 'env': sys.exit(env())
    if a[0] == 'status': sys.exit(status(a[1]))
    if a[0] == 'fetch' and a[1]: sys.exit(fetch(a[1], a[2]))
    if a[0] == 'compare' and a[2]: sys.exit(compare(a[1], a[2]))
    sys.exit(__doc__)
