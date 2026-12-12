%% Điều khiển tối ưu và hệ động tuyến tính (Control System Toolbox)
% Mô hình: chính sách ổn định hóa sản lượng với độ trễ truyền dẫn bậc hai.
% Dùng |tf|, |ss|, |feedback|, |step|, |bode|, |margin|, |lqr|, |dlqr|.

%% Hàm truyền và phản ứng bước
s = tf('s');
G = 1/(s^2 + 0.8*s + 1)          % nền kinh tế: dao động tắt dần
K = 2;                            % độ mạnh phản ứng chính sách
T = feedback(K*G, 1)              % vòng kín
figure; step(G, T); legend('Không chính sách', 'Có phản hồi K = 2')
info = stepinfo(T)

%% Biên ổn định
L = 4/(s*(s + 1)*(s + 2));
[Gm, Pm, Wcg, Wcp] = margin(L);
fprintf('Biên độ dự trữ %.2f dB tại %.3f rad/s, pha dự trữ %.1f độ\n', 20*log10(Gm), Wcg, Pm);
figure; bode(L)

%% LQR rời rạc: kinh tế học vĩ mô tuyến tính – bậc hai
% x(t+1) = A x(t) + B u(t), tối thiểu tổng x'Qx + u'Ru
A = [1.1 0.3; 0 0.9]; B = [0; 1];
Q = eye(2); R = 0.5;
[F, P] = dlqr(A, B, Q, R)
x = [1; 1]; X = zeros(2, 30);
for t = 1:30
    X(:, t) = x;
    x = (A - B*F)*x;
end
figure; plot(0:29, X'); legend('x_1', 'x_2'); title('Quỹ đạo dưới quy tắc tối ưu u = -Fx'); xlabel('t')
