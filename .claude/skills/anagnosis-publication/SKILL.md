---
name: anagnosis-publication
description: Prepare, check and publish a text of the Anagnosis site (anagnosis.uk). Use for importing a new work, changing word cards or translations of an existing one, auditing a published work, hunting known error classes across the corpus, resuming an interrupted check, and every publication.
---

# Anagnosis: preparation, philological check, publication

The procedure itself lives in `DEVELOPMENT.md` and `EDITORIAL.md`; the tools live in `tools/`. This skill only says
**what must be done, in what order, and how it is proved**. Do not copy rules from those files here: link to them.

Two controls, both programs, neither of them a promise:
- `tools/check.sh` — regression tests of the whole site. Never weaken, skip or delete a test to make it pass.
- `tools/stages.py` — the stage journal of each text and the gate. `tools/publish.sh` synchronises with the remote
  first, then runs both on exactly the commit it pushes, and pushes nothing if either fails.

A status is never typed in. PARTIAL (A05 of the works published before the rule on reading): all proved but the reading for the sense, with the number of sections left; it is not a PASS.
 A stage is PASS only when the programs it names **were run by `stages.py`** over the whole
text as it is now (receipt: program and hash, command, source hashes, exit code, report hash, checked/expected),
every difference they reported has one decision made for the present state of the passage, and nothing the stage
depends on has changed since (data, program, the stage's rules, the pinned external source).
No source, no program, no report → BLOCKED. Say so; do not work around it.

## First step, always

```
python3 tools/stages.py status [WORK]     # what is PASS, what is stale, what comes next
python3 tools/sources.py status WORK      # new session: which sources of the stages are here, how to get the others
```

## No repeated work (permanent rule of the owner, Dec 22, 2026)

Look before each task, agents too (put this list into their brief):
1. tools: `ls tools`, `registry.json`, DEVELOPMENT.md. An existing program is extended; no second one for the same purpose;
2. what is done: `completed.tsv`, `checks.tsv`, `stages.py status`, `print_register.py`, `tr_read.py coverage`, `text_corrections.tsv`, `token_changes.tsv`, `error_classes.tsv`;
3. who is at it: `git fetch`, `git branch -r`, `git log origin/main..origin/BRANCH`; what other agents were given;
4. versions: data (fingerprints), programs, sources (`sources.py status WORK`).

A passage already read is read again only if (a) its text or the context that matters changed, (b) the algorithm changed and that affects its result,
(c) the evidence is not sufficient, (d) a contradiction was found, or (e) an independent second reading was ordered. Otherwise the earlier decision stands: `exec`
takes it over; proof kept in another journal is taken over by `tr_read.py import`, which compares the text. A new format of a journal annuls nothing.
The automatic tests always run. When a series is finished, add its line to `completed.tsv` (what, scope, result, evidence, what it does not cover).

Do not rely on the chat history: the journal (`tools/stages/journal/WORK.json`) and the evidence
(`tools/stages/evidence/WORK/`) are the memory. Work on the stage it names; read only the reference of that stage.

A full check of a work, and every task with several packages or agents: `references/coordination.md`.

## Modes (pick from the request; ask only if two fit)

| mode | when | what to do |
|---|---|---|
| FULL_IMPORT | a new work | add `WORK|profile|managed|` to `tools/stages/works.tsv` and its source files to `tools/stages/sources.json`, then stages A01 → A12 in order |
| UPDATE | cards, text or translation of a work changed | `status WORK` → for each stage it names: automatic → `run`; reviewed → `exec` again, decide what is open (decisions for unchanged passages stay valid), `record` |
| AUDIT | full re-check of a published (legacy) work | `exec WORK STAGE --full` for each stage; the work stays `legacy` until every stage is PASS |
| REGRESSION | hunt a known error class in the whole corpus | `references/regression.md` |
| RESUME | continue after a break | `status WORK`, continue at "next" (it names the next undecided items) |
| PUBLISH | only on the owner's explicit word | `references/publication.md` |

Without an explicit request to publish: prepare and check only.

**Legacy texts** (on the site before 2026-12-21) keep that state without a retrospective check, and no stage is
credited to them. But the gate compares their content with the baseline commit: as soon as a section, card,
translation or lemma changes, the stages that cover that part are required **for what changed** — `exec` lists exactly
the changed sections (`chg:…` items), each needs a decision with its reference; automatic stages are rerun.
A change of design or code touches no stage.

## Stages (details: the reference named in `status`; requirements: `tools/stages/registry.json`)

| stage | what | kind | programs that must run |
|---|---|---|---|
| A01 | import: site tokens against GLAUx, word by word | reviewed | built-in alignment (source `glaux`) |
| A02 | textual comparison; every difference read on the printed page | reviewed | `mtp_corpus_compare.py`, `burnet_compare.py`; profile `prose`: `print_compare.py`; judging a difference there: skill `anagnosis-prose-collation` |
| A03 | Burnet's critical signs | reviewed | `mtp_critical_signs.py` |
| A04 | sections / Stephanus pagination | automatic | built-in |
| A05 | translations: complete, words kept, speakers, cuts at the speeches, cuts by the sense, sense beside the Greek | reviewed | `speaker_check.py`, `speaker_align.py`, `tr_align.py --greek --dialogue` (after A02), built-in `cuts_read`; profile `prose`: `tr_align.py --greek`, built-in `tr_read` (every section read) |
| A06 | morphology: every difference from Morpheus and Lemming | reviewed | `morph_check.py`, `lemming_six.py` + `lemming_six_flag.py` |
| A07 | known error classes | automatic | `test_corpus.py`, `test_decisions.py` |
| A08 | new lemmas: headword, three languages, tables | reviewed | built-in list of lemmas found in no other text |
| A09 | provenance and review status | automatic | built-in + `test_provenance.py` |
| A10 | syntax marks, sentence members, preposition marks, idioms, other analyses | automatic | built-in + `test_data.py`, `test_alt_forms.py` |
| A11 | verb government and the paradigms the cards link to | automatic | built-in + `test_ptc.py`, `verbs/test_gen.py`, `apply_hand.py --check` |
| A12 | grammar detectors: lists of suspects, never corrections | reviewed | `detect_grammar.py` |

A work in several files (`anabasis-1` … `anabasis-7`) is one work: every stage runs over every file, item ids carry the
file name, section keys the book (`5:8.3`). A change of syntax marks, members, preposition marks, idioms or other
analyses makes A10 stale; a change of `data/gov.json` or of a paradigm table a card of the text links to makes A11
stale; a change of a card or a member makes A12 stale (`references/syntax.md`).

```
python3 tools/stages.py run WORK A04                      # automatic
python3 tools/stages.py exec WORK A02                     # reviewed: runs the programs, writes items + receipt
python3 tools/stages.py decide WORK A02 --id ID --verdict fixed --ref 'tools/text_corrections.tsv:WORK|52.1|…'
python3 tools/stages.py decide WORK A02 --match 'mtp:49a:*' --verdict accepted --note 'why our reading stands'
python3 tools/stages.py decide WORK A06 --file DECISIONS.tsv    # many at once: id, verdict, reference, note per line; all or nothing
python3 tools/stages.py record WORK A02
```
A work in several books can be run and read book by book: `exec WORK A02 --full --book 1`; the stage stays open until every book was run and
decided (`status` counts per book). `exec` does not repeat a run whose program, parser, inputs, source and data are unchanged: it takes the result
over and says so ("taken over"). That needs the reports of that run on disk, unchanged, or a stage recorded as PASS while they were there; what a
program depends on is declared in `registry.json` under `reuse`. `--fresh` repeats everything.

In both modes `exec` runs the stage's programs over the whole text. For a legacy text only the passages changed since
the baseline are kept for review, but the comparison itself has run: a missing source is BLOCKED, not "no changes".
`record` checks that the reports of that very run (except runs taken over from a recorded PASS) are still on disk with the hashes of the receipt: reports of an
older run, or edited ones, are refused (BLOCKED if missing, FAIL if changed) — run `exec` again.
Before opening a scan: `python3 tools/print_register.py WORK SECTION` (it may have been seen).
A reading confirmed on the image of a printed page gets a line in `tools/stages/print_checks.tsv` (edition, scan,
leaf, who looked); cite it with `--ref`. OCR text is not the page: it loses brackets (Crito 53c).
`fixed` needs `FILE:KEY` (KEY = the start of the line, at least its first word) naming the line that made the correction: it names this text and section, or,
in a table of a class (`lemma_merge.json`, `word_class.tsv`, `heading_fixes.tsv`, glosses, `verbs/`), the lemma or word of the item; a heading `# …` that stands
once in the file stands for the lines below it. If the next run still reports the item in the unchanged passage, it was not fixed: FAIL. A difference that is to
remain (GLAUx lacks a restored word) is `accepted`;
`accepted` needs the reason; one decision per item (`--replace` to change it). An unreadable scan or an open question
is `unresolved`: it blocks, and that is correct. Never mark it accepted to get past the gate. Read the items in
slices (`cut -f1,5 … | head`), never the whole list into the conversation. Program reports stay outside the repository
(`$ANAGNOSIS_OUT`): they may quote MTP text.

## Rules that are not negotiable

- **No reference from memory** (EDITORIAL.md §16). Cite a paragraph, entry, page or place only after opening it and reading the form or rule there; else write «not accessible» or «not opened». Never supply a number by guess.
  Keep apart: attested in a text (same cell) · given by a dictionary · made by a confirmed model · known to an analyser · unconfirmed AI proposal. Put this rule into the brief of every agent, and check a sample of the references it returns.
- Four kinds of check, never mixed (EDITORIAL.md §16a): program · AI reading · named source, page opened · person. A question for a grammar, dictionary or commentary: `references/library.md`.
- A check by Claude is `ai`. `human` exists only with the person's own line in `tools/stages/human_signoff.tsv`
  carrying the version code printed by `stages.py token WORK STAGE`; it stops being valid when the data or the
  decisions change. Claude never writes that line, nor `tools/review_human.tsv`. Never give a neighbouring or
  same-form word the status of the word that was checked: select the token with `tools/token_select.py` syntax.
- The Greek is changed only on textual grounds, recorded in `tools/text_corrections.tsv`; the print decides, not the
  majority of digital sources. If only an OCR of the print was read, say so in the note; a contradiction between the
  OCR and the digital texts is `unresolved` until the page image is seen.
- Burnet's [ ] and ⟨ ⟩ words are part of the text (EDITORIAL.md §12). The base of a new Plato text is the MTP text
  (`tools/mtp_base.py`), never the GLAUx text compared with it afterwards.
- Meanings of technical terms that hold for one work: `tools/text_glosses.tsv`; a philosophical work gets a trilingual
  glossary in `tools/plato_tr_notes/` BEFORE its cards are glossed and before it is translated.
- Historical translators' words are not changed, except a proved error corrected under EDITORIAL §17 (first printed edition as base; the first edition's reading in a note to the reader and in `tools/tr_editions.tsv`; no modernising, no correction of the translator's style); section cuts move, and each move is logged.
- MTP terms (DEVELOPMENT.md, "Modern Translation Project corpus"): Greek text only; no modern translations, no
  Sanskrit material, source archives never published whole; attribution kept.
- Not applicable is decided by the profile in `registry.json`, with its reason. Do not invent it for a single text.
- A new version of an external source is accepted deliberately (`stages.py pin SOURCE [WORK]`); the stages that used
  the old one go stale. A version is the hash of the whole content (`versions` in `sources.json`; `stages.py rehash` reads it again). Do not edit `sources.json`, the journal, receipts or item lists by hand.

## Three guards for every new dialogue

1. **Base of the text, before anything is imported.** A new Plato dialogue is built on the MTP text by `tools/mtp_base.py`; GLAUx gives
   tokens and first cards only. Declare the base in `tools/stages/text_base.tsv` before the export. A01 accepts `mtp` only with the
   receipt that `mtp_base.py` writes (`evidence/WORK/base.json`) and only if every section is still that text or has a correction line.
   "Built on GLAUx and compared with MTP" is `glaux`, and for a new dialogue A01 then fails (`references/import.md`).
2. **Other texts stay as they were.** After every build: `python3 tools/semdiff.py main --work WORK --strict`. It compares every published
   text by meaning (Greek, cards, translations, syntax, members, status) and the shared tables. An intended change is declared in
   `tools/stages/changes.tsv` with its reason; `tools/publish.sh` refuses any other.
   If words were inserted into a published text, semdiff can only say "length differs": `python3 tools/key_check.py main` proves that every
   other word kept its card, decisions, member, marks and status (also run by `publish.sh`; how to insert: DEVELOPMENT.md).
   A change of a published word is allowed only by its own line in `tools/stages/token_changes.tsv` (word, field, old value, new value,
   reason); there is no line for a whole text. `key_check.py main --propose` prints the missing lines; read each before giving a reason.
3. **Who checked what.** `tools/stages/checks.tsv`, one line per object and kind: `agents-full`, `main-full`, `sample`, `program`, `human`
   (`tools/checks.py` explains them and refuses "full" for a part). Write what was done, not what was planned: work the agents read and
   the main AI did not is `agents-full` alone; corrections re-read are not the cards re-read; a number is counted, never estimated.
   Reports to the owner use these words: `python3 tools/checks.py WORK`.

## Saving tokens without skipping checks

Waiting: `tools/wait_for.sh`, never a fixed `sleep` of minutes; do independent work meanwhile (`references/coordination.md`, "Waiting").

Programs first: comparisons, hashes and tests produce lists; the model reads only the rows of those lists, with the
sentence around them. Never print a data JSON or a whole diff file into the conversation: write to a file, look at
counts, then at slices. Cheaper models may do mechanical rows (quotation vs. corpus, references); philological
decisions (morphology, syntax, disputed readings) stay with the strong model. A design-only change needs `check.sh`
and the gate, not a new philological review: the gate goes stale only when the part of the data a stage describes changes.

## When a new kind of error turns up

`references/regression.md`: find the cause, search the corpus, fix the generator, add a test with positive and
negative cases, add the class to `tools/stages/error_classes.tsv`. One odd passage is not a rule.
