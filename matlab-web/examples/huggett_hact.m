%% MÔ HÌNH HUGGETT TRONG THỜI GIAN LIÊN TỤC (HACT)
% Phương pháp của Achdou, Han, Lasry, Lions & Moll (2022, REStud):
%   - giải phương trình HJB bằng sai phân hữu hạn "upwind" và phương pháp ẩn
%     (implicit), dùng MA TRẬN THƯA (sparse) và A\b;
%   - phân phối dừng g giải từ hệ A' g = 0 (phương trình Kolmogorov Forward);
%   - lãi suất cân bằng r: tổng tài sản ròng = 0 (trái phiếu cung cấp ròng bằng 0).
% Hộ gia đình: max E int e^{-rho t} u(c) dt,  da = (z + r a - c) dt,  a >= amin,
% thu nhập z nhảy giữa z1 và z2 với cường độ lambda1, lambda2.
clear; close all;

%% 1. Tham số và lưới
sigma = 2; rho = 0.05;
z = [0.1, 0.2]; la = [1.2, 1.2];
amin = -0.15; amax = 4;
I = 500;                                  % số điểm lưới tài sản
a = linspace(amin, amax, I)'; da = (amax - amin) / (I - 1);
aa = [a, a]; zz = ones(I, 1) * z;
Delta = 1000; maxit = 100; crit = 1e-6;
% ma trận chuyển trạng thái thu nhập (thưa, kích thước 2I x 2I)
Aswitch = [-speye(I) * la(1), speye(I) * la(1); speye(I) * la(2), -speye(I) * la(2)];

%% 2. Cân bằng: chia đôi theo r
rlo = 0.01; rhi = 0.045;
fprintf('%5s %10s %14s\n', 'iter', 'r', 'cầu tài sản S(r)');
tic;
v0 = [];
for ir = 1:25
    r = (rlo + rhi) / 2;
    [g, adot, c, v0] = solve_huggett(r, a, da, aa, zz, Aswitch, sigma, rho, Delta, maxit, crit, v0);
    S = sum(sum(g .* aa)) * da;            % tổng tài sản ròng
    fprintf('%5d %10.5f %14.6f\n', ir, r, S);
    if S > 0, rhi = r; else, rlo = r; end
    if abs(S) < 1e-5, break; end
end
fprintf('Lãi suất cân bằng r = %.4f (rho = %.2f); thời gian %.1f giây\n', r, rho, toc);
fprintf('Kiểm tra: tổng mật độ = %.6f (phải bằng 1)\n', sum(g(:)) * da);

%% 3. Đồ thị: tiết kiệm và phân phối
figure('Name', 'Huggett HACT');
subplot(1, 2, 1)
plot(a, adot, 'LineWidth', 1.8); hold on; yline(0, 'k--');
xlabel('tài sản a'); ylabel('s(a,z) = da/dt'); title('Hàm tiết kiệm');
legend('z_1 thấp', 'z_2 cao', 'Location', 'northeast'); grid on; xlim([amin 1]);
subplot(1, 2, 2)
plot(a, g, 'LineWidth', 1.8);
xlabel('tài sản a'); ylabel('mật độ g(a,z)'); title('Phân phối dừng'); grid on; xlim([amin 1]);
sgtitle(sprintf('Huggett thời gian liên tục, r = %.4f', r));

%% 4. Ma trận thưa trông như thế nào? (spy)
A_last = build_A(adot, da, I, Aswitch);
figure('Name', 'Cấu trúc ma trận A');
spy(A_last(1:60, 1:60)); title('60 hàng/cột đầu của ma trận chuyển A (thưa)');
fprintf('A có kích thước %dx%d nhưng chỉ %d phần tử khác 0 (%.2f%%)\n', size(A_last, 1), size(A_last, 2), nnz(A_last), 100 * nnz(A_last) / numel(A_last));

%% Hàm cục bộ
function [g, adot, c, v] = solve_huggett(r, a, da, aa, zz, Aswitch, sigma, rho, Delta, maxit, crit, v0)
I = numel(a);
if isempty(v0)
    v = (zz + r .* aa).^(1 - sigma) / (1 - sigma) / rho;   % đoán ban đầu
else
    v = v0;
end
for n = 1:maxit
    V = v;
    dVf = zeros(I, 2); dVb = zeros(I, 2);
    dVf(1:I-1, :) = (V(2:I, :) - V(1:I-1, :)) / da;
    dVf(I, :) = (zz(I, :) + r .* aa(I, :)).^(-sigma);       % biên trên: không tiết kiệm
    dVb(2:I, :) = (V(2:I, :) - V(1:I-1, :)) / da;
    dVb(1, :) = (zz(1, :) + r .* aa(1, :)).^(-sigma);       % biên dưới: ràng buộc vay
    cf = dVf.^(-1 / sigma); ssf = zz + r .* aa - cf;
    cb = dVb.^(-1 / sigma); ssb = zz + r .* aa - cb;
    c0 = zz + r .* aa;
    If = ssf > 0; Ib = ssb < 0; I0 = (1 - If - Ib);
    c = cf .* If + cb .* Ib + c0 .* I0;
    u = c.^(1 - sigma) / (1 - sigma);
    adot = ssf .* If + ssb .* Ib;
    A = build_A(adot, da, I, Aswitch);
    B = (1 / Delta + rho) * speye(2 * I) - A;
    b = u(:) + V(:) / Delta;
    v = reshape(B \ b, I, 2);
    if max(abs(v(:) - V(:))) < crit, break; end
end
% phương trình Kolmogorov Forward: A' g = 0, cố định một phần tử để có nghiệm duy nhất
AT = A';
bb = zeros(2 * I, 1);
i_fix = 1; bb(i_fix) = 0.1;
AT(i_fix, :) = [1, zeros(1, 2 * I - 1)];
gg = AT \ bb;
g = reshape(gg / (sum(gg) * da), I, 2);
end

function A = build_A(adot, da, I, Aswitch)
% ma trận chuyển trạng thái theo sơ đồ upwind (ba đường chéo cho mỗi z)
X = -min(adot, 0) / da;
Y = -max(adot, 0) / da + min(adot, 0) / da;
Z = max(adot, 0) / da;
A1 = spdiags(Y(:, 1), 0, I, I) + spdiags(X(2:I, 1), -1, I, I) + spdiags([0; Z(1:I-1, 1)], 1, I, I);
A2 = spdiags(Y(:, 2), 0, I, I) + spdiags(X(2:I, 2), -1, I, I) + spdiags([0; Z(1:I-1, 2)], 1, I, I);
A = [A1, sparse(I, I); sparse(I, I), A2] + Aswitch;
end
