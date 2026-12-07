% Semantics test-suite: every line must pass. Expected values = MATLAB behaviour.
tol = 1e-12;
% --- operators & precedence
assert(isequal(-2^2, -4)); assert(isequal(2^-1, 0.5)); assert(isequal(2^3^2, 64));
assert(isequal([1 -2], [1, -2])); assert(isequal([1 - 2], -1)); assert(isequal([1 -2 + 3], [1 1]));
assert(isequal(~[1 0 2], logical([0 1 0]))); assert(isequal(1:3 == 2, logical([0 1 0])));
assert(isequal(1 + 2:5, 3:5)); assert(isequal((1:3)', [1;2;3]));
assert(true && 1); assert(~(false || 0)); assert(isequal(3 > 2 & 1, true));
a = [1 2; 3 4]; assert(isequal(a', [1 3; 2 4])); assert(isequal(a.^2, [1 4; 9 16])); assert(isequal(a*a, [7 10; 15 22]));
assert(abs(det(a) + 2) < 1e-12); assert(norm(a \ [1;2] - [0; 0.5]) < 1e-12); assert(norm([1 2] / a - [1 0]) < 1e-12);
assert(isequal(mod(-7, 3), 2)); assert(isequal(rem(-7, 3), -1)); assert(isequal(round(2.5), 3)); assert(isequal(round(-2.5), -3));
assert(isequal(fix(-2.7), -2)); assert(isequal(1/0, Inf)); assert(isnan(0/0)); assert(isequal(mod(5, 0), 5));
assert(isequal(sqrt(-4), 2i)); assert(abs(exp(1i*pi) + 1) < 1e-12); z = 3 + 4i; assert(abs(z) == 5); assert(isequal(z', 3 - 4i));
assert(isequal([1 2 3] + [10; 20], [11 12 13; 21 22 23]));
% --- ranges
assert(isempty(5:1)); assert(isequal(size(5:1), [1 0])); assert(max(abs((0:0.1:0.3) - [0 0.1 0.2 0.3])) < 1e-15); rr3 = 0:0.1:0.3; assert(rr3(end) == 0.3);
assert(numel(0:0.1:1) == 11); assert(isequal(10:-3:1, [10 7 4 1]));
% --- indexing
v = 10:10:50; assert(v(end) == 50); assert(isequal(v([1 end]), [10 50])); assert(isequal(v(end:-1:4), [50 40]));
M = magic(4); assert(M(2,3) == 10); assert(isequal(M(:, 1)', [16 5 9 4])); assert(isequal(M(end, :), [4 14 15 1]));
assert(M(7) == 7); assert(isequal(M([1 2], [3 4]), [3 13; 10 8])); assert(isequal(size(M(:)), [16 1]));
assert(isequal(M(logical([1 0 0 1]), 1), [16; 4])); assert(isequal(v(v > 25), [30 40 50]));
c = (1:5)'; assert(isequal(c([2 3]), [2; 3])); assert(isequal(size(c([1 2])), [2 1]));
r = 1:5; assert(isequal(size(r([1;2])), [1 2]));
A = zeros(2,3); A(2, :) = 5; assert(isequal(A, [0 0 0; 5 5 5]));
B = []; B(3) = 1; assert(isequal(B, [0 0 1])); C = []; C(2, 3) = 7; assert(isequal(size(C), [2 3]));
D = 1:5; D([2 4]) = []; assert(isequal(D, [1 3 5])); E = magic(3); E(:, 2) = []; assert(isequal(size(E), [3 2]));
F = eye(3); F(2, 2) = 9; G = F; G(1) = -1; assert(F(1) == 1);
H = zeros(2, 2, 3); H(:, :, 2) = 1; assert(isequal(size(H), [2 2 3])); assert(sum(H(:)) == 4); assert(isequal(squeeze(H(1, 1, :))', [0 1 0]));
x = 5; x(2) = 6; assert(isequal(x, [5 6]));
L = true(1, 3); L(2) = 0; assert(islogical(L)); assert(isequal(L, logical([1 0 1])));
s = 'hello'; assert(s(1) == 'h'); assert(isequal(s(end:-1:1), 'olleh')); assert(isequal([s ' world'], 'hello world'));
% --- cells & structs
c = {1, 'two', [3 4]}; assert(isequal(c{2}, 'two')); assert(iscell(c(2))); assert(numel(c) == 3);
c{5} = 'x'; assert(numel(c) == 5); assert(isempty(c{4}));
q = {}; q{end+1} = 1; q{end+1} = 2; assert(numel(q) == 2);
[p1, p2] = c{1:2}; assert(p1 == 1 && isequal(p2, 'two'));
n = cellfun(@numel, {'a', 'bcd', ''}); assert(isequal(n, [1 3 0]));
st.a = 1; st.b.c = 'deep'; assert(isequal(st.b.c, 'deep')); st.b.d(3) = 2; assert(isequal(st.b.d, [0 0 2]));
f = 'a'; assert(st.(f) == 1); assert(isfield(st, 'b')); assert(~isfield(st, 'z'));
t = st; t.a = 100; assert(st.a == 1);
s2 = struct('x', {{1, 2}}); assert(iscell(s2.x));
fn = fieldnames(st); assert(isequal(fn, {'a'; 'b'}));
cc = {[1 2], [3 4]}; assert(isequal([cc{:}], [1 2 3 4]));
% --- functions & handles
sq = @(x) x.^2; assert(sq(3) == 9); k = 2; g = @(x) k * x; k = 10; assert(g(1) == 2);
h = @plus; assert(h(2, 3) == 5); assert(isequal(func2str(sq), '@(x)x.^2'));
[mx, ix] = max([3 7 5]); assert(mx == 7 && ix == 2);
[ss, si] = sort([3 1 2], 'descend'); assert(isequal(ss, [3 2 1]) && isequal(si, [1 3 2]));
mm = @(v) max(v); [m1, i1] = mm([1 9 4]); assert(m1 == 9 && i1 == 2);
f2 = str2func('@(t) t + 1'); assert(f2(1) == 2);
assert(isequal(arrayfun(@(t) t * 2, [1 2 3]), [2 4 6]));
assert(isequal(cellfun(@(s) [s 'x'], {'a', 'b'}, 'UniformOutput', false), {'ax', 'bx'}));
% --- control flow
cnt = 0; for i = 1:10, if mod(i, 2), continue; end, cnt = cnt + 1; if i >= 8, break; end, end, assert(cnt == 4);
w = 0; while w < 5, w = w + 2; end, assert(w == 6);
sw = ''; switch 3, case {1, 2}, sw = 'a'; case 3, sw = 'b'; otherwise, sw = 'c'; end, assert(isequal(sw, 'b'));
sw = ''; switch 'xy', case 'x', sw = 1; case {'xy', 'z'}, sw = 2; end, assert(sw == 2);
caught = false; try, error('my:id', 'Bad %d', 5); catch e, caught = true; assert(isequal(e.message, 'Bad 5')); assert(isequal(e.identifier, 'my:id')); end, assert(caught);
tot = 0; for col = [1 2; 3 4], tot = tot + col(1) * col(2); end, assert(tot == 1*3 + 2*4);
for ch = 'ab', assert(ischar(ch)); end
for cel = {1, 'a'}, assert(iscell(cel)); end
if [], error('empty is false'); end
if [1 1 0], error('not all true'); end
% --- builtins
assert(isequal(size(zeros(3)), [3 3])); assert(isequal(size(ones(2, 4)), [2 4])); assert(isequal(size(rand(3, 1)), [3 1]));
assert(isequal(sum([1 2; 3 4]), [4 6])); assert(isequal(sum([1 2; 3 4], 2), [3; 7])); assert(sum([1 2; 3 4], 'all') == 10);
assert(isequal(cumsum([1 2 3]), [1 3 6])); assert(isequal(prod([1 2 3 4]), 24)); assert(mean([1 2 3 4]) == 2.5);
assert(abs(std([2 4 4 4 5 5 7 9]) - 2.138089935299395) < 1e-12); assert(median([3 1 2]) == 2); assert(isequal(diff([1 4 9]), [3 5]));
assert(isequal(max([1 5; 7 2]), [7 5])); assert(isequal(max([1 5; 7 2], [], 2), [5; 7])); assert(isequal(min(4, [1 5 9]), [1 4 4]));
assert(max([NaN 1 2]) == 2); assert(isequal(find([0 1 0 1]), [2 4])); assert(isequal(find([0; 1; 1], 1), 2));
[rr, cc2] = find([0 1; 1 0]); assert(isequal(rr, [2; 1]) && isequal(cc2, [1; 2]));
assert(isequal(any([0 0 1]), true)); assert(isequal(all([1 1 0]), false)); assert(isequal(unique([3 1 2 3 1]), [1 2 3]));
assert(isequal(fliplr([1 2 3]), [3 2 1])); assert(isequal(repmat([1 2], 2, 2), [1 2 1 2; 1 2 1 2]));
assert(isequal(reshape(1:6, 2, 3), [1 3 5; 2 4 6])); assert(isequal(reshape(1:6, [], 2), [1 4; 2 5; 3 6]));
assert(isequal(kron([1 2], [1; 1]), [1 2; 1 2])); assert(isequal(linspace(0, 1, 3), [0 0.5 1]));
[X, Y] = meshgrid(1:3, 1:2); assert(isequal(X, [1 2 3; 1 2 3])); assert(isequal(Y, [1 1 1; 2 2 2]));
assert(isequal(size(1:0), [1 0])); assert(numel([]) == 0); assert(length([1 2; 3 4; 5 6]) == 3);
[nr, nc] = size(ones(2, 5)); assert(nr == 2 && nc == 5); assert(size(ones(2, 5), 2) == 5);
assert(isequal(num2str(pi), '3.1416')); assert(isequal(num2str(42), '42')); assert(isequal(num2str(-0.5), '-0.5'));
assert(isequal(sprintf('%d-%d|', [1 2 3]), '1-2|3-')); assert(isequal(sprintf('%5.2f', pi), ' 3.14')); assert(isequal(sprintf('%s=%g', 'a', 0.5), 'a=0.5'));
assert(isequal(sprintf('%d', 1.5), '1.500000e+00')); assert(isequal(mat2str([1 2; 3 4]), '[1 2;3 4]'));
assert(isequal(upper('ab'), 'AB')); assert(strcmp(strtrim('  x '), 'x')); assert(isequal(strsplit('a,b', ','), {'a', 'b'}));
assert(isequal(strrep('aXa', 'X', 'b'), 'aba')); assert(isequal(strjoin({'a', 'b'}, '-'), 'a-b')); assert(str2double('2.5') == 2.5);
assert(isequal(regexprep('abc123', '\d', '#'), 'abc###')); assert(isequal(lower('MiX'), 'mix'));
assert(isequal(class(1), 'double')); assert(isequal(class('a'), 'char')); assert(isequal(class({}), 'cell')); assert(isequal(class(true), 'logical'));
assert(isequal(class(@sin), 'function_handle')); assert(isequal(class(struct()), 'struct'));
assert(isequal(interp1([1 2 3], [10 20 30], 2.5), 25)); assert(isnan(interp1([1 2], [1 2], 3)));
assert(abs(interp1([0 1 2 3], [0 1 8 27], 1.5, 'spline') - 3.375) < 1e-12);
assert(isequal(polyval([1 2 3], 2), 11)); assert(norm(polyfit([0 1 2], [1 3 5], 1) - [2 1]) < 1e-12);
assert(norm(sort(roots([1 -3 2])) - [1; 2]) < 1e-12);
assert(isequal(accumarray([1; 2; 1], [10; 20; 30]), [40; 20]));
assert(isequal(sub2ind([3 4], 2, 3), 8)); [ri, ci] = ind2sub([3 4], 8); assert(ri == 2 && ci == 3);
assert(isequal(circshift([1 2 3], 1), [3 1 2])); assert(isequal(triu(ones(2)), [1 1; 0 1]));
assert(isequal(nchoosek(5, 2), 10)); assert(factorial(5) == 120); assert(isequal(primes(10), [2 3 5 7]));
assert(abs(normcdf(1.96) - 0.975002104851780) < 1e-12); assert(abs(norminv(0.975) - 1.959963984540054) < 1e-12);
assert(isequal(isempty(zeros(0, 3)), true)); assert(isequal(ismember(2, [1 2 3]), true));
assert(isequal(setdiff([5 1 3], [1]), [3 5])); assert(isequal(intersect([1 2 3], [2 3 4]), [2 3]));
% --- linear algebra
[V, D] = eig([2 0; 0 1]); assert(isequal(diag(D), [1; 2]));
R = chol([4 2; 2 3]); assert(norm(R' * R - [4 2; 2 3]) < 1e-12);
[Q, Rq] = qr(magic(3)); assert(norm(Q * Rq - magic(3)) < 1e-10);
[U, S, W] = svd([1 2; 3 4]); assert(norm(U * S * W' - [1 2; 3 4]) < 1e-12);
[AA, BB, QQ, ZZ] = qz([1 2; 3 4], [5 6; 7 8]); assert(norm(QQ * [1 2; 3 4] * ZZ - AA) < 1e-10); assert(norm(QQ * [5 6; 7 8] * ZZ - BB) < 1e-10);
Xl = dlyap(0.5 * eye(2), eye(2)); assert(norm(0.25 * Xl - Xl + eye(2)) < 1e-12);
assert(abs(trace(inv([2 0; 0 4])) - 0.75) < 1e-15); assert(rank(ones(3)) == 1);
% --- numerics
assert(abs(fzero(@(x) x^2 - 2, [0 2]) - sqrt(2)) < 1e-12);
xs = fsolve(@(x) [x(1) + x(2) - 3; x(1) - x(2) - 1], [0; 0], optimoptions('fsolve', 'Display', 'off')); assert(norm(xs - [2; 1]) < 1e-8);
assert(abs(integral(@(x) x.^2, 0, 1) - 1/3) < 1e-12); assert(abs(trapz([0 1 2], [0 1 4]) - 3) < 1e-12);
[tt, yy] = ode45(@(t, y) y, [0 1], 1); assert(abs(yy(end) - exp(1)) < 1e-3);
xm = fminsearch(@(x) (x(1) - 1)^2 + (x(2) + 2)^2, [0 0]); assert(norm(xm - [1 -2]) < 1e-3);
xb = fminbnd(@(x) (x - 2)^2, 0, 5); assert(abs(xb - 2) < 1e-4);
% --- random
rng(0); u1 = rand; rng(0); u2 = rand; assert(u1 == u2); assert(abs(u1 - 0.814723686393179) < 1e-12);
rng(1); assert(abs(rand - 0.417022004702574) < 1e-12);
rng(0); M3 = rand(2, 2); assert(abs(M3(2, 1) - 0.905791937075619) < 1e-12);
% --- misc semantics
x = 3; x = x'; assert(x == 3); e = []; assert(isempty(e)); assert(isequal(size([]), [0 0]));
s = 0; for k = [], s = 1; end, assert(s == 0);
str = "dq"; assert(isequal(str, 'dq'));
y = 1; y(1, 1) = 2; assert(y == 2);
P = [0.9 0.1; 0.2 0.8]; pis = [1 0]; for it = 1:2000, pis = pis * P; end, assert(norm(pis - [2/3 1/3]) < 1e-10);
A3 = zeros(2, 2); A3(:) = 1:4; assert(isequal(A3, [1 3; 2 4]));
A4 = 1:6; A4 = reshape(A4, 2, 3); A4(:, end+1) = [7; 8]; assert(isequal(size(A4), [2 4]));
nested = {{1, 2}, {3}}; assert(nested{1}{2} == 2);
sc.list{3} = 'c'; assert(numel(sc.list) == 3);
assert(isequal(max([]), [])); assert(sum([]) == 0); assert(prod([]) == 1);
assert(isequal(1e3, 1000)); assert(isequal(.5, 0.5)); assert(isequal(1.5e-3, 0.0015));
assert(isequal(numel('abc'), 3)); assert(isequal(double('A'), 65)); assert(isequal(char([72 105]), 'Hi'));
assert(isequal(int32(2.6), 3)); assert(isequal(floor(-0.5), -1));
assert(isequal(any(isnan([1 NaN])), true)); assert(isequal(isinf([Inf -Inf 0]), logical([1 1 0])));
assert(isequal(deal(7), 7)); [d1, d2] = deal(1, 2); assert(d1 == 1 && d2 == 2);
disp('ALL SEMANTICS TESTS PASSED')
