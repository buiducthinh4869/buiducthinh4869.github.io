%% Strings, integers and multiple assignment
%% String arrays
ten = ["Hanoi" "Da Nang" "Ho Chi Minh City"];
dan_so = [8.4 1.2 9.5];
nhan = ten + ": " + dan_so + " million"
mask = startsWith(ten, "Da") | contains(ten, "Ho Chi")
upper(ten(1))
parts = split("GDP,CPI,M2", ",")'
join(parts, " | ")

%% Integers: rounding and saturation
a = int8(100) + int8(100)        % saturates at 127
b = int32(7) / int32(2)          % 3.5 rounds to 4
c = idivide(int32(7), int32(2))  % integer division: 3
class(b)

%% Assign to a whole struct array at once
nuoc = struct('ten', {'VN', 'TH', 'ID'});
[nuoc.tang_truong] = deal(6.5, 2.8, 5.0);
[nuoc.tang_truong]
