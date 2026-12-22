#!/usr/bin/env python3
"""Translations of Plato's dialogues split by Stephanus section (2a, 2b …).

  perseus  FILE.xml   H. N. Fowler's English (Perseus canonical-greekLit, tlg0059.tlgNNN.perseus-eng2.xml, CC BY-SA)
  karpov   FILE.html  V. N. Karpov's Russian (1863, public domain): ru.wikisource.org, page rendered with action=render;
                      the Stephanus marks are the anchors <span id="2a">; footnotes and page numbers are left out
  lines    FILE.html  a Wikisource page whose lines start with the Stephanus page or letter
                      ("43 Сократ. …", "b Сократ. …"). NOT for the Crito any more: that page is a later
                      revision, not Solovyov's text; see tools/extract_solovyov1903.py
usage: extract_plato_tr.py MODE FILE OUT.json
Where the source has no mark for a section (Karpov: Charm. 153d, 155c; La. 186c, 194b, 195c; Prt. 312d, 319e, 337b, 349b, 357b, 361b; Men. 82b; Grg. 447a, 447d, 476e, 483e, 499d, 505c, 523b, 526e; Smp. 173d, 173e, 189b, 206e, 207d, 208d, 222c; Phd. 86d, 86e, 105c, 117d; Hp. Mai. 298c; Alc. 122e; Lamb: Ion 539d, Prt. 332c, Smp. 181b), the section
was split off by hand in the JSON at the nearest sentence boundary matching the Greek.
"""
import re, json, html, sys

mode, src, out = sys.argv[1:4]
if out.endswith('rus_crito.json'): sys.exit('the Russian Crito comes from the print of 1903: tools/extract_solovyov1903.py')
FIX = {'12d': '102d'} if 'Федон' in src else {'366e': '526e'} if 'Горгиас' in src else \
      {f'330{x}': f'230{x}' for x in 'bcde'} if 'Федр' in src else {}   # Wikisource typos in anchors (Phaedo 102d, Gorgias 526e, Phaedrus 230b-e)
s = open(src, encoding='utf8').read()
sec = {}


def clean(t):
    t = re.sub(r'\s+', ' ', t).strip()
    return re.sub(r'(\S)\s+([,.;:!?])', r'\1\2', t)


