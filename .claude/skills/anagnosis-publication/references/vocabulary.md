# A08 — vocabulary and paradigms
- `python3 tools/stages.py exec WORK A08` lists the lemmas found in no other text (entries with no token are leftovers: remove or complete them). For each: dictionary form, no wrong duplicate of an existing lemma (homonyms: EDITORIAL.md), meanings in en / ru / ka that fit the passages where it occurs.
- Meanings go to `tools/lemma_new.json` and the fix files (`gloss_en_fixes.json`, `gloss_ru_fixes.json`; one key per line), headings to `tools/glosses.tsv`.
- Tables: nouns/adjectives `data/nouns.json`, `data/adjs.json` (hand corrections `noun_manual_new.py`); verbs `tools/verbs/build_all.py`, then `tools/verbs/apply_hand.py`; participles: DEVELOPMENT.md → "Participle declensions". Forms that are not attested are shown greyed, never as if attested.
- The stage fails while any lemma that occurs in the text lacks a meaning in one of the three languages.
