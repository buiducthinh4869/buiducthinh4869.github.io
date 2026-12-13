% Chi so va gan
%% basic
A = magic(4);
emit('end1', A(end, :))
emit('end2', A(end))
emit('end3', A(2:end, end-1))
emit('colon', A(:, 2))
emit('colon_all', A(:)')
emit('lin', A([1 6 16]))
emit('lin_mat', A([1 2; 3 4]))
emit('rowsel', A([2 4], [1 3]))
emit('logic1', A(A > 10)')
emit('logic2', A(:, logical([1 0 1 0])))
emit('step', A(1, end:-1:1))
emit('emptyidx', A([], 1))
emit('emptyidx2', A(:, []))
v = 10:10:50;
emit('vrow_idx_col', v([1;2]))
c = (1:4)';
emit('vcol_idx_row', c([1 2]))
emit('mat_idx_vec', A(1:3))
%% assign
x = [1 2 3];
x(5) = 9;
emit('grow1', x)
y = [];
y(2, 3) = 1;
emit('grow2', y)
z = 1:3;
z(:, 3) = [];
emit('grow_del', z)
B = magic(3);
B(2, :) = [];
emit('delrow', B)
C = magic(3);
C(:, [1 3]) = [];
emit('delcol', C)
D = 1:6;
D([true false true false false false]) = [];
emit('dellogic', D)
E = magic(3);
E([1 5]) = [];
emit('dellin', E)
F = zeros(2);
F(:) = 1:4;
emit('colonassign', F)
G = eye(3);
G(2, :) = 5;
emit('scalarexp', G)
H = 1:5;
H(H > 2) = 0;
emit('logicassign', H)
s = 'abc';
s(5) = 'e';
emit('chargrow', double(s))
K = [];
K(3) = true;
emit('emptygrow_class', class(K))
L = zeros(2, 2);
L(3, 3, 2) = 7;
emit('grow3d', size(L))
M = 1:3;
M(end + 1) = 4;
emit('endplus', M)
N = magic(4);
N(2:3, 2:3) = [0 0; 0 0];
emit('blockassign', N)
P = (1:3)';
P(5) = 1;
emit('colgrow', P)
%% nd
R = reshape(1:24, 2, 3, 4);
emit('rs1', R(:, :, 2))
emit('rs2', size(reshape(1:6, [], 2)))
emit('rs3', R(2, 3, 4))
emit('rs_lin', R(end))
emit('perm', permute(R, [3 1 2]))
emit('perm_size', size(permute(R, [2 3 1])))
emit('sq', squeeze(R(1, 2, :)))
emit('sq2', size(squeeze(ones(1, 1, 3))))
emit('sq3', size(squeeze(ones(1, 3))))
emit('cat3', cat(3, [1 2], [3 4]))
emit('cat3_size', size(cat(3, ones(2), zeros(2), ones(2))))
emit('cat1', cat(1, [1 2], [3 4]))
emit('cat2', cat(2, [1; 2], [3; 4]))
emit('nd_sum', sum(R, 3))
emit('nd_idx', R(:, end, end))
emit('ndims', ndims(R))
emit('numel', numel(R))
%% ipermute
emit('ipermute', isequal(ipermute(permute(R, [3 1 2]), [3 1 2]), R))
%% flips
emit('flip', flip([1 2 3]))
emit('fliplr', fliplr([1 2; 3 4]))
emit('flipud', flipud([1 2; 3 4]))
emit('rot90', rot90([1 2; 3 4]))
emit('circshift', circshift(1:5, 2))
emit('repmat', repmat([1 2], 2, 2))
emit('horzcat_empty', [[] 1 2])
emit('vertcat_empty', size([zeros(0, 3); 1 2 3]))
emit('sub2ind', sub2ind([3 4], [1 2], [2 3]))
[i1, i2] = ind2sub([3 4], [5 12]);
emit('ind2sub', [i1; i2])
emit('tril', tril(magic(3)))
emit('triu', triu(magic(3), 1))
emit('diag', diag([1 2 3], 1))
emit('diag2', diag(magic(3))')
