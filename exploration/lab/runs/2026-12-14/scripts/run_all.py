#!/usr/bin/env python3
"""run_all.py — run the 2026-12-14 lab run in order (catalogue, L01–L10, report and page), then do it all again and check
that every output is byte-identical. Also checks that each declared output exists (analyses.csv), that every inventory
combination run is in 06_visualization/inventory/valid.csv, and that the inputs snapshotted from earlier run branches still
match the checksums recorded when they were copied. Scripts run with -I (isolated) and -B (no bytecode files).
Structure carried from the 2026-12-13 run (commit d3171f1).
Usage (from the repository root): python3 -I -B exploration/lab/runs/2026-12-14/scripts/run_all.py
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
ENGINE_COMBOS = ([f"BY02:S5_{i}" for i in range(1, 6)]                                                                  # L01
                 + ["CM04:Q11_3+Q8_5__topbox", "CM04:Q11_5+Q8_4__topbox"]                                                  # L02
                 + [f"IS04:{i}" for i in [f"Q8_{k}" for k in range(1, 8)] + ["Q9"] + [f"Q12_{k}" for k in range(1, 10)] + ["Q14", "Q17", "Q18"]]  # L03 (LM18)
                 + [f"BY01:{i}" for i in [f"Q8_{k}" for k in range(1, 8)] + ["Q9"] + [f"Q3_{k}" for k in range(1, 7)] + [f"Q4_{k}" for k in range(1, 5)] + ["Q10", "Q16"]]  # L04
                 + ["MK02:CODE:behaviour"]                                                                                  # L05
                 + ["NS03:CODE:attribution", "NS03:CODE:behaviour"])                                                        # L07
# L06 (LM19 over CM02) declares its combinations in its data file; L08 (LM09), L09 (LM04) and L10 (LM08) are cross-run.
DECLARED = {"outputs/L20261214-06_clusters.csv": "combo_id"}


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
