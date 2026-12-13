// usage: node m2py.js <file.m> [name] [mode]   -> prints JSON {ok, code|error}
const T = require('../js/transpiler.js');
const fs = require('fs');
const src = fs.readFileSync(process.argv[2], 'utf8');
const name = process.argv[3] || 'script';
const mode = process.argv[4] || 'script';
try {
  if (mode === 'anon') { process.stdout.write(JSON.stringify({ ok: true, code: T.translateAnon(src) })); process.exit(0); }
  const r = T.translate(src, { name, mode, asScriptFunction: mode === 'lib', knownVars: process.argv[5] ? JSON.parse(process.argv[5]) : [], folder: process.argv[6] || '' });
  process.stdout.write(JSON.stringify({ ok: true, code: r.code, kind: r.kind }));
} catch (e) {
  process.stdout.write(JSON.stringify({ ok: false, error: e.message, line: e.line, col: e.col, stack: e.isMSyntax ? '' : e.stack }));
}
