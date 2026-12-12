s = "Hello";
assert(isstring(s) && strcmp(class(s), 'string') && numel(s) == 1 && strlength(s) == 5)
t = s + " world";
assert(t == "Hello world")
assert(strcmp(t, 'Hello world'))
u = ["a", "bb", "ccc"];
assert(isequal(size(u), [1 3]) && isequal(strlength(u), [1 2 3]))
assert(u(2) == "bb" && strcmp(u{3}, 'ccc'))
v = [u; "x" "y" "z"]; assert(isequal(size(v), [2 3]))
assert(isequal(u == "bb", [false true false]))
w = "n = " + 42 + ", pi = " + pi;  assert(w == "n = 42, pi = 3.1416")
assert(upper("abc") == "ABC" && isstring(upper("abc")) && ischar(upper('abc')))
x = strings(2, 3); assert(isequal(size(x), [2 3]) && all(x == "", 'all'))
x(1, 2) = "mid"; assert(x(1,2) == "mid")
x(3, 1) = "grow"; assert(isequal(size(x), [3 3]))
assert(contains("economics", "nom") && startsWith("abc", "ab") && isequal(endsWith(["ab" "cb"], "b"), [true true]))
assert(replace("a-b-c", "-", "+") == "a+b+c" && erase("a b c", " ") == "abc")
p = split("x,y,z", ","); assert(isequal(size(p), [3 1]) && p(2) == "y")
assert(join(["a" "b" "c"], "-") == "a-b-c")
assert(extractBefore("key=value", "=") == "key" && extractAfter("key=value", "=") == "value")
assert(extractBetween("<a>", "<", ">") == "a" && strip("  pad  ") == "pad" && pad("ab", 4) == "ab  ")
assert(reverse("abc") == "cba" && count("banana", "an") == 2)
assert(double("3.5") == 3.5 && isequal(double(["1" "2"]), [1 2]))
assert(strcmp(char("abc"), 'abc') && iscell(cellstr(["a" "b"])))
c = string({'p', 'q'}); assert(isstring(c) && c(2) == "q")
n = string([1 2.5 1e6]); assert(n(3) == "1000000" && n(2) == "2.5")
k = 0;
for e = ["a" "b" "c"], k = k + strlength(e); end
assert(k == 3)
switch "two"
    case "one", r = 1;
    case {"two", "three"}, r = 2;
    otherwise, r = 0;
end
assert(r == 2)
f = sprintf("%d-%s", 3, "x"); assert(isstring(f) && f == "3-x")
g = sprintf('%s|', ["a" "b"]); assert(strcmp(g, 'a|b|'))
st.name = "Ha"; assert(st.name == "Ha")
fprintf("%s and %s\n", "x", 'y');
names = ["Lan" "Minh"]; ages = [30 41];
msg = names + " is " + ages; assert(msg(2) == "Minh is 41")
q = compose("%d%%", [10; 20]); assert(q(2) == "20%")
m = ismember("b", ["a" "b"]); assert(m)
[us, iu] = unique(["b" "a" "b"]); assert(isequal(us, ["a" "b"]))
h = "Value"; title(h); xlabel("x"); legend(["a", "b"]);
z = "abc"; assert(~isempty(z) && isempty(strings(0)))
assert(isequal("abc", 'abc') && ~isequal("abc", "abd"))
L = lower(["AB"; "CD"]); assert(L(2) == "cd")
y = "a"; y(2) = "b"; assert(isequal(y, ["a" "b"]))
s
u
disp(u)
disp('STRINGS OK')
