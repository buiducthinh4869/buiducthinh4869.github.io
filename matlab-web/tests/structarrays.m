% Struct-array tests (must print STRUCT ARRAYS OK)
s = struct('a', {1, 2, 3});
assert(isequal(size(s), [1 3])); assert(numel(s) == 3); assert(s(2).a == 2); assert(isstruct(s));
assert(isequal([s.a], [1 2 3])); c = {s.a}; assert(iscell(c) && numel(c) == 3);
s(4).a = 10; assert(numel(s) == 4); assert(s(4).a == 10);
s(2).b = 'x'; assert(isempty(s(1).b)); assert(isequal(s(2).b, 'x')); assert(isequal(fieldnames(s), {'a'; 'b'}));
s(2) = []; assert(numel(s) == 3); assert(isequal([s.a], [1 3 10]));
t = s(2); assert(isstruct(t) && t.a == 3);
p = struct(); p(1).beta = 0.96; p(2).beta = 0.99; assert(isequal([p.beta], [0.96 0.99]));
for i = 1:3, q(i).val = i^2; q(i).name = sprintf('m%d', i); end
assert(isequal([q.val], [1 4 9])); assert(isequal(q(3).name, 'm3'));
r = []; r(1).x = 5; assert(r.x == 5);
z = struct('k', {}); assert(isempty(z)); assert(isequal(size(z), [0 0])); z(end+1).k = 7; assert(numel(z) == 1 && z.k == 7);
e = struct([]); e(3).w = 1; assert(numel(e) == 3);
u = [struct('a', 1), struct('a', 2)]; assert(numel(u) == 2 && u(2).a == 2);
v = repmat(struct('a', 0), 1, 4); assert(numel(v) == 4); v(3).a = 9; assert(v(1).a == 0 && v(3).a == 9);
w = arrayfun(@(e) e.a * 2, v); assert(isequal(w, [0 0 18 0]));
tot = 0; for el = u, tot = tot + el.a; end, assert(tot == 3);
res = struct('irf', {}); for k = 1:2, res(k).irf = k * ones(1, 3); end, assert(isequal(res(2).irf, [2 2 2]));
m = struct('n', {'a', 'b'}, 'v', 5); assert(m(2).v == 5 && isequal(m(2).n, 'b'));
caught = 0; try, x = m.v; catch err, caught = 1; end, assert(caught == 1);
caught = 0; try, m(3) = struct('other', 1); catch err, caught = 1; end, assert(caught == 1);
nested.list(2).val = 4; assert(numel(nested.list) == 2 && nested.list(2).val == 4);
g = s; g(1).a = -1; assert(s(1).a == 1);
h = rmfield(m, 'v'); assert(isequal(fieldnames(h), {'n'}));
cc = struct2cell(u); assert(isequal(size(cc), [1 1 2]));
assert(isfield(m, 'n')); assert(isequal(u(end).a, 2));
mm = [u, struct('a', 3)]; assert(numel(mm) == 3);
L = {m.n}; assert(isequal(L, {'a', 'b'}));
assert(isequal(max([s.a]), 10));
disp('STRUCT ARRAYS OK')
