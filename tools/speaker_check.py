"""Speakers in the translations against Burnet's speaker labels, Stephanus section by section.
usage: speaker_check.py TEXT_ID SPEAKERS.json (from burnet_compare.py) [lang …]
For every translation of the text (data/<text>.json "tr"), the speaker names that open a speech ("Сократ:",
"Сокр.", "Soc.", "სოკრატე:" …) are read per section and compared with Burnet's labels for the same section.
A difference means either a wrong speaker, a speech moved across a section boundary (the translation's section is
cut elsewhere than the Greek), or a speech the translator did not mark. Prints one line per difference."""
import sys, os, re, json

ABBR = {  # Burnet label -> names used in the translations (en Lamb, ru Karpov, ru2, ka)
    'ΣΩ.': ['Soc', 'Socrates', 'Сокр', 'Сократ', 'სოკრატე'], 'ΦΑΙ.': ['Phaedrus', 'Phaedr', 'Федр', 'ფედროსი'],
    'ΑΠΟΛ.': ['Ap', 'Apol', 'Apollodorus', 'Аполл', 'Аполлодор', 'აპოლოდორე'], 'ΕΤΑΙ.': ['Comp', 'Com', 'Fr', 'Friend', 'Др', 'Друг', 'მეგობარი'], 'ΛΑ.': ['Lach', 'Лах', 'Лахет', 'ლაქესი'], 'ΝΙ.': ['Nic', 'Ник', 'Никий', 'ნიკიასი'],
    'ΛΥ.': ['Lys', 'Лиз', 'Лисимах', 'ლისიმაქე'], 'ΜΕ.': ['Mel', 'Мел', 'Мелесий', 'მელესია'], 'ΠΑΙ.': ['Boy', 'Boys', 'Мальч', 'Дети', 'Мальчик', 'Сыновья', 'ბიჭი', 'ვაჟები', 'Отр'],
    'ΙΩΝ.': ['Ion', 'Ион', 'იონი'], 'ΜΕΝ.': ['Men', 'Мен', 'Менон', 'მენონი'], 'ΑΝ.': ['An', 'Any', 'Ан', 'Анит', 'ანიტოსი'],
    'ΚΑΛ.': ['Cal', 'Call', 'Калл', 'Калликл', 'კალიკლე'], 'ΠΩΛ.': ['Pol', 'Пол', 'პოლოსი'], 'ΓΟΡ.': ['Gor', 'Gorg', 'Горг', 'Горгий', 'გორგია'],
    'ΚΡ.': ['Crito', 'Cri', 'Критон', 'Крит', 'კრიტონი'],   # Crito (added for the stage journal trial, Dec 21, 2026)
    'ΧΑΙ.': ['Chaer', 'Хер', 'Херефонт', 'ქერეფონი'], 'ΕΤ.': ['Fr', 'Fri', 'Friend', 'Com', 'Comp', 'Др', 'Друг', 'მეგობარი'],
}
NAME = {n: k for k, v in ABBR.items() for n in v}

def labels(s):
    """speaker names opening a speech: at the start or after a sentence end, followed by ':' or '.' (Karpov, Lamb)"""
    out = []
    for m in re.finditer(r'(?:^|(?<=[.?!…»;—“"]\s)|(?<=[.?!…»;]))\s*([A-ZА-ЯЁ][a-zа-яё]{1,9}|[ა-ჿ]{3,12})(?:[.:])\s', s):
        n = m.group(1)
        if n in NAME: out.append(NAME[n])
    return out

def squash(seq):
    r = []
    for x in seq:
        if not r or r[-1] != x: r.append(x)
    return r

def burnet_seq(keys, spk):
    """Burnet's speakers per section, squashed; a label that repeats the speaker of the end of the previous section
    (a new paragraph of the same speech) is dropped"""
    out, last = {}, None
    for k in keys:
        seq = []
        for x in spk.get(k, []):
            if (seq[-1] if seq else last) != x[0]: seq.append(x[0])
        out[k] = seq
        if seq: last = seq[-1]
    return out

