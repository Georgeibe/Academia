#!/usr/bin/env python3
"""The working environment of the checks: what is here, what is missing, how to get it. A new session starts with none of it, and
check.sh then says SKIPPED and passes, exec says BLOCKED.
usage: sources.py status [WORK]        every source of tools/stages/sources.json, Python modules, history; exit 1 if something is missing
       sources.py fetch SOURCE [WORK]  perseus_grc, perseus_prose, glaux_dir, scan_prose (for the work), morpheus, lemming_db (5.9 GB)
       sources.py verify SOURCE        a rebuilt morpheus / a newer lemming_db has another hash than the pinned one: run its program over
                                       every text whose A06 is recorded; only if every row is the same, write tools/stages/source_equivalents.tsv
Nothing is written into the repository except by verify. The MTP corpus is private: the owner attaches it (DEVELOPMENT.md)."""
import datetime, importlib.util, json, os, re, shutil, subprocess, sys, urllib.request, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import stages as s
RAW = 'https://raw.githubusercontent.com/'; IA = 'https://archive.org/download/'
# Xenophontis opera omnia, recogn. E. C. Marchant, Oxonii. The years in the archive.org catalogue are WRONG; these were read on the title
# page and its verso (Dec 22, 2026). Vol. II has two editions with different texts (Apology 24: first οὔτε, second οὐδὲ); Perseus follows the second.
#   xenophontisopera02xeno       II, editio altera (1921)          (catalogue: 1901)
#   xenophontisopera02xeno_0     II, editio altera, reprint 1962   (catalogue: 1921)
#   operaomniarecogn02xenouoft   II, first edition (preface 1900)  (catalogue: 1900)
#   xenophontisopera03xeno       III, 1904, reprint 1957           (catalogue: 1900)
#   operaomniarecogn03xenouoft   III, an early impression, before 1921 (catalogue: 1900)
#   operaomniarecogn04xenouoft is left out: its OCR is in Latin letters
SCANS = {'marchant2': ['xenophontisopera02xeno', 'xenophontisopera02xeno_0', 'operaomniarecogn02xenouoft'], 'marchant3': ['xenophontisopera03xeno', 'operaomniarecogn03xenouoft'],
         'marchant4': ['xenophontisopera04xeno']}
def get(url, dst):
    if os.path.exists(dst): return
    os.makedirs(os.path.dirname(dst), exist_ok=True); tmp = dst + '.part'
    with urllib.request.urlopen(url, timeout=120) as r, open(tmp, 'wb') as f: shutil.copyfileobj(r, f, 1 << 20)
    os.replace(tmp, dst); print(f'{dst}  ({os.path.getsize(dst):,} bytes)')
def where(name):
    e = s.sources()[name]; t = os.environ.get(e.get('env', '-')) or e['path']; return os.path.join(t, '{f}') if '{f}' in e['path'] and '{f}' not in t else t
def names(work): return [n for _, n, _ in s.parts(work)] if work else []
def fetch(name, work):
    if name in ('perseus_grc', 'perseus_prose', 'glaux_dir', 'scan_prose') and not work: sys.exit('name the work: sources.py fetch ' + name + ' WORK')
    if name in ('perseus_grc', 'perseus_prose'):
        for f in sorted({s.sources()[name]['files'].get(n) for n in names(work)} - {None}): get(f'{RAW}PerseusDL/canonical-greekLit/master/data/{f}', where(name).replace('{f}', f))
    elif name == 'glaux_dir':
        for g in sorted({s.glaux_of(n)[0] for n in names(work) if s.glaux_of(n)}): get(f'{RAW}alekkeersmaekers/glaux/master/xml/{g}.xml', os.path.join(where(name), g + '.xml'))
    elif name == 'scan_prose':
        for v in sorted({s.sources()[name]['files'].get(n) for n in names(work)} - {None}):
            for i in SCANS[v]:
                try: get(f'{IA}{i}/{i}_djvu.xml', os.path.join(where(name).replace('{f}', v), i + '_djvu.xml'))
                except Exception as e: print(f'{i}: {e}')
    elif name == 'morpheus':
        for x in ('gcc', 'make', 'flex', 'git'):
            if not shutil.which(x): sys.exit(f'{x} is needed to build Morpheus (apt-get install {x})')
        d = where(name)
        if not os.path.exists(d): subprocess.run(['git', 'clone', '-q', '--depth', '1', 'https://github.com/perseids-tools/morpheus', d], check=True)
        r = subprocess.run("make clean; CFLAGS='-std=gnu89 -fcommon' make && make install", shell=True, cwd=d + '/src', capture_output=True, text=True, errors='replace')
        if not os.path.exists(d + '/bin/cruncher'): sys.exit('build failed: ' + r.stderr[-600:])
        print(d + '/bin/cruncher')
    elif name == 'lemming_db':
        d = where(name); z = d + '.zip'; get('https://lightandmatter.com/lemmatizer.sqlite.zip', z)
        with zipfile.ZipFile(z) as f: f.extract('lemmatizer.sqlite', os.path.dirname(d))
        os.remove(z); print(d)
    else: sys.exit(f'{name}: no public address' + (' (private: ask the owner to attach the file)' if name == 'mtp' else ''))
