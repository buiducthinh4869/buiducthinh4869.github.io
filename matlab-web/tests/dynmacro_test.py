"""Dynare macro processor: define/for/if/include/-D, @{} substitution."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import runm
R = runm.runtime()
mac = R._dyn_macro
files = {'inc.mod': '@#define K = 7\nparameters p@{K};'}
rd = lambda n: files[n] if n in files else (_ for _ in ()).throw(R.MError('nf'))
out = '\n'.join(mac('@#define N = 2\n@#for i in 1:N\nx@{i} = @{i*10};\n@#endfor', {}, rd))
assert out.split('\n') == ['', 'x1 = 10;', 'x2 = 20;'], out
out = '\n'.join(mac('@#define c = ["us", "ea"]\n@#for s in c\nvar y_@{s};\n@#endfor', {}, rd))
assert 'var y_us;' in out and 'var y_ea;' in out, out
out = '\n'.join(mac('@#if N > 2\nA\n@#elseif N == 2\nB\n@#else\nC\n@#endif', {'N': 2}, rd))
assert out.strip() == 'B', out
out = '\n'.join(mac('@#ifdef X\nyes\n@#else\nno\n@#endif\n@#ifndef X\nnx\n@#endif', {}, rd))
assert 'no' in out and 'nx' in out and 'yes' not in out, out
out = '\n'.join(mac('@#include "inc.mod"\nk = @{K};', {}, rd))
assert 'parameters p7;' in out and 'k = 7;' in out, out
out = '\n'.join(mac('@#define a = 3 // comment\n@{a^2} @{true && !false} @{length([1,2,3])} @{2:2:6}', {}, rd))
assert '9 true 3 [2, 4, 6]' in out, out
out = '\n'.join(mac('@#for (i, s) in [(1, "a"), (2, "b")]\nv@{i}@{s}\n@#endfor', {}, rd))
assert 'v1a' in out and 'v2b' in out, out
try:
    mac('@#for i in 1:2\nx', {}, rd); raise SystemExit('FAIL: missing endfor not caught')
except R._MacroErr:
    pass
try:
    mac('@{zz}', {}, rd); raise SystemExit('FAIL: unknown var not caught')
except R._MacroErr:
    pass
print('DYNMACRO OK')
