#!/usr/bin/env python3
"""Make js/icons.js from tools/icons/glyphs.py.

usage: python3 tools/icons/build.py           write js/icons.js
       python3 tools/icons/build.py --check   exit 1 if js/icons.js is not what this would write
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glyphs import G

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'js', 'icons.js')
CLASS = {'fill': '', 'line': '', 'cut': 'd', 'solid': 's', 'hole': 's'}

def markup(glyph):
    """Paths of one class without a transform are joined into one path: all are drawn in one colour, so their order is free."""
    joined, out = {}, []
    for it in glyph:
        cls = CLASS[it[0]]
        if len(it) > 2: out.append((cls, it[1], it[2]))
        else: joined.setdefault(cls, []).append(it[1])
    paths = [(c, ''.join(d), None) for c, d in joined.items()] + out
    return ''.join('<path' + (f' class="{c}"' if c else '') + (f' transform="{t}"' if t else '') + f' d="{d}"/>' for c, d, t in paths)

def source():
    lines = ['// Icons of the works for the start page. Made by tools/icons/build.py from tools/icons/glyphs.py: do not edit here.',
             '// Line drawings on a 64×64 grid in the colour of the text (css: .ic). Path classes: none = outline, d = thin line of detail, s = solid.',
             'const ICONS = {']
    for k, g in G.items():
        m = markup(g)
        assert "'" not in m and '\\' not in m, k
        lines.append(f"  {k}: '{m}',")
    lines += ['};', '// a work without an icon of its own gets the neutral roll',
              'const icon = id => `<svg class="ic" viewBox="0 0 64 64" aria-hidden="true">${ICONS[id] || ICONS._roll}</svg>`;', '']
    return '\n'.join(lines)

if __name__ == '__main__':
    s = source()
    if '--check' in sys.argv:
        old = open(OUT, encoding='utf8').read() if os.path.exists(OUT) else None
        if old != s: print('js/icons.js is out of date: run python3 tools/icons/build.py'); sys.exit(1)
        sys.exit(0)
    open(OUT, 'w', encoding='utf8').write(s)
    print(f'js/icons.js: {len(G)} icons, {len(s.encode())} bytes')
