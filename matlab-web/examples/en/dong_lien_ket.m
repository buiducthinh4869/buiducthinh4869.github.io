%% Advanced time-series econometrics
% Cointegration (Johansen, Engle–Granger, VECM), EGARCH/GJR, Markov chains and cycle filters.

%% Simulated data: cointegrated consumption and income
rng(4);
T = 250;
thu_nhap = cumsum(0.5 + randn(T, 1));
tieu_dung = 2 + 0.8*thu_nhap + filter(1, [1 -0.6], randn(T, 1));
Y = [tieu_dung thu_nhap];

%% Johansen and Engle–Granger tests
[h, pValue, stat, cValue] = jcitest(Y, 'model', 'H1', 'lags', 1);
[hEG, pEG] = egcitest(Y)

%% A VECM(1) with cointegration rank 1
Mdl = vecm(2, 1, 1);
EstMdl = estimate(Mdl, Y);
summarize(EstMdl)
Yf = forecast(EstMdl, 12, Y(end-1:end, :));
figure; plot(1:T, Y); hold on; plot(T+1:T+12, Yf, '--'); hold off
legend('Consumption', 'Income', 'Forecast C', 'Forecast Y', 'Location', 'northwest'); title('VECM: 12-period forecast')

%% EGARCH: leverage effects
M = egarch('Constant', -0.1, 'GARCH', 0.9, 'ARCH', 0.2, 'Leverage', -0.12);
[v, r] = simulate(M, 1500);
E = estimate(egarch(1, 1), r);
summarize(E)

%% Markov chain: a two-state business cycle
mc = dtmc([0.95 0.05; 0.20 0.80], 'StateNames', {'Expansion', 'Recession'})
pi_dung = asymptotics(mc)
X = simulate(mc, 120);
figure; stairs(0:120, X); ylim([0.5 2.5]); yticks([1 2]); yticklabels({'Expansion', 'Recession'}); title('One simulated path')

%% Cycle filters: HP, Baxter–King, Hamilton (two y axes)
logGDP = cumsum(0.008 + 0.01*randn(200, 1)) + 0.02*sin(2*pi*(1:200)'/24);
[~, cHP] = hpfilter(logGDP, 'Smoothing', 1600);
[~, cBK] = bkfilter(logGDP);
[~, cH] = hfilter(logGDP);
figure
yyaxis left;  plot(1:200, 100*[cHP cBK]); ylabel('HP, BK (%)')
yyaxis right; plot(1:200, 100*cH); ylabel('Hamilton (%)')
legend('HP', 'Baxter–King', 'Hamilton'); title('Cyclical components')
