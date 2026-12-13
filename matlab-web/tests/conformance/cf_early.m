function r = cf_early(x)
%CF_EARLY return som
r = -1;
for k = 1:numel(x)
  if x(k) > 2
    r = k;
    return;
  end
end
end
