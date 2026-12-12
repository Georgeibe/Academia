# Task: check the short construction explanations shown in the reading app

/tmp/sx/cxt.js holds `const CXT = {en, ru, ka}`; each `c.<code>` is [name, Latin term, explanation] for a construction (codes: aci, nci, gen_abs, acc_abs, tygx, perc, fut_ptc, art_inf, prin, hoste_inf, hoste_ind, pot_opt, unreal, an_inf, obl_opt, iter_opt, final_opt, ei_opt, wish_opt). They are shown to a learner when they tap a word in a text.

Check every explanation (en, ru, ka) for grammatical accuracy against Smyth's Greek Grammar (use https://grammars.alpheios.net/smyth/xhtml/smyth.html via WebFetch; Perseus may refuse), Goodwin 1879 (/tmp/ho/books/goodwin_1879_ocr.txt), Yanzina (/tmp/ho/books/yanzina.txt) and Начальный курс (/tmp/ho/books/nachalny_kurs_2.txt, nachalny_kurs_3.txt). Look for: wrong or over-categorical statements, misleading examples, wrong Latin terms, translations of examples that are wrong, Russian/Georgian that does not say the same as English, unnatural Russian/Georgian. Keep the texts short (one or two sentences, same style).

Write corrections as a JSON file /tmp/sx/cxt_fix.json: {"<lang>.<code>": [name, latin, explanation], ...} only for entries you change (full new triple). Do not edit any other file. Reply with: list of changed entries with a one-line reason each, and the Smyth/Goodwin §§ you relied on.
