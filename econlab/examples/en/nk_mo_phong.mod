// NK model that SIMULATES the data for the Bayesian estimation example (uoc_luong_bayes.m)
var pi y i v g;
varexo eps_v eps_g;
parameters beta sigma kappa phi_pi phi_y rho_v rho_g;

beta = 0.99; sigma = 1; kappa = 0.1;
phi_pi = 1.5; phi_y = 0.125; rho_v = 0.5; rho_g = 0.8;

model(linear);
  pi = beta*pi(+1) + kappa*y;
  y  = y(+1) - 1/sigma*(i - pi(+1)) + g;
  i  = phi_pi*pi + phi_y*y + v;
  v  = rho_v*v(-1) + eps_v;
  g  = rho_g*g(-1) + eps_g;
end;

shocks;
  var eps_v; stderr 0.25;
  var eps_g; stderr 0.5;
end;

stoch_simul(order=1, periods=200, nograph, noprint) pi y i;
