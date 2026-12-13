%% THE AIYAGARI (1994) MODEL: PRECAUTIONARY SAVING AND GENERAL EQUILIBRIUM
% Households face uninsurable labour income shocks and a borrowing limit
% a >= 0. Find the interest rate r at which household capital supply = firm capital demand.
% Note: because assets live on a discrete grid, the capital supply K(r) moves in small steps, so
% the bisection stops once [rlo, rhi] is narrow enough. It takes about 10-20 seconds.
clear; close all;

%% 1. Parameters
beta = 0.96; sigma = 2; alpha = 0.36; delta = 0.08;
rho = 0.6; sd = 0.2; nz = 5;
[lz, P] = tauchen(nz, rho, sd * sqrt(1 - rho^2), 2);
zg = exp(lz);
% stationary distribution of z, to normalize mean effective labour to 1
piz = ones(1, nz) / nz;
for k = 1:1000, piz = piz * P; end
zg = zg / (piz * zg');
na = 200; amax = 60;
ag = linspace(0, sqrt(amax), na)'.^2;          % grid denser near the borrowing limit

%% 2. Equilibrium: bisection on r
Kd = @(r) (alpha / (r + delta))^(1 / (1 - alpha));    % capital demand (L = 1)
wage = @(r) (1 - alpha) * Kd(r)^alpha;
rlo = 0.005; rhi = 1 / beta - 1 - 1e-4;
V = zeros(na, nz);                              % reuse V across rounds (warm start)
fprintf('%4s %10s %10s %10s\n', 'iter', 'r', 'K demand', 'K supply');
tic;
for iter = 1:20
    r = (rlo + rhi) / 2;
    [Ks, polA, mu, V] = household(r, wage(r), ag, zg, P, beta, sigma, V);
    fprintf('%4d %10.5f %10.4f %10.4f\n', iter, r, Kd(r), Ks);
    if Ks > Kd(r), rhi = r; else, rlo = r; end
    if abs(Ks - Kd(r)) < 1e-2 || rhi - rlo < 1e-6, break; end
end
fprintf('Time: %.1f seconds\n', toc);
fprintf('Equilibrium interest rate r = %.4f%% (versus 1/beta - 1 = %.4f%%)\n', 100 * r, 100 * (1 / beta - 1));

%% 3. Policy functions and the stationary asset distribution
figure('Name', 'Aiyagari');
subplot(1, 2, 1)
plot(ag, polA(:, [1 3 5]), 'LineWidth', 1.5); hold on; plot(ag, ag, 'k:');
xlim([0 15]); ylim([0 15]); xlabel('a'); ylabel('a'''); title('Savings policy'); grid on
legend('low z', 'middle z', 'high z', 'a'' = a', 'Location', 'northwest');
subplot(1, 2, 2)
bar(ag, sum(mu, 2), 1); xlim([0 20]);
xlabel('a'); ylabel('share'); title('Stationary asset distribution');
fprintf('Share of households at the borrowing limit a = 0: %.2f%%\n', 100 * sum(mu(1, :)));

%% Local functions
function [K, polA, mu, V] = household(r, w, ag, zg, P, beta, sigma, V)
%HOUSEHOLD Solve the household problem by VFI with Howard steps, then find the stationary distribution
na = numel(ag); nz = numel(zg);
u = @(c) c.^(1 - sigma) / (1 - sigma);
pol = ones(na, nz);
Util = zeros(na, na, nz);
for iz = 1:nz
    C = (1 + r) * ag + w * zg(iz) - ag';
    Ut = -1e10 * ones(na, na);
    Ut(C > 0) = u(C(C > 0));
    Util(:, :, iz) = Ut;
end
Upol = zeros(na, nz);
for it = 1:1000
    EV = V * P';
    Vn = V;
    for iz = 1:nz
        [Vn(:, iz), pol(:, iz)] = max(Util(:, :, iz) + beta * EV(:, iz)', [], 2);
        Upol(:, iz) = Util(sub2ind([na na], (1:na)', pol(:, iz)) + (iz - 1) * na * na);
    end
    if max(abs(Vn(:) - V(:))) < 1e-6, V = Vn; break; end
    V = Vn;
    % Howard: evaluate the current policy 30 times (much cheaper than taking the max)
    for h = 1:30
        EV = V * P';
        for iz = 1:nz
            V(:, iz) = Upol(:, iz) + beta * EV(pol(:, iz), iz);
        end
    end
end
polA = ag(pol);
% stationary distribution: iterate mu' = T(mu)
mu = ones(na, nz) / (na * nz);
for it = 1:3000
    mun = zeros(na, nz);
    for iz = 1:nz
        tmp = accumarray(pol(:, iz), mu(:, iz), [na 1]);
        mun = mun + tmp * P(iz, :);
    end
    if max(abs(mun(:) - mu(:))) < 1e-9, mu = mun; break; end
    mu = mun;
end
K = sum(sum(mu .* polA));
end

function [zgrid, P] = tauchen(N, rho, sigma, m)
zmax = m * sigma / sqrt(1 - rho^2);
zgrid = linspace(-zmax, zmax, N);
w = zgrid(2) - zgrid(1);
P = zeros(N, N);
for i = 1:N
    up = normcdf((zgrid - rho * zgrid(i) + w / 2) / sigma);
    lo = normcdf((zgrid - rho * zgrid(i) - w / 2) / sigma);
    P(i, :) = up - lo;
    P(i, 1) = up(1);
    P(i, N) = 1 - lo(N);
end
end
