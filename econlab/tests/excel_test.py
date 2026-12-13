"""Excel and Stata files: round trips through writetable/readtable, xlsread, sheets and ranges."""
import sys, io; sys.path.insert(0, '/home/claude/matlab-web/tests'); import runm
import openpyxl
wb = openpyxl.Workbook(); ws = wb.active; ws.title = 'Data'
ws.append(['year', 'gdp', 'country']); ws.append([2020, 1.5, 'VN']); ws.append([2021, 2.25, 'TH']); ws.append([2022, None, 'VN'])
ws2 = wb.create_sheet('Params'); ws2['B2'] = 0.99; ws2['C2'] = 0.36; ws2['B3'] = 'beta'
b = io.BytesIO(); wb.save(b)
R = runm.runtime(); R._FS['in.xlsx'] = b.getvalue()
out, _ = runm.run(r"""
T = readtable('in.xlsx');
assert(isequal(T.Properties.VariableNames, {'year','gdp','country'}) && height(T) == 3)
assert(isequal(T.year', [2020 2021 2022]) && isnan(T.gdp(3)) && strcmp(T.country{2}, 'TH'))
M = readmatrix('in.xlsx'); assert(isequal(size(M), [3 3]) && M(2,2) == 2.25 && isnan(M(1,3)))
P = readmatrix('in.xlsx', 'Sheet', 'Params', 'Range', 'B2:C2'); assert(isequal(P, [0.99 0.36]))
s = sheetnames('in.xlsx'); assert(isequal(s, ["Data"; "Params"]))
[num, txt, raw] = xlsread('in.xlsx', 'Data');
assert(isequal(size(num), [3 2]) && num(1,1) == 2020 && strcmp(txt{1,3}, 'country') && strcmp(raw{2,3}, 'VN'))
C = readcell('in.xlsx', 'Sheet', 2); assert(C{1,1} == 0.99 && strcmp(C{2,1}, 'beta'))
% write and read back
T2 = table([1;2;3], {'a';'b';'c'}, [0.5;NaN;2], 'VariableNames', {'id','name','x'});
writetable(T2, 'out.xlsx', 'Sheet', 'Res');
U = readtable('out.xlsx', 'Sheet', 'Res');
assert(isequal(U.id, [1;2;3]) && isequal(U.name, {'a';'b';'c'}) && isnan(U.x(2)) && U.x(3) == 2)
writematrix(magic(3), 'out.xlsx', 'Sheet', 'M', 'Range', 'B2');
assert(isequal(readmatrix('out.xlsx', 'Sheet', 'M', 'Range', 'B2:D4'), magic(3)))
assert(isequal(sheetnames('out.xlsx'), ["Res"; "M"]))
xlswrite('x2.xlsx', [1 2; 3 4]); assert(isequal(xlsread('x2.xlsx'), [1 2; 3 4]))
% Stata
writetable(T2, 'd.dta'); D = readtable('d.dta');
assert(isequal(D.id, [1;2;3]) && isequal(D.name, {'a';'b';'c'}) && isnan(D.x(2)))
try, readtable('in.xlsx', 'Sheet', 'Nope'); error('no'); catch e, assert(contains(e.message, 'Nope')), end
disp('EXCEL OK')
""", 'excel')
print(out[-700:])
assert 'EXCEL OK' in out
