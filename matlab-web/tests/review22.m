% fixes from the 2.2.0 independent review
assert(isequal((-2)^Inf, Inf) && (-2)^(-Inf) == 0 && isnan(0^NaN) && isnan((-8)^NaN))
a = [1 2 3];
try, a(Inf), error('x'), catch e, assert(contains(e.message, 'ndex') || contains(e.message, 'positive')), end
try, a(NaN), error('x'), catch e, assert(~strcmp(e.message, 'x')), end
try, a(NaN) = 1; error('x'), catch e, assert(~strcmp(e.message, 'x')), end
assert(strcmp(class([single(1) int8(2)]), 'int8') && strcmp(class([single(1); int8(2)]), 'int8') && ischar([single(65) 'a']))
assert(rem(5,0) ~= rem(5,0) && mod(5,Inf) == 5 && rem(5,Inf) == 5 && mod(0,Inf) == 0 && mod(-1,Inf) == Inf)
v = [5 5 0 -1]; w = [Inf Inf Inf Inf]; assert(isequal(mod(v,w), [5 5 0 Inf]))
assert(mod(1,0.1) == mod([1 1],[0.1 0.1])(1))
assert(round(0.49999999999999994) == 0 && round(-2.5) == -3 && round(2.5) == 3)
disp('REVIEW FIXES OK')
