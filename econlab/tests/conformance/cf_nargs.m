function varargout = cf_nargs(varargin)
%CF_NARGS ham phu cho ca thu: tra ve nargin, nargout va cac doi so
varargout{1} = nargin;
for k = 2:nargout
  if k - 1 <= numel(varargin)
    varargout{k} = varargin{k - 1};
  else
    varargout{k} = -k;
  end
end
end
