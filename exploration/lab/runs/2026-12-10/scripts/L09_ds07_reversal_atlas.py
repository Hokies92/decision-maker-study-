#!/usr/bin/env python3
"""L20261210-09 — DS07 reversal atlas: for every pair of items that the whole sample puts in a clear order (A above B beyond
the worst-case standard error), is there any segment of decision-makers that sees it the other way round — B above A, also
beyond the worst-case standard error? Where the average is a fixed vantage, this looks for the segments it hides.

Method: DS07 Difference between two items of the same question (Agresti 2013), applied to every item pair of ten questions and
every usable group, then searched as a whole (holistic lane). One binary measure per question, each from a valid DS07 field
family (valid.csv): Q1 chosen; Q3 'Frequently' (topbox); Q4 'Frequently' (topbox); Q7 chosen; Q8 'Frequently' (topbox); Q11
chosen; Q12 'Agree' or 'Strongly agree' (top2); Q13 'Important, and a differentiator'; Q15 chosen; Q19 'Very' or 'Somewhat
important' (top2; SC-IMPORT4 runs high → low). 'Other' and 'Don't know' items are left out. Items of one question share stem,
scale and base (R11); differences are computed within one group only (never across questions, R01). A pair is ORDERED when
the all-319 difference exceeds 1.96 × the worst-case SE (lab_common.bound_check); a group REVERSES it when its own difference
has the opposite sign and also exceeds 1.96 × its worst-case SE; a group TIES it when the sign flips but within the bound.
Groups: n >= 25 in non-overlapping, tabulated dimensions (39). Many looks: the worst-case bound is conservative per look but
not corrected for the number of looks; a robust reversal is a lead to read, not a finding.
No respondent is given a role level or stakeholder type.
Writes outputs/L20261210-09_pairs.csv, _reversals.csv, _atlas.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-10/scripts/L09_ds07_reversal_atlas.py
"""
import itertools
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261210-09"
# question: (items, measure, options counted, suffix of the DS07 field family)
SETS = {
    "Q1": ([f"Q1_{i}" for i in range(1, 11)], "chosen", None, ""),
    "Q3": ([f"Q3_{i}" for i in range(1, 7)], "'Frequently'", [4.0], "__topbox"),
    "Q4": ([f"Q4_{i}" for i in range(1, 5)], "'Frequently'", [4.0], "__topbox"),
    "Q7": ([f"Q7_{i}" for i in range(1, 8)], "chosen", None, ""),
    "Q8": ([f"Q8_{i}" for i in range(1, 8)], "'Frequently'", [4.0], "__topbox"),
    "Q11": ([f"Q11_{i}" for i in range(1, 7)], "chosen", None, ""),
    "Q12": ([f"Q12_{i}" for i in range(1, 10)], "agree or strongly agree", [3.0, 4.0], "__top2"),
    "Q13": ([f"Q13_{i}" for i in range(1, 10)], "'Important, and a differentiator'", [3.0], "__differentiator"),
    "Q15": ([f"Q15_{i}" for i in range(1, 7)], "chosen", None, ""),
    "Q19": (["Q19_1", "Q19_2", "Q19_3", "Q19_5", "Q19_6"], "very or somewhat important", [1.0, 2.0], "__top2"),
}


def measure(gp, item, cid, opts):
    r = gp[(gp["item"] == item) & (gp.cohort == cid)]
    if opts is None:
        return float(r.share_f.iloc[0])
    return float(r[r.o.isin(opts)].share_f.sum())


