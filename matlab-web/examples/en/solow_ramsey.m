%% THE SOLOW AND RAMSEY-CASS-KOOPMANS MODELS
% Shows how to find the steady state with fzero, solve the transition path with
% ode45, and draw the phase diagram (quiver) and the Ramsey saddle path.
clear; close all;

%% 1. Parameters
alpha = 0.33;   % capital share
s     = 0.20;   % saving rate (Solow)
delta = 0.05;   % depreciation
n     = 0.01;   % population growth
g     = 0.02;   % technological progress
rho   = 0.03;   % rate of time preference (Ramsey)
theta = 2;      % inverse elasticity of intertemporal substitution
f  = @(k) k.^alpha;
fp = @(k) alpha * k.^(alpha - 1);

%% 2. Solow: the steady state s*f(k) = (n+g+delta)*k
kdot_solow = @(k) s * f(k) - (n + g + delta) * k;
kss_solow = fzero(kdot_solow, [0.1 50]);
kss_exact = (s / (n + g + delta))^(1 / (1 - alpha));
fprintf('Solow: k* (fzero) = %.6f, k* (formula) = %.6f\n', kss_solow, kss_exact);

% Transition path from k0 = 0.5 k* with ode45
[t, k] = ode45(@(t, k) kdot_solow(k), [0 150], 0.5 * kss_solow);
figure('Name', 'Solow');
subplot(1, 2, 1)
kg = linspace(0, 1.6 * kss_solow, 200);
plot(kg, s * f(kg), 'LineWidth', 1.5); hold on
plot(kg, (n + g + delta) * kg, 'LineWidth', 1.5);
xline(kss_solow, '--', 'k^*');
xlabel('k'); ylabel('investment'); title('Solow diagram'); grid on
legend('s f(k)', '(n+g+\delta) k', 'Location', 'southeast');
subplot(1, 2, 2)
plot(t, k, 'LineWidth', 1.5); hold on
yline(kss_solow, 'k--');
xlabel('t'); ylabel('k(t)'); title('Convergence to the steady state'); grid on

%% 3. Ramsey: the differential equations of (k, c)
%   kdot = f(k) - c - (n+g+delta) k
%   cdot = c/theta * (f'(k) - delta - rho - theta g)
F = @(t, x) [f(x(1)) - x(2) - (n + g + delta) * x(1); ...
             x(2) / theta * (fp(x(1)) - delta - rho - theta * g)];
kss = (alpha / (delta + rho + theta * g))^(1 / (1 - alpha));
css = f(kss) - (n + g + delta) * kss;
fprintf('Ramsey: k* = %.4f, c* = %.4f\n', kss, css);

% Check with fsolve (solve the nonlinear system F = 0)
opts = optimoptions('fsolve', 'Display', 'off');
xss = fsolve(@(x) F(0, x), [1; 1], opts);
fprintf('fsolve gives the same steady state: [%.4f, %.4f]\n', xss);

%% 4. The saddle path: linearize, take the stable eigenvector, integrate backwards
J = [fp(kss) - (n + g + delta), -1; ...
     css / theta * alpha * (alpha - 1) * kss^(alpha - 2), 0];
[Vec, D] = eig(J);
lam = diag(D);
fprintf('Eigenvalues of the Jacobian: %.4f and %.4f (one negative, one positive => saddle point)\n', lam);
[~, is] = min(lam);                 % the negative eigenvalue = the stable direction
v = Vec(:, is);
eps0 = 1e-4;
back = @(t, x) -F(t, x);            % reverse time
[~, P1] = ode45(back, [0 300], [kss; css] + eps0 * v);
[~, P2] = ode45(back, [0 300], [kss; css] - eps0 * v);
keep = @(P) P(P(:,1) > 0 & P(:,1) < 2.2 * kss & P(:,2) > 0 & P(:,2) < 2.2 * css, :);
P1 = keep(P1); P2 = keep(P2);

%% 5. Phase diagram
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
xlabel('k (capital per effective worker)'); ylabel('c');
title('Ramsey–Cass–Koopmans phase diagram');
legend('vector field', '\dot{k} = 0', '\dot{c} = 0', 'saddle path', '', 'steady state', 'Location', 'northwest');
