# Count construction frequencies (see tools/handouts_freq.json). Needs the GLAUx treebank and /tmp/ho/gx.py; writes /tmp/freq/counts.json.
import sys, json, collections, unicodedata as U, re
sys.path.insert(0,'/tmp/ho'); import gx
FIDS=['0032-002','0032-003','0032-004','0032-005','0032-006','0032-007','0059-002']
N=lambda s:U.normalize('NFC',s or '')
C=collections.Counter()
TIMEL={'ἡμέρα','νύξ','ἔτος','μήν','ὥρα','χρόνος','θέρος','χειμών','ἑσπέρα','ὄρθρος','ἕως','ἐνιαυτός'}
SPACE={'στάδιον','παρασάγγης','πούς','πλέθρον','ὁδός','σταθμός','πῆχυς'}
EMOT_G={'θαυμάζω','ζηλόω','οἰκτίρω','μακαρίζω','ἄγαμαι','εὐδαιμονίζω','ἐπαινέω','μέμφομαι','ὀργίζω','φθονέω','συγγιγνώσκω'}
SEP={'ἀπέχω','παύω','στερέω','εἴργω','κωλύω','ἀπαλλάσσω','λύω','ἐλευθερόω','ἀφίστημι','χωρίζω','λήγω','ἀποστερέω','διαφέρω','ἀμελέω','ἀπολείπω','ἀπολύω','ἀπείργω'}
OBJN={'ἐπιθυμία','φόβος','ἔρως','ἐπιμέλεια','ἐμπειρία','ἐπιστήμη','μνήμη','πόθος','φροντίς','ὀργή','ἔλεος','δέος','ἐλπίς','φιλία','μῖσος','τιμωρία','δίκη','κτῆσις','χρῆσις','ἡγεμονία','ἀρχή','κράτος','φυλακή','θήρα','μάθησις','ἀπειρία','ἔχθρα','δόξα','αἰδώς','πίστις'}
ABUND={'πλήρης','μεστός','ἐνδεής','γέμω','πίμπλημι','ἐμπίπλημι','δέω','δέομαι','ἀπορέω','σπανίζω','εὐπορέω','κενός','ἔρημος','πλουτέω','μεστόω','πληρόω','ἐπιδέω'}
PRICE={'ὠνέομαι','πωλέω','πρίαμαι','ἀποδίδωμι','τιμάω','ἄξιος','ἀνάξιος','μισθόω','ἀντάξιος','ἐκπρίαμαι','ἀνέομαι'}
EMOT_D={'χαίρω','ἥδομαι','ἄχθομαι','ἀγανακτέω','ἀγάλλομαι','ἀλγέω','λυπέω','ὀργίζω','αἰσχύνω','ἀσχάλλω','δυσχεραίνω','ἀρέσκω'}
MANNER={'σπουδή','σιγή','κραυγή','δρόμος','βία','τρόπος','ἔργον','λόγος','δίκη','δόλος','κόσμος','τάξις','ἀλήθεια','ὀργή','προθυμία','φόβος','ποῦς'}
MENS={'πολύς','ὀλίγος','μικρός','τοσοῦτος','ὅσος','τοσόσδε','μέγας'}
CRIME={'κλοπή','φόνος','ἀσέβεια','προδοσία','δειλία','ψευδομαρτυρία','ὕβρις','λιποταξία','λιποτάξιον','ἀστρατεία','δωροδοκία','παρανομία','κακηγορία','αἰκία','τραῦμα','βλάβη','δῶρον','ξενία','παράνομος','μοιχεία','ἀδικία','αἰτία'}
ACCUSE={'διώκω','γράφω','φεύγω','αἱρέω','ἁλίσκομαι','κρίνω','εὐθύνω','αἰτιάομαι','ἐγκαλέω','ὑπάγω','εἰσάγω','δικάζω','ἀπολύω','καταγιγνώσκω','κατηγορέω','ἀποψηφίζομαι','καταψηφίζομαι','τιμωρέω','ζημιόω'}
ASSOC={'μάχομαι','πολεμέω','διαλέγομαι','ἕπομαι','ἀκολουθέω','σπένδω','ὁμιλέω','συγγίγνομαι','ἐρίζω','ἀμφισβητέω','κοινωνέω','διαφέρω','προσπολεμέω','ἀγωνίζομαι','συμβάλλω','μίγνυμι','ὁμολογέω','συναλλάσσω','διαλλάσσω'}
ADVACC={'τέλος','ἀρχή','χάρις','τρόπος','πρόφασις','δίκη','ἀκμή','μάτην','δωρεά','πέρας','πρῶτον','ὕστερον','τάχος','μέρος','ὄνομα','εὖρος','μῆκος','ὕψος','βάθος','πλῆθος','μέγεθος'}
RESP={'φύσις','ἀρετή','σῶμα','γνώμη','ὄνομα','τρόπος','ἡλικία','δύναμις','πλῆθος','μέγεθος','εἶδος','ψυχή','ἔργον','λόγος','γένος','ἀριθμός','ὄψις','ῥώμη','σοφία','ἐμπειρία','τέχνη','πλοῦτος','κάλλος','ἰσχύς','χρῆμα','ἤθος','τάχος'}
HUMAN={'ἀνήρ','ἄνθρωπος','παῖς','γυνή','πατήρ','μήτηρ','φίλος','πολίτης','στρατιώτης','πολέμιος','θεός','ξένος','ἑταῖρος','δοῦλος','βασιλεύς','στρατηγός','σύμμαχος','οἰκέτης','νεανίσκος','πρεσβύτης','ἀδελφός','υἱός','Ἕλλην','βάρβαρος'}
FEAR={'φοβέω','δείδω','δέδοικα','ὀκνέω','εὐλαβέομαι','φυλάσσω','δέος','φόβος','κίνδυνος','ὑποπτεύω'}
CARE={'ἐπιμελέομαι','σκοπέω','πράσσω','φροντίζω','μηχανάομαι','παρασκευάζω','ὁράω','σπουδάζω','προνοέω','βουλεύω','πειράω','μέλω','μέλει'}
HINDER={'κωλύω','εἴργω','ἀπέχω','ἀντιλέγω','ἐμποδών','ἀπαγορεύω','ἀπείργω','κατέχω','ἀπειλέω','ἀρνέομαι','ἀπομνύμι','φυλάσσω'}
ASKV={'ἐρωτάω','ἔρομαι','σκοπέω','βουλεύω','ἀπορέω','οἶδα','γιγνώσκω','πυνθάνομαι','ἐπερωτάω','θαυμάζω','δηλόω','λέγω','ἐξετάζω','σκέπτομαι'}
SAYV={'λέγω','φημί','εἶπον','ἀγγέλλω','ἀπαγγέλλω','οἶδα','γιγνώσκω','ἀκούω','ὁράω','δηλόω','ἐπίσταμαι','πυνθάνομαι','νομίζω','οἴομαι','ἀποκρίνομαι','εἶδον','λογίζομαι','ἐνθυμέομαι'}
COLL={'πλῆθος','στρατός','δῆμος','ὄχλος','στράτευμα','πόλις','στρατιά','ναυτικόν','φρουρά','πόλις','ἔθνος','γένος','νεότης'}
for fid in FIDS:
    for _,ws in gx.sentences(fid):
        by={w['id']:w for w in ws}
        kids=collections.defaultdict(list)
        for w in ws: kids[w.get('head')].append(w)
        txt=gx.text(ws)
        if ';' in txt: C['interrog']+=txt.count(';')
        lems={N(w.get('lemma')) for w in ws}
        for w in ws:
            p=(w.get('postag') or '---------').ljust(9,'-'); l=N(w.get('lemma')); r=w.get('relation') or ''
            h=by.get(w.get('head')); hl=N(h.get('lemma')) if h else ''; hp=((h.get('postag') if h else '') or '---------').ljust(9,'-')
            pos,case,mood,num,gen,deg,voice,tense,pers=p[0],p[7],p[4],p[2],p[6],p[8],p[5],p[3],p[1]
            nom=pos in 'npam'
            # particles
            if l=='ἄν': C['an']+=1
            if l in ('δέ','γάρ','οὖν','τοίνυν','ἄρα','τε'): C['part_conn']+=1
            if l in ('γε','δή','περ','μήν','τοι'): C['part_emph']+=1
            if l in ('μέν','ἀλλά','μέντοι','καίτοι'): C['part_adv']+=1
            if l in ('οὐ','μή','οὐδέ','μηδέ','οὐκέτι','μηκέτι','οὔτε','μήτε'): C['negation']+=1
            if l.endswith('τέος') or l.endswith('τέον'): C['verbal_adj']+=1
            if pos=='p' and l in ('ὅς','ὅστις','οἷος','ὅσος','ὁποῖος','ὁπόσος'): C['relative']+=1
            if pos=='p' and l=='ὅς' and case in 'gd' and r.startswith('OBJ'): C['rel_attr']+=1
            if l in ('εἰ','ἐάν','ἤν') and pos=='c': C['cond']+=1
            if l in ('ὅτε','ἐπεί','ἐπειδή','ἡνίκα','ὅταν','ἐπειδάν','ἕως','μέχρι','ἔστε','ὁπότε','ὁπόταν'): C['temporal']+=1
            if l in ('διότι','ἐπεί','ἐπειδή') : C['causal']+=1
            if l=='ὅτι' and r=='AuxC' and hl not in SAYV: C['causal']+=1
            if l=='ὅτι' and r=='AuxC' and hl in SAYV: C['orat_obl']+=1
            if l in ('καίπερ','καίτοι','ὅμως'): C['concessive']+=1
            if l=='ἵνα' or (l=='ὅπως' and hl not in CARE): C['purpose']+=1
            if l=='ὅπως' and hl in CARE: C['curandi']+=1
            if l=='μή' and r=='AuxC' and hl in FEAR: C['timendi']+=1
            if pos=='v' and mood=='n' and hl in HINDER: C['impediendi']+=1
            if l=='εἰ' and hl in ASKV: C['interrog']+=1
            if pos=='p' and l in ('τίς','ποῖος','πόσος','πότερος') : C['interrog']+=1
            if pos=='i' and any(N(k.get('lemma'))==l for k in []): pass
            # moods
            if pos=='v' and mood=='o' and r.startswith('PRED') and 'ἄν' not in lems: C['opt_desid']+=1
            if pos=='v' and mood=='s' and pers=='1' and num=='p' and r.startswith('PRED'): C['subj_hort']+=1
            if pos=='v' and mood=='s' and pers=='1' and r.startswith('PRED') and ';' in txt: C['subj_delib']+=1
            if pos=='v' and ((mood=='s' and tense=='a' and pers=='2') or mood=='m') and any(N(k.get('lemma'))=='μή' for k in kids[w['id']]): C['subj_prohib']+=1
            # participles
            if pos=='v' and mood=='p':
                art=any(N(k.get('lemma'))=='ὁ' for k in kids[w['id']])
                if art and r.startswith('ATR'): C['ptc_attr']+=1
                elif art: C['ptc_subst']+=1
                elif r.startswith('ADV') or r.startswith('ATV') or r.startswith('AtvV'): C['ptc_coni']+=1
                if r.startswith('ATR') and h and hp[0]=='n' and not art: C['ptc_attr']+=1
                if case=='a' and r.startswith('OBJ') and hl in SAYV: C['acc_ptc']+=1
            # cases
            if case=='a' and pos=='n' and r.startswith('ADV'):
                if l in TIMEL|SPACE: C['acc_ext']+=1
                elif l not in ADVACC: C['acc_resp']+=1
            if pos=='v' and sum(1 for k in kids[w['id']] if (k.get('relation') or '').startswith('OBJ') and (k.get('postag') or '-'*9).ljust(9,'-')[7]=='a')>=2: C['double_acc']+=1
            if case=='a' and r.startswith('OBJ') and h and hp[0]=='v' and hp[5] in 'pe' and hp[4]!='p': C['acc_ret']+=1
            if case=='a' and pos=='n' and r.startswith('OBJ') and h and hp[0]=='v' and len(l)>4 and l[:4]==hl[:4]: C['acc_int']+=1
            if case=='a' and pos in 'ap' and gen=='n' and r.startswith('OBJ') and h and hp[0]=='v' and l in ('μέγας','δεινός','ἀληθής','μικρός','καλός','κακός','ἡδύς','βραχύς') and hl not in ('ποιέω','λέγω','πράσσω','ἔχω','οἶδα','ὁράω','φημί','εἶπον'): C['acc_int']+=1
            if case=='g' and nom:
                if h and (hp[8]=='c'): C['gen_comp']+=1
                elif h and hp[0]=='n' and r.startswith('ATR'):
                    if hl in OBJN: C['gen_obj']+=1
                    elif hl in SPACE|{'τάλαντον','δραχμή','μνᾶ','ἔτος','ἡμέρα','μήν'} or l in {'λίθος','χρυσός','ἄργυρος','ξύλον','χαλκός'}: C['gen_mat']+=1
                    else: C['gen_subj']+=1
                elif h and (hp[0] in 'pm' or hp[8]=='s' or hl in ('τις','πολύς','οὐδείς','ἕκαστος','μηδείς','ὀλίγος','πλεῖστος')): C['gen_part']+=1
                elif hl in EMOT_G: C['gen_causae']+=1
                elif hl in SEP: C['gen_sep']+=1
                elif hl in ABUND: C['gen_abund']+=1
                elif hl in PRICE: C['gen_pretii']+=1
                elif hl in ACCUSE and l in CRIME: C['gen_crim']+=1
                elif r.startswith('ADV') and l in TIMEL: C['gen_temp']+=1
            if case=='g' and l in CRIME and hl in ACCUSE: C['gen_crim']+=0
            if case=='g' and lems & {'οἴμοι','φεῦ','ὤμοι','ἰώ','ὦ'} and h is None: C['gen_excl']+=1
            if case=='d' and nom:
                if hl=='εἰμί' or hl=='γίγνομαι' and pos in 'np': C['dat_poss']+=1
                elif h and hp[0]=='v' and hp[3] in 'rl' and hp[5] in 'pe' and pos in 'np': C['dat_auct']+=1
                elif hl.endswith('τέος') or hl.endswith('τέον'): C['dat_auct']+=1
                elif h and hp[8]=='c' and l in MENS: C['dat_mens']+=1
                elif hl in ('ὕστερον','πρότερον','πρό','ὕστερος','πρότερος') and l in MENS: C['dat_mens']+=1
                elif hl in ASSOC: C['dat_soc']+=1
                elif hl in EMOT_D: C['dat_causae']+=1
                elif r.startswith('ADV') and l in TIMEL|{'ἑορτή','τροπή'}: C['dat_temp']+=1
                elif r.startswith('ADV') and l in MANNER: C['dat_modi']+=1
                elif h and hp[0] in 'av' and r.startswith('ADV') and l in RESP: C['dat_resp']+=1
                elif pos=='p' and l in ('ἐγώ','σύ') and w['form'] in ('μοι','σοι','τοι') and h and hp[0]=='v' and hp[4]=='m': C['dat_eth']+=1
                elif pos=='n' and r.startswith('ADV') and h and hp[0]=='v' and l[:1].islower() and l not in HUMAN: C['dat_instr']+=1
                elif r.startswith('ADV') and h and hp[0]=='v' and (pos=='p' or l[:1].isupper() or l in HUMAN): C['dat_comm']+=1
            if r.startswith('SBJ') and gen=='n' and num=='p' and h and hp[0]=='v' and hp[2]=='s': C['attica']+=1
            if r.startswith('SBJ') and l in COLL and num=='s' and h and hp[2]=='p': C['ad_sensum']+=1
# constructions counted on the site texts by tools/constructions.py
site=collections.Counter()
import glob
for f in glob.glob('/home/claude/academia/data/*.json'):
    try: d=json.load(open(f))
    except Exception: continue
    if isinstance(d,dict) and d.get('C') and d.get('Csrc')!='rules': site.update(x[1] for x in d['C'])
C['acc_inf']=site['aci']; C['nom_inf']=site['nci']; C['art_inf']=site['art_inf']; C['gen_abs']=site['gen_abs']; C['acc_abs']=site['acc_abs']
C['pot_opt']=site['pot_opt']; C['obl_opt']=site['obl_opt']; C['hoste']=site['hoste_inf']+site['hoste_ind']; C['prin']=site['prin']
C['suppl_ptc']=site['perc']+site['tygx']; C['purpose']+=site['fut_ptc']; C['orat_obl']+=site['aci']//2
json.dump(dict(C),open('/tmp/freq/counts.json','w'),ensure_ascii=False,indent=1)
for k,v in C.most_common(): print(v,k)
