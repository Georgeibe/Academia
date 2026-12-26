"""The icons of the works on the start page, drawn as path data on a 64x64 grid.

Each icon shows something the work itself says; what, with the Greek words and the place, stands in subjects.tsv
(tools/test_library.py reads it against the site's text). tools/icons/build.py turns this file into js/icons.js.

An icon is a list of (kind, path[, transform]):
  fill   a closed shape of the figure          drawn as an outline
  line   a line of the figure                  drawn as an outline
  cut    a line of detail inside a shape       drawn thinner (class d)
  solid  a small shape that is always filled   drawn filled (class s)
  hole   a dot inside a shape (an eye, a hole) drawn filled (class s)
The difference between fill and line, and between solid and hole, matters only if the icons are ever drawn as
silhouettes (dark figure with light detail); for the line drawings of the site each pair looks the same.
To add an icon: G['<text id>'] = [...] here, a line in subjects.tsv (reading texts only), then python3 tools/icons/build.py.
The study materials share one book, book(...), with a different sign on the cover.
"""
import math
def C(cx, cy, r):  # circle as path
    return f"M{cx-r:.2f} {cy:.2f}a{r} {r} 0 1 0 {2*r} 0a{r} {r} 0 1 0 {-2*r} 0Z"
def E(cx, cy, rx, ry, rot=0):
    d = f"M{-rx} 0a{rx} {ry} 0 1 0 {2*rx} 0a{rx} {ry} 0 1 0 {-2*rx} 0Z"
    return (d, f"translate({cx} {cy}) rotate({rot})")
G = {}

