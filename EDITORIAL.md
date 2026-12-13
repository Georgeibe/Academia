# Editorial rules of Ἀνάγνωσις

Approved by the site owner in December 2026. They apply to every text, the study books, the syntax handouts,
the word cards, the lexicon and the scripts that generate them (`tools/`).

Three tasks are kept apart: **lemmatization** (which dictionary entry a word belongs to), **morphological analysis**
(the parse of the form) and **correction of the Greek text** (the printed words themselves).

## 1. Morphological lemma and main dictionary entry: εἶμι and ἔρχομαι

The forms of εἶμι "go" and of its compounds keep their own **morphological lemma**, but are linked to the
**main dictionary entry** of the suppletive ἔρχομαι verb, so the vocabulary stays one.

| Form | Morphological lemma | Main entry |
|---|---|---|
| ἰών, ἰέναι, ᾔει | εἶμι | ἔρχομαι |
| προϊόντες | πρόειμι (εἶμι) | προέρχομαι |
| ἀπιών | ἄπειμι (εἶμι) | ἀπέρχομαι |
| εἰσιών | εἴσειμι (εἶμι) | εἰσέρχομαι |
| ἐξιών | ἔξειμι (εἶμι) | ἐξέρχομαι |
| προσιών | πρόσειμι (εἶμι) | προσέρχομαι |
| παριών | πάρειμι (εἶμι) | παρέρχομαι |
| προσελθών | προσέρχομαι | προσέρχομαι |

- In the data, a lemma entry can have an 8th field: the key of its main entry. The word card shows the
  morphological lemma, its meaning, the main entry with its meaning, and a note on εἶμι (Smyth 1880: in Attic prose
  the present indicative is regularly future; the subjunctive always future; optative, infinitive and participle
  present or future). The parse keeps the real stem: a present participle of εἶμι is parsed as present, never
  automatically as future.
- Compounds of εἶμι carry the tag "(εἶμι)" in their key, because the same spelling is often a compound of εἰμί "be"
  (ἄπειμι "be away", πάρειμι "be present", σύνειμι "be with"); LSJ separates these homonyms in the same way.
- The form decides (tools/lemma_entries.py): the stem after the prefixes must be a form of εἶμι
  (ἰ-, ᾐ-: ἰέναι, ἰών, ἴωμεν, ᾔει, ᾖσαν). Forms spelt alike in both verbs (ἄπεισι, πάρει) keep the tagger's
  choice of meaning.
- Page vocabularies and the lexicon count these forms under the main entry; the morphological lemma is also a
  headword of its own and leads to the main entry.

## 2. εἶπον

All forms of the second aorist εἶπον "said" belong to **λέγω** (suppletive paradigm): εἶπον, εἶπε, εἶπεν, εἰπεῖν,
εἰπών, εἴπῃ, εἰπέ … The movable ν makes no separate word. εἶπον remains a search form in the lexicon and leads to
λέγω (`tools/lemma_merge.json`).

## 3. ἱερός, ἱερόν, ἱερά

Three related entries, chosen by context, never by a global replacement:

- **ἱερός, ά, όν** — adjective "sacred, holy" (ἱερὸς τόπος, τὸ ἱερὸν πῦρ, γλαῦξ ἱερὰ Ἀθηνᾶς);
- **ἱερόν, οῦ, τό** — "temple, sanctuary" (also in the plural when it means temples);
- **ἱερά, ῶν, τά** — "sacrifices, offerings, victims; omens from a sacrifice; sacred rites"
  (LSJ ἱερός III.1: τὰ ἱερὰ καλὰ ἦν, θύεσθαι τὰ ἱερά).

Every token was assigned in context (December 2026). Where neither reading can be excluded the earlier
assignment was kept and the place is listed in the review notes.

## 4. Corrections of the Greek text

Kinds of discrepancy, kept apart:

1. error of digital transcription (OCR, an online edition's typing error);
2. misprint of the printed edition;
3. acceptable orthographic variant;
4. textual variant (a reading of the manuscripts or editors);
5. error of morphological analysis (the parse, not the text: fixed in `tools/token_fixes.tsv`);
6. difference of lemmatization principle (fixed by the rules above).

Acceptable authorial, dialect and textual variants are not changed for the sake of uniformity. A confirmed error
of kinds 1–2 is corrected only after checking an authoritative edition. Every correction is recorded in
`tools/text_corrections.tsv` with the original reading, the corrected reading, the kind, the source checked, the
exact place and the reason; `apply_glosses.py` applies it to the text and to the word token.

Grave and acute are not errors: an oxytone takes the grave before another word (φῂς σύ is the grave form of
φῄς; οὒ, as in ἐξικνοῦντο γὰρ οὒ οὐδ’ ἔβλαπτον, is the accented οὔ at the end of a clause).

## 5. One headword per word

A word has one lemma on the whole site. Variants of the same word are merged into one headword
(`tools/lemma_merge.json`): -ττ-/-σσ- spellings (καταπράττω → καταπράσσω), active and middle headwords of one verb
(πορεύομαι → πορεύω, χαρίζομαι → χαρίζω, as the site already files most forms), accent or breathing variants
(ἄμαξα → ἅμαξα, ὀφρύς → ὀφρῦς), contracted and uncontracted spellings. The middle meaning stays in the gloss
("(mid.) …"). Different words that only look alike stay apart (νόμος / νομός, ὄρος / ὅρος, θέα / θεά, a common noun and a
name: λύκος / Λύκος).

## 6. After any change

Rebuild with `python3 tools/apply_glosses.py && python3 tools/build_lexicon.py` (and, for handouts,
`tools/handouts_tokens.py`), then run `tools/check.sh`: structure, word cards, handouts, browser.

## 7. Syntax marks in the study texts

Cherny, Kühner, White and Rouse have no treebank. Their syntax marks come from rules on the morphology
(`tools/constructions_rules.py`) plus an automatic parse for the accusative with infinitive and the
genitive absolute (`tools/parse/`, refreshed with `tools/parse_texts.py`).
Every mark must be checked by hand and have a line in `tools/syntax_review.tsv`
(`ok`, `drop`, `recode:CODE`, `fix` with corrected words, or `add` for a mark the rules missed).
`tools/check.sh` warns about marks without a review line, review lines that no longer match
(the text changed), and sections without a current parse. A new text or a new batch of marks
is published only after these warnings are cleared.
