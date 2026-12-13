%% Try the debugger
% 1. Click the left margin (next to line number 9) to set a breakpoint (red dot).
% 2. Press Run. The program stops at line 9 and the prompt becomes K>>.
% 3. Type a variable name (e.g. k or tong) at K>> to see its value; press Step (F10)
%    to run one line at a time, Continue (F5) to go on, Quit to stop.
tong = 0;
for k = 1:5
    x = k^2;
    tong = tong + x;
end
fprintf('Sum of squares = %d\n', tong);
ten = input('What is your name? ', 's');
fprintf('Hello %s!\n', ten);
