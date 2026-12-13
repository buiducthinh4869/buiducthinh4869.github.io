%% GETTING STARTED WITH MATLAB WEB
% Every block that starts with %% is a "section". Put the cursor in a section and
% press Ctrl+Enter to run just that section, or press Run (F5) to run the whole file.
% A ; at the end of a line hides the result; drop the ; to see the value in the Command Window.

%% 1. Numbers, vectors and matrices
a = 3
b = [1 2 3]            % row vector
c = [1; 2; 3]          % column vector
A = [2 1; 1 3]         % 2x2 matrix
x = A \ [1; 2]         % solve A*x = [1;2]
k = linspace(0, 10, 5) % 5 equally spaced points from 0 to 10

%% 2. Element-wise and matrix operations
y = b .^ 2             % square each element
z = b * c              % inner product (1x3 times 3x1)
B = A'                 % transpose
eig(A)                 % eigenvalues

%% 3. Indexing: MATLAB counts from 1; end means the last element
v = 10:10:100;
v(1)
v(end)
v(end-2:end)
v(v > 70)              % select by a condition

%% 4. Loops and conditions
tong = 0;
for t = 1:5
    tong = tong + t^2;
end
fprintf('Sum of squares 1..5 = %d\n', tong);

n = 0;
while 2^n < 1000
    n = n + 1;
end
fprintf('The smallest power of 2 above 1000 is 2^%d = %d\n', n, 2^n);

%% 5. Anonymous functions and local functions
u = @(c, sigma) (c.^(1-sigma) - 1) ./ (1 - sigma);   % CRRA utility
u(2, 2)
fprintf('Utility at c = 2: %.4f\n', u(2, 2));
[m, s] = thongke([4 8 15 16 23 42])

%% 6. Structs and cells: organizing model parameters
par.alpha = 0.33;
par.beta  = 0.96;
par.delta = 0.08;
par
ten = {'Solow', 'Ramsey', 'RBC'};
for i = 1:numel(ten)
    fprintf('Model %d: %s\n', i, ten{i});
end

%% 7. Plots
kgrid = linspace(0.01, 10, 200);
f = kgrid .^ par.alpha;
figure;
plot(kgrid, f, 'LineWidth', 2); hold on
plot(kgrid, par.delta * kgrid, 'r--', 'LineWidth', 1.5);
xlabel('k'); ylabel('y');
title('Production function and depreciation line');
legend('f(k) = k^\alpha', '\delta k', 'Location', 'northwest');
grid on

%% Local functions go at the end of the script
function [trungbinh, dolech] = thongke(x)
%THONGKE Return the mean and standard deviation of a vector x
trungbinh = mean(x);
dolech = std(x);
end
