# Data sources and licences

The site's own code is GPL-3.0. That licence covers only the code. Every data source below keeps its own terms. Each entry was checked against the source's own licence file or README (December 2026). Where two statements disagree, both are given.

## Used in the site

| Resource | What the site takes | Licence (as stated by the source) |
|---|---|---|
| GLAUx corpus (A. Keersmaekers, KU Leuven), github.com/alekkeersmaekers/glaux | Greek text, lemmas, morphology and dependency trees of all Plato and Xenophon texts | Corpus "generally CC BY-SA 4.0"; per `metadata.txt` every text the site uses has SOURCE = Perseus, SOURCE_LICENSE = CC BY-SA 4.0 |
| Hand annotation inside GLAUx, per `metadata.txt` | Euthyphro: Perseus AGDT. Crito, Memorabilia: Pedalion. Apology (Plato), Symposium, Cyropaedia: Gorman. Phaedo, Alcibiades I, Hippias Major, Laches, Charmides, Ion, Protagoras, Meno, Gorgias, Phaedrus, Symposium (Plato), Theaetetus, Sophist, Statesman, Oeconomicus, Apology (Xen.), Anabasis: automatic (NA) | AGDT CC BY-SA 3.0; Pedalion CC BY-SA 4.0; Gorman — see next row |
| V. Gorman, Greek-Dependency-Trees (also merged directly for Anabasis I, III) | Hand trees and morphology | **Conflicting, version-dependent.** github.com/vgorman1/Greek-Dependency-Trees README (Dec 2026): CC BY-NC-SA 4.0, while the `TREEBANK LICENSE` file in the copy used here (commit d823e96, Aug 2022) is the CC BY-SA 4.0 text. The Perseids republication github.com/perseids-publications/gorman-trees: README says CC0 1.0 for the treebanks, GitHub's licence detection there shows CC BY-SA 4.0. The GLAUx README lists CC BY-NC-SA 4.0. Lemming leaves Gorman's data out as unclear. Which version the site's trees come from (directly and via GLAUx) is not documented by GLAUx; see the questions below. |
| Modern Translation Project — https://moderntranslationproject.com/plato/ | Corrected Greek texts of Plato (Burnet's Oxford edition, checked by that project against the printed pages), checked against the printed pages by that project. Permission from the project's editor (Dec 15, 2026) to use the Greek texts in Anagnosis: for new works it is the preferred source of the Greek text, compared with Perseus and GLAUx, divergences checked on the printed edition (word cards still come from GLAUx, aligned to it); for the texts published earlier it is used to find and correct errors, keeping the existing morphological and syntactic annotation: `tools/eval/mtp_corpus_compare.py` lists the differences, each one checked on the printed page before a correction (`tools/text_corrections.tsv`, source given); Burnet's critical signs (⟦ ⟧ deletions shown as [ ], ⟨ ⟩ additions) recorded in `tools/critical_signs.tsv`. The project's source files themselves are not in this repository. Their modern English translations, notes and audio are not used. | Greek text provided by the Modern Translation Project and used with permission. https://moderntranslationproject.com/plato/ — Modern Translation Project materials are not covered by this project's GPL-3.0 licence. Their modern translations and their Sanskrit materials are not used; the source archives are not published. |
| Perseus canonical-greekLit | Greek texts (Burnet's Plato, `perseus-grc2`: Stephanus sections, speaker labels and word-by-word check of the GLAUx text with `tools/burnet_compare.py`, not shipped) and English translations (`perseus-eng2`: Fowler — Euthyphro, Crito, Phaedo, Hippias Major, Phaedrus, Theaetetus, Sophist, Statesman; W. R. M. Lamb — Alcibiades I, Laches, Charmides, Ion, Protagoras, Meno, Gorgias, Symposium; Dakyns …) | CC BY-SA; credit the Perseus Digital Library with a link to perseus.tufts.edu; corrections to be offered to Perseus |
| Perseus LSJ (`lexica`) | `data/lsj.json` | CC BY-SA 4.0 (`license.md`) |
| GNTSP / Greek Study App (J. Jansen), github.com/claypotfrog/GNTSP | Base glosses database | Repository licence file: GPL-3.0. No separate data licence is stated. |
| ru.wikisource.org | Russian translations: V. N. Karpov (1863; Euthyphro, Phaedo, Alcibiades I, Hippias Major, Laches, Charmides, Ion, Protagoras, Meno, Gorgias, Phaedrus, Symposium; 1879: Theaetetus, Sophist, Statesman), M. S. Solovyov (Crito). Karpov's words are unchanged; where a Stephanus mark was missing, misnumbered on Wikisource (Grg. 499d, 526e; Prt. 312d; Phd. 89e, 102d; Alc. 118b; Phdr. 230b–e; Plt. 275e, whose mark "E." was not an anchor) placed a speech away from the Greek, or absent (Phd. 86d, 86e, 105c, 117d; Hp. Mai. 298c; Alc. 122e; Smp. 173d, 173e, 189b, 206e, 207d, 208d, 222c; Tht. 143a, and Lamb's Smp. 181b: split off at the nearest sentence), the section boundary was moved (logged in `tools/tr_section_moves.tsv`) | Public domain (translators died before 1956) |
| archive.org scans | Cherny, Kühner/Allen 1839, White 1896, Rouse, Goodwin & White 1894, Boise 1860 | Public domain (pre-1929 editions; Cherny per DEVELOPMENT.md) |
| L. Berdzenishvili | Georgian translation of Plato's Apology | Used with permission; not open-licensed |
| Experimental ru/ka translations, glosses, fixes | The project's own editorial work | Covered by the project's terms; not third-party data |
| Phrases for the lessons of E. V. Yanzina's textbook (`data/yanzina.json`) | Study text | The textbook is used only as an index (lesson, phrase number, reference); the Greek is from GLAUx / Perseus / First1K (CC BY-SA) and First1K Alciphron (Schepers 1905, public domain); also checked against Leutsch–Schneidewin (CPG I via First1K, II scan), Meineke FCG IV and Nauck TGF² scans, Kock via Stobaeus (Eulogikon text), the Eulogikon text of the Aesopic proverbs (Perry numbering) and Dickinson College Commentaries (Menander, Epitrepontes); all phrases of lessons 2–3 checked |
| Margin ornaments (`img/margins`: two vines, a bird) | Decoration of the reading pages | Original AI-generated artwork supplied by the project owner (package "Anagnosis — Living illuminated margins"); project's own, not third-party data |

