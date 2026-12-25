# Noun forms: where found, and how sure (branch `nominal-evidence-nouns`, second stage, 25 December 2026)

Follows `noun_evidence_2026-12-25.md`; its figures stay as the record of commit 2400b717, whose one mark "found" is now divided. Decision of the owner of 25 December 2026 on study books; four findings of the external audit. All reading by AI. No form was added, removed or changed.

## 1. The findings
1. **Gender not told.** Reproduced: `marks()` took a source without gender ("common" on the cards, "-" in GLAUx) as proof of both genders: 10 forms, παῖς (παῖ, παίδων, παισί, παῖδας, παῖδες) and βοῦς (βοός, βοΐ, βοῦν …) among them. Now a third mark of its own; the page says «м./ж.?».
2. **Dictionary by cell.** Reproduced as a fault of the program: `given()` knew lemma and cell, not the form. None of the 11 entries stands in a cell with two forms, so no mark was wrong. Now the form must agree, and a form given by a dictionary beside one that is found keeps its own mark.
3. **Capitals.** A small letter in the text never proved a name. The other way round it was too wide: 3 forms of GLAUx were names or personifications taken for common nouns (Ἱππεύς of Samos, Hell. 1.6.29; Αἰθήρ, a hound, Cyn. 7.5; Αἰδώς, Laws 943e), and 39 cards have a capital inside a sentence (Νύμφαις, Θεῶν Ὄχημα). Now a capital is that of a common noun only at the beginning of a sentence, a speech or a quotation, on a card (five openings after a comma or an article, `noun_capitals.tsv`).
4. **Homonyms.** The finding is right. The program parted homonyms only by an index of the site (Κόρινθος²) and gender; 53 forms of 44 homonyms of LSJ had been accepted from GLAUx without a reading for the meaning (37 of them annotated by hand, which vouches for the case, not for the meaning). Now such a form counts only after reading: 222 lemmas in `noun_homonyms.tsv`.

## 2. New reading
Only homonyms not read before: 110 forms (the 53, and those that a study book had covered until now), two readers, with 9 claims that the program held to be wrong. Confirmed 106 (3 of them namesakes: Κρέων, Ἐρινεός), refused 4: κόροι Laws 794c (boys), σκάφη Dem. 59.95 (ships), βασιλειῶν Dem. 11.14 (kingships), κλήσεις Hell. 1.7.13 (accusative, no vocative). Of the 9 false claims 7 were refused; for Ἄργος (Thuc. 5.36.1) and πόσει (Rep. 350a) the readers were right and the tag of GLAUx wrong. The 929 forms of the first stage were not read again; their confirmations are now recorded with their places (`noun_evidence_read.tsv`).

## 3. Study books
1,394 forms had no other evidence. Nothing was deleted. Yanzina's phrases, compared with editions, are ancient texts except the seven with ⚠. A search of the other books in all texts at hand (five words in a row and the form the same) found 87 words in identified places: 57 in Aesop's fables (Cherny), 16 in Athenaeus, 6 in Herodotus, 5 in Zenobius, 3 elsewhere (`noun_quotations.tsv`). An 88th, ὦ γῆ καὶ θεοί in a story of Rouse, is a stock phrase and was struck out. The rest is marked as study book only.

## 4. The count now (forms; 4,667 nouns)
| state | singular and plural | dual |
|---|---|---|
| ancient text, parse checked | 11,918 | 80 |
| ancient text, automatic parse | 3,117 | 53 |
| study book only | 1,255 | 15 |
| dictionary only | 11 | 0 |
| model | 24,321 | 12,183 |

The checked ones: 9,925 by a card of an ancient work of the site, 991 by a sentence of GLAUx annotated by hand, 1,082 by an AI's reading of the sentence. 358 cells have forms or genders of different state. The marks of 2,484 nouns differ from 2400b717.

## 5. Review
An independent reviewer (AI, not the author of the change) read the program and the data and found ten faults; all are mended. The chief ones:
- the page showed βοός as of a study book only, though two ancient cards have it without a gender; now the best evidence decides the colour and every gender keeps its own sign;
- γονῆς had been refused after three places of seven; Cra. 411d and Laws 967d are the noun, so the refusal is taken back. The unread places of the 12 other refused forms that have any were looked at: rightly refused;
- a reading had confirmed the case, and the tag's gender passed for confirmed too: for the six forms of nouns of two genders the gender is now read apart (γείτονες in the epigram 7.256 is feminine, not masculine as tagged; for μόσχον Cra. 393c and ὑῶν Rep. 372d the sentence shows none);
- the three forms of δᾴς and νεώς, homonyms under their second name in GLAUx, were read.

## 6. Tests
`tools/test_table_check.py`: made-up worlds for each rule above, wrong marks set on purpose; `tools/test_browser.py`: every noun table of the page against the data, class and sign of every form, no study-book or dictionary form told by colour alone. The whole chain was run again after the change; `noun_evidence.py --check` found no mark moved.

## 7. Limits
- "Checked" for cards means the reviews recorded in `tools/review_log.tsv` and treebank sentences annotated by hand; the meaning of homonyms on the cards of the site was read there, not again here.
- LSJ knows few names; namesakes are not told apart.
- Search for quotations covers only the texts at hand; a quotation not found stays with the study book.

## 8. Correction before publication: movable ν (25 December 2026, found by the external audit of c05db966)
`same()` asked whether the form of the table ends in ι; in κυσί the last letter is ί, one character with its accent, so κυσὶν (Anab. 5.7.26) attested nothing. 55 datives plural in the tables are accented on the end (παισί, χερσί, νυξί …). The same condition was too wide on the other side: ν was allowed after any ι of a dative plural. Now the one function of the project for movable ν decides, `movable` in `tools/table_check.py` (Smyth 134: -σι, -ξι, -ψι; accents, breathing, letters, lemma, case, number and gender are still compared).
- Marks changed in 6 cells of 6 nouns: κυσί and Τρωσί automatic → checked; θριξί study book → checked; ὑσί model → study book (συσί stays a model form); γλαυξί model → study book; βουσί now has the masculine of a study book beside the ancient places without a gender. No form changed. The table of section 4 is that of c05db966.
- Other programs: `nominal_tables.py` (adjectives, pronouns) allowed ν after any ending of any cell: now the same function, no mark changed. `table_check.py`, `verb_forms.py` already use it. `verbs/ptc_att.py` asks for -σι without an accent: right for participles, of which none is accented there (looked up in `ptc.tsv`). `nominal_forms.py` and `detect_grammar.py` compare without accents and only list suspects. On the page a form with movable ν was not marked in its own table (φύλαξιν beside φύλαξι): now it is.
- Tests: ten cases in `tools/test_table_check.py` (four of them failed before the correction, as did the one of the too wide side), five in `tools/test_browser.py`.
