import sys; sys.path.insert(0, '/home/claude/matlab-web/tests'); import runm
files = {
'Acct.m': r"""classdef Acct < handle
  properties
    Balance (1,1) double = 0
    Owner = 'Ha'
    Log = {}
  end
  properties (Dependent)
    Twice
  end
  properties (Constant)
    RATE = 0.05
  end
  methods
    function obj = Acct(b)
      if nargin > 0, obj.Balance = b; end
    end
    function deposit(obj, x)
      obj.Balance = obj.Balance + x;
      obj.Log{end+1} = x;
    end
    function v = get.Twice(obj)
      v = 2*obj.Balance;
    end
    function set.Balance(obj, v)
      if v < 0, error('Acct:neg', 'Balance cannot be negative'); end
      obj.Balance = v;
    end
  end
  methods (Static)
    function r = rate()
      r = Acct.RATE;
    end
  end
end
""",
'Pt.m': r"""classdef Pt
  properties
    x = 0
    y = 0
  end
  methods
    function p = Pt(x, y)
      if nargin == 2, p.x = x; p.y = y; end
    end
    function p = plus(a, b)
      p = Pt(a.x + b.x, a.y + b.y);
    end
    function d = norm(p)
      d = sqrt(p.x^2 + p.y^2);
    end
    function p = scale(p, k)
      p.x = k*p.x; p.y = k*p.y;
    end
    function disp(p)
      fprintf('Pt(%g, %g)\n', p.x, p.y);
    end
  end
end
""",
'Shape.m': r"""classdef Shape
  properties
    name = 'shape'
  end
  methods
    function s = Shape(n)
      if nargin > 0, s.name = n; end
    end
    function a = area(s)
      a = 0;
    end
    function d = describe(s)
      d = sprintf('%s with area %.2f', s.name, s.area());
    end
  end
end
""",
'Circle.m': r"""classdef Circle < Shape
  properties
    r = 1
  end
  methods
    function c = Circle(r)
      c = c@Shape('circle');
      c.r = r;
    end
    function a = area(c)
      a = pi*c.r^2;
    end
    function d = describe(c)
      d = ['Round: ' describe@Shape(c)];
    end
  end
end
""",
}
main = r"""
a = Acct(100);
a.deposit(50); deposit(a, 25);
b = a; b.deposit(1);
assert(a.Balance == 176 && a.Twice == 352 && numel(a.Log) == 3)
assert(Acct.rate() == 0.05 && abs(Acct.RATE - 0.05) < 1e-15 && a.RATE == 0.05)
try, a.Balance = -1; error('should fail'); catch e, assert(strcmp(e.identifier, 'Acct:neg')); end
assert(isa(a, 'handle') && isa(a, 'Acct') && strcmp(class(a), 'Acct') && isobject(a) && ~isstruct(a))
p = Pt(1, 2); q = p; q.x = 10;
assert(p.x == 1 && q.x == 10)
r = p + q; assert(r.x == 11 && r.y == 4)
assert(abs(norm(Pt(3,4)) - 5) < 1e-12 && Pt(3,4).norm() == 5)
s = p.scale(2); assert(s.x == 2 && p.x == 1)
p
c = Circle(2);
assert(abs(c.area - 4*pi) < 1e-12 && isa(c, 'Shape') && strcmp(c.name, 'circle'))
disp(c.describe())
assert(isprop(c, 'r') && ismethod(c, 'area'))
m = methods(c); assert(any(strcmp(m, 'describe')))
objs = {Circle(1), Shape('sq')}; tot = 0;
for k = 1:2, tot = tot + objs{k}.area(); end
assert(abs(tot - pi) < 1e-12)
a2 = Acct; assert(a2.Balance == 0 && a2 ~= a && a == b)
x = Acct(5)
assert(isequal(Pt(1,2), Pt(1,2)) && ~isequal(Pt(1,2), Pt(2,2)))
fieldnames(a)'
disp('OOP OK')
"""
out, _ = runm.run_project(files, main)
assert "OOP OK" in out, out[-2000:]
print("OOP OK")
