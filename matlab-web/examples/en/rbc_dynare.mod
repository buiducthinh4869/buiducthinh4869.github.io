// RBC MODEL WITH LABOUR — run with Dynare-mini
// Press Run (F5) or type:  dynare rbc_dynare   in the Command Window.
// Output: steady state, eigenvalues (Blanchard-Kahn), policy functions,
// theoretical moments, IRFs; oo_ and M_ in the Workspace, as in Dynare.

var y c k l z invest;
varexo e;
parameters beta alpha delta rho psi;

beta  = 0.99;    // discount factor
alpha = 0.33;    // capital share
delta = 0.025;   // depreciation
rho   = 0.95;    // persistence of the productivity shock
psi   = 1.75;    // weight on leisure

model;
  1/c = beta/c(+1) * (alpha*y(+1)/k + 1 - delta);   // Euler
  psi*c/(1 - l) = (1 - alpha)*y/l;                  // labour supply
  c + invest = y;                                   // resource constraint
  y = exp(z) * k(-1)^alpha * l^(1 - alpha);         // production
  k = invest + (1 - delta)*k(-1);                   // capital accumulation
  z = rho*z(-1) + e;                                // productivity
end;

steady_state_model;
  kl = (alpha/(1/beta - 1 + delta))^(1/(1 - alpha));   // k/l
  yl = kl^alpha;
  cl = yl - delta*kl;
  l  = (1 - alpha)*yl/(psi*cl + (1 - alpha)*yl);
  k  = kl*l;  y = yl*l;  c = cl*l;  invest = delta*k;  z = 0;
end;

shocks;
  var e; stderr 0.01;
end;

steady;
check;
stoch_simul(order=1, irf=40) y c invest l k;
