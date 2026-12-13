// batch interface to js/ptc.js for the Python tools and tests:
// stdin: [[m, f, n, lemma, key, [hints]], …]  →  stdout: [result or null, …]
const P = require('../js/ptc.js');
let s = ''; process.stdin.setEncoding('utf8'); process.stdin.on('data', d => s += d).on('end', () => {
  const out = JSON.parse(s).map(([m, f, n, lemma, key, hints]) => P.decline(m, f, n, { lemma, key, hints }));
  process.stdout.write(JSON.stringify(out));
});
