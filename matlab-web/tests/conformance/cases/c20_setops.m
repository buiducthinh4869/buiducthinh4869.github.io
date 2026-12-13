% Phep toan tap hop va chi so
%% sets
[c, ia, ib] = intersect([5 1 3 3], [3 5 7]);
emit('int_c', c)
emit('int_ia', ia)
emit('int_ib', ib)
[u, iu, ju] = union([3 1], [2 1]);
emit('union', u)
[d, id] = setdiff([5 4 3 2 1], [2 4]);
emit('setdiff', d)
emit('setdiff_i', id)
emit('setxor', setxor([1 2 3], [3 4]))
[tf, loc] = ismember([1 5 2 9], [2 1 1 7]);
emit('ism_tf', tf)
emit('ism_loc', loc)
emit('ism_cell', ismember({'a', 'q'}, {'q', 'z'}))
emit('ism_rows', ismember([1 2; 3 4], [3 4], 'rows'))
emit('union_rows', union([1 2; 3 4], [1 2; 0 0], 'rows'))
emit('unique_rows', unique([1 2; 1 2; 0 1], 'rows'))
emit('intersect_cell', intersect({'b', 'a', 'c'}, {'c', 'b'}))
emit('setdiff_cell', setdiff({'x', 'y', 'z'}, {'y'}))
emit('unique_cell', unique({'b', 'a', 'b'}))
[uu, ii, jj] = unique([3 1 3 2]);
emit('uniq_i', ii)
emit('uniq_j', jj)
emit('unique_stable', unique([3 1 3 2], 'stable'))
emit('setdiff_stable', setdiff([5 4 3 2 1], [2 4], 'stable'))
emit('intersect_stable', intersect([5 1 3], [3 5], 'stable'))
emit('sets_empty', size(intersect([1 2], [3 4])))
%% index
emit('sub2ind', sub2ind([3 4], [1 2 3], [2 3 4]))
[r, c] = ind2sub([3 4], [5 12]);
emit('ind2sub_r', r)
emit('ind2sub_c', c)
emit('reshape_e', size(reshape(1:12, [], 4)))
emit('repmat', repmat([1 2], 2, 2))
emit('repmat3', size(repmat(1, [2 3 4])))
emit('cat3', size(cat(3, [1 2], [3 4])))
emit('squeeze', size(squeeze(ones(1, 1, 3))))
emit('permute', size(permute(ones(2, 3, 4), [3 1 2])))
emit('circshift', circshift([1 2 3 4], 1))
emit('circshift_m', circshift([1 2; 3 4; 5 6], -1))
emit('circshift_d', circshift([1 2 3; 4 5 6], 1, 2))
emit('rot90', rot90([1 2; 3 4]))
emit('flipud', flipud([1 2; 3 4]))
emit('flip2', flip([1 2; 3 4], 2))
a = 1:5; b = [10 20 30];
emit('end_nested', a(b(end) / 10))
v = 1:10; v([2 4]) = [];
emit('del', v)
M = magic(4); M(:, [1 3]) = [];
emit('del_col', M)
L = [1 2 3 4]; L(logical([1 0 1 0])) = [];
emit('del_log', L)
x = []; x(2, 3) = 5;
emit('grow', x)
y = 1:3; y(end + 1) = 4;
emit('end_plus', y)
z = zeros(2); z(:) = 1:4;
emit('colon_asgn', z)
w = magic(3); w(w > 5) = 0;
emit('mask_asgn', w)
emit('find_n', find([0 1 0 1 1], 2))
[rr, cc, vv] = find([0 2; 3 0]);
emit('find3', [rr cc vv])
emit('nnz', nnz([0 1 2 0]))
emit('any_dim', any([0 0; 0 1], 2))
emit('isrow', [isrow([1 2]), iscolumn([1; 2]), isvector(5), isscalar([1 2]), ismatrix(ones(2, 2, 2))])
emit('numel_nd', numel(ones(2, 3, 4)))
emit('ndims', ndims(ones(2, 3, 4)))
emit('size_dim', size(ones(2, 3, 4), 3))
[s1, s2] = size(ones(2, 3, 4));
emit('size_two', [s1 s2])
emit('length', length(ones(3, 7)))
emit('isempty_z', isempty(zeros(0, 3)))
emit('accum', accumarray([1; 2; 1; 3], [10; 20; 30; 40]))
emit('accum2d', accumarray([1 1; 2 2; 1 1], [1; 2; 3]))
emit('accum_max', accumarray([1; 2; 1], [5; 1; 7], [], @max))
emit('histc', histc([1 2 2 3 5], 1:5))
