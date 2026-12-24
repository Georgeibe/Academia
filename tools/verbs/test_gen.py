"""Regression cases for the verb generator (tools/verbs/gen.py): forms that were wrong in Dec 2026
(found by comparing with Lemming/Ifthimos, judged against LSJ/Smyth: tools/eval/verbs_verdicts.tsv).
usage: python3 tools/verbs/test_gen.py   — prints failures, exit 1 if any"""
import sys, os, json, gzip
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen import *
from wseeds import seeds as wseeds
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
_att = '/tmp/vb/att.json' if os.path.exists('/tmp/vb/att.json') else os.path.join(HERE, 'att.json.gz')
A = json.load(gzip.open(_att, 'rt', encoding='utf8') if _att.endswith('.gz') else open(_att))
L = json.load(open(os.path.join(ROOT, 'data/lexicon.json')))['h']
VS = {bare(h[0]) for h in L if h[2] == 'verb'} | {bare(k) for k in A}
WS = json.load(open(os.path.join(ROOT, 'data/weisman.json')))
# lemma, cell, correct form ('-' = the generator must leave the cell empty), source
CASES = [
 ('συγκαταλαμβάνω', 'iim1s', 'συγκατελαμβανόμην', 'augment after the last preverb (Smyth 450)'),
 ('ὑποκαταβαίνω', 'iia2p', 'ὑποκατεβαίνετε', 'augment after the last preverb'),
 ('ἐπεξέρχομαι', 'iim2s', 'ἐπεξήρχου', 'augment after the last preverb'),
 ('ἀνθοπλίζω', 'iim3s', 'ἀνθωπλίζετο', 'ἀντ- aspirated before ὁπλίζω: augment inside'),
 ('διακούω', 'iia1p', 'διηκούομεν', 'δι(α)- elided before ἀκούω'),
 ('παρακούω', 'iim1p', 'παρηκουόμεθα', 'παρ(α)- elided before ἀκούω'),
 ('διανύω', 'iim3p', 'διηνύοντο', 'δι(α)- elided before ἀνύω'),
 ('κατακρημνίζω', 'iim1p', 'κατεκρημνιζόμεθα', 'compound although the simplex is not in the corpus'),
 ('συνεργέω', 'iia2p', 'συνηργεῖτε', 'augment after συν- (LSJ συνήργουν)'),
 ('εἰσδύνω', 'iim2p', 'εἰσεδύνεσθε', 'augment after εἰσ-'),
 ('δινεύω', 'iim1p', 'ἐδινευόμεθα', 'simplex, not δι- + νεύω'),
 ('παρέρχομαι', 'pim2p', 'παρέρχεσθε', 'ἔρχομαι compounds: no εἶμι/ἵημι forms'),
 ('προέρχομαι', 'pim1s', 'προέρχομαι', 'ἔρχομαι compounds: no ἵημι forms'),
 ('μετέρχομαι', 'psm2s', '-', 'εἶμι has no middle; Attic present subj. of ἔρχομαι compounds is from εἶμι (active)'),
 ('περιέρχομαι', 'pom1s', '-', 'εἶμι has no middle'),
 ('συνέρχομαι', 'fim2p', '-', 'συνείσεσθε is σύνοιδα'),
 ('κοιμίζω', 'fia2p', 'κοιμιεῖτε', 'Attic future in -ιῶ (Smyth 539)'),
 ('ἀναρρίπτω', 'iim1p', 'ἀνερριπτόμεθα', 'ρρ after augment, not ρρρ'),
 ('συσκευάζω', 'lim2s', 'συνεσκεύασο', 'pluperfect of a συν- compound'),
 ('φράζω', 'aip1s', '-', 'no ἐφράχθην: that is φράσσω (dental stem φράζω)'),
 ('ἀποκαθαίρω', 'iia1p', 'ἀπεκαθαίρομεν', 'ἀπο- + καθαίρω: αἴρω with ἀπο- and κατα- it is not (ἀποκαθῄρομεν)'), ('ἀνακαθίζω', 'iia1p', 'ἀνεκαθίζομεν', 'as above'), ('συγκαθεύδω', 'iia1p', 'συνεκαθεύδομεν', 'as above'),
 ('διαπορέω', 'iia1p', 'διηποροῦμεν', 'δι- + ἀπορέω, no compound of ῥέω (it had διαπερρέομεν)'), ('διαπορέω', 'pia1p', 'διαποροῦμεν', 'contracts throughout'),
 ('παρατείνω', 'lim1p', 'παρετετάμεθα', 'pluperfect keeps the augment after παρ-'),
 ('πηδάω', 'fim2p', 'πηδήσεσθε', 'Weisman ending ήσομαι replaces the stem vowel'),
 ('ἐνοχλέω', 'iim1s', 'ἠνωχλούμην', 'double augment (Smyth 451)'),
 ('ἐρητύω', 'fip3p', '-', 'not the truncated ρητυθήσονται (initial ἐ of the verb is not an augment)'),
 ('τλάω', 'aoa2s', '-', 'root aorist ἔτλην: no sigmatic aorist'),
 ('οἰνοχοεύω', 'iia2p', 'ᾠνοχοεύετε', 'οἰνοχοεύω keeps -ευ- (not οἰνοχοέω)'),
 ('καταπραύνω', 'iim2s', 'κατεπραΰνου', 'πραΰνω: diaeresis'),
 ('συνάρχω', 'iia3s', 'συνῆρχε', 'Attic συν- (Thucydidean ξυν- is a variant)'),
 ('καίνω', 'aia2p', '-', 'no ἐχάνετε (aor. ἔκανον, poetic)'),
 ('τυραννεύω', 'poa3s', 'τυραννεύοι', 'not τυραννέω'),
 ('ζέω', 'psm1s', 'ζέωμαι', 'disyllabic -έω: only ει contracts'),
 ('σημαίνω', 'rim3s', 'σεσήμανται', 'stem in ν: only -σμ- has σ (Smyth 407)'), ('σημαίνω', 'rim2p', 'σεσήμανθε', 'as above'), ('σημαίνω', 'rim1p', 'σεσημάσμεθα', 'as above'), ('σημαίνω', 'rnm', 'σεσημάνθαι', 'as above'),
 ('ἐλέγχω', 'rim3s', 'ἐλήλεγκται', 'the nasal stays except before μ (Smyth 407)'), ('ἐλέγχω', 'rim2s', 'ἐλήλεγξαι', 'as above'), ('ἐλέγχω', 'rim1s', 'ἐλήλεγμαι', 'as above'),
 ('πείθω', 'rim3s', 'πέπεισται', 'a dental stem is not touched by it'), ('πράσσω', 'rim3s', 'πέπρακται', 'nor a velar one'),
]
fails = 0; cache = {}
for lem, cell, want, why in CASES:
    if lem not in cache:
        cache[lem] = Verb(lem, A.get(lem, {}), VS, wseeds(lem, WS.get(lem, ''))).build()
    got = cache[lem].get(cell)
    ok = (got is None) if want == '-' else (got is not None and unmac(nfc(got)) == nfc(want))
    if not ok:
        fails += 1; print(f'FAIL {lem} {cell}: {got} ≠ {want}  ({why})')
print(f'{len(CASES) - fails}/{len(CASES)} generator cases pass')
sys.exit(1 if fails else 0)
