import sys; sys.path.insert(0, '/home/claude/matlab-web/tests'); import runm
D = '/home/claude/matlab-web/tests/'
pt = """classdef Pt
    properties
        x = 0
        y = 0
    end
    methods
        function o = Pt(x, y)
            if nargin > 0, o.x = x; o.y = y; end
        end
        function n = norms(objs)
            n = zeros(1, numel(objs));
            for k = 1:numel(objs), n(k) = objs(k).x^2 + objs(k).y^2; end
            n = sqrt(n);
        end
    end
end
"""
out, _ = runm.run_project({'Pt.m': pt, 'Mau.m': open(D + 'enum/Mau.m').read()}, open(D + 'objarr.m').read())
print(out[-800:])
assert 'OBJARR OK' in out
