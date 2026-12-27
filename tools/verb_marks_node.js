// batch interface to verbMarks of js/ptc.js for tools/test_verb_marks.py: stdin {tables: {lemma: table}, jobs: [[[lemma, …], form, parse], …]} → stdout [[{s, g, i, v, as}], …]
const P = require('../js/ptc.js');
let s = ''; process.stdin.setEncoding('utf8'); process.stdin.on('data', d => s += d).on('end', () => {
  const { tables, jobs } = JSON.parse(s); process.stdout.write(JSON.stringify(jobs.map(([L, f, p]) => P.verbMarks(L.map(l => tables[l]), f, p))));
});
