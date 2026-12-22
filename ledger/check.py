"""python3 check.py out.csv   Prints PASS, or the first thing that is wrong. Row order in out.csv does not matter."""
import csv,sys
rows=lambda p:[tuple(v.strip() for v in r.values()) for r in csv.DictReader(open(p,encoding="utf-8"))]
want,got=rows("expected.csv"),rows(sys.argv[1])
if len(got)!=len({r[0] for r in got}): sys.exit("FAIL: a job is listed twice")
for r in want:
    if r not in got: sys.exit(f"FAIL: expected {r}, got {[g for g in got if g[0]==r[0]] or 'no such job'}")
if len(got)!=len(want): sys.exit(f"FAIL: extra jobs {[g for g in got if g not in want]}")
print("PASS")
