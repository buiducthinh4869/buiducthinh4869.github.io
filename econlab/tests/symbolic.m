% Symbolic Math subset (SymPy)
syms x y a real
f = x^2*y + sin(x)
g = diff(f, x)
assert(isequal(g, 2*x*y + cos(x)))
assert(isequal(diff(x^3, 2), 6*x))
F = int(x^2, x)
assert(isequal(int(x^2, 0, 1), sym(1)/3))
s = solve(x^2 - 4 == 0, x);
assert(isequal(sort(double(s)), [-2; 2]))
S = solve([x + y == 3, x - y == 1], [x, y]);
assert(double(S.x) == 2 && double(S.y) == 1)
[sx, sy] = solve([x + y == 3, x - y == 1], [x, y]);
assert(double(sx) == 2)
J = jacobian([x*y; x + y^2], [x, y])
assert(isequal(size(J), [2 2]))
H = hessian(x^2*y, [x y]);
assert(isequal(H, [2*y, 2*x; 2*x, 0]))
t = taylor(exp(x), x, 'Order', 4)
assert(isequal(t, 1 + x + x^2/2 + x^3/6))
L = limit(sin(x)/x, x, 0); assert(double(L) == 1)
e = subs(f, [x y], [pi/2 2]); assert(abs(double(e) - (pi^2/2 + 1)) < 1e-12)
h = matlabFunction(g)
assert(abs(h(1, 2) - (4 + cos(1))) < 1e-12)
v = vpa(sqrt(2), 20); assert(abs(double(v) - sqrt(2)) < 1e-15)
A = [x 1; 0 y]; assert(isequal(det(A), x*y)); B = inv(A);
A(2,1) = 5; assert(isequal(A(2,1), sym(5)))
c = coeffs(3*x^2 + 2*x + 1, x); assert(isequal(double(c), [1 2 3]))
p = sym2poly(x^2 - 3*x + 2); assert(isequal(p, [1 -3 2]))
syms k(t)
sol = dsolve(diff(k, t) == -2*k, k(0) == 3)
assert(abs(double(subs(sol, t, 1)) - 3*exp(-2)) < 1e-12)
% Ramsey FOC example: Euler equation steady state
syms c kk alpha beta delta real
eq = beta*(alpha*kk^(alpha-1) + 1 - delta) == 1;
kss = solve(eq, kk);
kn = double(subs(kss, [alpha beta delta], [0.33 0.96 0.1]));
assert(abs(kn - ((1/0.96 - 0.9)/0.33)^(1/(0.33-1))) < 1e-9)
latex(x^2/y)
class(f)
disp('SYMBOLIC OK')
