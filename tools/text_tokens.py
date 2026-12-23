#!/usr/bin/env python3
"""The text a reader sees (pages) and the words he taps (W) are stored apart: do they still say the same, section by section?
A correction made in one and forgotten in the other leaves a card under the wrong word. No source and no scan is needed.
usage: text_tokens.py [TEXT …]   (default: every text)   ITEM<TAB>id<TAB>sec:KEY<TAB>description, CHECKED<TAB>sections; exit 1 on a difference
Compared: the letters with accents (grave = acute), in order, without spaces, punctuation and signs (οὔτε is two tokens in W, one word in the text)."""
import difflib, glob, json, os, re, sys, unicodedata as U
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from insert_tokens import strip_signs
ROOT = os.environ.get('ANAGNOSIS_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def key(s):
    s = ''.join(c for c in U.normalize('NFD', s.lower()).replace('\u0300', '\u0301') if (c.isalpha() or U.combining(c)) and U.category(c) != 'Lm').replace('ς', 'σ'); return s
def check(text):
    d = json.load(open(os.path.join(ROOT, 'data', text + '.json'), encoding='utf8')); out = []; n = 0
    for p, ss in d['pages']:
        for s in ss:
            n += 1; W = [w[0] for w in d['W'][s[2][0] - 1:s[2][1]]]; txt = ' '.join(w for w in re.split(r'[\s—–]+', s[1]) if not (re.fullmatch(r'[Α-Ω][α-ω]{0,2}\.', w) and w.rstrip('.') not in W)); txt = re.sub(r'(?<!\S)\[(\w+)\](\w+)', lambda m: m[0] if m[1] + m[2] in W else strip_signs(m[0]), txt); a, b = key(txt), key(''.join(W))      # speaker labels (Σ., Σμ.) are no words; [ἀνα]λεγόμενον: the card is that of λεγόμενον (EDITORIAL.md §12a)
            if a == b: continue
            x = [w for w in txt.split() if key(w)]; ops = [o for o in difflib.SequenceMatcher(None, [key(w) for w in x], [key(w) for w in W], autojunk=False).get_opcodes() if o[0] != 'equal' and key(''.join(x[o[1]:o[2]])) != key(''.join(W[o[3]:o[4]]))]
            for q, o in enumerate(ops): out.append((f'tokens:{text}:{p}.{s[0]}:{q + 1}', f'sec:{p}.{s[0]}', f'the text has «{" ".join(x[o[1]:o[2]])}», the word list «{" ".join(W[o[3]:o[4]])}»'))
    return out, n
if __name__ == '__main__':
    T = sys.argv[1:] or sorted(os.path.basename(f)[:-5] for f in glob.glob(os.path.join(ROOT, 'data', '*.json')) if (lambda d: isinstance(d, dict) and 'W' in d and 'pages' in d)(json.load(open(f, encoding='utf8'))))
    bad = tot = 0
    for t in T:
        items, n = check(t); bad += len(items); tot += n
        for it in items: print('ITEM\t' + '\t'.join(it))
    print(f'CHECKED\t{tot}'); sys.exit(1 if bad else 0)
