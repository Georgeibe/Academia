# Corrections from the sample check of 90 places (28 December 2026, branch sample-audit-corrections-1)

All readings are AI review; no person has checked them, and the Georgian waits for a native speaker. Register: `tools/stages/pending/sample_checks_90.tsv`.

## 1. Names
Every place of four names, 145, read by two readers apart (`tools/stages/sense_uses/names/`); same answer in all 145.

| name | bearer: places |
|---|---|
| Ἴων | the rhapsode of Ephesus 26 (Ion), the Ionians 8 |
| Γωβρύας | the Assyrian 84 (Cyropaedia), the Persian commander 1 (An. 1.7.12) |
| Ἀρίστιππος | of Cyrene 9 (Mem. 2.1, 3.8, Phd. 59c), the Thessalian 9 (Anabasis, Meno, White), open 1 (White 62.3, a sentence without context: both unsure) |
| Οὐρανία | the Muse 2 (Phdr. 259d, Smp. 187d), Aphrodite 5 |

The card shows the bearer who stands at the place and names the other. Headings corrected: τέττιξ, εἰκών, φοῖνιξ, Ἀρβάκης, ὕπαρ, βῆτα, θῆτα. Not changed: the spelling of a name on the card and in a translation (Севт / Севф), which needs a rule of the owner. The practice handouts keep the cards of an earlier day: `an` and `acc_ptc` still call the Assyrian Gobryas a Persian commander, `gen_mat` has the old heading of φοῖνιξ (TODO.md, row 56).

## 2. Finite verbs that were called particles
Program: every finite verb of the 40 texts with sentence members (54,222) whose code is not p: 154; and infinitives and participles coded c or without code: 10. All 164 read by two readers with 10 control words (10 of 10 right).
- 146 verbs c → p (φημί 134, οἴομαι 4, βούλομαι, λέγω, ἔοικα 2 each, ὁράω, εἰμί). 4 without code → p (ἔα Cri. 54d, Chrm. 163d, X. Smp. 6.8; εἴη Prm. 131b).
- Left: the four maxims of Chrm. 164d-165a (Γνῶθι, Σωφρόνει), which stand as nouns with an article or as an object.
- The same fault the other way round, shown by the two independent audits: verb forms the text only names, coded p. Two programs (a neuter article before a finite verb; quotation marks, words of naming) and two readers apart for each list (48 and 17 items with controls, `finite_verbs/named/`, `named2/`): 41 forms got the member of a noun (Prm. 141d-e, 142c-d, 152a-b, 163c; Tht. 143c, 152b, 164b, 185c, 196e; Sph. 262b, 264b; Prt. 331c, 343b, 346d-e; Chrm. 164d χαῖρε; Mem. 4.2.24 γνῶθι; Cyr. 3.3.59; Ion 536a κατέχεται). Places that one or both readers call open have the other code in the reason of their line. Sph. 262c (μανθάνει): the readers differ, p stays; Alc. I 124b γνῶθι stays p too: two readers had an apposition, a third the main verb of πειθόμενος and ὅτι, and his is the last word. All 45 forms: `finite_verbs/named.tsv`. A program finds such words only by their surroundings, so single ones may still be missing.
- The brief gave the readers the rule (a parenthesis is a clause of its own); their agreement shows how the rule is applied, not that it is right. The ground of the rule is the owner's decision of 27 December 2026.
- φάναι (Smp. 194c, Cyr. 8.2.19) and εἰρῆσθαι (X. Smp. 4.25) c → P; two infinitives (Prm. 131a, 157d) and three participles (Alc. I 104a, Phdr. 240e, Prm. 141d) got their code. Of two bracketed words of the Parmenides 164a ὄντος got a (same code from both, both unsure); 162a εἶναι stays without: the readers differ.
`tools/test_data.py` now fails for any finite verb that is no predicate and is not in the list `finite_verbs/named.tsv`.

A section loses the mark "read by AI" when a member in it changes. The 90 sections were therefore read again whole by a third reader each (six agents, about 8,000 words): all corrections kept but one (Alc. I 124b). His 108 further proposals, mostly missing syntax marks, are not part of this work and are not entered (TODO.md, row 57); the sections with such proposals stay without the mark: 437,511 words read by AI, before this branch 440,701. The marks of evidence in the tables of 11 adjectives, 12 nouns and some comparatives follow from this (attested form whose parse only a program gave).

## 3. Our translations
Seven corrections in five places (Grg. 501a ka; Tht. 158b ru, ka; Plt. 307e ru, ka; Prt. 361c, 310b ru). A second reader chose the new wording blind in all seven; the 18 sections touched were read again whole: 18 ok. One slip noted there and left for the next work on this text: Tht. 158c ru «То, о чём мы сейчас беседовали» → «Тому, о чём …».
The two errors of the Cyropaedia of 1878 (register 60-096, 60-097) are open again, with class, wording and note proposed (`tools/stages/pending/tr_errors_17.tsv`). The text is not changed: §17 asks for the owner's decision and the register of branch mtp-addendum-01.

## 4. Rules
EDITORIAL.md 15, 15 (reflexive, reciprocal, ὁ ἡ τό alone), 15a (parenthesis), 5 (the rule by voice holds for διαλέγω alone; every other verb by its place). No card was changed for the first of them.
