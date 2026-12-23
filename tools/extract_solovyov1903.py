#!/usr/bin/env python3
"""M. S. Solovyov's Crito and Apology of 1903 → tools/rus_crito.json, tools/rus_solovyov_apology.json (and with --data also data/crito.json, data/apology.json).
Source: tools/solovyov1903_crito.txt, tools/solovyov1903_apology.txt, typed from the page images in the old orthography. Here only the spelling is made modern, by the rules below; words, their order and the
punctuation stay. Every word that a rule of the list WORDS or MISPRINTS touches is printed with --report.
usage: extract_solovyov1903.py [crito|apology] [--data] [--report]        without a name: both"""
import json, os, re, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# misprints of the book itself: only where the printed form is no word or no sentence. Odd commas of the print are left (44c «что, я», 47c «того, самаго», 51a «наше, порожденіе»)
MISPRINTS = [('говорятъ людя{sic}', 'говорятъ люди'), ('наооборотъ{sic}', 'наоборотъ'), ('людятъ{sic}', 'людямъ'), ('заводить дѣтей. или', 'заводить дѣтей, или'), ('силу. <7>.', 'силу <7>.'), ('у—тѣхъ, у которыхъ', '—у тѣхъ, у которыхъ'),
             ('Какъ же это такъ,—могутъ', '„Какъ же это такъ,—могутъ'), ('его, нежели насъ.', 'его, нежели насъ“.')]      # the other quotation mark of the pair is printed, this one is missing
# spelling that is not covered by a letter rule: together / apart, hyphens, prefixes in з before a voiceless letter, forms of the pronoun
WORDS = [(r'\bСталобыть', 'Стало быть'), (r'\bеслибы\b', 'если бы'), (r'\bЕслибы\b', 'Если бы'), (r'\bесли-бы\b', 'если бы'), (r'\bоднакоже\b', 'однако же'), (r'\bкакая то\b', 'какая-то'), (r'\bчто нибудь\b', 'что-нибудь'), (r'\bчто-ли\b', 'что ли'),
         (r'\bпо твоему\b', 'по-твоему'), (r'\bпо человечески\b', 'по-человечески'), (r'\bпо истине\b', 'поистине'), (r'\bПритти', 'Прийти'), (r'\bпритти', 'прийти'), (r'\bитти\b', 'идти'), (r'\b([Рр])аз(?=[счткпхфшщц])', r'\1ас'), (r'\b([Бб])ез(?=[счткпхфшщц])', r'\1ес'),
         (r'\b([Ии])з(?=[счткпхфшщц])', r'\1с'), (r'\b([Вв])оз(?=[счткпхфшщц])', r'\1ос'), (r'\bнеспособен\b', 'не способен'), (r'\bея\b', 'ее'), (r'\bоне\b', 'они'), (r'\bоднех\b', 'одних'), (r'\bодне\b', 'одни'), (r'\bнетолько\b', 'не только'), (r'\b([Вв])течение\b', r'\1 течение'), (r'\b([Рр])ассчет', r'\1асчет'), (r'\bКак ни как\b', 'Как-никак'),
         (r'\bни в каком случае неправильно\b', 'ни в каком случае не правильно')]      # 49d: не after «ни в каком случае» is the negation of the clause and is written apart (Greek οὐδέποτε ὀρθῶς ἔχοντος); the print joins it
# -аго / -яго of adjectives, participles, pronouns; -ыя / -ія of the plural: by rule, with the words that only look so
KEEP = {'благо', 'много', 'немного', 'блага'}
def letters(s):
    s = re.sub(r'ъ(?!\w)', '', s)
    for a, b in ('ѣе', 'іи', 'ѳф', 'ѵи', 'ѢЕ', 'ІИ', 'ѲФ'): s = s.replace(a, b)
    s = re.sub('чт[óò]', 'что\u0301', s)          # the stress mark of the print tells the pronoun from the conjunction (48a, 53a)
    s = re.sub('(?<!чт)о\u0301', 'о', s); return s.replace('ó', 'о').replace('ò', 'о').replace('о̀', 'о')
