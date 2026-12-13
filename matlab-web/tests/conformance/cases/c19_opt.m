% Toi uu va nghiem
%% fzero
emit('fzero_tol6', fzero(@(x) x^3 - 2, 1))
emit('fzero_br_tol6', fzero(@(x) cos(x) - x, [0 1]))
[x, fv, ef] = fzero(@(x) x^2 - 4, [0 5]);
emit('fzero_ef', ef)
emit('fzero_x_tol6', x)
%% fminsearch
f = @(x) (x(1) - 1)^2 + 2 * (x(2) + 0.5)^2;
[x, fv] = fminsearch(f, [0 0]);
emit('fms_x_tol3', x)
emit('fms_f_tol3', fv + 1)
o = optimset('TolX', 1e-10, 'TolFun', 1e-10, 'MaxFunEvals', 5000, 'MaxIter', 5000);
emit('fms_tight_tol6', fminsearch(@(x) (x - 3)^2, 0, o))
emit('optimget', optimget(o, 'TolX'))
%% fminbnd
[x, fv] = fminbnd(@(x) (x - 2)^2 + 1, 0, 5);
emit('fminbnd_x_tol5', x)
emit('fminbnd_f_tol6', fv)
emit('fminbnd_edge_tol3', fminbnd(@(x) x, 1, 3))
%% fsolve
o2 = optimset('Display', 'off');
x = fsolve(@(x) [x(1)^2 + x(2)^2 - 4; x(1) - x(2)], [1; 1], o2);
emit('fsolve_tol6', x)
%% roots_poly
emit('roots_tol', sort(roots([1 -6 11 -6])))
emit('poly', poly([1 2 3]))
emit('polyval', polyval([1 2 3], [0 1 2]))
emit('conv', conv([1 1], [1 -1]))
[q, r] = deconv([1 0 -1], [1 1]);
emit('deconv_q', q)
emit('deconv_r', r)
emit('polyder', polyder([1 2 3 4]))
emit('polyint', polyint([3 2 1]))
emit('roots_c_tol', sort(abs(roots([1 0 1]))))
%% quad
emit('integral_tol6', integral(@(x) exp(-x.^2), 0, 1))
emit('integral_inf_tol6', integral(@(x) exp(-x), 0, Inf))
emit('quadgk_tol6', quadgk(@(x) 1 ./ sqrt(x), 0, 1))
emit('integral2_tol6', integral2(@(x, y) x .* y, 0, 1, 0, 2))
emit('quad_tol6', quad(@(x) x.^2, 0, 3))
emit('lsq_tol', lsqnonneg([1 0; 0 1; 1 1], [1; -1; 2]))
