%% Học máy cho kinh tế học: PCA, k-means, LASSO
rng(8);

%% PCA: rút nhân tố chung từ 6 chỉ báo vĩ mô
T = 120; f = cumsum(randn(T, 1))/5;
X = f*[1 0.8 0.9 -0.7 0.6 0.5] + 0.4*randn(T, 6);
[coeff, score, ~, ~, explained] = pca(zscore(X));
fprintf('Thành phần chính thứ nhất giải thích %.1f%% phương sai\n', explained(1));
figure; plot(1:T, [zscore(f) zscore(score(:,1))]); legend('Nhân tố thật', 'PC1'); title('PCA')

%% k-means: phân nhóm tỉnh theo thu nhập và tỷ lệ đô thị hóa
D = [randn(30,2)*0.5 + [2 2]; randn(30,2)*0.5 + [5 3]; randn(30,2)*0.5 + [3.5 6]];
[idx, C] = kmeans(D, 3, 'Replicates', 5);
figure; gscatter(D(:,1), D(:,2), idx); hold on; plot(C(:,1), C(:,2), 'kx', 'MarkerSize', 12, 'LineWidth', 2); hold off
xlabel('Thu nhập'); ylabel('Đô thị hóa'); title('k-means, 3 nhóm')

%% LASSO với kiểm định chéo: chọn biến dự báo tăng trưởng
n = 150; p = 20;
Z = randn(n, p); beta = [1.5; -1; 0.8; zeros(p-3, 1)];
g = Z*beta + 0.5*randn(n, 1);
[B, FitInfo] = lasso(Z, g, 'CV', 10);
chon = find(B(:, FitInfo.Index1SE))'
figure; semilogx(FitInfo.Lambda, FitInfo.MSE, '-'); hold on
xline(FitInfo.LambdaMinMSE, '--'); xline(FitInfo.Lambda1SE, ':'); hold off
xlabel('\lambda'); ylabel('MSE (CV)'); title('LASSO: sai số kiểm định chéo')

%% Dữ liệu thiếu, làm trơn và JSON
v = [1.2 NaN 1.5 1.7 NaN NaN 2.4]';
[fillmissing(v, 'linear') fillmissing(v, 'previous')]
ketqua = struct('bien_chon', chon, 'lambda', FitInfo.Lambda1SE);
jsonencode(ketqua)
