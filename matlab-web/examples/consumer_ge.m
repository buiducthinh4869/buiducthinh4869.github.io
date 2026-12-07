%% TỐI ƯU HÓA VÀ CÂN BẰNG TỔNG QUÁT TĨNH
% So sánh nghiệm số (fmincon, fsolve, fminsearch, fzero) với nghiệm giải tích.
clear; close all;

%% 1. Bài toán người tiêu dùng: max x1^a x2^(1-a) s.t. p1 x1 + p2 x2 <= m
a = 0.3; p = [2; 5]; m = 100;
negU = @(x) -(x(1)^a * x(2)^(1 - a));
opts = optimoptions('fmincon', 'Display', 'off');
x_num = fmincon(negU, [1; 1], p', m, [], [], [1e-6; 1e-6], [], [], opts);
x_ana = [a * m / p(1); (1 - a) * m / p(2)];
fprintf('Cầu Cobb-Douglas: số = [%.4f %.4f], giải tích = [%.4f %.4f]\n', x_num, x_ana);

%% 2. Cạnh tranh Cournot với n doanh nghiệp: P(Q) = A - b Q, chi phí biên c_i
A = 100; b = 1; cmc = [10; 20; 30];
foc = @(q) A - b * sum(q) - b * q - cmc;     % điều kiện bậc nhất của từng hãng
q = fsolve(foc, ones(3, 1), optimoptions('fsolve', 'Display', 'off'));
N = numel(cmc);
q_ana = (A - (N + 1) * cmc + sum(cmc)) / ((N + 1) * b);
disp(table_like({'Hãng', 'q (fsolve)', 'q (giải tích)'}, [(1:N)' q q_ana]));
fprintf('Giá thị trường P = %.4f\n', A - b * sum(q));

%% 3. Nền kinh tế trao đổi 2 người, 2 hàng hóa (Edgeworth box)
% Người i có thỏa dụng Cobb-Douglas với tham số a(i), nguồn lực e(i,:)
ai = [0.4; 0.7];
e = [1 2; 3 1];                     % hàng: người, cột: hàng hóa
% Chuẩn hóa p2 = 1, tìm p1 để thị trường hàng 1 cân bằng (Luật Walras)
excess = @(p1) sum(ai .* (e * [p1; 1]) / p1) - sum(e(:, 1));
p1 = fzero(excess, [0.01 100]);
inc = e * [p1; 1];
x1 = ai .* inc / p1; x2 = (1 - ai) .* inc;
fprintf('Giá cân bằng p1/p2 = %.4f\n', p1);
fprintf('Phân bổ: người 1 = (%.3f, %.3f), người 2 = (%.3f, %.3f)\n', x1(1), x2(1), x1(2), x2(2));
fprintf('Kiểm tra thị trường hàng 2: cầu - cung = %.2e\n', sum(x2) - sum(e(:, 2)));

%% 4. Ước lượng hợp lý cực đại (MLE) bằng fminsearch
rng(7);
data = 2 + 1.5 * randn(500, 1);
nll = @(th) sum(0.5 * log(2 * pi * th(2)^2) + (data - th(1)).^2 / (2 * th(2)^2));
th = fminsearch(nll, [0 1]);
fprintf('MLE: mu = %.4f (mean = %.4f), sigma = %.4f (std chia N = %.4f)\n', th(1), mean(data), abs(th(2)), std(data, 1));

%% 5. Đồ thị hàm cầu thừa theo giá
pg = linspace(0.1, 3, 200);
ez = arrayfun(excess, pg);
figure;
plot(pg, ez, 'LineWidth', 2); hold on
yline(0, 'k--'); xline(p1, 'r:', 'p^*');
xlabel('p_1 / p_2'); ylabel('cầu thừa hàng 1'); title('Cầu thừa và giá cân bằng'); grid on

%% Hàm cục bộ: in bảng đơn giản
function s = table_like(head, M)
s = sprintf('%12s', head{:});
for i = 1:size(M, 1)
    s = [s, newline, sprintf('%12.4f', M(i, :))];
end
end