def boundaries(text, spk, lang, T=None):
    """Per Stephanus boundary: how many speeches Burnet has begun before it and how many the translation has. The
    difference is constant where the two agree (a missing or extra label in the translation shifts it once, for good);
    a boundary whose difference departs from both neighbours is a misplaced cut. Returns [(key, offset)] for those."""
    d = json.load(open(os.path.join(os.path.dirname(__file__), '..', 'data', text + '.json'), encoding='utf8'))
    keys = [f"{pg[0]}{'abcde'[sc[0] - 1]}" for pg in d['pages'] for sc in pg[1]]
    B = burnet_seq(keys, spk); T = T if T is not None else d['tr'].get(lang, {})
    nb = nt = 0; lastb = lastt = None; diff = []
    for k in keys:
        diff.append(nt - nb)
        for x in B[k]:
            if x != lastb: nb += 1; lastb = x
        for x in labels(T.get(k, '')):
            if x != lastt: nt += 1; lastt = x
    bad = []
    for i in range(1, len(keys) - 1):
        a, b, c = diff[i - 1], diff[i], diff[i + 1]
        if b != a and b != c: bad.append((keys[i], b - (a if a == c else round((a + c) / 2))))
    return bad

def eff_burnet(keys, spk, first):
    """Burnet's speaker sequence per section including the speaker carried over from the previous section when the
    section opens in the middle of a speech"""
    out, last = {}, None
    for k in keys:
        seq = [last] if last and not (spk.get(k) and spk[k][0][1] <= first[k] + 1) else []
        for x in spk.get(k, []):
            if not seq or seq[-1] != x[0]: seq.append(x[0])
        out[k] = seq
        if seq: last = seq[-1]
    return out

def eff_tr(keys, T):
    out, last = {}, None
    for k in keys:
        t = T.get(k, '').lstrip(); sp = spans(t)
        seq = [last] if last and not (sp and sp[0][0] < 3) else []
        for x in labels(t):
            if not seq or seq[-1] != x: seq.append(x)
        out[k] = seq
        if seq: last = seq[-1]
    return out

def fix_bounds(text, spk, lang, T, maxoff=2):
    """Move a misplaced cut by the number of whole speeches boundaries() reports (at most maxoff), always at a speaker's
    name; only kept if the boundary then agrees with its neighbours. Words are never changed."""
    d = json.load(open(os.path.join(os.path.dirname(__file__), '..', 'data', text + '.json'), encoding='utf8'))
    keys = [f"{pg[0]}{'abcde'[sc[0] - 1]}" for pg in d['pages'] for sc in pg[1]]
    first = {f"{pg[0]}{'abcde'[sc[0] - 1]}": sc[2][0] for pg in d['pages'] for sc in pg[1]}
    EB = eff_burnet(keys, spk, first)
    moved = []
    for _ in range(3):
        bad = boundaries(text, spk, lang, T)
        if not bad: break
        for k, off in bad:
            if not off or abs(off) > maxoff: continue
            i = keys.index(k); a = keys[i - 1]; ta, tb = T.get(a, ''), T.get(k, '')
            old = dict(T)
            if off > 0:   # the translation began `off` speeches too many before the boundary: last speeches of a go to k
                sa = spans(ta); starts = [x for j, x in enumerate(sa) if j == 0 or sa[j - 1][1] != x[1]]
                if len(starts) <= off: continue
                cut = starts[-off][0]; T[a], T[k] = ta[:cut].rstrip(), ta[cut:].rstrip() + ' ' + tb.lstrip()
            else:          # too few: the first speeches of k go to a
                sb = spans(tb); starts = [x for j, x in enumerate(sb) if j == 0 or sb[j - 1][1] != x[1]]
                if len(starts) <= -off: continue
                cut = starts[-off][0]   # (a leading continuation of the previous speech goes along with the first speech)
                T[a], T[k] = ta.rstrip() + ' ' + tb[:cut].rstrip(), tb[cut:]
            e0 = eff_tr(keys, old); et = eff_tr(keys, T)
            if (et[a] == EB[a]) + (et[k] == EB[k]) > (e0[a] == EB[a]) + (e0[k] == EB[k]): moved.append(f'{a}|{k}:{off:+d}')
            else: T.clear(); T.update(old)
    return moved

