#!/usr/bin/env python3
"""run_all.py — run every analysis of the 2026-12-03 lab run in order (L10 reads L01–L09), then run them all again and
check that every output file is byte-identical. Also checks that each declared output exists (analyses.csv).
Usage (from the repository root): python3 -I exploration/lab/runs/2026-12-03/scripts/run_all.py
Exit 0 only if every script ran, every declared output exists and both passes are byte-identical.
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
ENGINE_COMBOS = [
    "DS06:Q7_1+Q7_2+Q7_3+Q7_4+Q7_5+Q7_6+Q7_7+Q7_8", "DS07:Q12_1__top2+Q12_5__top2", "BY02:Q11_6", "IS03:Q15_5", "IN02:Q17", "BY03:Q9",
    "NS03:CODE:behaviour",
    "QL04:CODE:behaviour+CODE:lexicon+Q11_3", "QL04:CODE:behaviour+CODE:lexicon+Q11_5", "QL04:CODE:behaviour+CODE:lexicon+Q13_3__differentiator",
    "QL04:CODE:behaviour+CODE:lexicon+Q11_1", "QL04:CODE:behaviour+CODE:lexicon+Q11_6", "QL04:CODE:behaviour+CODE:lexicon+Q13_7__differentiator",
    "QL04:CODE:behaviour+CODE:lexicon+Q19_6__top2", "QL04:CODE:behaviour+Q8_5__topbox", "QL04:CODE:behaviour+Q8_4__topbox",
    "QL04:CODE:behaviour+Q8_3__topbox", "QL04:CODE:behaviour+Q12_7__top2", "QL04:CODE:behaviour+Q18__self_built",
]


def run_once():
    for s in sorted(HERE.glob("L*.py")):
        r = subprocess.run([sys.executable, "-I", str(s)], cwd=ROOT, capture_output=True, text=True)
        if r.returncode:
            print(f"FAIL {s.name}\n{r.stderr}", file=sys.stderr)
            sys.exit(1)
    files = sorted((RUN / "outputs").glob("*")) + [ROOT / "exploration/lab/patterns.csv"]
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
    print(f"engine_combos={len(ENGINE_COMBOS)} in_valid_csv={len(ENGINE_COMBOS) - len(not_valid)}" + (f" NOT VALID: {not_valid}" if not_valid else ""))
    print(f"files={len(a)} rerun_identical={'yes' if not diff else 'NO: ' + ', '.join(diff)} declared_missing={len(missing)}")
    for m in missing:
        print("MISSING", m)
    return 0 if not diff and not missing and not not_valid else 1


if __name__ == "__main__":
    sys.exit(main())
