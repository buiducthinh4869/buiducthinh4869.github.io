function [total, h] = cf_nested(n)
%CF_NESTED ham long nhau dung chung bien voi ham cha
total = 0;
for k = 1:n
  add(k);
end
h = @add;
  function add(v)
    total = total + v;
  end
end
