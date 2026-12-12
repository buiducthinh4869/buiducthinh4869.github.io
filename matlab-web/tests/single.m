% single precision
x = single(pi);
assert(strcmp(class(x), 'single') && isfloat(x) && ~isinteger(x) && isa(x, 'float') && isa(x, 'numeric'))
assert(double(x) == double(single(3.14159265358979)))
assert(abs(double(x) - pi) > 1e-8 && abs(double(x) - pi) < 1e-6)
y = x * 2; assert(strcmp(class(y), 'single'))
z = x + int8(1); assert(strcmp(class(z), 'int8') && z == 4)
A = single(magic(3)); B = A * A; assert(strcmp(class(B), 'single') && isequal(double(B), magic(3)^2))
s = sum(A(:)); assert(strcmp(class(s), 'single') && s == 45)
m = mean(A); assert(strcmp(class(m), 'single'))
assert(strcmp(class(sqrt(x)), 'single') && strcmp(class(exp(A)), 'single'))
assert(eps('single') == single(2^-23) && strcmp(class(eps(x)), 'single'))
assert(double(realmax('single')) > 3.4e38 && isinf(double(single(1e39))))
assert(isequal(find(A > 5)', [1 6 7 8]) && strcmp(class(find(A > 5)), 'double'))
Z = zeros(2, 'single'); assert(strcmp(class(Z), 'single') && isequal(size(Z), [2 2]))
A(1, 1) = 0.1; assert(strcmp(class(A), 'single') && double(A(1,1)) == double(single(0.1)))
t = typecast(single(1), 'uint32'); assert(t == uint32(1065353216))
u = typecast(uint32(1065353216), 'single'); assert(u == 1 && strcmp(class(u), 'single'))
r = rand(3, 'single'); assert(strcmp(class(r), 'single'))
assert(single(0.1) + single(0.2) == single(0.3))     % equal in single precision
x
disp('SINGLE OK')
