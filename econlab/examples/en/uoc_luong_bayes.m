%% BAYESIAN ESTIMATION OF A DSGE MODEL WITH DYNARE-MINI
% Step 1: simulate data from an NK model with known parameters (nk_mo_phong.mod).
% Step 2: write the data to CSV.
% Step 3: Bayesian estimation (nk_uoc_luong.mod): posterior mode + Metropolis-Hastings.
% Compare the estimates with the true values: rho_v = 0.5, rho_g = 0.8, kappa = 0.1,
% sigma_v = 0.25, sigma_g = 0.5.

%% 1. Simulate 200 quarters of data
rng(2026);
dynare nk_mo_phong noclearall
du_lieu = table(pi, y, i);
writetable(du_lieu, 'nk_du_lieu.csv');

%% 2. Estimation (about half a minute in the browser)
dynare nk_uoc_luong
p = oo_.posterior_mean.parameters;
fprintf('rho_v: true 0.50, estimate %.3f\n', p.rho_v);
fprintf('rho_g: true 0.80, estimate %.3f\n', p.rho_g);
fprintf('kappa: true 0.10, estimate %.3f\n', p.kappa);
fprintf('sigma_v: true 0.25, estimate %.3f\n', oo_.posterior_mean.shocks_std.eps_v);
fprintf('sigma_g: true 0.50, estimate %.3f\n', oo_.posterior_mean.shocks_std.eps_g);
