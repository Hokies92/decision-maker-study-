#!/usr/bin/env python3
"""run_all.py — run the 2026-12-07 lab run in order (catalogue, L01–L10, report and page), then do it all again and check
that every output is byte-identical. Also checks that each declared output exists (analyses.csv), that every inventory
combination run is in 06_visualization/inventory/valid.csv, and that the inputs snapshotted from earlier run branches still
match the checksums recorded when they were copied. Scripts run with -I (isolated) and -B (no bytecode files).
Usage (from the repository root): python3 -I -B exploration/lab/runs/2026-12-07/scripts/run_all.py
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
Q12 = [f"Q12_{i}" for i in range(1, 10)]
# Every inventory combination today's analyses run (checked against 06_visualization/inventory/valid.csv)
ENGINE_COMBOS = (["DS05:Q6", "DS01:Q6"]
                 + [f"EC03:{q}" for q in Q12] + ["EC03:Q17", "EC03:Q18"] + [f"DS03:{q}" for q in Q12] + [f"IS01:{q}__top2" for q in Q12]
                 + ["DS01:Q17", "DS01:Q18"] + [f"IS03:{q}" for q in Q12] + ["IS03:Q17", "IS03:Q18"]
                 + ["MK02:CODE:behaviour"]
                 + ["QL01:CODE:meansend", "QL01:CODE:behaviour", "QL01:CODE:attribution"])
# L06 (SM01) and L07 (MT01) select their fields by requiring the field's SM01 / MT01 combination in valid.csv; L08 (CM03) declares
# its ten combinations in its data file (combo_id column), checked below. LM07, LM08 and LM04 are method candidates (no engine entry).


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
    with open(RUN / "outputs/L20261207-08_pca_by_question.csv", newline="", encoding="utf-8") as fh:
        cm03 = [r["combo_id"] for r in csv.DictReader(fh)]
    combos = ENGINE_COMBOS + cm03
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
