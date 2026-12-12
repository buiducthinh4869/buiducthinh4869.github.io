%% AIYAGARI BẰNG EGM VÀ PHÂN PHỐI YOUNG (bộ công cụ HA của MATLAB Web)
% Hộ gia đình: max E sum beta^t u(c), a' = (1+r)a + w z - c, a' >= 0.
% Các hàm rouwenhorst, young_transition, markov_stationary là phần bổ sung
% của MATLAB Web (MATLAB thật không có sẵn; trong MATLAB bạn tự viết hoặc
% dùng bộ công cụ của Kopecky, QuantEcon...). Thử: profile on / profile viewer.
clear; close all;

%% 1. Tham số và quá trình thu nhập
beta = 0.96; sigma = 2; alpha = 0.36; delta = 0.08;
[lz, P] = rouwenhorst(0.9, 0.2 * sqrt(1 - 0.9^2), 7);   % log z, độ lệch chuẩn 0.2
z = exp(lz)';
piz = markov_stationary(P);
z = z / (z * piz);                                        % lao động hiệu quả trung bình = 1
na = 250; amax = 80;
ag = amax * linspace(0, 1, na)'.^2;                       % lưới dày gần giới hạn vay

%% 2. Cân bằng: chia đôi theo r
Kd = @(r) (alpha / (r + delta))^(1 / (1 - alpha));
wage = @(r) (1 - alpha) * Kd(r)^alpha;
rlo = 0.01; rhi = 1 / beta - 1 - 1e-4;
C = [];
tic;
for it = 1:25
    r = (rlo + rhi) / 2;
    [Ks, ap, D, C] = egm_household(r, wage(r), ag, z, P, beta, sigma, C);
    if Ks > Kd(r), rhi = r; else, rlo = r; end
    if rhi - rlo < 1e-5, break; end
end
fprintf('r* = %.4f%%, K = %.3f, sau %d vòng chia đôi (%.1f giây)\n', 100 * r, Ks, it, toc);

%% 3. Kết quả
figure;
subplot(2, 1, 1);
plot(ag, ap(:, [1 4 7]) - ag, 'LineWidth', 1.4); hold on; yline(0, ':');
xlim([0 30]); title('Tiết kiệm ròng a'' - a'); xlabel('a');
legend('z thấp', 'z giữa', 'z cao');
subplot(2, 1, 2);
fa = sum(D, 2);
bar(ag(1:120), fa(1:120)); title('Phân phối tài sản (dừng)'); xlabel('a');
fprintf('Tỷ lệ hộ ở giới hạn vay: %.1f%%\n', 100 * fa(1));
w = D(:); [as, k] = sort(repmat(ag, 7, 1)); w = w(k);
L = cumsum(as .* w) / sum(as .* w);                % đường Lorenz
g = 1 - 2 * trapz([0; cumsum(w)], [0; L]);
fprintf('Hệ số Gini tài sản: %.3f\n', g);

function [K, ap, D, C] = egm_household(r, w, ag, z, P, beta, sigma, C)
% Phương pháp điểm lưới nội sinh (Carroll 2006) + phân phối Young (2010)
na = numel(ag); nz = numel(z);
R = 1 + r;
if isempty(C), C = R * ag + w * z; end            % đoán ban đầu: tiêu hết
for it = 1:2000
    EMU = beta * R * (C.^(-sigma)) * P';           % E[u'(c')] cho từng (a', z)
    c_endo = EMU.^(-1 / sigma);                    % c hôm nay theo a' trên lưới
    a_endo = (c_endo + ag - w * z) / R;            % a hôm nay sinh ra a'
    Cn = zeros(na, nz);
    for j = 1:nz
        Cn(:, j) = interp1(a_endo(:, j), c_endo(:, j), ag, 'linear', 'extrap');
        bind = ag < a_endo(1, j);                  % giới hạn vay ràng buộc
        Cn(bind, j) = R * ag(bind) + w * z(j);
    end
    if max(abs(Cn(:) - C(:))) < 1e-9, C = Cn; break; end
    C = Cn;
end
ap = R * ag + w * z - C;
T = young_transition(ap, ag, P);
D = reshape(markov_stationary(T), na, nz);
K = sum(D(:) .* repmat(ag, nz, 1));
end
