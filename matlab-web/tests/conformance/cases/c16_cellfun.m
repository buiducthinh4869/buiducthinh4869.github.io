% cellfun, arrayfun, struct, containers.Map
%% cellfun
c = {1, [1 2 3], 'abc', []};
emit('cf_numel', cellfun(@numel, c))
emit('cf_isempty', cellfun('isempty', c))
emit('cf_length', cellfun('length', c))
emit('cf_class', cellfun(@class, c, 'UniformOutput', false))
emit('cf_two', cellfun(@(x, y) x + y, {1, 2}, {10, 20}))
[mx, ix] = cellfun(@max, {[1 5 2], [7 3]});
emit('cf_max_v', mx)
emit('cf_max_i', ix)
emit('cf_err', cellfun(@(x) x * 2, {1, 'a'}, 'ErrorHandler', @(e, varargin) -1))
emit('cf_uo', cellfun(@(x) x(:)', {[1; 2], [3; 4; 5]}, 'UniformOutput', false))
%% arrayfun
emit('af_sq', arrayfun(@(x) x^2, [1 2 3]))
emit('af_mat', arrayfun(@(x) x + 1, [1 2; 3 4]))
emit('af_uo', arrayfun(@(n) 1:n, 1:3, 'UniformOutput', false))
s = struct('a', {1, 2, 3});
emit('af_struct', arrayfun(@(t) t.a * 10, s))
%% structfun
st.x = 1; st.y = [2 3]; st.z = 4;
emit('sf_uo', structfun(@numel, st))
emit('sf_cell', structfun(@(v) v * 2, st, 'UniformOutput', false))
%% conversions
emit('c2m', cell2mat({[1 2], [3]; [4 5], [6]}))
emit('n2c', num2cell([1 2; 3 4]))
emit('m2c', mat2cell(magic(4), [2 2], [3 1]))
emit('s2c', struct2cell(st))
emit('c2s', cell2struct({1; 'b'}, {'f1'; 'f2'}, 1))
emit('fn', fieldnames(st))
emit('isfield', isfield(st, {'x', 'q', 'z'}))
emit('rmfield', rmfield(st, 'y'))
emit('orderf', fieldnames(orderfields(struct('b', 1, 'a', 2, 'c', 3))))
emit('getf', getfield(st, 'y'))
emit('setf', setfield(st, 'x', 9))
emit('dynf', st.('z'))
emit('iscellstr', [iscellstr({'a', 'b'}), iscellstr({'a', 1})])
emit('cellfun_str', cellfun(@upper, {'ab', 'cd'}, 'UniformOutput', false))
emit('struct_arr_size', size(struct('a', {1, 2; 3, 4})))
emit('struct_cellval', struct('a', {{1, 2}}))
emit('numel_struct', numel(struct('a', {})))
%% map
m = containers.Map();
m('one') = 1; m('two') = 2; m('three') = 3;
emit('map_keys', keys(m))
emit('map_vals', values(m))
emit('map_count', m.Count)
emit('map_has', isKey(m, {'one', 'four'}))
m2 = containers.Map({'a', 'b'}, {10, 20});
emit('map_get', m2('b'))
remove(m2, 'a');
emit('map_after', keys(m2))
m3 = containers.Map('KeyType', 'double', 'ValueType', 'any');
m3(3) = 'x'; m3(1) = 'y';
emit('map_numkeys', keys(m3))
emit('map_vsub', values(m, {'two', 'one'}))
