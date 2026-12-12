import sys, os; sys.path.insert(0, '/home/claude/matlab-web/tests'); import runm
D = '/home/claude/matlab-web/tests/enum/'
out, _ = runm.run_project({'MuaVu.m': open(D + 'MuaVu.m').read(), 'Mau.m': open(D + 'Mau.m').read()}, open(D + 'enum_main.m').read())
assert 'ENUM OK' in out, out[-800:]
print('ENUM OK')
