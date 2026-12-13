%% TABLES AND FORMULA REGRESSIONS
% Create fake wage data by region, write it to CSV and read it back with
% readtable, then filter, sort, summarize by group and run a regression
% with a formula, as in MATLAB.

%% 1. Create the data and write a CSV file
rng(1);
n = 600;
vung = repmat({'Bac'; 'Trung'; 'Nam'}, n/3, 1);
hoc_van = randi([6 18], n, 1);
kinh_nghiem = randi([0 30], n, 1);
nu = double(rand(n, 1) < 0.5);
log_luong = 1.2 + 0.08*hoc_van + 0.03*kinh_nghiem - 0.0005*kinh_nghiem.^2 ...
          - 0.12*nu + 0.15*strcmp(vung, 'Nam') + 0.05*strcmp(vung, 'Trung') + 0.3*randn(n, 1);
T = table(log_luong, hoc_van, kinh_nghiem, nu, vung);
writetable(T, 'luong.csv');

%% 2. Read it back and take a quick look
D = readtable('luong.csv');
head(D, 5)
summary(D)

%% 3. Filter, sort, summarize by group
D_nu = D(D.nu == 1, :);
size(D_nu)
top = head(sortrows(D, 'log_luong', 'descend'), 3)
G = groupsummary(D, 'vung', {'mean', 'std'}, 'log_luong')

%% 4. Mincer regression with a formula (dummies created for the region)
mdl = fitlm(D, 'log_luong ~ hoc_van + kinh_nghiem + kinh_nghiem^2 + nu + vung')
fprintf('Return to one year of schooling: %.1f%%\n', 100*mdl.Coefficients.Estimate(2));
