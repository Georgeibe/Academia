# A06 — morphology
Procedure: DEVELOPMENT.md → "Folders" (Lemming/Morpheus check), "Token-level corrections", "Lemma corrections"; lemma rules: EDITORIAL.md.
1. `python3 tools/stages.py exec WORK A06` runs `morph_check.py` (Morpheus) and `lemming_six.py` + `lemming_six_flag.py` for this text (`LEMSIX_TEXTS`). Needs Morpheus and the Lemming database (`sources.json`); without them the stage is BLOCKED, not passed.
2. Items = every row of both reports (several hundred for a short dialogue). All of them, not a sample; work through them by section, in slices.
3. Each one is decided in its sentence (neighbouring sentences and dependencies where needed): lemma, part of speech, case, number incl. dual, gender, tense, voice, mood, person, participle, infinitive, degree, homonyms.
4. `fixed` → line in `tools/token_fixes.tsv` (`text|section|form[#n]||parse` — `#n` or the previous word selects the occurrence; check with `tools/token_select.py` that exactly one token is hit). `accepted` → the reason (convention, alternative analysis kept in `alt_context.tsv`, analyser error).
5. Then `apply_glosses.py` → `provenance.py` → `alt_forms.py` → `ptc_occ.py`.
A whole-text reading of every card is recorded in `tools/review_log.tsv` (procedure `ai`), never as human.
Do not "correct" a possible construction because it is rarer than the pattern: hyperbaton, ellipsis and the author's usage come first.
- What the two analysers cannot show: a nominative / accusative (or masculine / neuter) mix-up in forms that are spelt alike, and an adverb parsed as adjective
  (ἧττον, βέλτιον). Such a card appears in the list only by accident, when its lemma differs too. So read the case of comparatives and neuters on
  the rows you have, and do not report "case checked" for the rest of the text.
- A rebuilt Morpheus or a newer Lemming database has another hash than the pinned one: `python3 tools/sources.py verify SOURCE`, not `pin`.
