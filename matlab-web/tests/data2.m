rng(11);
X = randn(200, 3) * [2 0 0; 0.5 1 0; 0 0 0.2];
[coeff, score, latent, ~, explained, mu] = pca(X);
assert(abs(sum(explained) - 100) < 1e-9 && issorted(flipud(latent)) && max(abs(score*coeff' + mu - X), [], 'all') < 1e-10)
Y = [randn(50,2); randn(50,2) + 5];
[idx, C] = kmeans(Y, 2, 'Replicates', 3);
assert(numel(unique(idx(1:50))) == 1 && numel(unique(idx(51:100))) == 1 && idx(1) ~= idx(100))
n = 100; Xl = randn(n, 5); yl = 3*Xl(:,1) - 2*Xl(:,3) + 0.1*randn(n,1);
[B, FI] = lasso(Xl, yl, 'CV', 5);
b = B(:, FI.IndexMinMSE); assert(abs(b(1) - 3) < 0.2 && abs(b(3) + 2) < 0.2 && abs(b(2)) < 0.1)
assert(FI.Lambda1SE >= FI.LambdaMinMSE && numel(FI.Lambda) == 100 && FI.Lambda(1) < FI.Lambda(end))
B0 = lasso(Xl, yl, 'Lambda', 1e-8); bb = [ones(n,1) Xl]\yl; assert(max(abs(B0 - bb(2:end))) < 1e-4)
br = ridge(yl, Xl, 0, 0); bo = [ones(n,1) Xl] \ yl; assert(max(abs(br - bo)) < 1e-8)
br2 = ridge(yl, Xl, [0 1 10]); assert(isequal(size(br2), [5 3]))
[beta, Sig] = mvregress([ones(n,1) Xl(:,1)], [yl Xl(:,2)]); assert(isequal(size(beta), [2 2]))
v = [1 NaN 3 NaN NaN 6]';
assert(isequal(fillmissing(v, 'previous'), [1 1 3 3 3 6]') && isequal(fillmissing(v, 'linear'), (1:6)'))
assert(isequal(fillmissing(v, 'constant', 0), [1 0 3 0 0 6]') && isequal(fillmissing([NaN 2 NaN], 'nearest'), [2 2 2]))
s = smoothdata([1 2 10 2 1], 'movmedian', 3); assert(isequal(s, [1.5 2 2 2 1.5]))
s2 = smoothdata(sin(1:50) + 0.1*randn(1,50), 'gaussian', 5); assert(numel(s2) == 50)
s3 = smoothdata(randn(30,1), 'sgolay', 7); s4 = smoothdata(randn(30,1), 'lowess', 7);
P = perms([1 2 3]); assert(isequal(P, [3 2 1; 3 1 2; 2 3 1; 2 1 3; 1 3 2; 1 2 3]))
r = randsample(10, 4); assert(numel(unique(r)) == 4 && all(r >= 1 & r <= 10))
r2 = randsample([5 6 7], 10, true); assert(all(ismember(r2, [5 6 7])))
d = datasample(1:5, 3, 'Replace', false); assert(numel(unique(d)) == 3 && size(d, 1) == 1)
[f, x] = ecdf([3 1 2 2]); assert(isequal(f', [0 0.25 0.75 1]) && isequal(x', [1 1 2 3]))
p = mvncdf([0 0], [0 0], [1 0.5; 0.5 1]); assert(abs(p - (1/4 + asin(0.5)/(2*pi))) < 1e-4)
st = struct('name', 'Ha', 'vals', [1 2 3], 'ok', true, 'sub', struct('a', 1));
js = jsonencode(st); assert(strcmp(js, '{"name":"Ha","vals":[1,2,3],"ok":true,"sub":{"a":1}}'))
back = jsondecode(js); assert(isequal(back.vals, [1;2;3]) && back.sub.a == 1 && strcmp(back.name, 'Ha'))
writecell({'a', 1; 'b', 2.5}, 'cc.csv'); c = readcell('cc.csv'); assert(strcmp(c{2,1}, 'b') && c{2,2} == 2.5)
t = timeit(@() inv(rand(20))); assert(t > 0)
[h, pv] = ttest(randn(30, 3) + [0 0 2]); assert(isequal(size(h), [1 3]) && h(3) == 1)
[hq, pq] = lbqtest(randn(200,1), 'Lags', [5 10]); assert(isequal(size(pq), [1 2]))
ip = inputParser;
addRequired(ip, 'x', @isnumeric);
addOptional(ip, 'k', 2);
addParameter(ip, 'Method', 'fast', @ischar);
parse(ip, 5, 'Method', 'slow');
R = ip.Results; assert(R.x == 5 && R.k == 2 && strcmp(R.Method, 'slow') && any(strcmp(ip.UsingDefaults, 'k')))
ip2 = inputParser; ip2.addParameter('tol', 1e-6); ip2.parse('tol', 1e-3); assert(ip2.Results.tol == 1e-3)
try, parse(ip, 'a'); error('x'); catch e, assert(contains(e.message, 'invalid')); end
figure; yyaxis left; plot(1:10, (1:10).^2); ylabel('Quadratic'); yyaxis right; plot(1:10, log(1:10)); ylabel('Log');
disp('DATA2 OK')
