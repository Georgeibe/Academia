// The search of the dictionary page, as js/app.js has it: reads queries (one on a line), writes for each the first headwords found, separated by spaces. Used by tools/test_lexicon.py.
const fs = require('fs'), path = require('path'), R = path.dirname(__dirname), J = f => JSON.parse(fs.readFileSync(path.join(R, 'data', f + '.json'), 'utf8'));
const s = fs.readFileSync(path.join(R, 'js', 'app.js'), 'utf8'), a = s.indexOf('const lexPlain'), b = s.indexOf('async function lexicon(q)');
if (a < 0 || b < a) throw new Error('the search functions were not found in js/app.js');
const F = new Function('S', 'CHDX', s.slice(a, b) + '; return { lexFind, lexPlain };')({ lang: 'ru' }, J('chdict'));
const X = J('lexicon'); X.p = X.h.map(h => F.lexPlain(h[0]));
for (const q of fs.readFileSync(0, 'utf8').split('\n').filter(Boolean)) console.log(F.lexFind(X, q).slice(0, 60).map(i => X.h[i][0].replace(/ /g, '_')).join(' '));
