%% OPTIMIZATION AND STATIC GENERAL EQUILIBRIUM
% Compare numerical solutions (fmincon, fsolve, fminsearch, fzero) with analytical ones.
clear; close all;

%% 1. The consumer problem: max x1^a x2^(1-a) s.t. p1 x1 + p2 x2 <= m
a = 0.3; p = [2; 5]; m = 100;
negU = @(x) -(x(1)^a * x(2)^(1 - a));
opts = optimoptions('fmincon', 'Display', 'off');
x_num = fmincon(negU, [1; 1], p', m, [], [], [1e-6; 1e-6], [], [], opts);
x_ana = [a * m / p(1); (1 - a) * m / p(2)];
fprintf('Cobb-Douglas demand: numerical = [%.4f %.4f], analytical = [%.4f %.4f]\n', x_num, x_ana);

%% 2. Cournot competition with n firms: P(Q) = A - b Q, marginal costs c_i
A = 100; b = 1; cmc = [10; 20; 30];
foc = @(q) A - b * sum(q) - b * q - cmc;     % first-order condition of each firm
q = fsolve(foc, ones(3, 1), optimoptions('fsolve', 'Display', 'off'));
N = numel(cmc);
q_ana = (A - (N + 1) * cmc + sum(cmc)) / ((N + 1) * b);
disp(table_like({'Firm', 'q (fsolve)', 'q (analytical)'}, [(1:N)' q q_ana]));
fprintf('Market price P = %.4f\n', A - b * sum(q));

%% 3. A 2-person, 2-good exchange economy (Edgeworth box)
% Person i has Cobb-Douglas utility with parameter a(i) and endowment e(i,:)
ai = [0.4; 0.7];
e = [1 2; 3 1];                     % rows: people, columns: goods
% Normalize p2 = 1 and find p1 that clears the market for good 1 (Walras' law)
excess = @(p1) sum(ai .* (e * [p1; 1]) / p1) - sum(e(:, 1));
p1 = fzero(excess, [0.01 100]);
inc = e * [p1; 1];
x1 = ai .* inc / p1; x2 = (1 - ai) .* inc;
fprintf('Equilibrium price p1/p2 = %.4f\n', p1);
fprintf('Allocation: person 1 = (%.3f, %.3f), person 2 = (%.3f, %.3f)\n', x1(1), x2(1), x1(2), x2(2));
fprintf('Check the market for good 2: demand - supply = %.2e\n', sum(x2) - sum(e(:, 2)));

%% 4. Maximum likelihood (MLE) with fminsearch
rng(7);
data = 2 + 1.5 * randn(500, 1);
nll = @(th) sum(0.5 * log(2 * pi * th(2)^2) + (data - th(1)).^2 / (2 * th(2)^2));
th = fminsearch(nll, [0 1]);
fprintf('MLE: mu = %.4f (mean = %.4f), sigma = %.4f (std divided by N = %.4f)\n', th(1), mean(data), abs(th(2)), std(data, 1));

%% 5. Plot of excess demand against the price
pg = linspace(0.1, 3, 200);
ez = arrayfun(excess, pg);
figure;
plot(pg, ez, 'LineWidth', 2); hold on
yline(0, 'k--'); xline(p1, 'r:', 'p^*');
xlabel('p_1 / p_2'); ylabel('excess demand for good 1'); title('Excess demand and the equilibrium price'); grid on

%% Local function: print a simple table
function s = table_like(head, M)
s = sprintf('%12s', head{:});
for i = 1:size(M, 1)
    s = [s, newline, sprintf('%12.4f', M(i, :))];
end
end