# 1 Apology — the gadfly (μύωψ, 30e)
G['apology'] = [
 ('fill', "M29.5 25C17 19 6 26 7 39C17 41 27 35 30.5 28Z"),
 ('fill', "M34.5 25C47 19 58 26 57 39C47 41 37 35 33.5 28Z"),
 ('fill', "M32 27C37 27 39 33 38.5 40C38 48 35.5 55 32 57C28.5 55 26 48 25.5 40C25 33 27 27 32 27Z"),
 ('fill', C(32, 22.5, 5.6)),
 ('fill', "M27 14.5C27 11 29.5 9.5 32 9.5C34.5 9.5 37 11 37 14.5C37 17 35 18.3 32 18.3C29 18.3 27 17 27 14.5Z"),
 ('cut', "M26.3 36.5H37.7M25.8 42H38.2M26.8 47.5H37.2M28.8 52.5H35.2"),
 ('cut', "M27.5 27.5C20 26 13 29 9.5 36M36.5 27.5C44 26 51 29 54.5 36"),
 ('line', "M29.5 10.5L26 5.5M34.5 10.5L38 5.5"),
 ('line', "M27 21L20 17M37 21L44 17M26.5 44L19 50M37.5 44L45 50"),
]
# 2 Euthyphro — the King's Stoa (ἡ τοῦ βασιλέως στοά, 2a)
G['euthyphro'] = [
 ('fill', "M7 20L32 8L57 20V24H7Z"),
 ('fill', "M12 27H21L19.6 30.5V46.5L21 50H12L13.4 46.5V30.5Z"),
 ('fill', "M27.5 27H36.5L35.1 30.5V46.5L36.5 50H27.5L28.9 46.5V30.5Z"),
 ('fill', "M43 27H52L50.6 30.5V46.5L52 50H43L44.4 46.5V30.5Z"),
 ('fill', "M7 52.5H57V57H7Z"),
 ('cut', "M16.5 31.5V46M32 31.5V46M47.5 31.5V46"),
 ('cut', "M14 20.5H50"),
]
# 3 Crito — the ship from Delos (τὸ πλοῖον ἐκ Δήλου, 43c)
G['crito'] = [
 ('fill', "M3.5 29.5L10 35H45.5C50.5 35 53.5 31 53.5 24.5C53.5 21.5 52.5 19.5 50.5 18.5C56.5 18 60 23 59 29.5C57.5 39.5 49 47 33 47C19 47 8.5 43 3.5 29.5Z"),
 ('fill', "M17 9H43C45 15 45 21 43 26.5H17C15 21 15 15 17 9Z"),
 ('line', "M30 4.5V35"),
 ('cut', "M16.2 14.8H43.8M16.2 20.6H43.8"),
 ('hole', C(12.5, 38.5, 1.7)),
 ('cut', "M19 40.5H50"),
 ('line', "M4 55.5q4.67 -5 9.33 0t9.33 0t9.33 0t9.33 0t9.33 0t9.33 0"),
]
# 4 Phaedo — the cup (ἐν κύλικι, 117a)
G['phaedo'] = [
 ('fill', "M9 21H55C54 31.5 46 37.5 35 38.3V47.5L44.5 51V54.5H19.5V51L29 47.5V38.3C18 37.5 10 31.5 9 21Z"),
 ('line', "M10.5 24.5C3.5 22.5 2.5 31 11.5 31.2M53.5 24.5C60.5 22.5 61.5 31 52.5 31.2"),
 ('cut', "M11 25.5H53"),
 ('cut', "M29.5 43H34.5"),
]
# 5 Alcibiades I — the eye that sees itself in an eye (133a)
G['alcibiades'] = [
 ('fill', "M4 33C14 18.5 50 18.5 60 33C50 47.5 14 47.5 4 33Z"),
 ('cut', C(32, 33, 10.2)),
 ('hole', C(32, 33, 4.6)),
 ('line', "M9 20.5C20 9.5 44 9.5 55 20.5"),
]
# 6 Hippias Major — the pot and the fig-wood ladle (χύτρα, τορύνη, 288c–290d)
G['hippiasmajor'] = [
 ('fill', "M15 23H49V28C56 32.5 57 45 47.5 54H16.5C7 45 8 32.5 15 28Z"),
 ('line', "M11.5 33.5C4.5 32.5 4.5 41.5 10.5 41.5M52.5 33.5C59.5 32.5 59.5 41.5 53.5 41.5"),
 ('cut', "M15.5 28H48.5"),
 ('cut', "M10.5 39H53.5"),
 ('line', "M37 21L46.5 6.5"),
 ('solid',) + E(47.6, 5.2, 3.3, 2.2, -57),
]
# 7 Laches — fighting in armour (ἐν ὅπλοις μάχεσθαι, 181c)
G['laches'] = [
 ('fill', C(25.5, 34, 19.5)),
 ('cut', C(25.5, 34, 15.3)),
 ('hole', C(25.5, 34, 4.2)),
 ('line', "M53 17V59"),
 ('solid', "M53 4C56.3 8.5 56.5 13 54.3 18H51.7C49.5 13 49.7 8.5 53 4Z"),
]
# 8 Charmides — the leaf for the headache (φύλλον τι, 155e)
G['charmides'] = [
 ('fill', "M33 5C48 15 50.5 36 33 51.5C15.5 36 18 15 33 5Z", "rotate(18 32 32)"),
 ('cut', "M33 10V48M33 20.5L26 16M33 20.5L40 16M33 29L23.5 23.5M33 29L42.5 23.5M33 37.5L25 33M33 37.5L41 33", "rotate(18 32 32)"),
 ('line', "M33 51.5C33 55 32 58 30 60.5", "rotate(18 32 32)"),
]
# 9 Ion — the Heraclean stone and its rings (533d–e)
G['ion'] = [
 ('fill', "M15.5 13.5C16 7.5 24 3.5 32.5 4.5C41.5 3.8 49.5 8 49.5 14.5C49.5 20 44.5 23.8 38 23.8H26.5C20 23.8 15 19.5 15.5 13.5Z"),
 ('cut', "M21 10.5L28 14.5L37.5 9.5M28 14.5L30 20.5M41.5 15L44.5 12.5"),
 ('line', C(32, 30.6, 6.3)),
 ('line', C(32, 41, 6.3)),
 ('line', C(32, 51.4, 6.3)),
]
# 10 Protagoras — the stolen fire (σὺν πυρί, 321d)
G['protagoras'] = [
 ('fill', "M31.5 4C33 11 41.5 15.5 42.5 25C43.2 32 38.5 37.5 32 37.5C25.5 37.5 20.8 32.5 21.5 26C22 21 25 18.5 26 14C28.5 16 29.5 18 29.6 21C31.5 16.5 32.5 10.5 31.5 4Z"),
 ('cut', "M32 23.5C35 27 35.5 31 32 34.5C28.5 31 29 27 32 23.5Z"),
 ('fill', "M27.3 40.5H36.7L35 60H29Z"),
 ('cut', "M28 47H36M28.6 53.5H35.4"),
]
# 11 Meno — the doubled square (82b–85b)
G['meno'] = [
 ('line', "M9 9H55V55H9Z"),
 ('fill', "M32 9L55 32L32 55L9 32Z"),
 ('cut', "M32 9V55M9 32H55"),
]
# 12 Gorgias — the orator (ῥήτορα ἄρα χρή σε καλεῖν; 449a): a speaker on the platform, arm raised
G['gorgias'] = [
 ('fill', C(27.6, 10.8, 5.8)),
 ('fill', "M22 21C20 30 19.2 41 18.6 50.5H39.6C39.2 42 38.6 35 37.6 29.5L47.2 25.2L52.6 10.2L48.2 8.6L43.8 20.2L35.2 19.6C31 18.8 26 19.4 22 21Z"),
 ('cut', "M37.4 29.6C32 30.6 26 27.2 22.8 22.6"),
 ('cut', "M24.8 34.2L23.2 48.4M30 35.4L29.6 48.4M35.2 34.8L36.2 48.4"),
 ('fill', "M11 53.4H47V60H11Z"),
]
# 13 Phaedrus — the winged team (ὑπόπτερον ζεῦγος, 246a)
G['phaedrus'] = [
 ('fill', "M6 44C6 24 24 10 58 9C56.5 17 51 23 43.5 26C48.5 26 52.5 27 55 29.5C49.5 36 42 38.8 35 38.5C38.5 39.8 41 41.5 42.5 44C32 50.5 15 51 6 44Z"),
 ('cut', "M11 42.5C16 30 29 19.5 50 14"),
 ('cut', "M16 45C22 37.5 32 31.5 46.5 29"),
 ('cut', "M23 46.5C27.5 43.5 32 42 37.5 41.5"),
]
# 14 Symposium (Plato) — the ivy wreath and ribbons (212e)
def wreath():
    R, cx, cy = 16.5, 32, 27
    out = [('line', f"M{cx-4.2} {cy-R+0.6}A{R} {R} 0 1 0 {cx+4.2} {cy-R+0.6}")]
    leaf = "M0 0C-3.4 -2 -3.6 -6.6 0 -9.6C3.6 -6.6 3.4 -2 0 0Z"
    for k, a in enumerate([24, 48, 72, 96, 120, 144, 166]):
        for s in (1, -1):
            ang = math.radians(s * a)            # measured from the bottom of the ring
            x = cx + R * math.sin(ang); y = cy + R * math.cos(ang)
            tang = -math.degrees(ang) + s * 90     # direction of travel up the branch
            splay = (26 if k % 2 == 0 else -30) * s
            out.append(('fill', leaf, f"translate({x:.2f} {y:.2f}) rotate({tang + splay:.1f})"))
    out.append(('line', "M30 43.5C29 50 25.5 54.5 20 58.5M34 43.5C35 50 38.5 54.5 44 58.5"))
    out.append(('solid', C(32, 43.6, 2.7)))
    return out
