#!/usr/bin/env python3
"""check_interpretation.py — every number written in interpretation.md must appear in the run's committed data.

Allowed sources: report.md (generated), every CSV in outputs/, exploration/lab/patterns.csv, the P6.S10 run outputs
(06_visualization/inventory/runs/*.csv), and the all-respondents rows of
04_analytics_library/outputs/T01/gate_profile.csv (including agree / top-two sums of the same item). Shares are rendered
as whole percents; other values at 0–2 decimals. Identifiers (output ids, item ids, pattern ids, conclusion ids, rule ids)
and the structural numbers of the document (C1–C3, PR #67, the run date) are removed before checking.
Strength: catches any percent or decimal not in the data; a small whole number can match a count elsewhere by coincidence.
Usage: python3 -I exploration/lab/runs/2026-12-03/scripts/check_interpretation.py [file in the run folder, default interpretation.md]
       (exit 1 if any number is unsourced)
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import pandas as pd  # noqa: E402

TARGET = lc.RUNDIR / (sys.argv[1] if len(sys.argv) > 1 else "interpretation.md")
TEXT = TARGET.read_text(encoding="utf-8")


def renders(v):
    out = set()
    try:
        x = float(v)
        if x != x:
            return out
    except (TypeError, ValueError):
        return out
    if 0 <= x <= 1:
        out.add(f"{x:.0%}")
    for d in (0, 1, 2, 3):
        out.add(f"{x:.{d}f}")
        out.add(f"{abs(x):.{d}f}")
    if x == int(x):
        out.add(str(int(x)))
    return out


def main():
    allowed = set()
    rep = (lc.RUNDIR / "report.md").read_text(encoding="utf-8")
    allowed |= set(re.findall(r"\d+(?:\.\d+)?%?", rep))
    csvs = sorted(lc.OUT.glob("*.csv")) + [lc.ROOT / "exploration/lab/patterns.csv"] + sorted((lc.ROOT / "06_visualization/inventory/runs").glob("*.csv"))
    for p in csvs:
        for v in pd.read_csv(p).to_numpy().ravel():
            allowed |= renders(v)
            if isinstance(v, str):  # numbers written inside text cells (e.g. the review checks' statistic column)
                allowed |= set(re.findall(r"\d+(?:\.\d+)?%?", v))
    gp = lc.gate_profile()
    a = gp[gp.cohort == lc.ALL]
    for v in a.share_f.dropna():
        allowed |= renders(v)
    for it, g in a.groupby("item"):
        opts = sorted(o for o in g.o.dropna().unique())
        for i in range(len(opts)):  # every contiguous band of options of one item (e.g. top two, bottom two)
            for j in range(i, len(opts)):
                allowed |= renders(float(g[g.o.isin(opts[i:j + 1])].share_f.sum()))
    s = TEXT
    s = re.sub(r"L\d{8}-\d{2}(\.C\d)?", " ", s)
    s = re.sub(r"\b(Q\d+(_\d+)?|PT\d+|R\d+|LM\d+|S\d+|P\d\d|C[1-3])\b", " ", s)
    s = re.sub(r"\d{4}-\d{2}-\d{2}", " ", s)
    s = re.sub(r"#\d+", " ", s)
    s = s.replace("C1–C3", " ")
    s = re.sub(r"\b(F\d|W\d|T\d\d|P6\.S\d+|Q\d+–Q\d+)\b", " ", s)
    s = re.sub(r"\b(19|20)\d\d\b", " ", s)  # citation years
    s = re.sub(r"\b(Agresti|Fréchet|Wilson|Newcombe|Cochran|Mayring|Benjamini)[^.;)]*", " ", s)
    nums = re.findall(r"(?<![\w.])[−-]?\d+(?:\.\d+)?%?", s)
    bad = sorted({n for n in nums if n.replace("−", "").lstrip("-") not in allowed})
    print(f"numbers checked={len(nums)} unsourced={len(bad)}" + (": " + ", ".join(bad) if bad else ""))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
