// RAMSEY MODEL — PERFECT FORESIGHT SIMULATION (Dynare-mini)
// Productivity rises permanently by 10% from period 1 (endval), plus a
// temporary shock in periods 1-4 (shocks: periods/values). Newton solves the whole path.

var c k;
varexo a;
parameters alpha beta delta sigma;

alpha = 0.33; beta = 0.96; delta = 0.1; sigma = 2;

model;
  c^(-sigma) = beta*c(+1)^(-sigma)*(alpha*a(+1)*k^(alpha-1) + 1 - delta);
  k = a*k(-1)^alpha + (1-delta)*k(-1) - c;
end;

initval;            // initial steady state
  a = 1; k = 3; c = 1;
end;
steady;

endval;             // new steady state after the permanent shock
  a = 1.1;
end;
steady;

shocks;             // add a temporary shock
  var a; periods 1:4; values 1.2;
end;

perfect_foresight_setup(periods=100);
perfect_foresight_solver;
rplot k;
rplot c;
