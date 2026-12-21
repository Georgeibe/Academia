---
name: anagnosis-publication
description: Prepare, check and publish a text of the Anagnosis site (anagnosis.uk). Use for importing a new work, changing word cards or translations of an existing one, auditing a published work, hunting known error classes across the corpus, resuming an interrupted check, and every publication.
---

# Anagnosis: preparation, philological check, publication

The procedure itself lives in `DEVELOPMENT.md` and `EDITORIAL.md`; the tools live in `tools/`. This skill only says
**what must be done, in what order, and how it is proved**. Do not copy rules from those files here: link to them.

Two controls, both programs, neither of them a promise:
- `tools/check.sh` — regression tests of the whole site. Never weaken, skip or delete a test to make it pass.
- `tools/stages.py` — the stage journal of each text and the gate. `tools/publish.sh` runs both and refuses to publish
  if either fails. A status is never typed in: automatic stages get it from an exit code, reviewed stages from the
  items/decisions files (found = fixed + accepted + unresolved, unresolved must be 0).

## First step, always

```
python3 tools/stages.py status [WORK]     # what is PASS, what is stale, what comes next
```
Do not rely on the chat history: the journal (`tools/stages/journal/WORK.json`) and the evidence files
(`tools/stages/evidence/WORK/`) are the memory. Work on the stage it names; read only the reference of that stage.

## Modes (pick from the request; ask only if two fit)

| mode | when | what to do |
|---|---|---|
| FULL_IMPORT | a new work | add `WORK|profile|managed|` to `tools/stages/works.tsv`, then stages A01 → A09 in order |
| UPDATE | cards, text or translation of a work changed | `status WORK` → for each STALE stage: automatic → `run`; reviewed → `items WORK STAGE --changed`, decide the listed sections only, `record` |
| AUDIT | re-check of a published (legacy) work | same stages as FULL_IMPORT, filled as far as the sources allow; the work stays `legacy` until every stage is PASS |
| REGRESSION | hunt a known error class in the whole corpus | `references/regression.md` |
| RESUME | continue after a break | `status WORK`, continue at "next" (a reviewed stage shows the next undecided items) |
| PUBLISH | only on the owner's explicit word | `references/publication.md` |

Without an explicit request to publish: prepare and check only.

## Stages (details: the reference named in `status`; requirements: `tools/stages/registry.json`)

| stage | what | kind | proof |
|---|---|---|---|
| A01 | import, word-by-word alignment of base text and GLAUx | reviewed | every tokenisation mismatch decided |
| A02 | textual comparison; every difference read on the printed page | reviewed | diff list of the compare tools, each row decided, fixes in `text_corrections.tsv` |
| A03 | Burnet's critical signs | reviewed | rows of `critical_signs.tsv` |
| A04 | sections / Stephanus pagination | automatic | built-in check |
| A05 | translations and speakers | reviewed | `speaker_check.py` output; moves in `tr_section_moves.tsv` |
| A06 | morphology: every unexplained difference from Lemming/Morpheus | reviewed | flagged rows, fixes in `token_fixes.tsv` |
| A07 | known error classes | automatic | `test_corpus.py`, `test_decisions.py` |
| A08 | new lemmas: headword, three languages, tables | reviewed | list from `stages.py items WORK A08` |
| A09 | provenance and review status | automatic | built-in check + `test_provenance.py` |

Commands: `stages.py run WORK A04` (automatic) · `stages.py items WORK A08` then `stages.py record WORK A08` (reviewed).
Decisions file: `id<TAB>fixed|accepted|unresolved<TAB>reference<TAB>note` — `fixed` needs the reference to the
correction (file and line key), `accepted` needs the reason. An unreadable scan or an open question is `unresolved`:
it blocks, and that is correct. Never mark it accepted to get past the gate.

## Rules that are not negotiable

- A check by Claude is `ai`. `human` exists only with the person's own line in `tools/stages/human_signoff.tsv` /
  `tools/review_human.tsv`. Never give a neighbouring or same-form word the status of the word that was checked:
  select the token with `tools/token_select.py` syntax (`form#n`, previous word).
- The Greek is changed only on textual grounds, recorded in `tools/text_corrections.tsv`; the print decides, not the
  majority of digital sources. Historical translators' words are never changed; only section cuts move, and each move is logged.
- MTP terms (DEVELOPMENT.md, "Modern Translation Project corpus"): Greek text only; no modern translations, no
  Sanskrit material, source archives never published whole; attribution kept.
- Not applicable is decided by the profile in `registry.json`, with its reason. Do not invent it for a single text.

## Saving tokens without skipping checks

Programs first: comparisons, hashes and tests produce lists; the model reads only the rows of those lists, with the
sentence around them. Never print a data JSON or a whole diff file into the conversation: write to a file, look at
counts, then at slices. Cheaper models may do mechanical rows (quotation vs. corpus, references); philological
decisions (morphology, syntax, disputed readings) stay with the strong model. A design-only change needs `check.sh`
and the gate, not a new philological review: the gate goes stale only when the part of the data a stage describes changes.

## When a new kind of error turns up

`references/regression.md`: find the cause, search the corpus, fix the generator, add a test with positive and
negative cases, add the class to `tools/stages/error_classes.tsv`. One odd passage is not a rule.
