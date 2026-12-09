% table type
Name = {'An'; 'Binh'; 'Chi'; 'Dung'}; Age = [38; 43; 38; 40]; Wage = [5.2; 7.1; 6.3; NaN];
T = table(Name, Age, Wage)
assert(isequal(size(T), [4 3]) && height(T) == 4 && width(T) == 3 && istable(T))
assert(isequal(T.Properties.VariableNames, {'Name', 'Age', 'Wage'}))
assert(T.Age(2) == 43 && strcmp(T.Name{3}, 'Chi'))
S = T(T.Age > 38, :); assert(height(S) == 2)
assert(isequal(T{2, 'Age'}, 43)); A = T{:, {'Age', 'Wage'}}; assert(isequal(size(A), [4 2]))
T.LogWage = log(T.Wage); assert(width(T) == 4)
T.Age(1) = 39; assert(T.Age(1) == 39)
T.Properties.VariableNames{2} = 'Tuoi'; assert(any(strcmp(T.Properties.VariableNames, 'Tuoi')))
T(4, :) = []; assert(height(T) == 3)
T.LogWage = []; assert(width(T) == 3)
U = sortrows(T, 'Wage', 'descend'); assert(strcmp(U.Name{1}, 'Binh'))
W = [T; T]; assert(height(W) == 6)
G = groupsummary(table([1;1;2;2;2], [10;20;30;40;50], 'VariableNames', {'g', 'x'}), 'g', 'mean', 'x')
assert(isequal(G.mean_x, [15; 40]) && isequal(G.GroupCount, [2; 3]))
B = array2table(magic(3), 'VariableNames', {'a', 'b', 'c'}); assert(B.c(1) == 6)
M = table2array(B); assert(isequal(M, magic(3)))
% readtable / writetable round trip
writetable(T, 'nguoi.csv');
R = readtable('nguoi.csv'); assert(isequal(R.Properties.VariableNames, T.Properties.VariableNames)); assert(abs(R.Wage(3) - 6.3) < 1e-12)
% joins
L = table({'a';'b';'c'}, [1;2;3], 'VariableNames', {'k', 'v'}); Rr = table({'b';'c';'d'}, [20;30;40], 'VariableNames', {'k', 'w'});
J = innerjoin(L, Rr); assert(height(J) == 2 && J.w(1) == 20)
O = outerjoin(L, Rr, 'Type', 'left'); assert(height(O) == 3 && isnan(O.w(1)))
% fitlm with formula and categorical dummies
rng(2); n = 300; x1 = randn(n,1); x2 = randn(n,1); g = repmat({'A';'B';'C'}, n/3, 1);
gB = strcmp(g, 'B'); gC = strcmp(g, 'C');
y = 1 + 2*x1 - x2 + 0.5*x1.*x2 + 3*gB - 1*gC + 0.1*randn(n,1);
D = table(y, x1, x2, g);
mdl = fitlm(D, 'y ~ x1*x2 + g')
b = mdl.Coefficients.Estimate;
X = [ones(n,1) x1 x2 gB gC x1.*x2]; bb = X \ y;
assert(max(abs(sort(b) - sort(bb))) < 1e-10)
p = predict(mdl, D(1:3, :)); assert(max(abs(p - X(1:3,:)*bb)) < 1e-10)
s = summary(T);
% review cases
T9 = table([3;1], {'b';'a'}, 'VariableNames', {'x','g'});
T9(end+1,:) = {7, 'z'}; assert(height(T9) == 3 && T9.x(3) == 7 && strcmp(T9.g{3}, 'z'))
T9(1,:) = {9, 'q'}; assert(T9.x(1) == 9)
N = table([1;2], [3;4]); N(3,:) = [7 8]; assert(isequal(N{3,:}, [7 8]))
S = table([NaN;5;1;2], 'VariableNames', {'y'}); D = sortrows(S, 'y', 'descend'); assert(isnan(D.y(1)) && isequal(D.y(2:4), [5;2;1]))
rng(3); n = 200; x1 = randn(n,1); x2 = randn(n,1); x3 = randn(n,1); y = x1 + x2.*x3 + randn(n,1)*0.1; g = repmat({'A';'B'}, n/2, 1);
R = table(y, x1, x2, x3, g);
m = fitlm(R, 'y ~ (x1+x2+x3)^2'); assert(height(m.Coefficients) == 7)
assert(isequal(size(m.Coefficients), [7 4]))
m2 = fitlm(R, 'y ~ x1 + g'); p = predict(m2, table(0, 0, 0, 0, {'C'}, 'VariableNames', {'y','x1','x2','x3','g'})); assert(isnan(p))
L = table({'a';'b'}, [1;2], 'VariableNames', {'k','v'}); Rr = table({'b';'c'}, [20;30], 'VariableNames', {'k','w'});
O = outerjoin(L, Rr); assert(any(strcmp(O.Properties.VariableNames, 'k_left')) && height(O) == 3)
M = outerjoin(L, Rr, 'MergeKeys', true); assert(any(strcmp(M.Properties.VariableNames, 'k')))
disp('TABLES OK')
