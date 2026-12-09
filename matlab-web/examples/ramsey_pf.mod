// MÔ HÌNH RAMSEY — MÔ PHỎNG PERFECT FORESIGHT (Dynare-mini)
// Năng suất tăng vĩnh viễn 10% từ kỳ 1 (endval), cộng thêm một cú sốc
// tạm thời ở kỳ 1-4 (shocks: periods/values). Newton giải cả quỹ đạo.

var c k;
varexo a;
parameters alpha beta delta sigma;

alpha = 0.33; beta = 0.96; delta = 0.1; sigma = 2;

model;
  c^(-sigma) = beta*c(+1)^(-sigma)*(alpha*a(+1)*k^(alpha-1) + 1 - delta);
  k = a*k(-1)^alpha + (1-delta)*k(-1) - c;
end;

initval;            // trạng thái dừng ban đầu
  a = 1; k = 3; c = 1;
end;
steady;

endval;             // trạng thái dừng mới sau cú sốc vĩnh viễn
  a = 1.1;
end;
steady;

shocks;             // thêm cú sốc tạm thời
  var a; periods 1:4; values 1.2;
end;

perfect_foresight_setup(periods=100);
perfect_foresight_solver;
rplot k;
rplot c;
