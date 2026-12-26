#!/usr/bin/env python3
"""Steps of the vase-painting reading of Plato's Meno (vase/meno.html, js/vase-meno.js).

usage: python3 tools/vase/meno_steps.py [--check | -v]     writes data/vase/meno.json | compares it | lists the steps

TURNS: speaker and number of words of each of the 566 speeches, by the speaker labels of Burnet's text (Perseus tlg0059.tlg024.perseus-grc2,
whose letters are the same as ours). The speakers are compared here with the names in the Russian and the Georgian translation, speech by speech.
A step = a question with its answer; a speech of 23 words or more by another than Socrates begins its own step; CUT divides the long ones.
PIC: speech -> picture beside it, until the next entry. Greek and translations are cut out of data/meno.json, nothing is typed here.
The site has no English translation of the Meno yet: the field is null (the page says so).
Step in the file: [picture, state of it, Stephanus, [[speaker, Greek, ru2, en, ka], ...]]; a word ending in + is joined to the next one.
"""
import json, os, re, sys
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '')
d = json.load(open(R + 'data/meno.json', encoding='utf8')); W = d['W']
TURNS = """M30 S260 M20 S17 M8 S1 M5 S43 M1 S41 M122 S89 M12 S29 M1 S44 M13 S59 M11 S46 M2 S26 M12 S13 M1 S18 M2 S10 M1 S18 M1 S14 M2 S4 M1 S14 M1 S17 M2 S20 M17 S30 M6 S23 M9 S7 M3
S32 M16 S22 M16 S26 M18 S57 M2 S8 M1 S8 M1 S38 M1 S19 M1 S72 M1 S22 M4 S18 M2 S97 M6 S3 M2 S9 M1 S4 M3 S44 M6 S2 M34 S119 M7 S15 M2 S32 M7 S22 M10 S16 M2 S34 M4 S11 M4 S8
M2 S10 M2 S15 M2 S5 M1 S18 M9 S27 M3 S16 M1 S37 M10 S71 M27 S9 M2 S21 M2 S4 M1 S15 M3 S16 M1 S6 M4 S18 M14 S15 M6 S38 M3 S25 M1 S11 M3 S5 M2 S8 M5 S26 M10 S12 M2 S17 M1
S14 M2 S14 M11 S20 M1 S9 M12 S8 M6 S44 M4 S2 M2 S27 M7 S24 M1 S33 M6 S17 M1 S6 M4 S41 M1 S137 M3 S27 M6 S47 M4 S15 M149 S8 M4 S5 M3 S104 M37 S55 M10 S2 M3 S12 M3 S5 M6
S247 M23 S30 M26 S28 M4 S5 M5 S14 M2 S11 P1 S12 P2 S9 P1 S9 P2 S39 P1 S12 P1 S5 P1 S9 P3 S17 P1 S4 P1 S24 P6 S28 M1 S2 M2 S6 M1 S50 P1 S10 P2 S12 P1 S17 P2 S13 P1 S6 P3
S6 P3 S2 P1 S12 P2 S6 P1 S10 P1 S7 P1 S12 P1 S15 P3 S19 P1 S17 P1 S8 P1 S34 P1 S15 P1 S6 P1 S7 P1 S11 P2 S16 P9 S60 M2 S10 M4 S12 M3 S44 M1 S26 M5 S3 M2 S49 P1 S7 P1 S6
P1 S8 P2 S9 P1 S8 P1 S9 P2 S15 P1 S10 P2 S8 P2 S13 P1 S6 P1 S4 P1 S7 P1 S4 P1 S3 P2 S9 P1 S27 P5 S12 M3 S9 M2 S9 M1 S17 M1 S32 M1 S12 M1 S10 M2 S15 M1 S61 M7 S7 M4 S20 M1
S10 M1 S43 M1 S35 M9 S63 M10 S18 M40 S290 M2 S13 M3 S13 M2 S16 M7 S21 M3 S35 M2 S6 M1 S9 M1 S6 M4 S26 M1 S13 M3 S24 M2 S25 M1 S45 M1 S18 M2 S19 M1 S59 M2 S56 M2 S10 M2
S43 M2 S10 M8 S11 M3 S54 M5 S11 M19 S9 M7 S27 M16 S51 M2 S19 M9 S186 A2 S12 A1 S3 A2 S66 A1 S69 A8 S101 A6 S12 A39 S210 A47 S15 A17 S6 A3 S24 A15 S70 A6 S36 A28 S26 A24
S118 A4 S14 A5 S81 A1 S14 A3 S23 A2 S28 A4 S30 A3 S47 A1 S93 A2 S106 A44 S54 M2 S17 M18 S14 M5 S14 M29 S9 M19 S31 M3 S47 M2 S59 M1 S61 M4 S23 M3 S8 M5 S17 M1 S5 M2 S8 M2
S6 M29 S79 M5 S20 M1 S16 M1 S16 M4 S24 M2 S23 M2 S26 M2 S40 M2 S8 M25 S14 M31 S9 M3 S15 M6 S15 M3 S119 M8 S46 M6 S19 M6 S24 M2 S10 M1 S45 M2 S11 M2 S12 M1 S8 M1 S8 M2 S14
M1 S7 M2 S10 M2 S7 M1 S8 M2 S43 M3 S13 M2 S19 M3 S42 M7 S44 M3 S21 M2 S47 M2 S24 M14 S104 M6 S75"""
PIC = """0 -|2 -|4 gorg|7 -|11 swarm:0|13 swarm:1|15 swarm:2|17 health:0|19 health:1|21 roles:3|23 roles:4|31 roles:5|35 roles:6|39 -|41 rule:1|43 rule:0|45 shapes:0
49 many|51 swarm:0|53 shapes:0|59 colors|63 shapes:1|69 shapes:2|70 -|77 skin:0|79 skin:1|83 limit:1|85 limit:2|87 -|89 veil|93 -|95 flow:0|101 flow:1|107 tragic|109 myst|111 broken:0
112 desire:0|113 desire:1|121 desire:2|131 wretch|141 desire:3|147 goods|155 gold:0|159 gold:1|165 broken:1|173 shapes:0|175 broken:1|177 -|179 ray:0|184 paradox|189 priests|194 soul:2|195 -
198 sq:0|203 sq:1|205 sq:2|207 sq:3|211 sq:4|219 sq:5|223 sq:6|231 sq:7|235 sq:8|251 sq:9|263 sq:10|275 sq:11|277 stages|281 ray:3|283 stages|285 ray:3|289 sq:12|291 sq:13|293 sq:14|295 sq:15|303 sq:16|311 sq:17
325 opin:0|333 opin:1|335 recall|339 soul:0|347 soul:3|353 fight|355 -|359 ways:0|363 ways:0|365 good|375 use:0|381 use:1|387 lead|399 nature|403 ways:1|405 -|409 teachers:0|415 craft:1|419 craft:2|425 soph:0|426 soph:1
435 seer|437 gents:0|443 them:0|445 them:1|453 arist|455 per|460 anger|461 -|463 gents:1|467 soph:0|468 gorg|471 theog:0|475 theog:1|477 teachers:1|490 -|491 guides|493 good|497 guides|499 road:0|501 road:1|507 road:2|511 daed:0
519 road:2|525 good|527 nature|531 ways:2|543 good|547 guides|549 ways:2|553 seers|561 divine|564 moira"""
# speech: [picture | first Greek words | first words of the Russian | of the Georgian]; the first line names only the picture of the beginning
CUT = {
1: """thess
gorg|τούτου δὲ ὑμῖν|А причина этого|ამის მიზეზი კი თქვენთვის
drought|ἐνθάδε δέ ὦ|А здесь, милый|აქ კი, ძვირფასო
whois|ἐγὼ οὖν καὶ|Вот и я сам|ასე რომ, მეც თვითონ""",
10: """roles:1
roles:2|εἰ δὲ βούλει γυναικὸς|Если хочешь — добродетель женщины|თუ გსურს ქალის
roles:3|καὶ ἄλλη ἐστὶν|И другая есть|სხვაა ბავშვის""",
81: """debate:0
debate:1|εἰ δὲ ὥσπερ|А если бы, как|ხოლო თუ, როგორც მე
limit:0|λέγε γάρ μοι|Скажи же мне|მაშ, მითხარი""",
171: """broken:1
broken:1|τί οὖν δὴ|К чему же я|მაშ, რისთვის ვამბობ
broken:2|δεῖται οὖν σοι|Так что, мне кажется|მაშ, შენ, როგორც""",
178: """magic
ray:0|καὶ δοκεῖς μοι|И мне кажется, если|და მგონია, თუკი
ray:1|καίτοι μυριάκις γε|А ведь тысячи раз|თუმცა კი ათასჯერ
goes|καί μοι δοκεῖς|И, по-моему|და მგონია, რომ კარგად""",
183: """ray:2
ray:2|καὶ νῦν περὶ|Вот и теперь|ახლაც, სათნოებაზე""",
193: """priests
soul:0|φασὶ γὰρ τὴν|Они говорят, что душа|ისინი ამბობენ, რომ
perse|οἷσιν γὰρ ἂν|Ведь от кого|რადგან ვისგანაც
soul:1|ἅτε οὖν ἡ|Так вот, поскольку душа|მაშ, რაკი სული
soul:2|ἅτε γὰρ τῆς|Ведь поскольку вся|რადგან, რაკი ბუნება
lazy|οὔκουν δεῖ πείθεσθαι|Так что не надо|ამიტომ არ უნდა""",
357: """leash
leash|εἰ μή τι|Так вот, если не больше|თუ სხვა არაფერი
hyp:0|λέγω δὲ τὸ|А «исходя|„დაშვებიდან“ კი
hyp:1|εἰ μέν ἐστιν|если эта площадь|თუ ეს ფართობი
ways:0|οὕτω δὴ καὶ|Вот так и мы|ასევე სათნოების""",
413: """teachers:0
anthem|εἰκότως δ’ ἂν|А уделить ему|და საფუძვლიანადაც
craft:0|σὺ οὖν ἡμῖν|Так вот ты, Анит|მაშ, შენ, ანიტოს""",
423: """host
soph:0|ἢ δῆλον δὴ|Или ясно, по|თუ ცხადია, ახლანდელი""",
427: """soph:1
prot|οἶδα γὰρ ἄνδρα|ведь я знаю одного|რადგან ვიცი ერთი
cobbler|καίτοι τέρας λέγεις|А ведь чудо|და მაინც საოცრებას
soph:1|πότερον δὴ οὖν|Так что же нам сказать|მაშ, რა ვთქვათ""",
441: """gents:0
hand|τοῦτο δὲ σκοποῦντες|А рассматривая это|ამის განხილვისას
them:0|ὧδε οὖν σκόπει|Так рассмотри это|მაშ, ასე განიხილე""",
457: """per
wrest|ἵνα δὲ μὴ|А чтобы ты не думал|და რომ არ იფიქრო""",
459: """wrest
wrest|ἀλλὰ γὰρ ἴσως|Но, может быть, Фукидид|მაგრამ, შესაძლოა, თუკიდიდე""",
517: """daed:1
daed:2|πρὸς τί οὖν|К чему же я это|მაშ, რისთვის ვამბობ
daed:3|τοῦτο δ’ ἐστίν|А это, друг|ეს კი, ძვირფასო""",
563: """moira
teir|εἰ δὲ εἴη|А если бы такой|ხოლო თუ იქნებოდა""",
565: """moira
-|νῦν δ’ ἐμοὶ|А теперь мне пора|ახლა კი ჩემთვის"""}

