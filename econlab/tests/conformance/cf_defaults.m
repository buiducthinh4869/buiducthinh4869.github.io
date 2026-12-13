function [s, n] = cf_defaults(a, b, c)
%CF_DEFAULTS gia tri mac dinh theo nargin; n = nargout
if nargin < 2
  b = 10;
end
if nargin < 3 || isempty(c)
  c = 100;
end
s = a + b + c;
n = nargout;
end