def main():
    if sys.argv[1] == '--fixbounds':   # speaker_check.py --fixbounds TEXT SPEAKERS.json LANG SOURCE.json [LOG]
        text, sp, lg, src = sys.argv[2:6]
        T = json.load(open(src, encoding='utf8')); mv = fix_bounds(text, json.load(open(sp, encoding='utf8')), lg, T)
        json.dump(T, open(src, 'w', encoding='utf8'), ensure_ascii=False, indent=0)
        if len(sys.argv) > 6:
            with open(sys.argv[6], 'a', encoding='utf8') as f:
                for m in mv: f.write(f'{text}\t{lg}\t{m}\tboundary moved by whole speeches (speaker_check --fixbounds)\n')
        print(text, lg, len(mv), 'moved:', ' '.join(mv)); return
    if sys.argv[1] == '--bounds':   # speaker_check.py --bounds TEXT SPEAKERS.json LANG…
        text, spk = sys.argv[2], json.load(open(sys.argv[3], encoding='utf8'))
        for lg in sys.argv[4:]:
            for k, off in boundaries(text, spk, lg): print(f'{text}\t{lg}\t{k}\t{off:+d}')
        return
    text, spk = sys.argv[1], json.load(open(sys.argv[2], encoding='utf8'))
    d = json.load(open(os.path.join(os.path.dirname(__file__), '..', 'data', text + '.json'), encoding='utf8'))
    keys = [f"{pg[0]}{'abcde'[sc[0] - 1]}" for pg in d['pages'] for sc in pg[1]]
    langs = sys.argv[3:] or sorted(d['tr'])
    spk = burnet_seq(keys, spk)
    n = 0
    for lg in langs:
        T = d['tr'].get(lg, {}); last = None
        for k in keys:
            b = spk[k]; t = squash(labels(T.get(k, '')))
            # a label that only repeats the speaker of the end of the previous section (a new paragraph of the same speech,
            # as the Loeb translations print it) is not a new speech: the same rule burnet_seq applies to Burnet's labels
            if t and t[0] == last and (not b or b[0] != t[0]): t = t[1:]
            if labels(T.get(k, '')): last = labels(T.get(k, ''))[-1]
            if b != t:
                n += 1; print(f'{text}\t{lg}\t{k}\tBurnet {" ".join(b) or "-"}\ttranslation {" ".join(t) or "-"}')
    print(f'# {text}: {n} differences in {len(keys)} sections x {len(langs)} translations', file=sys.stderr)


# ---------- moving whole speeches across a section boundary (python3 tools/speaker_check.py --shift …) ----------
def spans(s):
    out = []
    for m in re.finditer(r'(?:^|(?<=[.?!…»;—“"]\s)|(?<=[.?!…»;]))\s*([A-ZА-ЯЁ][a-zа-яё]{1,9}|[ა-ჿ]{3,12})(?:[.:])\s', s):
        if m.group(1) in NAME: out.append((m.start(1), NAME[m.group(1)]))
    return out

def shift(text, spk, lang, T):
    """Where a translation puts a whole speech in the neighbouring section (Ion 530a/b in Lamb and Karpov), move it
    to the section where Burnet has it. Only whole speeches move, cut at the speaker's name: no word is changed."""
    d = json.load(open(os.path.join(os.path.dirname(__file__), '..', 'data', text + '.json'), encoding='utf8'))
    keys = [f"{pg[0]}{'abcde'[sc[0] - 1]}" for pg in d['pages'] for sc in pg[1]]
    B = burnet_seq(keys, spk)
    moved = []
    for _ in range(4):
        for a, b in zip(keys, keys[1:]):
            ta, tb = T.get(a, ''), T.get(b, '')
            la, lb = squash(labels(ta)), squash(labels(tb))
            if la == B[a] and lb == B[b]: continue
            sa, sb = spans(ta), spans(tb)
            done = False
            for n in range(1, 4):   # the last n speeches of a belong to b
                if len(sa) > n and la[:-n] == B[a][:len(la) - n] and la[:-n] == B[a] and squash(la[-n:] + lb) == B[b]:
                    cut = sa[-n][0]; T[a], T[b] = ta[:cut].rstrip(), ta[cut:].rstrip() + ' ' + tb
                    moved.append(f'{a}→{b}'); done = True; break
            if done: continue
            for n in range(1, 4):   # the first n speeches of b belong to a
                if len(sb) > n and sb[0][0] < 3 and squash(la + lb[:n]) == B[a] and lb[n:] == B[b]:
                    cut = sb[n][0]; T[a], T[b] = ta.rstrip() + ' ' + tb[:cut].rstrip(), tb[cut:]
                    moved.append(f'{b}→{a}'); break
    return moved

if __name__ == '__main__':
    if '--shift' in sys.argv:   # speaker_check.py --shift TEXT SPEAKERS.json LANG SOURCE.json  (rewrites SOURCE.json)
        _, _, text, sp, lang, src = sys.argv
        T = json.load(open(src, encoding='utf8')); m = shift(text, json.load(open(sp, encoding='utf8')), lang, T)
        json.dump(T, open(src, 'w', encoding='utf8'), ensure_ascii=False, indent=0); print(text, lang, 'moved', len(m), m)
    else: main()
