function emit(tag, x)
%EMIT  In mot gia tri ra dang chuan de so may (Octave va MATLAB Web).
%   emit(tag, x) in mot dong:  @@ tag | class | size | v1 v2 ...
%   - so: %.17g theo thu tu cot x(:); so phuc in re,im; NaN/Inf/-Inf; -0 in 0
%   - logical: 0/1; char: noi dung x(:)' (xuong dong in \n)
%   - cell: dong tieu de roi tung phan tu voi tag con tag{k}
%   - struct: dong tieu de (danh sach truong) roi tung truong tag.f
%     (mang struct: tag(k).f)
sz = size(x);
szs = sprintf('%dx', sz);
szs = szs(1:end-1);
if iscell(x)
  fprintf('@@ %s | cell | %s |\n', tag, szs);
  for k = 1:numel(x)
    emit(sprintf('%s{%d}', tag, k), x{k});
  end
elseif isstruct(x)
  f = fieldnames(x);
  fprintf('@@ %s | struct | %s | %s\n', tag, szs, strjoin(f', ','));
  for k = 1:numel(x)
    for j = 1:numel(f)
      if numel(x) == 1
        t = sprintf('%s.%s', tag, f{j});
      else
        t = sprintf('%s(%d).%s', tag, k, f{j});
      end
      emit(t, x(k).(f{j}));
    end
  end
elseif ischar(x)
  s = x(:)';
  s = strrep(s, char(10), '\n');
  fprintf('@@ %s | char | %s | %s\n', tag, szs, s);
elseif isnumeric(x) || islogical(x)
  cls = class(x);
  if issparse(x)
    x = full(x);
  end
  v = x(:);
  cplx = ~isreal(v);
  parts = cell(1, numel(v));
  for k = 1:numel(v)
    if cplx
      parts{k} = [emit_num(real(v(k))) ',' emit_num(imag(v(k)))];
    else
      parts{k} = emit_num(v(k));
    end
  end
  fprintf('@@ %s | %s | %s | %s\n', tag, cls, szs, strjoin(parts, ' '));
elseif isa(x, 'function_handle')
  fprintf('@@ %s | function_handle | %s |\n', tag, szs);
else
  fprintf('@@ %s | %s | %s | ?\n', tag, class(x), szs);
end
end

function s = emit_num(v)
v = double(v);
if isnan(v)
  s = 'NaN';
elseif isinf(v)
  if v > 0
    s = 'Inf';
  else
    s = '-Inf';
  end
elseif v == 0
  s = '0';
else
  s = sprintf('%.17g', v);
end
end
