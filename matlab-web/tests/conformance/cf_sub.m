function y = cf_sub(x)
%CF_SUB goi subfunction
y = helper_sq(x) + helper_one();
end

function z = helper_sq(x)
z = x .^ 2;
end

function o = helper_one()
o = 1;
end