if mode == 'perseus':
    body = s[s.find('<body'):]
    body = re.sub(r'<note.*?</note>', '', body, flags=re.S)
    body = re.sub(r'<bibl[^>]*>(.*?)</bibl>', lambda m: ' [' + re.sub(r'<[^>]+>', '', m.group(1)).strip() + '] ', body, flags=re.S)   # source of a quotation: editorial, bracketed
    body = re.sub(r'<milestone(?=[^>]*unit="section")[^>]*\bn="(\d+[a-e])"[^>]*/>', r'@@SEC \1@@', body)
    body = re.sub(r'<milestone[^>]*unit="para"[^>]*/>', '@@P@@', body)
    body = re.sub(r'<said[^>]*who="#?([^"]+)"[^>]*>', r' @@SP \1@@ ', body)
    body = html.unescape(re.sub(r'<[^>]+>', ' ', body))
    parts = re.split(r'@@SEC (\d+[a-e])@@', body)
    keys = parts[1::2]
    for j, k in enumerate(keys):   # a section mark printed twice where the one before is missing (Hippias Major: 302e, 302e = 302d, 302e)
        if k in keys[j + 1:] and k[-1] != 'a':
            prev = k[:-1] + chr(ord(k[-1]) - 1)
            if prev not in keys:
                keys[j] = prev
    for i in range(1, len(parts), 2):
        t = re.sub(r'@@SP [^@]*@@', ' ', parts[i + 1]).replace('@@P@@', ' ')
        sec[keys[i // 2]] = clean(t)
elif mode == 'karpov':
    t = s[s.find('prp-pages-output'):]
    t = re.sub(r'<sup[^>]*class="reference".*?</sup>', '', t, flags=re.S)                     # footnote marks
    t = re.sub(r'<span class="errortiptext">.*?</span>', '', t, flags=re.S)                        # note of Wikisource "Исправлена опечатка: …" (it ran into 8 sections of the Theaetetus and the Sophist)
    t = re.sub(r'<span[^>]*pagenumber.*?</span>', '', t, flags=re.S)                              # [355]
    t = re.sub(r'<span id="(\d+[a-e])">', r'@@SEC \1@@', t)
    t = re.sub(r'<span style="float:right[^>]*>[^<]*</span>', '', t)                              # margin "2." "B."
    t = re.sub(r'<ol class="references">.*', '', t, flags=re.S)                                   # the notes themselves
    t = re.sub(r'<style[^>]*>.*?</style>', '', t, flags=re.S)                                    # inline CSS of verse blocks
    t = re.sub(r'<span style="visibility:hidden">.*?</span>', '', t, flags=re.S)                # invisible indent of half-lines
    t = t.replace('\u200e', ' ')                                                                # left-to-right marks after verse
    t = re.sub(r'</p>', ' ¶ ', t)
    t = html.unescape(re.sub(r'<[^>]+>', ' ', t))
    t = re.split(r'Примечания', t)[0]
    parts = re.split(r'@@SEC (\d+[a-e])@@', t)
    # the first speech starts before the first margin mark: Ἐuthyphro "Что за новость, Сократ! ты прекратил свои | 2."
    # everything after the list of persons (and the rule under it) belongs to the first section, speaker or not
    # (Laches "Лиз. Вы, Никиас…", Charmides "Возвратившись накануне…", Gorgias "Калл. Так-то…")
    head = parts[0].split('ЛИЦА РАЗГОВАРИВАЮЩИЕ')[-1]
    if 'hr-custom' in head:
        lead = head.split('}', 1)[1] if '}' in head.split('hr-custom', 1)[1] else ''
        lead = lead.split('}')[-1] if '}' in lead else lead
    else:
        head = re.split(r'(?=(?:Эвт|Эхекр|Сокр|Крит)\. )', head, maxsplit=1)
        lead = head[1] if len(head) > 1 else ''
    for i in range(1, len(parts), 2):
        k = parts[i]
        k = FIX.get(k, k)
        if i > 1 and int(k[:-1]) > int(parts[i - 2][:-1]) + 1 or k in [FIX.get(x, x) for x in parts[i + 2::2]]:   # Plt. 275e is marked 276e: its text had been joined to the real 276e
            print(f'WARNING: mark {k} after {parts[i - 2] if i > 1 else "-"} is repeated later or leaps: check it on the page', file=sys.stderr)
        if k in sec and i > 1:   # a repeated anchor is a typo for the next letter (Grg. 499d "499a", Prt. 312d "312a", Phd. 89e, Alc. 118b)
            pk = FIX.get(parts[i - 2], parts[i - 2]); k = pk[:-1] + 'abcde'['abcde'.index(pk[-1]) + 1]
        sec[k] = clean((sec.get(k, '') + ' ' + (lead if i == 1 else '') + ' ' + parts[i + 1]).replace('¶', ' '))
elif mode == 'lines':
    t = html.unescape(re.sub(r'<[^>]+>', '\n', s[s.find('Сократ, Критон'):]))
    t = re.sub(r'\[\s*\d+\s*\]', '', t)                 # note marks
    t = re.split(r'\n\s*Примечания|Перевод М\. С\. Соловьева\. В кн', t)[0]
    t = re.sub(r'(^|\n)\s*([b-e])(?=[А-Я])', r'\1\2 ', t)    # "eСократ." → "e Сократ."
    t = re.sub(r'([.!?»])\s*([b-e])(?=[А-Я])', r'\1\n\2 ', t)
    page, cur = None, None
    for ln in t.split('\n'):
        ln = ln.strip()
        if not ln: continue
        m = re.match(r'^(\d{2,3})(?: (\S.*))?$', ln) or re.match(r'^([b-e])(?: (\S.*))?$', ln)
        if m:
            if m.group(1).isdigit(): page = m.group(1); cur = page + 'a'
            elif page: cur = page + m.group(1)
            ln = m.group(2) or ''
        if cur and ln: sec[cur] = clean(sec.get(cur, '') + ' ' + ln)
else:
    sys.exit('mode: perseus | karpov | lines')
for k in sec: sec[k] = re.sub(r'\s*Перевод М\. С\. Соловьева\..*$', '', sec[k])
json.dump(sec, open(out, 'w', encoding='utf8'), ensure_ascii=False, indent=0)
print(len(sec), 'sections', list(sec)[:3], list(sec)[-2:])
