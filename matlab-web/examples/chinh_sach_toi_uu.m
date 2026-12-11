%% Cam kết hay tùy nghi? Chính sách tiền tệ tối ưu với Dynare-mini
% Chạy hai tệp |nk_ramsey.mod| (Ramsey: cam kết) và |nk_discretion.mod| (tùy nghi),
% rồi so sánh phản ứng với cú sốc chi phí đẩy.

%% Cam kết (Ramsey)
dynare nk_ramsey noclearall
cam_ket = oo_.irfs;

%% Tùy nghi
dynare nk_discretion noclearall
tuy_nghi = oo_.irfs;

%% So sánh
t = 1:16;
ten = {'pi', 'y', 'r'}; nhan = {'Lạm phát', 'Khoảng cách sản lượng', 'Lãi suất'};
figure
for j = 1:3
    subplot(3, 1, j)
    plot(t, cam_ket.([ten{j} '_eps_u']), '-o', t, tuy_nghi.([ten{j} '_eps_u']), '--s')
    title(nhan{j}); yline(0, ':')
end
legend('Cam kết (Ramsey)', 'Tùy nghi', 'Location', 'southeast')
% Dưới cam kết, sản lượng giảm kéo dài hơn để kéo kỳ vọng lạm phát xuống:
% lạm phát tăng ít hơn so với tùy nghi (thiên lệch ổn định hóa).
