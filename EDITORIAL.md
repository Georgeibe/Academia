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

Where the middle is a dictionary word of its own (διαλέγω "sort", διαλέγομαι "converse"; owner, 27 December 2026), the lemma of the texts still stays one, but the reader is shown the word that is used: headword, meaning and
paradigm of διαλέγομαι on the card, two linked headwords in the lexicon (`tools/voice_heads.tsv`). The parse names the form, not the meaning: διελέχθην is an aorist passive and means "conversed". A verb is entered there only
after every form of it has been read (`tools/voice_uses.py`); the candidates: `tools/stages/pending/voice_candidates.tsv`.

**The voice decides only for διαλέγω** (owner, 28 December 2026). That its voice and its meaning never part was found by reading its 248 places and holds for no other verb: ἐπείσθην can be "was persuaded" or "obeyed", ἄρχεσθαι "begin" or "be ruled".
For every other verb the meaning is chosen for the single place, whatever the parse says: senses in `tools/senses.tsv`, the sense of each place in `tools/sense_uses.tsv` (two readers; `?` where it stays open), `tools/senses.py`. A lemma stands in one of the two tables only. A place that stays open is shown as open: the card says that the bearer or the sense is not established here and names all of them, the one that both readers held to be likelier first (White 62.3 Ἀρίστιππος; the vocabulary of the book itself, White 1896, p. 9, has only "Aristippus"). An answer holds only for the sentence that was read: the sheet of the readers is kept, and `tools/senses.py` refuses the answer when the sentence in the text is no longer the same.
**Σεύθης** is Севт in cards, lexicon and our own translations, with «Севф» named as a variant on the card (owner, 28 December 2026); historical translators keep their own form.
Two bearers of one name are told apart in the same way (Γωβρύας of the Cyropaedia and of the Anabasis); the name is never given its bearer by the title of the text alone.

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

## 8. Decisions approved on 13 December 2026