toks, glue, sec = {}, set(), {}
n = lambda x: re.sub(r'[^\w]', '', x)
for p, ss in d['pages']:
    for s in ss:
        a, b = s[2]; i = a; at = f"{p}{'abcde'[s[0] - 1]}"
        for x in s[1].split():
            if not re.search(r'\w', x): continue
            f = W[i - 1][0]
            if n(f) != n(x):                                   # one printed word, two entries (οὐ-δέ)
                assert n(f) + n(W[i][0]) == n(x), (at, x, f)
                toks[i] = f; glue.add(i); sec[i] = at; i += 1; x = x[len(f):]
            toks[i] = x; sec[i] = at; i += 1
        assert i == b + 1, at
T, i = [], 1
for x in TURNS.split(): T.append((x[0], i, i + int(x[1:]) - 1)); i += int(x[1:])
assert i == len(W) + 1, 'TURNS do not give every word of data/meno.json'
def tr(l, names):
    t = ' '.join(d['tr'][l][k] for k in sorted(d['tr'][l], key=lambda k: (int(re.match(r'\d+', k)[0]), k)))
    q = re.split(rf'(?:^|(?<=[^\w,] ))({"|".join(names)}): ', t); r = [('MSPA'[names.index(q[i])], q[i + 1].strip()) for i in range(1, len(q), 2)]
    assert [x[0] for x in r] == [x[0] for x in T], f'{l}: speakers differ from the Greek'
    return [x[1] for x in r]
