"""What tools/provenance.py puts into the data for the page to show under a translation (also read by semdiff.py and test_integrity.py)."""
import os
def added(text):
    """sections of a translation added by an AI: {language: [section, …]} from tools/tr_added.tsv"""
    T = {}
    for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tr_added.tsv'), encoding='utf8'):
        if l.strip() and l[0] != '#' and l.split('|')[0] == text: T.setdefault(l.split('|')[1], []).append(l.split('|')[2])
    return T
def under(text):
    """notes under the translation of a section: {language of the translation: {section: [en, ru, ka]}} from tools/tr_notes.tsv"""
    T = {}
    for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tr_notes.tsv'), encoding='utf8'):
        r = l.rstrip('\n').split('|')
        if l.strip() and l[0] != '#' and r[0] == text:
            for g in r[2].split(): T.setdefault(g, {})[r[1]] = r[3:6]
    return T
