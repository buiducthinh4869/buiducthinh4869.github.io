// BAYESIAN ESTIMATION OF THE NK MODEL (run from uoc_luong_bayes.m)
// Two shocks (monetary policy v, demand g) and two observed variables (pi, y).
var pi y i v g;
varexo eps_v eps_g;
parameters beta sigma kappa phi_pi phi_y rho_v rho_g;

beta = 0.99; sigma = 1; kappa = 0.2;
phi_pi = 1.5; phi_y = 0.125; rho_v = 0.5; rho_g = 0.75;

model(linear);
  pi = beta*pi(+1) + kappa*y;
  y  = y(+1) - 1/sigma*(i - pi(+1)) + g;
  i  = phi_pi*pi + phi_y*y + v;
  v  = rho_v*v(-1) + eps_v;
  g  = rho_g*g(-1) + eps_g;
end;

shocks;
  var eps_v; stderr 0.2;
  var eps_g; stderr 0.2;
end;

varobs pi y;

estimated_params;
  rho_v,  beta_pdf,      0.5, 0.2;
  rho_g,  beta_pdf,      0.75, 0.1;
  kappa,  gamma_pdf,     0.2, 0.1;
  stderr eps_v, inv_gamma_pdf, 0.2, inf;
  stderr eps_g, inv_gamma_pdf, 0.2, inf;
end;

estimation(datafile='nk_du_lieu.csv', mh_replic=2000, mh_nblocks=1, mh_jscale=0.6);

// Shock decomposition of the observed variables (smoothed variables at the estimated parameters)
shock_decomposition y pi;
