rng(3);
x = [5.1 4.9 5.6 5.8 6.0 5.2 5.5 4.8 5.9 5.4];
[h, p, ci, st] = ttest(x, 5);
assert(abs(st.tstat - (mean(x)-5)/(std(x)/sqrt(10))) < 1e-12 && abs(p - 2*tcdf(-abs(st.tstat), 9)) < 1e-12 && isequal(size(ci), [2 1]))
y = x + 0.3 + 0.1*randn(1,10);
[h2, p2] = ttest(x, y); [h3, p3] = ttest(x - y);  assert(abs(p2 - p3) < 1e-14)
[h, p, ci, st] = ttest2(x, y, 'Vartype', 'unequal'); assert(st.df < 18)
[h, p, ci, st] = vartest2(x, y); assert(abs(st.fstat - var(x)/var(y)) < 1e-12)
p = signrank(x, 5); assert(p > 0 && p < 1)
[p, h, st] = ranksum(x, y); assert(isfield(st, 'ranksum'))
g = [ones(1,10) 2*ones(1,10) 3*ones(1,10)]; yy = [x x+1 x+2];
[pa, tbl, sa] = anova1(yy, g, 'off'); assert(pa < 1e-6 && abs(tbl{2,5} - ((sum(10*(sa.means - mean(yy)).^2)/2)/(sum((yy - sa.means(g)).^2)/27))) < 1e-9)
pk = kruskalwallis(yy, g, 'off'); assert(pk < 0.01)
[h, p, k] = kstest(randn(200,1)); assert(p > 0.01)
[h, p] = kstest2(randn(100,1), randn(100,1) + 2); assert(h == 1)
[h, p, jb] = jbtest(randn(500,1)); assert(p > 0.01)
[h, p] = jbtest(exprnd(1, 500, 1)); assert(h == 1)
[h, p] = lillietest(randn(100,1)); assert(p > 0.01)
[h, p, st] = chi2gof(randn(300,1)); assert(p > 0.01)
[r, pv] = corr((1:20)', (1:20)'.^2 + randn(20,1)); assert(r > 0.9 && pv < 1e-6)
[r, pv] = corr((1:10)', [2 1 4 3 6 5 8 7 10 9]', 'Type', 'Spearman'); assert(abs(r - 0.9394) < 1e-3)
% nonlinear regression: y = b1*exp(-b2*x)
xx = linspace(0, 4, 40)'; yt = 3*exp(-0.7*xx) + 0.02*randn(40,1);
f = @(b, x) b(1)*exp(-b(2)*x);
[b, R, J, CovB, MSE] = nlinfit(xx, yt, f, [1 1]); assert(abs(b(1) - 3) < 0.05 && abs(b(2) - 0.7) < 0.03)
ci = nlparci(b, R, 'covar', CovB); assert(all(ci(:,1) < b(:) & b(:) < ci(:,2)))
mdl = fitnlm(xx, yt, f, [1 1]); assert(abs(mdl.Coefficients.Estimate(2) - b(2)) < 1e-8)
yp = predict(mdl, [0; 1]); assert(abs(yp(1) - b(1)) < 1e-10)
% bootstrap
bm = bootstrp(200, @mean, x'); assert(isequal(size(bm), [200 1]) && abs(mean(bm) - mean(x)) < 0.1)
ci = bootci(500, {@mean, x'}, 'Type', 'percentile'); assert(ci(1) < mean(x) && mean(x) < ci(2))
ci2 = bootci(500, {@mean, x'}); assert(ci2(1) < ci2(2))
% unit roots: random walk vs stationary AR(1)
rw = cumsum(randn(300,1)); ar = filter(1, [1 -0.5], randn(300,1));
[h, p, s, c] = adftest(rw, 'model', 'ARD'); assert(h == 0 && abs(c + 2.87) < 0.05)
[h, p] = adftest(ar, 'model', 'ARD', 'lags', 2); assert(h == 1 && p < 0.01)
[h, p] = pptest(ar, 'model', 'ARD', 'lags', 4); assert(h == 1)
[h, p, s] = kpsstest(ar, 'trend', false); assert(h == 0)
[h, p] = lbqtest(randn(300,1)); [h2, p2] = lbqtest(ar); assert(p2 < 0.01)
[h, p] = archtest(randn(500,1), 'Lags', 2); assert(p > 0.001)
% GARCH(1,1): recover parameters from a long simulation
G = garch('Constant', 0.1, 'GARCHLags', 1, 'ARCHLags', 1);
true_m = garch(1,1); 
T = 3000; e = zeros(T,1); s2 = 0.1/(1-0.85-0.1); s2v = zeros(T,1);
for t = 1:T, s2 = 0.1 + 0.85*s2 + 0.1*(t>1)*e(max(t-1,1))^2 + (t==1)*0.1*s2; s2v(t) = s2; e(t) = sqrt(s2)*randn; end
E = estimate(garch(1,1), e);
assert(abs(E.GARCH{1} - 0.85) < 0.06 && abs(E.ARCH{1} - 0.1) < 0.05)
v = infer(E, e); assert(numel(v) == T)
vf = forecast(E, 5, e); assert(numel(vf) == 5 && vf(5) > 0)
summarize(E)
rng(1);
M = garch('Constant', 0.05, 'GARCH', 0.8, 'ARCH', 0.1);
[v, y] = simulate(M, 2000); assert(numel(v) == 2000)
vf = forecast(M, 3); assert(abs(vf(3) - 0.5) < 1e-9)
M2 = garch(1,1); M2.Constant = 0.05; M2.GARCH = {0.8}; M2.ARCH = {0.1}; M2.Offset = 0;
vi = infer(M2, y); assert(numel(vi) == 2000)
E = estimate(garch(1,1), y); vf2 = forecast(E, 2, 'Y0', y(1:500)); assert(numel(vf2) == 2)
[h, p] = kstest(randn(30,1) - 2, 'Tail', 'larger'); assert(h == 1)
[h, p] = kstest(randn(30,1) - 2, 'Tail', 'smaller'); assert(h == 0)
g = [2 2 2 1 1 1 3 3 3]'; v = [5 6 7 1 2 3 8 9 9]'; m = grpstats(v, g); assert(isequal(m', [2 6 26/3]) || max(abs(m' - [2 6 26/3])) < 1e-12)
m2 = grpstats([v 2*v], g); assert(isequal(size(m2), [3 2]))
[h, p, ci] = ztest(randn(20,1)+3, 3, 1, 'Tail', 'right'); assert(isinf(ci(2)))
[h, p, ci] = vartest2(randn(20,1), randn(20,1), 'Tail', 'left'); assert(ci(1) == 0)
ci = bootci(300, @mean, randn(40,1)); assert(numel(ci) == 2)
[r, pv] = corr([1 2 3 4 5 6]', [2 1 4 3 6 5]', 'Type', 'Spearman'); assert(abs(pv - 0.0583) < 0.001)
x = randn(30,1) + 1; y = randn(25,1); [p, h, st] = ranksum(x, y); assert(st.zval > 0)
disp('HTESTS OK')
