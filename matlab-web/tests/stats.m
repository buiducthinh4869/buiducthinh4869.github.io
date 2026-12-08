% Statistics / econometrics subset
rng(1);
n = 200; X = [randn(n,1), rand(n,1)];
y = 1 + 2*X(:,1) - 0.5*X(:,2) + 0.3*randn(n,1);
b = regress(y, [ones(n,1) X]);
[b2, bint, r, rint, st] = regress(y, [ones(n,1) X]);
assert(max(abs(b - [ones(n,1) X] \ y)) < 1e-10)
assert(st(1) > 0.9 && st(1) < 1)
mdl = fitlm(X, y)
assert(max(abs(mdl.Coefficients.Estimate - b)) < 1e-10)
assert(abs(mdl.Rsquared.Ordinary - st(1)) < 1e-12)
yh = predict(mdl, [0 0]); assert(abs(yh - b(1)) < 1e-12)
ci = coefCI(mdl); assert(all(ci(:,1) < b & b < ci(:,2)))
% logit
z = double(rand(n,1) < 1 ./ (1 + exp(-(0.5 + X(:,1)))));
[bl, dev, s] = glmfit(X(:,1), z, 'binomial');
assert(abs(bl(2) - 1) < 0.6 && dev > 0)
% distributions
assert(abs(poisspdf(2, 3) - 9*exp(-3)/2) < 1e-14)
assert(abs(binopdf(1, 3, 0.5) - 0.375) < 1e-14)
pd = makedist('Normal', 'mu', 1, 'sigma', 2)
assert(abs(cdf(pd, 1) - 0.5) < 1e-14 && abs(icdf(pd, 0.975) - (1 + 2*1.959963984540054)) < 1e-9)
assert(abs(pdf('Normal', 0, 0, 1) - 1/sqrt(2*pi)) < 1e-14)
pf = fitdist(randn(500,1)*2 + 3, 'Normal'); assert(abs(pf.mu - 3) < 0.3 && abs(mean(pf) - pf.mu) < 1e-12)
r1 = random(pd, 1000, 1); assert(isequal(size(r1), [1000 1]))
g = gamrnd(2, 3, 2000, 1); assert(abs(mean(g) - 6) < 0.5)
M = mvnrnd([0 0], [1 0.5; 0.5 1], 3000); C = cov(M); assert(abs(C(1,2) - 0.5) < 0.08)
% descriptive
v = [1 2 3 4 10];
assert(abs(skewness(v) - 36/10^1.5) < 1e-12); assert(abs(kurtosis(v) - 2.788) < 1e-12)
assert(isequal(range(v), 9)); assert(abs(mad(v) - 2.4) < 1e-12)
zz = zscore(v); assert(abs(mean(zz)) < 1e-12 && abs(std(zz) - 1) < 1e-12)
assert(isequal(movmean([1 2 3 4 5], 3), [1.5 2 3 4 4.5]))
dt = detrend((1:10)'); assert(max(abs(dt)) < 1e-12)
[tr, cy] = hpfilter((1:20)'.^1.5, 1600); assert(max(abs(tr + cy - ((1:20)'.^1.5))) < 1e-10)
a = autocorr(randn(500,1), 5); assert(a(1) == 1 && numel(a) == 6)
[f, xi] = ksdensity(randn(300,1)); assert(numel(f) == 100 && abs(trapz(xi, f) - 1) < 0.02)
iq = iqr(v); 
disp('STATS OK')
