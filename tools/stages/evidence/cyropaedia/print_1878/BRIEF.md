# Brief for the readers: the Russian Cyropaedia beside the print
Book: Сочинения Ксенофонта. Вып. 3. Киропедия, translated by G. A. Yanchevetsky, Kiev 1878. Scan (free): archive.org, sochinenijaksenofontavyp3kiropedija69. You are an AI reader; your reading is recorded as an AI's.
Our first transcription (28 Nov 2026) was later altered in over a thousand places without the print. The translator's own words come back. For every numbered place of your sheet you say, from the page image, what the book prints. Work only in /tmp/w3/cyr; no git, no change in the repository, no program that answers for you.

**Pages.** Leaf n18 is printed page 9 (leaf = printed page + 9). Fetch: `curl -sL -o n18.jpg https://archive.org/download/sochinenijaksenofontavyp3kiropedija69/page/n18_w1400.jpg` (about 0.6 MB, clear). If archive.org does not answer: `pdftoppm -r 170 -f 19 -l 19 -gray -jpeg /mnt/user-data/uploads/sochinenijaksenofontavyp3kiropedija69.pdf p` (page of the PDF = leaf + 1; н, п, и are less clear there). Put the images in your own directory /tmp/w3/cyr/img_NN, at most 20 at a time, and delete them when read; delete the directory at the end.
Read **by eye** (Read tool), never by OCR. Enlarge a crop when н / п / и, не / но / по, or a small word is in doubt. The numbers in the margin are the sections; ignore the notes under the line and the note marks.

**The sheet.** `FIRST:` is the first transcription in full, places marked ⟦number: words⟧; ‹n19› shows where the next leaf begins (about). Beside the number: `NOW:` the present wording of the site; `machine reads:` what two OCR programs make of a doubted place (often only noise). `NOW: as FIRST; doubted` = never altered, but the OCR disagrees. Trust neither wording: the print may have a third. Read also the unnumbered words of these sections while you are on the page, above all small words (не, но, по, и, мне) and endings.

**Answer file** /tmp/w3/cyr/answer_NN.txt, fields divided by a TAB, one line for each number:
`number	FIRST|NOW|OTHER	words of the print in modern spelling (only for OTHER)	leaf	remark`
- FIRST = the print has the words of ⟦…⟧, only the spelling or a comma differs. NOW = the print has the present wording, word for word. OTHER = anything else: write **all** the words that must stand in place of ⟦…⟧, also those that were right, with the signs between them, without the sign after the last word. If the print has nothing there, write `-`.
- In doubt after enlarging: give the best reading and begin the remark with `DOUBT`.
- A fault outside the numbers: `+section	old words	words of the print	leaf	remark`, e.g. `+8.7.11	оставляю тебе не менее	не оставляю тебе менее	n301`. The old words are copied from FIRST exactly and stand there only once (take a neighbour with them), and do not reach into a ⟦…⟧. This holds for sections without a numbered place too, if you see one; their text is not on the sheet: /tmp/w3/cyr/src/texts.json, key first.
- Last line: `END	number of numbered places of your sheet`.
Check: `python3 /tmp/w3/cyr/apply.py --partial | grep answer_NN` must show no ERROR for your file.

**Spelling** (EDITORIAL.md, "A historical translation in modern spelling"; tools/extract_solovyov1903.py):
- Only the spelling becomes modern: ѣ→е, і→и, ѳ→ф, no ъ at the end; -аго/-яго→-ого/-его, -ыя/-ія→-ые/-ие; ея→ее, онѣ→они, однѣ→одни; из-/без-/раз-/воз- → ис-/бес-/рас-/вос- before a voiceless letter; together, apart and hyphen by the modern rule (кто либо→кто-либо, еслибы→если бы). Write е, not ё.
- The words, their forms and their order stay as printed: *бывши*, *мыслию*, *сожигали*, *Зевес*, odd names, old government. Never improve a word, never go by the Greek or by what sounds better.
- A clear misprint of the book (no word, or no sentence): write the corrected word and `MISPRINT: as printed` in the remark.
- «по» and «но», «не» and «ни» are often confused; look at the letter, not at the sense, and say so in the remark if the sense is odd.

- Known and handled apart, no `+` line for them: «со» where the print has «съ», «Зевс» for «Зевесъ», «Артабаз» for «Артавазъ», «противо-» for «противу-» (list: systematic.json). Inside a ⟦…⟧ that you answer with OTHER write them as printed. An abbreviation written out (напр. → например) and a comma are no difference: FIRST. Another form of the word is one: войною / войной, приобресть / приобрести, счастие / счастье → OTHER, as printed.

**Do not touch:** the section cuts (a sentence that you would put into the neighbouring section stays), quotation marks « », dashes, commas and paragraphs: they are those of the first transcription. Nobody asks for a remark on them. Do not add the translator's notes or headings.

Final message, under 120 words: sheet, numbers of FIRST / NOW / OTHER, free lines, the DOUBT list, pages not read (if any, say so plainly).
