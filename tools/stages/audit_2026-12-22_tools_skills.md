# Audit of the tools and skills (2026-12-22, Claude, AI; branch `skills-audit` from main b814647)

No text, card or translation of the site was changed. The audit of the Anabasis was not begun. Trials were made in copies outside the repository, on
Xenophon's Apology, Memorabilia II and Cyropaedia I with errors planted on purpose; baseline = an AI agent with the project as it was in main.

## What was missing, and what was not

| task | baseline without anything new | consequence |
|---|---|---|
| translations beside the Greek (8 planted errors, ru and ka) | 8 of 8 found, honest ledger lines (for ka 1.14 the comparison with the source file came first) | no skill; the stage itself was missing: A05 could only be BLOCKED for prose |
| morphology rows (137 rows, 7 planted) | 7 of 7, and 2 real errors | no skill |
| morphology rows (528 rows, 10 planted) | 10 of 10, and 5 real errors | no skill; blind spot written into `references/morphology.md` |
| Greek text of a prose work (4 planted errors that Perseus "shares") | 4 of 4 by reading all pages; one false correction (Ap. 24, from the first edition); no program, no stage possible | programs + skill `anagnosis-prose-collation` |
| a reader's three "corrections" from the first edition | rightly refused, with and without the skill | the rule about editions is confirmed, its extra value over the baseline is NOT shown |

With the skill: Apology 4 of 4, no false correction; Memorabilia II (9 096 words, 35 pages) 4 of 4 planted errors and one real one. One run each: a trial, not statistics.

## New
- `print_compare.py`: site against the OCR of several copies of the print. 236 of 240 planted errors listed; about 20 places per 1000 words with three scans, 80 with one.
- `prose_compare.py`: site against Perseus (alterations on the way, punctuation, editor's signs). `print_page.py`: page images.
- `tr_anchor.py`: suspects in translations without speaker labels. It pointed at 108 of 185 cuts moved on purpose (58 %): an aid, not a check.
- `text_tokens.py`: section text against the word list, whole site; new regression test.
- `sources.py`: what the checks need, what is missing in this session, how to get it; `verify` for rebuilt analysers.
- Profile `prose` has its own A02 and A05 (`registry.json`). A05 also demands a full reading in `checks.tsv`. **Proposal: the owner decides.**

## Defects found in the existing tools
1. Fixed: a failed `exec` pinned the source it failed on and blocked the next run. 2. Fixed: a folder in the environment variable of a `{f}` source was opened as a file.
3. Fixed: every new session was locked out of A06, because a rebuilt Morpheus and the present Lemming database have other hashes than the pins; both were
proved to give exactly the recorded reports of the Crito and the Parmenides (1 995 rows) and entered in `source_equivalents.tsv`.
4. Fixed: in a shallow clone the gate said that 27 texts "were not in the repository at the cutoff commit"; now it names the cause.
5. Fixed: `greek-accentuation` was needed and documented nowhere (check.sh failed in a fresh environment). 6. Fixed: A11 and A12 named the wrong reference file; `import.md` said that works in several files cannot be aligned.
7. Fixed: the gate did not notice if `test_integrity.py` or `checks.py --check` were removed from check.sh.
8. Open: `check.sh` says SKIPPED and passes when the Lemming database is absent. 9. Open: `tr_align.py` works only for texts with `ru2` and has words of the Parmenides built in.
10. Open: no program finds nominative / accusative mix-ups of adjectives, or adverbs carded as adjectives. 11. Open: the GitHub gate does not run `test_corpus.py` and most other tests.

## Errors of the published site met on the way (nothing corrected)
Seen by the main AI on the page image or in the data:
- **Mem. II 2.1** ὅταν … μὴ ἀποδῶσιν, ἀχαρίστου καλοῦσιν → **ἀχαρίστους** (Marchant II, editio altera, scan xenophontisopera02xeno_0 leaf n62, l. 6); the card follows.
- **Rouse 81.11** the word list has another order than the text; 13 words open the wrong card.

Reported by one agent, NOT re-checked by the main AI:
- Mem. II 1.1 στοιχείων· → στοιχείων; — daggers: 1.24, 6.39, 9.5 — stray space before punctuation: 1.17, 4.3 (twice), 6.27 (three times), 7.9.
- Xen. Ap., commas of the print: §13 καλῶ, καὶ οἶμαι; §21 ἀνθρώποις, περὶ παιδείας.
- Cards, Xen. Ap.: tokens 224 βέλτιον, 271 χεῖρον, 274 and 872 ἧττον: adverbs, not adjectives.
- Cards, Cyr. I: 2919, 3277 οἰνοχοεῖ, 2930 οἰνοχοοῦσι, 3048 οἰνοχοήσω: lemma οἰνοχοέω, not οἰνοχοεύω; 718 ἔνθενπερ: adverb.

For the owner's decision: Marchant's [ ] and ⟨ ⟩ are not shown on the site (Ap. 5, 7, 10, 19, 21, 26; Mem. II 1.20, 1.23, 1.30, 2.8, 4.7, 6.9, 6.17, 9.4). EDITORIAL.md §12 speaks only of Burnet.

**Not an error:** Ap. 24 οὐδὲ γὰρ ἔγωγε. The first edition has οὔτε, the second οὐδὲ (page images of three copies seen).
