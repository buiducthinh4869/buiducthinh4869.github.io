%% AIYAGARI WITH EGM AND THE YOUNG DISTRIBUTION (MATLAB Web's HA toolkit)
% Households: max E sum beta^t u(c), a' = (1+r)a + w z - c, a' >= 0.
% rouwenhorst, young_transition and markov_stationary are additions of
% MATLAB Web (MATLAB itself does not ship them; in MATLAB you write them yourself or
% use the toolkits of Kopecky, QuantEcon...). Try: profile on / profile viewer.
clear; close all;

%% 1. Parameters and the income process
beta = 0.96; sigma = 2; alpha = 0.36; delta = 0.08;
[lz, P] = rouwenhorst(0.9, 0.2 * sqrt(1 - 0.9^2), 7);   % log z, standard deviation 0.2
z = exp(lz)';
piz = markov_stationary(P);
z = z / (z * piz);                                        % mean effective labour = 1
na = 250; amax = 80;
ag = amax * linspace(0, 1, na)'.^2;                       % grid denser near the borrowing limit

%% 2. Equilibrium: bisection on r
Kd = @(r) (alpha / (r + delta))^(1 / (1 - alpha));
wage = @(r) (1 - alpha) * Kd(r)^alpha;
rlo = 0.01; rhi = 1 / beta - 1 - 1e-4;
C = [];
tic;
for it = 1:25
    r = (rlo + rhi) / 2;
    [Ks, ap, D, C] = egm_household(r, wage(r), ag, z, P, beta, sigma, C);
    if Ks > Kd(r), rhi = r; else, rlo = r; end
    if rhi - rlo < 1e-5, break; end
end
fprintf('r* = %.4f%%, K = %.3f, after %d bisection steps (%.1f seconds)\n', 100 * r, Ks, it, toc);

%% 3. Results
figure;
subplot(2, 1, 1);
plot(ag, ap(:, [1 4 7]) - ag, 'LineWidth', 1.4); hold on; yline(0, ':');
xlim([0 30]); title('Net saving a'' - a'); xlabel('a');
legend('low z', 'middle z', 'high z');
subplot(2, 1, 2);
fa = sum(D, 2);
bar(ag(1:120), fa(1:120)); title('Asset distribution (stationary)'); xlabel('a');
fprintf('Share of households at the borrowing limit: %.1f%%\n', 100 * fa(1));
w = D(:); [as, k] = sort(repmat(ag, 7, 1)); w = w(k);
L = cumsum(as .* w) / sum(as .* w);                % Lorenz curve
g = 1 - 2 * trapz([0; cumsum(w)], [0; L]);
fprintf('Wealth Gini coefficient: %.3f\n', g);

function [K, ap, D, C] = egm_household(r, w, ag, z, P, beta, sigma, C)
% Endogenous grid method (Carroll 2006) + Young (2010) distribution
na = numel(ag); nz = numel(z);
R = 1 + r;
if isempty(C), C = R * ag + w * z; end            % initial guess: consume everything
for it = 1:2000
    EMU = beta * R * (C.^(-sigma)) * P';           % E[u'(c')] for each (a', z)
    c_endo = EMU.^(-1 / sigma);                    % today's c for each a' on the grid
    a_endo = (c_endo + ag - w * z) / R;            % today's a that leads to a'
    Cn = zeros(na, nz);
    for j = 1:nz
        Cn(:, j) = interp1(a_endo(:, j), c_endo(:, j), ag, 'linear', 'extrap');
        bind = ag < a_endo(1, j);                  % borrowing limit binds
        Cn(bind, j) = R * ag(bind) + w * z(j);
    end
    if max(abs(Cn(:) - C(:))) < 1e-9, C = Cn; break; end
    C = Cn;
end
ap = R * ag + w * z - C;
T = young_transition(ap, ag, P);
D = reshape(markov_stationary(T), na, nz);
K = sum(D(:) .* repmat(ag, nz, 1));
end