RU = tr('ru2', ['Менон', 'Сократ', 'Мальчик', 'Анит']); KA = tr('ka', ['მენონი', 'სოკრატე', 'ბიჭი', 'ანიტოსი'])
pic = {int(x.split()[0]): x.split()[1] for x in PIC.replace('\n', '|').split('|')}
st = lambda x: re.sub(r'[^\w’]', '', x)
out, cur = [], '-'
for z, (w, a, b) in enumerate(T):
    cur = pic.get(z, cur); parts = [(a, b, RU[z], KA[z], cur)]
    if z in CUT:
        L = CUT[z].split('\n'); parts, i, cut = [], a, [(a, 0, 0, L[0])]
        for x in L[1:]:
            v, gr, ru, ka = x.split('|'); q = [st(y) for y in gr.split()]
            i = next(j for j in range(i + 1, b) if [st(toks[j + c]) for c in range(len(q))] == q)
            cut.append((i, RU[z].index(ru, cut[-1][1] + 1), KA[z].index(ka, cut[-1][2] + 1), v))
        for c, e in zip(cut, cut[1:] + [(b + 1, None, None, 0)]): parts.append((c[0], e[0] - 1, RU[z][c[1]:e[1]].strip(), KA[z][c[2]:e[2]].strip(), c[3]))
    for j, (x, y, ru, ka, v) in enumerate(parts):
        line = [w, ' '.join(toks[i] + ('+' if i in glue else '') for i in range(x, y + 1)), ru, None, ka]
        if w == 'S' or j or y - x + 1 >= 23 or z == 0 or z in CUT: out.append([*(v.replace('-', '').split(':') + [''])[:2], x, y, [line]])
        else: out[-1][3] = y; out[-1][4].append(line)
new = []
for v, k, x, y, l in out:
    a, b = sec[x], sec[y]; new.append([v, k, a if a == b else f"{a}–{b[-1] if a[:-1] == b[:-1] else b}", l])
words = [f.rstrip('+') for s in new for l in s[3] for f in l[1].split()]; assert words == [toks[i] for i in range(1, len(W) + 1)]
F = R + 'data/vase/meno.json'; txt = '[\n' + ',\n'.join(json.dumps(x, ensure_ascii=False, separators=(',', ':')) for x in new) + '\n]\n'
if '-v' in sys.argv:
    for i, (v, k, r, l) in enumerate(new): print(i, v + (':' + k if k else ''), r, ' / '.join(f"{s}: {g[:26]}…{g[-14:]} «{ru[:22]}…{ru[-14:]}» {ka[:14]}…{ka[-10:]}" for s, g, ru, _, ka in l))
if '--check' in sys.argv:
    if not os.path.exists(F) or open(F, encoding='utf8').read() != txt: print('data/vase/meno.json is out of date: run python3 tools/vase/meno_steps.py'); sys.exit(1)
    print(f'vase steps of the Meno: {len(new)} steps, {len(words)} words, in order and up to date')
else: open(F, 'w', encoding='utf8').write(txt)
