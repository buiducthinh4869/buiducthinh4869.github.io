function c = cf_counter()
%CF_COUNTER bien persistent
persistent n
if isempty(n)
  n = 0;
end
n = n + 1;
c = n;
end
