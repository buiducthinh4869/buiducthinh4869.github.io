%% Commitment or discretion? Optimal monetary policy with Dynare-mini
% Run |nk_ramsey.mod| (Ramsey: commitment) and |nk_discretion.mod| (discretion),
% then compare the responses to a cost-push shock.

%% Commitment (Ramsey)
dynare nk_ramsey noclearall
cam_ket = oo_.irfs;

%% Discretion
dynare nk_discretion noclearall
tuy_nghi = oo_.irfs;

%% Comparison
t = 1:16;
ten = {'pi', 'y', 'r'}; nhan = {'Inflation', 'Output gap', 'Interest rate'};
figure
for j = 1:3
    subplot(3, 1, j)
    plot(t, cam_ket.([ten{j} '_eps_u']), '-o', t, tuy_nghi.([ten{j} '_eps_u']), '--s')
    title(nhan{j}); yline(0, ':')
end
legend('Commitment (Ramsey)', 'Discretion', 'Location', 'southeast')
% Under commitment output falls for longer to pull inflation expectations down:
% inflation rises less than under discretion (the stabilization bias).