BOLSHAGO = 'большаго'      # comparative (29d–30a «нѣтъ у васъ большаго блага, чѣмъ»: большего)
def endings(w):          # one word in the OLD spelling
    l = w.lower()
    if letters(l) in KEEP: return w
    if l == BOLSHAGO: return w[:-3] + 'его'
    if l.endswith('агося'): return w[:-5] + ('егося' if l[-6] in 'жшчщ' else 'огося')
    if l.endswith('аго'): return w[:-3] + ('его' if l[-4] in 'жшчщ' and l not in ('чужаго',) else 'ого')
    if l.endswith('яго'): return w[:-3] + 'его'
    if l.endswith('ыя'): return w[:-1] + 'е'
    if l.endswith('ія') and l in PLURAL_IYA: return w[:-1] + 'е'
    return w
PLURAL_IYA = {'хорошія', 'человѣческія', 'всякія', 'другія', 'какія', 'великія', 'такія', 'прочія', 'прежнія', 'иноземныя', 'послѣднія', 'никакія', 'сущія', 'вѣскія', 'демоническія', 'людскія'}
# --- the Apology: the same rules; what the Crito did not have. A place that depends on the sentence is named with its words.
MISPRINTS_A = [('неудивляйтесь{sic}', 'не удивляйтесь'), ('по тому{sic}, что', 'потому, что'), ('говоришь.{sic}', 'говоришь?'), ('своэй{sic}', 'своей'), ('голосовъ ^24){sic}', 'голосовъ.'), ('ни о томъ{sic} чтобы', 'ни о томъ, чтобы'),
               ('не однаго{sic}', 'не одного'), ('какаго-нибудь{sic}', 'какого-нибудь')]
WORDS_A = [(r'\bбы вы не много подождали\b', 'бы вы немного подождали'), (r'\bна подобие\b', 'наподобие'), (r'\bпо-твоему (?=рассуждению)', 'по твоему '), (r'\bбыло бы также нелепо, как', 'было бы так же нелепо, как'), (r'\bс молоду\b', 'смолоду'), (r'\bв роде\b', 'вроде'), (r'\bв конец\b', 'вконец'), (r'\bза одно\b', 'заодно'),
           (r'\b([Нн])е (мало|легко|хорошо|законно|возможно)\b(?! ли)', r'\1е\2'), (r'\bили несогласны\b', 'или не согласны'), (r'\b(\w+) (нибудь|либо)\b', r'\1-\2'), (r'\b(\w+)-(бы|ли|же)\b', r'\1 \2'), (r'\bчто бы (?=я не желал|мы правильно|узнать|вы казались|вы были сча|жить)', 'чтобы '), (r'\b(вам(?= то я должен)|какою|какой|очень|деле|этот) то\b(?! же)', r'\1-то'),
           (r'\bМелита по моему\b', 'Мелита, по-моему,'), (r'\bговорить по своему\b', 'говорить по-своему'), (r'слушать, за то это\b', 'слушать, зато это'), (r'\bв тоже время\b', 'в то же время'), (r'\b([Вв])с([её])таки\b', r'\1с\2-таки'),
           (r'\bпотомучто\b', 'потому что'), (r'\b([Пп])овидимому\b', r'\1о-видимому'), (r'\bИ так,', 'Итак,'), (r'\bвтечении\b', 'в течение'), (r'\bв последствии\b', 'впоследствии'), (r'\bраспрашивать\b', 'расспрашивать'), (r'\bни мало не\b', 'нимало не'), (r'\bтебе, а так же вот\b', 'тебе, а также вот'), (r'делах; то же вот и\b', 'делах; тоже вот и')]
def modern(s, log=None, MISPRINTS=MISPRINTS, WORDS=WORDS):
    for a, b in MISPRINTS:
        if a in s and log is not None: log.append(f'misprint: {a} → {b}')
        s = s.replace(a, b)
    s = re.sub(r'(?<=[?!])\s*(?:<[\d*]+>|\^\d+\))\s*\.', '', s)       # «умереть? <1>.»: the stop belongs to the note mark
    s = re.sub(r'\{.*?\}|\s*<[\d*]+>|\s*\^\d+\)|\*', '', s)
    s = re.sub(r"\w+", lambda m: endings(m[0]), s); s = letters(s)
    for a, b in WORDS:
        for m in re.finditer(a, s):
            if log is not None: log.append(f'spelling: {s[max(0, m.start() - 15):m.end() + 12]!r} → {re.sub(a, b, m[0])}')
        s = re.sub(a, b, s)
    s = s.replace('„', '«').replace('“', '»'); s = re.sub(r'\s*—\s*', ' — ', s); s = re.sub(r'([«(]) — ', r'\1— ', s)
    return re.sub(r'\s+([,.;:?!»])', r'\1', re.sub(r'\s+', ' ', s)).strip()
