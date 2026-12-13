% object arrays (uses tests/enum classes and a small class defined in the test driver)
p1 = Pt(1, 2); p2 = Pt(3, 4); p3 = Pt(5, 6);
A = [p1 p2 p3];
assert(isequal(size(A), [1 3]) && strcmp(class(A), 'Pt') && numel(A) == 3 && isobject(A))
assert(A(2).x == 3 && isequal([A.x], [1 3 5]) && isequal([A.y], [2 4 6]))
A(2).x = 30; assert(A(2).x == 30 && p2.x == 3)            % value semantics
A(5) = Pt(9, 9); assert(numel(A) == 5 && A(4).x == 0)     % gap filled by default constructor
A(4) = []; assert(numel(A) == 4 && A(4).x == 9)
s = 0; for p = A, s = s + p.x; end, assert(s == 1 + 30 + 5 + 9)
B = [p1; p2]; assert(isequal(size(B), [2 1]))
n = A.norms(); assert(isequal(n, sqrt([1+4, 900+16, 25+36, 81+81])))
v = arrayfun(@(p) p.x * 2, A); assert(isequal(v, [2 60 10 18]))
E = Pt.empty; assert(isempty(E) && isa(E, 'Pt'))
E(1) = p1; assert(E.x == 1 && strcmp(class(E), 'Pt'))
m = enumeration('Mau'); assert(isequal(size(m), [3 1]) && m(2) == Mau.Xanh && isenum(m(1)))
assert(isequal(m == Mau.Vang, [false; false; true]))
C = A'; assert(isequal(size(C), [4 1]) && C(4).x == 9)

% growth through a property assignment, empty with sizes, repmat
G = Pt.empty; G(end+1).x = 3; G(end+1).y = 4; assert(numel(G) == 2 && G(1).x == 3 && G(2).y == 4 && G(2).x == 0)
H = [p1 p2]; H(4).x = 8; assert(numel(H) == 4 && H(3).x == 0 && H(4).x == 8)
assert(isequal(size(Pt.empty(0, 3)), [0 3]))
R = repmat(p1, 1, 3); assert(isequal(size(R), [1 3]) && R(3).x == 1)
disp('OBJARR2 OK')
disp('OBJARR OK')
