S = sparse([1 5; 3 0]); S(S > 2) = 0; assert(isequal(full(S), [1 0; 0 0]));
B = sparse([1 20; 30 4]); x = B(B > 10); assert(isequal(full(x), [30; 20]));
v = sparse([1; 2; 3]); y = speye(3) * sum(v); assert(isequal(full(y), 6 * eye(3)));
A = sparse([4 1 0; 1 3 1; 0 1 2]); [xg, fl] = gmres(A, [1; 2; 3], [], 1e-10, 50); assert(fl == 0 && norm(A * xg - [1; 2; 3]) < 1e-8);
[xp, fl, rr, it] = pcg(A, [1; 2; 3], 1e-10, 100); assert(it > 0);
assert(numel(eigs(A, 2)) == 2);
s = struct('a', {1, 2, 3}); t = s(arrayfun(@(e) e.a > 1, s)); assert(numel(t) == 2);
M = sparse([]); M = [M; sparse([1 2 3])]; assert(isequal(size(M), [1 3]));
disp('FIXES OK')
