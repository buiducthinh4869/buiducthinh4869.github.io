// MÔ HÌNH NEW KEYNESIAN VỚI CẬN DƯỚI LÃI SUẤT BẰNG 0 (ZLB) - OCCBIN
// Phương trình chính sách có hai phiên bản: relax (quy tắc Taylor) và bind (i = 0).
// occbin_solver giải nghiệm tuyến tính từng khúc (Guerrieri-Iacoviello 2015).
var y pi i inot d;
varexo eps_d;
parameters beta kappa phi_pi phi_y rstar rho;
beta = 0.99; kappa = 0.1; phi_pi = 1.5; phi_y = 0.5; rstar = 0.01; rho = 0.8;

model;
// đường IS: cầu hôm nay phụ thuộc lãi suất thực và cú sốc cầu d
y = y(+1) - (i - pi(+1) - rstar) + d;
// đường Phillips
pi = beta*pi(+1) + kappa*y;
// lãi suất "mong muốn" theo quy tắc Taylor
inot = rstar + phi_pi*pi + phi_y*y;
d = rho*d(-1) + eps_d;
[name='chinh_sach', relax='zlb']
i = inot;
[name='chinh_sach', bind='zlb']
i = 0;
end;

occbin_constraints;
name 'zlb'; bind inot <= 0; relax inot > 0;
end;

// cú sốc cầu âm lớn bất ngờ ở kỳ 1
shocks(surprise);
var eps_d; periods 1; values -0.03;
end;

steady;
check;
occbin_setup;
occbin_solver(simul_periods=30);
occbin_write_regimes;
occbin_graph y pi i inot;
