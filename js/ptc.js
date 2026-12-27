// Participle declension: one generator for the site (browser) and for the tests (node).
// Input: the nominative singular m, f, n of one participle (as stored in data/verbs, '*' = unattested).
// Output: every case of sg / pl / dual in the three genders, with dictionary accentuation (acute, never grave).
// Models after Smyth §§300–310: ντ-stems (-ων -ουσα -ον; -ᾱς -ᾱσα -αν; -είς -εῖσα -έν; -ούς -οῦσα -όν; -ῡ́ς -ῦσα -ύν),
// contracts (-ῶν -ῶσα -ῶν; -ῶν -οῦσα -οῦν, §385), perfect -ώς -υῖα -ός (§309), -ώς -ῶσα -ός (ἑστώς, §309 a),
// and -μενος -η -ον (§300, like ἀγαθός). The accent is persistent (on the syllable it has in the masculine nominative,
// moved only as far right as the long ultima demands); fem. gen. pl. of ντ/οτ-stems is -ῶν (Smyth §§305–309);
// the vocative is the nominative (§302). Vowel length of an ambiguous stem vowel (α ι υ) is taken from the given
// neuter or the verb's other forms; if it cannot be known, the affected cell is returned as doubtful, never guessed.
(function (root) {
  'use strict';
  const ACU = '́', GRV = '̀', CIR = '͂', DIA = '̈', ISUB = 'ͅ', MAC = '̄', BRV = '̆';
  const SM = '̓', RO = '̔';
  const VOW = 'αεηιουω';
  const toks = s => { const o = []; for (const c of s.normalize('NFD')) { if (/[̀-ͯ]/.test(c) && o.length) o[o.length - 1].m += c; else o.push({ b: c, m: '' }); } return o; };
  const join = t => t.map(x => x.b + x.m).join('').normalize('NFC');
  const unacc = s => s.normalize('NFD').replace(/[̀́͂]/g, '').normalize('NFC');
  const plain = s => s.normalize('NFD').replace(/[̀-ͯ]/g, '').normalize('NFC');
  // vowel nuclei: [{i, j (last token index), len: true|false|null, circ, acute}]
  function nuclei(t, inner) {
    const N = [];
    for (let i = 0; i < t.length; i++) {
      const x = t[i]; if (!VOW.includes(x.b)) continue;
      const y = t[i + 1];
      const diph = y && 'ιυ'.includes(y.b) && !y.m.includes(DIA) && !/[̓̔̀́͂ͅ]/.test(x.m) &&
        (y.b === 'ι' ? 'αεου'.includes(x.b) : 'αεηο'.includes(x.b)) &&
        !(x.b === 'ο' && y.b === 'υ' && t[i + 2] && t[i + 2].b === 'ι' && !t[i + 2].m.includes(DIA));   // ἀκηκο-υῖα, not ἀκηκου-ῖα
      const j = diph ? i + 1 : i, mk = x.m + (diph ? y.m : '');
      let len = diph || x.m.includes(ISUB) || 'ηω'.includes(x.b) ? true : 'εο'.includes(x.b) ? false : null;
      if (len === null && (mk.includes(MAC) || mk.includes(CIR))) len = true;
      if (len === null && mk.includes(BRV)) len = false;
      N.push({ i, j, len, circ: mk.includes(CIR), acute: mk.includes(ACU) || mk.includes(GRV) });
      i = j;
    }
    // final -αι / -οι count short for the accent
    const L = N[N.length - 1];
    if (!inner && L && L.j === t.length - 1 && L.j > L.i && t[L.i].b !== 'υ' && t[L.j].b === 'ι' && 'αο'.includes(t[L.i].b)) L.len = false;
    return N;
  }
  const accentIdx = N => N.findIndex(n => n.circ || n.acute);
  function putAcc(t, n, mark) {
    const x = t[n.j]; const m = x.m.replace(/[̀́͂]/g, '');
    const k = m.indexOf(ISUB); x.m = k < 0 ? m + mark : m.slice(0, k) + mark + m.slice(k);
  }
  // models: endings for m, f, n × sg [N G D A V], pl [N G D A V], du [NAV GD]; '!' = fem. gen. pl. with -ῶν
  const E = (a, b, c) => ({ m: a, f: b, n: c });
  const ntm = (s, st, dp) => ({ sg: [s, st + 'ος', st + 'ι', st + 'α', s], pl: [st + 'ες', st + 'ων', dp, st + 'ας', st + 'ες'], du: [st + 'ε', st + 'οιν'] });
  const ntn = (s, st, dp) => ({ sg: [s, st + 'ος', st + 'ι', s, s], pl: [st + 'α', st + 'ων', dp, st + 'α', st + 'α'], du: [st + 'ε', st + 'οιν'] });
  const fsa = st => ({ sg: [st + 'α', st + 'ης', st + 'ῃ', st + 'αν', st + 'α'], pl: [st + 'αι', '!' + st + 'ων', st + 'αις', st + 'ᾱς', st + 'αι'], du: [st + 'ᾱ', st + 'αιν'] });
  const MODELS = {
    ont: E(ntm('ων', 'οντ', 'ουσι'), fsa('ουσ'), ntn('ον', 'οντ', 'ουσι')),            // λύων, λαβών, ὤν, ἰών
    aont: E(ntm('ων', 'ωντ', 'ωσι'), fsa('ωσ'), ntn('ων', 'ωντ', 'ωσι')),              // τιμῶν (-άω)
    eont: E(ntm('ων', 'ουντ', 'ουσι'), fsa('ουσ'), ntn('ουν', 'ουντ', 'ουσι')),        // ποιῶν, δηλῶν, ἐρῶν
    ant: E(ntm('ᾱς', 'αντ', 'ᾱσι'), fsa('ᾱσ'), ntn('αν', 'αντ', 'ᾱσι')),               // λύσας, στάς, ἱστάς
    ent: E(ntm('εις', 'εντ', 'εισι'), fsa('εισ'), ntn('εν', 'εντ', 'εισι')),           // λυθείς, τιθείς, θείς
    ous: E(ntm('ους', 'οντ', 'ουσι'), fsa('ουσ'), ntn('ον', 'οντ', 'ουσι')),           // διδούς, δούς
    unt: E(ntm('ῡς', 'υντ', 'ῡσι'), fsa('ῡσ'), ntn('υν', 'υντ', 'ῡσι')),               // δεικνύς
    ot: E(ntm('ως', 'οτ', 'οσι'), { sg: ['υια', 'υιᾱς', 'υιᾳ', 'υιαν', 'υια'], pl: ['υιαι', '!υιων', 'υιαις', 'υιᾱς', 'υιαι'], du: ['υιᾱ', 'υιαιν'] }, ntn('ος', 'οτ', 'οσι')), // λελυκώς, εἰδώς
    wt: E(ntm('ως', 'ωτ', 'ωσι'), fsa('ωσ'), ntn('ος', 'ωτ', 'ωσι')),                  // ἑστώς
    men: E({ sg: ['ος', 'ου', 'ῳ', 'ον', 'ε'], pl: ['οι', 'ων', 'οις', 'ους', 'οι'], du: ['ω', 'οιν'] },
      { sg: ['η', 'ης', 'ῃ', 'ην', 'η'], pl: ['αι', 'ων', 'αις', 'ᾱς', 'αι'], du: ['ᾱ', 'αιν'] },
      { sg: ['ον', 'ου', 'ῳ', 'ον', 'ον'], pl: ['α', 'ων', 'οις', 'α', 'α'], du: ['ω', 'οιν'] }),
  };
  const MEND = { ont: 'ων', aont: 'ων', eont: 'ων', ant: 'ας', ent: 'εις', ous: 'ους', unt: 'υς', ot: 'ως', wt: 'ως', men: 'ος' };
  // which model? by the masculine (and the feminine / lemma where the masculine is ambiguous)
  function model(m, f, lemma, key) {
    const p = plain(m), pf = f ? plain(f) : '', t = toks(m), N = nuclei(t), last = N[N.length - 1];
    if (/μενος$/.test(p)) return 'men';
    if (/ων$/.test(p)) {
      if (!(last && last.circ)) return 'ont';
      if (pf) return /ωσα$/.test(pf) ? 'aont' : /ουσα$/.test(pf) ? 'eont' : null;
      const pl = plain(lemma || '');
      if (key && key[0] === 'f') return 'eont';                     // contract futures (ἐρῶν, βαλῶν, -ιῶν) are all ε-contracts
      return /αω$|αομαι$/.test(pl) ? 'aont' : 'eont';
    }
    if (/ως$/.test(p)) return pf ? (/ωσα$/.test(pf) ? 'wt' : /υια$/.test(pf) ? 'ot' : null) : /(εστως|βεβως|τεθνεως)$/.test(p) ? 'wt' : 'ot';   // ἑστώς, βεβώς, τεθνεώς
    if (/ας$/.test(p)) return 'ant';
    if (/εις$/.test(p)) return 'ent';
    if (/ους$/.test(p)) return 'ous';
    if (/υς$/.test(p)) return 'unt';
    return null;
  }
  // build one form: base tokens + ending; accent persistent on nucleus `anc` (counted from the start)
  function build(base, baseLen, end, anc, contracted, breath) {
    const special = end[0] === '!'; if (special) end = end.slice(1);
    const bt = toks(base), et = toks(end), t = bt.concat(et), N = nuclei(t);
    if (!N.length) return { w: '' };
    const nb = N.filter(n => n.i < bt.length).length;
    N.forEach((n, k) => { if (k < nb) { if (baseLen[k] !== undefined && baseLen[k] !== null) n.len = baseLen[k]; } else if (n.len === null) n.len = false; });
    const L = N.length - 1;
    if (breath && !nb) { const n = N[0], x = t[n.j]; x.m = breath + x.m; }
    let k, mark, doubt = null;
    if (special) { k = L; mark = CIR; }
    else {
      k = Math.min(anc, L);
      if (L - k > 2) k = L - 2;
      if (L - k === 2 && N[L].len) k = L - 1;
      if (k === L) mark = contracted && k === anc && N[k].len ? CIR : ACU;
      else if (k === L - 1 && !N[L].len) { if (N[k].len === null) { doubt = 'len'; mark = ACU; } else mark = N[k].len ? CIR : ACU; }
      else mark = ACU;
    }
    putAcc(t, N[k], mark);
    const w = join(t).normalize('NFD').replace(/[̄̆]/g, '').normalize('NFC');
    return { w, doubt };
  }
  // length of the base vowels from words of the same verb whose accent sits on that vowel
  function stemLen(base, words) {
    const bt = toks(base), BN = nuclei(bt, true), nb = BN.length, out = BN.map(n => n.len);
    const ub = plain(base);
    for (const w0 of words || []) {
      if (!w0) continue; const w = w0.replace(/^\*/, '');
      if (!plain(w).startsWith(ub)) continue;
      const t = toks(w), N = nuclei(t), a = accentIdx(N); if (a < 0 || a >= nb || out[a] !== null) continue;
      if (N[a].i !== BN[a].i || N[a].j !== BN[a].j) continue;      // the same vowel, not a diphthong or contraction across the stem end
      if (N[a].circ) out[a] = true;
      else if (a === N.length - 2 && N[a].acute && N[N.length - 1].len === false && 'εο'.includes(t[N[N.length - 1].i].b)) out[a] = false;
    }
    return out;
  }
  const CASES = ['sg', 'pl', 'du'];
  // decline(m, f, n, {lemma, hints}) → {model, m:{sg,pl,du}, f, n, doubt:{'n.sg.0': reason}, warn:[]} or null
  function decline(m0, f0, n0, o) {
    o = o || {};
    const clean = s => s ? s.replace(/^\*/, '').normalize('NFD').replace(/̀/g, ACU).normalize('NFC') : '';
    const m = clean(m0), f = clean(f0), n = clean(n0);
    if (!m) return null;
    const md = model(m, f, o.lemma, o.key); if (!md) return null;
    const pm = plain(m), cut = MEND[md].length;
    if (!pm.endsWith(MEND[md])) return null;
    // the base: the masculine without its ending, keeping its marks (breathing; the accent is re-placed)
    const mt = toks(m); let base = '', cnt = 0;
    const baseToks = []; for (const x of mt) { if (cnt >= pm.length - cut) break; baseToks.push({ b: x.b, m: x.m.replace(/[̀́͂]/g, '') }); cnt++; }
    base = join(baseToks);
    const mN = nuclei(mt), anc = accentIdx(mN);
    if (anc < 0) return null;
    // breathing on a vowel of the ending (ὤν, ὤν → ὄντος, οὖσα)
    let breath = ''; if (!nuclei(baseToks, true).length) { const x = mt[mN[0].j], bm = x.m.match(/[̓̔]/); if (bm) breath = bm[0]; }
    const contracted = md === 'aont' || md === 'eont';
    const words = [n, f].concat(o.hints || []);
    const bl = stemLen(base, words);
    const M = MODELS[md], R = { model: md, doubt: {}, warn: [] };
    for (const g of ['m', 'f', 'n']) {
      R[g] = {};
      for (const nm of CASES) R[g][nm] = M[g][nm].map((e, i) => {
        let end = e;
        if (md === 'wt' && g === 'n' && (i === 0 || i === 3 || i === 4) && nm === 'sg' && n && /ως$/.test(plain(n))) end = 'ως';
        const r = build(base, bl, end, anc, contracted, breath);
        if (r.doubt) R.doubt[`${g}.${nm}.${i}`] = r.doubt;
        return r.w;
      });
    }
    // the generated nominatives must reproduce the given ones
    if (R.m.sg[0] !== m) R.warn.push(`m: ${m} ≠ ${R.m.sg[0]}`);
    if (f && R.f.sg[0] !== f) R.warn.push(`f: ${f} ≠ ${R.f.sg[0]}`);
    if (n && R.n.sg[0] !== n && !R.doubt['n.sg.0']) R.warn.push(`n: ${n} ≠ ${R.n.sg[0]}`);
    if (n && R.doubt['n.sg.0']) { // the given neuter settles the length
      for (const k of ['n.sg.0', 'n.sg.3', 'n.sg.4']) { delete R.doubt[k]; R.n.sg[+k.slice(-1)] = n; }
    }
    return R;
  }
  // forms as they are written in a text: dative plural in -σι also with movable ν
  const variants = w => /σι$/.test(w) ? [w, w + 'ν'] : [w];
  const show = w => /σι$/.test(w) ? w + '(ν)' : w;
  // ---------- the cell of a finite form or an infinitive (the same rule as Tables.cells in tools/table_check.py) ----------
  // The parse decides, not the spelling: ἀπῆλθον as 3rd plural stands in one cell, though the 1st singular is written alike.
  const TENSE = { present: 'p', imperfect: 'i', future: 'f', aorist: 'a', perfect: 'r', pluperfect: 'l', 'future perfect': 't' };
  const MOOD = { indicative: 'i', subjunctive: 's', optative: 'o', imperative: 'm', infinitive: 'n' };
  // [{g: group of data/verbs (aia, pna, iiad for the dual), i: cell}]; null = no finite form and no infinitive
  function verbCells(parse) {
    const m = /^verb: (future perfect|\w+)(?: ([\w/-]+))? (indicative|subjunctive|optative|imperative|infinitive)(?:, (\d)\w\w person (\w+))?/.exec(parse || '');
    if (!m || !TENSE[m[1]]) return null;
    const vo = m[2] || 'active', one = !['aorist', 'future'].includes(m[1]);   // one set of forms for middle and passive (Smyth 356, 580)
    const vs = vo === 'middle/passive' || (vo === 'middle' || vo === 'passive') && one ? (vo === 'passive' ? ['p', 'm'] : ['m', 'p']) : { active: ['a'], middle: ['m'], passive: ['p'] }[vo] || ['a', 'm', 'p'];
    return vs.map(v => ({ g: TENSE[m[1]] + MOOD[m[3]] + v + (m[5] === 'dual' ? 'd' : ''), i: m[4] ? +m[4] - 1 + (m[5] === 'plural' ? 3 : 0) : 0 }));
  }
  const tidy = s => { s = s.replace(/\u0300/g, '\u0301').replace(/^\*/, '').normalize('NFD').replace(/\u0300/g, '\u0301').toLowerCase().replace(/[’ʼ']/g, '');
    const p = [...s.matchAll(/[\u0301\u0342]/g)]; return (p.length > 1 ? s.slice(0, p[1].index) + s.slice(p[1].index + 1) : s).normalize('NFC'); };   // the accent an enclitic throws back
  const noNu = s => s.replace(/ν$/, ''), hard = s => s.replace(/φ$/, 'π').replace(/θ$/, 'τ').replace(/χ$/, 'κ');
  // how like the form of the text is the form of a cell: 5 the same, 4 but for movable ν or the accent an enclitic throws back, 3 an enclitic without its accent (ἐστιν, φησι; ἔστι beside ἐστί), 2 elided,
  // 1 the letters are the same, but accent, breathing or ι subscript differ (ἤθροιζε, ἀφίῃ), 0 another spelling or form. 1 and 0 are never shown as the form of the text
  function likeness(form, x) {
    const el = /[’ʼ']$/.test(form), a = tidy(form), b = tidy(x);
    if (!x) return 0;
    if (!el && a === b) return 5;
    if (!el && noNu(a) === noNu(b)) return 4;
    const p = plain(a), q = plain(b);
    if (!el) return noNu(p) !== noNu(q) ? 0 : !/[\u0301\u0342]/.test(form.normalize('NFD').replace(/\u0300/g, '\u0301')) || /^ἔσ(τ|θ)/i.test(form.normalize('NFC')) && /^\*?ἐστ/.test(x.normalize('NFC')) ? 3 : 1;
    return [q.slice(0, -1), noNu(q).slice(0, -1), q.replace(/αι$/, '')].some(z => z && hard(z) === hard(p)) ? 2 : 0;
  }
  // where the form stands: tables = [the table of the verb, its by-forms …]; {s: number of the table, g, i, v: [variants of the cell], as: likeness}.
  // If the cell the parse names has only another spelling (ξυν-, θέλω), the whole cell is given with as = 0: the place is right, the form is written otherwise.
  function verbMarks(tables, form, parse) {
    const W = verbCells(parse); if (!W || !form) return [];
    let best = 0; const at = [], bare = [];
    tables.forEach((T, s) => W.forEach(({ g, i }) => {
      const c = T && typeof T[g] === 'string' ? T[g].split('|')[i] : ''; if (!c) return;
      const vs = c.split('/'), k = vs.map(x => likeness(form, x)), m = Math.max(...k); bare.push({ s, g, i, v: vs.map((_, n) => n), as: 0 });
      if (m > best) { best = m; at.length = 0; }
      if (m && m === best) at.push({ s, g, i, v: k.flatMap((y, n) => y === m ? [n] : []), as: m });
    }));
    return at.length ? at : bare.slice(0, 1);
  }
  const API = { verbCells, verbMarks, likeness, decline, model, variants, show, plain, unacc, MODELS, MEND, toks, nuclei, join };
  if (typeof module !== 'undefined' && module.exports) module.exports = API; else root.PTCD = API;
})(typeof window !== 'undefined' ? window : globalThis);