G['psymposium'] = wreath()
# 15 Theaetetus — the block of wax (κήρινον ἐκμαγεῖον, 191c)
G['theaetetus'] = [
 ('fill', "M7 13H43V53H7Z"),
 ('cut', "M11.5 17.5H38.5V48.5H11.5Z"),
 ('cut', "M16 25H34M16 31.5H34M16 38H27"),
 ('line', "M50.5 54L57 13"),
 ('solid', "M54.4 9.2L60.4 10.2L59.4 14.6L53.6 13.6Z"),
]
# 16 Sophist — the angler (ἀσπαλιευτής, 218e)
G['sophist'] = [
 ('line', "M43 4V27.5A7 7 0 0 1 29 27.5V24.5"),
 ('line', "M29 24.5L33 28.5"),
 ('fill', "M6 46.5C15 37.5 34 37.5 44.5 46.5C34 55.5 15 55.5 6 46.5Z"),
 ('fill', "M43 46.5L57.5 38.5C55.5 43.8 55.5 49.2 57.5 54.5Z"),
 ('hole', C(14.5, 45, 1.6)),
 ('cut', "M21.5 41C24.5 44.5 24.5 48.5 21.5 52"),
]
# 17 Statesman — weaving (ὑφαντική, 279b)
G['statesman'] = [
 ('fill', "M5 7H59V12.5H5Z"),
 ('line', "M10.5 12.5V58M53.5 12.5V58"),
 ('fill', "M16 12.5H48V25.5H16Z"),
 ('cut', "M16 19l4 -3.4l4 3.4l4 -3.4l4 3.4l4 -3.4l4 3.4l4 -3.4l4 3.4"),
 ('line', "M19 25.5V47M25.5 25.5V47M32 25.5V47M38.5 25.5V47M45 25.5V47"),
 ('line', "M13 35H51"),
 ('solid', C(19, 50.5, 2.8)), ('solid', C(25.5, 50.5, 2.8)), ('solid', C(32, 50.5, 2.8)), ('solid', C(38.5, 50.5, 2.8)), ('solid', C(45, 50.5, 2.8)),
]
# 18 Parmenides — the One (εἰ ἕν ἐστιν, 137c)
G['parmenides'] = [
 ('fill', "M32 7A25 25 0 1 1 31.99 7Z"),
]
# 19 Anabasis — θάλαττα θάλαττα (4.7.24)
G['anabasis'] = [
 ('fill', "M4 35L20.5 9L30.5 24L38.5 14L60 35Z"),
 ('cut', "M14.5 19.5L20.5 23L25 18.5M34 20.5L38.5 23.5L43.5 20"),
 ('line', "M4 43.5q4.67 -5 9.33 0t9.33 0t9.33 0t9.33 0t9.33 0t9.33 0"),
 ('line', "M4 51q4.67 -5 9.33 0t9.33 0t9.33 0t9.33 0t9.33 0t9.33 0"),
 ('line', "M4 58.5q4.67 -5 9.33 0t9.33 0t9.33 0t9.33 0t9.33 0t9.33 0"),
]
# 20 Cyropaedia — the bow (τοξεύειν καὶ ἀκοντίζειν, 1.2.8)
G['cyropaedia'] = [
 ('fill', "M19 5C24.5 9.5 43 9 45.5 22C46.3 26.5 43.5 29.5 39.5 32C43.5 34.5 46.3 37.5 45.5 42C43 55 24.5 54.5 19 59C24 52 38 52 39.5 42C40 38 36.5 35.5 33 34V30C36.5 28.5 40 26 39.5 22C38 12 24 12 19 5Z"),
 ('line', "M19 5V59"),
 ('line', "M7 32H56"),
 ('solid', "M60.5 32L52 27.2V36.8Z"),
 ('line', "M7 32L3.5 27.5M7 32L3.5 36.5M12 32L8.5 27.5M12 32L8.5 36.5"),
]
# 21 Memorabilia — Heracles at the parting of the ways (2.1.21)
G['memorabilia'] = [
 ('fill', "M27 59H37L36.5 40C37.5 30.5 47 22.5 58.5 13.5L52.5 6.5C42.5 14.5 34.5 22.5 32 30.5C29.5 22.5 21.5 14.5 11.5 6.5L5.5 13.5C17 22.5 26.5 30.5 27.5 40Z"),
 ('cut', "M32 56V50M32 46V40.5"),
 ('cut', "M29 31.5L24.5 26.5M21.5 23.2L16.5 18.5M35 31.5L39.5 26.5M42.5 23.2L47.5 18.5"),
]
# 22 Apology (Xenophon) — the votes (ἡ δίκη κατεψηφίσθη, 23)
def pebbles():
    out = []
    for (x, y, r) in [(9.5, 45, -8), (21.5, 45.5, 6), (33.5, 45, -4), (15.5, 35.5, 5), (27.5, 35.5, -7), (21.5, 26, 4), (46.5, 45.5, 7), (56, 45, -6)]:
        out.append(('fill',) + E(x, y, 5.7, 4.4, r))
    return out
