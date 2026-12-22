#!/usr/bin/env python3
"""M. S. Solovyov's Crito of 1903 → tools/rus_crito.json (and with --data also data/crito.json).
Source: tools/solovyov1903_crito.txt, typed from the page images in the old orthography. Here only the spelling is made modern, by the rules below; words, their order and the
punctuation stay. Every word that a rule of the list WORDS or MISPRINTS touches is printed with --report.
usage: extract_solovyov1903.py [--data] [--report]"""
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
def endings(w):          # one word in the OLD spelling
    l = w.lower()
    if letters(l) in KEEP: return w
    if l.endswith('агося'): return w[:-5] + ('егося' if l[-6] in 'жшчщ' else 'огося')
    if l.endswith('аго'): return w[:-3] + ('его' if l[-4] in 'жшчщ' and l not in ('чужаго',) else 'ого')
    if l.endswith('яго'): return w[:-3] + 'его'
    if l.endswith('ыя'): return w[:-1] + 'е'
    if l.endswith('ія') and l in PLURAL_IYA: return w[:-1] + 'е'
    return w
PLURAL_IYA = {'хорошія', 'человѣческія', 'всякія', 'другія', 'какія', 'великія', 'такія', 'прочія', 'прежнія', 'иноземныя', 'послѣднія', 'никакія', 'сущія'}
def modern(s, log=None):
    for a, b in MISPRINTS:
        if a in s and log is not None: log.append(f'misprint: {a} → {b}')
        s = s.replace(a, b)
    s = re.sub(r'(?<=[?!])\s*<[\d*]+>\s*\.', '', s)       # «умереть? <1>.»: the stop belongs to the note mark
    s = re.sub(r'\{.*?\}|\s*<[\d*]+>|\*', '', s)
    s = re.sub(r"\w+", lambda m: endings(m[0]), s); s = letters(s)
    for a, b in WORDS:
        for m in re.finditer(a, s):
            if log is not None: log.append(f'spelling: {s[max(0, m.start() - 15):m.end() + 12]!r} → {re.sub(a, b, m[0])}')
        s = re.sub(a, b, s)
    s = s.replace('„', '«').replace('“', '»'); s = re.sub(r'\s*—\s*', ' — ', s); s = re.sub(r'([«(]) — ', r'\1— ', s)
    return re.sub(r'\s+([,.;:?!»])', r'\1', re.sub(r'\s+', ' ', s)).strip()
def sections(log=None):
    t = open(os.path.join(R, 'tools', 'solovyov1903_crito.txt'), encoding='utf8').read(); t = re.sub(r'^#.*\n', '', t, flags=re.M); t = re.sub(r'\nFN[^\n]*', '', t); t = re.sub(r'-\n+=== \d+ ===\n', '', t); t = re.sub(r'\n?=== \d+ ===\n(?=(?:‖[\d.]+‖ )?(?:\[\[\w+\]\] )?(?:[IVX]+\. )?(?:Сокр|Кр)\. )', '\n', t); t = re.sub(r'\n?=== \d+ ===\n', ' ', t)
    t = re.sub(r'^\s*КРИТОНЪ\.\s*', '', t); t = re.sub(r'\[\[.*?\]\]\s*', '', t); t = re.sub(r'(^|\n)\s*((?:‖[\d.]+‖ )?)[IVX]+\. ', r'\1\2', t); t = re.sub(r'(‖[\d.]+‖ )[IVX]+\. ', r'\1', t)
    t = re.sub(r'((?:^|\n)\s*(?:‖[\d.]+‖ )?)Сокр\. ', r'\1Сократъ. ', t); t = re.sub(r'((?:^|\n)\s*(?:‖[\d.]+‖ )?)Кр\. ', r'\1Критонъ. ', t)
    p = re.split(r'‖([\d.]+)‖', t); assert not p[0].strip(), p[0][:80]
    return {k[:2] + 'abcde'[int(k[3]) - 1]: modern(v, log) for k, v in zip(p[1::2], p[2::2])}
if __name__ == '__main__':
    log = []; S = sections(log); f = os.path.join(R, 'tools', 'rus_crito.json'); assert len(S) == 59, len(S)
    left = sorted({w for v in S.values() for w in re.findall(r'\w*[ѣіѳѵъ]\w*', v) if not re.search(r'[бвдзснтр]ъ[еёюя]', w)}); assert not left, left
    json.dump(S, open(f, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    if '--data' in sys.argv: p = os.path.join(R, 'data', 'crito.json'); raw = open(p, encoding='utf8').read(); d = json.loads(raw); assert list(d['tr']['ru']) == list(S); d['tr']['ru'] = S; open(p, 'w', encoding='utf8').write(json.dumps(d, ensure_ascii=False, separators=(',', ':')) + ('\n' if raw.endswith('\n') else ''))
    if '--report' in sys.argv: print('\n'.join(log))
    print(len(S), 'sections,', sum(len(v.split()) for v in S.values()), 'words')
