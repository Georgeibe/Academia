"""Hashes of the whole content of sources, and files that several processes write (used by stages.py and eval/lemming_six.py).
content(PATH): sha256 of everything in a file or folder. What was hashed before is remembered in $ANAGNOSIS_OUT/source_hashes.json under path,
size, mtime, ctime and inode: ctime cannot be set back by a program, so a change in the middle with the same size and date is seen too.
fresh=True reads all bytes again whatever is remembered (stages.py pin, and every publication).
weak(PATH): the hash of large files (size and both ends) and of the program alone, used until Dec 23, 2026: it only serves to recognise old pins.
lock(PATH) and put(PATH, text): one writer at a time, and a reader sees the old file or the new one, never half of it."""
import contextlib, fcntl, hashlib, json, os, tempfile, time
BIG = 200 << 20; ALTERED = []          # files whose bytes are not the remembered ones although size, dates and inode are
def memo_path(): return os.path.join(os.environ.get('ANAGNOSIS_OUT', '/tmp/anagnosis_stages'), 'source_hashes.json')
@contextlib.contextmanager
def lock(path, beside=False):
    """the lock file stands beside the memory of the hashes, not in the repository; beside: next to the file, for one used with several $ANAGNOSIS_OUT"""
    d = os.path.join(os.path.dirname(memo_path()), 'locks'); os.makedirs(d, exist_ok=True)
    with open(path + '.lock' if beside else os.path.join(d, hashlib.sha256(os.path.realpath(path).encode()).hexdigest()[:16]), 'w') as f: fcntl.flock(f, fcntl.LOCK_EX); yield
def put(path, text):
    d = os.path.dirname(os.path.abspath(path)); os.makedirs(d, exist_ok=True); fd, tmp = tempfile.mkstemp(dir=d, prefix='.' + os.path.basename(path) + '.')
    try:
        with os.fdopen(fd, 'w', encoding='utf8') as f: f.write(text); f.flush(); os.fsync(f.fileno())
        os.chmod(tmp, os.stat(path).st_mode & 0o777 if os.path.exists(path) else 0o644); os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp): os.remove(tmp)
        raise
def stat_key(p): s = os.stat(p); return [s.st_size, s.st_mtime_ns, s.st_ctime_ns, s.st_ino]
def _memo():
    try: m = json.load(open(memo_path(), encoding='utf8')); return m if isinstance(m, dict) else {}
    except (OSError, ValueError): return {}            # nothing remembered, or not readable: everything is read again
def _file(p):
    a = hashlib.sha256()
    with open(p, 'rb') as f:
        while x := f.read(8 << 20): a.update(x)
    return a.hexdigest()
def content(paths, fresh=False):
    """one sha256 for a file, a folder (names and contents of all files in it) or a list of [name, path]"""
    if isinstance(paths, str) and os.path.isfile(paths): return _hash([paths], fresh)[0]
    L = []
    for name, p in ([['', paths]] if isinstance(paths, str) else paths):
        if not os.path.exists(p): return None
        if os.path.isfile(p): L.append((name, p)); continue
        for d, dirs, files in os.walk(p): dirs[:] = [x for x in dirs if x != '.git']; L += [(os.path.join(name, os.path.relpath(os.path.join(d, f), p)), os.path.join(d, f)) for f in files if os.path.isfile(os.path.join(d, f))]
    L.sort(); return hashlib.sha256('\n'.join(f'{n}\0{x}' for (n, _), x in zip(L, _hash([q for _, q in L], fresh))).encode()).hexdigest()
def _hash(files, fresh):
    m = _memo(); out = []; new = {}
    for p in files:
        r = os.path.realpath(p); k = stat_key(r); old = m.get(r)
        if fresh or not old or old[0] != k:
            x = _file(r)
            if stat_key(r) != k: raise RuntimeError(f'{p} changed while it was read')
            if old and old[0] == k and old[1] != x: ALTERED.append(p)
            if time.time_ns() - k[2] > 2 * 10**9: new[r] = [k, x]          # younger than two seconds: a second change could carry the same dates
            out.append(x)
        else: out.append(old[1])
    if new:
        with lock(memo_path()): put(memo_path(), json.dumps({**_memo(), **new}))
    return out
def weak(p):
    h = lambda b: hashlib.sha256(b).hexdigest()[:12]; n = os.path.getsize(p)
    with open(p, 'rb') as f:
        if n < BIG: return h(f.read())
        a = f.read(1 << 20); f.seek(n - (1 << 20)); return h(str(n).encode() + a + f.read())
