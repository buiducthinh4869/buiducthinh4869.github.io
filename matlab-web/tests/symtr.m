syms t s a w x y n z
F = laplace(exp(-a*t)); assert(isequal(simplify(F - 1/(s + a)), sym(0)))
f = ilaplace(1/(s^2 + 1)); assert(isequal(simplify(f - sin(t)), sym(0)))
L = laplacian(x^2 + y^3, [x y]); assert(isequal(simplify(L - (2 + 6*y)), sym(0)))
Z = ztrans(sym(1), n, z)
G = fourier(exp(-x^2), x, w)
disp('SYMTR OK')
