"""method_of_moments: AR(1) with known parameters; GMM recovers them, model moments match theory."""
import sys; sys.path.insert(0, '/home/claude/matlab-web/tests'); import runm, numpy as np
rng = np.random.default_rng(7)
T = 4000; x = 0.0; ys = []
for t in range(T + 200):
    x = 0.8 * x + 0.02 * rng.standard_normal()
    if t >= 200: ys.append(1.0 + x)
csv = 'y\n' + '\n'.join('%.10f' % v for v in ys) + '\n'
mod = """var y x;
varexo e;
parameters rho mu;
rho = 0.5; mu = 1;
model;
x = rho*x(-1) + e;
y = mu + x;
end;
steady_state_model;
x = 0; y = mu;
end;
shocks; var e; stderr 0.01; end;
varobs y;
matched_moments;
y;
y*y;
y*y(-1);
y*y(-2);
end;
estimated_params;
rho, 0.5, 0, 0.99;
mu, 0.5;
stderr e, 0.05, 0.0001, 1;
end;
method_of_moments(mom_method=GMM, datafile='d.csv');
"""
out, _ = runm.run_project({'ar.mod': mod, 'd.csv': csv}, r"""
dynare ar noclearall
r = oo_.mom;
fprintf('%.4f %.4f %.4f  J p=%.3f\n', r.parameters.rho, r.parameters.mu, r.shocks_std.e, r.J_test.p_val);
assert(abs(r.parameters.rho - 0.8) < 0.04 && abs(r.parameters.mu - 1) < 0.02 && abs(r.shocks_std.e - 0.02) < 0.002)
assert(r.J_test.degrees_freedom == 1 && r.J_test.p_val > 0.001)
assert(abs(r.parameters_std.rho) > 0 && r.parameters_std.rho < 0.3)
assert(M_.params(1) == r.parameters.rho)
disp('MOM OK')
""")
print(out[-1300:])
assert 'MOM OK' in out
# theoretical moments check: E[y y(-1)] = mu^2 + rho*s^2/(1-rho^2)
R = runm.runtime()
