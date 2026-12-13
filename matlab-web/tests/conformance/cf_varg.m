function varargout = cf_varg(varargin)
% helper: returns its inputs reversed, and nargin/nargout
for k = 1:nargout
  if k <= nargin
    varargout{k} = varargin{nargin - k + 1};
  else
    varargout{k} = k * 100;
  end
end
end
