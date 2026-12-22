# A06 — morphology
Procedure: DEVELOPMENT.md → "Folders" (Lemming/Morpheus check), "Token-level corrections", "Lemma corrections"; lemma rules: EDITORIAL.md.
1. `python3 tools/stages.py exec WORK A06` runs `morph_check.py` (Morpheus) and `lemming_six.py` + `lemming_six_flag.py` for this text (`LEMSIX_TEXTS`). Needs Morpheus and the Lemming database (`sources.json`); without them the stage is BLOCKED, not passed.
2. Items = every row of both reports (several hundred for a short dialogue). All of them, not a sample; work through them by section, in slices.
3. Each one is decided in its sentence (neighbouring sentences and dependencies where needed): lemma, part of speech, case, number incl. dual, gender, tense, voice, mood, person, participle, infinitive, degree, homonyms.
4. `fixed` → line in `tools/token_fixes.tsv` (`text|section|form[#n]||parse` — `#n` or the previous word selects the occurrence; check with `tools/token_select.py` that exactly one token is hit). `accepted` → the reason (convention, alternative analysis kept in `alt_context.tsv`, analyser error).
5. Then `apply_glosses.py` → `provenance.py` → `alt_forms.py` → `ptc_occ.py`.
A whole-text reading of every card is recorded in `tools/review_log.tsv` (procedure `ai`), never as human.
Do not "correct" a possible construction because it is rarer than the pattern: hyperbaton, ellipsis and the author's usage come first.
- Morpheus and Lemming cannot show a nominative / accusative (masculine / neuter) mix-up in forms spelt alike, nor an adverb parsed as adjective (ἧττον, βέλτιον): such a
  card stands in the list only when its lemma differs too. Do not report "case checked" for the rest of the text.
- A rebuilt Morpheus or a newer Lemming database has another hash than the pinned one. Accept it for the work in hand: `stages.py pin morpheus WORK`, `stages.py pin lemming_db WORK`, then
  `exec`. Equal results on other works (`sources.py compare`) prove nothing for this one.
- **Both analysers agreeing proves nothing**: of the cards corrected in the Anabasis most were in no list. For a full check every card is read in its sentence by two agents (`python3 tools/card_read.py pack DIR TEXT`, task: `tools/stages/trial_cards/BRIEF.md`;
  the open items of A06, A12 and `table_check.py` stand on the sheet, so nothing is read twice), a third decides where they differ, a sample with planted errors follows (`--key`). Figures and what stays open: `tools/stages/morphology_review_2026-12-23.md`.
- Conventions the readers must have (else half their findings are none): in that brief. A morphology skill was tried against it and brought nothing (same file).
- Classes that come back in every text: adverbial neuters (`test_cards.py`), nominative and accusative of neuters, ἄν = ἐάν, ethnics in -ιος as nouns, μύριοι and μυρίοι, members of the automatic parse, optatives without a mark, two spellings of one name as two headwords.
- Corrections of syntax marks of a treebank text: `tools/mark_fixes.tsv`, then `mark_fixes.py` (after `apply_glosses.py` and `roles.py`). Headings and parts of speech: `tools/heading_fixes.tsv`. Verb tables: `verbs/hand_groups.tsv` → `verbs/apply_hand.py` → `verbs/long_vowels.py` → `verbs/ptc_att.py` → `ptc_occ.py`.
