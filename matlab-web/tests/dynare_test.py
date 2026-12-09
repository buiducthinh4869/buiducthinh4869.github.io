"""Dynare-mini: closed-form and analytic checks"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import runm
HERE = os.path.dirname(os.path.abspath(__file__))
ex = lambda f: open(os.path.join(HERE, '..', 'examples', f)).read()
bm = """var lk lc z; varexo e; parameters alpha beta rho;
alpha = 0.33; beta = 0.96; rho = 0.9;
model;
exp(-lc) = beta*exp(-lc(+1))*alpha*exp(z(+1))*exp(lk)^(alpha-1);
exp(lk) = exp(z)*exp(lk(-1))^alpha - exp(lc);
z = rho*z(-1) + e;
end;
initval; lk = -1; lc = -0.5; end;
shocks; var e; stderr 0.01; end;
stoch_simul(order=1, irf=10, noprint, nograph);
"""
ll = """var x w; varexo e u; parameters a; a = 0.5;
model; x = a*x(-2) + e(-1) + 0.1*w(+2); w = 0.3*w(-1) + u; end;
steady_state_model; x = 0; w = 0; end;
shocks; var e; stderr 1; var u; stderr 0.5; end;
stoch_simul(irf=6, nograph, noprint);
"""
main = r"""
dynare bm
P = oo_.dr.ghx; assert(abs(P(1,1) - 0.33) < 1e-10 && abs(P(1,3) - 0.9) < 1e-10 && abs(P(2,1) - 0.33) < 1e-10)
assert(abs(oo_.steady_state(1) - log((0.33*0.96)^(1/0.67))) < 1e-10)
dynare nk_dynare
r = oo_.irfs.pi_eps_v;
b=0.99; s=1; k=0.1; pp=1.5; py=0.125; rv=0.5;
A = [1-b*rv, -k; (pp - rv)/s, (1 - rv) + py/s]; sol = A \ [0; -1/s];
assert(abs(r(1) - sol(1)*0.25) < 1e-10 && abs(r(2) - rv*r(1)) < 1e-12)
dynare ll
r = oo_.irfs.x_u; assert(abs(r(1) - 0.1*0.09*0.5) < 1e-12)
r = oo_.irfs.x_e; assert(r(1) == 0 && abs(r(2) - 1) < 1e-12 && abs(r(4) - 0.5) < 1e-12)
dynare rbc_dynare
assert(abs(oo_.steady_state(4) - 0.333551) < 1e-5)
G = oo_.dr.ghx; lam = eig(G); assert(max(abs(lam)) < 1)
try, dynare nobad, catch err, assert(contains(err.message, 'could not find')), end
dynare rw
assert(abs(oo_.dr.ghx - 1) < 1e-10)
dynare lam
assert(abs(oo_.dr.ghx - 0.7) < 1e-12)
dynare aux
G = oo_.dr.ghx; H = oo_.dr.ghu; x = H; r = zeros(1,8); for t=1:8, if t>1, x = G*x; end, r(t) = x(1); end
assert(max(abs(r - oo_.irfs.y_e)) < 1e-12 && M_.orig_endo_nbr == 2)
dynare pf
Y = oo_.endo_simul; kss1 = ((1/0.96 - 0.9)/(0.33*1))^(1/(0.33-1)); kss2 = ((1/0.96 - 0.9)/(0.33*1.1))^(1/(0.33-1));
assert(abs(Y(2,1) - kss1) < 1e-8 && abs(Y(2,end) - kss2) < 1e-8 && all(diff(Y(2,2:end)) > -1e-5))
dynare pf2
y = oo_.endo_simul; e = oo_.exo_simul';
r = y(2:41) - 0.5*y(1:40) - 0.3*y(3:42) - e(2:41); assert(max(abs(r)) < 1e-10 && e(2) == 1 && e(4) == 0 && e(5) == 0.5)
dynare ramsey_pf
dynare bm2
dr = oo_.dr; a = 0.33; b = 0.96; r = 0.9; kss = (a*b)^(1/(1-a));
H = reshape(dr.ghxx(1,:), 2, 2);                % states: k(-1), z(-1)
assert(abs(H(1,1) - a*b*a*(a-1)*kss^(a-2)) < 1e-8 && abs(H(1,2) - a*b*a*kss^(a-1)*r) < 1e-8 && abs(H(2,2) - a*b*kss^a*r^2) < 1e-8)
assert(abs(dr.ghuu(1) - a*b*kss^a) < 1e-8 && max(abs(dr.ghs2)) < 1e-12)
dynare ex2
assert(abs(oo_.dr.ghs2(2) - 0.01) < 1e-12)
disp('DYNARE OK')
"""
extra = {'bm2.mod': '''var k c z; varexo e; parameters alpha beta rho; alpha = 0.33; beta = 0.96; rho = 0.9;
model; 1/c = beta/c(+1)*alpha*exp(z(+1))*k^(alpha-1); k = exp(z)*k(-1)^alpha - c; z = rho*z(-1) + e; end;
steady_state_model; k = (alpha*beta)^(1/(1-alpha)); c = (1-alpha*beta)*k^alpha; z = 0; end;
shocks; var e; stderr 0.05; end; stoch_simul(order=2, irf=10, nograph, noprint, replic=10);''',
    'ex2.mod': "var x y; varexo e; parameters rho; rho = 0.5; model; x = rho*x(-1) + e; y = exp(x(+1)); end; steady_state_model; x = 0; y = 1; end; shocks; var e; stderr 0.1; end; stoch_simul(order=2, irf=5, nograph, noprint);",
    'pf.mod': open('/tmp/dyn/pf.mod').read() if False else '''var c k; varexo a; parameters alpha beta delta sigma;
alpha = 0.33; beta = 0.96; delta = 0.1; sigma = 2;
model; c^(-sigma) = beta*c(+1)^(-sigma)*(alpha*a*k^(alpha-1) + 1 - delta); k = a*k(-1)^alpha + (1-delta)*k(-1) - c; end;
initval; a = 1; k = 3; c = 1; end; steady(noprint);
endval; a = 1.1; end; steady(noprint);
perfect_foresight_setup(periods=100); perfect_foresight_solver(noprint);''',
    'pf2.mod': "var y; varexo e; parameters rho; rho = 0.5; model(linear); y = rho*y(-1) + 0.3*y(+1) + e; end; shocks; var e; periods 1:2 4; values 1 0.5; end; simul(periods=40, noprint);",
    'ramsey_pf.mod': ex('ramsey_pf.mod'),
    'rw.mod': "var y; varexo e; model; y = y(-1) + e; end; shocks; var e; stderr 1; end; stoch_simul(irf=5, nograph, periods=50);",
    'lam.mod': "var y; varexo e; parameters lambda; lambda = 0.7; model; y = lambda*y(-1) + e; end; shocks; var e; stderr 1; end; stoch_simul(irf=0, nograph, noprint);",
    'aux.mod': "var y w; varexo e; model; y = 0.3*y(-3) + 0.1*w(+2) + e(-2); w = 0.5*w(-1) + e; end; shocks; var e; stderr 1; end; stoch_simul(irf=8, nograph, noprint);"}
out, figs = runm.run_project({**extra, 'bm.mod': bm, 'll.mod': ll, 'nk_dynare.mod': ex('nk_dynare.mod'), 'rbc_dynare.mod': ex('rbc_dynare.mod')}, main)
print(out.strip().split('\n')[-1])
