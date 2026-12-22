#!/usr/bin/env python3
"""run_all.py — run the 2026-12-21 lab run in order (catalogue, L01–L10, report and page), then do it all again and check
that every output is byte-identical. Also checks that each declared output exists (analyses.csv), that every inventory
combination run is in 06_visualization/inventory/valid.csv, and that the inputs snapshotted from earlier run branches still
match the checksums recorded when they were copied. Scripts run with -I (isolated) and -B (no bytecode files).
Structure carried from the 2026-12-20 run (commit 02447d3).
Usage (from the repository root): python3 -I -B exploration/lab/runs/2026-12-21/scripts/run_all.py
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
sys.path.insert(0, str(HERE))
# Every inventory combination today's analyses run (checked against 06_visualization/inventory/valid.csv)
ENGINE_COMBOS = (["DS01:Q14"]                                                                                                   # L01
                 + [f"QL04:CODE:behaviour+Q4_{k}__topbox" for k in range(1, 5)] + ["IS01:Q7_4"]                             # L03
                 + ["DS03:Q9", "DS03:Q10", "DS03:Q16"]                                                                      # L04
                 + ["EC01:Q8_1__topbox", "EC01:Q8_3__topbox", "EC01:Q20_PurchaseLimit"]                                     # L05
                 + ["CM01:" + "+".join(f"Q12_{k}" for k in range(1, 10))])                                                  # L07
# L02 (IS03 per item and line) and L06 (the IN02 cells it reads) are checked from their data files (DECLARED);
# L08 (LM27), L09 (LM22) and L10 (LM04) are method candidates reading the lab's own evidence (E7).
DECLARED = {"outputs/L20261221-02_trends.csv": "combo_id", "outputs/L20261221-01_classes.csv": "combo_id", "outputs/L20261221-04_shares.csv": "combo_id",
            "outputs/L20261221-07_coords.csv": "combo_id", "inputs/from_2026-12-13/L20261213-09_cells.csv": "combo_id"}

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
        valid = {r["combo_id"] for r in csv.DictReader(fh) if r["status"] in ("valid", "valid_with_condition")}
    declared = []
    for f, col in DECLARED.items():
        with open(RUN / f, newline="", encoding="utf-8") as fh:
            declared += sorted({r[col] for r in csv.DictReader(fh) if r[col]})
    combos = ENGINE_COMBOS + declared
    not_valid = [c for c in combos if c not in valid]
    bad_inputs = []
    with open(RUN / "inputs/inputs_manifest.csv", newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if hashlib.sha256((ROOT / row["path"]).read_bytes()).hexdigest() != row["sha256"]:
                bad_inputs.append(row["path"])
    print(f"engine_combos={len(combos)} in_valid_csv={len(combos) - len(not_valid)}" + (f" NOT VALID: {not_valid}" if not_valid else ""))
    print(f"files={len(a)} rerun_identical={'yes' if not diff else 'NO: ' + ', '.join(diff)} declared_missing={len(missing)} inputs_changed={len(bad_inputs)}")
    for m in missing + bad_inputs:
        print("PROBLEM", m)
    return 0 if not diff and not missing and not not_valid and not bad_inputs else 1


if __name__ == "__main__":
    sys.exit(main())
