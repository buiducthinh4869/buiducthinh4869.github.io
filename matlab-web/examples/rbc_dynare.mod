// MÔ HÌNH RBC CÓ LAO ĐỘNG — chạy bằng Dynare-mini
// Bấm Run (F5) hoặc gõ:  dynare rbc_dynare   trong Command Window.
// Kết quả: trạng thái dừng, trị riêng (Blanchard-Kahn), hàm chính sách,
// mô men lý thuyết, IRF; oo_ và M_ trong Workspace như Dynare.

var y c k l z invest;
varexo e;
parameters beta alpha delta rho psi;

beta  = 0.99;    // hệ số chiết khấu
alpha = 0.33;    // tỷ phần vốn
delta = 0.025;   // khấu hao
rho   = 0.95;    // độ bền cú sốc năng suất
psi   = 1.75;    // trọng số của thời gian nghỉ

model;
  1/c = beta/c(+1) * (alpha*y(+1)/k + 1 - delta);   // Euler
  psi*c/(1 - l) = (1 - alpha)*y/l;                  // cung lao động
  c + invest = y;                                   // ràng buộc nguồn lực
  y = exp(z) * k(-1)^alpha * l^(1 - alpha);         // sản xuất
  k = invest + (1 - delta)*k(-1);                   // tích lũy vốn
  z = rho*z(-1) + e;                                // năng suất
end;

steady_state_model;
  kl = (alpha/(1/beta - 1 + delta))^(1/(1 - alpha));   // k/l
  yl = kl^alpha;
  cl = yl - delta*kl;
  l  = (1 - alpha)*yl/(psi*cl + (1 - alpha)*yl);
  k  = kl*l;  y = yl*l;  c = cl*l;  invest = delta*k;  z = 0;
end;

shocks;
  var e; stderr 0.01;
end;

steady;
check;
stoch_simul(order=1, irf=40) y c invest l k;
