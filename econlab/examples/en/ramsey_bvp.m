%% CONTINUOUS-TIME RAMSEY WITH BVP4C, AND GLOBAL OPTIMIZATION
% Ramsey model:  k' = k^alpha - delta*k - c,   c'/c = (alpha*k^(alpha-1) - delta - rho)/theta
% Boundary conditions: k(0) = k0 (below the steady state), k(T) = k* (T large: approximates the saddle path).

alpha = 0.33; delta = 0.05; rho = 0.03; theta = 2;
kss = (alpha/(delta + rho))^(1/(1 - alpha));
css = kss^alpha - delta*kss;
k0 = 0.5*kss;  T = 120;

%% 1. Solve the boundary value problem with bvp4c
ode = @(t, y) [y(1)^alpha - delta*y(1) - y(2);
               y(2)*(alpha*y(1)^(alpha - 1) - delta - rho)/theta];
bc  = @(ya, yb) [ya(1) - k0; yb(1) - kss];
solinit = bvpinit(linspace(0, T, 60), [kss; css]);
sol = bvp4c(ode, bc, solinit);
t = linspace(0, 60, 200);
Y = deval(sol, t);
fprintf('Initial consumption on the saddle path: c(0) = %.4f (c* = %.4f)\n', Y(2,1), css);

figure;
subplot(1,2,1); plot(t, Y(1,:), 'LineWidth', 1.5); yline(kss, '--'); title('Capital k(t)'); grid on
subplot(1,2,2); plot(t, Y(2,:), 'LineWidth', 1.5); yline(css, '--'); title('Consumption c(t)'); grid on

%% 2. Global optimization: a function with many local minima
f = @(x) x(1)^2 + x(2)^2 - 4*cos(3*x(1)) - 4*cos(3*x(2));
x_local = fminsearch(f, [2 2])                               % stuck in a local minimum
pr = createOptimProblem('fmincon', 'objective', f, 'x0', [2 2], 'lb', [-5 -5], 'ub', [5 5]);
x_ms = run(MultiStart('Display', 'off'), pr, 20)              % finds the global minimum (0, 0)
rng(1); x_pso = particleswarm(f, 2, [-5 -5], [5 5])
