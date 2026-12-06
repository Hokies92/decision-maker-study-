#!/usr/bin/env python3
"""run_all.py — run the 2026-12-05 lab run in order (catalogue, L01–L10, report and page), then do it all again and check
that every output is byte-identical. Also checks that each declared output exists (analyses.csv), that every inventory
combination run is in 06_visualization/inventory/valid.csv, and that the inputs snapshotted from earlier run branches still
match the checksums recorded when they were copied.
Usage (from the repository root): python3 -I exploration/lab/runs/2026-12-05/scripts/run_all.py
Exit 0 only if every check passes.
"""
import csv
import hashlib
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
RUN = HERE.parent
ROOT = HERE.parents[4]
# Every inventory combination today's analyses run (checked against 06_visualization/inventory/valid.csv)
ENGINE_COMBOS = ([f"DS02:Q1_{i}" for i in range(1, 12)]
                 + ["SM02:Q1_11", "SM02:Q7_8", "SM02:Q11_7", "SM02:Q15_7", "SM02:Q15_8", "SM02:Q17", "SM02:Q18", "SM02:Q20_PurchaseLimit"]
                 + ["IS01:Q5", "IS01:Q6"]
                 + [f"EC02:Q3_{i}__top2" for i in range(1, 7)] + [f"EC02:Q3_{i}__topbox" for i in range(1, 7)]
                 + [f"EC02:Q4_{i}__top2" for i in range(1, 5)] + [f"EC02:Q4_{i}__topbox" for i in range(1, 5)]
                 + [f"EC02:Q7_{i}" for i in range(1, 8)] + ["EC02:Q5"]
                 + ["CM01:Q3_1+Q3_2+Q3_3+Q3_4+Q3_5+Q3_6"]
                 + [f"CY01:{q}" for q in [f"Q8_{i}" for i in range(1, 8)] + ["Q9", "Q10"] + [f"Q12_{i}" for i in range(1, 10)] + [f"Q13_{i}" for i in range(1, 10)] + ["Q14", "Q16", "Q17"]]
                 + [f"IN02:{q}" for q in [f"Q3_{i}" for i in range(1, 7)] + [f"Q4_{i}" for i in range(1, 5)] + ["Q5"]]
                 + ["NS01:THREAD-GRAPH"])
# L04 filters IS02 combinations against valid.csv itself; LM05 and LM04 are method candidates (no engine entry).


def run_once():
    scripts = [HERE / "write_analyses.py"] + sorted(HERE.glob("L*.py")) + [HERE / "build_report.py"]
    for s in scripts:
        r = subprocess.run([sys.executable, "-I", str(s)], cwd=ROOT, capture_output=True, text=True)
        if r.returncode:
            print(f"FAIL {s.name}\n{r.stderr}", file=sys.stderr)
            sys.exit(1)
    files = sorted((RUN / "outputs").glob("*")) + [ROOT / "exploration/lab/patterns.csv", RUN / "analyses.csv", RUN / "report.md", RUN / "index.html"]
    return {str(f.relative_to(ROOT)): hashlib.sha256(f.read_bytes()).hexdigest() for f in files}


def main():
    a = run_once()
    b = run_once()
    diff = [k for k in a if a[k] != b.get(k)] + [k for k in b if k not in a]
    missing = []
    with open(RUN / "analyses.csv", newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            for p in filter(None, (x.strip() for x in row["outputs"].split(";"))):
                if not (ROOT / p).exists():
                    missing.append(p)
    with open(ROOT / "06_visualization/inventory/valid.csv", newline="", encoding="utf-8") as fh:
        valid = {r["combo_id"] for r in csv.DictReader(fh)}
    not_valid = [c for c in ENGINE_COMBOS if c not in valid]
    bad_inputs = []
    with open(RUN / "inputs/inputs_manifest.csv", newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if hashlib.sha256((ROOT / row["path"]).read_bytes()).hexdigest() != row["sha256"]:
                bad_inputs.append(row["path"])
    print(f"engine_combos={len(ENGINE_COMBOS)} in_valid_csv={len(ENGINE_COMBOS) - len(not_valid)}" + (f" NOT VALID: {not_valid}" if not_valid else ""))
    print(f"files={len(a)} rerun_identical={'yes' if not diff else 'NO: ' + ', '.join(diff)} declared_missing={len(missing)} inputs_changed={len(bad_inputs)}")
    for m in missing + bad_inputs:
        print("PROBLEM", m)
    return 0 if not diff and not missing and not not_valid and not bad_inputs else 1


if __name__ == "__main__":
    sys.exit(main())
