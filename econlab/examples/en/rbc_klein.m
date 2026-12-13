%% RBC MODEL: LOG-LINEARIZATION AND A QZ SOLUTION (KLEIN 2000)
% This is the method Dynare uses for first-order approximations (stoch_simul, order=1).
%   1/c_t = beta E_t[ 1/c_{t+1} (alpha z_{t+1} k_{t+1}^(alpha-1) + 1 - delta) ]
%   k_{t+1} = z_t k_t^alpha + (1-delta) k_t - c_t
%   log z_{t+1} = rho log z_t + e_{t+1}
% Variables (logs): x = [k; z; c]; k and z are predetermined, c is a jump variable.
clear; close all;

%% 1. Parameters and steady state
par = struct('alpha', 0.36, 'beta', 0.99, 'delta', 0.025, 'rho', 0.95, 'sigma', 0.007);
opts = optimoptions('fsolve', 'Display', 'off', 'FunctionTolerance', 1e-12);
xss_log = fsolve(@(x) rbc_eq(x, x, par), log([30; 1; 2]), opts);
ss = exp(xss_log);
fprintf('Steady state: k = %.4f, z = %.4f, c = %.4f\n', ss);

%% 2. Numerical Jacobian of f(x_{t+1}, x_t) = 0 around the steady state
n = 3; h = 1e-6;
A = zeros(n); B = zeros(n);
for j = 1:n
    e = zeros(n, 1); e(j) = h;
    A(:, j) = (rbc_eq(xss_log + e, xss_log, par) - rbc_eq(xss_log - e, xss_log, par)) / (2 * h);
    B(:, j) = -(rbc_eq(xss_log, xss_log + e, par) - rbc_eq(xss_log, xss_log - e, par)) / (2 * h);
end
% Linear system: A * E[x_{t+1}] = B * x_t

%% 3. QZ decomposition with the stable roots ordered first
[S, T, Q, Z] = qz(A, B);
[S, T, Q, Z] = ordqz(S, T, Q, Z, 'udo');     % |S_ii/T_ii| > 1  <=>  |lambda| < 1
lam = abs(diag(T) ./ diag(S));
nk = 2;                                       % number of predetermined variables (k, z)
fprintf('|generalized eigenvalues| = %s\n', mat2str(sort(lam)', 4));
if sum(lam < 1) ~= nk
    error('Blanchard-Kahn conditions fail: %d stable eigenvalues, %d needed.', sum(lam < 1), nk);
end
disp('Blanchard-Kahn conditions are satisfied.');
Z11 = Z(1:nk, 1:nk); Z21 = Z(nk+1:end, 1:nk);
S11 = S(1:nk, 1:nk); T11 = T(1:nk, 1:nk);
Gx = real(Z21 / Z11);                  % c_t = Gx * [k_t; z_t]
Hx = real(Z11 * (S11 \ T11) / Z11);    % [k_{t+1}; z_{t+1}] = Hx * [k_t; z_t]
fprintf('Consumption policy (log deviations): c = %.4f k + %.4f z\n', Gx);
disp('State transition matrix Hx ='); disp(Hx);

%% 4. Impulse responses (IRF) to a one-standard-deviation TFP shock
Tirf = 40;
s = zeros(nk, Tirf); s(:, 1) = [0; par.sigma];
for t = 1:Tirf-1, s(:, t+1) = Hx * s(:, t); end
c = Gx * s;
y = s(2, :) + par.alpha * s(1, :);                     % log y = log z + alpha log k
inv_ss = par.delta * ss(1);  y_ss = ss(1)^par.alpha;
iv = (y_ss * y - ss(3) * c) / inv_ss;                  % log deviation of investment
figure('Name', 'IRF RBC');
tl = 0:Tirf-1;
subplot(2, 2, 1); plot(tl, 100 * y, 'LineWidth', 1.8); title('Output y'); ylabel('% dev.'); grid on
subplot(2, 2, 2); plot(tl, 100 * c, 'LineWidth', 1.8); title('Consumption c'); grid on
subplot(2, 2, 3); plot(tl, 100 * iv, 'LineWidth', 1.8); title('Investment i'); xlabel('quarter'); ylabel('% dev.'); grid on
subplot(2, 2, 4); plot(tl, 100 * s(1, :), 'LineWidth', 1.8); title('Capital k'); xlabel('quarter'); grid on
sgtitle('IRFs to a one-standard-deviation TFP shock');

%% 5. Theoretical moments: stationary variance of the states with dlyap
Omega = [0 0; 0 par.sigma^2];
Sigma_s = dlyap(Hx, Omega);
sd_y = sqrt([par.alpha 1] * Sigma_s * [par.alpha; 1]);
sd_c = sqrt(Gx * Sigma_s * Gx');
fprintf('Standard deviations (%%): y = %.3f, c = %.3f, ratio c/y = %.3f\n', 100 * sd_y, 100 * sd_c, sd_c / sd_y);

%% Local function: the model's equations (variables in logs)
function res = rbc_eq(xp, x, p)
k = exp(x(1)); z = exp(x(2)); c = exp(x(3));
kp = exp(xp(1)); zp = exp(xp(2)); cp = exp(xp(3));
res = [ 1 / c - p.beta / cp * (p.alpha * zp * kp^(p.alpha - 1) + 1 - p.delta);
        kp - (z * k^p.alpha + (1 - p.delta) * k - c);
        log(zp) - p.rho * log(z) ];
end
