%% RAMSEY THỜI GIAN LIÊN TỤC BẰNG BVP4C VÀ TỐI ƯU TOÀN CỤC
% Mô hình Ramsey:  k' = k^alpha - delta*k - c,   c'/c = (alpha*k^(alpha-1) - delta - rho)/theta
% Điều kiện biên: k(0) = k0 (dưới trạng thái dừng), k(T) = k* (T đủ lớn: xấp xỉ đường yên ngựa).

alpha = 0.33; delta = 0.05; rho = 0.03; theta = 2;
kss = (alpha/(delta + rho))^(1/(1 - alpha));
css = kss^alpha - delta*kss;
k0 = 0.5*kss;  T = 120;

%% 1. Giải bài toán biên bằng bvp4c
ode = @(t, y) [y(1)^alpha - delta*y(1) - y(2);
               y(2)*(alpha*y(1)^(alpha - 1) - delta - rho)/theta];
bc  = @(ya, yb) [ya(1) - k0; yb(1) - kss];
solinit = bvpinit(linspace(0, T, 60), [kss; css]);
sol = bvp4c(ode, bc, solinit);
t = linspace(0, 60, 200);
Y = deval(sol, t);
fprintf('Tiêu dùng ban đầu trên đường yên ngựa: c(0) = %.4f (c* = %.4f)\n', Y(2,1), css);

figure;
subplot(1,2,1); plot(t, Y(1,:), 'LineWidth', 1.5); yline(kss, '--'); title('Vốn k(t)'); grid on
subplot(1,2,2); plot(t, Y(2,:), 'LineWidth', 1.5); yline(css, '--'); title('Tiêu dùng c(t)'); grid on

%% 2. Tối ưu toàn cục: hàm có nhiều cực tiểu địa phương
f = @(x) x(1)^2 + x(2)^2 - 4*cos(3*x(1)) - 4*cos(3*x(2));
x_local = fminsearch(f, [2 2])                               % kẹt ở cực tiểu địa phương
pr = createOptimProblem('fmincon', 'objective', f, 'x0', [2 2], 'lb', [-5 -5], 'ub', [5 5]);
x_ms = run(MultiStart('Display', 'off'), pr, 20)              % tìm được cực tiểu toàn cục (0, 0)
rng(1); x_pso = particleswarm(f, 2, [-5 -5], [5 5])
