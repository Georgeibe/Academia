// For a participle the verb table lacks: find the nominative singular masculine whose paradigm (js/ptc.js)
// reproduces the attested forms best. stdin: [[lemma, key, [[cell, form, count], …]], …] → stdout: [[masc, score, total] | null, …]
const P = require('../js/ptc.js');
const ACC = /[́͂̀]/g;
const norm = w => w.replace(/ῤῥ/g, 'ρρ').normalize('NFD').replace(/̀/g, '́').normalize('NFC').toLowerCase();
const CELLS = []; for (const g of 'mfn') for (const nm of ['sg', 'pl', 'du']) for (let i = 0; i < (nm === 'du' ? 2 : 5); i++) CELLS.push([g, nm, i]);
function cands(form, ci) {
  const [g, nm, i] = CELLS[ci], out = new Set(); if (/σιν$/.test(P.plain(form))) form = form.slice(0, -1); const pf = P.plain(form);
  for (const [md, M] of Object.entries(P.MODELS)) {
    const e = P.plain(M[g][nm][i].replace('!', '')); if (!pf.endsWith(e)) continue;
    const stemLen = [...pf].length - [...e].length; if (stemLen < 1 && !(md === 'ont' || md === 'ot' || md === 'ent' || md === 'ous' || md === 'ant')) continue;
    const t = P.toks(form).slice(0, stemLen).map(x => ({ b: x.b, m: x.m.replace(ACC, '') }));
    const base = P.join(t), mend = P.MEND[md] === 'ας' ? 'ας' : P.MEND[md] === 'υς' ? 'υς' : P.MEND[md];
    const raw = P.toks(base + mend), N = P.nuclei(raw);
    for (let k = Math.max(0, N.length - 3); k < N.length; k++) for (const mk of ['́', '͂']) {
      const t2 = P.toks(base + mend); const n = P.nuclei(t2)[k]; t2[n.j].m += mk;
      out.add(P.join(t2) + '|' + md);
    }
  }
  return [...out];
}
// which models a tense/voice can have, and where their accent must be (Smyth §§ 300–310; the dictionary nominative)
const KM = { m: ['men'], p: ['men'], app: ['ent'], ppa: ['ont', 'aont', 'eont', 'ous', 'ent', 'ant', 'unt'], apa: ['ont', 'ant', 'ent', 'ous', 'unt'],
  fpa: ['ont', 'aont', 'eont'], rpa: ['ot', 'wt'] };