def status(work):
    bad = 0; reg = s.registry()
    for mod, pip, for_ in (('greek_accentuation', 'greek-accentuation', 'verb tables, tools/verbs/test_gen.py'), ('PIL', 'pillow', 'tools/print_page.py'), ('playwright', 'playwright', 'tools/test_browser.py')):
        if not importlib.util.find_spec(mod): bad += 1; print(f'MISSING  python module {mod}: pip install {pip}   ({for_})')
    if s.git('cat-file', '-e', reg['legacy_cutoff'] + '^{commit}').returncode: bad += 1; print(f'MISSING  commit {reg["legacy_cutoff"]} (the gate compares legacy texts with it): git fetch --depth=1000 origin main')
    use = {}
    for w in ([work] if work else s.works()):
        for sid in s.required(reg, s.works()[w]['profile']):
            for p in s.stage(reg, w, sid).get('producers', []):
                for n in p.get('sources', []): use.setdefault(n, {}).setdefault(sid, []).append(w)
    for n in s.sources():
        if n.startswith('_') or n not in use: continue
        here = []; miss = []; other = []
        for w in ([work] if work else s.works()):
            if not any(w in v for v in use[n].values()): continue
            for x in names(w):
                sha = s.src_sha(n, x); (here if sha else miss).append(x)
                if sha and s.pin_of(n, x) and not s.same_source(n, x, sha): other.append(x)
        st = 'MISSING ' if not here else 'OTHER   ' if other else 'ok      ' if not miss else 'partly  '; bad += st.strip() != 'ok' and (bool(work) or st == 'OTHER   ')
        print(f'{st} {n}: stages {", ".join(use[n])}; here for {len(here)} of {len(here) + len(miss)} files' + ('' if here else f'   → python3 tools/sources.py fetch {n}' + (f' {work}' if '{f}' in s.sources()[n]['path'] or n == 'glaux_dir' else '') if n != 'mtp' else '   → private: the owner attaches it')
              + (f'   other version than the pinned one: python3 tools/sources.py verify {n}' if other else ''))
    return 1 if bad else 0
def verify(name):
    if name not in ('morpheus', 'lemming_db'): sys.exit('verify is for morpheus and lemming_db; a new version of a text is accepted deliberately: stages.py pin')
    sha, pin = s.src_sha(name, '*'), s.pin_of(name, '*')
    if not sha: sys.exit(f'{name} is not here')
    if s.same_source(name, '*', sha): print(f'{name}: already accepted ({sha})'); return 0
    reg = s.registry(); done = []; out = os.path.join(s.OUT, 'verify')
    for w in s.works():
        rp = s.evp(w, 'A06', 'receipt.json')
        if not os.path.exists(rp): continue
        rc = json.load(open(rp)); snap = rc.get('snapshot', {}).get('cards')
        if rc.get('mode') != 'full' or rc.get('blocked'): continue
        if snap != s.fingerprints(w)['cards']: print(f'{w}: cards changed since the recorded run, no comparison possible'); continue
        for p in s.stage(reg, w, 'A06')['producers']:
            if name not in p['sources']: continue
            old = {i['id'] for i in s.read_items(w, 'A06') if i['source'] == p['name']}; new = set()
            for pre, n, d in s.parts(w):
                X = s.Part(pre, n, d, os.path.join(out, w, n)); os.makedirs(X.out, exist_ok=True); cmd = p['cmd'].replace('{work}', n).replace('{out}', X.out)
                for sn in p['sources']:
                    if not s.src_path(sn, n): sys.exit(f'{sn} is needed too')
                    cmd = cmd.replace('{src:%s}' % sn, s.src_path(sn, n))
                r = subprocess.run(cmd, shell=True, cwd=s.ROOT, capture_output=True, text=True)
                if r.returncode: sys.exit(f'{p["name"]} failed: {r.stderr[-300:]}')
                new |= {i[0] for i in s.PARSERS[p['parser']](X, r.stdout + r.stderr)[0]}
            print(f'{w} {p["name"]}: {len(new)} rows now, {len(old)} recorded, {len(new ^ old)} different')
            if new != old: print(f'NOT the same: {sorted(new ^ old)[:5]}. Accept a new version deliberately with "stages.py pin {name}" and repeat A06 of the recorded texts.'); return 1
            done.append(f'{w} {p["name"]} {len(new)}/{len(old)} rows')
    if not done: print('no recorded text to compare with'); return 1
    p = os.path.join(s.SD, 'source_equivalents.tsv'); head = '' if os.path.exists(p) else '# Other builds of a pinned source that gave exactly the recorded reports. Written by tools/sources.py verify, never by hand.\n# source|hash|pinned hash|evidence|date\n'
    open(p, 'a', encoding='utf8').write(head + f'{name}|{sha}|{pin}|{"; ".join(done)}|{datetime.date.today()}\n'); print(f'{name}: {sha} accepted as equivalent to {pin}'); return 0
if __name__ == '__main__':
    a = sys.argv[1:] + ['', '']
    if a[0] == 'status': sys.exit(status(a[1]))
    if a[0] == 'fetch' and a[1]: fetch(a[1], a[2]); sys.exit(0)
    if a[0] == 'verify' and a[1]: sys.exit(verify(a[1]))
    sys.exit(__doc__)
