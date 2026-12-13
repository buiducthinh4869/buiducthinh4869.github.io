# HANDOFF: doi chieu MATLAB Web vs Octave (nhanh `conformance`)

Da xong: emit.m, 14 tep case (~800 emit, 925 tag), run_conformance.py (+ vi du examples/*.m),
triage.json, KNOWN_OCTAVE_DIFFS.md, sua ~30 loi nhom (a), tests/conformance22.m, report.md/json.
Truoc sua 851/902 tag khop (94.3%), sau sua 901/901; 6 octave_diff, 18 NEEDS_REVIEW.

Reviewer doc lap da chay; da sua cac muc nghiem trong (bitshift double/single, nthroot bien, single phuc -> int,
z' single phuc) va phan lon muc trung binh (bitshift/bitset uint64 + bu hai, randi 'like', so sanh int64 tron mang,
unique 'last' cho cell/rows/stable, dao dau int64, ghim gia tri Web trong triage.json).
Con lai (nho, chua sua): strsplit DelimiterType/escape, regexp noemptymatch/'split' 'once'/matchcase,
regexprep $0 va N, histc [n,bin] voi ma tran, accumarray issparse, filter zi sai kich thuoc,
Inf('like',int8), cond([]), s(4)=65 giu char, emit.m in int64 > 2^53 qua double.

Lenh:
    cd C:/work/mlweb/matlab-web
    C:/work/venv/Scripts/python py/build.py                       # sau moi lan sua py/*.py
    C:/work/venv/Scripts/python tests/conformance/run_conformance.py   # them --no-examples de nhanh
    PYTHONUTF8=1 C:/work/venv/Scripts/python tests/runm.py tests/conformance22.m
