rng(7);
% Johansen: 3 series, 1 cointegrating relation
T = 300; e = randn(T,3);
x = cumsum(e(:,1)); z = cumsum(e(:,3)); y = 0.5*x + e(:,2);
Y = [y x z];
tic; [h, p, stat, cv] = jcitest(Y); toc
disp(h)
[h2, p2] = jcitest(Y, 'model', 'H1*', 'display', 'off'); disp(cv)
Mdl = vecm(3, 1, 1); E = estimate(Mdl, Y); disp(E.Cointegration')
Yf = forecast(E, 5, Y(end-1:end,:)); disp(size(Yf))
[h3, p3, s3, c3] = egcitest([y x]); fprintf('EG: h=%d p=%.4f stat=%.3f cv=%.3f\n', h3, p3, s3, c3);
[h4, p4] = egcitest([cumsum(randn(T,1)) cumsum(randn(T,1))]); fprintf('EG spurious: h=%d p=%.3f\n', h4, p4);
% GJR / EGARCH
G = gjr('Constant', 0.05, 'GARCH', 0.85, 'ARCH', 0.05, 'Leverage', 0.1);
[v, r] = simulate(G, 3000);
EG = estimate(gjr(1,1), r); summarize(EG)
vf = forecast(EG, 3, r); disp(vf')
EM = egarch('Constant', -0.1, 'GARCH', 0.9, 'ARCH', 0.2, 'Leverage', -0.1);
[v2, r2] = simulate(EM, 3000);
EE = estimate(egarch(1,1), r2); disp([EE.Constant EE.GARCH{1} EE.ARCH{1} EE.Leverage{1}])
% Markov chain
mc = dtmc([0.9 0.1; 0.3 0.7], 'StateNames', {'Boom', 'Bust'})
xf = asymptotics(mc); disp(xf)
X = simulate(mc, 10); disp(size(X))
D = redistribute(mc, 5, 'X0', [1 0]); disp(D(end,:))
assert(isergodic(mc) && ~isreducible(mc))
% filters
t = (1:200)'; g = 0.01*t + sin(2*pi*t/20) + 0.3*sin(2*pi*t/3);
[tr, cy] = bkfilter(g); assert(sum(isnan(cy)) == 24)
[tr2, cy2] = cffilter(g); assert(~any(isnan(cy2)))
[tr3, cy3] = hfilter(g); assert(sum(isnan(tr3)) == 11)
fprintf('bk corr with 20-period cycle: %.3f\n', corr(cy(13:188), sin(2*pi*t(13:188)/20)));
fprintf('cf corr with 20-period cycle: %.3f\n', corr(cy2(20:180), sin(2*pi*t(20:180)/20)));
disp('ECON2 OK')
