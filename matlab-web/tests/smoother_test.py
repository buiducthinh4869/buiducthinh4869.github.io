import sys, numpy as np; sys.path.insert(0,'/home/claude/matlab-web/tests'); import runm
gen = open('/home/claude/matlab-web/examples/nk_mo_phong.mod').read()
cal = gen.replace("stoch_simul(order=1, periods=200, nograph, noprint) pi y i;", "varobs pi y;\ncalib_smoother(datafile='d.csv');\nshock_decomposition(nograph) y;")
out, figs = runm.run_project({'gen.mod': gen, 'cal.mod': cal}, r"""
rng(5); dynare gen noclearall
writetable(table(pi, y, i), 'd.csv'); ytrue = y; itrue = i;
dynare cal noclearall
ys = oo_.SmoothedVariables.y; is = oo_.SmoothedVariables.i;
fprintf('max |y_smooth - y_data| = %g\n', max(abs(ys - ytrue)));
fprintf('max |i_smooth - i_true| = %g\n', max(abs(is - itrue)));
D = oo_.shock_decomposition; size(D)
r = squeeze(sum(D(2, 1:3, :), 2)) - squeeze(D(2, 4, :)); fprintf('decomposition adds up: %g\n', max(abs(r)));
""")
import re
v=[float(x) for x in re.findall(r"(?:=|up:) ([0-9.e+-]+)\n", out)]
assert len(v)>=3 and all(x<1e-8 for x in v[-3:]), out[-800:]
print("SMOOTHER OK")
