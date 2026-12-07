%% MÔ HÌNH SOLOW VÀ RAMSEY-CASS-KOOPMANS
% Minh họa: tìm trạng thái dừng bằng fzero, giải quỹ đạo chuyển tiếp bằng
% ode45, vẽ sơ đồ pha (quiver) và đường yên ngựa (saddle path) của Ramsey.
clear; close all;

%% 1. Tham số
alpha = 0.33;   % tỷ trọng vốn
s     = 0.20;   % tỷ lệ tiết kiệm (Solow)
delta = 0.05;   % khấu hao
n     = 0.01;   % tăng dân số
g     = 0.02;   % tiến bộ công nghệ
rho   = 0.03;   % tỷ lệ chiết khấu thời gian (Ramsey)
theta = 2;      % nghịch đảo độ co giãn thay thế liên thời gian
f  = @(k) k.^alpha;
fp = @(k) alpha * k.^(alpha - 1);

%% 2. Solow: trạng thái dừng s*f(k) = (n+g+delta)*k
kdot_solow = @(k) s * f(k) - (n + g + delta) * k;
kss_solow = fzero(kdot_solow, [0.1 50]);
kss_exact = (s / (n + g + delta))^(1 / (1 - alpha));
fprintf('Solow: k* (fzero) = %.6f, k* (công thức) = %.6f\n', kss_solow, kss_exact);

% Quỹ đạo chuyển tiếp từ k0 = 0.5 k* bằng ode45
[t, k] = ode45(@(t, k) kdot_solow(k), [0 150], 0.5 * kss_solow);
figure('Name', 'Solow');
subplot(1, 2, 1)
kg = linspace(0, 1.6 * kss_solow, 200);
plot(kg, s * f(kg), 'LineWidth', 1.5); hold on
plot(kg, (n + g + delta) * kg, 'LineWidth', 1.5);
xline(kss_solow, '--', 'k^*');
xlabel('k'); ylabel('đầu tư'); title('Sơ đồ Solow'); grid on
legend('s f(k)', '(n+g+\delta) k', 'Location', 'southeast');
subplot(1, 2, 2)
plot(t, k, 'LineWidth', 1.5); hold on
yline(kss_solow, 'k--');
xlabel('t'); ylabel('k(t)'); title('Hội tụ về trạng thái dừng'); grid on

%% 3. Ramsey: hệ phương trình vi phân của (k, c)
%   kdot = f(k) - c - (n+g+delta) k
%   cdot = c/theta * (f'(k) - delta - rho - theta g)
F = @(t, x) [f(x(1)) - x(2) - (n + g + delta) * x(1); ...
             x(2) / theta * (fp(x(1)) - delta - rho - theta * g)];
kss = (alpha / (delta + rho + theta * g))^(1 / (1 - alpha));
css = f(kss) - (n + g + delta) * kss;
fprintf('Ramsey: k* = %.4f, c* = %.4f\n', kss, css);

% Kiểm tra bằng fsolve (giải hệ phi tuyến F = 0)
opts = optimoptions('fsolve', 'Display', 'off');
xss = fsolve(@(x) F(0, x), [1; 1], opts);
fprintf('fsolve cho cùng trạng thái dừng: [%.4f, %.4f]\n', xss);

%% 4. Đường yên ngựa: tuyến tính hóa, lấy véc-tơ riêng ổn định, tích phân ngược
J = [fp(kss) - (n + g + delta), -1; ...
     css / theta * alpha * (alpha - 1) * kss^(alpha - 2), 0];
[Vec, D] = eig(J);
lam = diag(D);
fprintf('Trị riêng của Jacobian: %.4f và %.4f (một âm, một dương => điểm yên ngựa)\n', lam);
[~, is] = min(lam);                 % trị riêng âm = hướng ổn định
v = Vec(:, is);
eps0 = 1e-4;
back = @(t, x) -F(t, x);            % đảo chiều thời gian
[~, P1] = ode45(back, [0 300], [kss; css] + eps0 * v);
[~, P2] = ode45(back, [0 300], [kss; css] - eps0 * v);
keep = @(P) P(P(:,1) > 0 & P(:,1) < 2.2 * kss & P(:,2) > 0 & P(:,2) < 2.2 * css, :);
P1 = keep(P1); P2 = keep(P2);

%% 5. Sơ đồ pha
figure('Name', 'Ramsey phase diagram');
[Kg, Cg] = meshgrid(linspace(0.1, 2 * kss, 18), linspace(0.1, 2 * css, 18));
dK = f(Kg) - Cg - (n + g + delta) * Kg;
dC = Cg / theta .* (fp(Kg) - delta - rho - theta * g);
L = sqrt(dK.^2 + dC.^2);
quiver(Kg, Cg, dK ./ L, dC ./ L, 0.5, 'Color', [0.6 0.6 0.6]); hold on
kk = linspace(0.01, 2 * kss, 300);
plot(kk, f(kk) - (n + g + delta) * kk, 'b', 'LineWidth', 2);   % kdot = 0
xline(kss, 'r', 'LineWidth', 2);                                % cdot = 0
plot(P1(:,1), P1(:,2), 'k', 'LineWidth', 2.5);
plot(P2(:,1), P2(:,2), 'k', 'LineWidth', 2.5);
plot(kss, css, 'ko', 'MarkerFaceColor', 'y', 'MarkerSize', 8);
xlim([0 2 * kss]); ylim([0 2 * css]);
xlabel('k (vốn / lao động hiệu quả)'); ylabel('c');
title('Sơ đồ pha Ramsey–Cass–Koopmans');
legend('trường véc-tơ', '\dot{k} = 0', '\dot{c} = 0', 'saddle path', '', 'trạng thái dừng', 'Location', 'northwest');