## Evaluated (December 2026), not shipped

| Resource | Code | Data |
|---|---|---|
| Morpheus, github.com/perseids-tools/morpheus | LICENSE file: MPL 2.0 | Stem library in the same repository. The Ifthimos README argues that copyright ownership was never recorded, so no packager could validly license it. Use it only as a test oracle; do not ship its output. |
| Lemming (B. Crowell), bitbucket.org/ben-crowell/lemming | GPL-3.0 | Lemmatisation database CC BY-SA 3.0. It is built from Perseus (CC BY-SA) and others; PROIEL (BY-NC-SA) and Gorman are left out. |
| Lexika (B. Crowell), bitbucket.org/ben-crowell/lexika | GPL-3.0 | **Conflicting.** LICENSE: "Textual material is CC0". README: short glosses CC BY-SA. Lemming `lexical/README`: Crowell's own glosses CC BY-SA 4.0; verbatim LSJ, Cunliffe, White & Morgan glosses public domain; Wiktionary CC BY-SA 3.0. Treat the glosses as CC BY-SA. |
| Ifthimos (B. Crowell), bitbucket.org/ben-crowell/ifthimos | GPL-3.0 | — |
| shortdefs (H. Dik, Logeion), github.com/helmadik/shortdefs | — | **No licence file.** Based on the Perseus short definitions. The README asks for credit to Perseus and Logeion and for corrections to be reported. Do not import any of it until a licence is confirmed. |
| lightandmatter.com/greekware | — | Overview page only; it states no licences. The repositories above are authoritative. |

## Rules for this project
- GPL-3.0 applies to the site's code only. It does not extend to any data source above.
- CC BY-SA 3.0 data (Lemming database, Wiktionary glosses) is used as data with attribution. It is never mixed into GPL code.
- Nothing licensed NC enters the site without a decision. Until the Gorman question is settled, Gorman-derived trees are listed separately.

## Open questions for the authors
1. **V. Gorman:** Which licence applies to which release? The repository README says CC BY-NC-SA 4.0. The repository's `TREEBANK LICENSE` file at commit d823e96 (Aug 2022) has the CC BY-SA 4.0 text. Perseids' gorman-trees says CC0 1.0. Do these licences cover the morphology as well as the trees? Can a non-commercial educational site redistribute derived word cards from them?
2. **A. Keersmaekers (GLAUx):** Which Gorman release was merged into GLAUx 0059-002, 0032-004 and 0032-007, and under which licence? Do GLAUx's automatic analyses of Perseus texts carry CC BY-SA 4.0?
3. **B. Crowell (Lexika):** The LICENSE says "textual material is CC0", while the README and lemming/lexical/README say the glosses are CC BY-SA (3.0 or 4.0). Which applies to which release, especially the glosses in lemmatizer.sqlite?
4. **H. Dik (Logeion shortdefs):** Under what licence may the short definitions be reused?
5. **Morpheus maintainers (perseids-tools):** What is the basis of the MPL 2.0 grant? This matters because of the ownership question raised in the Ifthimos README.
6. **J. Jansen (GNTSP):** Does the GPL-3.0 licence file cover the glosses database or only the code?
