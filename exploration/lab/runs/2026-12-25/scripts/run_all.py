#!/usr/bin/env python3
"""run_all.py — run the 2026-12-25 lab run in order (catalogue, L01–L10, report and page), then do it all again and check
that every output is byte-identical. Also checks that each declared output exists (analyses.csv), that every inventory
combination run is in 06_visualization/inventory/valid.csv, and that the inputs snapshotted from earlier run branches still
match the checksums recorded when they were copied. Scripts run with -I (isolated) and -B (no bytecode files).
Structure carried from the 2026-12-24 run (commit 342eed4).
Usage (from the repository root): python3 -I -B exploration/lab/runs/2026-12-25/scripts/run_all.py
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
ENGINE_COMBOS = (["IS03:Q3_3", "IS03:Q4_1", "IS03:Q5", "IS03:Q8_3", "IS03:Q9", "IS03:Q12_5", "IS03:Q14", "IS03:Q18"]               # L06 (LM30 indicators)
                 + [f"EC04:Q11_{k}" for k in range(1, 7)] + [f"EC04:Q8_{k}" for k in range(1, 8)]                                 # L04 (lens)
                 + ["DC02:Q13_1+Q13_2+Q13_3+Q13_4+Q13_5+Q13_6+Q13_7+Q13_8+Q13_9", "QL01:CODE:gate", "NS02:THREAD-GRAPH"])            # L03, L05, L09
# The other analyses list their combinations in their data files (DECLARED); L02 (LM31), L06 (LM30), L07 (LM32), L08 (LM22) and
# L10 (LM04) are method candidates (E7) whose every comparison is an engine combination listed here or in the data file.
DECLARED = [("outputs/L20261225-01_items.csv", "combo_id"), ("outputs/L20261225-02_pairs.csv", "combo_id"), ("outputs/L20261225-03_tests.csv", "combo_id"),
            ("outputs/L20261225-04_items.csv", "combo_id"), ("outputs/L20261225-04_pairs.csv", "combo_id"), ("outputs/L20261225-05_profile.csv", "combo_id"),
            ("outputs/L20261225-07_specs.csv", "combo_id"), ("outputs/L20261225-09_comparison.csv", "combo_id")]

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
    for f, col in DECLARED:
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
