#!/usr/bin/env python3
"""run_all.py — run the 2026-12-11 lab run in order (catalogue, L01–L10, report and page), then do it all again and check
that every output is byte-identical. Also checks that each declared output exists (analyses.csv), that every inventory
combination run is in 06_visualization/inventory/valid.csv, and that the inputs snapshotted from earlier run branches still
match the checksums recorded when they were copied. Scripts run with -I (isolated) and -B (no bytecode files).
Structure carried from the 2026-12-10 run (commit 5991ef0).
Usage (from the repository root): python3 -I -B exploration/lab/runs/2026-12-11/scripts/run_all.py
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
ENGINE_COMBOS = (["IS01:Q13_3__differentiator", "IS01:Q13_2__differentiator", "IS01:Q8_1__topbox", "IS01:Q8_3__topbox", "IS01:Q8_5__topbox"]
                 + ["DS07:Q13_8__differentiator+Q13_9__differentiator", "DS07:Q13_8+Q13_9", "DS07:Q13_5__differentiator+Q13_9__differentiator", "DS07:Q13_5+Q13_9",
                    "DS07:Q11_1+Q11_4", "DS07:Q11_3+Q11_4"]
                 + ["DS04:Q18"]
                 + [f"IS03:Q7_{i}" for i in range(1, 8)]
                 + [f"QL04:CODE:behaviour+Q8_{i}__topbox" for i in range(1, 8)]
                 + ["MK02:CODE:valence", "MK03:CODE:servqual", "QL01:CODE:attribution", "QL02:CODE:gate", "QL01:CODE:meansend", "QL02:CODE:behaviour"]
                 + ["CM01:Q14", "NS02:THREAD-GRAPH"])
# LM13 (L06) reads the written-code layers listed above; LM14 (L08) declares its CM03 combinations in its maps file; LM04 (L10) is cross-run.
DECLARED = {"outputs/L20261211-08_maps.csv": None}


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
    for f, fn in DECLARED.items():
        with open(RUN / f, newline="", encoding="utf-8") as fh:
            declared += sorted({(fn or (lambda c: c))(r["combo_id"]) for r in csv.DictReader(fh)})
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
