function r = cf_opt(a, b)
% helper: default value via nargin and exist
if nargin < 2
  b = 10;
end
if ~exist('a', 'var') || isempty(a)
  a = 1;
end
r = a + b;
end
