%% VALUE FUNCTION ITERATION: MÔ HÌNH TĂNG TRƯỞNG NGẪU NHIÊN
%   max E sum beta^t log(c_t)
%   s.t. c + k' = z k^alpha + (1-delta) k,  log z' = rho log z + eps
% Rời rạc hóa z bằng Tauchen (1986), lặp hàm giá trị đã VECTOR HÓA
% (nhanh hơn rất nhiều so với 3 vòng for lồng nhau).
clear; close all;

%% 1. Tham số và lưới
alpha = 0.33; beta = 0.96; delta = 0.10;
rho = 0.90; sigma_e = 0.02;
nz = 7; nk = 300;
[zgrid, P] = tauchen(nz, rho, sigma_e, 3);
zgrid = exp(zgrid);                                  % mức z
kss = ((1 / beta - 1 + delta) / alpha)^(1 / (alpha - 1));
kgrid = linspace(0.5 * kss, 1.6 * kss, nk)';
fprintf('k* tất định = %.4f; lưới k có %d điểm, z có %d trạng thái\n', kss, nk, nz);

%% 2. Thỏa dụng tức thời U(k, k'; z) cho mọi tổ hợp (tính một lần)
% Cres(i, j, iz) = z k_i^alpha + (1-delta) k_i - k'_j
U = zeros(nk, nk, nz);
for iz = 1:nz
    C = zgrid(iz) * kgrid.^alpha + (1 - delta) * kgrid - kgrid';   % nk x nk
    Ut = -1e10 * ones(nk, nk);
    Ut(C > 0) = log(C(C > 0));
    U(:, :, iz) = Ut;
end

%% 3. Lặp hàm giá trị
V = zeros(nk, nz);  pol = ones(nk, nz);
tic;
for it = 1:2000
    EV = V * P';                       % EV(k', z) = sum_z' P(z,z') V(k',z')
    Vn = zeros(nk, nz);
    for iz = 1:nz
        [Vn(:, iz), pol(:, iz)] = max(U(:, :, iz) + beta * EV(:, iz)', [], 2);
    end
    dist = max(abs(Vn(:) - V(:)));
    V = Vn;
    if dist < 1e-7, break; end
end
fprintf('Hội tụ sau %d vòng lặp, sai số %.2e, thời gian %.2f giây\n', it, dist, toc);
kpol = kgrid(pol);
cpol = zgrid .* kgrid.^alpha + (1 - delta) * kgrid - kpol;

%% 4. Đồ thị hàm giá trị và hàm chính sách
figure('Name', 'VFI');
subplot(1, 2, 1)
plot(kgrid, V(:, [1 4 7]), 'LineWidth', 1.5);
xlabel('k'); ylabel('V(k,z)'); title('Hàm giá trị'); grid on
legend('z thấp', 'z trung bình', 'z cao', 'Location', 'southeast');
subplot(1, 2, 2)
plot(kgrid, kpol(:, [1 4 7]), 'LineWidth', 1.5); hold on
plot(kgrid, kgrid, 'k:');
xlabel('k'); ylabel('k'''); title('Hàm chính sách k''(k,z)'); grid on

%% 5. Mô phỏng 500 kỳ
rng(2024);
T = 500; iz = 4; ik = round(nk / 2);
ksim = zeros(T, 1); zsim = zeros(T, 1);
cdf = cumsum(P, 2);
for t = 1:T
    ksim(t) = kgrid(ik); zsim(t) = zgrid(iz);
    ik = pol(ik, iz);
    iz = find(rand <= cdf(iz, :), 1);
end
figure('Name', 'Mô phỏng');
subplot(2, 1, 1); plot(ksim, 'LineWidth', 1); ylabel('k_t'); title('Vốn mô phỏng'); grid on
subplot(2, 1, 2); histogram(ksim(101:end), 25); xlabel('k'); title('Phân phối k (bỏ 100 kỳ đầu)');
fprintf('Trung bình k mô phỏng = %.4f (k* tất định = %.4f)\n', mean(ksim(101:end)), kss);

%% Hàm cục bộ: Tauchen (1986)
function [zgrid, P] = tauchen(N, rho, sigma, m)
%TAUCHEN Rời rạc hóa AR(1) z' = rho z + e, e ~ N(0, sigma^2)
zmax = m * sigma / sqrt(1 - rho^2);
zgrid = linspace(-zmax, zmax, N);
w = zgrid(2) - zgrid(1);
P = zeros(N, N);
for i = 1:N
    for j = 1:N
        if j == 1
            P(i, j) = normcdf((zgrid(1) - rho * zgrid(i) + w / 2) / sigma);
        elseif j == N
            P(i, j) = 1 - normcdf((zgrid(N) - rho * zgrid(i) - w / 2) / sigma);
        else
            P(i, j) = normcdf((zgrid(j) - rho * zgrid(i) + w / 2) / sigma) - ...
                      normcdf((zgrid(j) - rho * zgrid(i) - w / 2) / sigma);
        end
    end
end
end
