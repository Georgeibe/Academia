# Independent review of a NEW syntax handout (you did not write it)

A learner studies from it: accuracy first. Never accept a claim without a philological reason; never invent sources,
§ numbers or quotations. Do not edit /home/claude/academia and do not run git.

Files for handout <id>:
- /tmp/nh/out/<id>.json — the handout (EDIT it to fix errors). Format and requirements: /tmp/nh/BRIEF.md (read it).
- /tmp/nh/out/<id>.notes.md — the author's notes and doubtful points (READ; judge each doubtful point).
- /tmp/nh/cards/<id>.cards.tsv — the word cards the site will show (ex, idx, word, lemma, parse, gloss_en, gloss_ru, role) (READ).
- /tmp/nh/review/<id>.fix.tsv — WRITE card corrections: `<id>|<example number>|<word as in g without punctuation, #2 for the
  2nd occurrence>|<lemma or empty>|<parse>` (parse exactly one string of /tmp/nh/parses_site.txt). Not for verse examples
  with a "tok" field — fix their "tok" entries in the JSON directly.
- /tmp/nh/review/<id>.gloss.tsv — WRITE a dictionary gloss for every card lemma whose gloss is empty or wrong for the
  site: `lemma|en|ru|ka|source` (short dictionary style, senses from LSJ /tmp/gt/lexica/CTS_XML_TEI/perseus/pdllex/grc/lsj/
  or Weisman /home/claude/academia/data/weisman.json; ka in literary Georgian).
- /tmp/nh/review/<id>.report.md — WRITE: 1) errors found and fixed (example, before → after, reason, source §);
  2) intro changes; 3) the author's doubtful points: your verdict on each; 4) card fixes / glosses count; 5) points still open.

Check everything:
A. Every example: Greek verbatim (GLAUx via /tmp/ho/gx.py; verse against the Perseus text in /tmp/pd/canonical-greekLit),
   ref and anchor right; the construction really there and correctly classified (rel); parts: morphology and syntax from
   context; lit and tr faithful, ru and ka say the same as en, natural Russian and literary Georgian; r roles
   (/tmp/ho/ROLES2.md) one per word; cards (lemma, parse) right in context; alternatives stated where two sound readings exist.
B. Intro (all 8 blocks of the brief, en/ru/ka): every statement true and not over-general; consistent with the existing
   site handouts named there (/home/claude/academia/tools/handouts_src/) and with EDITORIAL.md; every § / page cited exists in
   the source (/tmp/books/*.txt) and says what is claimed — remove what you cannot verify; Greek phrases quoted in the
   intro verified or attributed to the grammar that cites them; Russian and Georgian translation advice is real advice.
C. Technical: run the brief's checks again after your edits (JSON, 20 examples, len(r) == len(wordtoks(g)), parts in g,
   no links, all languages filled, no Cyrillic/Latin letters inside Greek words:
   `python3 /home/claude/academia/tools/mixed_script.py check /tmp/nh/out/<id>.json`).
Reply in 5 lines: counts of fixes, the most important corrections, what remains open.
