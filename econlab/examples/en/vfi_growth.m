%% VALUE FUNCTION ITERATION: THE STOCHASTIC GROWTH MODEL
%   max E sum beta^t log(c_t)
%   s.t. c + k' = z k^alpha + (1-delta) k,  log z' = rho log z + eps
% Discretize z with Tauchen (1986) and iterate on a VECTORIZED value function
% (much faster than three nested for loops).
clear; close all;

%% 1. Parameters and grids
alpha = 0.33; beta = 0.96; delta = 0.10;
rho = 0.90; sigma_e = 0.02;
nz = 7; nk = 300;
[zgrid, P] = tauchen(nz, rho, sigma_e, 3);
zgrid = exp(zgrid);                                  % levels of z
kss = ((1 / beta - 1 + delta) / alpha)^(1 / (alpha - 1));
kgrid = linspace(0.5 * kss, 1.6 * kss, nk)';
fprintf('deterministic k* = %.4f; the k grid has %d points, z has %d states\n', kss, nk, nz);

%% 2. Period utility U(k, k'; z) for every combination (computed once)
% Cres(i, j, iz) = z k_i^alpha + (1-delta) k_i - k'_j
U = zeros(nk, nk, nz);
for iz = 1:nz
    C = zgrid(iz) * kgrid.^alpha + (1 - delta) * kgrid - kgrid';   % nk x nk
    Ut = -1e10 * ones(nk, nk);
    Ut(C > 0) = log(C(C > 0));
    U(:, :, iz) = Ut;
end

%% 3. Value function iteration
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
fprintf('Converged after %d iterations, error %.2e, time %.2f seconds\n', it, dist, toc);
kpol = kgrid(pol);
cpol = zgrid .* kgrid.^alpha + (1 - delta) * kgrid - kpol;

%% 4. Plots of the value and policy functions
figure('Name', 'VFI');
subplot(1, 2, 1)
plot(kgrid, V(:, [1 4 7]), 'LineWidth', 1.5);
xlabel('k'); ylabel('V(k,z)'); title('Value function'); grid on
legend('low z', 'middle z', 'high z', 'Location', 'southeast');
subplot(1, 2, 2)
plot(kgrid, kpol(:, [1 4 7]), 'LineWidth', 1.5); hold on
plot(kgrid, kgrid, 'k:');
xlabel('k'); ylabel('k'''); title('Policy function k''(k,z)'); grid on

%% 5. Simulate 500 periods
rng(2024);
T = 500; iz = 4; ik = round(nk / 2);
ksim = zeros(T, 1); zsim = zeros(T, 1);
cdf = cumsum(P, 2);
for t = 1:T
    ksim(t) = kgrid(ik); zsim(t) = zgrid(iz);
    ik = pol(ik, iz);
    iz = find(rand <= cdf(iz, :), 1);
end
figure('Name', 'Simulation');
subplot(2, 1, 1); plot(ksim, 'LineWidth', 1); ylabel('k_t'); title('Simulated capital'); grid on
subplot(2, 1, 2); histogram(ksim(101:end), 25); xlabel('k'); title('Distribution of k (first 100 periods dropped)');
fprintf('Mean simulated k = %.4f (deterministic k* = %.4f)\n', mean(ksim(101:end)), kss);

%% Local function: Tauchen (1986)
function [zgrid, P] = tauchen(N, rho, sigma, m)
%TAUCHEN Discretize the AR(1) z' = rho z + e, e ~ N(0, sigma^2)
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
