% global optimization (stochastic: check that the known global minimum is found)
rng(1);
ras = @(x) 20 + x(1)^2 + x(2)^2 - 10*(cos(2*pi*x(1)) + cos(2*pi*x(2)));
[x, f] = ga(ras, 2, [], [], [], [], [-5 -5], [5 5]); assert(f < 1e-6 && norm(x) < 1e-3)
[x, f] = particleswarm(ras, 2, [-5 -5], [5 5]); assert(f < 1e-6)
[x, f] = patternsearch(@(x) (x(1)-1)^2 + (x(2)+2)^2, [0 0]); assert(norm(x - [1 -2]) < 1e-5)
[x, f] = patternsearch(@(x) x(1) + x(2), [0 0], [], [], [], [], [-1 -1], [1 1]); assert(abs(f + 2) < 1e-6)
[x, f] = simulannealbnd(@(x) (x-3)^2, 0, -10, 10); assert(abs(x - 3) < 1e-3)
pr = createOptimProblem('fmincon', 'objective', @(x) x^4 - 3*x^2 + x, 'x0', 2, 'lb', -3, 'ub', 3);
[x, f] = run(MultiStart('Display', 'off'), pr, 10); assert(abs(x + 1.3008) < 1e-3)
[x, f] = run(GlobalSearch('Display', 'off'), pr); assert(abs(x + 1.3008) < 1e-3)
% intlinprog: knapsack
[x, f] = intlinprog(-[10 13 18 31], 1:4, [2 3 4 7], 11, [], [], zeros(4,1), ones(4,1)); assert(abs(f + 49) < 1e-9)
% lsqnonneg, lsqlin
C = [1 0; 0 1; 1 1]; d = [1; -1; 2];
x = lsqnonneg(C, d); assert(all(x >= 0) && abs(x(2)) < 1e-12)
x2 = lsqlin(C, d, [], [], [1 1], 1); assert(abs(sum(x2) - 1) < 1e-8)
x3 = lsqlin(C, d, [], [], [], [], [0;0], [10;10]); assert(norm(x3 - x) < 1e-8)
% fminimax
[x, fv, mx] = fminimax(@(x) [abs(x - 1); abs(x + 3)], 0); assert(abs(x + 1) < 1e-6 && abs(mx - 2) < 1e-6)
% bvp4c: y'' = -y, y(0) = 0, y(pi/2) = 1  -> y = sin(x)
solinit = bvpinit(linspace(0, pi/2, 10), [0 1]);
sol = bvp4c(@(x, y) [y(2); -y(1)], @(ya, yb) [ya(1); yb(1) - 1], solinit);
yy = deval(sol, [0.3 1.0]); assert(max(abs(yy(1,:) - sin([0.3 1.0]))) < 1e-3)
% interpolation
[X1, X2, X3] = ndgrid(1:3, 1:4, 1:2); V = X1 + 10*X2 + 100*X3;
assert(abs(interpn(X1, X2, X3, V, 2.5, 1.5, 1.5) - (2.5 + 15 + 150)) < 1e-12)
[X, Y, Z] = meshgrid(1:4, 1:3, 1:2); W = X + 10*Y + 100*Z;
assert(abs(interp3(X, Y, Z, W, 2.5, 1.5, 1.5) - (2.5 + 15 + 150)) < 1e-12)
F = scatteredInterpolant([0 1 0 1]', [0 0 1 1]', [0 1 1 2]'); assert(abs(F(0.5, 0.5) - 1) < 1e-12)
pp = spline(0:4, (0:4).^2); assert(abs(ppval(pp, 2.5) - 6.25) < 1e-10)
[b, c] = unmkpp(pp); assert(isequal(size(c), [4 4]))
m = makima(0:5, [0 1 4 9 16 25], 2.5); assert(abs(m - 6.25) < 0.1)
% fft
x = [1 2 3 4]; X = fft(x); assert(max(abs(X - [10, -2+2i, -2, -2-2i])) < 1e-12)
assert(isreal(ifft(X)) && max(abs(ifft(X) - x)) < 1e-12)
y = filtfilt(ones(1,3)/3, 1, [1 2 3 4 5 6 7 8]); assert(numel(y) == 8)
% containers.Map
M = containers.Map(); M('an') = 3; M('binh') = [1 2];
assert(M.Count == 2 && isKey(M, 'an') && isequal(M('binh'), [1 2]))
k = keys(M); assert(strcmp(k{1}, 'an'))
N = M; N('chi') = 5; assert(M.Count == 3)          % handle semantics
remove(M, 'an'); assert(~isKey(M, 'an'))
D = containers.Map({'a', 'b'}, {1, 2}); v = values(D); assert(v{2} == 2)
E = containers.Map('KeyType', 'double', 'ValueType', 'any'); E(3) = 'x'; assert(strcmp(E(3), 'x'))
% parfor
s = 0; parfor kk = 1:4, s = s + kk; end; assert(s == 10)
% review cases
xr = randn(1,100); assert(isreal(ifft(fft(xr)))); assert(isreal(ifft2(fft2(randn(6,6)))))
assert(isreal(ifft(fft(randn(10,1)).*fft(randn(10,1)))))
o = optimoptions('ga', 'Display', 'off');
xi = ga(@(x) (x(1)-2.3)^2 + (x(2)-1.7)^2, 2, [], [], [], [], [-5 -5], [5 5], [], [1 2], o); assert(isequal(xi, [2 2]))
xu = ga(@(x) (x-50)^2, 1, [], [], [], [], [], [], [], [], o); assert(abs(xu - 50) < 1e-4)
F = scatteredInterpolant([0 1 0 1 0.5]', [0 0 1 1 0.5]', [1 3 4 6 3.5]'); assert(abs(F(2, 2) - 11) < 1e-9)
[A, B] = ndgrid(1:5, 1:5); W = A.^3 + B.^2;
v1 = interpn(A, B, W, 2.5, 2.5, 'makima'); v2 = interpn(A, B, W, 2.5, 2.5, 'linear'); assert(abs(v1 - v2) > 0.5)
assert(abs(interpn(W, 2, 3) - W(2,3)) < 1e-12)
pp3 = mkpp([0 1 2], [1 0; 2 1; 3 0; 4 1], 2); v = ppval(pp3, [0.5 1.5]); assert(isequal(size(v), [2 2]) && abs(v(1,1) - 0.5) < 1e-12 && abs(v(2,2) - 3) < 1e-12)
pp2 = spline(0:4, [0:4; (0:4).^2]); w = ppval(pp2, 2.5); assert(abs(w(1) - 2.5) < 1e-12 && abs(w(2) - 6.25) < 1e-10)
mm = containers.Map(); mm('a') = 1; assert(mm.isKey('a')); kk2 = mm.keys(); assert(strcmp(kk2{1}, 'a')); vv = mm.values; assert(vv{1} == 1); mm.remove('a'); assert(mm.Count == 0)
disp('TOOLBOX2 OK')
