# Instructions for continuing the syntax-handout review (Claude Duet)

Repository: github.com/Georgeibe/Academia (site: georgeibe.github.io/Academia), branch `wip-syntax-review`.
Owner: George (writes in Russian; reply to him in short Russian). Ask him only about genuinely disputed points.

## Goal
Bring the existing 46 syntax handouts (920 examples) to the best possible philological and technical quality. No new handouts.
Full spec of the task: `wip/review/SPEC_owner.md` (the owner's 9-point spec, in Russian); summary below.
1. Morphology: fix errors, check forms by context, not endings. Remarks from ChatGPT are never accepted without a philological reason.
2. Word cards: every Greek word must have a correct card (lemma, parse, gloss) — currently all 12,571 words have cards; check correctness.
3. Theory: see `wip/review/BRIEF.md` section B (aspect, NcI, genitive types, datives, negation, temporal vs causal, participles, optatives, prohibitions…).
4. Every example: verbatim quote, reference, accents, morphology, classification, literal and literary translation, en/ru/ka agree.
5. Functionality (already built on this branch, publish after the review): search, diagrams, deep links, offline, "also shows" field.
6. Internal links only — no links to Perseus/Scaife; for works not on the site keep a plain bibliographic reference.
7. Sources: Smyth, Goodwin (Greek Grammar; Moods and Tenses), Kühner–Gerth, Cambridge Grammar of Classical Greek, Yanzina, Штеле, Начальный курс. Never invent § numbers or quotations; CGCG and Штеле are copyrighted — cite, don't copy.
8. Tests: `python3 tools/test_handouts.py` must report FAIL: 0.
9. Final report as a Word file: errors found, fixes, rejected ChatGPT remarks with reasons, old vs new wording, justifications, sources, test results, open questions, list of commits.

## State (12 Dec 2026)
- Fully reviewed: gen_abs, opt_desid, relative, rel_attr (reports in `wip/review/<id>.report.md`).
- Review interrupted mid-way (re-check from the start, keep correct edits): gen_causae, gen_sep, dat_auct, dat_causae, dat_modi, ptc_subst, acc_abs, subj_delib, ad_sensum, negation, suppl_ptc, hoste.
- Not reviewed yet: the other 30 (see `tools/handouts_build.py`, list CATS).
- ChatGPT remarks still to judge: see BRIEF.md section C.

## How to work
- Sources of the handouts: `wip/handouts_src/<id>.json` (edit these). Per-handout brief: `wip/review/BRIEF.md` (paths there refer to /tmp/ho/out = wip/handouts_src, /tmp/rv = wip/review, /tmp/books = the grammars).
- Grammars as text files: the owner will provide them (they are on his Mac); Smyth online: grammars.alpheios.net/smyth. Greek texts: GLAUx treebank (github.com/alekkeersmaekers/glaux, `tools/handouts_gx.py` searches it).
- Card corrections go to `wip/review/<id>.fix.tsv`, then merged into `tools/handouts_token_fixes.tsv`.
- Economy rule from the owner: cheaper model (Sonnet) for mechanical checks (quotes vs corpus, references, en/ru/ka consistency, completeness); the strong model for morphology, syntax, theory and disputed points; at most 3–4 parallel agents; re-check the weak spots of agents' work yourself.
- Build and test: copy wip/handouts_src to a work dir, then `python3 tools/handouts_build.py <dir> && python3 tools/handouts_tokens.py && python3 tools/test_handouts.py` (handouts_tokens needs the GLAUx XML at /tmp/gt/glaux/xml; see tools/handouts_gx.py).
- Commits: separate logical commits; message ends with
  `Co-Authored-By: Claude <noreply@anthropic.com>`. Always `git pull --rebase` before pushing. Publish to `main` only after the review and tests pass (bump the `?v=` version in index.html/js as tools do).
- Report progress to George briefly; ask him before publishing to main.