def main():
    gp = lc.gate_profile()
    coh = lc.cohorts()
    qm = lc.question_map()
    valid = set(lc.rd("06_visualization/inventory/valid.csv").combo_id)
    groups = [c for d in lc.exclusive_dims() for c in coh.index if coh.loc[c, "dimension_id"] == d and lc.usable(c, coh)]
    M = {}
    for q, (items, _, opts, _) in SETS.items():
        for it in items:
            for g in [lc.ALL] + groups:
                M[(it, g)] = measure(gp, it, g, opts)
    prow, rrow = [], []
    for q, (items, meas, opts, suf) in SETS.items():
        for a, b in itertools.combinations(items, 2):
            combo = f"DS07:{a}{suf}+{b}{suf}"
            if combo not in valid:
                combo_b = f"DS07:{b}{suf}+{a}{suf}"
                combo = combo_b if combo_b in valid else combo + " (NOT IN valid.csv)"
            pa, pb = M[(a, lc.ALL)], M[(b, lc.ALL)]
            hi, lo = (a, b) if pa >= pb else (b, a)
            d, se, ordered = lc.bound_check(M[(hi, lc.ALL)], M[(lo, lc.ALL)], 319)
            rev, tie = [], []
            for g in groups:
                n = int(coh.loc[g, "n_i"])
                dg = M[(hi, g)] - M[(lo, g)]
                _, seg, sep = lc.bound_check(M[(hi, g)], M[(lo, g)], n)
                if dg < 0 and sep:
                    rev.append(g)
                elif dg < 0:
                    tie.append(g)
            prow.append({"question": q, "measure": meas, "item_high_all": hi, "item_low_all": lo, "share_high_all": round(M[(hi, lc.ALL)], 4),
                         "share_low_all": round(M[(lo, lc.ALL)], 4), "difference_pts_all": round(d * 100, 1), "worst_case_se_pts_all": round(se * 100, 1),
                         "ordered_all": ordered, "groups_reversed_separated": len(rev), "groups_flipped_within_bound": len(tie),
                         "groups_reversed": "; ".join(lc.label(g, coh) for g in rev), "combo_id": combo})
            for g in rev:
                rrow.append({"question": q, "item_high_all": hi, "item_low_all": lo, "item_high_text_VERBATIM": lc.item_text(hi, qm), "item_low_text_VERBATIM": lc.item_text(lo, qm),
                             "cohort": g, "group": lc.label(g, coh), "n": int(coh.loc[g, "n_i"]), "share_high_all_in_group": round(M[(hi, g)], 4),
                             "share_low_all_in_group": round(M[(lo, g)], 4), "ordered_all": ordered})
    P = pd.DataFrame(prow)
    R = pd.DataFrame(rrow, columns=["question", "item_high_all", "item_low_all", "item_high_text_VERBATIM", "item_low_text_VERBATIM", "cohort", "group", "n",
                                    "share_high_all_in_group", "share_low_all_in_group", "ordered_all"])
    lc.write_csv(P, f"{OID}_pairs.csv")
    lc.write_csv(R, f"{OID}_reversals.csv")
    O = P[P.ordered_all]
    looks = len(O) * len(groups)
    byq = P.groupby("question", sort=False).agg(pairs=("ordered_all", "size"), ordered=("ordered_all", "sum"))
    byq["ordered_with_flip"] = O.groupby("question").apply(lambda d: int(((d.groups_flipped_within_bound + d.groups_reversed_separated) > 0).sum())).reindex(byq.index).fillna(0).astype(int)
    byq["ordered_with_reversal"] = O.groupby("question").apply(lambda d: int((d.groups_reversed_separated > 0).sum())).reindex(byq.index).fillna(0).astype(int)
    Ro = R[R.ordered_all]
    rg = Ro.group.value_counts()
    lc.write_summary(OID, [
        ["pairs", len(P), f"{len(SETS)} questions; within-question item pairs, substantive items only"],
        ["pairs_ordered_all", int(P.ordered_all.sum()), "all-319 difference beyond 1.96 × worst-case SE"],
        ["looks", looks, f"ordered pairs × {len(groups)} groups"],
        ["ordered_pairs_with_robust_reversal", int((O.groups_reversed_separated > 0).sum()), f"of {len(O)} ordered pairs"],
        ["robust_reversals", len(Ro), f"group × ordered-pair cells reversed beyond the bound, of {looks} looks"],
        ["ordered_pairs_with_any_flip", int(((O.groups_flipped_within_bound + O.groups_reversed_separated) > 0).sum()), "at least one group with the sign flipped (within or beyond the bound)"],
        ["flips_within_bound", int(O.groups_flipped_within_bound.sum()), "group × ordered-pair cells flipped but within the bound"],
        ["by_question", "; ".join(f"{q} ordered {int(r.ordered)} of {int(r.pairs)}, flipped in some group {int(r.ordered_with_flip)}, reversed beyond the bound {int(r.ordered_with_reversal)}" for q, r in byq.iterrows()), ""],
        ["reversals_list", "; ".join(f"{r.group}: {r.item_low_all} above {r.item_high_all} ({r.share_low_all_in_group * 100:.0f}% vs {r.share_high_all_in_group * 100:.0f}%)"
                                     for r in Ro.itertuples()) or "none", "robust reversals of an ordered pair"],
        ["reversing_groups", "; ".join(f"{k} {v}" for k, v in rg.items()) or "none", "groups with at least one robust reversal"],
        ["unordered_pairs", int((~P.ordered_all).sum()), "pairs the whole sample does not separate (not searched for reversals)"],
    ])

    # ---- visual: per question, ordered pairs as a strip; each pair a column of 39 cells: ■ reversed beyond bound, ▫ flipped within bound, blank same order
    lc.setup_plot()
    fig, ax = plt.subplots(figsize=(17, 8.6))
    x = 0
    xt, xl, bounds = [], [], []
    for q in SETS:
        sub = O[O.question == q].sort_values("difference_pts_all", ascending=False)
        start = x
        for r in sub.itertuples():
            rev = set(r.groups_reversed.split("; ")) if r.groups_reversed else set()
            for yi, g in enumerate(groups):
                lbl = lc.label(g, coh)
                n = int(coh.loc[g, "n_i"])
                dg = M[(r.item_high_all, g)] - M[(r.item_low_all, g)]
                if lbl in rev:
                    ax.add_patch(plt.Rectangle((x - 0.45, yi - 0.45), 0.9, 0.9, color=lc.C2))
                elif dg < 0:
                    ax.add_patch(plt.Rectangle((x - 0.35, yi - 0.35), 0.7, 0.7, fill=False, ec=lc.C1, lw=0.9))
            x += 1
        if x > start:
            xt.append((start + x - 1) / 2)
            xl.append(f"{q}\n{len(sub)} pairs")
            bounds.append(x - 0.5)
        x += 0.6
    for b in bounds[:-1]:
        ax.axvline(b + 0.3, color=lc.GRID, lw=0.8)
    ax.set_xlim(-1, x)
    ax.set_ylim(len(groups) - 0.5, -0.5)
    ax.set_yticks(range(len(groups)))
    ax.set_yticklabels([lc.short(lc.label(g, coh), 48) for g in groups], fontsize=6.8)
    ax.set_xticks(xt)
    ax.set_xticklabels(xl, fontsize=8)
    ax.xaxis.tick_top()
    ax.set_title(f"Reversal atlas: {len(O)} item pairs the whole sample puts in a clear order (columns, largest gap first) × {len(groups)} segments (rows). "
                 f"■ the segment reverses it beyond the worst-case SE ({len(Ro)} of {looks} looks); □ the sign flips within the bound", loc="left", fontsize=9.6, pad=30)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.tick_params(length=0)
    lc.footer(fig, f"{OID} · DS07 difference between two items of the same question (Agresti 2013), searched across questions and segments · data outputs/{OID}_pairs.csv, "
              f"outputs/{OID}_reversals.csv · within one question and one group only (R01, R11); worst-case SE per look, not corrected for {looks} looks · groups share people across "
              "dimensions · readings INFERRED", y=0.02)
    lc.save(fig, f"{OID}_atlas.svg")
    print(byq.to_string())
    print(Ro[["group", "item_high_all", "item_low_all", "share_high_all_in_group", "share_low_all_in_group"]].to_string())
    print(P[P.combo_id.str.contains("NOT")].combo_id.tolist())


if __name__ == "__main__":
    main()
