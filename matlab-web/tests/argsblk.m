% arguments blocks
assert(f1(2) == 4 + 10)
assert(f1(2, 1) == 5)
assert(isequal(f1([1 2]', 0), [1 4]))      % column converted to a row (1,:)
try, f1(-1); error('no'); catch e, assert(contains(e.message, 'Invalid argument at position 1')), end
try, f1({1}); error('no'); catch e, assert(contains(e.message, 'position 1')), end
r = f2(3); assert(r == 3 * 1e-6 + 100)
r = f2(3, 'Tol', 1, 'MaxIt', 5); assert(r == 3 + 5)
r = f2(3, 'maxit', 7); assert(r == 3e-6 + 7)
try, f2(3, 'Bad', 1); error('no'); catch e, assert(contains(e.message, 'Bad')), end
try, f2(3, 'MaxIt', 2.5); error('no'); catch e, assert(contains(e.message, 'MaxIt')), end
s = f3("abc"); assert(ischar(s) && strcmp(s, 'abcX'))
n = f4(); assert(n == 0)
disp('ARGS OK')

function y = f1(x, b)
arguments
    x (1,:) double {mustBePositive}
    b (1,1) double = 10
end
y = x.^2 + b;
end

function r = f2(x, opts)
arguments
    x double
    opts.Tol (1,1) double {mustBePositive} = 1e-6
    opts.MaxIt (1,1) double {mustBeInteger} = 100
end
r = x * opts.Tol + opts.MaxIt;
end

function s = f3(t)
arguments
    t char
end
s = [t 'X'];
end

function n = f4(varargin)
n = nargin;
end
