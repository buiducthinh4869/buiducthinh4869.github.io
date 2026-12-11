// Chính sách tối ưu tùy nghi (discretion), cùng mô hình với nk_ramsey.mod
var pi y r u;
varexo eps_u;
parameters beta kappa sigma lam rho;
beta = 0.99; kappa = 0.1; sigma = 1; lam = 0.25; rho = 0.5;

model(linear);
pi = beta*pi(+1) + kappa*y + u;
y = y(+1) - sigma*(r - pi(+1));
u = rho*u(-1) + eps_u;
end;

shocks;
var eps_u; stderr 0.01;
end;

planner_objective pi^2 + lam*y^2;
discretionary_policy(planner_discount=beta, instruments=(r), irf=16, nograph, conditional_variance_decomposition=[1 4]) pi y r;
