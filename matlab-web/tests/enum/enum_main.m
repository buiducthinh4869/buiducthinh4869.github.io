m = MuaVu.Mua
assert(m.HeSo == 1.4 && m.sanluong(10) == 14)
assert(m == MuaVu.Mua && m ~= MuaVu.Kho && m == 'Mua')
switch m
    case MuaVu.Kho, k = 1;
    case {MuaVu.Mua, MuaVu.BinhThuong}, k = 2;
    otherwise, k = 3;
end
assert(k == 2)
c = Mau.Xanh; assert(strcmp(char(c), 'Xanh') && isa(c, 'Mau') && strcmp(class(c), 'Mau'))
[mm, ss] = enumeration('Mau'); assert(numel(ss) == 3 && strcmp(ss{3}, 'Vang') && mm{2} == Mau.Xanh)
enumeration MuaVu
s = string(c); assert(s == "Xanh")
disp('ENUM OK')
