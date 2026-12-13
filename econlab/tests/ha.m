% heterogeneous-agent toolkit
[z, P] = rouwenhorst(0.9, 0.1, 7);
pz = markov_stationary(P);
m = pz' * z; v = pz' * (z - m).^2;
ac = (pz .* (z - m))' * (P * (z - m)) / v;
assert(abs(m) < 1e-12 && abs(v - 0.1^2/(1-0.81)) < 1e-12 && abs(ac - 0.9) < 1e-12)
assert(max(abs(sum(P, 2) - 1)) < 1e-14 && all(size(P) == [7 7]))
[zt, Pt] = tauchen(9, 0.2, 0.8, 0.05, 3);
assert(max(abs(sum(Pt, 2) - 1)) < 1e-12 && abs(mean(zt) - 1) < 1e-12)
pt = markov_stationary(Pt); assert(abs(sum(pt) - 1) < 1e-12 && all(pt > 0))
% Young lotteries: mean of next-period assets matches the policy exactly
ag = linspace(0, 10, 50)'; ap = min(max(0.9*ag + 0.3*z', 0), 10);
T = young_transition(ap, ag, P);
assert(issparse(T) && max(abs(full(sum(T, 2)) - 1)) < 1e-13)
A = repmat(ag, 7, 1);
assert(max(abs(T * A - ap(:))) < 1e-12)
d = markov_stationary(T); D = reshape(d, 50, 7);
assert(abs(sum(D(:)) - 1) < 1e-12 && max(abs(sum(D, 1)' - pz)) < 1e-9)
rng(1); s = markov_simulate(P, 2000, 4); assert(all(s >= 1 & s <= 7) && numel(s) == 2000)
disp('HA OK')
