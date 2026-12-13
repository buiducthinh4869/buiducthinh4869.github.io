// THREE-EQUATION NEW KEYNESIAN MODEL (linear) — Dynare-mini
// Try phi_pi = 0.9 (violating the Taylor principle) to see the
// Blanchard-Kahn conditions fail (indeterminacy).

var pi y i v;
varexo eps_v;
parameters beta sigma kappa phi_pi phi_y rho_v;

beta = 0.99; sigma = 1; kappa = 0.1;
phi_pi = 1.5; phi_y = 0.125; rho_v = 0.5;

model(linear);
  pi = beta*pi(+1) + kappa*y;               // NK Phillips curve
  y  = y(+1) - 1/sigma*(i - pi(+1));        // dynamic IS curve
  i  = phi_pi*pi + phi_y*y + v;             // Taylor rule
  v  = rho_v*v(-1) + eps_v;                 // monetary policy shock
end;

shocks;
  var eps_v = 0.25^2;
end;

check;
stoch_simul(order=1, irf=12) pi y i;
