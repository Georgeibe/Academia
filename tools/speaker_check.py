"""Speakers in the translations against Burnet's speaker labels, Stephanus section by section.
usage: speaker_check.py TEXT_ID SPEAKERS.json (from burnet_compare.py) [lang …]
For every translation of the text (data/<text>.json "tr"), the speaker names that open a speech ("Сократ:",
"Сокр.", "Soc.", "სოკრატე:" …) are read per section and compared with Burnet's labels for the same section.
A difference means either a wrong speaker, a speech moved across a section boundary (the translation's section is
cut elsewhere than the Greek), or a speech the translator did not mark. Prints one line per difference."""
import sys, os, re, json

# Burnet's label → the names of this speaker in the translations (en, ru, ru2, ka), written exactly as they are printed,
# with the point or colon. A table of its own for every dialogue: the same abbreviation is another person elsewhere.
SOC = 'Soc. SOC. Socrates. Сокр. Сократ. Сократ: სოკრატე:'
SPEAKERS = {k: {l: [n.replace('_', ' ') for n in v.split()] for l, v in d.items()} for k, d in {
    'euthyphro': {'ΣΩ.': SOC, 'ΕΥΘ.': 'Euthyphro. Эвт. Евтифрон: ევთიფრონი:'},
    'crito': {'ΣΩ.': SOC, 'ΚΡ.': 'Crito. Критон. Критон: კრიტონი:'},
    'phaedo': {'ΕΧ.': 'Echecrates. Эхекр. Эхекрат: ექეკრატე:', 'ΦΑΙΔ.': 'Phaedo. Фед. Федон: ფედონი:'},
    'theaetetus': {'ΣΩ.': SOC, 'ΘΕΑΙ.': 'THEAET. Theaet. Теэт. Теэтет: თეეტეტი:', 'ΘΕΟ.': 'THEO. Theo. Феод. Феодор: თეოდოროსი:', 'ΕΥ.': 'EU. Эвкл. Евклид: ევკლიდე:', 'ΤΕΡ.': 'TERP. Терп. Терпсион: ტერფსიონი:'},
    'sophist': {'ΣΩ.': SOC, 'ΘΕΑΙ.': 'Theaet. Теэт. Теэтет: თეეტეტი:', 'ΘΕΟ.': 'Theo. Феод. Феодор: თეოდოროსი:', 'ΞΕ.': 'Str. Ин. Чужеземец: უცხოელი:'},
    'statesman': {'ΣΩ.': SOC, 'ΘΕΟ.': 'Theo. Феод. Феодор: თეოდოროსი:', 'ΞΕ.': 'Str. Ин. Чужеземец: უცხოელი:', 'ΝΕ. ΣΩ.': 'Y._Soc. Сокр._Мл. Сократ_Младший: უმცროსი_სოკრატე:'},
    'psymposium': {'ΑΠΟΛ.': 'Ap. Apol. Аполл. Аполлодор: აპოლოდორე:', 'ΕΤΑΙ.': 'Comp. Com. Fr. Друг. Др. Друг: მეგობარი:'},
    'phaedrus': {'ΣΩ.': SOC, 'ΦΑΙ.': 'Phaedrus. Федр. Федр: ფედროსი:'},
    'alcibiades': {'ΣΩ.': SOC, 'ΑΛ.': 'Alc. Алк. Алкивиад: ალკიბიადე:'},
    'laches': {'ΣΩ.': SOC, 'ΛΥ.': 'Lys. Лиз. Лисимах: ლისიმაქე:', 'ΜΕ.': 'Mel. Мел. Мелесий: მელესია:', 'ΝΙ.': 'Nic. Ник. Никий: ნიკიასი:', 'ΛΑ.': 'Lach. Лах. Лахет: ლაქესი:', 'ΠΑΙ.': 'Boy. Boys. Sons. Son. Мальч. Дети. Сын. Сыновья: Мальчик: ბიჭი: ვაჟები:'},
    'protagoras': {'ΣΩ.': SOC, 'ΕΤ.': 'Fr. Др. Друг: მეგობარი:'},
    'gorgias': {'ΣΩ.': SOC, 'ΚΑΛ.': 'Call. Калл. Калликл: კალიკლე:', 'ΧΑΙ.': 'Chaer. Хереф. Хер. Херефонт: ქერეფონი:', 'ΓΟΡ.': 'Gorg. Горг. Горгий: გორგია:', 'ΠΩΛ.': 'Pol. Пол. Пол: პოლოსი:'},
    'meno': {'ΣΩ.': SOC, 'ΜΕΝ.': 'Men. Мен. Менон: მენონი:', 'ΠΑΙ.': 'Boy. Мал. Мальч. Мальчик: ბიჭი:', 'ΑΝ.': 'An. Any. Ан. Анит: ანიტოსი:'},
    'hippiasmajor': {'ΣΩ.': SOC, 'ΙΠ.': 'Hipp. Ипп. Гиппий: ჰიპიასი:'},
    'ion': {'ΣΩ.': SOC, 'ΙΩΝ.': 'Ion. Ион. Ион: იონი:'},
}.items()}
# narrated: Burnet prints no speakers. For these the program proves nothing: the cuts are read with tools/tr_align.py
NARRATED = {'apology', 'charmides', 'parmenides'}
# whole names are also vocatives and subjects: a label only at the beginning of a sentence. An abbreviation is always a label,
# also where the translation lacks the stop before it («never come into existence Theaet. What do you mean?»)
FULL = {'Socrates.', 'Сократ.', 'Crito.', 'Критон.', 'Phaedrus.', 'Phaedo.', 'Echecrates.', 'Euthyphro.', 'Федр.', 'Ион.', 'Ion.', 'Пол.', 'Boy.', 'Boys.', 'Son.', 'Sons.', 'Сын.', 'Дети.', 'Друг.', 'Ан.', 'An.', 'Men.', 'Fr.'}
NAME, _RX = {}, None
def use(text):
    """choose the table of one dialogue; stops if the dialogue has none"""
    global NAME, _RX
    if text not in SPEAKERS: sys.exit(f'speaker_check: no table of speakers for {text}: add its speakers to SPEAKERS')
    NAME = {n: l for l, v in SPEAKERS[text].items() for n in v}
    alt = lambda ns: '|'.join(re.escape(n) for n in sorted(ns, key=len, reverse=True)) or '(?!)'
    ab = [n for n in NAME if n[-1] == '.' and n not in FULL]; fu = [n for n in NAME if n not in ab]
    _RX = re.compile(r'(?:^|(?<=[.?!…»;—“”")\]]\s)|(?<=[.?!…»;]))\s*(' + alt(fu) + r')(?=\s|$)|(?<![\w.])(' + alt(ab) + r')(?=\s|$)')
