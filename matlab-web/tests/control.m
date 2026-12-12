s = tf('s');
G = 1/(s^2 + 2*s + 1)
assert(strcmp(class(G), 'tf') && abs(dcgain(G) - 1) < 1e-12)
H = tf([1 3], [1 4 6]);
p = pole(H); assert(all(abs(sort(real(p)) + 2) < 1e-12))
z = zero(H); assert(abs(z + 3) < 1e-12)
T = feedback(5*G, 1); assert(abs(dcgain(T) - 5/6) < 1e-12)
[y, t] = step(G); assert(abs(y(end) - 1) < 0.01 && numel(y) == numel(t))
[yi, ti] = impulse(G); assert(abs(max(yi) - exp(-1)) < 0.01)
A = [0 1; -2 -3]; B = [0; 1]; C = [1 0]; D = 0;
sys = ss(A, B, C, D);
G2 = tf(sys); [n, d] = tfdata(G2, 'v'); assert(max(abs(d - [1 3 2])) < 1e-10 && abs(n(end) - 1) < 1e-10)
[K, S, e] = lqr(A, B, eye(2), 1); assert(all(real(e) < 0))
Ad = [1 0.1; 0 1]; Bd = [0.005; 0.1];
[Kd, Sd] = dlqr(Ad, Bd, eye(2), 1); assert(all(abs(eig(Ad - Bd*Kd)) < 1))
X = dare(Ad, Bd, eye(2), 1); assert(max(abs(X - Sd), [], 'all') < 1e-8)
sysd = c2d(sys, 0.1); assert(sysd.Ts == 0.1)
Gd = c2d(G, 0.5, 'zoh'); [yd, td] = step(Gd, 10); assert(abs(yd(end) - 1) < 0.02)
Kp = place(A, B, [-5 -6]); assert(max(abs(sort(eig(A - B*Kp)) - [-6; -5])) < 1e-8)
assert(rank(ctrb(A, B)) == 2 && rank(obsv(A, C)) == 2)
L = 4/(s*(s+1)*(s+2)); [Gm, Pm, Wcg, Wcp] = margin(L);
assert(abs(Wcg - sqrt(2)) < 1e-3 && abs(20*log10(Gm) - 20*log10(1.5)) < 0.01)
info = stepinfo(feedback(L, 1)); assert(info.Overshoot > 0)
t2 = 0:0.01:5; u = sin(t2); yl = lsim(G, u, t2); assert(numel(yl) == numel(t2))
Z = zpk([], [-1 -2], 3)
assert(isstable(G) && ~isstable(tf(1, [1 -1])))
sys
figure; step(G, feedback(5*G,1)); figure; bode(G); figure; rlocus(L); figure; nyquist(G);
damp(H)
disp('CONTROL OK')
