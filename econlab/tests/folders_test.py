import sys; import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import runm
files = {
 'compecon/qnwnorm1.m': "function [x, w] = qnwnorm1(n)\n% Gauss-Hermite style nodes (toy)\nx = linspace(-2, 2, n)'; w = ones(n, 1) / n;\nw = helper(w);\nend\nfunction w = helper(w)\nw = w / sum(w);\nend\n",
 'compecon/utils/sq.m': "function y = sq(x)\ny = x.^2;\nend\n",
 'other/sq.m': "function y = sq(x)\ny = -1;\nend\n",
 'data/series.csv': "1,2\n3,4\n",
 'setup_script.m': "flag_from_script = 42;\n",
}
main = r"""
try, qnwnorm1(3); catch e, disp(e.message); end
addpath(genpath('compecon'));
[x, w] = qnwnorm1(3); assert(numel(x) == 3 && abs(sum(w) - 1) < 1e-12);
assert(sq(3) == 9);
addpath('other'); assert(sq(3) == -1); rmpath('other'); assert(sq(3) == 9);
M = readmatrix('data/series.csv'); assert(isequal(M, [1 2; 3 4]));
assert(exist('compecon', 'dir') == 7); assert(isfolder('compecon/utils'));
p = genpath('compecon'); assert(contains(p, 'compecon/utils'));
which sq
setup_script; assert(flag_from_script == 42);
s = struct('a', {1, 2, 3}, 'b', 0); c = struct2cell(s); assert(isequal(size(c), [2 1 3]));
addpath('nope');
disp('FOLDERS OK')
"""
out, figs = runm.run_project(files, main)
print(out)
