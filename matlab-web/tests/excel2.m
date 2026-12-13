% Excel writing: text that looks numeric, Inf, WriteMode append (2.3.0 review)
writecell({'007','inf','NaN','1e3'; 1, NaN, true, -2.5}, 'd.xlsx');
C = readcell('d.xlsx'); disp(C)
assert(strcmp(C{1,1}, '007') && strcmp(C{1,2}, 'inf') && strcmp(C{1,3}, 'NaN') && strcmp(C{1,4}, '1e3') && C{2,4} == -2.5)
writematrix([1 NaN; Inf 4], 'm.xlsx'); M = readmatrix('m.xlsx'); disp(M)
writematrix([1 2; 3 4], 'b.xlsx', 'Sheet', 'A'); writematrix([5 6], 'b.xlsx', 'Sheet', 'A', 'WriteMode', 'append');
assert(isequal(readmatrix('b.xlsx', 'Sheet', 'A'), [1 2; 3 4; 5 6]))
T = table({'a';'b'}, ["x";"y"], [1;2], 'VariableNames', {'c','s','v'}); writetable(T, 't.xlsx'); writetable(T, 't.xlsx', 'WriteMode', 'append');
U = readtable('t.xlsx'); assert(height(U) == 4 && isequal(U.v, [1;2;1;2]) && strcmp(U.s{3}, 'x'))
T2 = table({'007';'008'}, 'VariableNames', {'id'}); writetable(T2, 'ids.xlsx'); disp(readcell('ids.xlsx'))
disp('XW OK')
