% nested functions
[t, c] = outer(5); assert(t == 15 && c == 5)
f = counter_maker(); f(); f(); v = f(); assert(v == 3)
y = solve_shared(2); assert(abs(y - sqrt(2)) < 1e-10)
disp('NESTED OK')

function [total, count] = outer(n)
total = 0; count = 0;
for k = 1:n
    addit(k);
end
    function addit(x)
        total = total + x;     % shared with outer
        count = count + 1;
        tmp = x * 2;           % local to addit
    end
assert(~exist('tmp', 'var'))
end

function f = counter_maker()
n = 0;
f = @inc;
    function r = inc()
        n = n + 1;
        r = n;
    end
end

function y = solve_shared(a)
y = fzero(@resid, [0 2]);
    function r = resid(x)
        r = x^2 - a;           % a comes from the parent
    end
end
