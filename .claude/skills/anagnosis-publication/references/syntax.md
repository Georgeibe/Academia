# Syntax, sentence members, government, paradigms, grammar detectors (A10–A12)

- **A10 (automatic).** Run after any change of `C` (syntax marks), `R` (sentence members), `PC` (case after a preposition), `I` (idioms), `AF`/`AP` (other analyses). It checks the structure (marks point at words of the text, known codes, members of the right length) and runs `test_data.py` and `test_alt_forms.py`. Rules live in `tools/syntax_review.tsv`, `prep_case_fixes.tsv`, `hortative.tsv`, `alt_context.tsv`, `role_fixes.tsv`.
- A wrong sentence member from the GLAUx tree is corrected in `tools/role_fixes.tsv` (`text|page.section|form#n|code|reason`), then `python3 tools/roles.py TEXT`. Never edit `R` in the data.
- `tools/alt_forms.py` must give the same output on every run (`test_alt_forms.py`). After it, the other analyses of every text may change: rerun A10 for the texts the gate names.
- **A11 (automatic).** Government (`data/gov.json`) and the tables the cards of this text link to (`nouns`, `adjs`, `ptc`, `prons`, `data/verbs/*`): well-formed, plus the participle and verb tests. A table changed for one lemma makes stale only the texts that have that lemma.
- **A12 (reviewed).** `tools/detect_grammar.py TEXT` lists suspects; it corrects nothing:
  - `ean_mood` — after ἐάν, ἐπειδάν, ὅταν, ὁπόταν, ἐπάν, ἤν, κἄν the next finite verb (within 10 words) is not subjunctive on its card;
  - `impf_aor` — a verb parsed imperfect or aorist whose form stands in both paradigms of its lemma (`data/verbs`); listed whatever the card says;
  - `voc` — the noun or adjective right after ὦ is not parsed vocative;
  - `case_role` — a noun without article whose case contradicts its sentence member: subject of a finite verb parsed accusative, or direct object parsed nominative (texts with GLAUx trees only);
  - `neut_pl` — a neuter plural nominative subject next to a 3rd person plural verb.
  Read each one in its sentence. Fix the card in `tools/token_fixes.tsv` or the member in `tools/role_fixes.tsv` (`fixed` + that line), or `accepted` with the reason. The detector does not see sentence or speaker boundaries: a hit across a full stop is a false alarm (Crito 44d–e), say so in the note.
- Alternative analyses that are both defensible stay on the card ("other analyses"); do not delete one to silence a detector.
