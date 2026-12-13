% Ham, doi so, loi
%% varargs
[a, b, c] = cf_varg(1, 2);
emit('varg_a', a)
emit('varg_b', b)
emit('varg_c', c)
emit('opt1', cf_opt(5))
emit('opt0', cf_opt([]))
emit('opt2', cf_opt(1, 2))
f = @(varargin) numel(varargin);
emit('anon_varg', f(1, 2, 3))
g = @(x, y) x * y;
emit('anon_nargin', nargin(g))
h = @() 42;
emit('anon_noarg', h())
k = @plus;
emit('fh_named', k(2, 3))
emit('func2str', func2str(@(x) x.^2 + 1))
emit('str2func', feval(str2func('@(x) 2*x'), 4))
emit('feval_name', feval('max', [1 9 3]))
emit('isa_fh', isa(@sin, 'function_handle'))
m = 3; q = @(x) x + m; m = 10;
emit('capture', q(1))
%% errors
try
  error('my:id', 'Value %d too big', 7);
catch err
  emit('err_id', err.identifier)
  emit('err_msg', err.message)
end
try
  x = [1 2 3]; y = x(5);
catch err
  emit('err_idx_id', err.identifier)
end
try
  undefined_function_xyz(1);
catch err
  emit('err_undef_id', err.identifier)
end
try
  [1 2] * [3 4];
catch err
  emit('err_dim_id', err.identifier)
end
try
  error('simple message');
catch err
  emit('err_noid', err.identifier)
  emit('err_simple', err.message)
end
try
  assert(false, 'a:b', 'failed %s', 'here');
catch err
  emit('assert_id', err.identifier)
  emit('assert_msg', err.message)
end
ME = MException('x:y', 'msg %d', 3);
emit('mex_msg', ME.message)
emit('lasterr_like', ischar(ME.identifier))
%% control
s = 0;
for v = [1 2; 3 4]
  s = s + v(1) * 10 + v(2);
end
emit('for_cols', s)
c = 0;
for e = {1, 'a', [1 2]}
  c = c + numel(e);
end
emit('for_cell', c)
n = 0;
while true
  n = n + 1;
  if n >= 5, break; end
end
emit('while_break', n)
t = 0;
for i = 1:10
  if mod(i, 2), continue; end
  t = t + i;
end
emit('continue', t)
switch 'abc'
  case {'x', 'abc'}
    sw = 1;
  otherwise
    sw = 2;
end
emit('switch_cell', sw)
switch 3
  case 1
    sw2 = 'one';
  case {2, 3}
    sw2 = 'two-three';
end
emit('switch_num', sw2)
emit('short_or', isempty([]) || error('not evaluated'))
r = 1:5;
r(r > 2 & r < 5) = 0;
emit('logic_mask', r)
emit('isequal_m', isequal([1 2], [1 2], [1 2]))
emit('isequal_c', isequal({1, 'a'}, {1, 'a'}))
emit('isequal_s', isequal(struct('a', 1), struct('a', 1)))
emit('isequal_nan', isequal(NaN, NaN))
emit('isequal_type', isequal(1, true))
emit('isequal_size', isequal([1 2], [1; 2]))
