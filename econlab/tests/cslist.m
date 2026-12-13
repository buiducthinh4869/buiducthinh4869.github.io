s = struct('f', {1, 2, 3});
[s.f] = deal(0);
disp([s.f])
[s.g] = deal('a','b','c');
disp({s.g})
c = cell(1,3);
[c{:}] = deal(7);
disp(c)
[c{1:2}] = deal(1, 2);
disp(c)
v = {10, 20, 30};
[s.f] = v{:};
disp([s.f])
assert(isequal([s.f], [10 20 30]) && isequal({s.g}, {'a','b','c'}))
q = struct('v', {1, 2});
[q.v] = deal(5, 6); assert(isequal([q.v], [5 6]))
[q.w] = deal('x'); assert(isequal({q.w}, {'x', 'x'}))
d = {};
[d{1:3}] = deal(0); assert(numel(d) == 3)
disp('CSLIST OK')
