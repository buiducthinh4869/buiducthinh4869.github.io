"""Third-order perturbation against closed forms (Burnside 1998 asset pricing; Brock-Mirman), identification,
and the occbin inversion filter (recovers the simulated shocks and regimes; estimates a parameter)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import runm
import numpy as np
burn = """var y x; varexo e; parameters b th rho;
b = 0.95; th = -1.5; rho = 0.4;
model; y = b*exp(th*x(+1))*(1 + y(+1)); x = rho*x(-1) + e; end;
initval; y = 19; x = 0; end; steady;
shocks; var e; stderr 0.05; end;
stoch_simul(order=3, irf=0, periods=PP) y;
"""
o, _ = runm.run_project({'burn.mod': burn.replace('PP', '0')}, "dynare burn noclearall\nd=oo_.dr; fprintf('@@%.12g %.12g %.12g %.12g %.12g %.12g\\n', d.ghx(1), d.ghs2(1), d.ghxx(1), d.ghxxx(1), d.ghxss(1), d.ghuuu(1));")
assert '@@' in o, o
g = [float(v) for v in o.split('@@')[1].split('\n')[0].split()]
b, th, r, s = .95, -1.5, .4, .05; i = np.arange(1, 3000.); B = th * r * (1 - r ** i) / (1 - r); A = th ** 2 / 2 / (1 - r) ** 2 * (i - 2 * r * (1 - r ** i) / (1 - r) + r ** 2 * (1 - r ** (2 * i)) / (1 - r ** 2)); w = b ** i
ref = [r * (w * B).sum(), 2 * s ** 2 * (w * A).sum(), r ** 2 * (w * B ** 2).sum(), r ** 3 * (w * B ** 3).sum(), 2 * s ** 2 * r * (w * A * B).sum(), (w * B ** 3).sum()]
print(np.array([g, ref]).T); assert np.allclose(g, ref, rtol=1e-7)
bm = """var c k z; varexo e; parameters al be rho; al = 0.36; be = 0.96; rho = 0.9;
model; 1/c = be/c(+1)*al*exp(z(+1))*k^(al-1); c + k = exp(z)*k(-1)^al; z = rho*z(-1) + e; end;
initval; k = 0.2; c = 0.35; z = 0; end; steady; shocks; var e; stderr 0.02; end;
stoch_simul(order=3, irf=5, periods=PP, OPT nograph);
"""
for opt in ('', 'pruning,'):
    o, _ = runm.run_project({'bm.mod': bm.replace('PP', '400').replace('OPT', opt)}, "rng(1)\ndynare bm noclearall\nal=.36; be=.96; kk=k(2:end); f=al*be*exp(z(2:end)).*k(1:end-1).^al; fprintf('@@%.3g %.3g\\n', max(abs(kk./f-1)), max(abs(c(2:end)./(f*(1/(al*be)-1))-1)));")
    print(opt, o.split('@@')[1].split('\n')[0]); assert max(map(float, o.split('@@')[1].split('\n')[0].split())) < 2e-4, o[-2000:]
idm = """var y x; varexo e; parameters a b c rho; a = 0.5; b = 2; c = 1; rho = 0.8;
model(linear); y = a*b*x; x = rho*x(-1) + e; end; shocks; var e; stderr 0.1; end; varobs y; identification;"""
o, _ = runm.run_project({'idm.mod': idm}, "dynare idm noclearall\nassert(oo_.identification.rank_reduced_form==3 && oo_.identification.rank_moments==2); disp('ID OK')")
print(o[-1500:]); assert 'ID OK' in o and 'c is not identified' in o
zlb = """var y pi i inot d; varexo eps; parameters beta kappa phi rstar rho;
beta = 0.99; kappa = 0.1; phi = 1.5; rstar = 0.01; rho = 0.8;
model; y = y(+1) - (i - pi(+1) - rstar) + d; pi = beta*pi(+1) + kappa*y; inot = rstar + phi*pi + 0.5*y; d = rho*d(-1) + eps;
[name='mp', relax='zlb'] i = inot;
[name='mp', bind='zlb'] i = 0; end;
occbin_constraints; name 'zlb'; bind inot <= 0; relax inot > 0; end;
steady; shocks; var eps; stderr 0.01; end; varobs y;
"""
R = runm.runtime(); rs = np.random.RandomState(3); E = .01 * rs.randn(120)
sim = zlb + "shocks(surprise); var eps; periods %s; values %s; end; occbin_setup; occbin_solver(simul_periods=120);" % (', '.join(str(k + 1) for k in range(120)), ', '.join('%.17g' % v for v in E))
o, _ = runm.run_project({'zs.mod': sim}, "dynare zs noclearall\nq=oo_.occbin.simul; fprintf('@@%.17g,%g\\n',[q.piecewise(:,1) q.regime_history]');")
D = np.array([[float(v) for v in l.split(',')] for l in o.split('@@')[1:] for l in [l.split('\n')[0]]]); print('binding periods', D[:, 1].sum()); assert D[:, 1].sum() > 5
est = zlb + "estimated_params; rho, 0.7, beta_pdf, 0.7, 0.15; stderr eps, 0.02, inv_gamma_pdf, 0.02, inf; end; occbin_setup(likelihood_inversion_filter); estimation(datafile='d.csv', mh_replic=0, nograph);"
import time; t = time.time(); o, _ = runm.run_project({'ze.mod': est, 'd.csv': 'y\n' + '\n'.join('%.17g' % v for v in D[:, 0]) + '\n'}, "dynare ze noclearall\nm=oo_.posterior_mode; fprintf('@@%.6g %.6g\\n', m.parameters.rho, m.shocks_std.eps); s=oo_.occbin.smoother; fprintf('##%g\\n', sum(s.regime_history));")
print(o[-1500:], time.time() - t); rho, sd = map(float, o.split('@@')[1].split('\n')[0].split()); assert abs(rho - .8) < .03 and abs(sd - .01) < .002
# at the true parameters the filter returns the simulated shocks and regimes exactly
o, _ = runm.run_project({'zt.mod': est.replace('rho, 0.7,', 'rho, 0.8,').replace('eps, 0.02, inv', 'eps, 0.01, inv').replace('mh_replic=0', 'mh_replic=0, mode_compute=0')}  | {'d.csv': 'y\n' + '\n'.join('%.17g' % v for v in D[:, 0]) + '\n'}, "dynare zt noclearall\ns=oo_.occbin.smoother; fprintf('@@%.17g,%g\\n',[s.etahat s.regime_history]');")
H = np.array([[float(v) for v in l.split('\n')[0].split(',')] for l in o.split('@@')[1:]]); print('max shock error', abs(H[:, 0] - E).max(), 'regime mismatches', (H[:, 1] != D[:, 1]).sum()); assert abs(H[:, 0] - E).max() < 1e-8 and (H[:, 1] == D[:, 1]).all()
print('DYN3 OK')
