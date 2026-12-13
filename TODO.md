# Deferred work (agreed with the owner, not started)

- **Verb tables of deponents** (found with the participles, Dec 2026): `tools/verbs/build_all.py` skips every active
  group of a verb in -μαι, so ἔρχομαι has no ἦλθον, γίγνομαι no γέγονα in the conjugation. The participles are now
  derived from the attested forms (ἐλθών, γεγονώς); the finite forms still need the same fix.

## Verb tables: finite perfect middle of dental-stem verbs (found with the participles, Dec 2026)
The generated (grey) finite perfect/pluperfect middle of ἀγοράζω, ἀτιμάζω, ἀποικίζω, ἐπιτειχίζω, καταδικάζω, ἀνδραποδίζω, προσδανείζω, σκεπάζω, σωφρονίζω, στοχάζομαι lacks σ (*ἠγόραμαι for ἠγόρασμαι), and κατακόπτω has *κατακεκόψεμαι for κατακέκομμαι. The participles are corrected (tools/verbs/ptc_fix.tsv); the finite forms still need the same correction in tools/verbs/gen.py.
