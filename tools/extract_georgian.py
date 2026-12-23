"""Extract Levan Berdzenishvili's Georgian translation of the Apology by Stephanus section.

Used with the translator's permission (26 Nov 2026).
Usage: python3 extract_georgian.py SOURCE.pdf OUT.json
"""
import json, re, sys
import pdfplumber

src, out = sys.argv[1], sys.argv[2]
text = '\n'.join((p.extract_text() or '') for p in pdfplumber.open(src).pages)
end = 'გარდა ღმრთისა.'
text = text[:text.index(end) + len(end)]
text = text[text.index('[17a]'):]

DROP = {'პირველი ნაწილი', 'სოკრატეს დაცვა', 'მეორე ნაწილი', 'მესამე ნაწილი',
        'სასამართლომ სოკრატეს სიკვდილი მიუსაჯა.'}
lines = []
for l in text.split('\n'):
    s = l.strip()
    if re.fullmatch(r'\d+', s) or s in DROP or re.match(r'(გამამტყუნებელი|სასიკვდილო) განაჩენის შემდეგ', s):
        continue
    lines.append(s)
text = ''
for s in lines:
    if text.endswith('-') and not text.endswith(' -'):
        text += s
    else:
        text += (' ' if text else '') + s

# footnote numbers glued to words or punctuation
text = re.sub(r'(?<=[ა-ჿ.,;:!?»“”—)])\d+', '', text)
text = re.sub(r'\s+', ' ', text)

parts = re.split(r'\s*\[(\d+[a-e])\]\s*', text)
keys, chunks = parts[1::2], parts[2::2]

# every section begins where the translator himself set his mark [21b], also inside a sentence (until December 23, 2026 the import drew 87 cuts to the
# nearest stop, some of them by a whole sentence). Only a dash that opens the next speech goes over the border with it
for i in range(1, len(chunks)):
    if chunks[i - 1].endswith('—'): chunks[i - 1], chunks[i] = chunks[i - 1][:-1].strip(), '— ' + chunks[i]

res = {k: c.strip() for k, c in zip(keys, chunks)}
json.dump(res, open(out, 'w', encoding='utf8'), ensure_ascii=False, indent=0)
print(len(res), 'sections')
