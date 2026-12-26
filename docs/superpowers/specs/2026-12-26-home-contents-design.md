# Start page: contents list with ink icons — design

Approved by the owner in the conversation of December 26, 2026 (variant A, ink icons, Gorgias = an orator).

## Intent
The owner does not like the start page: the first screen is explanation, the Greek works are two taps away
(author, then work), and the works are shown as identical cards. The start page becomes a contents page:
every work is one tap away and has its own small picture.

## What the reader sees
- Tab "Texts": both authors on one page. For each author a heading (Greek name, name in the interface
  language, number of works) and a list of rows. A row is: icon, Greek title, title in the interface language,
  and on the right the extent — Stephanus range for Plato (`17a–42a`), number of books, chapters or sections for
  Xenophon (`7 books`, `9 chapters`, `34 sections`). The whole row is the link to the work.
- The step "choose an author first" is gone.
- Phone: one column. Wide screen: two columns, read down then across.
- The heading of the page is smaller and its text is one sentence. Of the other two, the one on tense colours
  already stands in "How to read"; the one on translations is moved there. "Continue reading", the two tabs and the tab "Study materials" stay as they are.
- Icons are line drawings in the colour of the text, so they follow the light and the dark theme.

## Rules
- Three interface languages (EN, RU, KA), with correct Russian plural forms.
- Exact Stephanus pagination: the range shown is checked against the data by a test.
- Each icon shows something the work itself says; the Greek words and the place are recorded and checked
  against the site's text by a test.
- A work without an icon of its own gets a neutral roll, so that adding a work never breaks the page.
- No publication: the work stays in branch `home-contents` until the owner asks.

## Non-goals
Icons for the study materials, the vase-painting icon styles, a live Greek line on the start page, changes to the reader.

## Approaches considered
1. **A, contents list (chosen).** All works at once, like the contents of a book. Fastest way to a work; grows well.
2. **B, live page.** The opening of the Apology as a working demonstration, authors as shelves. Explains the site
   best to a newcomer, but a returning reader scrolls past it every time.
3. **C, pottery.** Black band with a meander and red-figure medallions. Most character; departs from the quiet
   study edition and competes with the tense colours.
Icon styles considered: ink (chosen), red-figure medallions, black-figure tiles.

## Left to the builder
File layout, class names, the exact wide-screen breakpoint.
