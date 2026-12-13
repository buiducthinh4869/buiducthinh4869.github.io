% Ham so va giai tich so
%% interp1
x = 0:5;
y = [0 1 4 9 16 25];
xi = [0.5 2.25 4.9];
emit('i1_lin', interp1(x, y, xi))
emit('i1_lin_out', interp1(x, y, [-1 6]))
emit('i1_spline_tol', interp1(x, y.^1.5, xi, 'spline'))
emit('i1_pchip_tol', interp1(x, sqrt(x), xi, 'pchip'))
emit('i1_nearest', interp1(x, y, [0.4 0.6 2.5 4.6], 'nearest'))
emit('i1_extrap', interp1(x, y, [-1 6], 'linear', 'extrap'))
emit('i1_extrapval', interp1(x, y, [-1 6], 'linear', 0))
emit('i1_spline_ex_tol', interp1(x, sin(x), 6, 'spline'))
emit('i1_col', interp1(x', y', [1.5; 2.5]))
emit('i1_mat', interp1(x', [y' 2*y'], 1.5))
emit('i1_prev', interp1(x, y, 2.5, 'previous'))
emit('i1_next', interp1(x, y, 2.5, 'next'))
emit('spline_tol', spline(x, cos(x), [0.3 3.7]))
emit('pchip_tol', pchip(x, x.^2, [0.3 3.7]))
%% interp2
[X, Y] = meshgrid(1:3, 1:4);
Z = X.^2 + Y;
emit('i2_lin', interp2(X, Y, Z, [1.5 2.5], [1.5 3.5]))
emit('i2_near', interp2(X, Y, Z, 2.4, 2.6, 'nearest'))
emit('i2_out', interp2(X, Y, Z, 5, 1))
emit('i2_noXY', interp2(Z, 1.5, 2))
%% poly
p = polyfit([1 2 3 4], [1 4 9 16], 2);
emit('polyfit_tol', p)
emit('polyfit1_tol', polyfit([0 1 2], [1 3 2], 1))
emit('polyval', polyval([1 -3 2], [0 1 2 3]))
r = roots([1 -6 11 -6]);
emit('roots_tol', sort(r))
rc = roots([1 0 1]);
emit('roots_cx_tol', sort(imag(rc)))
emit('roots_lead0_tol', roots([0 0 1 -2]))
emit('conv', conv([1 2], [1 3 1]))
[qq, rr] = deconv([1 5 7 3], [1 1]);
emit('deconv_q', qq)
emit('deconv_r', rr)
emit('polyder', polyder([1 2 3 4]))
emit('polyint', polyint([3 2 1]))
emit('poly', poly([1 2]))
%% quad
t = linspace(0, pi, 101);
emit('trapz_tol', trapz(t, sin(t)))
emit('trapz_unit', trapz([1 2 3 4]))
emit('trapz_mat', trapz([1 2; 3 4; 5 6]))
emit('cumtrapz', cumtrapz([1 2 3 4]))
emit('cumtrapz_x', cumtrapz([0 1 3], [1 2 3]))
emit('integral_tol', integral(@(z) exp(-z.^2), 0, 2))
emit('integral_inf_tol', integral(@(z) exp(-z.^2), -Inf, Inf))
emit('quad_tol', quad(@(z) z.^3, 0, 2))
emit('quadgk_tol', quadgk(@(z) 1 ./ sqrt(z), 0, 1))
emit('integral2_tol', integral2(@(a, b) a .* b, 0, 1, 0, 2))
%% diffgrad
emit('gradient', gradient([1 4 9 16 25]))
emit('gradient_h', gradient([1 4 9 16 25], 0.5))
[gx, gy] = gradient([1 2 4; 3 5 9]);
emit('gradient_x', gx)
emit('gradient_y', gy)
emit('diff_mat2', diff([1 2 4; 3 5 9], 1, 2))
%% solvers
emit('fzero_tol', fzero(@(z) z.^3 - 2, [0 2]))
emit('fzero_x0_tol', fzero(@(z) cos(z) - z, 0.5))
opts = optimset('TolX', 1e-12, 'TolFun', 1e-12, 'MaxFunEvals', 1e5, 'MaxIter', 1e5);
xm = fminsearch(@(v) (v(1) - 1).^2 + 10 * (v(2) + 2).^2, [0 0], opts);
emit('fminsearch_tol4', xm)
xr = fminsearch(@(v) 100 * (v(2) - v(1)^2)^2 + (1 - v(1))^2, [-1.2 1], opts);
emit('fminsearch_rosen_tol4', xr)
emit('fminbnd_tol5', fminbnd(@(z) (z - 2).^2 + 1, 0, 5))
emit('fminbnd2_tol5', fminbnd(@cos, 3, 4))
%% ode
o = odeset('RelTol', 1e-10, 'AbsTol', 1e-12);
[tt, yy] = ode45(@(t, y) -2 * y, [0 1], 1, o);
emit('ode_exp_tol5', yy(end))
emit('ode_t_end', tt(end))
[tt, yy] = ode45(@(t, y) [y(2); -y(1)], [0 0.5 1], [1; 0], o);
emit('ode_osc_tol5', yy)
emit('ode_osc_size', size(yy))
emit('ode_osc_t', tt)
%% grids
[A, B] = meshgrid(1:3, 4:5);
emit('meshgrid_A', A)
emit('meshgrid_B', B)
[A, B] = ndgrid(1:3, 4:5);
emit('ndgrid_A', A)
emit('ndgrid_B', B)
emit('linspace', linspace(0, 1, 5))
emit('linspace_1', linspace(0, 1, 1))
emit('linspace_def_n', numel(linspace(0, 1)))
emit('logspace', logspace(0, 2, 3))
emit('colon_frac', 0:0.1:0.3)
emit('colon_neg', 5:-2:0)
emit('colon_empty', size(5:1))
%% filter
emit('filter', filter(1, [1 -0.5], [1 1 1 1]))
emit('filter_ma', filter([1 1] / 2, 1, [2 4 6 8]))
%% filter2
emit('filter_ic', filter(1, [1 -0.5], [1 1], 2))
%% filter3
emit('filter_mat', filter([1 1], 1, [1 2; 3 4; 5 6]))