- Demosthenes 10 (Fourth Philippic) is cited without brackets (Dem. 10.60): modern scholarship mostly accepts it as Demosthenes'; a bibliographic note on the debate can be added if the work enters the library.
- φῂς (grave before another word) and οὒ (accented οὔ with grave before another word) are the editions' orthography, not misprints; they are kept.
- Rouse γῇ is corrected only where the context and the 1909 scan justify it (62.1); other places stay.
- ἀλλήλων: the gender is decided by context in each place; masculine is never applied automatically.
- Mixed alphabets inside a Greek word (Cyrillic or Latin look-alike letters) are errors; `tools/test_data.py` fails on them (`tools/mixed_script.py check|fix`). Krause's etymological notation (j, ϳ, ϝ) is allowed.
- Philologically sound alternative interpretations are kept in the analyses (the current reading stays, the alternative is stated).
- Points settled in the handout review (tools/handouts_review/*.report.md, section 6) are not reopened without new philological grounds.
- The reviewed 46 handouts are the stable baseline (branch `handouts-v1` in the repository) before new handouts are added.

## 9. Participles (December 2026)
- One generator, `js/ptc.js`, declines every participle for the site and for the tests. It is checked against
  hand-written reference paradigms from the grammars (`tools/ptc_reference.json`: Smyth §§300–310, Goodwin, CGCG,
  Янзина, Штеле), not against its own output.
- Rules followed: persistent accent; fem. gen. pl. of ντ/οτ-stems in -ῶν; vocative = nominative for ντ/οτ-participles
  (Smyth §302), -ε for -μενος (declined like ἀγαθός; φιλούμενε, τετυφωμένε are attested); dative plural shown
  as -σι(ν); dual article τώ, τοῖν. Where the accent depends on a vowel length that is not known, the cell is
  marked “?”, never guessed.
- Variants are kept side by side with a note, not merged: two aorists or perfects with different meaning
  (στήσας tr. / στάς intr.; ἑστηκώς / ἑστώς; ἀπολωλεκώς / ἀπολωλώς; τρεψάμενος / τραπόμενος), suppletive stems
  (ῥηθείς / λεχθείς; εἰπών / λέξας), by-forms (δεικνύς / δεικνύων; εἰκώς / ἐοικώς; τεθνεώς). The list with
  sources is `tools/verbs/ptc_fix.tsv`.
- The present participle of ἔρχομαι and its compounds is supplied by εἶμι (ἰών, ἀπιών): present, not future (§1).
- Participles the verb tables lacked (deponents' active aorists and perfects, ἐλθών, γεγονώς; perfects middle) are
  reconstructed only from attested forms: the nominative whose paradigm reproduces them; marked “auto”.
- Impersonal verbs have the neuter only (ἐξόν); the other genders show “—”.
- “Attested” = found in the corpus (Attic prose, GLAUx) or in a text of the site; other forms are grey.
- Corpus forms the paradigm does not contain are classified, not forced into it (tools/verbs/ptc_report.json,
  ptc_class.tsv): GLAUx lemmatisation, tense/voice tagging, dialect, spelling (ττ/σσ, ξυν-, ἐσ-), crasis, unresolved.
  Greek texts are never changed to fit the generator.

## 10. Verb tables (December 2026)
- A verb in -μαι has active forms only in the tenses the corpus attests in the active (ἦλθον, ἐλήλυθα, γέγονα, ἑάλων),
  never in the present system. Where only the 3rd singular is attested (impersonal μετεμέλησε, περιγέγονε), or fewer
  than three forms, nothing is generated beside the attested forms.
- Perfect and pluperfect middle/passive follow the stem type read from the attested μ-forms (Smyth §409): labial
  λέλειμμαι, -ψαι, -πται; velar πέπραγμαι, -ξαι, -κται; dental and σ-stems πέπεισμαι, -σαι, -σται; liquid ἤγγελμαι, -σαι,
  -ται; 3rd plural periphrastic (-μένοι εἰσί / ἦσαν). A -ζω verb with only the infinitive attested is dental if its
  aorist or future has σ. The accent does not go back past the reduplication of a compound (ἀφῖγμαι).

## 11. Noun or adjective (December 2026)
- A substantivized adjective keeps the part of speech of its dictionary entry: οἱ φίλοι, οἱ πολέμιοι, οἱ βάρβαροι, ethnics in -ιος/-αῖος (Ὑρκάνιοι, Χαλδαῖοι), ἐκ τοῦ ἀντίου are "adjective".
- A noun in apposition or used predicatively stays a noun: πελτασταὶ Θρᾷκες, ἄνδρες Ἕλληνες, ὥσπερ αἰχμάλωτον, δαρεικόν, οἰωνὸν χρηστόν.
- Where the dictionary entry itself has the wrong part of speech, the entry is corrected (πρέσβυς, pl. πρέσβεις "envoys": noun; ἀγνώς, αἴθων: adjectives), not the single cards.
- Single-token decisions (tools/token_fixes.tsv) state noun or adjective explicitly; the check (tools/token_select.py) never treats the two as the same.
- Nouns of both genders (ὁ/ἡ αἴξ, βοῦς, ἔλαφος, κύων, ὄνος, παῖς, ὄρνις: "mf" in data/nouns.json) take the gender shown by their context (article, agreeing adjective or participle); none is assumed where the context shows none.

## 12. Burnet's critical signs (decided by the owner on 22 December 2026)
- Every word Burnet prints in square brackets (words he deletes) stands on the site in square brackets [ ], also when
  GLAUx or another digital text leaves it out. This replaces the earlier rule "deleted words absent from our text stay absent".
- Every such word is restored only after the printed page has been seen. The page is recorded once, in the register of page
  images: single places in `tools/stages/print_checks.tsv`, the series of 197 signs in `tools/stages/restored_signs.tsv`; both are read
  together by `tools/print_register.py` (what was seen: `print_register.py TEXT SECTION`; `--check` in check.sh). The word has a
  full card: lemma, morphology, meaning in three languages, sentence member where the word has one in the sentence as
  printed, and its review status. It has no treebank source, so its source is "-".
- The words Burnet adds are shown in angle brackets ⟨ ⟩ at the exact place: where the same words occur twice in a section,
  `tools/critical_signs.tsv` names the occurrence ("after τοῦ#2").
- The signs belong to the Greek text. The experimental translations carry none: they translate the text Burnet prints, without the
  words he deletes and with those he adds, as an ordinary sentence of the language (decided by the owner on 22 December 2026;
  before that the translations of the Parmenides had copied the brackets, which broke the grammar, e.g. 162a).
- The dialogues published before this decision lacked 197 such signs. On 22 December 2026 every place was seen on the page image and
  the words or signs were restored (`tools/stages/restored_signs.tsv`: MTP, print, image, decision, reason). This check is done and is not repeated.
  `tools/eval/missing_signs.py` must find nothing.
- A sign may stand inside a word: Ἀγάθων⟨ος⟩ (Smp. 176b), ἂ⟨ν⟩ (Prt. 316c, Phdr. 260c). It is one word with one card.
- Fixed expressions are recognised without the words Burnet deletes: εἴπερ τις [καὶ] ἄλλος is one, πάνυ μὲν [οὖν] οὐκ is not.
- Speeches run on: where Burnet separates the speeches of a dialogue by dashes and the speakers are not named (Parmenides
  from 137c), the site shows " — " before every speech, also where Burnet starts a new paragraph. A speech opening is not
  capitalised on the site.

### 12a. Marchant's critical signs in Xenophon (decided by the owner on 22 December 2026)
The rules of §12 hold for Marchant's edition too (Anabasis: t. III, Oxford 1904), with these particulars:
- **[ ]** words Marchant deletes: always shown, in square brackets, each with a full card (`tools/token_fixes.tsv`), sentence member
  (`tools/role_fixes.tsv`) and, where there is one, its syntax mark (`tools/syntax_marks.tsv`). **⟨ ⟩** words he or an earlier editor adds:
  shown at the exact place. **† †** corrupt words stand in the reading text as before. A **gap** he marks (dots or * * *) is not a word. It is shown
  as **[…]** with a card that says so and a note (`tools/text_notes.tsv`) with the form of the sign in the print; nothing is supplied (An. 5.8.1, 6.6.28, 7.8.11;
  decided by the owner on 22 December 2026, before that recorded only).
  A translation of this site may give, in [ ], the word one manuscript has there, if the apparatus on the page confirms it, with a note under the section
  (`tools/tr_notes.tsv`; An. 6.6.28 «[таков]», τοιοῦτος B). Historical translations are left as they are.
- A bracket may take in **whole sections** (An. 2.1.1, 2.2.6, 3.1.1, 4.1.1–4, 5.1.1, 5.5.4, 7.1.1: the summaries at the head of the books and
  the sums of the march). The site has these sections, with the numbers of the print.
- A bracket that runs over several sections (4.1.1–4, 7.8.25–26) is one pair in the print; on the site **each section has its own pair**,
  because each is shown and linked by itself.
- A sign inside a word: [ἀνα]λεγόμενον (2.1.17). The card is that of the word the editor reads (λεγόμενον); a textual note gives the other.
  So too [παρ]έχοιμι (Cyr. 6.1.39, card ἔχοιμι), [ἐπι]πρέπειν (7.5.83), ⟨κατα⟩καινόντων (4.2.24, card κατακαινόντων), ⟨δια⟩λαβεῖν (4.5.55).
- A section begins where the number stands in the print; a border typed at another word is moved (Cyr. 4.4.3), and the cut of our translation with it.
- Punctuation stands inside or outside the bracket as printed, also where the print is odd (1.7.15 γέφυραι, δ’ ἔπεισιν).
- **Translations.** Words deleted inside a section are not translated (§12). A section that is bracketed as a whole would be empty: its
  translation on this site renders it and stands in [ ] as a whole; the Russian and Georgian of these ten sections were added by an AI and are marked so under the
  section (`tools/tr_added.tsv`), never credited to the translator of the rest. Historical translations keep the translator's own words and brackets (a proved error excepted, §17).
- Register of the pages: `tools/stages/restored_signs_marchant.tsv` (Anabasis, 81 lines), `tools/stages/restored_signs_marchant_2_4.tsv` (Apology, Symposium, Oeconomicus,
  Memorabilia, Cyropaedia: signs, differing words and the editor's addenda, 449 lines); all seen on the page; not repeated without a reason.

## 13. The Greek text of a new Plato dialogue
- The base is the text of the Modern Translation Project (DEVELOPMENT.md, "Adding a text", 5), put under the tokens by
  `tools/mtp_base.py`; GLAUx gives the tokens and the first version of the cards, not the text. Burnet's printed page decides.
- ᾗ, ᾧ printed as capitals with iota adscript (Ἧι, Ὧι) are ᾗ, ᾧ on the site.

## 14. Meanings in a philosophical text
- A word that is a term in one dialogue gets its meaning for that text in `tools/text_glosses.tsv` (Prm.: οὐσία "being",
  not "property"; ἄπειρος "unlimited", not "inexperienced"). The terms of the Parmenides are fixed for the cards and for both
  translations in `tools/plato_tr_notes/glossary_parmenides.md`.

## 15. One class for one use: adverb, form and function (decided by the owner on 23 December 2026)

Three things are kept apart: the morphological form, a lexicalised adverb, the function in the sentence (member). Judge each place in its sentence; never by the spelling alone.
1. ἰδίᾳ, δημοσίᾳ, κοινῇ, πεζῇ standing alone as "privately, publicly, in common, on foot": **adverb**, member d. With a noun they agree with (κοινῇ γνώμῃ, δημοσίᾳ δαπάνῃ, δύναμις πεζή, also a noun understood from the context): **adjective**, member a (or its own).
2. τὸ πρῶτον, τὸ πρότερον, τὸ δεύτερον, τὸ ὕστερον, τὸ τρίτον, τὸ τελευταῖον, τὸ λοιπόν, τὸ παλαιόν as an adverbial expression: the article stays; the word keeps its form, **adjective: accusative singular neuter** (with its degree); member **d**. With a noun, or as "the first thing" (subject, object, predicate): adjective with that member. Without the article πρῶτον, πρότερον … "first, earlier" are adverbs (not in the lists).
3. Comparative -τερον and superlative -τατα saying HOW something is said, known, done (ὀρθότατα λέγεις, σαφέστερον λέγει, σαφέστατα ᾔδει): **adverb (comparative / superlative)**, member d. With a noun, or as predicate (σαφέστερόν ἐστι), or as a neuter object "clearer things": adjective.
4. ἀληθέστατα with a verb of saying and no other object: "you say what is most true", as ἀληθῆ λέγεις: **adjective: accusative plural neuter (superlative)**, member o. With another object, with another kind of verb, or as "really, in very truth": adverb (superlative), d. As a bare answer (Ἀληθέστατα.): the verb λέγεις is understood: adjective, o. Where both are open: the rule for the frequent case, and `both`.
5. μόνον: "only" limiting a verb, a clause, or another word (οὐ μόνον, τοσοῦτον μόνον, τοῦτο μόνον = only this much): **adverb**, d. "Alone, single" agreeing with a neuter noun or pronoun (μόνον τοῦτο ἀγαθόν ἐστιν "this alone is good"; ἓν μόνον "one single"), as subject, attribute or predicate: **adjective** with case and number, member as with every other form of μόνος: d where it stands predicatively beside its word (αὐτὸν μόνον "him alone"), a inside the noun phrase, n as predicate.
6. εὐθύ with a genitive (straight for) or alone: adverb; after a preposition or article, or "straight" of a line: adjective. 7. μακράν without a noun: adverb; with ὁδόν (also understood beside a verb of going): adjective. 8. βραχύ alone "for a short way, a little": adverb; after κατά, ἐπί, μετά: adjective.
9. πότερον, πότερα opening a question of two members or "whether": **particle**, member c. "Which of the two" as a real pronoun: interrogative pronoun: case number gender, with its member (πότερα as "which of two" = nominative/accusative plural neuter). πότερα never nom./acc. plural when it means "whether".
10. πολύ, μέγιστον, μέγιστα as accusative of extent or degree (πολὺ μᾶλλον, πολὺ διαφέρει, μέγιστον δύνασθαι, μέγιστα ὠφελεῖν): the form stays **adjective** (accusative neuter), member **d**; an inner object (μέγιστα ἀδικεῖν "do the greatest wrongs") o; with a noun a; predicate n. 11. προῖκα "for nothing": adverb, d; "dowry": noun.
12. **πλέον (πλεῖον, πλεῖν), ἔλαττον, μεῖον** (decided by the owner on 25 December 2026, after Smyth 1074–1075):
    - beside a number or a measure, unchanged, agreeing with nothing, with or without ἤ (οὐκ ἔλαττον δέκα, πλέον ἢ εἴκοσι μνᾶς, παρασάγγην καὶ πλέον): **adverb (comparative)**, no case; member d, never a; n only where the expression itself is the predicate and no other word is (ὕψος οὐ μεῖον εἴκοσιν ὀργυιῶν); so too where they say the degree (πλέον θάτερον ἀπεργάζεσθαι). The forms that change to agree (πλείους ἢ τετρακισχιλίους, ἔτη πλείω ἑβδομήκοντα) are adjectives;
    - agreeing with a neuter word of the sentence (also τι, οὐδέν as subject or object), or predicate of a neuter subject that is itself called more or less (τὸ πᾶν πλεῖον ἑνός): **adjective** with that case; where this is proved it goes before the rule of the numbers;
    - used as a noun (πλέον ἔχειν, οὐδὲν πλέον ἐστίν, τὸ πλέον, ἐπὶ πλέον): **adjective** with the case that subject, object or preposition proves.
    - A case is never given where the syntax proves none. All 262 places were read by two AI readers apart: `tools/open_readings.tsv` has the two that stay open. There is no change of a whole class.
13. **Verbal adjectives in -τέος** (25 December 2026; Smyth 2149–2152, Goodwin, Moods and Tenses 920–926; `tools/verbal_adjectives.tsv`, `tools/verbal_adjectives.py`):
    - *Personal*: passive, "to be done", agrees with its subject in gender, number and case (ποταμός … διαβατέος). Only of a verb that has an accusative object. *Impersonal*: neuter -τέον, rarely -τέα, active, "one must do"; its object stands in the case that the verb governs; the one who must, in the dative, sometimes in the accusative.
    - The parse is an adjective with gender, number and case in both. With a neuter object or subject (τοῦτο ποιητέον) both constructions are possible and the card says nothing about it. Member: n beside ἐστί, εἶναι; p where the word alone is the main verb of its clause. This holds for every place read from now on; older cards have n without ἐστί too (both were accepted by their readers), and they were not all read again for it.
    - Case: nominative with ἐστί (Smyth 2152: the impersonal verbal stands in the neuter nominative), also after δοκεῖ, ἔδοξε, κινδυνεύει, ἔοικε … -τέον εἶναι; accusative where εἶναι depends on a verb of saying or thinking that has another subject (Smyth 1975). The letters of -τέον do not show the case. The ground for the nominative after δοκεῖ is the same phrase with a word that does show its gender, always nominative: Th. 5.15.1 ἐδόκει ποιητέα εἶναι ἡ ξύμβασις, Th. 1.118.2 καθαιρετέα ἡ ἰσχύς, [Pl.] Amat. 134a ἔδοξεν … κινητέος εἶναι ὁ φιλογυμναστής; δοκεῖ is regularly personal (Smyth 1983). It is a convention for a form that is ambiguous, not a proof.
    - The table: whole for a verb with an accusative object, though our texts have only the neuter: that a form is not met is no proof that the word lacks it. Forms that no text has are marked as model (§16), and the note says that no personal form was found. The government is that of the verb in the sense that the word has in our texts. Only the neuter for a verb without an accusative object in any voice, and where the question is open (then the note says so): the accusative stands only in another sense or voice of the verb (ἀπολείπομαι "stay behind" beside ἀπολείπω "leave"), is rare, cognate or of the way.
    - Headword: -τέος; the headword line -τέος, α, ον, but -τέον for a word that has only the neuter.
14. **Infinitives: which get a mark** (26 December 2026; Smyth 1969–2024, Goodwin 1879 §§134, 258–269; every infinitive of the Anabasis, the Crito, the Euthyphro, the Apology, the Laches, the Ion, the Charmides, the Meno, the Hippias Major, the Alcibiades I, the Protagoras, Xenophon's Apology, the Phaedo, the Gorgias, the Phaedrus, Plato's Symposium, the Theaetetus, the Sophist, the Statesman, the Cyropaedia, the Memorabilia, Xenophon’s Symposium, the Oeconomicus and the Parmenides, `tools/infinitives.tsv`, `tools/infinitives.py`; a word of the mark that stands in the next or the last section, because the sentence runs over the cut, belongs to it and is written FORM@SECTION in the tables):
    - *aci*: only where the infinitive has a subject of its own in the accusative, expressed (or left out, see below): after saying and thinking (Smyth 1975, 2016), after will and desire when another person is to act (1991 a), after παραγγέλλω (1979), after ποιῶ "bring about", with δεῖ, χρή, ἀνάγκη and other impersonals (1985 b), by custom also after κελεύω and ἐῶ (1981, 1996 N.). No mark for an accusative that is the object of the infinitive, or of a verb that takes one without it (πείθω "urge", προτρέπω, ἀναγκάζω, διδάσκω, πέμπω, κωλύω, τάττω), nor for a person in the dative or genitive. With πείθω, κωλύω, ἀναγκάζω the sentence decides, never the verb alone (29 December 2026, `tools/stages/aci_objects_2026-12-29.tsv`): somebody is urged, hindered or forced to act: object (member o), no mark; "convince, be convinced, believe that something is so" (ἐμαυτὸν πείθω … ἐμὲ εἶναι τούτων ἕνα, Grg. 453a), and a state of affairs prevented or made necessary by the argument (τί κωλύει γίγνεσθαι αὐτήν, Phd. 77b; τὴν διδασκαλικὴν ἀναγκάζει δύο μόρια ἔχειν, Sph. 229b): aci.
    - *nci*: the personal construction (δοκῶ, φαίνομαι, λέγομαι and other passives), and a verb of saying or thinking with the same subject if a predicate noun or adjective in the nominative stands with the infinitive (1973). The same subject merely understood (οἶμαι εἰδέναι, ἔφη ἐθέλειν) gets no mark, also not with a mere αὐτός or σφεῖς in the nominative (αὐτὸς οὐκ ἔφη ἰέναι, 1.3.8; 5.7.11); nor does κινδυνεύω with infinitive (κινδυνεύει σοφὸς εἶναι: complement), nor does will or power with a nominative predicate (βούλεται φίλος εἶναι), nor the same put into the accusative because the participle of the governing verb stands there (βουλομένους φίλους εἶναι, 7.3.30; but σὲ βουλήσεσθαι φίλον εἶναι, 2.5.12, has a governing infinitive with its own subject: aci).
    - *Words of the mark*: aci and nci, the subject with article and attributes, and the predicate; no object, conjunction, circumstantial participle, term of comparison after a comparative with ἤ "than" (σὲ μᾶλλον ἢ ἐμὲ ἐπαΐειν: σὲ; 31 December 2026), dependent genitive (but a quoted word that is itself the subject stands with its article, whatever its form: ἐᾶν τὸ ὅτου χαίρειν, Tht. 147c; 31 December 2026), negative (τὸν μὴ πειθόμενον: τὸν πειθόμενον) or prepositional phrase (τὰ παρὰ θαλάττῃ χωρία: τὰ χωρία); **After ἄλλος, ἕτερος … ἤ the function decides** (owner, 31 December 2026): a word after ἤ that says who or what the subject or the predicate is belongs to the words (ἐπιστῆμαί … οὐκ ἄλλο τι ἢ ἐπιστήμη εἶναι, Tht. 146d; μὴ ἄλλο τι εἶναι τὸ αὐτὸ ἑαυτὸ κινοῦν ἢ ψυχήν, Phdr. 245e), one that names only the second member of a comparison or distinction does not (affirmative ἄλλο τι εἶναι ἤ "to be something different from", Prt. 357e); ἤ itself never; a relative clause after ἤ gives no word. The number or part after πλέον, μεῖον ἤ is itself the predicate and stays, πλέον is an adverb of measure (Cyr. 2.1.6). **A genitive that is itself the predicate** belongs to the words with its article and attributes (τίνων ἔφησθα εἶναι τὸν ἔρωτα, Smp. 201a; παντὸς εἶναι, Alc. 1 129a; τῶν καλῶν πραγμάτων ἡγῇ ἀνδρείαν εἶναι, La. 192c; owner, 31 December 2026; member n, `predicates` in `tools/infinitives.py`), one that depends on another word does not (Ἔρωτος εἶναι σοφίαν, Smp. 197a: on σοφίαν). Impersonal ἀνάγκην εἶναι with an infinitive has no mark; an adverb of a participle (τοὺς ἄνω ὄντας, τὰ νῦν πεπραγμένα) may stand or be missing. A second coordinated subject of the same infinitive belongs to the words, with its predicate (τί φῂς εἶναι τὸ ὅσιον καὶ τί τὸ ἀνόσιον). art_inf, hoste_inf, prin and an_inf: the article, ὥστε (ὡς), πρίν or ἄν alone (all texts since 29 December 2026, `tools/test_marks_rules.py`; CGCG 2019 §§ 46.7, 47.14, 51.38–41 describe the same constructions, with the subject in the accusative inside them), and no aci beside art_inf, hoste_inf and prin; an_inf says something else, that ἄν belongs to the infinitive, and stands beside aci or nci (as the registers have it since 26 December: aci+an_inf); a subject in the accusative beside them is seen from its member S. The members agree with the marks: S in an aci, s in an nci; the person with τάττω, ἀναγκάζω, βιάζομαι, κωλύω, ἐπαίρω and προτρέπω is object (o): the verb urges the person, who then acts (Smyth 1992 a names προτρέπω among the verbs with an object in the accusative; 29 December 2026). `tools/infinitives.py` checks this for the books of its register.
    - *A mark without governing word* is allowed only with its reason (29 December 2026, `tools/stages/mark_governors_2026-12-29.tsv` or the register; `tools/test_marks_rules.py`, rule 8): no word of the text can be named (a report taken up again without a verb), or two words are possible, then both are given there and in `tools/open_readings.tsv`. A verb only understood is never named. The governing word is no word of its own mark.
    - *The governing word* is kept in the register for every infinitive, with a mark or without: the verb, participle, adjective or noun on which the infinitive depends together with its article, ὥστε or πρίν. With the article: the verb or adjective whose object it is, the word that takes its genitive or dative, the predicate whose subject it is; with a preposition the verb or adjective that the phrase qualifies, never the preposition. With ὥστε: the adjective, adverb or noun whose degree or kind has the result (οὕτω δεινός, βραχύτερα ἢ ὡς, τοιαύτη δύναμις), otherwise the verb. With πρίν: the verb that it limits. "Adjective or noun + ἐστί": the adjective or noun; "participle + ἐστί" as one perfect or present (ἀνακεκομισμένοι ἦσαν ὥστε, An. 4.7.17): the participle. εἰμί itself governs ὥστε only in its full sense: is there, is the case, stands somewhere, belongs to (ἐν μετώπῳ ἦσαν, ὥστε ἀκούειν, Cyr. 4.2.27; ἔστιν τοῦτο περὶ ψυχήν, ὥστε, Phd. 93b) (29 December 2026). A mark aci or nci names this word; a mark with article, ὥστε, πρίν or ἄν may leave it out, but names no other (26 December 2026). Two readers who name different words need a third or a decision, whatever the infinitive.
    - An accusative αὐτόν, αὐτούς that alone expresses the subject ("he himself", νυνὶ αὐτοὺς ἀναβαίνοντας κατηγορεῖν, Ap. 33.4) is the expressed subject: aci. Only the bare nominative makes no mark.
    - An accusative that is the object of a participle beside the governing verb (καλέσας Ξενοφῶντα κελεύει πλεῦσαι, 7.2.8) is not the subject of the infinitive for that alone; if it may be shared by both, the place is open (3.2.20, 4.5.20, 5.3.1); so too an accusative put forward before οἶδ’ ὅτι (6.5.17).
    - δοκεῖ + εἶναι with a neuter predicate or ὥρα, καιρός whose subject is an infinitive or a clause (σκεπτέον, εἰκός, ἄριστον δοκεῖ εἶναι) is impersonal: no mark. An infinitive with the article is a noun and can be the subject: nci (An. 2.5.15 θαυμαστὸν εἶναι τὸ … ἀπιστεῖν).
    - A later infinitive of a series has the mark of the first if they share an *expressed* subject (or a nominative construction). A second infinitive under one ὥστε or one article has its mark too, but not the complement of an articular infinitive (τῷ ἐξαπατᾶν δύνασθαι: only δύνασθαι).
    - *aci with the subject left out* (decision of the owner, 26 December 2026; Smyth 1972–1985, above all 1978 and 1980): an aci may have no expressed subject if its accusative is shown without doubt by an agreeing predicate noun, adjective or participle: φιλάνθρωπον εἶναι δεῖ; ἔξεστιν ἡμῖν ἀγαθοὺς εἶναι; also where a dative (συμβουλεύει τῷ Ξενοφῶντι ἐλθόντα ἀνακοινῶσαι, An. 3.1.5) or the subject of the governing infinitive (ὑμᾶς ὀμόσαι … πορεύσεσθαι … λαμβάνοντας, An. 2.3.27) names the same person. Not so: an accusative that is the object of the infinitive or of the governing verb; agreement with a dative or genitive; a subject understood from the governing verb that no accusative shows; a form that may be another case, if the context does not prove it (then the place stays open).
      The code of the mark is aci; its words are the agreeing words, which are never called the subject; the page adds "subject understood" (подлежащее подразумевается). In the register the subject is `accp`; `tools/infinitives.py --write` puts these words into `data[…]['CP']`. No word is ever added to the Greek. A predicate or participle with one of two joined infinitives shows the subject of that one only, unless it clearly belongs to both. Older aci whose words hold no expressed subject by the look of a program are listed, not yet read: `tools/stages/aci_to_check.tsv` (its head says what it cannot see).
15. **Reflexive, reciprocal, and ὁ, ἡ, τό standing alone** (decided by the owner on 28 December 2026; the mass change of the cards is a task of its own and has not begun, TODO.md row 54):
    - ἐμαυτοῦ, σεαυτοῦ (σαυτοῦ), ἑαυτοῦ (αὑτοῦ): **reflexive pronoun** (Goodell 200, Smyth 329); ἀλλήλων: **reciprocal pronoun** (Smyth 331). Not "personal pronoun".
    - ὁ, ἡ, τό with μέν, δέ standing for a noun (ὁ δὲ εἶπεν "and he said"; οἱ μέν … οἱ δέ "some … others"; τὸν δὲ γελάσαι): **demonstrative pronoun** with case, number, gender and the member it has in its clause (s, S, o …). With a noun, or a word made a noun by it, with μέν or δέ between (ὁ δὲ Κῦρος, τὰ μὲν ἄλλα, οἱ δ’ ἐν τῇ πόλει): **definite article**, t. Smyth 1106-1107, Goodell 549. The same in poetry without μέν, δέ: ἐπ’ ἀριστερὰ τοῖιν "to the left of the two" (Il. 23.336 in Ion 537b, X. Smp. 4.6): genitive dual masculine, a.
    - The two are told apart in the sentence, never by the particle: ὁ δὲ λέγων can be "the one who speaks" or "but he, saying"; where both hold, the place is open. No program sets the class by rule.
16. **οὐδέν τι, μηδέν τι** "not at all, in no way" (29 December 2026; two AI readers apart gave the same rule for all 32 places): οὐδέν is the accusative of extent used as an adverb, member d; τι belongs to it, has no relation of its own to the verb or the adjective and only makes it less definite: accusative, member a. Not the phrase where a sentence ends between the two words (οὐδέν. τί δ’ ὅταν…, Tht. 146).
17. **ὅ τι printed as two words** is one word, ὅστις: a mark that names it as its word names both parts, ὅ τι (29 December 2026).
Parses in full: `adverb`, `adverb (comparative)`, `adverb (superlative)`, `particle`, `adjective: accusative singular neuter (superlative)`, `interrogative pronoun: nominative singular neuter` … Members: s subject, S subject of an infinitive or participle, n predicate, o object, a attribute, d adverbial, i dative or genitive complement, c conjunction, - none.

**15a. Settled by the reading of every card of Plato and Xenophon (two AI readers, a third where they differed; 24 December 2026).**
- Words printed apart: εἴ τε, οὔ τε / οὔ θ’, μή τε / μή θ’ carry the headword of the whole word (εἴτε, οὔτε, μήτε) on both parts, parse conjunction; ἐάν τε stays ἐάν + τε. οἵ τινες, ὅ τι: ὅστις on both parts. ὁστισοῦν, ὁτιοῦν: headword ὁστισοῦν. ταὐτό, ταὐτόν, ταὐτά: "crasis of ὁ + αὐτός · …" always named.
- καὶ ὅς, ἦ δ’ ὅς "and he, said he": demonstrative pronoun. ὡς or ὅπως exclamatory "how": adverb. ὡς "to" a person: preposition (one case only, so no case is shown). μή "lest": conjunction. εἶεν "well then": interjection.
- **Words of two classes** (owner, 29 December 2026; every place read by two AI readers apart: `tools/stages/word_class_places_2026-12-29.tsv`; `tools/test_word_class.py`):
    - ἅμα, ἐγγύς: **preposition** (c) where the word itself governs the case (ἅμα τῇ ἡμέρᾳ, ἐγγὺς τῆς πόλεως, ἐγγὺς μυρίων), otherwise **adverb**. A dative or genitive beside it is no proof: it may depend on the verb, a noun or an adjective (ἀμφοῖν ἅμα "both at once"; ἐγγὺς ἡμῖν, dative of interest, the other reading on the card).
    - ὡς, ὅτι before a superlative, "as … as possible": **adverb**, also with a preposition between (ὡς ἐπὶ πλεῖστον, ὡς διὰ βραχυτάτων) and in ὡς ὅτι βέλτιστον, both (CGCG 2019 §§ 32.4, 57.2; LSJ s.v. ὅ τι / ὅτι, n75694, III). **Conjunction** where ὡς has a verb or predicate of its own: temporal ὡς τάχιστα "as soon as" (ὡς τάχιστα ἕως ὑπέφαινεν), and "as … can" (ὡς ἐδύνατο τάχιστα, ὡς μάλιστα ἐδύνατο, ὡς οἷόν τε μάλιστα, ὡς δυνατὸν ἄριστος, ὡς ἔνι ἥδιστα). The omission of the predicate with οἷόν τε, δυνατόν, ἔνι is a convention of the site; the distinction itself is the owner's (29 December 2026): ὡς that directly strengthens the superlative is an adverb, ὡς that opens a comparative clause with its own predicate a conjunction. A verb near by decides nothing: it may belong to another clause (ἰόντες ᾗ ἐδύναντο [ὡς] τάχιστα, Cyr. 7.5.26: adverb). ὅτι stays an adverb there too (ὅτι μάλιστα δύνασαι, Sph. 239b; εἰ ὅτι μάλιστα δυνατόν, Chrm. 169d). Member c.
    - οὐδέ, μηδέ: **conjunction** where it joins its clause, phrase or word to a denial before it, "and not, nor" (CGCG § 59.31), also the other speaker's (οὐδέ γε, οὐδὲ μήν); **adverb** where it strengthens or adds within its own clause, "not even, not … either" (§ 59.56), the clause being joined by another word or by none (ἀλλ’ οὐδέ, οὐδὲ γάρ, καὶ οὐδέ, a second οὐδέ inside the clause, short answers). οὐδ’ ἄρα going on from a denial: conjunction, "nor, then", because ἄρα as a rule does not connect (§§ 59.41-42); the adverb stands beside it on the card, as two readers had it; οὐδ’ ἄρα οὕτως … ὥστε "not even so" is the adverb. After a positive clause, where nothing else joins and "not even" gives no sense: conjunction (LSJ s.v. οὐδέ A; our places are nearly all in the study books). Both halves of a word printed apart have one class. Read in all texts on 29 December 2026.
    - ξένος, νεκρός, στρεπτός: **noun** in the fixed sense of the noun, "guest, guest-friend, stranger, mercenary", "corpse", "collar", also as predicate, address or apposition; **adjective** where it says a property of a noun or pronoun (θεοὺς ξένους, ξένη μέλιττα, κρέας πᾶν νεκρόν ἐστιν). The order of the senses in a dictionary decides nothing; an adjective made a noun by the article for the occasion stays an adjective; a predicate adjective may stand without a noun. One headword, two tables; ἡ ξένη is seen in the table of the adjective.
    - ὅσπερ, ἥπερ, ὅπερ: every form has the headword **ὅσπερ**, also ᾗ περ printed apart (Rouse 79.13, both parts); ᾗπερ, οὗπερ as adverbs stay under ᾗ, οὗ, and οἷόσπερ, ὅσοσπερ are not touched. ὅ τι περ is ὅστις with the particle.
    - καθάπερ, ἐπείπερ stand under καθά, ἐπεί; the dictionary finds them by the full spelling. καθάπερ is a **conjunction**, as ὥσπερ is everywhere on the site, also with a noun or participle alone; the dictionaries (LSJ s.v. καθά, Bailly, Dvoretsky) call it an adverb.
- **Genitives with ἄξιος, αἴτιος, with a comparative, and πλησίον after the article** (owner, 30 December 2026; every place read by two AI readers apart: `tools/stages/genitives_2026-12-30.tsv`, `…_2026-12-31.tsv`; `tools/test_genitives.py`):
    - The genitive that depends on the adjectives ἄξιος, ἀνάξιος, αἴτιος, συναίτιος, ἔμπειρος, ἄπειρος, μεστός, πλήρης, ἔρημος, ἐνδεής or on the adverb ἀξίως: **i** (ἄξιος λόγου, μεστὸς οἴνου, ἔρημος φίλων, ἀξίως τοῦ ἀνδρός). An agreement of this project about the function in the sentence (owner, 30 and 31 December 2026); the same genitives are described in Smyth 1956 §§ 1425, 1428–1429, 1437 (pp. 333–335, page images read). The adverb itself keeps its own member (d). A participle that stands as a noun has the i itself. A word that agrees with the genitive stays its attribute (ἀγαθοῦ τινος: i, a).
    - **Noun or adjective** is decided by the sentence, an article alone does not decide it: αἴτιος is the adjective where it agrees with somebody or something, also ὁ αἴτιος "he who is responsible", also the neuter predicate of τί, τοῦτο, οὐδὲν ἄλλο, a clause or an infinitive (τούτου αἴτιόν ἐστιν ὅτι …): i. It is a noun where τὸ αἴτιον, τὰ αἴτια "the cause" is itself subject or object, with a predicate or attribute of its own, and agrees with nothing: the genitive is its attribute, **a** (all 49 places read again on 31 December 2026: `tools/stages/genitives_2026-12-31.tsv`, D).
    - **-πλάσιος** (διπλάσιος, πολλαπλάσιος …): the genitive that names the measure compared with is **d** (διπλάσια τῶν ὄντων, "twice what there is"; Smyth 1956 § 1432: multiplicatives take the genitive of comparison, page image read; LSJ s.v. διπλάσιος: as a comparative, with ἤ or genitive); the word is named in `tools/gen_comp.tsv`. A partitive (τῶν χρημάτων διπλάσια ἀπόδος, "of the money …") or possessor is not d.
    - ἐνδεής, ἔμπειρος, ἄπειρος in the comparative: the thing lacked or known is i, the person or thing surpassed is d (ἐμπειρότερος ἐμοῦ).
    - **τῷ ὄντι** "really": d, governed by nothing (all places read, 31 December 2026); not where the participle is a real dative (τὸ μὴ ὂν τῷ ὄντι συμπεπλέχθαι, Sph. 240c; ὑπάρχει τῷ ὄντι, Sph. 245d).
    - A genitive that depends on the adverb of an adjective with the genitive (ἀναξίως, ἐμπείρως, ἀπείρως, ἐνδεῶς, by the principle of ἀξίως): i, where the dependence is proved; the adverb keeps its own function (owner, 31 December 2026).
    - The **genitive of comparison** (σοφώτερος ἐμοῦ): **d**, also a participle with the article (τῶν εἰδότων); an article that stands for the whole group (τῶν παρὰ βασιλεῖ) keeps its t. The comparative on which it depends is named for every place in `tools/gen_comp.tsv` and on the card. Kept apart from it: the partitive with a superlative or comparative (ὁ πρεσβύτερος αὐτῶν), the genitive of price or measure, a genitive governed by a verb (διαφέρειν), noun or preposition, and one that is only understood from another clause. In the syntax handouts the same genitive is adv (the owner, 31 December 2026; `tools/handouts_roles.md`, `tools/handouts_role_fixes.tsv`); `tools/handouts_role_fixes.py` compares the two.
    - The **genitive of difference** with ἕτερος, ἄλλος "other than" (ἕτερον τοῦ ὄντος, ἄλλα τοῦ ἑνός, θάτερον τούτου): **i**, a case of its own beside the genitive of comparison, which keeps d with a comparative degree (owner, 31 December 2026: an agreement of this project about the function, as with other adjectives that govern a genitive). Judged in the sentence: a partitive with the same words ("another of these", ὁ ἕτερος αὐτῶν, οἱ ἄλλοι τῶν …) is no such genitive and stays a; a word that agrees with the genitive is its attribute, a; a genitive that a comparative in the same place governs stays d. ἕτερος and ἄλλος are not in `tools/gen_comp.tsv`. The places: `tools/stages/genitives_other_2026-12-31.tsv`.
    - The **genitive of difference** with διάφορος "different from" (διάφορα τῶν ἄλλων πόλεων, διάφορον τοῦ ὄντος): **i** too (owner, 1 January 2027). Not with διάφορος "at variance, hostile" (its complement is a dative), nor the partitive with the superlative, the genitive that depends on a neighbouring word (ἀρετῆς εἴδει διάφορον: on εἴδει) or on the noun τὸ διάφορον "the distinguishing mark": by its own function. All 23 places: `tools/stages/genitives_diaphoros_2027-01-01.tsv`.
    - **A participle with article after a preposition** (owner, 31 December 2026): preposition and article only collect the candidates. A participle used as a noun has the function of the whole group, the letter an ordinary noun would have there: circumstance **d** (ἐν τῷ παρόντι, ἐκ τῶν λεγομένων), governed complement **i** (by the rules in force: genitive and dative; an accusative complement **o**, as with every noun), a group that qualifies a noun **a** (ὁ περὶ τοῦ ὄντος λόγος), any other function by the sentence (n, s, S). A participle that only describes a noun of the group (ἐν τῷ παρόντι χρόνῳ) is a. **P** stays where the participle really is the verbal centre of a construction of its own; an object or adverb of its own does not make it one. The places: `tools/stages/participles_after_prepositions_2026-12-31.tsv`.
    - **πλησίον** after the article: with a noun expressed the group is an attribute, πλησίον **a** (τὰς πλησίον κώμας), also where it governs a genitive itself (τῇ πλησίον τοῦ Ὀλυμπίου οἰκίᾳ: preposition, a). Without a noun it has the member the noun would have (ὁ πλησίον s, τὸν πλησίον o, δεῖται τῶν πλησίον i). An article that belongs to another word makes no such group (τῷ πλησίον ἀλλήλων τεθῆναι: preposition, c; τῶν πλησίον τεταγμένων: d).
- Verbal adjectives: headword in -τέος, adjective (rule 13). κεῖμαι, κάθημαι and compounds: present. προσεῖπον, προσερῶ, προσερρήθην: headword προσλέγω, as λέγω for εἶπον. μεταμέλει: headword μεταμέλει.
- A finite verb is the predicate (p) of its clause, also ἔφη, φησί, εἶπον, οἶμαι, ὡς ἔοικε put between the words of a speech: the parenthesis is a short clause of its own, no particle (c); φάναι standing so in reported speech is P. Only a form that the text *names* as a word or a saying, with an article (τὸ ἦν, τὸ Γνῶθι σαυτόν, ἀντὶ τοῦ χαῖρε) or without (ὀνομάζομεν αὐτὸ κατέχεται), takes the member of a noun: s, S, n, o, d, or a in apposition (ταῦτα …, Γνῶθι σαυτόν, Prt. 343b). In a longer saying the first verb stands for the whole, the others keep p; a specimen sentence cited with its own subject (ἄνθρωπος μανθάνει) and a speech reported after a verb of saying keep p. In a subordinate clause cited with an article (τὸ “εἰ βούλει”, Prt. 331c) the verb stands for the whole. The places are listed in `tools/stages/finite_verbs/named.tsv` (AI review, two readers, 28 December 2026), and `tools/test_data.py` allows no other. Where both readers give the same code but call the place open, the code is set and the other possibility written in the reason; where they differ whether the form is named at all, p stays (Sph. 262c μανθάνει); where they differ only in the member, others read the place.
- **The participle with τυγχάνω, λανθάνω, φθάνω, διατελέω** (mark tygx; owner, 1 January 2027): the supplementary participle that makes the construction with the verb is **P** (in the handouts ipred), every coordinated one too, in whatever case it stands; its predicate noun or adjective is **n** (τυγχάνει ἄξιος ὤν: ὤν P, ἄξιος n). Decided by the construction, not by the verb near by: a participle that describes a noun is a, one used as a noun has the letter of the noun, a circumstantial one keeps P without the mark (τυγχάνω "obtain" with a genitive has no such participle; λανθάνειν ὡς … ὤν "as though he were", Sph. 234b). The mark holds all coordinated participles. All 721 places of the four verbs: `tools/stages/participles_tygchano_2027-01-01.tsv`; `tools/test_marks_rules.py`, point 10.
- Members: the accusative subject of an infinitive is S (also after κελεύω), its predicate n; the nominative subject of an infinitive or participle s; the predicate accusative beside an object ("call it good") n; the dative of the possessor i.
- Marks: a mark holds the infinitive or participle with its own subject and predicate, not its objects or genitives. **The participle of perc has member P** (owner, 31 December 2026; in the handouts ipred): it is the verbal core of what is perceived, known, found, shown or allowed to go on (περιορῶ); its subject and predicate have members of their own (subject S, o or i as the card had it: "I see him" and "I see that he" shade into each other; predicate n), and the words of the mark are the subject with article, agreeing attributes and close apposition, and the predicate, if they stand in the clause; a word that stands only in a neighbouring clause as the object of another verb is not named. Not perc: a participle used as a noun (member of the noun), one that only describes a noun (a), one of time, cause or manner, one with φαίνομαι, τυγχάνω, χαίρω, ἀνέχομαι, παύομαι, λαμβάνω "catch" (P). All 954 marks and 341 participles near such a verb without a mark were read by two AI readers, 70 by a third (`tools/stages/reading_2026-12-31`). perc is not only for the accusative: after verbs of hearing, perceiving and remembering that take the genitive, the person in the genitive and his participle carry it too (σου ἤκουον εὐχομένου, Smp. 4.55; εἰπόντος του ἀκούσας, Tht. 201c; παιδαρίου διαλεγομένου, Grg. 485b; Smyth 1956 § 2112 a for ἀκούω, πυνθάνομαι, read; for μέμνημαι no source was read that says so). perc also covers σύνοιδα with a person in the dative (or a thing spoken of as one: τοῖς … λόγοις … οὖσιν ἀλαζόσιν, Phd. 92d) and a participle that agrees with that dative: ἐμαυτῷ συνῄδη οὐδὲν ἐπισταμένῳ, Ap. 22c–d; συνίσασι Μελήτῳ ψευδομένῳ, Ap. 34b (owner, 28 December 2026; Smyth 1956 § 2108, read); each participle has its own mark, a word on the other side of a section cut is named all the same. Not perc: σύνοιδα with an object, with ὅτι, ὡς or an indirect question. perc covers the nominative too, when the participle says what the subject knows, perceives, learns, remembers or forgets **of himself** (ἴσθι ἀνόητος ὤν, An. 2.1.13; σύνοιδα ἐμαυτῷ σοφὸς ὤν, Ap. 21b; μέμνημαι ἀκούσας, Cyr. 1.6.6; owner, 28 December 2026; Smyth 1956 § 2089 a, 2108, read); its words are the predicate in the nominative (ἀνόητος, σοφὸς), or none; subject and ἐμαυτῷ belong to the verb. The function decides, not the neighbourhood: a participle of time, cause, manner or condition (ἀκούσας ἔγνω; παῖς ὢν μέμνημαι, Chrm. 156a) and an attributive one have no perc. perc covers, third, the participle with a **passive** verb of seeing, finding, detecting, proving, when it says what is seen, found or proved of the subject (ὀφθήσεται διώκων, Phdr. 239c; ἐλεγχθήσεται γελοῖος ὤν, Mem. 1.7.2; owner, 28 December 2026; Smyth 1956 § 2089, for finding § 2113, read). Its words are again only the predicate in the nominative; the subject belongs to the passive verb. The participle may agree with the predicate noun instead of the subject: τὸ ἥττω εἶναι ἑαυτοῦ ηὑρέθη ἀμαθία οὖσα, Prt. 359d, where the subject is the infinitive with its article; the mark names ἀμαθία. Not perc: a participle that only tells the occasion or the means of being caught or shown (ἐξ εὐνῆς ἁλίσκονται ἐξανιστάμενοι, Oec. 10.8; παρατιθέμενα δειχθῇ, Plt. 278b). Verbs of showing have perc for what is shown of another (ἐπιδεικνύοι ἑαυτὸν … ἐθέλοντα) and, by the same rule, for what someone shows of himself in the nominative (Smyth 1956 § 2089 a, 2106); no certain place of the latter was found, Phdr. 235a is open. δῆλος, φανερός, ἀόρατός εἰμι with a participle (Smyth 1956 § 2107) are not perc. unreal stands on the main verb with ἄν, its words are ἄν and εἰ. iter_opt, pot_opt, ei_opt, obl_opt stand on every optative of their kind, also on the second of two under one ἄν or εἰ. A governing word in another section is left out.

The headwords ἰδίᾳ, δημοσίᾳ, κοινῇ, πεζῇ, προῖκα, μακράν name the case they come from in their heading ("adv., dat. of ἴδιος"); the card says no more.
Every place of these expressions was read on December 23, 2026 (1,435 places, two AI readers for each change, 72 controls); `tools/test_cards.py` watches what a program can see. Nothing is changed by the spelling alone.

### 15b. Accusative with εἰς, πρός, ἐπί: adverbial or object (decided by the owner on 24 December 2026)

«Винительный с предлогами εἰς, πρός, ἐπί при выражении пространственного направления — обстоятельство. При выражении объекта, адресата или другого объектного отношения — дополнение. Решение зависит от контекста.»

- Direction in space (where to, towards what place): member **d** (made-up examples: εἰς τὴν πόλιν ἦλθεν, ἐπὶ τὸν ποταμὸν ἐπορεύοντο).
- The object, the person addressed or another relation of an object: member **o** (made-up example: πρὸς τὸν Σωκράτη ἔφη).
- The preposition alone decides nothing, nor does the verb alone: each place is read in its sentence. No program may set these members by rule.
- State on 24 December 2026: the texts have o in 1,207 places and d in 453. They have **not** been read again under this rule; that is a task of its own (TODO.md, row 35).

## 16. Sources: what counts as proof (decided by the owner on 24 December 2026; for every future work and publication)
**A reference recalled by an AI from memory is not a verified scholarly source.** A reference is verified only when the source was opened and the very paragraph or dictionary entry was read for the very form or rule.
Why: in the fourth audit of the paradigms 50 of 109 references to Smyth and 80 to LSJ, written from memory, were wrong or did not say what they were cited for.

Kept apart, and named by its own word in every table of evidence and report; the lower never stands for the higher:

| class | what it needs |
|---|---|
| attested in a text | author, work, place; the same verb or noun in the same cell (tense, mood, voice, person, number; case, gender). The same spelling in another cell or of another word proves nothing: κατακρύψαι is an infinitive and an optative |
| given by a dictionary or grammar | the entry or paragraph opened, and the form stands in it. An entry that has only the stem supports the model, not the form |
| made by a confirmed model | the model (paragraph read) and the principal part with its own proof; shown grey |
| known to a morphological analyser | Morpheus, Lemming: a program that makes forms by rule. It supports a form, it does not attest it; its silence is no proof of an error |
| unconfirmed proposal of an AI | said so; never entered as a decision with a source |

- In the tables of nouns each cell, each form in a cell, each case of the dual and each gender of a noun of two genders needs its own evidence (`tools/noun_evidence.py`; 25 December 2026): a neuter accusative does not attest the nominative, a nominative not the vocative. A source that does not tell the gender (παῖδες "common") proves the form, but neither the masculine nor the feminine.
- **Where a form is found and how sure its parse is are two questions** (owner, 25 December 2026). The noun tables show five states, each with a sign besides its colour, never a colour alone:

| state | sign on the page | what it needs |
|---|---|---|
| ancient text, parse checked | plain | a card of an ancient work of the site; a sentence of GLAUx annotated by hand; or a sentence of GLAUx read for this very claim (an AI's reading, recorded as such) |
| ancient text, automatic parse | dotted line | the tag of GLAUx only. It is no checked parse, and no reading is claimed |
| study book only | ochre, «уч.» / "tb." | Rouse, Cherny, Kühner, White: the sentence may be the author's own. Kept, never deleted, never called ancient |
| dictionary only | grey, «сл.» / "dict." | this very form stands in the entry; it says nothing of another form of the same cell |
| model | grey | the pattern. Absence from the texts at hand is no reason to remove or change a right form |

- A study book that quotes an identified ancient place counts as that ancient text only after comparison: Yanzina's phrases without ⚠, and the words in `tools/noun_quotations.tsv`. There the word itself and at least five words in a row with it must be the same in the named place, so the form is attested there even if the book shortened the rest of the sentence; a word in a part that the book changed stays with the book, and so does a stock phrase.
- A name and a common noun are two words (Κῦρος, κῦρος). A capital counts as that of a common noun only at the beginning of a sentence, a speech or a quotation. A namesake is the same name.
- **Adjectives** follow the same rule (`tools/adj_evidence.py`; 25 December 2026): evidence is for this lemma, form, gender, number, case and degree. The masculine and the feminine of an adjective of two endings are two claims, though the table has one column; a neuter in -ου, -ῳ, -ων, -οις proves no masculine; a comparative proves no positive and no superlative; a wrong tag of the corpus counts only when it is named with its ground (`tools/adj_degree_tags.tsv`). An adjective used as a noun is still the adjective, unless the site has a noun of its own for it. Where a noun of the site has the same form in the same cell (Βυζάντιον the city, μουσική the art), GLAUx counts only after reading: in more than half of such places it was the noun. Crasis, elision and dialect forms prove no full Attic form.
- **Dual** (nouns, adjectives, pronouns): nominative, accusative and vocative are one form, genitive and dative another, and a lost iota makes a dative singular look like a dual (ἔργω for ἔργῳ). So neither an automatic parse of GLAUx nor an unread card of the site proves a dual, in any case. A sentence that GLAUx has annotated by hand counts unless it was read and refused. Otherwise what counts is the place that was read, for the case and gender that its sentence shows, whatever the parse says (`tools/dual_read.tsv`, one line for each place with its ground). The evidence for one case is none for the other of the same form. A place that allows two cases proves neither. Each line names the very word (id of GLAUx), and a hand annotation that was read as another case is taken out alone.
- **Degrees of comparison** (`tools/degree_tables.py`, `tools/degrees.tsv`): every formation is a word with a table of its own; ἀμείνων, βελτίων, κρείττων all serve ἀγαθός, but no one of them is evidence for another, and each has its own meaning. Evidence is for this word, gender, number, case and degree. πρῶτος is the superlative of the defective set πρό, πρότερος, πρῶτος (Smyth 320, LSJ; the owner, 25 December 2026): every card of it says so, also where it means "first" and as the adverb πρῶτον; a positive is not made up, the meaning "first" stays. ὕστερος and ὕστατος are comparative and superlative of one set (Smyth 320) and two headwords, each found by itself in the lexicon, each with the way to the other. An elided form is matched only by a short vowel put back, φ θ χ only before a rough breathing (Smyth 124); a crasis only by its first word and the form it hides; a card whose form stands in no cell of its gender, number, case and degree gets no table called its own. GLAUx tags the adverbs ἧττον, κάλλιστα as neuters of the adjective: its neuter singular of a comparative and neuter plural of a superlative (nominative, accusative) prove nothing, the cards of the site, which keep the two apart (§15), do. Adverbs are listed without declension. A word that belongs to another lemma and also serves here (κρείττων of κρατύς for ἀγαθός) is shown with a note, on the authority of LSJ or Smyth 319, 320.
- **Open readings.** Where the sentence itself allows two analyses, "open" is the decision. It is kept with both arguments in `tools/open_readings.tsv`; closing a stage or a TODO row does not close the ambiguity.
- **Pronouns** follow the same rule (`tools/pron_evidence.py`; 25 December 2026). Where the source gives no gender, a pronoun of three genders has none proved; τις, τίς, οὔτις have one form for masculine and feminine, which the sources call common, and one mark for it; ἐγώ, σύ and the third person have no gender. σου proves no σοῦ and σοῦ no σου; an enclitic that lost its accent in the sentence is still the form of the table. ἡμῶν αὐτῶν, σφᾶς αὐτούς and the like count as the plural of the reflexive only where the sentence was read and is reflexive (Mem. 2.7.14 ὑμᾶς αὐτάς is "you yourselves"). ὅ τι in two words is ὅστις. ἔγωγε, οὑτοσί, μ’, ταῦτ’, κἀμοί, ταὐτά prove no full form. An empty cell stays empty.
- Another word of the same letters is another noun. Where LSJ has homonyms (`tools/noun_homonyms.tsv`) and the site has one entry, a word of GLAUx counts only after it was read for its meaning, whoever annotated its case: κόροι in Plato's Laws 794c are boys, not surfeits.
- A source that cannot be opened is reported as not accessible; the question stays open or BLOCKED. No paragraph number, page or entry is ever supplied by guess.
- A line that cites a source not opened says so («not opened»), or does not cite it.
- An OCR text of a page is read for finding, not for proof (§4, `references/textual-criticism.md`).
- Older references are not all looked up again for this rule; one that is used for a new decision is.

### 16a. Four kinds of check, each called by its own name (28 December 2026)
The table above says what proves a *form* or a *rule*. This one says what was *done* with a place of a text. A higher kind is never written where only a lower one took place, and one does not turn into another by being repeated.

| kind | what took place | how it is recorded | what it does not prove |
|---|---|---|---|
| automatic analysis | a program compared, counted or applied a rule: Morpheus, Lemming, GLAUx, the detectors, the tests | the report and receipt of the program | that anybody read the sentence |
| individual reading by an AI | an AI read this word in its sentence and gave its reason | the kept answer with the sheet it was shown (`card_read.py`), or the line of the correction with "AI" | that a grammar or dictionary says so. Two AI readers who agree are two readings, not a source |
| check against a named scholarly source | the page was opened for this very question; source, edition, paragraph, printed page and leaf are named | a line in `tools/refbooks/readings.tsv`, with what the source says of it: supports, against, partly, or **silent** | anything the paragraph does not say. A rule supports the class of construction; that this place belongs to the class remains a reading |
| check by a person | a named person looked and signed | only the person's own line: `tools/stages/human_signoff.tsv`, `tools/review_human.tsv` | more than the place and version he signed. An instruction or a permission of the owner is a decision, not a philological check |

- **Address, then open.** First the question (one word, one construction), then the source whose field it is (`python3 tools/refbooks.py find …`), then the paragraph. No reading through of books, no list of references collected in advance.
- **OCR finds, the page proves.** The text layer counts as proof only where `tools/refbooks/sources.tsv` calls it good.
- "Silent" and "against" are results and are written down like "supports". A source that contradicts a convention of the site opens a question for the owner (TODO.md); it changes nothing by itself.
- A paragraph number that stands in one source as a reference to another ("cf. Kühner-Gerth …") is not a reading of that other source.
- Editions number their paragraphs differently (Goodwin 1880 and 1900): the edition is always named.
- Nothing of a book goes into the repository: no file, scan, excerpt or OCR text, no link. Bibliography, paragraph, page and our own words only.

## 17. Historical translations: the first printed edition is the base (decided by the owner on 25 December 2026)
1. The base source of a historical translation (Fowler, Lamb, Brownson, Miller, Marchant, Todd, Karpov, Solovyov, Yanchevetsky …) is its **first printed edition**. Where the digital text follows a later printing, the difference is checked on the first edition. One exception, by the owner on 30 December 2026: Karpov, Gorg. 521b («Мидянином» → «мисийцем») was corrected after the second edition (1863), the first not being found; it stands for this place alone.
2. An obvious misprint, or an error that distorts the sense of the original, may be corrected in the text the site shows. The first edition's reading and the ground of the correction are then kept in a note to the reader under the section (`tools/tr_notes.tsv`) and in the register `tools/tr_editions.tsv`. A corrected text is never presented as a literal reproduction of the first edition.
3. Each such place is classed as one of five, and the class is named in the log and in the note:
   - **digital transcription**: the scan or file differs from the printed page;
   - **misprint of the printed edition**: the printer's fault, clear from the page itself or from the translator's usage elsewhere;
   - **error of the translator**: what the translator wrote does not render the Greek (a wrong name, a reversed sense);
   - **variant between editions**: printings of the same translation differ;
   - **editorial correction of Anagnosis**: the site shows a reading the first edition does not have.
   One place can be of two classes (a variant between editions that the site adopts is also an editorial correction of Anagnosis).
4. A change found in a later printing or edition is not taken over by itself. It is adopted only after its content is judged against the Greek and its legal status is considered; the ground recorded is the Greek, not the later printing.
5. **Bibliographic details are read on the image of the title page and of the imprint or reprint page** of the scan: translator, volume, publisher, year on the title page, and "first published … reprinted …". The name of a file, the title or date of an archive item and the catalogue metadata are not evidence: archive.org `plato01plat`, catalogued as 1914, and the file "Fowler 1914 LCL" are both the Harvard reprint of 2005. The register names the leaf of the title page that was read.
6. "Printed so" is said of the printing that was seen. That a reading is found in a later printing says nothing of when it first appeared; that is stated only where the printings between were seen.
7. Errors of the translator and misprints that are kept are recorded in `tools/tr_editions.tsv` too, with the decision "kept as printed".
8. **Proved errors are corrected; the language is not modernised and the translator's own style is not corrected.** A form that may be the translator's usage (an oath without the article, "by Dog"; an old spelling; an unusual turn) stays as printed unless a misprint is proved. A rendering that departs from the Greek because of the translator's interpretation is not rewritten: the words stay, and a note gives the Greek, a literal rendering and the difference (Sophist 261a). A plain slip of fact, such as a wrong name where the translator gives the right one elsewhere, is corrected with a note (Parmenides 136e).
9. A correction under this paragraph is made with `tools/tr_fix.py`, reason beginning "EDITORIAL §17:"; a fault of the digital copy keeps the reason "print:". `tr_fix.py` refuses a §17 correction unless `tools/tr_editions.tsv` has its line (the first edition with year, the reading quoted, page and scan leaf; the reading the site is to show; the class; the decision; the ground; the owner's decision) and `tools/tr_notes.tsv` a note under the section in English, Russian and Georgian (tested in `tools/test_fixes.py`, F26). The section is read again for its sense afterwards (`tools/tr_read.py`).

## A historical translation in modern spelling

Used for the Russian Crito and Apology (M. S. Solovyov, 1903; `tools/extract_solovyov1903.py`) and Cyropaedia (G. A. Yanchevetsky, 1878; every doubtful place read on the page, `tools/stages/evidence/cyropaedia/print_1878`). The old print is typed letter for letter and kept in the repository; the site shows it in modern spelling.
1. Only the spelling changes, by written rules in the program: the abolished letters, the endings -аго / -ыя / -ія, з before a voiceless letter in prefixes, words written together, apart or with a hyphen.
2. The words, their forms (*бывши*, *мыслию*, *научай*), their order and the punctuation stay as printed, odd commas too. No word is replaced by a modern one, even if the sentence would read more easily.
3. A misprint of the book is corrected only where what is printed is no word or no sentence, or one of a pair of quotation marks is missing; each is listed in the program (`MISPRINTS`).
4. A rule of spelling must not turn the sense round: 49d «ни в каком случае не правильно» is written apart, as the modern rule asks after «ни в каком случае»; written together it would say the opposite of the Greek.
5. A stress mark that tells two words apart (*что́*) is kept.
6. Names keep the translator's form (*Зевес*, *Артаваз* beside *Артабаз*, ѳ = ф: *Мифридат*); what is clearly printed stays even where the sense asks for another word (Cyr. 7.5.84 «возможна удача»), and is noted.
7. §17 goes before 2, 3 and 6: a proved error or misprint may be corrected by the owner's decision, with a note that gives what is printed (Cyr. 2.1.11, 5.2.1).
8. The page of the site names the edition, its pages and the scan. A text whose edition is not known is not shown under a translator's name.
