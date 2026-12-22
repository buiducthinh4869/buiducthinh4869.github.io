%% 2.7: reference values from published examples, statsmodels or closed forms
rng(0); assert(max(abs(randn(1,5) - [0.5377 1.8339 -2.2588 0.8622 0.3188])) < 5e-5)
rng(42); r = randi(10,1,5); assert(isequal(r, [4 10 8 6 2]))
rng(0); assert(isequal(randperm(6), [6 3 5 1 2 4]))
% graphics objects
h = plot(1:3); h.LineWidth = 3; ax = gca; ax.XLim = [0 4]; ax.Title.String = 'T'; assert(h.LineWidth == 3 && isequal(ax.XLim, [0 4]) && isequal(ax.Title.String, 'T'))
% categorical, dictionary, timetable
c = categorical({'b','a','b'}); assert(isequal(countcats(c), [1 2]) && isequal(c == 'b', [true false true]) && isequal(categories(c), {'a';'b'}))
d = dictionary(["x","y"], [1 2]); d("z") = 5; assert(d("y") == 2 && numEntries(d) == 3 && isKey(d,"z") && ~isKey(d,"w"))
tt = timetable(datetime(2020,1,(1:40)'), (1:40)'); M = retime(tt, 'monthly', 'mean'); assert(isequal(M.Var1, [16; 36]) && isequal(size(tt), [40 1]))
T = table([1;2],[3;4],[5;6],'VariableNames',{'id','a','b'}); S = stack(T, {'a','b'}, 'NewDataVariableName','v'); assert(isequal(S.v, [3;5;4;6]))
U = unstack(S, 'v', 'v_Indicator'); assert(isequal(U.a, [3;4]) && isequal(U.b, [5;6]))
s = evalc('disp(7)'); assert(~isempty(strfind(s, '7')))
% numerics
A = [1 2;3 4]; assert(norm(logm(expm(A)) - A) < 1e-12 && norm(funm(A, @exp) - expm(A)) < 1e-10)
G = digraph([1 1 2 3 4],[2 3 4 4 5],[1 4 2 1 3]); [p, w] = shortestpath(G, 1, 5); assert(isequal(p, [1 2 4 5]) && w == 6 && isequal(toposort(G), 1:5))
sol = pdepe(0, @(x,t,u,q) deal(1,q,0), @(x) sin(pi*x), @(xl,ul,xr,ur,t) deal(ul,0,ur,0), linspace(0,1,41), [0 .1 .2]); assert(abs(sol(3,21) - exp(-pi^2*.2)) < 5e-4)
[t, y] = ode15i(@(t,y,yp) yp + y, [0 1], 1, -1); assert(abs(y(end) - exp(-1)) < 1e-3)
x = optimvar('x', 3, 1, 'Type', 'integer', 'LowerBound', 0, 'UpperBound', 1); P = optimproblem('ObjectiveSense', 'max'); P.Objective = [3 4 5]*x; P.Constraints.w = [2 3 4]*x <= 5; [sl, f] = solve(P); assert(f == 7 && isequal(sl.x, [1;1;0]))
[z, f] = coneprog([1;1], secondordercone(eye(2),[0;0],[0;0],-1)); assert(abs(f + sqrt(2)) < 1e-6)
% econometrics: Nile data, local level model (Durbin and Koopman: 15099 and 1469.1)
nile = [1.120000000000000000e+03 1.160000000000000000e+03 9.630000000000000000e+02 1.210000000000000000e+03 1.160000000000000000e+03 1.160000000000000000e+03 8.130000000000000000e+02 1.230000000000000000e+03 1.370000000000000000e+03 1.140000000000000000e+03 9.950000000000000000e+02 9.350000000000000000e+02 1.110000000000000000e+03 9.940000000000000000e+02 1.020000000000000000e+03 9.600000000000000000e+02 1.180000000000000000e+03 7.990000000000000000e+02 9.580000000000000000e+02 1.140000000000000000e+03 1.100000000000000000e+03 1.210000000000000000e+03 1.150000000000000000e+03 1.250000000000000000e+03 1.260000000000000000e+03 1.220000000000000000e+03 1.030000000000000000e+03 1.100000000000000000e+03 7.740000000000000000e+02 8.400000000000000000e+02 8.740000000000000000e+02 6.940000000000000000e+02 9.400000000000000000e+02 8.330000000000000000e+02 7.010000000000000000e+02 9.160000000000000000e+02 6.920000000000000000e+02 1.020000000000000000e+03 1.050000000000000000e+03 9.690000000000000000e+02 8.310000000000000000e+02 7.260000000000000000e+02 4.560000000000000000e+02 8.240000000000000000e+02 7.020000000000000000e+02 1.120000000000000000e+03 1.100000000000000000e+03 8.320000000000000000e+02 7.640000000000000000e+02 8.210000000000000000e+02 7.680000000000000000e+02 8.450000000000000000e+02 8.640000000000000000e+02 8.620000000000000000e+02 6.980000000000000000e+02 8.450000000000000000e+02 7.440000000000000000e+02 7.960000000000000000e+02 1.040000000000000000e+03 7.590000000000000000e+02 7.810000000000000000e+02 8.650000000000000000e+02 8.450000000000000000e+02 9.440000000000000000e+02 9.840000000000000000e+02 8.970000000000000000e+02 8.220000000000000000e+02 1.010000000000000000e+03 7.710000000000000000e+02 6.760000000000000000e+02 6.490000000000000000e+02 8.460000000000000000e+02 8.120000000000000000e+02 7.420000000000000000e+02 8.010000000000000000e+02 1.040000000000000000e+03 8.600000000000000000e+02 8.740000000000000000e+02 8.480000000000000000e+02 8.900000000000000000e+02 7.440000000000000000e+02 7.490000000000000000e+02 8.380000000000000000e+02 1.050000000000000000e+03 9.180000000000000000e+02 9.860000000000000000e+02 7.970000000000000000e+02 9.230000000000000000e+02 9.750000000000000000e+02 8.150000000000000000e+02 1.020000000000000000e+03 9.060000000000000000e+02 9.010000000000000000e+02 1.170000000000000000e+03 9.120000000000000000e+02 7.460000000000000000e+02 9.190000000000000000e+02 7.180000000000000000e+02 7.140000000000000000e+02 7.400000000000000000e+02]';
[E, p] = estimate(ssm(1,NaN,1,NaN,'StateType',2), nile, [40;100], 'Display', 'off'); assert(abs(p(1)^2/1469.1 - 1) < .01 && abs(p(2)^2/15099 - 1) < .003)
rng(1); X = randn(80,2); y = 1 + X*[2;-1] + randn(80,1); m = fitlm(X, y);
[~, se] = hac(X, y, 'type', 'HC', 'weights', 'CLM', 'display', 'off'); assert(max(abs(se - m.Coefficients.SE)) < 1e-10)
[h, pv, st] = lratiotest(-10, -14, 2); assert(h && abs(pv - exp(-4)) < 1e-12 && st == 8)
g = repmat((1:8)', 10, 1); T = table(X(:,1), g, y, 'VariableNames', {'x','g','y'}); L = fitlme(T, 'y ~ x + (1|g)'); assert(L.LogLikelihood >= -200 && numel(randomEffects(L)) == 8)
ph = mle(y); assert(abs(ph(1) - mean(y)) < 1e-10 && abs(ph(2) - std(y,1)) < 1e-10)
Po = estimate(bayeslm(2), X, y, 'Display', false); assert(max(abs(Po.Mu - m.Coefficients.Estimate)) < 1e-8)
% finance (documented examples: 13.70, 6.35; 50.03%; 12.01%)
[cl, pu] = blsprice(100, 95, .1, .25, .5); assert(abs(cl - 13.6953) < 1e-4 && abs(pu - 6.3497) < 1e-4)
assert(abs(blsimpv(100, 95, .1, .25, cl) - .5) < 1e-8 && abs(irr([-100000 10000 20000 30000 40000 50000]) - .1201) < 1e-4)
[rk, rt, wt] = portopt([.1 .2 .15], [.005 -.01 .004;-.01 .04 -.002;.004 -.002 .023], 4); assert(max(abs(rk' - [.0392 .0701 .1192 .2000])) < 1e-4)
% learning
rng(2); X = randn(120,2); k = double(X(:,1) + X(:,2) > 0); C = fitcknn(X, k); assert(resubLoss(C) == 0)
S = fitcsvm(X, k); assert(resubLoss(S) < .06 && S.Beta(1) > 0 && S.Beta(2) > 0)
Tr = fitctree(X, k); assert(resubLoss(Tr) < .1 && isequal(sum(sum(confusionmat(k, predict(Tr, X)))), 120))
Z = linkage([0;1;10;11.5]); assert(isequal(Z(:,3)', [1 1.5 9]) && isequal(numel(unique(cluster(Z,'maxclust',2))), 2))
disp('UPGRADE27 OK')
