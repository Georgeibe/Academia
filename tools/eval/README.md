# Independent check of the site's analyses (December 2026)

Machine-readable results; the summary is in the chat report.

- `pilot.py` → `pilot_1000.tsv`: 1000 Plato/Xenophon tokens, seeded. 400 are random tokens from hand-annotated GLAUx sentences; 300 are hard forms from hand-annotated sentences; 300 are hard forms from automatic sentences. Each row has:
  - Academia's current card (`a_lem`, `a_parse`);
  - GLAUx's lemma and postag (`g_lem`, `g_tag`; `manual` = from AGDT, Pedalion or Gorman);
  - all Morpheus analyses of the form;
  - all lemma/postag pairs that the Lemming *database* has for the form (table `blt`; the Lemming program itself was not run);
  - the flags `lem_a_g`, `pos_a_g` and `morph_a_g` (Academia = GLAUx), and `a_in_*` / `g_in_*` (the analysis is among that tool's candidates; empty = the tool does not know the form).
- `pilot_verdicts.tsv`: an expert check, in context, of every flagged token plus 100 random tokens where all sources agreed. Columns: id, verdict (A_OK, A_WRONG, BOTH_POSSIBLE, CONVENTION, TOOL_GAP), error_type (LEMMA, POS, MORPH, CONTEXT), correct reading, note.
- `glosses_compare.py` → `glosses_compare.tsv`: every site headword with its English gloss beside the Logeion shortdefs and the Lexika glosses, plus the word overlap between them. `glosses_review_149.tsv`: an expert verdict on the 149 frequent headwords where the site's gloss shares no word with either source. Nothing was replaced.
- `lemming_six.py` → `lemming_six_flag.py` → `lemming_six_flagged.tsv`: every token of Laches, Charmides, Ion, Protagoras, Meno, Gorgias (71 832) compared with Lemming and Morpheus; 1338 tokens where neither tool has the site's analysis, of which 58 are individual decisions, 591 particle/adverb part-of-speech conventions, 651 lemma conventions (εἶπον under λέγω, βέλτιστος under ἀγαθός …); the remaining 38, and the 84 distinct lemma pairs behind the convention groups, were checked in context (AI review): 2 errors, both hidden in the convention groups, fixed (Charm. 159b οἷ, Ion 533e σιδηρίων); all others are site conventions or gaps in the tools.
- `verbs_vs_lemming.py` → `verbs_vs_lemming.tsv`: the site's finite verb forms (`*` = generated) that differ from the forms in Lemming's database (built with Ifthimos) for the same lemma and cell. `verbs_verdicts.tsv`: an expert verdict on a stratified sample of 300 of them.
