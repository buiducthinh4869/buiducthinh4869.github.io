a = int32(7); b = int32(2);
assert(strcmp(class(a), 'int32') && isinteger(a) && ~isfloat(a))
c = a / b; assert(strcmp(class(c), 'int32') && c == 4)
assert(int32(-7) / int32(2) == -4)
assert(idivide(a, b) == 3 && idivide(a, b, 'floor') == 3 && idivide(int32(-7), b, 'floor') == -4)
x = int8(100) + int8(100); assert(x == 127 && strcmp(class(x), 'int8'))
y = uint8(5) - 10; assert(y == 0)
z = int16([1 2 3]) * 2.6; assert(isequal(z, int16([3 5 8])))
assert(intmax('int8') == 127 && intmin('int16') == -32768 && intmax == 2147483647)
try, w = int8(1) + int16(1); error('x'); catch e, assert(contains(e.message, 'same class')); end
s = sum(int32([1 2 3])); assert(strcmp(class(s), 'int32') && s == 6)
m = max(uint8([3 9 2])); assert(strcmp(class(m), 'uint8') && m == 9)
v = int32(zeros(1, 3)); v(2) = 5.7; assert(v(2) == 6 && strcmp(class(v), 'int32'))
d = double(int32(5)) / 2; assert(d == 2.5)
assert(bitand(12, 10) == 8 && bitor(uint8(12), uint8(3)) == 15 && bitxor(5, 3) == 6 && bitshift(1, 4) == 16)
k = [int32(1) 2.4 3.6]; assert(isequal(k, int32([1 2 4])))
q = cast(3.7, 'uint16'); assert(strcmp(class(q), 'uint16') && q == 4)
r = typecast(single(1), 'uint32');
n = 0; for t = int32(1:3), n = n + double(t); end; assert(n == 6)
assert(mod(int32(10), 3) == 1 && strcmp(class(mod(int32(10), 3)), 'int32'))
a
k
disp('INTS OK')
b64 = int64(9223372036854775807) - 1; assert(b64 == int64(9223372036854775806))
assert(strcmp(class(uint8(250):uint8(255)), 'uint8') && strcmp(class(zeros(2, 'int8')), 'int8'))
assert(strcmp(mat2str(int8([1 2])), 'int8([1 2])'))
disp('INTS2 OK')
