%% ƯỚC LƯỢNG BAYES MÔ HÌNH DSGE BẰNG DYNARE-MINI
% Bước 1: mô phỏng dữ liệu từ mô hình NK đã biết tham số (nk_mo_phong.mod).
% Bước 2: ghi dữ liệu ra CSV.
% Bước 3: ước lượng Bayes (nk_uoc_luong.mod): mode hậu nghiệm + Metropolis-Hastings.
% So sánh ước lượng với giá trị thật: rho_v = 0.5, rho_g = 0.8, kappa = 0.1,
% sigma_v = 0.25, sigma_g = 0.5.

%% 1. Mô phỏng 200 quý dữ liệu
rng(2026);
dynare nk_mo_phong noclearall
du_lieu = table(pi, y, i);
writetable(du_lieu, 'nk_du_lieu.csv');

%% 2. Ước lượng (mất khoảng nửa phút trong trình duyệt)
dynare nk_uoc_luong
p = oo_.posterior_mean.parameters;
fprintf('rho_v: thật 0.50, ước lượng %.3f\n', p.rho_v);
fprintf('rho_g: thật 0.80, ước lượng %.3f\n', p.rho_g);
fprintf('kappa: thật 0.10, ước lượng %.3f\n', p.kappa);
fprintf('sigma_v: thật 0.25, ước lượng %.3f\n', oo_.posterior_mean.shocks_std.eps_v);
fprintf('sigma_g: thật 0.50, ước lượng %.3f\n', oo_.posterior_mean.shocks_std.eps_g);
