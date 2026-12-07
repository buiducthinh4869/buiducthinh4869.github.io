%% MÔ HÌNH RBC: TUYẾN TÍNH HÓA LOG VÀ GIẢI BẰNG PHÂN RÃ QZ (KLEIN 2000)
% Đây là phương pháp mà Dynare dùng cho xấp xỉ bậc 1 (stoch_simul, order=1).
%   1/c_t = beta E_t[ 1/c_{t+1} (alpha z_{t+1} k_{t+1}^(alpha-1) + 1 - delta) ]
%   k_{t+1} = z_t k_t^alpha + (1-delta) k_t - c_t
%   log z_{t+1} = rho log z_t + e_{t+1}
% Biến (log): x = [k; z; c]; k, z là biến xác định trước, c là biến nhảy.
clear; close all;

%% 1. Tham số và trạng thái dừng
par = struct('alpha', 0.36, 'beta', 0.99, 'delta', 0.025, 'rho', 0.95, 'sigma', 0.007);
opts = optimoptions('fsolve', 'Display', 'off', 'FunctionTolerance', 1e-12);
xss_log = fsolve(@(x) rbc_eq(x, x, par), log([30; 1; 2]), opts);
ss = exp(xss_log);
fprintf('Trạng thái dừng: k = %.4f, z = %.4f, c = %.4f\n', ss);

%% 2. Jacobian số của f(x_{t+1}, x_t) = 0 quanh trạng thái dừng
n = 3; h = 1e-6;
A = zeros(n); B = zeros(n);
for j = 1:n
    e = zeros(n, 1); e(j) = h;
    A(:, j) = (rbc_eq(xss_log + e, xss_log, par) - rbc_eq(xss_log - e, xss_log, par)) / (2 * h);
    B(:, j) = -(rbc_eq(xss_log, xss_log + e, par) - rbc_eq(xss_log, xss_log - e, par)) / (2 * h);
end
% Hệ tuyến tính: A * E[x_{t+1}] = B * x_t

%% 3. Phân rã QZ và sắp xếp nghiệm ổn định lên trước
[S, T, Q, Z] = qz(A, B);
[S, T, Q, Z] = ordqz(S, T, Q, Z, 'udo');     % |S_ii/T_ii| > 1  <=>  |lambda| < 1
lam = abs(diag(T) ./ diag(S));
nk = 2;                                       % số biến xác định trước (k, z)
fprintf('|trị riêng tổng quát| = %s\n', mat2str(sort(lam)', 4));
if sum(lam < 1) ~= nk
    error('Điều kiện Blanchard-Kahn không thỏa: %d trị riêng ổn định, cần %d.', sum(lam < 1), nk);
end
disp('Điều kiện Blanchard-Kahn thỏa mãn.');
Z11 = Z(1:nk, 1:nk); Z21 = Z(nk+1:end, 1:nk);
S11 = S(1:nk, 1:nk); T11 = T(1:nk, 1:nk);
Gx = real(Z21 / Z11);                  % c_t = Gx * [k_t; z_t]
Hx = real(Z11 * (S11 \ T11) / Z11);    % [k_{t+1}; z_{t+1}] = Hx * [k_t; z_t]
fprintf('Chính sách tiêu dùng (log-lệch): c = %.4f k + %.4f z\n', Gx);
disp('Ma trận chuyển trạng thái Hx ='); disp(Hx);

%% 4. Hàm phản ứng xung (IRF) với cú sốc TFP 1 độ lệch chuẩn
Tirf = 40;
s = zeros(nk, Tirf); s(:, 1) = [0; par.sigma];
for t = 1:Tirf-1, s(:, t+1) = Hx * s(:, t); end
c = Gx * s;
y = s(2, :) + par.alpha * s(1, :);                     % log y = log z + alpha log k
inv_ss = par.delta * ss(1);  y_ss = ss(1)^par.alpha;
iv = (y_ss * y - ss(3) * c) / inv_ss;                  % log-lệch của đầu tư
figure('Name', 'IRF RBC');
tl = 0:Tirf-1;
subplot(2, 2, 1); plot(tl, 100 * y, 'LineWidth', 1.8); title('Sản lượng y'); ylabel('% lệch'); grid on
subplot(2, 2, 2); plot(tl, 100 * c, 'LineWidth', 1.8); title('Tiêu dùng c'); grid on
subplot(2, 2, 3); plot(tl, 100 * iv, 'LineWidth', 1.8); title('Đầu tư i'); xlabel('quý'); ylabel('% lệch'); grid on
subplot(2, 2, 4); plot(tl, 100 * s(1, :), 'LineWidth', 1.8); title('Vốn k'); xlabel('quý'); grid on
sgtitle('IRF với cú sốc TFP 1 độ lệch chuẩn');

%% 5. Mô men lý thuyết: phương sai dừng của trạng thái bằng dlyap
Omega = [0 0; 0 par.sigma^2];
Sigma_s = dlyap(Hx, Omega);
sd_y = sqrt([par.alpha 1] * Sigma_s * [par.alpha; 1]);
sd_c = sqrt(Gx * Sigma_s * Gx');
fprintf('Độ lệch chuẩn (%%): y = %.3f, c = %.3f, tỷ lệ c/y = %.3f\n', 100 * sd_y, 100 * sd_c, sd_c / sd_y);

%% Hàm cục bộ: hệ phương trình của mô hình (biến dạng log)
function res = rbc_eq(xp, x, p)
k = exp(x(1)); z = exp(x(2)); c = exp(x(3));
kp = exp(xp(1)); zp = exp(xp(2)); cp = exp(xp(3));
res = [ 1 / c - p.beta / cp * (p.alpha * zp * kp^(p.alpha - 1) + 1 - p.delta);
        kp - (z * k^p.alpha + (1 - p.delta) * k - c);
        log(zp) - p.rho * log(z) ];
end