function allowed(key, lemma) {
  const l = P.plain(lemma || ''), A = KM[key] || (key[2] === 'a' ? KM[key[0] + 'pa'] : key === 'app' ? KM.app : KM.m);
  const contr = md => md === 'aont' ? /(αω|αομαι)$/.test(l) || key[0] === 'f' : md === 'eont' ? /(εω|οω|εομαι|οομαι)$/.test(l) || key[0] === 'f' : true;
  if (key === 'apa') // root aorists only for the verbs that have them: δούς, γνούς, ἁλούς; δύς, φύς; θείς, -είς, σβείς
    return A.filter(md => md === 'ous' ? /(διδωμι|γιγνωσκω|αλισκομαι|βιοω)$/.test(l) : md === 'unt' ? /(δυω|φυω|δυνω)$/.test(l) : md === 'ent' ? /(τιθημι|ιημι|σβεννυμι)$/.test(l) : true);
  if (key !== 'ppa') return A.filter(contr);
  // athematic presents only for the μι-verbs that have them: -διδούς, -τιθείς/-ιείς, -ιστάς (φάς, -πιμπλάς), -νύς
  return A.filter(md => md === 'ous' ? /διδωμι$/.test(l) : md === 'ent' ? /(τιθημι|ιημι)$/.test(l) : md === 'ant' ? /(ιστημι|ημι)$/.test(l) && !/(τιθημι|ιημι|διδωμι)$/.test(l) : md === 'unt' ? /νυμι$/.test(l) : contr(md));
}
function accOK(m, md, key, lemma) {
  const t = P.toks(m), N = P.nuclei(t), L = N.length - 1, a = N.findIndex(n => n.circ || n.acute), circ = N[a] && N[a].circ;
  if (md === 'men') return key === 'rpm' ? a === L - 1 && !circ || /κείμενος$|καθήμενος$|^ἥμενος$|δυνάμενος$|ἐπιστάμενος$/.test(m) : (a === L - 2 || /κείμενος$|καθήμενος$|^ἥμενος$|δυνάμενος$|ἐπιστάμενος$/.test(m)) && !circ;
  if (md === 'aont' || md === 'eont') return a === L && circ;
  if (['ent', 'ous', 'unt', 'ot', 'wt'].includes(md)) return a === L && !circ;
  const base = P.plain(m).slice(0, -2);
  if (md === 'ant') return key === 'apa' && (/[σψξλνρ]$/.test(base) || /χεω$/.test(P.plain(lemma))) ? a === L - 1 : a === L;
  // ont: 2nd aorists and the participles of εἰμί / εἶμι (ὤν, παρών, ἰών, ἀπιών) are oxytone, the others have the accent on the penult
  const oxy = key === 'apa' || /ειμι|ερχομαι$/.test(P.plain(lemma)) || /εστι$/.test(P.plain(lemma));   // ἰών, ἀπιών: εἶμι in the present system of ἔρχομαι
  return oxy ? a === L && !circ : a === L - 1;
}
let s = ''; process.stdin.setEncoding('utf8'); process.stdin.on('data', d => s += d).on('end', () => {
  const res = JSON.parse(s).map(([lemma, key, forms]) => derive(lemma, key, forms));
  process.stdout.write(JSON.stringify(res));
});
function scoreOf(m, lemma, key, forms) {
  const R = P.decline(m, '', '', { lemma, key }); if (!R || R.m.sg[0] !== m) return null;
  const cf = []; for (const g of 'mfn') for (const nm of ['sg', 'pl', 'du']) cf.push(...R[g][nm]);
  const hit = forms.map(([ci, f]) => norm(f).replace(/ν$/, '') === cf[ci].replace(/ν$/, ''));
  return { R, hit };
}
function derive(lemma, key, forms) {
  {
    const C = new Map();
    const ok = allowed(key, lemma);
    for (const [ci, f] of forms) for (const c of cands(norm(f), ci)) { const [m, md] = c.split('|'); if (ok.includes(md) && accOK(m, md, key, lemma)) (C.get(m) || C.set(m, new Set()).get(m)).add(md); }
    // the best nominative: most site tokens explained, then most corpus tokens; a second variant (another aorist or
    // perfect: ἑστηκώς / ἑστώς) only for what the first leaves unexplained
    const out = []; let rest = forms;
    for (let round = 0; round < 2 && rest.length; round++) {
      let best = null;
      for (const m of C.keys()) {
        if (out.some(o => o[0] === m)) continue;
        const r = scoreOf(m, lemma, key, rest); if (!r || !C.get(m).has(r.R.model)) continue;
        let site = 0, all = 0; rest.forEach(([, , n, st], i) => { if (r.hit[i]) { all += n; if (st) site += n; } });
        const sc = [site, all];
        if (!best || sc[0] > best[1][0] || sc[0] === best[1][0] && (sc[1] > best[1][1] || sc[1] === best[1][1] && m.length < best[0].length)) best = [m, sc, r.hit];
      }
      if (!best || !best[1][1]) break;
      const siteTot = rest.reduce((a, x) => a + (x[3] ? x[2] : 0), 0), allTot = rest.reduce((a, x) => a + x[2], 0);
      out.push([best[0], best[1][0], siteTot, best[1][1], allTot]);
      rest = rest.filter((x, i) => !best[2][i]);
    }
    return out;
  }
}
