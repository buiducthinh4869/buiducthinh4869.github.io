%% MÔ HÌNH TĂNG TRƯỞNG TÂN CỔ ĐIỂN BẰNG SYMBOLIC MATH
% Lấy trạng thái dừng và tuyến tính hóa hệ (Euler + ràng buộc nguồn lực)
% hoàn toàn bằng biểu tượng, rồi chuyển sang số để kiểm tra điểm yên ngựa.
% Lần chạy đầu cần tải SymPy (vài giây).

%% 1. Khai báo biến và tham số
syms k c kp cp real
syms alpha beta delta sigma positive

u_c  = @(c) c^(-sigma);                       % thỏa dụng biên CRRA
euler    = u_c(c) - beta * u_c(cp) * (alpha * kp^(alpha - 1) + 1 - delta);
resource = kp - (k^alpha + (1 - delta) * k - c);

%% 2. Trạng thái dừng (k = kp, c = cp)
kss = solve(subs(euler, [kp cp], [k c]) == 0, k)
css = simplify(kss^alpha - delta * kss);
latex(kss)

%% 3. Tuyến tính hóa: F(x_{t+1}, x_t) = 0 với x = [k; c]
F  = [euler; resource];
A  = jacobian(F, [kp cp]);                    % đạo hàm theo biến tương lai
B  = jacobian(F, [k c]);                      % đạo hàm theo biến hiện tại

%% 4. Thay tham số và kiểm tra điểm yên ngựa
par = [0.33 0.96 0.1 2];
kn = double(subs(kss, [alpha beta delta sigma], par));
cn = double(subs(css, [alpha beta delta sigma], par));
ss = [kn kn cn cn];
An = double(subs(A, [alpha beta delta sigma k kp c cp], [par ss]));
Bn = double(subs(B, [alpha beta delta sigma k kp c cp], [par ss]));
lam = eig(-An \ Bn)                           % x_{t+1} = M x_t
fprintf('k* = %.4f, c* = %.4f, số trị riêng ngoài đường tròn đơn vị: %d (cần đúng 1)\n', ...
        kn, cn, sum(abs(lam) > 1));
