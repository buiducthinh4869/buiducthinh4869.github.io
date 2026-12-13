% Ngau nhien: chi so kich thuoc, lop va tinh chat
%% rand
rng(42);
a = rand(3, 4);
rng(42);
b = rand(3, 4);
emit('same_seed', isequal(a, b))
emit('size', size(a))
emit('class', class(a))
emit('range', all(a(:) > 0 & a(:) < 1))
c = rand(3, 4);
emit('differ', isequal(a, c))
emit('scalar', size(rand))
emit('sq', size(rand(3)))
emit('nd', size(rand(2, 3, 4)))
emit('empty', size(rand(0, 3)))
emit('single', class(rand(2, 'single')))
emit('vecsize', size(rand([2 5])))
%% randn
rng(1);
x1 = randn(1000, 1);
rng(1);
x2 = randn(1000, 1);
emit('randn_same', isequal(x1, x2))
emit('randn_size', size(x1))
emit('randn_mean', abs(mean(x1)) < 0.2)
emit('randn_std', abs(std(x1) - 1) < 0.2)
emit('randn_cls', class(randn(2)))
emit('randn_neg', any(x1 < 0))
%% randi
rng(7);
r = randi(6, 1, 500);
emit('randi_size', size(r))
emit('randi_cls', class(r))
emit('randi_rng', [min(r) >= 1, max(r) <= 6])
emit('randi_int', all(r == round(r)))
emit('randi_all', numel(unique(r)))
r2 = randi([5 7], 3);
emit('randi2_size', size(r2))
emit('randi2_rng', all(r2(:) >= 5 & r2(:) <= 7))
emit('randi_cls_int', class(randi(10, 1, 3, 'int8')))
%% randperm
rng(3);
p = randperm(8);
emit('perm_sorted', sort(p))
emit('perm_size', size(p))
p2 = randperm(10, 4);
emit('perm_k_size', size(p2))
emit('perm_k_unique', numel(unique(p2)))
emit('perm_k_range', all(p2 >= 1 & p2 <= 10))
%% state
rng(5);
s = rng;
u1 = rand(1, 3);
rng(s);
u2 = rand(1, 3);
emit('state_restore', isequal(u1, u2))
rng('default');
d1 = rand;
rng('default');
d2 = rand;
emit('default_same', d1 == d2)
emit('rng_struct', isstruct(s))
