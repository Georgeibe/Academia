# Start page: contents list with ink icons — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** The tab "Texts" of the start page lists every work of both authors in one contents list, each row with an ink icon and its extent.

**Architecture:** Icons are drawn as path data in `tools/icons/glyphs.py` and built into `js/icons.js` (global `ICONS` and `icon(id)`), loaded before `js/app.js`. `library()` in `js/app.js` renders the list from `TEXTS`; the extent comes from two new static fields of `TEXTS` (`range`, `n`) that a test compares with the data. Styles live in `css/style.css`.

**Tech Stack:** plain JavaScript, CSS, Python 3 tools and tests, Python Playwright for the browser test. No build step on the site.

**Spec:** `docs/superpowers/specs/2026-12-26-home-contents-design.md`

## Global Constraints
- Branch `home-contents`; nothing is published, `tools/publish.sh` is not run.
- Interface languages EN, RU, KA; Russian plurals by the full rule (1 / 2–4 / 5+, 11–14).
- Stephanus range shown exactly as in the data: first and last section, en dash, e.g. `17a–42a`.
- Icons take `currentColor`; no colour is written into an icon.
- Text ids are letters only; icon ids equal text ids.
- `tools/test_data.py` requires every file named in `index.html` and `sw.js` to exist.

## Review Focus
- A work in `TEXTS` with no icon: the row shows the neutral roll, the page does not break (Task 2 browser test).
- A work that is not `ready`: row greyed, "Soon" in place of the extent (Task 2, by construction; no such work today).
- A long Greek title (`Ἀπολογία Σωκράτους [πρὸς τοὺς δικαστάς]`): the bracketed part is dropped in the list, nothing overflows at 360 px (Task 2 browser test).
- Russian counts 21, 22, 25, 11: `сочинение`, `сочинения`, `сочинений`, `сочинений` (Task 2 browser test of `plRu`).
- A saved `S.auth` from the old page in localStorage: ignored, both authors shown (Task 2 browser test).

---

### Task 1: Icons

**Files:**
- Create: `tools/icons/glyphs.py`, `tools/icons/build.py`, `tools/icons/subjects.tsv`, `js/icons.js` (generated)
- Test: `tools/test_library.py`

**Interfaces:**
- Produces: `js/icons.js` with `const ICONS = { <text id>: '<svg inner markup>', …, _roll: '…' }` and `const icon = id => '<svg class="ic" viewBox="0 0 64 64" aria-hidden="true">…</svg>'`. Path classes: none = outline, `d` = thin detail line, `s` = solid. `python3 tools/icons/build.py` writes the file, `--check` exits 1 if it is stale.
- `tools/icons/subjects.tsv`: `id <TAB> subject <TAB> Greek words <TAB> reference`, one line per icon.

- [ ] **Step 1: failing test** `tools/test_library.py`: (a) `build.py --check` passes; (b) every non-study text of `TEXTS` has a line in `subjects.tsv` and a key in `ICONS` (a missing one is reported as a note, not a failure); no key or line for an id that is not a text; (c) for every line of `subjects.tsv` the Greek words stand in that work's data at that reference.
- [ ] **Step 2:** run `python3 tools/test_library.py`, expect failure (no files).
- [ ] **Step 3:** write the glyphs (24 works and the roll), the builder and `subjects.tsv`; run the builder.
- [ ] **Step 4:** run the test, expect pass. Commit.

### Task 2: Contents list

**Files:**
- Modify: `js/app.js` (`TEXTS`: `range` for Stephanus texts, `n` for one-file Xenophon works; `T.*.units`; `plRu`; `extent(x)`; `toc()`; `library()`; remove `authShelf`, `curAuth`, the `[data-auth]` handler, `AUTHX.*.all`), `css/style.css` (`.toc…`, `.ic`; remove `.authb`, `.authback`), `index.html` and `sw.js` (`js/icons.js`)
- Test: `tools/test_library.py` (static part), `tools/test_browser.py` (function `library_page`)

**Interfaces:**
- Consumes: `icon(id)` from Task 1.
- Produces: `extent(x) -> string`: `x.range` for a Stephanus text; `t().units.book(nBooks(x))` for a work in books; `t().units[x.unit.en.toLowerCase()](x.n)` for a one-file work.

- [ ] **Step 1: failing tests.** Static: every Stephanus text has `range` equal to first–last section of its data; every one-file `section` text has `n` equal to its number of chapters (or sections, when it has one chapter); the failure message prints the value to add. Browser, phone 390×844 and desktop 1280×800: the list has one row per non-study text; every row has an `svg.ic` and a non-empty extent; `Ἀπολογία Σωκράτους` of Xenophon shows no bracket; RU extents `7 книг`, `4 книги`, `34 параграфа`, `21 глава`; no horizontal overflow at 360 px; two columns at 1280 px; with `S.auth = 'Plato'` saved both authors show; a click on the first row opens `#apology`; the tab "Study materials" still shows its cards; no JavaScript error.
- [ ] **Step 2:** run both, expect failure.
- [ ] **Step 3:** implement.
- [ ] **Step 4:** run `python3 tools/test_library.py`, `python3 tools/test_data.py`, and the library part of the browser test; expect pass. Commit.

### Task 3: Record and whole check

**Files:**
- Modify: `DEVELOPMENT.md` (section "Start page: contents and icons"), `tools/check.sh` (line for `tools/test_library.py`)

- [ ] **Step 1:** add the section and the check line.
- [ ] **Step 2:** run `tools/check.sh`; every check that passed on `main` passes here. Commit and push the branch.
