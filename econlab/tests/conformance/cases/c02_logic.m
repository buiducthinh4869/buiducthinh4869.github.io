% So sanh va logic, short-circuit, any/all/find
%% cmp
a = [1 2 3 4]; b = [4 3 2 1];
emit('lt', a < b)
emit('le', a <= b)
emit('gt', a > b)
emit('ge', a >= 2)
emit('eq', a == b)
emit('ne', a ~= b)
emit('cmpchar', 'abc' == 'abd')
emit('cmpbc', [1;2] < [1 2 3])
emit('cmpcx', (1+2i) == (1+2i))
emit('cmpnan', [NaN 1] ~= [NaN 1])
%% logic
emit('and', [1 0 1] & [1 1 0])
emit('or', [1 0 0] | [0 0 1])
emit('not', ~[1 0 2])
emit('xor', xor([1 0 1], [1 1 0]))
emit('andnum', 3 & 0)
emit('notempty', ~[])
emit('logical', logical([2 0 -1]))
emit('true23', true(2,3))
emit('false0', false(0,2))
emit('andbc', [1;0] & [1 1 0])
emit('plus_logical', true + true)
emit('class_lsum', class(true + true))
%% shortcircuit
x = 0;
if x ~= 0 && 1/x > 1
  r = 1;
else
  r = 0;
end
emit('sc1', r)
emit('sc2', true || error('cf:no', 'no'))
emit('sc3', false && error('cf:no', 'no'))
k = 0;
while k < 10 && mod(k, 7) ~= 6
  k = k + 1;
end
emit('sc4', k)
emit('sc5', class(1 && 2))
%% anyall
M = [0 1 0; 0 0 0; 1 1 0];
emit('any1', any(M))
emit('any2', any(M, 2))
emit('all1', all(M))
emit('all2', all(M > -1, 2))
emit('anyall', any(M(:)))
emit('any_empty', any([]))
emit('all_empty', all([]))
emit('any_e03', any(zeros(0,3)))
emit('all_e03', all(zeros(0,3)))
%% allanynan
emit('allnan', all(NaN))
emit('anynan', any(NaN))
%% find
v = [0 3 0 5 7 0 9];
emit('find1', find(v))
emit('find2', find(v, 2))
emit('find3', find(v, 2, 'last'))
emit('find4', find(v > 4, 1))
emit('find5', find(v, 1, 'first'))
emit('find6', find(v, 10))
[r, c] = find(M);
emit('find_r', r)
emit('find_c', c)
[r, c, vv] = find([0 2; 3 0]);
emit('find_v', vv)
emit('find_col', find([0;1;1]))
emit('find_empty', find([0 0 0]))
emit('find_emptyc', find(zeros(3,1)))
emit('find_mat', find(M))
emit('find_none', find([]))
emit('nnz', nnz(M))
%% predicates
emit('isequal', isequal([1 2], [1 2]))
emit('isequal2', isequal([1 2], [1 2 3]))
emit('isequal3', isequal('ab', 'ab', 'ab'))
emit('isequaln', isequaln([1 NaN], [1 NaN]))
emit('isequalnan', isequal([1 NaN], [1 NaN]))
emit('ismember', ismember([1 5 2], [2 3 1]))
[tf, loc] = ismember([1 5 2], [2 3 1]);
emit('ismember_loc', loc)
emit('ismember_str', ismember('b', {'a','b'}))
emit('ismember_cell', ismember({'a','z'}, {'a','b'}))
emit('isempty', isempty(zeros(0,3)))
emit('isrow', isrow([1 2 3]))
emit('iscol', iscolumn([1;2]))
emit('isscalar', isscalar(5))
emit('isvector', isvector(ones(2)))
emit('islogical', islogical([1 0] > 0))
