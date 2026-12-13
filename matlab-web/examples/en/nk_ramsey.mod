// Optimal monetary policy under commitment (Ramsey) in a linear NK model
// No interest rate rule: the central bank chooses r to minimize the loss pi^2 + lam*y^2
var pi y r u;
varexo eps_u;
parameters beta kappa sigma lam rho;
beta = 0.99; kappa = 0.1; sigma = 1; lam = 0.25; rho = 0.5;

model(linear);
pi = beta*pi(+1) + kappa*y + u;          // Phillips curve (u: cost-push shock)
y = y(+1) - sigma*(r - pi(+1));          // IS curve
u = rho*u(-1) + eps_u;
end;

shocks;
var eps_u; stderr 0.01;
end;

planner_objective pi^2 + lam*y^2;
ramsey_policy(planner_discount=beta, instruments=(r), irf=16, nograph) pi y r;
