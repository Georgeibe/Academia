# Work in progress: philological review of the syntax handouts (paused 2026-12-12)

- `handouts_src/` — the handout sources (`/tmp/ho/out`), with the review edits made so far.
  Fully reviewed: gen_abs, opt_desid, relative, rel_attr. Partly reviewed (agents stopped mid-work): gen_causae, gen_sep, dat_auct, dat_causae, dat_modi, ptc_subst, acc_abs, subj_delib, ad_sensum, negation, suppl_ptc, hoste. Not yet reviewed: the other 30.
- `review/` — the review brief (BRIEF.md), card fixes `<id>.fix.tsv` (to be merged into tools/handouts_token_fixes.tsv), reports `<id>.report.md`, allowed parse strings, new glosses (already merged), construction-audit samples (`sx/`).
- `roles/` — the sentence-member role tables.
Resume: copy handouts_src to /tmp/ho/out, rerun the review for the remaining handouts, merge fix.tsv files, then `python3 tools/handouts_build.py /tmp/ho/out && python3 tools/handouts_tokens.py && python3 tools/test_handouts.py`.
Code in this branch not yet on main: handout search, diagrams (tools/handouts_schemas.py), deep links to sections, offline service worker (sw.js), "also shows" field, reflexive/reciprocal pronoun parses, οὐδέ/μηδέ lemma fix, tests (tools/test_handouts.py).
