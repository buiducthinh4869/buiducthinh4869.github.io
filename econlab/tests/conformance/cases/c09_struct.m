% Struct va cell
%% basic
s.a = 1;
s.b = 'text';
s.c = [1 2 3];
emit('s', s)
emit('fieldnames', fieldnames(s))
emit('isfield', isfield(s, 'b'))
emit('isfield_cell', isfield(s, {'a', 'z', 'c'}))
emit('isstruct', isstruct(s))
t = rmfield(s, 'b');
emit('rmfield', fieldnames(t))
u = setfield(s, 'd', 4);
emit('setfield', u.d)
emit('getfield', getfield(s, 'c'))
emit('dyn', s.('a'))
fn = 'c';
s.(fn)(2) = 20;
emit('dyn_idx', s.c)
o = orderfields(struct('z', 1, 'a', 2, 'm', 3));
emit('orderfields', fieldnames(o))
emit('struct_empty', size(struct([])))
emit('struct_nf', fieldnames(struct()))
n.inner.x = 5;
n.inner.y = 'q';
emit('nested', n)
n.inner.x = n.inner.x + 1;
emit('nested_upd', n.inner.x)
emit('numfields', numel(fieldnames(s)))
%% arrays
sa = struct('f', {1, 2, 3}, 'g', 'same');
emit('sa_size', size(sa))
emit('sa_f', [sa.f])
emit('sa_g', {sa.g})
emit('sa_2', sa(2))
sa(5).f = 9;
emit('sa_grow', size(sa))
emit('sa_empty_f', isempty(sa(4).f))
emit('sa_vals', [sa.f])
r(3).x = 1;
emit('r_size', size(r))
q = struct('v', {});
emit('q_size', size(q))
q(1).v = 7;
emit('q_one', q.v)
st = struct('m', {{1, 2}});
emit('st_cellfield', st.m)
emit('arrayfun_s', arrayfun(@(z) z.f * 2, sa(1:3)))
sa(2) = [];
emit('sa_del', [sa.f])
w = [struct('k', 1), struct('k', 2)];
emit('cat_struct', [w.k])
emit('s2c', struct2cell(struct('a', 1, 'b', 'x')))
emit('c2s', cell2struct({1; 'x'}, {'a'; 'b'}, 1))
%% deal
[p1, p2] = deal(7);
emit('deal1', [p1 p2])
[p1, p2] = deal(1, 'two');
emit('deal2a', p1)
emit('deal2b', p2)
ds = struct('h', {0, 0});
[ds.h] = deal(5, 6);
emit('deal_s', [ds.h])
cc = cell(1, 2);
[cc{:}] = deal('x');
emit('deal_c', cc)
%% cell
c = {1, 'a'; [1 2], {3}};
emit('cell', c)
emit('cell_size', size(c))
emit('cell_paren', c(1, :))
emit('cell_brace', c{2, 1})
emit('cell_cls', class(c(1)))
d = {};
d{3} = 'z';
emit('cell_grow', d)
e = {1, 2, 3};
e(2) = [];
emit('cell_del', e)
emit('cell_cat', [{1}, {2, 3}])
emit('cell_cat2', {[{1}, {2}]})
emit('cell_iscellstr', iscellstr({'a', 'b'}))
emit('cell_iscellstr2', iscellstr({'a', 1}))
emit('cell2mat', cell2mat({[1 2], [3]; [4 5], [6]}))
emit('cell_csl', [e{:}])
emit('cell_empty', cell(2, 1))
x = {1, 2};
[a1, a2] = x{:};
emit('cell_multi', [a1 a2])
emit('cell_numel', numel({1, {2, 3}}))
f = {};
f(end + 1) = {'n'};
emit('cell_endp', f)
