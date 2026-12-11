import sys; sys.path.insert(0,'/home/claude/matlab-web/tests'); import runm
base = """var pi y r u;
varexo eps_u;
parameters beta kappa sigma lam rho;
beta = 0.99; kappa = 0.1; sigma = 1; lam = 0.25; rho = 0.5;
model(linear);
pi = beta*pi(+1) + kappa*y + u;
y = y(+1) - sigma*(r - pi(+1));
u = rho*u(-1) + eps_u;
%s
end;
shocks; var eps_u; stderr 0.01; end;
"""
com = base % "" + "planner_objective pi^2 + lam*y^2;\nramsey_policy(planner_discount=beta, instruments=(r), irf=12, nograph) pi y r;\n"
dis = base % "" + "planner_objective pi^2 + lam*y^2;\ndiscretionary_policy(planner_discount=beta, instruments=(r), irf=12, nograph) pi y r;\n"
osr = (base % "r = phi_pi*pi + phi_y*y;").replace("parameters beta kappa sigma lam rho;", "parameters beta kappa sigma lam rho phi_pi phi_y;\nphi_pi = 1.5; phi_y = 0.5;") + """
optim_weights; pi 1; y 0.25; end;
osr_params phi_pi phi_y;
osr_params_bounds; phi_pi, 1.01, 50; phi_y, 0, 50; end;
osr(irf=12, nograph, conditional_variance_decomposition=[1 4]) pi y r;
"""
out, _ = runm.run_project({'com.mod': com, 'dis.mod': dis, 'osr.mod': osr}, r"""
dynare dis noclearall
I = oo_.irfs; k = 0.1; l = 0.25; b = 0.99; rh = 0.5;
pd = I.pi_eps_u(1) / 0.01;  fprintf('discretion pi/u: %.6f (theory %.6f)\n', pd, l/(k^2 + l*(1-b*rh)));
fprintf('discretion y/u: %.6f (theory %.6f)\n', I.y_eps_u(1)/0.01, -k/(k^2 + l*(1-b*rh)));
dynare com noclearall
I = oo_.irfs;
dy = [I.y_eps_u(1), diff(I.y_eps_u)];
fprintf('commitment targeting rule residual: %g\n', max(abs(dy + k/l*I.pi_eps_u)));
dynare osr noclearall
oo_.osr.optim_params
size(oo_.conditional_variance_decomposition)
""")
import re
v = [float(x) for x in re.findall(r"\(([-\d.]+)\)|: ([-\d.e]+) \(theory", out) for x in x if x]
assert "1.834862 (theory 1.834862)" in out and "-0.733945 (theory -0.733945)" in out, out[-2000:]
r = float(re.search(r"targeting rule residual: (\S+)", out).group(1)); assert abs(r) < 1e-10
assert "OPTIMAL VALUE" in out

mod = """var c k a;
varexo e;
parameters alpha beta rho;
alpha = 0.33; beta = 0.96; rho = 0.9;
model;
c + k = exp(a)*k(-1)^alpha;
a = rho*a(-1) + e;
end;
initval; k = 0.2; c = 0.4; a = 0; end;
shocks; var e; stderr 0.01; end;
planner_objective log(c);
ramsey_model(planner_discount=beta, instruments=(c));
stoch_simul(order=1, irf=10, nograph, noprint) k c;
"""
out2, _ = runm.run_project({'r2.mod': mod}, r"""
dynare r2 noclearall
ks = oo_.steady_state(2); fprintf('k ss %.8f theory %.8f\n', ks, (0.33*0.96)^(1/0.67));
% competitive solution: k' = alpha*beta*exp(a)k^alpha  -> ghx for k wrt k(-1) = alpha
fprintf('ghx k,k(-1) = %.6f (theory 0.33)\n', oo_.dr.ghx(2,2));
""")
assert "0.17984702 theory 0.17984702" in out2 and "0.330000 (theory" in out2, out2[-800:]
mod = """var pi y r u;
varexo eps_u;
parameters beta kappa sigma lam rho g;
beta = 0.99; kappa = 0.1; sigma = 1; lam = 0.25; rho = 0.5; g = 0.3;
model(linear);
pi = beta*pi(+1) + kappa*y + g*y(-1) + u;
y = y(+1) - sigma*(r - pi(+1));
u = rho*u(-1) + eps_u;
end;
shocks; var eps_u; stderr 0.01; end;
planner_objective pi^2 + lam*y^2;
discretionary_policy(planner_discount=beta, instruments=(r), irf=8, nograph, noprint) pi y r;
"""
out3, _ = runm.run_project({'d.mod': mod}, r"""
dynare d noclearall
H = oo_.dr.ghx; b = 0.99; k = 0.1; s = 1; lam = 0.25; rho = 0.5; g = 0.3;
fp = [-b 0 0 0; -s -1 0 0; 0 0 0 0]; f0 = [1 -k 0 -1; 0 1 s 0; 0 0 0 1]; fm = [0 -g 0 0; 0 0 0 0; 0 0 0 -rho];
W = diag([1 lam 0 0]);
% value of the state under the policy: P = sum_{j>=1} b^(j-1) (H^j)' W H^j
P = zeros(4); Hj = H;
for j = 1:3000, P = P + b^(j-1)*Hj'*W*Hj; Hj = H*Hj; end
Q = W + b*P; D = fp*H + f0;
K = [Q D'; D zeros(3)]; S = K \ [zeros(4); -fm];
fprintf('fixed point gap: %g\n', max(abs(S(1:4,:) - H), [], 'all'));
""")
import re
assert float(re.search(r'fixed point gap: (\S+)', out3).group(1)) < 1e-8, out3[-500:]

print("POLICY OK")
