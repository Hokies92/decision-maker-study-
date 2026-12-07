#!/usr/bin/env python3
"""run_all.py — run the 2026-12-06 lab run in order (catalogue, L01–L10, report and page), then do it all again and check
that every output is byte-identical. Also checks that each declared output exists (analyses.csv), that every inventory
combination run is in 06_visualization/inventory/valid.csv, and that the inputs snapshotted from earlier run branches still
match the checksums recorded when they were copied. Scripts run with -I (isolated) and -B (no bytecode files).
Usage (from the repository root): python3 -I -B exploration/lab/runs/2026-12-06/scripts/run_all.py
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
Q1 = [f"Q1_{i}" for i in range(1, 11)]
ENGINE_COMBOS = (["DS01:Q10", "DS01:Q9", "IS01:Q10"]
                 + ["BY01:Q16"]
                 + ["EC01:Q20_PurchaseLimit", "DS01:Q20_PurchaseLimit"]
                 + ["EC04:Q2", "DS01:Q2", "IS01:Q2"] + [f"EC04:{q}" for q in Q1] + [f"DS02:{q}" for q in Q1]
                 + ["QL02:CODE:gate", "QL02:CODE:behaviour"]
                 + ["MK03:CODE:servqual"]
                 + [f"CM04:Q8_{i}__topbox+Q18__self_built" for i in range(1, 8)]
                 + ["IN01:" + q for q in ["Q2", "Q3_1", "Q3_2", "Q3_3", "Q3_4", "Q3_5", "Q3_6", "Q4_1", "Q4_2", "Q4_3", "Q4_4", "Q5", "Q6", "Q8_1", "Q8_2", "Q8_3",
                                          "Q8_4", "Q8_5", "Q8_6", "Q8_7", "Q9", "Q10", "Q14", "Q16", "Q17", "Q18", "Q20_PurchaseLimit"]])
# L07 (LM06) selects its fields by requiring the parent item's IS03 combination in valid.csv; LM06 and LM04 are method
# candidates (no engine entry).


def run_once():
    scripts = [HERE / "write_analyses.py"] + sorted(HERE.glob("L*.py")) + [HERE / "build_report.py"]
    for s in scripts:
        r = subprocess.run([sys.executable, "-I", "-B", str(s)], cwd=ROOT, capture_output=True, text=True)
        if r.returncode:
            print(f"FAIL {s.name}\n{r.stderr}", file=sys.stderr)
            sys.exit(1)
    files = (sorted((RUN / "outputs").glob("*")) + [ROOT / "exploration/lab/patterns.csv", ROOT / "exploration/lab/method_candidates.csv",
                                                     RUN / "analyses.csv", RUN / "report.md", RUN / "index.html"])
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
