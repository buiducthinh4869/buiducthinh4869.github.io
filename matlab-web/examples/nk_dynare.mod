// MÔ HÌNH NEW KEYNESIAN 3 PHƯƠNG TRÌNH (tuyến tính) — Dynare-mini
// Thử đổi phi_pi = 0.9 (vi phạm nguyên tắc Taylor) để thấy điều kiện
// Blanchard-Kahn bị vi phạm (vô định).

var pi y i v;
varexo eps_v;
parameters beta sigma kappa phi_pi phi_y rho_v;

beta = 0.99; sigma = 1; kappa = 0.1;
phi_pi = 1.5; phi_y = 0.125; rho_v = 0.5;

model(linear);
  pi = beta*pi(+1) + kappa*y;               // đường Phillips NK
  y  = y(+1) - 1/sigma*(i - pi(+1));        // đường IS động
  i  = phi_pi*pi + phi_y*y + v;             // quy tắc Taylor
  v  = rho_v*v(-1) + eps_v;                 // cú sốc chính sách tiền tệ
end;

shocks;
  var eps_v = 0.25^2;
end;

check;
stoch_simul(order=1, irf=12) pi y i;
