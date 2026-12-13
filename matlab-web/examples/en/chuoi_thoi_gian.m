%% TIME SERIES: DATETIME, VAR AND ARIMA
% Simulated quarterly data for GDP growth and inflation (2000Q1-2024Q4).

%% 1. A quarterly time axis
rng(7);
quy = (datetime(2000,1,1):calquarters(1):datetime(2024,10,1))';
T = numel(quy);
A = [0.5 0.1; 0.2 0.6];  c = [0.8; 0.6];
Y = zeros(T, 2);  Y(1,:) = [1.6 1.5];
for t = 2:T
    Y(t,:) = (c + A*Y(t-1,:)' + [0.6; 0.4].*randn(2,1))';
end
D = table(quy, Y(:,1), Y(:,2), 'VariableNames', {'quy', 'tang_truong', 'lam_phat'});
head(D, 4)

figure;
plot(D.quy, D.tang_truong, D.quy, D.lam_phat, 'LineWidth', 1.2);
legend('GDP growth', 'Inflation'); title('Quarterly data'); grid on

%% 2. A VAR(1) model
Mdl = varm(2, 1);
EstMdl = estimate(Mdl, [D.tang_truong D.lam_phat]);
summarize(EstMdl)
irf(EstMdl, 'NumObs', 12)                 % impulse response plot (orthogonalized)
du_bao = forecast(EstMdl, 8, [D.tang_truong D.lam_phat])

%% 3. ARIMA(1,0,0) for inflation and an 8-quarter forecast
EstA = estimate(arima(1, 0, 0), D.lam_phat);
summarize(EstA)
[yf, mse] = forecast(EstA, 8, 'Y0', D.lam_phat);
tuong_lai = quy(end) + calquarters(1:8)';
figure;
plot(D.quy(end-31:end), D.lam_phat(end-31:end), 'k', tuong_lai, yf, 'b', ...
     tuong_lai, yf + 1.96*sqrt(mse), 'b--', tuong_lai, yf - 1.96*sqrt(mse), 'b--');
title('Inflation forecast with a 95% interval');