G['xapology'] = pebbles()
# 23 Symposium (Xenophon) — the flute-girl's pipes (αὐλητρίς, 2.1)
def aulos():
    out = []
    for s in (-1, 1):
        x0, y0, x1, y1 = 32 + s * 8.5, 16, 32 + s * 20, 55
        dx, dy = x1 - x0, y1 - y0; L = math.hypot(dx, dy); ux, uy = dx / L, dy / L; nx, ny = -uy, ux
        w0, w1 = 2.9, 3.7
        bx, by = x1 + ux * 3.2, y1 + uy * 3.2
        out.append(('fill', f"M{x0+nx*w0:.2f} {y0+ny*w0:.2f}L{x1+nx*w1:.2f} {y1+ny*w1:.2f}L{bx+nx*5.4:.2f} {by+ny*5.4:.2f}L{bx-nx*5.4:.2f} {by-ny*5.4:.2f}L{x1-nx*w1:.2f} {y1-ny*w1:.2f}L{x0-nx*w0:.2f} {y0-ny*w0:.2f}Z"))
        for t in (0.3, 0.5, 0.7):
            out.append(('hole', C(round(x0 + dx * t, 2), round(y0 + dy * t, 2), 1.5)))
        out.append(('solid',) + E(x0 - ux * 4.4, y0 - uy * 4.4, 3.2, 4.6, math.degrees(math.atan2(dy, dx)) - 90))
        out.append(('line', f"M{x0 - ux * 8.6:.2f} {y0 - uy * 8.6:.2f}L{x0 - ux * 12.6:.2f} {y0 - uy * 12.6:.2f}"))
    return out
