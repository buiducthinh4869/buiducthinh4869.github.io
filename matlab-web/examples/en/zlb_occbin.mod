// NEW KEYNESIAN MODEL WITH A ZERO LOWER BOUND ON THE INTEREST RATE (ZLB) - OCCBIN
// The policy equation has two versions: relax (the Taylor rule) and bind (i = 0).
// occbin_solver computes the piecewise-linear solution (Guerrieri-Iacoviello 2015).
var y pi i inot d;
varexo eps_d;
parameters beta kappa phi_pi phi_y rstar rho;
beta = 0.99; kappa = 0.1; phi_pi = 1.5; phi_y = 0.5; rstar = 0.01; rho = 0.8;

model;
// IS curve: demand today depends on the real interest rate and the demand shock d
y = y(+1) - (i - pi(+1) - rstar) + d;
// Phillips curve
pi = beta*pi(+1) + kappa*y;
// the "desired" interest rate from the Taylor rule
inot = rstar + phi_pi*pi + phi_y*y;
d = rho*d(-1) + eps_d;
[name='chinh_sach', relax='zlb']
i = inot;
[name='chinh_sach', bind='zlb']
i = 0;
end;

occbin_constraints;
name 'zlb'; bind inot <= 0; relax inot > 0;
end;

// a large, unexpected negative demand shock in period 1
shocks(surprise);
var eps_d; periods 1; values -0.03;
end;

steady;
check;
occbin_setup;
occbin_solver(simul_periods=30);
occbin_write_regimes;
occbin_graph y pi i inot;
