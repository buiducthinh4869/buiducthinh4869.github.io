"""Dynare-mini estimation: Kalman likelihood vs dense Gaussian likelihood; recovery of known parameters"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, runm
from scipy.stats import multivariate_normal
from scipy.linalg import solve_discrete_lyapunov
R = runm.runtime()
rng = np.random.default_rng(0)
P = np.array([[0.7, 0.2], [0.0, 0.5]]); Q = np.eye(2); S = np.diag([0.3, 0.2]); ys = np.array([1.0, -1.0]); T = 60
V = solve_discrete_lyapunov(P, Q @ S @ Q.T)
Cov = np.zeros((2 * T, 2 * T))
for i in range(T):
    for j in range(T):
        Cov[2*i:2*i+2, 2*j:2*j+2] = np.linalg.matrix_power(P, i - j) @ V if i >= j else V @ np.linalg.matrix_power(P.T, j - i)
z = rng.multivariate_normal(np.tile(ys, T), Cov)
for miss in ([], [81], [3, 50, 51]):
    Yd = z.copy().reshape(T, 2)
    for m in miss:
        Yd[m // 2, m % 2] = np.nan
    keep = [k for k in range(2 * T) if k not in miss]
    err = abs(R._kalman_loglik(P, Q, S, ys, [0, 1], Yd) - multivariate_normal(np.tile(ys, T)[keep], Cov[np.ix_(keep, keep)]).logpdf(z[keep]))
    assert err < 1e-8, (miss, err)
HERE = os.path.dirname(os.path.abspath(__file__))
ex = lambda f: open(os.path.join(HERE, '..', 'examples', f)).read()
est = ex('nk_uoc_luong.mod').replace('mh_replic=2000', 'mh_replic=600')
out, _ = runm.run_project({'nk_mo_phong.mod': ex('nk_mo_phong.mod'), 'nk_uoc_luong.mod': est}, r"""
rng(2026); dynare nk_mo_phong noclearall
writetable(table(pi, y, i), 'nk_du_lieu.csv');
dynare nk_uoc_luong
m = oo_.posterior_mode.parameters;
assert(abs(m.rho_v - 0.5) < 0.12 && abs(m.rho_g - 0.8) < 0.08 && abs(m.kappa - 0.1) < 0.05)
assert(abs(oo_.posterior_mode.shocks_std.eps_g - 0.5) < 0.1)
assert(abs(M_.params(6) - oo_.posterior_mean.parameters.rho_v) < 1e-12)
D = oo_.shock_decomposition; assert(isequal(size(D,2), 4))
r = squeeze(sum(D(:, 1:3, :), 2)) - squeeze(D(:, 4, :)); assert(max(abs(r(:))) < 1e-8)
assert(isfield(oo_, 'SmoothedVariables') && numel(oo_.SmoothedVariables.y) == 200)
disp('ESTIMATION OK')
""")
print(out.strip().split('\n')[-1])
