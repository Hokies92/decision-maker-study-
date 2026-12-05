#!/usr/bin/env python3
"""run_all.py — run every analysis of the 2026-12-04 lab run in order (L10 reads L01–L09), build the report and page,
then do it all again and check that every output is byte-identical. Also checks that each declared output exists
(analyses.csv), that every inventory combination run is in 06_visualization/inventory/valid.csv, and that the
2026-12-03 inputs still match the checksums recorded when they were snapshotted.
Usage (from the repository root): python3 -I exploration/lab/runs/2026-12-04/scripts/run_all.py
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
ENGINE_COMBOS = (["IS04:Q10", "IS04:Q14", "IS04:Q9"] + [f"IS04:Q8_{i}" for i in range(1, 8)]
                 + [f"DS03:Q8_{i}" for i in range(1, 8)]
                 + [f"DS04:{q}" for q in [f"Q3_{i}" for i in range(1, 7)] + [f"Q4_{i}" for i in range(1, 5)] + [f"Q8_{i}" for i in range(1, 8)] + ["Q9", "Q10", "Q16"]]
                 + ["DC02:Q13_1+Q13_2+Q13_3+Q13_4+Q13_5+Q13_6+Q13_7+Q13_8+Q13_9", "DC02:Q19_1+Q19_2+Q19_3+Q19_5+Q19_6"]
                 + [f"DC01:Q15_{i}" for i in range(1, 9)]
                 + [f"QL03:Q2{i}" for i in range(1, 6)]
                 + ["CM02:Q3_1__top2+Q3_2__top2+Q3_3__top2+Q3_4__top2+Q3_5__top2+Q3_6__top2",
                    "CM02:Q8_1__topbox+Q8_2__topbox+Q8_3__topbox+Q8_4__topbox+Q8_5__topbox+Q8_6__topbox+Q8_7__topbox",
                    "CM02:Q13_1__differentiator+Q13_2__differentiator+Q13_3__differentiator+Q13_4__differentiator+Q13_5__differentiator+Q13_6__differentiator+Q13_7__differentiator+Q13_8__differentiator+Q13_9__differentiator"])
# L08 reads every IS04 Q-item combination from valid.csv itself; LM03 and LM04 are method candidates (no engine entry).


def run_once():
    scripts = sorted(HERE.glob("L*.py")) + [HERE / "build_report.py"]
    for s in scripts:
        r = subprocess.run([sys.executable, "-I", str(s)], cwd=ROOT, capture_output=True, text=True)
        if r.returncode:
            print(f"FAIL {s.name}\n{r.stderr}", file=sys.stderr)
            sys.exit(1)
    files = sorted((RUN / "outputs").glob("*")) + [ROOT / "exploration/lab/patterns.csv", RUN / "report.md", RUN / "index.html"]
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
