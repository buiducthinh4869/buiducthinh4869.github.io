%% THE HUGGETT MODEL IN CONTINUOUS TIME (HACT)
% The method of Achdou, Han, Lasry, Lions & Moll (2022, REStud):
%   - solve the HJB equation with an "upwind" finite-difference scheme and an implicit method
%     (implicit), using SPARSE MATRICES and A\b;
%   - the stationary distribution g solves A' g = 0 (the Kolmogorov Forward equation);
%   - the equilibrium interest rate r: total net assets = 0 (bonds in zero net supply).
% Households: max E int e^{-rho t} u(c) dt,  da = (z + r a - c) dt,  a >= amin,
% income z jumps between z1 and z2 with intensities lambda1, lambda2.
clear; close all;

%% 1. Parameters and grid
sigma = 2; rho = 0.05;
z = [0.1, 0.2]; la = [1.2, 1.2];
amin = -0.15; amax = 4;
I = 500;                                  % number of asset grid points
a = linspace(amin, amax, I)'; da = (amax - amin) / (I - 1);
aa = [a, a]; zz = ones(I, 1) * z;
Delta = 1000; maxit = 100; crit = 1e-6;
% income transition matrix (sparse, size 2I x 2I)
Aswitch = [-speye(I) * la(1), speye(I) * la(1); speye(I) * la(2), -speye(I) * la(2)];

%% 2. Equilibrium: bisection on r
rlo = 0.01; rhi = 0.045;
fprintf('%5s %10s %14s\n', 'iter', 'r', 'asset demand S(r)');
tic;
v0 = [];
for ir = 1:25
    r = (rlo + rhi) / 2;
    [g, adot, c, v0] = solve_huggett(r, a, da, aa, zz, Aswitch, sigma, rho, Delta, maxit, crit, v0);
    S = sum(sum(g .* aa)) * da;            % total net assets
    fprintf('%5d %10.5f %14.6f\n', ir, r, S);
    if S > 0, rhi = r; else, rlo = r; end
    if abs(S) < 1e-5, break; end
end
fprintf('Equilibrium interest rate r = %.4f (rho = %.2f); time %.1f seconds\n', r, rho, toc);
fprintf('Check: total density = %.6f (must be 1)\n', sum(g(:)) * da);

%% 3. Plots: saving and the distribution
figure('Name', 'Huggett HACT');
subplot(1, 2, 1)
plot(a, adot, 'LineWidth', 1.8); hold on; yline(0, 'k--');
xlabel('assets a'); ylabel('s(a,z) = da/dt'); title('Saving function');
legend('low z_1', 'high z_2', 'Location', 'northeast'); grid on; xlim([amin 1]);
subplot(1, 2, 2)
plot(a, g, 'LineWidth', 1.8);
xlabel('assets a'); ylabel('density g(a,z)'); title('Stationary distribution'); grid on; xlim([amin 1]);
sgtitle(sprintf('Continuous-time Huggett, r = %.4f', r));

%% 4. What does a sparse matrix look like? (spy)
A_last = build_A(adot, da, I, Aswitch);
figure('Name', 'Structure of the matrix A');
spy(A_last(1:60, 1:60)); title('First 60 rows/columns of the transition matrix A (sparse)');
fprintf('A is %dx%d but has only %d nonzeros (%.2f%%)\n', size(A_last, 1), size(A_last, 2), nnz(A_last), 100 * nnz(A_last) / numel(A_last));

%% Local functions
function [g, adot, c, v] = solve_huggett(r, a, da, aa, zz, Aswitch, sigma, rho, Delta, maxit, crit, v0)
I = numel(a);
if isempty(v0)
    v = (zz + r .* aa).^(1 - sigma) / (1 - sigma) / rho;   % initial guess
else
    v = v0;
end
for n = 1:maxit
    V = v;
    dVf = zeros(I, 2); dVb = zeros(I, 2);
    dVf(1:I-1, :) = (V(2:I, :) - V(1:I-1, :)) / da;
    dVf(I, :) = (zz(I, :) + r .* aa(I, :)).^(-sigma);       % upper bound: no saving
    dVb(2:I, :) = (V(2:I, :) - V(1:I-1, :)) / da;
    dVb(1, :) = (zz(1, :) + r .* aa(1, :)).^(-sigma);       % lower bound: borrowing limit
    cf = dVf.^(-1 / sigma); ssf = zz + r .* aa - cf;
    cb = dVb.^(-1 / sigma); ssb = zz + r .* aa - cb;
    c0 = zz + r .* aa;
    If = ssf > 0; Ib = ssb < 0; I0 = (1 - If - Ib);
    c = cf .* If + cb .* Ib + c0 .* I0;
    u = c.^(1 - sigma) / (1 - sigma);
    adot = ssf .* If + ssb .* Ib;
    A = build_A(adot, da, I, Aswitch);
    B = (1 / Delta + rho) * speye(2 * I) - A;
    b = u(:) + V(:) / Delta;
    v = reshape(B \ b, I, 2);
    if max(abs(v(:) - V(:))) < crit, break; end
end
% Kolmogorov Forward equation: A' g = 0, fix one element for a unique solution
AT = A';
bb = zeros(2 * I, 1);
i_fix = 1; bb(i_fix) = 0.1;
AT(i_fix, :) = [1, zeros(1, 2 * I - 1)];
gg = AT \ bb;
g = reshape(gg / (sum(gg) * da), I, 2);
end

function A = build_A(adot, da, I, Aswitch)
% transition matrix of the upwind scheme (three diagonals for each z)
X = -min(adot, 0) / da;
Y = -max(adot, 0) / da + min(adot, 0) / da;
Z = max(adot, 0) / da;
A1 = spdiags(Y(:, 1), 0, I, I) + spdiags(X(2:I, 1), -1, I, I) + spdiags([0; Z(1:I-1, 1)], 1, I, I);
A2 = spdiags(Y(:, 2), 0, I, I) + spdiags(X(2:I, 2), -1, I, I) + spdiags([0; Z(1:I-1, 2)], 1, I, I);
A = [A1, sparse(I, I); sparse(I, I), A2] + Aswitch;
end
