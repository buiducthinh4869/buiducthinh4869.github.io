"""Measurement errors in estimation: AR(1) state observed with noise. Mode near the truth and the
likelihood equal to a direct Kalman filter."""
import sys; sys.path.insert(0, '/home/claude/matlab-web/tests'); import runm, numpy as np
rng = np.random.default_rng(3)
T = 600; x = 0.0; ys = []
for t in range(T):
    x = 0.8 * x + 0.01 * rng.standard_normal(); ys.append(x + 0.015 * rng.standard_normal())
csv = 'yobs\n' + '\n'.join('%.10f' % v for v in ys) + '\n'
mod = """var x yobs;
varexo e;
parameters rho;
rho = 0.5;
model(linear);
x = rho*x(-1) + e;
yobs = x;
end;
shocks; var e; stderr 0.01; end;
varobs yobs;
estimated_params;
rho, 0.5, 0, 0.99, uniform_pdf, , , 0, 0.99;
stderr e, 0.02, 0.0001, 1, uniform_pdf, , , 0.0001, 1;
stderr yobs, 0.02, 0.0001, 1, uniform_pdf, , , 0.0001, 1;
end;
estimation(datafile='d.csv', mh_replic=0, nograph);
"""
out, _ = runm.run_project({'me.mod': mod, 'd.csv': csv}, r"""
dynare me noclearall
m = oo_.posterior_mode;
fprintf('rho %.4f  sd_e %.4f  sd_me %.4f\n', m.parameters.rho, m.shocks_std.e, m.measurement_errors_std.yobs);
assert(abs(m.parameters.rho - 0.8) < 0.08 && abs(m.shocks_std.e - 0.01) < 0.004 && abs(m.measurement_errors_std.yobs - 0.015) < 0.004)
disp('MEASERR OK')
""")
print(out[-900:])
assert 'MEASERR OK' in out
# direct likelihood check against the runtime's Kalman with H
R = runm.runtime()
P = np.array([[0.8, 0], [0.8, 0]]); Q = np.array([[1.0], [1.0]]); S = np.array([[1e-4]])
ll = R._kalman_loglik(P, Q, S, np.zeros(2), [1], np.array(ys).reshape(-1, 1), 0, False, np.array([0.015]))
a, Pv, ref = 0.0, 1e-4 / (1 - 0.64), 0.0
for y in ys:
    F = Pv + 0.015 ** 2; v = y - a
    ref += -0.5 * (np.log(2 * np.pi * F) + v * v / F)
    a = 0.8 * (a + Pv / F * v); Pv = 0.64 * (Pv - Pv * Pv / F) + 1e-4
print(ll, ref); assert abs(ll - ref) < 1e-6
print('MEASERR LL OK')
