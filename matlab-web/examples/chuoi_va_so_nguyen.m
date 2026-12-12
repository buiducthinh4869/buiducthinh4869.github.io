%% Kiểu string, số nguyên và gán nhiều phần tử
%% Mảng string
ten = ["Hà Nội" "Đà Nẵng" "TP. HCM"];
dan_so = [8.4 1.2 9.5];
nhan = ten + ": " + dan_so + " triệu"
mask = startsWith(ten, "Đà") | contains(ten, "HCM")
upper(ten(1))
parts = split("GDP,CPI,M2", ",")'
join(parts, " | ")

%% Số nguyên: làm tròn và bão hòa
a = int8(100) + int8(100)        % bão hòa ở 127
b = int32(7) / int32(2)          % 3.5 làm tròn thành 4
c = idivide(int32(7), int32(2))  % chia lấy phần nguyên: 3
class(b)

%% Gán cho cả mảng struct một lúc
nuoc = struct('ten', {'VN', 'TH', 'ID'});
[nuoc.tang_truong] = deal(6.5, 2.8, 5.0);
[nuoc.tang_truong]
