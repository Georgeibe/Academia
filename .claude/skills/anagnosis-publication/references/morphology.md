# A06 — morphology
Procedure: DEVELOPMENT.md → "Folders" (Lemming/Morpheus check), "Token-level corrections", "Lemma corrections"; lemma rules: EDITORIAL.md.
1. `python3 tools/eval/lemming_six.py` → `python3 tools/eval/lemming_six_flag.py`: keeps only differences that are not site conventions and not earlier individual decisions. Needs the Lemming database; without it the stage is BLOCKED, not passed.
2. Items = the flagged rows of the text (`text:section:index:form`). All of them, not a sample.
3. Each one is decided in its sentence (neighbouring sentences and dependencies where needed): lemma, part of speech, case, number incl. dual, gender, tense, voice, mood, person, participle, infinitive, degree, homonyms.
4. `fixed` → line in `tools/token_fixes.tsv` (`text|section|form[#n]||parse` — `#n` or the previous word selects the occurrence; check with `tools/token_select.py` that exactly one token is hit). `accepted` → the reason (convention, alternative analysis kept in `alt_context.tsv`, analyser error).
5. Then `apply_glosses.py` → `provenance.py` → `alt_forms.py` → `ptc_occ.py`.
A whole-text reading of every card is recorded in `tools/review_log.tsv` (procedure `ai`), never as human.
Do not "correct" a possible construction because it is rarer than the pattern: hyperbaton, ellipsis and the author's usage come first.
