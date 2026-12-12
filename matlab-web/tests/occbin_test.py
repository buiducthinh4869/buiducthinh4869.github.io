"""Occbin: ZLB in a linear NK model. With one surprise shock the piecewise-linear path must solve the
model with i = max(inot, 0) exactly (perfect foresight after period 1)."""
import sys; sys.path.insert(0, '/home/claude/matlab-web/tests'); import runm
mod = """var y pi i inot d;
varexo eps;
parameters beta kappa phi rstar rho;
beta = 0.99; kappa = 0.1; phi = 1.5; rstar = 0.01; rho = 0.8;
model;
y = y(+1) - (i - pi(+1) - rstar) + d;
pi = beta*pi(+1) + kappa*y;
inot = rstar + phi*pi + 0.5*y;
d = rho*d(-1) + eps;
[name='mp', relax='zlb']
i = inot;
[name='mp', bind='zlb']
i = 0;
end;
occbin_constraints;
name 'zlb'; bind inot <= 0; relax inot > 0;
end;
shocks(surprise);
var eps; periods 1; values -0.03;
end;
steady;
occbin_setup;
occbin_solver(simul_periods=40);
occbin_graph y pi i;
model_diagnostics;
stoch_simul(irf=8, nograph, irf_shocks=(eps)) y;
"""
out, _ = runm.run_project({'zlb.mod': mod}, r"""
dynare zlb noclearall
P = oo_.occbin.simul.piecewise; L = oo_.occbin.simul.linear; R = oo_.occbin.simul.regime_history;
y = P(:,1); p = P(:,2); i = P(:,3); in = P(:,4); d = P(:,5);
T = 39;
e1 = y(1:T-1) - (y(2:T) - (i(1:T-1) - p(2:T) - 0.01) + d(1:T-1));
e2 = p(1:T-1) - (0.99*p(2:T) + 0.1*y(1:T-1));
e3 = i - max(in, 0);
fprintf('max residuals: %g %g %g\n', max(abs(e1)), max(abs(e2)), max(abs(e3)));
assert(max(abs([e1; e2; e3])) < 1e-10)
assert(sum(R) >= 2 && R(1) == 1 && all(i(R==1) == 0))
assert(min(L(:,3)) < 0 && min(i) >= 0)
assert(y(1) < L(1,1))   % the ZLB deepens the recession
disp('OCCBIN OK')
""")
print(out[-1500:])
assert 'OCCBIN OK' in out
