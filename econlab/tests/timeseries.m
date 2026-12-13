% datetime / duration
t = datetime(2024, 1, 31)
assert(year(t) == 2024 && month(t) == 1 && day(t) == 31)
t2 = t + calmonths(1); assert(day(t2) == 29 && month(t2) == 2)      % end-of-month clamp (leap year)
d = datetime(2024, 3, 1) - datetime(2024, 1, 1); assert(days(d) == 60)
r = datetime(2020,1,1):calquarters(1):datetime(2021,1,1); assert(numel(r) == 5 && quarter(r(2)) == 2)
w = datetime(2024,1,1):days(7):datetime(2024,2,1); assert(numel(w) == 5)
s = datetime('2023-06-15'); assert(month(s) == 6 && weekday(s) == 5)
p = datetime('15/06/2023', 'InputFormat', 'dd/MM/yyyy'); assert(s == p)
assert(datetime(2024,1,1) < datetime(2024,1,2))
c = char(datetime(2024,5,9)); assert(strcmp(c, '09-May-2024'))
x = datetime(2024, 1:3, 1); assert(isequal(size(x), [1 3]) && month(x(3)) == 3)
hh = hours(36); assert(days(hh) == 1.5)
assert(isequal(dateshift(datetime(2024,5,17), 'start', 'month'), datetime(2024,5,1)))
assert(datenum(datetime(2000,1,1)) == 730486)
% table with dates, readtable detection
D = table(datetime(2024,1,1) + days(0:4)', (1:5)', 'VariableNames', {'ngay', 'v'});
writetable(D, 'ts.csv'); R = readtable('ts.csv'); assert(isdatetime(R.ngay) && R.ngay(5) == datetime(2024,1,5))
plot(D.ngay, D.v);
% lagmatrix
L = lagmatrix((1:5)', [1 2]); assert(isnan(L(1,1)) && L(3,1) == 2 && L(3,2) == 1 && all(isnan(L(1:2,2))))
% VAR(2): OLS by hand
rng(4); T = 400; A1 = [0.5 0.1; -0.2 0.3]; A2 = [0.1 0; 0 0.1]; c0 = [1; -1];
Y = zeros(T, 2); for k = 3:T, Y(k,:) = (c0 + A1*Y(k-1,:)' + A2*Y(k-2,:)' + 0.5*randn(2,1))'; end
Mdl = varm(2, 2); Est = estimate(Mdl, Y);
X = [ones(T-2,1) Y(2:T-1,:) Y(1:T-2,:)]; B = X \ Y(3:T,:);
assert(max(max(abs(Est.AR{1} - B(2:3,:)'))) < 1e-10 && max(abs(Est.Constant - B(1,:)')) < 1e-10)
E = Y(3:T,:) - X*B; assert(max(max(abs(Est.Covariance - E'*E/(T-2)))) < 1e-12)
summarize(Est)
R = irf(Est, 'NumObs', 5); P = chol(Est.Covariance, 'lower');
assert(max(max(abs(squeeze(R(1,:,:)) - P'))) < 1e-12)
assert(max(abs(squeeze(R(2,1,:)) - Est.AR{1}*P(:,1))) < 1e-12)
F = forecast(Est, 3, Y); assert(isequal(size(F), [3 2]))
% ARIMA(1,0,0) exact MLE vs closed form likelihood maximised by fminsearch
rng(5); n = 300; y = zeros(n,1); y(1) = 2; for k = 2:n, y(k) = 1 + 0.6*y(k-1) + randn; end
Ma = arima(1, 0, 0); EstA = estimate(Ma, y);
nll = @(z) -( -0.5*log(2*pi*exp(z(3))/(1-z(2)^2)) - 0.5*(y(1)-z(1)/(1-z(2)))^2*(1-z(2)^2)/exp(z(3)) ...
        - 0.5*(n-1)*log(2*pi*exp(z(3))) - 0.5*sum((y(2:n) - z(1) - z(2)*y(1:n-1)).^2)/exp(z(3)) );
zh = fminsearch(nll, [1 0.5 0], optimset('TolX', 1e-10, 'TolFun', 1e-12, 'MaxFunEvals', 1e5, 'MaxIter', 1e5));
assert(abs(EstA.AR{1} - zh(2)) < 1e-4 && abs(EstA.Constant - zh(1)) < 1e-3 && abs(EstA.Variance - exp(zh(3))) < 1e-3)
summarize(EstA)
[yf, ym] = forecast(EstA, 4, 'Y0', y); assert(abs(yf(1) - (EstA.Constant + EstA.AR{1}*y(end))) < 1e-8 && abs(ym(1) - EstA.Variance) < 1e-8)
M2 = arima(0, 1, 1); E2 = estimate(M2, cumsum(randn(200,1)));
% review cases
bt = between(datetime(2024,3,15), datetime(2024,1,10))
b2 = between(datetime(2024,1,10), datetime(2024,3,15)); assert(calmonths(b2) == 2 && caldays(b2) == 5)
b4 = between(datetime(2024,1,1), datetime(2024,5,20), 'months'); assert(calmonths(b4) == 4 && caldays(b4) == 0)
assert(calmonths(bt) == -2 && caldays(bt) == -5)
M = arima('Constant', 0.1, 'AR', {0.5}, 'MA', {0.8}, 'Variance', 2);
rng(1); ys = simulate(M, 50); assert(numel(ys) == 50)
f = forecast(M, 3, 'Y0', ys); assert(numel(f) == 3)
r = irf(M, 'NumObs', 3); assert(abs(r(2) - 1.3) < 1e-12)
[nn, ss] = weekday(datetime(2024,5,9)); assert(nn == 5 && strcmp(ss, 'Thu'))
m = dateshift(datetime(2024,5,9), 'dayofweek', 'monday'); assert(day(m) == 13)
disp('TIMESERIES OK')
