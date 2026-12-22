"""Are the tools and sources there that the checks need? A missing one is printed as "SKIPPED: …": check.sh then ends as INCOMPLETE (exit 3)."""
import importlib.util, os, shutil, sys
need = [('Python package greek_accentuation (verb, noun and participle tables)', importlib.util.find_spec('greek_accentuation')),
        ('Python package playwright (browser test)', importlib.util.find_spec('playwright')), ('node (participle tables)', shutil.which('node')),
        ('Lemming database', os.path.exists(os.environ.get('LEMDB', '/tmp/ev/lemdb/lemmatizer.sqlite'))),
        ('Morpheus', os.path.exists(os.environ.get('MORPHEUS', '/home/claude/morpheus'))), ('GLAUx xml', os.path.isdir('/tmp/gt/glaux/xml')),
        ('MTP text of Plato', os.path.exists(os.environ.get('ANAGNOSIS_MTP', '/tmp/mtp2/src/plato-greek.json')))]
for name, there in need: print(('available: ' if there else 'SKIPPED: not available: ') + name)