G['symposium'] = aulos()
# 24 Oeconomicus — the ear of corn (the farming chapters, 16–20)
def wheat():
    out = [('line', "M32 60V16")]
    grain = "M0 0C-4 -3 -4.2 -8.8 0 -12.4C4.2 -8.8 4 -3 0 0Z"
    for i, y in enumerate([44, 36.5, 29, 21.5]):
        for s in (-1, 1):
            out.append(('fill', grain, f"translate({32 + s * 1.2} {y}) rotate({s * 38})"))
            a = math.radians(s * 38)
            tx, ty = 32 + s * 1.2 + math.sin(a) * 12.4, y - math.cos(a) * 12.4
            out.append(('line', f"M{tx:.2f} {ty:.2f}L{tx + math.sin(a) * 5.5:.2f} {ty - math.cos(a) * 5.5:.2f}"))
    out.append(('fill', grain, "translate(32 16)"))
    out.append(('line', "M32 3.6V0.6"))
    out.append(('line', "M32 55C39.5 53.5 44.5 49 46.5 43"))
    return out
G['oeconomicus'] = wheat()

# ---------- study materials: one book for all, a different sign on each cover ----------
def book(*sign):
    return [('fill', "M18.25 7H52V57H18.25A6.25 6.25 0 0 1 12 50.75V13.25A6.25 6.25 0 0 1 18.25 7Z"),
            ('line', "M12 50.75A6.25 6.25 0 0 1 18.25 44.5H52")] + list(sign)
# Cherny, book of exercises: a pencil
G['cherny'] = book(('fill', "M27 35L41.5 20.5L45.5 24.5L31 39L25 41Z"), ('cut', "M27 35L31 39M38.6 23.4L42.6 27.4"))
# Kühner, sentences for translation: lines of text
G['kuehner'] = book(('cut', "M21.5 17H44.5M21.5 23.5H44.5M21.5 30H44.5M21.5 36.5H35.5"))
# Rouse, A Greek Boy at Home: a house
G['rouse'] = book(('fill', "M22.5 27.5L33 17L43.5 27.5V38.5H22.5Z"), ('cut', "M30.5 38.5V31.5H35.5V38.5"))
# White, First Greek Book: the letter alpha
G['white'] = book(('line', "M24.5 38.5L33 15.5L41.5 38.5M27.6 30.5H38.4"))
# phrases of ancient authors for the lessons of a textbook: quotation marks
G['yanzina'] = book(('solid', "M23 31C23 24.5 26 20.5 31 19V22.5C28.7 23.4 27.6 24.8 27.4 26.5H31V34H23Z"),
                    ('solid', "M35 31C35 24.5 38 20.5 43 19V22.5C40.7 23.4 39.6 24.8 39.4 26.5H43V34H35Z"))
# the lexicon: a magnifying glass
G['lexicon'] = book(('line', C(30.5, 24.5, 7.8)), ('line', "M36.3 30.3L44 38"))
# the conjugation of λύω: a table
G['luo'] = book(('fill', "M21 15.5H45V38.5H21Z"), ('cut', "M21 23.2H45M21 30.8H45M29 15.5V38.5M37 15.5V38.5"))
# the syntax handouts: a tree of a sentence
G['syntax'] = book(('solid', C(33, 17.5, 2.7)), ('solid', C(23.5, 36, 2.7)), ('solid', C(33, 36, 2.7)), ('solid', C(42.5, 36, 2.7)),
                   ('cut', "M33 20.2V33.3M23.5 33.3V26.6H42.5V33.3"))

# the neutral roll: shown for a work that has no icon of its own yet
G['_roll'] = [
 ('fill', "M14 9.5H50a3.5 3.5 0 0 1 0 7H14a3.5 3.5 0 0 1 0-7Z"),
 ('fill', "M14 47.5H50a3.5 3.5 0 0 1 0 7H14a3.5 3.5 0 0 1 0-7Z"),
 ('line', "M17.5 16.5V47.5M46.5 16.5V47.5"),
 ('cut', "M24 24H40M24 30H40M24 36H40M24 42H33"),
]
