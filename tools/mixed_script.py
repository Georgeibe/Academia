"""Mixed alphabets inside one word (Greek with Cyrillic or Latin look-alike letters: τoξόται with a Latin o,
ἀνεῖκа with a Cyrillic а, немужественно with Latin letters …).

  python3 tools/mixed_script.py check FILE...      list mixed words (used by tools/test_data.py)
  python3 tools/mixed_script.py fix FILE...        replace the look-alike letters by the word's main alphabet

Allowed on purpose (not errors): scholarly transliteration in Krause's etymologies (j, ϳ, ϝ, v for digamma/yod)
and the betacode digamma 'v' in tools/lsj_index.json."""
import re, sys, json, unicodedata as U

GR = 'Ͱ-Ͽἀ-῿'
CY = 'Ѐ-ӿ'
LA = 'A-Za-z'
WORD = re.compile(r'[^\W\d_][\ẁ-ͯ]*')
NOTATION = set('jJϳvϝ')          # yod / digamma in etymological notation
# look-alikes: Latin and Cyrillic letters -> Greek, and back
TO_GR = {'a': 'α', 'o': 'ο', 'e': 'ε', 'p': 'ρ', 'x': 'χ', 'y': 'υ', 'i': 'ι', 'k': 'κ', 'v': 'ν', 'u': 'υ',
         'A': 'Α', 'B': 'Β', 'E': 'Ε', 'H': 'Η', 'I': 'Ι', 'K': 'Κ', 'M': 'Μ', 'N': 'Ν', 'O': 'Ο', 'P': 'Ρ', 'T': 'Τ', 'X': 'Χ', 'Y': 'Υ', 'Z': 'Ζ',
         'а': 'α', 'о': 'ο', 'е': 'ε', 'р': 'ρ', 'х': 'χ', 'у': 'υ', 'к': 'κ', 'т': 'τ', 'п': 'π', 'н': 'η',
         'А': 'Α', 'В': 'Β', 'Е': 'Ε', 'Н': 'Η', 'К': 'Κ', 'М': 'Μ', 'О': 'Ο', 'Р': 'Ρ', 'Т': 'Τ', 'Х': 'Χ', 'П': 'Π'}
GR_TO_CY = {'α': 'а', 'ο': 'о', 'ε': 'е', 'ρ': 'р', 'χ': 'х', 'υ': 'у', 'κ': 'к', 'τ': 'т', 'π': 'п', 'Α': 'А', 'Β': 'В', 'Ε': 'Е',
            'Η': 'Н', 'Κ': 'К', 'Μ': 'М', 'Ο': 'О', 'Ρ': 'Р', 'Τ': 'Т', 'Χ': 'Х', 'Π': 'П', 'ό': 'о́', 'ά': 'а́', 'έ': 'е́'}
LA_TO_CY = {'a': 'а', 'o': 'о', 'e': 'е', 'p': 'р', 'x': 'х', 'y': 'у', 'c': 'с', 'k': 'к', 'A': 'А', 'B': 'В', 'E': 'Е',
            'H': 'Н', 'K': 'К', 'M': 'М', 'O': 'О', 'P': 'Р', 'T': 'Т', 'X': 'Х', 'C': 'С'}
GR_TO_LA = {'ο': 'o', 'α': 'a', 'ε': 'e', 'ι': 'i', 'κ': 'k', 'ν': 'v', 'Ε': 'E', 'Ο': 'O', 'Ι': 'I', 'Α': 'A', 'Κ': 'K', 'Τ': 'T'}


def script(c):
    if re.match(f'[{GR}]', c): return 'g'
    if re.match(f'[{CY}]', c): return 'c'
    if re.match(f'[{LA}]', c): return 'l'
    return ''


def mixed(w, notation=False):
    s = {script(c) for c in w} - {''}
    if 'g' not in s or len(s) < 2: return False
    if notation:
        s = {script(c) for c in w if c not in NOTATION} - {''}
        if 'g' not in s or len(s) < 2: return False
    return True


# words where the letter counts do not decide (checked by hand in context)
OVERRIDE = {'aο': 'ао', 'кο': 'ко'}   # Weisman «ао.» (aorist), Krause «ко 2 лицу»


def fix_word(w):
    """map every letter to the word's main alphabet (the one with most unambiguous letters)"""
    if w in OVERRIDE: return OVERRIDE[w]
    base = U.normalize('NFD', w)
    count = {'g': 0, 'c': 0, 'l': 0}
    for c in base:
        sc = script(c)
        if sc == 'g' and c not in GR_TO_CY and c not in GR_TO_LA: count['g'] += 2
        elif sc == 'c' and c not in TO_GR: count['c'] += 2
        elif sc == 'l' and c not in TO_GR: count['l'] += 2
        elif sc: count[sc] += 1
    main = max(count, key=count.get)
    out = []
    for c in U.normalize('NFC', w):
        sc = script(c)
        if sc == main or not sc: out.append(c)
        elif main == 'g': out.append(TO_GR.get(c, c))
        elif main == 'c': out.append(GR_TO_CY.get(c) or LA_TO_CY.get(c, c))
        else: out.append(GR_TO_LA.get(c, c))
    return U.normalize('NFC', ''.join(out))


def strings(o):
    if isinstance(o, str): yield o
    elif isinstance(o, dict):
        for k, v in o.items(): yield k; yield from strings(v)
    elif isinstance(o, list):
        for v in o: yield from strings(v)


def check_text(s, notation=False):
    return sorted({w for w in WORD.findall(s) if mixed(w, notation)})


def check_file(path):
    notation = 'krause' in path or 'lsj_index' in path
    if path.endswith('.json'):
        d = json.load(open(path, encoding='utf-8'))
        found = set()
        for s in strings(d): found.update(check_text(s, notation))
        return sorted(found)
    return check_text(open(path, encoding='utf-8').read(), notation)


def fix_file(path):
    notation = 'krause' in path or 'lsj_index' in path
    sub = lambda s: WORD.sub(lambda m: fix_word(m.group(0)) if mixed(m.group(0), notation) else m.group(0), s)
    def walk(o):
        if isinstance(o, str): return sub(o)
        if isinstance(o, list): return [walk(v) for v in o]
        if isinstance(o, dict): return {sub(k): walk(v) for k, v in o.items()}
        return o
    raw = open(path, encoding='utf-8').read()
    d = json.loads(raw)
    new = walk(d)
    if new != d:
        indent = 0 if raw.startswith('{\n') else None
        open(path, 'w', encoding='utf-8').write(json.dumps(new, ensure_ascii=False, indent=indent, separators=None if indent is not None else (',', ':')) + ('\n' if raw.endswith('\n') else ''))
    return check_file(path)


if __name__ == '__main__':
    cmd, files = sys.argv[1], sys.argv[2:]
    for f in files:
        before = check_file(f)
        if cmd == 'fix' and before:
            after = fix_file(f)
            print(f, len(before), '->', len(after), after[:10])
        elif before: print(f, before)
