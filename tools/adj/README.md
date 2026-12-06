Adjective paradigms → data/adjs.json

1. `attest.py` collects positive-degree adjective forms from the GLAUX treebanks (Herodotus excluded) into /tmp/adj/attested.json.
2. `gen.py` generates the full m/f/n paradigm from the lemma and the dictionary heading (ος-η/α-ον, two-ending ος-ον, ής-ές incl. -ώδης, ων-ον, ύς-εῖα-ύ, contracted -οῦς), with persistent accent; `manual.py` holds irregular ones (πολύς, μέγας, πᾶς, εἷς, οὐδείς, ἑκών, μέλας, χαρίεις, numerals…).
3. `build.py` marks every cell 'a' if the form is attested in the corpus, otherwise 'g' (shown grey), and lists disagreements with frequent attested forms for review.
