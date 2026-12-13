% Sap xep, unique, histc/histcounts, accumarray
%% sort
X = [3 1 4; 1 5 9; 2 6 5; 3 5 8];
[s, k] = sort([3 1 2 1]);
emit('sort_v', s)
emit('sort_i', k)
[s, k] = sort([3 1 2 1], 'descend');
emit('sortd_v', s)
emit('sortd_i', k)
emit('sort_mat', sort(X))
emit('sort_mat2', sort(X, 2, 'descend'))
emit('sort_nan', sort([3 NaN 1]))
emit('sort_nan_d', sort([3 NaN 1], 'descend'))
emit('sortrows', sortrows([3 1; 1 2; 3 0]))
emit('sortrows_col', sortrows([3 1; 1 2; 3 0], -2))
emit('sort_cell', sort({'pear', 'apple', 'fig'}))
%% unique
[C, ia, ic] = unique([3 1 2 1 3]);
emit('uniq_c', C)
emit('uniq_ia', ia)
emit('uniq_ic', ic)
[C, ia, ic] = unique([3 1 2 1 3], 'stable');
emit('uniqs_c', C)
emit('uniqs_ia', ia)
emit('uniqs_ic', ic)
emit('uniq_rows', unique([1 2; 1 2; 0 1], 'rows'))
emit('uniq_col', unique([2; 1; 2]))
emit('uniq_cell', unique({'b', 'a', 'b'}))
%% hist
emit('histc', histc([1 2 2 3 5], 1:5))
emit('histc_edge', histc([0 1 1.5 2], [0 1 2]))
emit('accum1', accumarray([1; 2; 1; 3], [10; 20; 30; 40]))
emit('accum2', accumarray([1 1; 2 2; 1 1], [1; 2; 3]))
emit('accum_max', accumarray([1; 2; 1], [5; 2; 7], [], @max))
emit('accum_sz', accumarray([1; 2], [1; 1], [4 1]))
%% histcounts
emit('histcounts', histcounts([1 2 2 3 5], 1:5))
emit('histcounts_n', histcounts([1 2 2 3 5], 2))
%% more
[~, ord] = sort([2 1 2 1]);
emit('sort_stable_i', ord)
emit('sort_col_default', sort([3; 1; 2]))
emit('sort_char', sort('hello'))
emit('issorted', issorted([1 2 2 3]))
%% histc2
emit('histc_mat', histc([1 2; 2 3], 1:3))
%% accum2
emit('accum_fill', accumarray([1; 3], [5; 6], [], [], -1))
emit('accum_cell', accumarray([1; 2; 1], [1; 2; 3], [], @(v) {v'}))
%% uniqlast
[~, ia_last] = unique([3 1 2 1 3], 'last');
emit('uniq_ia_last', ia_last)
emit('cummax', cummax([1 3 2 5 4]))
emit('cummin', cummin([5 3 4 1 2]))
