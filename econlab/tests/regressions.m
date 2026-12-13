% Regression tests from the independent review (must print R2 OK)
global GG; GG = [1 2]; modg(); assert(GG(1) == 100);
[u,i,j] = unique([1 2;1 2;0 1],'rows'); assert(isequal(u,[0 1;1 2]) && isequal(i,[3;1]) && isequal(j,[2;2;1]));
assert(isequal(intersect([5 1 3],[3 5],'stable'), [5 3])); assert(isequal(setdiff([1 2;3 4],[1 2],'rows'), [3 4]));
R = chol([4 2; 2 3]); assert(norm(R'*R - [4 2;2 3]) < 1e-12);
[Rp, p] = chol([1 2; 2 1]); assert(p == 2 && isequal(size(Rp), [1 1]));
opts = odeset('Events', @ev);
[t,y,te,ye] = ode45(@(t,y) [y(2); -9.81], 0:0.5:5, [10; 0], opts);
assert(abs(t(end) - te) < 1e-12 && abs(te - sqrt(20/9.81)) < 1e-4);
x = fzero(@(x) x.^2 + 1, 1); assert(isnan(x));
v = 1:10; assert(isequal(v(min(end,3)), 3));
[AA,BB,Q,Z,V,W] = qz([1 2;3 4],[5 6;7 8]); lam = eig([1 2;3 4],[5 6;7 8]);
assert(norm([1 2;3 4]*V(:,1) - lam(1)*[5 6;7 8]*V(:,1)) < 1e-10 || norm([1 2;3 4]*V(:,1) - lam(2)*[5 6;7 8]*V(:,1)) < 1e-10);
disp('R2 OK')
function modg()
global GG
GG(1) = 100;
end
function [v, term, dir] = ev(t, y)
v = y(1); term = 1; dir = -1;
end
