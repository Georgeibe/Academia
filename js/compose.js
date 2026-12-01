// ---------- Cherny, Part I: translation from Russian into Greek ----------
// Under each lesson of Part I: the book's Russian exercise. The reader types the start of a word
// (Latin or Greek letters, no accents needed) and picks a form from all forms known to the site.
// Words must come from the vocabulary of this and earlier lessons (Cherny's word lists + the Greek exercises).
// Where a key exists (data/cherny-ru.json: key) the answer is checked against it; otherwise only the vocabulary is checked.
// app.js calls window.CMP(text, book, page) after drawing a page.
{
const V = '20261201a';
let R = null, F = null, LEMS = null, BYF = null, LES = null, cur = 0, lesson = 0;
const ST = {};
const $ = id => document.getElementById(id);
const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
const ac = s => s.normalize('NFD').replace(/̀/g, '́').normalize('NFC');
const nrm = s => s.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase().replace(/ς/g, 'σ');
const low = w => ac(w.charAt(0).toLowerCase() + w.slice(1));
const hasAcc = w => /[́͂]/.test(w.normalize('NFD'));
const TR = [['th', 'θ'], ['ph', 'φ'], ['ch', 'χ'], ['ps', 'ψ'], ['ks', 'ξ'], ['a', 'α'], ['b', 'β'], ['g', 'γ'], ['d', 'δ'], ['e', 'ε'], ['z', 'ζ'], ['h', 'η'], ['q', 'θ'], ['i', 'ι'], ['k', 'κ'], ['l', 'λ'], ['m', 'μ'], ['n', 'ν'], ['x', 'χ'], ['o', 'ο'], ['p', 'π'], ['r', 'ρ'], ['s', 'σ'], ['t', 'τ'], ['u', 'υ'], ['y', 'υ'], ['f', 'φ'], ['c', 'χ'], ['w', 'ω'], ['v', 'β']];
const T1 = Object.fromEntries(TR.filter(([a]) => a.length === 1));
// every reading of the typed Latin letters: th -> θ or τη, ph -> φ or πη ...
function tl(s) {
  s = s.toLowerCase(); let out = [''];
  for (let i = 0; i < s.length;) {
    const m = TR.find(([a]) => a.length === 2 && s.startsWith(a, i));
    if (m) { const alt = (T1[s[i]] || s[i]) + (T1[s[i + 1]] || s[i + 1]); out = out.flatMap(v => [v + m[1], v + alt]).slice(0, 64); i += 2; }
    else { out = out.map(v => v + (T1[s[i]] || s[i])); i++; }
  }
  return out;
}
const ENC = new Set(['εἰμί', 'φημί', 'τις', 'που', 'ποτε', 'πως', 'πῃ', 'γε', 'τε', 'ἐγώ', 'σύ', 'οὗ']);
const lemOf = w => BYF.get(w) || BYF.get(ac(w)) || '';
const dropNu = w => /[ιε]ν$/.test(nrm(w)) ? w.slice(0, -1) : w;
const isEnc = w => { const L = lemOf(w); return ENC.has(L) && (!hasAcc(w) || /^(ειμ|εσ|εισ|φημ|φησ|φαμ|φατ|φασ)/.test(nrm(w)) && !/^ἔ/.test(w)); };
// an oxytone before another word takes the grave accent (not before an enclitic)
function grave(w, next) {
  if (isEnc(next) || lemOf(w) === 'τίς') return w;
  const d = w.normalize('NFD'), k = d.lastIndexOf('́');
  if (k < 0 || /[αεηιουω]/i.test(d.slice(k + 1))) return w;
  return (d.slice(0, k) + '̀' + d.slice(k + 1)).normalize('NFC');
}
// same word: movable ν, and an enclitic with or without its accent
function eqv(t, w) {
  const a = dropNu(t.f), b = dropNu(w); if (a === b) return true;
  return ENC.has(t.l) && lemOf(w) === t.l && (!hasAcc(a) || !hasAcc(b)) && nrm(a) === nrm(b);
}
async function load() {
  if (R) return;
  const [r, f] = await Promise.all([fetch('data/cherny-ru.json?v=' + V).then(x => x.json()), fetch('data/forms.txt?v=' + V).then(x => x.text())]);
  const [ll, ff] = f.split('\n'); LEMS = ll.split('|');
  F = ff.split('|').map(x => { const i = x.lastIndexOf(','); const fo = x.slice(0, i); return { f: fo, n: nrm(fo), l: LEMS[parseInt(x.slice(i + 1), 16)] }; });
  BYF = new Map(); for (const o of F) if (!BYF.has(o.f)) BYF.set(o.f, o.l);
  R = r;
}
const words = g => g.split(/\s+/).map(w => w.replace(/[.,·;:!?«»"“”’]/g, '')).filter(Boolean);
const vocUpTo = n => Object.keys(R).filter(k => +k <= n).sort((a, b) => a - b);
function lessonSet(n) {
  const s = new Set();
  for (const k of vocUpTo(n)) {
    R[k].gl.forEach(l => s.add(l)); R[k].voc.forEach(v => v[2] && s.add(v[2]));
    (R[k].fn || []).forEach(x => { const w = (x.match(/[\u0370-\u03ff\u1f00-\u1fff]+/g) || []).filter(y => !['ὁ', 'ἡ', 'τό'].includes(y))[0]; if (w) s.add(lemOf(w) || ac(w)); });
    if (R[k].key) R[k].key.tg.forEach(ws => ws.forEach(t => s.add(t[1])));
  }
  return s;
}
const st = () => (ST[lesson] = ST[lesson] || R[lesson].s.map(() => ({ a: [], r: null })));
const key = () => R[lesson].key;
const les = (n = lesson) => n === 1 ? 'урока 1' : `уроков 1–${n}`;

window.CMP = async (text, book, page) => {
  const main = $('text');
  if (!text || text.id !== 'cherny' || book !== 1 || !main) return;
  const box = document.createElement('section'); box.className = 'cmp'; box.id = 'cmp';
  box.innerHTML = '<p class="empty">…</p>';
  const pager = main.querySelector('.pager'); main.insertBefore(box, pager);
  try { await load(); } catch (e) { box.remove(); return; }
  if (!R[page] || !R[page].s || $('cmp') !== box) { box.remove(); return; }
  lesson = page; cur = 0; LES = lessonSet(page);
  const r = R[page];
  box.innerHTML = `<h2>Перевод с русского · упражнение ${r.n}</h2>
    <p class="cmp-src">Предложения из книги Черного (орфография осовременена). Переводите словами ${les(page)}: набирайте начало слова латиницей или по-гречески, без ударений, и выбирайте форму.
    ${key() ? 'Ключа в книге нет; греческий ключ составил Claude — возможны и другие верные варианты.' : 'Ключа к этому упражнению пока нет: проверяется только, что слова взяты из уроков.'}</p>
    <div class="cmp-nav"><button class="btn" id="cprev">←</button><span id="cnum"></span><button class="btn" id="cnext">→</button></div>
    <div class="cmp-dots" id="cdots"></div>
    <p class="cmp-ru" id="cru"></p>
    <div class="cmp-ans" id="cans"><input id="cinp" autocomplete="off" autocapitalize="off" autocorrect="off" spellcheck="false" placeholder="kol… → κολάζετε"></div>
    <div class="cmp-sug" id="csug"></div>
    <div class="cmp-act"><button class="btn pri" id="cchk">Проверить</button>${key() ? '<button class="btn" id="cshow">Показать ключ</button>' : ''}<button class="btn" id="cclr">Очистить</button><button class="btn" id="cvoc">Слова урока</button></div>
    <div class="cmp-res" id="cres"></div><div class="cmp-voc" id="cvb" hidden></div>
    <p class="cmp-help">Латиница: th → θ или τη, ph → φ или πη, x/c/ch → χ, ps → ψ, ks → ξ, h → η, w → ω, q → θ, y/u → υ. Enter — первая форма из списка; ⌫ в пустом поле убирает последнее слово; нажатие на слово в ответе убирает его. Порядок слов не важен.</p>`;
  draw();
  box.addEventListener('click', click);
  $('cinp').addEventListener('input', sug);
  $('cinp').addEventListener('keydown', e => {
    if (e.key === 'Enter') { e.preventDefault(); const b = $('csug').querySelector('button'); if (b) add(b.dataset.f); }
    else if (e.key === 'Backspace' && !$('cinp').value && st()[cur].a.length) { st()[cur].a.pop(); drawAns(); $('cres').innerHTML = ''; }
  });
};
function draw() {
  const r = R[lesson], s = st();
  $('cnum').textContent = `Предложение ${cur + 1} из ${r.s.length}`;
  $('cru').textContent = r.s[cur];
  $('cdots').innerHTML = r.s.map((_, i) => `<i class="${i === cur ? 'cur ' : ''}${s[i].r || ''}" data-ci="${i}"></i>`).join('');
  $('cres').innerHTML = ''; $('cinp').value = ''; sug(); drawAns();
}
function drawAns(res) {
  const A = st()[cur].a, box = $('cans');
  box.querySelectorAll('.chip').forEach(c => c.remove());
  A.forEach((w, i) => {
    const c = document.createElement('span'); c.className = 'chip' + (res ? ' ' + res[i] : ''); c.dataset.k = i;
    c.textContent = i < A.length - 1 ? grave(w, A[i + 1]) : w; box.insertBefore(c, $('cinp'));
  });
}
function sug() {
  const raw = $('cinp').value.trim(), box = $('csug');
  const Q = [...new Set(tl(raw).map(nrm))]; if (!Q[0]) { box.innerHTML = ''; return; }
  const exact = ac(raw), seen = new Set(), A = [], B = [], C = [], D = [];
  for (const o of F) {
    if (seen.has(o.f) || !Q.some(q => o.n.startsWith(q))) continue;
    seen.add(o.f);
    (o.f === exact ? A : LES.has(o.l) ? (Q.includes(o.n) ? B : C) : D).push(o);
  }
  const all = A.concat(B, C, D), out = all.slice(0, 80);
  box.innerHTML = out.map(o => `<button data-f="${esc(o.f)}"${LES.has(o.l) ? ' class="les"' : ''}><b>${esc(o.f)}</b><small>${esc(o.l)}</small></button>`).join('')
    + (all.length > out.length ? `<span class="more">…ещё ${all.length - out.length}, наберите дальше</span>` : '') + (all.length ? '' : '<span class="more">нет таких форм</span>');
}
function add(f) { st()[cur].a.push(f); st()[cur].r = null; $('cinp').value = ''; sug(); drawAns(); $('cres').innerHTML = ''; $('cinp').focus(); }
function dots() { const s = st(); $('cdots').querySelectorAll('i').forEach((d, i) => d.className = (i === cur ? 'cur ' : '') + (s[i].r || '')); }
function check() {
  const ans = st()[cur].a.map(low), K = key(), L = [];
  const out = n => `<span class="cmp-out">${esc(n)}</span> — этого слова нет в словаре ${les()}, поэтому проверить его нельзя. Используйте слова уроков (кнопка «Слова урока»).`;
  if (!ans.length) return;
  if (!K) {
    const res = ans.map(w => LES.has(lemOf(w)) ? 'ok0' : 'warn');
    drawAns(res); res.forEach((r, i) => { if (r === 'warn') L.push(out(ans[i])); });
    $('cres').innerHTML = L.length ? `<ul class="fb">${L.map(x => `<li>${x}</li>`).join('')}</ul>` : 'Все слова из словаря уроков. Ключа к этому упражнению пока нет — сверьте перевод сами.';
    return;
  }
  const tgt = K.tg[cur].map((t, i) => ({ f: low(t[0]), l: t[1], p: t[2], o: t[3], i }));
  let left = [...tgt]; const res = ans.map(() => 'bad'), hit = ans.map(() => null);
  const pass = (test, cls) => ans.forEach((w, i) => { if (res[i] !== 'bad') return; const j = left.findIndex(t => test(t, w)); if (j >= 0) { hit[i] = left[j]; left.splice(j, 1); res[i] = cls; } });
  pass((t, w) => t.f === w || eqv(t, w), 'ok');
  pass((t, w) => nrm(dropNu(t.f)) === nrm(dropNu(w)), 'warn');
  pass((t, w) => t.l === lemOf(w), 'form');
  ans.forEach((w, i) => { if (res[i] === 'bad' && !LES.has(lemOf(w))) res[i] = 'out'; });
  left = left.filter(t => !t.o);
  drawAns(res);
  const ok = res.every(r => r === 'ok') && !left.length; st()[cur].r = ok ? 'ok' : 'bad'; dots();
  if (ok) { $('cres').innerHTML = '<b class="cmp-ok">Верно!</b>' + (hit.some((h, i) => i && h.i < hit[i - 1].i) ? ' Порядок слов у вас другой — в греческом это обычно допустимо.' : ''); return; }
  ans.forEach((w, i) => {
    if (res[i] === 'warn') L.push(`<span class="cmp-w">${esc(w)}</span> — ошибка в ударении или придыхании: нужно <b>${esc(hit[i].f)}</b>.`);
    if (res[i] === 'form') L.push(`<span class="cmp-w">${esc(w)}</span> — слово верное, но форма не та. <button class="why" data-p="${esc(hit[i].p)}">Какая нужна?</button>`);
    if (res[i] === 'out') L.push(out(w));
    if (res[i] === 'bad') L.push(`<span class="cmp-bad">${esc(w)}</span> — этого слова нет в ключе (возможно, у вас другой верный вариант).`);
  });
  if (left.length) { const c = {}; left.forEach(t => { const p = t.p.split(':')[0]; c[p] = (c[p] || 0) + 1; }); L.push('В ключе есть ещё: ' + Object.entries(c).map(([k, n]) => n > 1 ? `${k} ×${n}` : k).join(', ') + '.'); }
  $('cres').innerHTML = `<ul class="fb">${L.map(x => `<li>${x}</li>`).join('')}</ul>`;
}
function vocab() {
  const b = $('cvb'); if (!b.hidden) { b.hidden = true; return; }
  const r = R[lesson], prev = vocUpTo(lesson).filter(k => +k < lesson && R[k].voc.length);
  b.innerHTML = (r.voc.length ? `<h3>Слова к уроку ${lesson} (из книги)</h3><div class="vg">${r.voc.map(v => `<span><b>${esc(v[0])}</b> — ${esc(v[1])}</span>`).join('')}</div>` : `<p>Отдельного списка слов к уроку ${lesson} в книге нет.</p>`)
    + (r.fn && r.fn.length ? `<h3>Из примечаний</h3><p>${r.fn.map(esc).join('; ')}</p>` : '')
    + `<h3>Из греческого упражнения ${lesson}</h3><p class="gw">${r.gl.map(esc).join(', ')}</p>`
    + (prev.length ? `<details><summary>Слова предыдущих уроков</summary>${prev.reverse().map(k => `<h4>Урок ${k}</h4><div class="vg">${R[k].voc.map(v => `<span><b>${esc(v[0])}</b> — ${esc(v[1])}</span>`).join('')}</div>`).join('')}</details>` : '');
  b.hidden = false;
}
function click(e) {
  const t = e.target;
  const s = t.closest('#csug button'); if (s) { add(s.dataset.f); return; }
  const c = t.closest('.chip'); if (c) { st()[cur].a.splice(+c.dataset.k, 1); st()[cur].r = null; drawAns(); $('cres').innerHTML = ''; $('cinp').focus(); return; }
  const d = t.closest('[data-ci]'); if (d) { cur = +d.dataset.ci; draw(); return; }
  const w = t.closest('.why'); if (w) { w.outerHTML = `<i>нужно: ${esc(w.dataset.p)}</i>`; return; }
  if (t.id === 'cprev' && cur > 0) { cur--; draw(); }
  else if (t.id === 'cnext' && cur < R[lesson].s.length - 1) { cur++; draw(); }
  else if (t.id === 'cchk') check();
  else if (t.id === 'cshow') $('cres').insertAdjacentHTML('beforeend', `<p class="cmp-key">${esc(key().gr[cur])}</p>`);
  else if (t.id === 'cclr') { st()[cur].a = []; st()[cur].r = null; draw(); }
  else if (t.id === 'cvoc') vocab();
  else if (t.id === 'cans') $('cinp').focus();
}
}
