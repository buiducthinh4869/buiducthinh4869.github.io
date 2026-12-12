%% Thử trình gỡ lỗi (debugger)
% 1. Bấm vào lề trái (cạnh số dòng 9) để đặt breakpoint (chấm đỏ).
% 2. Bấm Run. Chương trình dừng ở dòng 9, dấu nhắc chuyển thành K>>.
% 3. Gõ tên biến (ví dụ k hoặc tong) ở K>> để xem giá trị; bấm Step (F10)
%    để chạy từng dòng, Continue (F5) để chạy tiếp, Quit để dừng.
tong = 0;
for k = 1:5
    x = k^2;
    tong = tong + x;
end
fprintf('Tổng bình phương = %d\n', tong);
ten = input('Bạn tên gì? ', 's');
fprintf('Chào %s!\n', ten);