def source(name): t = open(os.path.join(R, 'tools', f'solovyov1903_{name}.txt'), encoding='utf8').read(); return re.sub(r'\nFN[^\n]*', '', re.sub(r'^#.*\n', '', t, flags=re.M))
def pages(t, new):          # pages joined: a word divided between two pages, then a new paragraph (NEW: how it begins), then a paragraph that runs on
    t = re.sub(r'-\n+=== \d+ ===\n(?=(?:нибудь|либо|таки)\b)', '-', t); t = re.sub(r'-\n+=== \d+ ===\n', '', t); t = re.sub(r'\n?=== \d+ ===\n(?=(?:‖[\d.]+‖ )?(?:\[\[[^\]]+\]\] )?(?:' + new + '))', '\n', t); return re.sub(r'\n?=== \d+ ===\n', ' ', t)
def cut(t, log, **kw):
    p = re.split(r'‖([\d.]+)‖', t); assert not p[0].strip(), p[0][:80]
    return {re.sub(r'\.(\d)$', lambda m: 'abcde'[int(m[1]) - 1], k): modern(v, log, **kw) for k, v in zip(p[1::2], p[2::2])}
def crito(log=None):
    t = pages(source('crito'), r'(?:[IVX]+\. )?(?:Сокр|Кр)\. ')
    t = re.sub(r'^\s*КРИТОНЪ\.\s*', '', t); t = re.sub(r'\[\[.*?\]\]\s*', '', t); t = re.sub(r'(^|\n)\s*((?:‖[\d.]+‖ )?)[IVX]+\. ', r'\1\2', t); t = re.sub(r'(‖[\d.]+‖ )[IVX]+\. ', r'\1', t)
    t = re.sub(r'((?:^|\n)\s*(?:‖[\d.]+‖ )?)Сокр\. ', r'\1Сократъ. ', t); t = re.sub(r'((?:^|\n)\s*(?:‖[\d.]+‖ )?)Кр\. ', r'\1Критонъ. ', t)
    return cut(t, log)
def apology(log=None):      # the three headings of the parts («Послѣ …») are the translator's own and no part of the text; the notes stay in the source file
    t = pages(re.sub(r'(?<=XXV)\s*\{sic\}', '', source('apology')), r'[IVX]+\. |— |Послѣ \w+ приговора')
    t = re.sub(r'(?m)^[ ]*(?:АПОЛОГІЯ СОКРАТА|Послѣ (?:обвинительныхъ рѣчей|обвинительнаго приговора|смертнаго приговора)(?: \^\d+\))?)\.\s*\n', '', t); t = re.sub(r'\[\[.*?\]\]\s*', '', t)
    t = re.sub(r'((?:^|\n)\s*(?:‖[\d.]+‖ )?)[IVX]+\. (?:(?=‖))?', r'\1', t); t = re.sub(r'((?:‖[\d.]+‖|[.?!“]|\{sic\}) )[IVX]+\. (?=[„А-Я—])', r'\1', t)
    return cut(t, log, MISPRINTS=MISPRINTS_A, WORDS=WORDS + WORDS_A)
OUT = {'crito': (crito, 59, 'rus_crito.json'), 'apology': (apology, 125, 'rus_solovyov_apology.json')}
def sections(log=None): return crito(log)
if __name__ == '__main__':
    for name in [x for x in sys.argv[1:] if x in OUT] or list(OUT):
        fn, n, out = OUT[name]; log = []; S = fn(log); assert len(S) == n, len(S)
        left = sorted({w for v in S.values() for w in re.findall(r'\w*[ѣіѳѵъ]\w*', v) if not re.search(r'[бвдзснтр]ъ[еёюя]', w)}); assert not left, left
        assert not [v for v in S.values() if re.search(r'[\[\]{}^=*‖]|\bFN', v)]
        json.dump(S, open(os.path.join(R, 'tools', out), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
        if '--data' in sys.argv: p = os.path.join(R, 'data', name + '.json'); raw = open(p, encoding='utf8').read(); d = json.loads(raw); assert list(d['tr']['ru']) == list(S); d['tr']['ru'] = S; open(p, 'w', encoding='utf8').write(json.dumps(d, ensure_ascii=False, separators=(',', ':')) + ('\n' if raw.endswith('\n') else ''))
        if '--report' in sys.argv: print('\n'.join(log))
        print(name, len(S), 'sections,', sum(len(v.split()) for v in S.values()), 'words')
