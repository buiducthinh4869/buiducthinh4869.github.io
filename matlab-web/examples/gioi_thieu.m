%% LÀM QUEN VỚI MATLAB WEB
% Mỗi đoạn bắt đầu bằng %% là một "section". Đặt con trỏ vào section rồi
% bấm Ctrl+Enter để chạy riêng section đó, hoặc bấm Run (F5) để chạy cả tệp.
% Dấu ; ở cuối dòng sẽ ẩn kết quả; bỏ ; để xem giá trị trong Command Window.

%% 1. Số, véc-tơ và ma trận
a = 3
b = [1 2 3]            % véc-tơ hàng
c = [1; 2; 3]          % véc-tơ cột
A = [2 1; 1 3]         % ma trận 2x2
x = A \ [1; 2]         % giải hệ A*x = [1;2]
k = linspace(0, 10, 5) % 5 điểm cách đều từ 0 đến 10

%% 2. Phép toán theo phần tử và phép toán ma trận
y = b .^ 2             % bình phương từng phần tử
z = b * c              % tích vô hướng (1x3 nhân 3x1)
B = A'                 % chuyển vị
eig(A)                 % trị riêng

%% 3. Chỉ số: MATLAB đếm từ 1, dùng end cho phần tử cuối
v = 10:10:100;
v(1)
v(end)
v(end-2:end)
v(v > 70)              % lọc theo điều kiện

%% 4. Vòng lặp và điều kiện
tong = 0;
for t = 1:5
    tong = tong + t^2;
end
fprintf('Tổng bình phương 1..5 = %d\n', tong);

n = 0;
while 2^n < 1000
    n = n + 1;
end
fprintf('Lũy thừa nhỏ nhất của 2 vượt 1000 là 2^%d = %d\n', n, 2^n);

%% 5. Hàm ẩn danh (anonymous function) và hàm cục bộ
u = @(c, sigma) (c.^(1-sigma) - 1) ./ (1 - sigma);   % hàm thỏa dụng CRRA
u(2, 2)
fprintf('Thỏa dụng tại c = 2: %.4f\n', u(2, 2));
[m, s] = thongke([4 8 15 16 23 42])

%% 6. Struct và cell: tổ chức tham số mô hình
par.alpha = 0.33;
par.beta  = 0.96;
par.delta = 0.08;
par
ten = {'Solow', 'Ramsey', 'RBC'};
for i = 1:numel(ten)
    fprintf('Mô hình %d: %s\n', i, ten{i});
end

%% 7. Đồ thị
kgrid = linspace(0.01, 10, 200);
f = kgrid .^ par.alpha;
figure;
plot(kgrid, f, 'LineWidth', 2); hold on
plot(kgrid, par.delta * kgrid, 'r--', 'LineWidth', 1.5);
xlabel('k'); ylabel('y');
title('Hàm sản xuất và đường khấu hao');
legend('f(k) = k^\alpha', '\delta k', 'Location', 'northwest');
grid on

%% Hàm cục bộ phải đặt ở cuối script
function [trungbinh, dolech] = thongke(x)
%THONGKE Trả về trung bình và độ lệch chuẩn của véc-tơ x
trungbinh = mean(x);
dolech = std(x);
end
