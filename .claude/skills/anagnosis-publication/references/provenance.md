# A09 — provenance
Meaning of `S`, `Q`, `AC`: DEVELOPMENT.md → "Provenance, alternatives, external checks".
- `Q` comes only from procedures carried out: `m` treebank, `i` the token's own line in `token_fixes.tsv` or a whole-text line in `tools/review_log.tsv`, `h` `tools/review_human.tsv`, `a` automatic, `d` disputed.
- `python3 tools/stages.py run WORK A09`: S and Q cover every word; `h` only with a `review_human.tsv` line; a text that is `i` throughout must have its `review_log.tsv` line; then `tools/test_provenance.py` (a fix marks exactly the token it corrected).
- AI is never recorded as a person, in the cards or in the stage journal.
- `Q` says only that an AI review was carried out. How far it went stands in `tools/stages/checks.tsv` (agents / main AI / sample / program / human, kept apart); the wording of `review_log.tsv` must not say more than the ledger.
