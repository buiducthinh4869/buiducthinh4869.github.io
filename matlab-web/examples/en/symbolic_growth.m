%% THE NEOCLASSICAL GROWTH MODEL WITH SYMBOLIC MATH
% Derive the steady state and linearize the system (Euler equation + resource constraint)
% entirely symbolically, then turn it into numbers to check for a saddle point.
% The first run downloads SymPy (a few seconds).

%% 1. Declare variables and parameters
syms k c kp cp real
syms alpha beta delta sigma positive

u_c  = @(c) c^(-sigma);                       % CRRA marginal utility
euler    = u_c(c) - beta * u_c(cp) * (alpha * kp^(alpha - 1) + 1 - delta);
resource = kp - (k^alpha + (1 - delta) * k - c);

%% 2. Steady state (k = kp, c = cp)
kss = solve(subs(euler, [kp cp], [k c]) == 0, k)
css = simplify(kss^alpha - delta * kss);
latex(kss)

%% 3. Linearization: F(x_{t+1}, x_t) = 0 with x = [k; c]
F  = [euler; resource];
A  = jacobian(F, [kp cp]);                    % derivatives with respect to future variables
B  = jacobian(F, [k c]);                      % derivatives with respect to current variables

%% 4. Substitute the parameters and check for a saddle point
par = [0.33 0.96 0.1 2];
kn = double(subs(kss, [alpha beta delta sigma], par));
cn = double(subs(css, [alpha beta delta sigma], par));
ss = [kn kn cn cn];
An = double(subs(A, [alpha beta delta sigma k kp c cp], [par ss]));
Bn = double(subs(B, [alpha beta delta sigma k kp c cp], [par ss]));
lam = eig(-An \ Bn)                           % x_{t+1} = M x_t
fprintf('k* = %.4f, c* = %.4f, eigenvalues outside the unit circle: %d (exactly 1 needed)\n', ...
        kn, cn, sum(abs(lam) > 1));
