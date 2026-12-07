% Sparse-matrix tests (must print SPARSE OK)
A = sparse([1 2 3], [1 2 3], [4 5 6]); assert(issparse(A)); assert(isequal(full(A), diag([4 5 6])));
assert(isequal(size(A), [3 3])); assert(nnz(A) == 3); assert(isequal(class(A), 'double'));
S = sparse([1 1 2], [1 1 3], [1 2 5], 3, 4); assert(isequal(full(S), [3 0 0 0; 0 0 5 0; 0 0 0 0]));   % duplicates summed
I = speye(3); assert(issparse(I) && isequal(full(I), eye(3)));
B = A + I; assert(issparse(B)); assert(isequal(full(B), diag([5 6 7])));
C = A * [1; 1; 1]; assert(~issparse(C)); assert(isequal(C, [4; 5; 6]));
D = A * A; assert(issparse(D)); assert(isequal(full(D), diag([16 25 36])));
E = 2 * A; assert(issparse(E)); F = A .* 2; assert(issparse(F)); G = A'; assert(issparse(G));
H = A + 1; assert(~issparse(H)); assert(isequal(H, diag([4 5 6]) + 1));
x = A \ [4; 10; 18]; assert(~issparse(x)); assert(norm(x - [1; 2; 3]) < 1e-12);
assert(A(2, 2) == 5); assert(A(5) == 5); sub = A(1:2, 1:2); assert(issparse(sub) && isequal(full(sub), [4 0; 0 5]));
A(1, 3) = 7; assert(issparse(A)); assert(full(A(1, 3)) == 7);
A(2, :) = [1 1 1]; assert(isequal(full(A(2, :)), [1 1 1]));
K = [A, speye(3); speye(3), A]; assert(issparse(K)); assert(isequal(size(K), [6 6]));
n = 5; e = ones(n, 1);
T = spdiags([e -2*e e], -1:1, n, n); assert(isequal(full(T), full(gallery_tri(n))));
W = spdiags([1:5]', 1, 5, 5); assert(isequal(full(W(1, 2)), 2));      % m >= n: B indexed by column
W2 = spdiags([1:6]', 1, 4, 6); assert(isequal(full(W2(1, 2)), 1));    % m < n: B indexed by row
[r, c, v] = find(sparse([0 2; 3 0])); assert(isequal(r, [2; 1]) && isequal(c, [1; 2]) && isequal(v, [3; 2]));
assert(isequal(full(sum(T)), [-1 0 0 0 -1])); assert(isequal(full(sum(T, 2)), [-1; 0; 0; 0; -1]));
lam = eigs(-T, 2, 'smallestabs'); ev = sort(eig(full(-T))); assert(norm(sort(lam) - ev(1:2)) < 1e-8);
assert(abs(norm(T, 1) - 4) < 1e-12); assert(abs(norm(T, 'fro') - norm(full(T), 'fro')) < 1e-12);
assert(isequal(nonzeros(sparse([0 3; 4 0])), [4; 3]));
Z = sparse(2, 3); assert(nnz(Z) == 0 && isequal(size(Z), [2 3]));
P = kron(speye(2), sparse([1 2; 3 4])); assert(issparse(P) && isequal(full(P(3:4, 3:4)), [1 2; 3 4]));
M = sprand(50, 50, 0.1) + 50 * speye(50); b = ones(50, 1);
[xp, flag] = pcg(M' * M, M' * b, 1e-10, 500); assert(flag == 0 && norm(M * xp - b) < 1e-6);
Q = T; Q(3, 3) = 0; assert(nnz(Q) == nnz(T) - 1);
AT = T'; AT(1, :) = [1 zeros(1, n - 1)]; assert(full(AT(1, 1)) == 1 && nnz(AT(1, :)) == 1);
assert(isequal(full(reshape(sparse([1 0; 0 2]), 1, 4)), [1 0 0 2]));
assert(isequal(full(diag(sparse([1 2]))), [1 0; 0 2]));
disp('SPARSE OK')
function T = gallery_tri(n)
T = diag(-2 * ones(n, 1)) + diag(ones(n - 1, 1), 1) + diag(ones(n - 1, 1), -1);
end
