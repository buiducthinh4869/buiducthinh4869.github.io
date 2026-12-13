%% Object-oriented programming (classdef) with the Solow model
% The class |MoHinhSolow| lives in the file |MoHinhSolow.m| in the same folder. It has
% default properties, a dependent property (|kss|), ordinary methods and a static method.

%% Create a model and read its properties
m = MoHinhSolow(0.33, 0.25, 0.05, 0.01)
fprintf('Steady-state capital: %.4f\n', m.kss);

%% Value class: a change returns a new object
m2 = m.doiTietKiem(0.35);
fprintf('s = %.2f -> kss = %.4f (m still has s = %.2f)\n', m2.s, m2.kss, m.s);

%% Simulate convergence to the steady state
[k1, y1] = m.moPhong(0.5, 150);
[k2, y2] = moPhong(m2, 0.5, 150);
plot(1:150, k1, 1:150, k2); hold on
yline(m.kss, '--'); yline(m2.kss, ':'); hold off
legend('s = 0.25', 's = 0.35', 'Location', 'southeast'); xlabel('t'); ylabel('k_t')
title('Convergence of capital per worker')

%% Static methods and functions that ask about a class
cg = MoHinhSolow.goldenRule(0.33, 0.05, 0.01)
class(m), isa(m, 'MoHinhSolow')
properties(m)
