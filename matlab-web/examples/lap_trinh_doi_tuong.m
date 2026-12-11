%% Lập trình hướng đối tượng (classdef) với mô hình Solow
% Lớp |MoHinhSolow| nằm trong tệp |MoHinhSolow.m| cùng thư mục. Lớp này có
% thuộc tính mặc định, thuộc tính phụ thuộc (|kss|), phương thức thường và phương thức tĩnh.

%% Tạo mô hình và đọc thuộc tính
m = MoHinhSolow(0.33, 0.25, 0.05, 0.01)
fprintf('Vốn trạng thái dừng: %.4f\n', m.kss);

%% Lớp giá trị: thay đổi trả về đối tượng mới
m2 = m.doiTietKiem(0.35);
fprintf('s = %.2f -> kss = %.4f (m vẫn có s = %.2f)\n', m2.s, m2.kss, m.s);

%% Mô phỏng hội tụ về trạng thái dừng
[k1, y1] = m.moPhong(0.5, 150);
[k2, y2] = moPhong(m2, 0.5, 150);
plot(1:150, k1, 1:150, k2); hold on
yline(m.kss, '--'); yline(m2.kss, ':'); hold off
legend('s = 0.25', 's = 0.35', 'Location', 'southeast'); xlabel('t'); ylabel('k_t')
title('Hội tụ của vốn bình quân lao động')

%% Phương thức tĩnh và các hàm hỏi về lớp
cg = MoHinhSolow.goldenRule(0.33, 0.05, 0.01)
class(m), isa(m, 'MoHinhSolow')
properties(m)
