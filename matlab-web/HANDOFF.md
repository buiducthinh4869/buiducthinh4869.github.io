# HANDOFF: doi chieu MATLAB Web vs Octave (nhanh `conformance`)

Da xong: emit.m, 14 tep case (~800 emit, 925 tag), run_conformance.py, triage.json, KNOWN_OCTAVE_DIFFS.md,
sua ~25 loi nhom (a), tests/conformance22.m. Moc + tests/*.m dat.

Con lai: buoc 5 (examples/*.m), reviewer doc lap, push nhanh.

Lenh:
    cd C:/work/mlweb/matlab-web
    C:/work/venv/Scripts/python py/build.py                       # sau moi lan sua py/*.py
    C:/work/venv/Scripts/python tests/conformance/run_conformance.py   # them --no-examples de nhanh
    PYTHONUTF8=1 C:/work/venv/Scripts/python tests/runm.py tests/conformance22.m
