%% Kiểm định thống kê và kinh tế lượng chuỗi thời gian
% Ví dụ này dùng dữ liệu mô phỏng. Chạy từng section (Ctrl+Enter), hoặc gõ
% |publish('kiem_dinh.m')| ở Command Window để xuất báo cáo HTML.

%% 1. So sánh hai nhóm
% Thu nhập (triệu đồng/tháng) của hai nhóm lao động: *t-test* (phương sai khác nhau)
% và kiểm định phi tham số *ranksum*.
rng(1);
a = 8 + 2*randn(60,1);
b = 9 + 3*randn(50,1);
[h, p, ci, st] = ttest2(a, b, 'Vartype', 'unequal');
fprintf('t = %.3f, df = %.1f, p = %.4f\n', st.tstat, st.df, p);
p_rs = ranksum(a, b)
boxplot([a; b], [ones(60,1); 2*ones(50,1)]); title('Thu nhập theo nhóm')

%% 2. ANOVA một yếu tố
g = repmat(1:3, 20, 1); g = g(:);
y = 5 + [0; 0.5; 1.5](g) + randn(60,1);
[pa, tbl] = anova1(y, g, 'off');
tbl
pk = kruskalwallis(y, g, 'off')

%% 3. Phân phối chuẩn của phần dư
x = linspace(0, 4, 80)';
yt = 3*exp(-0.7*x) + 0.1*randn(80,1);
mdl = fitnlm(x, yt, @(b, x) b(1)*exp(-b(2)*x), [1 1])
r = mdl.Residuals.Raw;
[h_jb, p_jb] = jbtest(r)
figure; qqplot(r)

%% 4. Nghiệm đơn vị và GARCH
% * ADF: H0 là có nghiệm đơn vị
% * KPSS: H0 là dừng
rw = cumsum(randn(250,1));
[h1, p1] = adftest(rw, 'model', 'ARD')
[h2, p2] = kpsstest(rw)
ret = zeros(1000,1); s2 = 0.2; e = 0;
for t = 1:1000
    s2 = 0.02 + 0.88*s2 + 0.1*e^2; e = sqrt(s2)*randn; ret(t) = e;
end
[h_arch, p_arch] = archtest(ret, 'Lags', 2)
Mdl = estimate(garch(1,1), ret);
summarize(Mdl)
v = infer(Mdl, ret);
figure; plot(sqrt(v)); title('Độ biến động có điều kiện \sigma_t'); xlabel('t')
