# A07 and REGRESSION — known error classes
Register: `tools/stages/error_classes.tsv` (class, how it is detected, where its decisions are kept). Read it before hunting.
- `python3 tools/test_corpus.py --list /tmp/hits.tsv`: SURE patterns fail; SUSPECT patterns list places. A new SUSPECT place is either fixed (`token_fixes.tsv`) or, after reading it in context, added to `tools/test_corpus_reviewed.tsv`. Adding lines there in bulk without reading is a bypass, not a review.
- The register says for every class: detector, its limits, whether the hit must be read in context, where decisions are kept, the regression test, and — where there is no detector — the plan for one. No detector corrects a card by itself: ambiguous places go to review.
## A new systematic error
1. cause (generator, tagger, import, rule) 2. search the whole corpus with a script, counts first 3. fix the cause where there is one, else individual fixes 4. test in `test_corpus.py` (pattern) or `test_decisions.py` (individual decision) with a case that must fire and one that must not 5. confirm the test catches the old state 6. look at false hits 7. add the class to the register.
One passage is an individual decision (`test_decisions.py`), not a pattern.
