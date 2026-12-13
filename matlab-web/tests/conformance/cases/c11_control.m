% Dieu khien luong
%% forloops
acc = [];
for col = [1 2; 3 4]
  acc = [acc, col]; %#ok<AGROW>
end
emit('for_cols', acc)
acc = 0;
for k = []
  acc = acc + 1;
end
emit('for_empty', acc)
cnt = 0;
for k = zeros(0, 3)
  cnt = cnt + 1;
end
emit('for_e03', cnt)
acc = {};
for c = {1, 'a'}
  acc{end + 1} = class(c); %#ok<SAGROW>
end
emit('for_cell', acc)
acc = 0;
for k = 1:10
  if mod(k, 2) == 0
    continue;
  end
  if k > 7
    break;
  end
  acc = acc + k;
end
emit('for_brk', acc)
emit('for_var_after', k)
for k = 1:3
  k = 10; %#ok<FXSET>
end
emit('for_reassign', k)
acc = 0;
for k = 3:-1:1
  acc = acc * 10 + k;
end
emit('for_down', acc)
for k = 1:0
end
emit('for_noiter_var', size(k))
acc = [];
for k = [1; 2; 3]
  acc = [acc, size(k, 1)]; %#ok<AGROW>
end
emit('for_colvec', acc)
%% while
n = 0;
while true
  n = n + 1;
  if n >= 5, break; end
end
emit('while_brk', n)
i = 0; s = 0;
while i < 10
  i = i + 1;
  if mod(i, 3), continue; end
  s = s + i;
end
emit('while_cont', s)
k = 0;
while k < 3
  k = k + 1;
end
emit('while_plain', k)
%% switch
out = {};
vals = {'apple', 'kiwi', 'fig', 'x'};
for j = 1:numel(vals)
  switch vals{j}
    case 'apple'
      out{end + 1} = 'A'; %#ok<SAGROW>
    case {'kiwi', 'fig'}
      out{end + 1} = 'KF'; %#ok<SAGROW>
    otherwise
      out{end + 1} = '?'; %#ok<SAGROW>
  end
end
emit('switch_str', out)
r = [];
for v = [1 2 3 4]
  switch v
    case 1
      r(end + 1) = 10; %#ok<SAGROW>
    case {2, 3}
      r(end + 1) = 20; %#ok<SAGROW>
    otherwise
      r(end + 1) = 0; %#ok<SAGROW>
  end
end
emit('switch_num', r)
switch 'ABC'
  case 'abc'
    q = 1;
  otherwise
    q = 2;
end
emit('switch_case', q)
%% trycatch
try
  cf_thrower(1);
  id = 'none';
catch err
  id = err.identifier;
end
emit('try_id1', id)
try
  cf_thrower(2);
catch err
  id = err.identifier;
end
emit('try_id2', id)
try
  error('cf:fmt', 'x=%d', 5);
catch err
  emit('try_id3', err.identifier)
end
try
  error('no identifier here');
catch err
  emit('try_noid', err.identifier)
end
caught = 0;
try
  cf_thrower(3);
catch
  caught = 1;
end
emit('try_builtin', caught)
%% mexc
try
  ME = MException('cf:me', 'msg %s', 'abc');
  throw(ME);
catch err
  emit('try_mexc', err.identifier)
end
%% rethrow
try
  try
    error('cf:inner', 'inner');
  catch e1
    rethrow(e1);
  end
catch e2
  emit('try_rethrow', e2.identifier)
end
lasterr_ok = 0;
try
  undefined_function_xyz(1);
catch
  lasterr_ok = 1;
end
emit('try_undef', lasterr_ok)
%% functions
emit('sub', cf_sub(3))
[tot, h] = cf_nested(4);
emit('nested', tot)
emit('nested_h', class(h))
emit('recur', cf_recur(5))
emit('early', cf_early([1 2 5 7]))
emit('early_none', cf_early([1 2]))
[a, b, c] = cf_nargs(7, 8);
emit('narg_a', a)
emit('narg_b', b)
emit('narg_c', c)
emit('narg_1', cf_nargs())
[s1, n1] = cf_defaults(1);
emit('def1', [s1 n1])
emit('def2', cf_defaults(1, 2))
emit('def3', cf_defaults(1, 2, []))
emit('def4', cf_defaults(1, 2, 3))
%% narginfn
emit('nargin_fn', nargin('cf_defaults'))
emit('nargout_fn', nargout('cf_defaults'))
%% persist
clear cf_counter
cf_counter(); cf_counter();
emit('persist', cf_counter())
%% anon
k = 3;
f = @(x) x * k;
k = 100;
emit('anon_cap', f(2))
g = @(x, y) x + y;
emit('anon_2', g(1, 2))
h = @() 42;
emit('anon_0', h())
comp = @(x) f(x) + 1;
emit('anon_comp', comp(2))
emit('anon_feval', feval(@plus, 2, 3))
emit('anon_fh_str', feval('cf_sub', 2))
emit('anon_handle_named', feval(@cf_recur, 4))
fs = {@sin, @cos};
emit('anon_cell', fs{2}(0))
emit('anon_vec', arrayfun(@(t) f(t), [1 2]))
m = @(v) max(v);
emit('anon_builtin', m([3 9 2]))
emit('func2str_named', func2str(@sin))
emit('str2func', feval(str2func('@(x) x + 1'), 1))
emit('isa_fh', isa(f, 'function_handle'))
