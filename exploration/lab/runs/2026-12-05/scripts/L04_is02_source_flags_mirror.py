#!/usr/bin/env python3
"""L20261205-04 — IS02 Source significance flags: the original analyst's view of where groups differ, mirrored against the
lab's corrected view.

Question: the source tables carry their own significance comments ('There is a significant relationship between the Column
Variable(s) and this Row Variable'). A reader of the original deck sees those flags. How many of them survive when only
non-overlapping groups of n >= 25 are tested, every expected count is at least 5, and the 550 tests are corrected together
(the 2026-12-04 difference map, L20261204-08)? Where do the two views agree, and where does the source see a difference the
corrected view does not?
Method: IS02 source significance flags (SRC-002 significance comments, 02_data_inventory/significance.csv, P2.S05), read
item × dimension, cross-tabulated against L20261204-08 (snapshotted unchanged in inputs/from_2026-12-04/). The source's own
test, its correction and its group sizes are not documented (MISSING); the source flags are reported as supplied.
Operation: mirror (the source analyst's vantage vs the corrected vantage). Line of demarcation: every gate × every
non-overlapping dimension.
Combinations: IS02:<item> for every Q item with a source flag and a non-overlapping dimension (valid_with_condition: R06, R05).
Writes outputs/L20261205-04_flags_vs_corrected.csv, outputs/L20261205-04_crosstab.csv, outputs/L20261205-04_flags_mirror.svg,
outputs/L20261205-04_summary.csv.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261205-04"
L08 = "exploration/lab/runs/2026-12-05/inputs/from_2026-12-04/L20261204-08_difference_map.csv"
LAB_ORDER = ["differs (BH)", "p<0.05 before correction only", "no difference found", "not in the corrected map"]


def main():
    sig = lc.rd("02_data_inventory/significance.csv")
    sig = sig[sig.block_item_id.str.startswith("Q") & (sig.dimension_id != "ALL")]
    valid = set(lc.rd("06_visualization/inventory/valid.csv").combo_id)
    sig = sig[sig.block_item_id.map(lambda i: f"IS02:{i}" in valid)].copy()
    dims = lc.dimensions()
    sig = sig[sig.dimension_id.map(lambda d: d in dims.index and dims.loc[d, "membership"] == "exclusive")]
    d08 = lc.rd(L08)
    gp = lc.gate_profile()
    gate = gp.drop_duplicates("item").set_index("item").gate
    m = sig.merge(d08[["item", "dimension", "result", "p", "p_bh", "cramers_v", "groups", "merges"]], left_on=["block_item_id", "dimension_id"],
                  right_on=["item", "dimension"], how="left")
    m["lab_result"] = m.result.replace("", pd.NA).fillna("not in the corrected map")
    m["gate"] = m.block_item_id.map(gate).fillna("")
    m["line"] = m.dimension_id.map(lambda d: dims.loc[d, "name"])
    m["small_groups_in_line"] = m.dimension_id.map(lambda d: int((lc.cohorts().query("dimension_id == @d").n_i < lc.MIN_N).sum()))
    out = m[["block_item_id", "gate", "dimension_id", "line", "state", "lab_result", "p", "p_bh", "cramers_v", "groups", "small_groups_in_line", "sheet", "cell"]]
    out = out.rename(columns={"block_item_id": "item", "state": "source_flag"}).sort_values(["gate", "item", "dimension_id"])
    lc.write_csv(out, f"{OID}_flags_vs_corrected.csv")
    ct = pd.crosstab(out.source_flag, out.lab_result).reindex(columns=LAB_ORDER, fill_value=0)
    ct.insert(0, "source_flag_rows", ct.sum(axis=1))
    lc.write_csv(ct.reset_index(), f"{OID}_crosstab.csv")

    s = out[out.source_flag == "significant"]
    s_in = s[s.lab_result != "not in the corrected map"]
    surv = int((s.lab_result == "differs (BH)").sum())
    lab_diff = out[out.lab_result == "differs (BH)"]
    by_gate = s_in.groupby("gate").apply(lambda g: f"{int((g.lab_result == 'differs (BH)').sum())}/{len(g)}", include_groups=False)
    by_line = s_in.groupby("line").apply(lambda g: f"{int((g.lab_result == 'differs (BH)').sum())}/{len(g)}", include_groups=False)
    small = s_in[s_in.small_groups_in_line > 0]
    lc.write_summary(OID, [
        ["item_dimension_pairs", len(out), "Q items × non-overlapping dimensions with a source comment"],
        ["source_significant", len(s), ""],
        ["source_significant_testable_in_lab_map", len(s_in), "one-answer and grid items (several-answer items were not in the 2026-12-04 map)"],
        ["source_significant_surviving", surv, f"of {len(s_in)} testable"],
        ["source_significant_p05_only", int((s_in.lab_result == 'p<0.05 before correction only').sum()), ""],
        ["source_significant_no_difference", int((s_in.lab_result == 'no difference found').sum()), ""],
        ["lab_differs_total", len(lab_diff), ""],
        ["lab_differs_also_source_flag", int((lab_diff.source_flag == "significant").sum()), ""],
        ["lab_differs_source_not_significant", "; ".join(f"{r.item} × {r.line}" for r in lab_diff[lab_diff.source_flag != "significant"].itertuples()) or "none", ""],
        ["survival_by_gate", "; ".join(f"{k} {v}" for k, v in by_gate.items()), "surviving / source-flagged, testable"],
        ["survival_by_line", "; ".join(f"{k} {v}" for k, v in by_line.items()), ""],
        ["flags_in_lines_with_small_groups", len(small), f"survive {int((small.lab_result == 'differs (BH)').sum())}"],
        ["flags_in_lines_without_small_groups", len(s_in) - len(small), f"survive {surv - int((small.lab_result == 'differs (BH)').sum())}"],
    ])

    # ---- visual: per line, stacked counts of source-flagged pairs by their corrected result; markers for lab-only differences
    lc.setup_plot()
    fig, ax = plt.subplots(figsize=(11.6, 5.6))
    lines = s.line.value_counts().index.tolist()
    sty = {"differs (BH)": (lc.C1, ""), "p<0.05 before correction only": ("white", "///"), "no difference found": ("white", ""),
           "not in the corrected map": ("#e0e0e0", "..")}
    left = [0] * len(lines)
    for res in LAB_ORDER:
        vals = [int(((s.line == ln) & (s.lab_result == res)).sum()) for ln in lines]
        fc, h = sty[res]
        ax.barh(range(len(lines)), vals, left=left, color=fc, hatch=h, edgecolor=lc.INK, lw=0.7, label=f"source flag → {res}")
        for i, (v, l0) in enumerate(zip(vals, left)):
            if v:
                ax.text(l0 + v / 2, i, str(v), ha="center", va="center", fontsize=8, color="white" if res == "differs (BH)" else lc.INK)
        left = [a + b for a, b in zip(left, vals)]
    for i, ln in enumerate(lines):
        k = int(((lab_diff.line == ln) & (lab_diff.source_flag != "significant")).sum())
        nsmall = int(out[out.line == ln].small_groups_in_line.iloc[0])
        ax.text(left[i] + 0.4, i, (f"+{k} corrected-only" if k else "") + (f"  ({nsmall} group(s) n<25 in source)" if nsmall else ""), va="center", fontsize=7.8, color=lc.MUTED)
    ax.set_yticks(range(len(lines)))
    ax.set_yticklabels(lines, fontsize=8.5)
    ax.invert_yaxis()
    ax.set_xlabel("Item × line pairs flagged significant in the source tables")
    ax.set_xlim(0, max(left) * 1.6)
    ax.legend(loc="lower right", fontsize=8, frameon=False)
    ax.grid(axis="x", color=lc.GRID, lw=0.6)
    ax.set_title(f"The source flags {len(s)} group differences; {surv} of the {len(s_in)} testable ones survive correction — and the corrected view finds "
                 f"{len(lab_diff) - int((lab_diff.source_flag == 'significant').sum())} the source did not flag", loc="left", fontsize=10)
    lc.footer(fig, f"{OID} · IS02 source significance flags (SRC-002 comments, 02_data_inventory/significance.csv) mirrored against L20261204-08 (chi-square, "
              "non-overlapping groups n >= 25, expected counts >= 5, Benjamini–Hochberg over 550) · the source's own test and group sizes are MISSING · "
              "'not in the corrected map' = several-answer items (Q1, Q7, Q11, Q15), proposal P20261204-01")
    lc.save(fig, f"{OID}_flags_mirror.svg")
    print(ct.to_string())
    print(by_gate.to_string())
    print(by_line.to_string())


if __name__ == "__main__":
    main()
