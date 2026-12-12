rng(2);
x = (0:0.2:5)'; y = 2*x + 1 + 0.05*randn(size(x));
[f, gof] = fit(x, y, 'poly1');
assert(abs(f.p1 - 2) < 0.05 && abs(f.p2 - 1) < 0.1 && gof.rsquare > 0.99)
ci = confint(f); assert(ci(1,1) < f.p1 && f.p1 < ci(2,1))
assert(abs(f(1) - (f.p1 + f.p2)) < 1e-12)
y2 = 3*exp(-0.7*x) + 0.01*randn(size(x));
g = fit(x, y2, 'exp1'); assert(abs(g.a - 3) < 0.05 && abs(g.b + 0.7) < 0.02)
ft = fittype('a*exp(-b*x)+c');
h = fit(x, y2 + 0.5, ft, 'StartPoint', [1 1 0]); assert(abs(h.c - 0.5) < 0.05)
cv = coeffvalues(h); assert(numel(cv) == 3)
p = predint(f, 2.5); assert(p(1) < f(2.5) && f(2.5) < p(2))
s = fit(x, y2, 'smoothingspline'); assert(abs(s(1) - 3*exp(-0.7)) < 0.05)
figure; plot(g, x, y2);
f
assert(strcmp(dec2bin(10), '1010') && bin2dec('1010') == 10 && strcmp(dec2hex(255), 'FF') && hex2dec('ff') == 255 && strcmp(dec2bin(5, 8), '00000101'))
[n, d] = rat(0.75); assert(n == 3 && d == 4)
[tok, rem] = strtok('  hello world'); assert(strcmp(tok, 'hello') && strcmp(rem, ' world'))
C = mat2cell(magic(4), [2 2], [3 1]); assert(isequal(size(C{1,1}), [2 3]))
T = textscan('1,a\n2,b', '%f %s', 'Delimiter', ',');
assert(eomday(2024, 2) == 29 && eomday(2023, 2) == 28)
writematrix([1 2; 3 4], 'm1.csv'); copyfile('m1.csv', 'm2.csv'); assert(exist('m2.csv', 'file') > 0)
L = dir('*.csv'); assert(numel(L) >= 2)
movefile('m2.csv', 'm3.csv'); delete('m3.csv');
[r, lags] = xcorr([1 2 3], 'coeff'); assert(abs(r(lags == 0) - 1) < 1e-12)
[pxx, fr] = periodogram(sin(0.25*pi*(0:255))); [~, k] = max(pxx); assert(abs(fr(k) - 0.25*pi) < 0.05)
[pw, fw] = pwelch(randn(512, 1)); assert(numel(pw) == numel(fw))
Cv = conv2([1 2; 3 4], [1 1], 'same'); assert(isequal(Cv, [3 2; 7 4]))
assert(abs(besselj(0, 1) - 0.765197686557967) < 1e-12)
P = legendre(2, 0.5); assert(abs(P(1) - (-0.125)) < 1e-12)
assert(abs(moment([1 2 3 4], 2) - 1.25) < 1e-12)
try, mustBePositive(-1); error('x'); catch e, assert(contains(e.message, 'positive')); end
mustBeInteger(3);
[G, gid] = findgroups([3 1 3 2]'); assert(isequal(G', [3 1 3 2]))
m = splitapply(@mean, [10 20 30 40]', [1 2 1 2]'); assert(isequal(m', [20 30]))
N = histcounts2(randn(100,1), randn(100,1), [5 5]); assert(sum(N(:)) == 100)
sol = dde23(@(t, y, Z) -Z(:,1), 1, 1, [0 3]);
yv = deval(sol, [0.5 1.5]); assert(abs(yv(1) - 0.5) < 1e-4 && abs(yv(2) - (1 - 1.5 + 0.5^2/2)) < 1e-3)
H = hess(magic(4)); assert(all(abs(H(3:4, 1)) < 1e-10))
figure; polarplot(linspace(0, 2*pi, 50), 1 + cos(linspace(0, 2*pi, 50)));
figure; bar3(magic(3)); figure; imshow(rand(10)); figure; fsurf(@(x, y) x.^2 - y.^2, [-2 2]);
disp('TB3 OK')
assert(isequal(filter2([1 1; 1 1], magic(3)), [17 19 13; 21 23 9; 13 11 2]))
xx = (1:10)'; pw = fit(xx, 2*xx.^1.5, 'power1'); assert(abs(pw.b - 1.5) < 1e-6)
mp = containers.Map(["a", "b"], [1 2]); assert(mp('b') == 2)
assert(strcmp(rat(pi), '3 + 1/(7 + 1/16)'))
disp('TB3b OK')