def spans(s):
    """[(position, Burnet's label)] of the names that open a speech"""
    return [(m.start(1) if m[1] else m.start(2), NAME[m[1] or m[2]]) for m in _RX.finditer(s)]
def labels(s): return [x[1] for x in spans(s)]
def uncovered(text, spk, tr):
    """what makes a comparison worthless: a speaker of Burnet's not in the table, a speaker never found in a translation"""
    bad = []; bl = {}
    for v in spk.values():
        for x in v: bl[x[0]] = bl.get(x[0], 0) + 1
    if not bl and text not in NARRATED: bad.append('no speakers in the Greek source, and the text is not listed as narrated')
    for l in bl:
        if l not in SPEAKERS.get(text, {}): bad.append(f'{l} ({bl[l]} speeches) is not in the table SPEAKERS')
    if not bad and bl:
        for lg, T in tr.items():
            if not T: continue
            c = {}
            for t in T.values():
                for x in labels(str(t)): c[x] = c.get(x, 0) + 1
            for l in bl:
                if not c.get(l): bad.append(f'{lg}: {l} ({bl[l]} speeches in the Greek) never found: its name in this translation is not in the table')
    return bad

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
        text, sp, lg, src = sys.argv[2:6]; use(text)
        T = json.load(open(src, encoding='utf8')); mv = fix_bounds(text, json.load(open(sp, encoding='utf8')), lg, T)
        json.dump(T, open(src, 'w', encoding='utf8'), ensure_ascii=False, indent=0)
        if len(sys.argv) > 6:
            with open(sys.argv[6], 'a', encoding='utf8') as f:
                for m in mv: f.write(f'{text}\t{lg}\t{m}\tboundary moved by whole speeches (speaker_check --fixbounds)\n')
        print(text, lg, len(mv), 'moved:', ' '.join(mv)); return
    if sys.argv[1] == '--bounds':   # speaker_check.py --bounds TEXT SPEAKERS.json LANG…
        text, spk = sys.argv[2], json.load(open(sys.argv[3], encoding='utf8')); use(text)
        for lg in sys.argv[4:]:
            for k, off in boundaries(text, spk, lg): print(f'{text}\t{lg}\t{k}\t{off:+d}')
        return
    text, spk = sys.argv[1], json.load(open(sys.argv[2], encoding='utf8'))
    if text in NARRATED: SPEAKERS.setdefault(text, {})
    use(text)
    d = json.load(open(os.path.join(os.path.dirname(__file__), '..', 'data', text + '.json'), encoding='utf8'))
    keys = [f"{pg[0]}{'abcde'[sc[0] - 1]}" for pg in d['pages'] for sc in pg[1]]
    langs = sys.argv[3:] or sorted(d['tr'])
    un = uncovered(text, spk, {l: d['tr'].get(l) for l in langs})
    for x in un: print('NOT COVERED', text, x, file=sys.stderr)
    if un: sys.exit(2)          # no result is better than a result that looks complete
    if not any(spk.values()): print(f'# {text}: narrated, no speakers in the Greek: nothing compared here (tools/tr_align.py)', file=sys.stderr)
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
        _, _, text, sp, lang, src = sys.argv; use(text)
        T = json.load(open(src, encoding='utf8')); m = shift(text, json.load(open(sp, encoding='utf8')), lang, T)
        json.dump(T, open(src, 'w', encoding='utf8'), ensure_ascii=False, indent=0); print(text, lang, 'moved', len(m), m)
    else: main()
