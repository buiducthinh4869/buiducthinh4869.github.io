function r = cf_recur(n)
%CF_RECUR de quy
if n <= 1
  r = 1;
else
  r = n * cf_recur(n - 1);
end
end
