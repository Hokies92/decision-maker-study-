#!/usr/bin/env python3
"""run_all.py — run the 2026-12-19 lab run in order (catalogue, L01–L10, report and page), then do it all again and check
that every output is byte-identical. Also checks that each declared output exists (analyses.csv), that every inventory
combination run is in 06_visualization/inventory/valid.csv, and that the inputs snapshotted from earlier run branches still
match the checksums recorded when they were copied. Scripts run with -I (isolated) and -B (no bytecode files).
Structure carried from the 2026-12-18 run (commit c34fc19).
Usage (from the repository root): python3 -I -B exploration/lab/runs/2026-12-19/scripts/run_all.py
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
ENGINE_COMBOS = (["DS07:Q12_1__top2+Q12_5__top2", "DS07:Q12_7__top2+Q12_8__top2", "DS07:Q12_4__top2+Q12_6__top2"]                          # L01 (pairs read by LM24)
                 + ["BY02:Q7_4", "BY02:Q7_7"]                                                                                                     # L02
                 + ["BY01:Q12_9__top2", "BY01:Q12_8__top2"]                                                                                       # L05
                 + [f"CM04:{r}__top2+{v}__top2" for r in ("Q12_5", "Q12_1") for v in ("Q19_6", "Q19_1")]                                          # L06
                 + ["CM03:" + "+".join(f"Q7_{k}" for k in range(1, 9))]                                                                           # L07
                 + ["CM02:" + "+".join(f"Q12_{k}__top2" for k in range(1, 10)), "CM02:Q19_1__top2+Q19_2__top2+Q19_3__top2+Q19_5__top2+Q19_6__top2"])  # L08
# L03 (IN02 per question) is checked from its data file (DECLARED); L04 (LM23) and L09 (LM25) are method candidates checked by the same
# rules (E7); L10 (LM04) is cross-run.
DECLARED = {"outputs/L20261219-03_cells.csv": "combo_id", "outputs/L20261219-01_bounds.csv": "combo_id", "outputs/L20261219-02_groups.csv": "combo_id",
            "outputs/L20261219-05_posteriors.csv": "combo_id", "outputs/L20261219-06_pairs.csv": "combo_id"}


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
