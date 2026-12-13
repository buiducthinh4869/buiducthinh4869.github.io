%% Optimal control and linear dynamic systems (Control System Toolbox)
% Model: a policy that stabilizes output, with second-order transmission lags.
% Uses |tf|, |ss|, |feedback|, |step|, |bode|, |margin|, |lqr|, |dlqr|.

%% Transfer function and step response
s = tf('s');
G = 1/(s^2 + 0.8*s + 1)          % the economy: damped oscillations
K = 2;                            % strength of the policy response
T = feedback(K*G, 1)              % closed loop
figure; step(G, T); legend('No policy', 'Feedback K = 2')
info = stepinfo(T)

%% Stability margins
L = 4/(s*(s + 1)*(s + 2));
[Gm, Pm, Wcg, Wcp] = margin(L);
fprintf('Gain margin %.2f dB at %.3f rad/s, phase margin %.1f degrees\n', 20*log10(Gm), Wcg, Pm);
figure; bode(L)

%% Discrete LQR: linear-quadratic macroeconomics
% x(t+1) = A x(t) + B u(t), minimize the sum of x'Qx + u'Ru
A = [1.1 0.3; 0 0.9]; B = [0; 1];
Q = eye(2); R = 0.5;
[F, P] = dlqr(A, B, Q, R)
x = [1; 1]; X = zeros(2, 30);
for t = 1:30
    X(:, t) = x;
    x = (A - B*F)*x;
end
figure; plot(0:29, X'); legend('x_1', 'x_2'); title('Path under the optimal rule u = -Fx'); xlabel('t')
