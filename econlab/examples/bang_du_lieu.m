%% BẢNG DỮ LIỆU (TABLE) VÀ HỒI QUY THEO CÔNG THỨC
% Tạo dữ liệu giả về tiền lương theo vùng, ghi ra CSV rồi đọc lại bằng
% readtable, sau đó lọc, sắp xếp, thống kê theo nhóm và chạy hồi quy
% bằng công thức như trong MATLAB thật.

%% 1. Tạo dữ liệu và ghi ra tệp CSV
rng(1);
n = 600;
vung = repmat({'Bac'; 'Trung'; 'Nam'}, n/3, 1);
hoc_van = randi([6 18], n, 1);
kinh_nghiem = randi([0 30], n, 1);
nu = double(rand(n, 1) < 0.5);
log_luong = 1.2 + 0.08*hoc_van + 0.03*kinh_nghiem - 0.0005*kinh_nghiem.^2 ...
          - 0.12*nu + 0.15*strcmp(vung, 'Nam') + 0.05*strcmp(vung, 'Trung') + 0.3*randn(n, 1);
T = table(log_luong, hoc_van, kinh_nghiem, nu, vung);
writetable(T, 'luong.csv');

%% 2. Đọc lại và xem nhanh
D = readtable('luong.csv');
head(D, 5)
summary(D)

%% 3. Lọc, sắp xếp, thống kê theo nhóm
D_nu = D(D.nu == 1, :);
size(D_nu)
top = head(sortrows(D, 'log_luong', 'descend'), 3)
G = groupsummary(D, 'vung', {'mean', 'std'}, 'log_luong')

%% 4. Hồi quy Mincer theo công thức (vùng được tự tạo biến giả)
mdl = fitlm(D, 'log_luong ~ hoc_van + kinh_nghiem + kinh_nghiem^2 + nu + vung')
fprintf('Lợi suất một năm học: %.1f%%\n', 100*mdl.Coefficients.Estimate(2));
