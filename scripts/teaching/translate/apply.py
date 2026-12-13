"""Apply exact-string translation pairs to a deck and report leftover Vietnamese.
usage: python3 apply.py src.html pairs.py out.html"""
import re, sys, runpy
src, pairs, out = sys.argv[1:4]
s = open(src, encoding="utf-8").read()
P = runpy.run_path(pairs)["P"]
miss = []
for old, new in P:
    if old not in s:
        miss.append(old[:80]); continue
    s = s.replace(old, new)
open(out, "w", encoding="utf-8").write(s)
VI = "ăâđêôơưạảấầẩẫậắằẳẵặẹẻẽếềểễệỉịọỏốồổỗộớờởỡợụủứừửữựỳỵỷỹáàãéèíìóòõúùýĂÂĐÊÔƠƯÁÀẢÃẠÉÈÍÌÓÒÚÙÝ"
left = [(i + 1, l.strip()[:140]) for i, l in enumerate(s.split("\n")) if any(c in VI for c in l)]
print("missing pairs:", len(miss))
for m in miss: print("  MISS:", m)
print("lines with Vietnamese left:", len(left))
for i, l in left[:60]: print(f"  {i}: {l}")
