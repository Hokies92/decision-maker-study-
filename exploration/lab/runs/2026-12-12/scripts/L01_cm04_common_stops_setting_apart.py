#!/usr/bin/env python3
"""L20261212-01 — CM04 Correlation of two measures across groups: where salespeople more often arrive knowing the decision-maker's
business, do fewer decision-makers call a meeting about their business problems a differentiator?

Lead from 2026-12-11 (report, 'Where to look next'): at C-level salespeople most often arrive knowing the business, and C-level is
among the least likely to call it a differentiator — perhaps what is common stops setting anyone apart.
Method: CM04 (method_register.csv; Spearman 1904; Robinson 1950 on ecological correlation). Engine combinations (valid.csv):
CM04:Q8_3__topbox+Q13_3__differentiator (main) and CM04:Q8_1__topbox+Q13_3__differentiator (contrast: their own products).
Units: the 39 published groups with n >= 25 in the 11 non-overlapping, tabulated dimensions. Groups share respondents across
dimensions, so the 39 points are not independent: the p-value comes from a restricted permutation (groups relabelled only within
their own dimension, 9,999 seeded draws; Anderson & ter Braak 2003), and each dimension's own correlation is shown beside it.
Rules: R07 — this describes groups, not people (ecological); R01/R11 — Q8 and Q13 are different questions: never subtracted or put
on one axis; each keeps its own axis. No respondent is given a level or stakeholder type.
Writes outputs/L20261212-01_groups.csv, _by_dimension.csv, _scatter.svg, _summary.csv.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.stats import spearmanr  # noqa: E402

OID = "L20261212-01"
PERMS = 9999
PAIRS = [("Q8_3", 4.0, "Q13_3", 3.0, "CM04:Q8_3__topbox+Q13_3__differentiator"),
         ("Q8_1", 4.0, "Q13_3", 3.0, "CM04:Q8_1__topbox+Q13_3__differentiator")]
MARK = ["o", "s", "^", "D", "v", "P", "X", "<", ">", "h", "*"]


def share(gp, item, cohort, opt):
    q = gp[(gp["item"] == item) & (gp.cohort == cohort) & (gp.o == opt)]
    return float(q.share_f.iloc[0]) if len(q) else 0.0


def rho(a, b):
    return float(spearmanr(a, b).statistic)


def main():
    gp, coh, dims = lc.gate_profile(), lc.cohorts(), lc.dimensions()
    groups = lc.groups39(coh)
    dimv = np.array([coh.loc[g, "dimension_id"] for g in groups])
    blocks = [np.where(dimv == d)[0] for d in dict.fromkeys(dimv)]
    rows = []
    for g in [lc.ALL] + groups:
        rows.append({"cohort": g, "group": lc.label(g, coh, dims), "dimension": "ALL" if g == lc.ALL else coh.loc[g, "dimension_id"],
                     "n": int(coh.loc[g, "n_i"]) if g != lc.ALL else 319,
                     **{f"{it}_{'frequently' if it.startswith('Q8') else 'differentiator'}": round(share(gp, it, g, o), 4)
                        for it, o in [("Q8_3", 4.0), ("Q8_1", 4.0), ("Q13_3", 3.0)]}})
    G = pd.DataFrame(rows)
    lc.write_csv(G, f"{OID}_groups.csv")
    S = G[G.cohort != lc.ALL].reset_index(drop=True)
    rng = np.random.default_rng(20261212)
    res, bydim = {}, []
    for a, _, b, _, combo in PAIRS:
        xa = S[f"{a}_frequently"].to_numpy()
        yb = S[f"{b}_differentiator"].to_numpy()
        r = rho(xa, yb)
        null = np.empty(PERMS)
        for t in range(PERMS):
            idx = np.arange(len(S))
            for bl in blocks:
                idx[bl] = bl[rng.permutation(len(bl))]
            null[t] = rho(xa, yb[idx])
        p_two = float((np.sum(np.abs(null) >= abs(r) - 1e-12) + 1) / (PERMS + 1))
        p_neg = float((np.sum(null <= r + 1e-12) + 1) / (PERMS + 1))
        res[a] = {"rho": r, "p_two": p_two, "p_neg": p_neg, "null_lo": float(np.quantile(null, 0.025)), "null_hi": float(np.quantile(null, 0.975)),
                  "null_median": float(np.median(null)), "combo": combo}
        for d in dict.fromkeys(dimv):
            m = S[S.dimension == d]
            if len(m) >= 3:
                bydim.append({"pair": f"{a} × {b}", "combo_id": combo, "dimension": d, "dimension_name": dims.loc[d, "name"], "groups": len(m),
                              "spearman": round(rho(m[f"{a}_frequently"], m[f"{b}_differentiator"]), 4)})
            else:
                x0 = m[f"{a}_frequently"].to_numpy()
                y0 = m[f"{b}_differentiator"].to_numpy()
                sign = int(np.sign((x0[1] - x0[0]) * (y0[1] - y0[0]))) if len(m) == 2 else 0
                bydim.append({"pair": f"{a} × {b}", "combo_id": combo, "dimension": d, "dimension_name": dims.loc[d, "name"], "groups": len(m),
                              "spearman": "" if len(m) < 2 else f"two groups: {'same' if sign > 0 else 'opposite' if sign < 0 else 'tied'} direction"})
    B = pd.DataFrame(bydim)
    lc.write_csv(B, f"{OID}_by_dimension.csv")
    b3 = B[(B.pair == "Q8_3 × Q13_3") & (B.groups >= 3)]
    neg3 = int((pd.to_numeric(b3.spearman) < 0).sum())
    b2 = B[(B.pair == "Q8_3 × Q13_3") & (B.groups == 2)]
    opp2 = int(b2.spearman.str.contains("opposite").sum())
    al = G[G.cohort == lc.ALL].iloc[0]
    top_q8 = S.sort_values("Q8_3_frequently", ascending=False).head(3)
    lc.write_summary(OID, [
        ["groups_usable", len(S), "39 groups, n >= 25, 11 non-overlapping dimensions"],
        ["all_319", f"Q8_3 {al.Q8_3_frequently:.3f}; Q8_1 {al.Q8_1_frequently:.3f}; Q13_3 {al.Q13_3_differentiator:.3f}", "share 'Frequently' (Q8); 'Important, and a differentiator' (Q13)"],
        ["rho_q8_3_q13_3", round(res["Q8_3"]["rho"], 4), f"Spearman across 39 groups; restricted-permutation 95% band {res['Q8_3']['null_lo']:.3f} to {res['Q8_3']['null_hi']:.3f}"],
        ["p_q8_3_q13_3", round(res["Q8_3"]["p_two"], 4), f"two-sided, restricted permutation ({PERMS} draws); one-sided (negative) {res['Q8_3']['p_neg']:.4f}"],
        ["rho_q8_1_q13_3", round(res["Q8_1"]["rho"], 4), f"contrast pair; band {res['Q8_1']['null_lo']:.3f} to {res['Q8_1']['null_hi']:.3f}"],
        ["p_q8_1_q13_3", round(res["Q8_1"]["p_two"], 4), f"two-sided; one-sided (negative) {res['Q8_1']['p_neg']:.4f}"],
        ["dimensions_negative", f"{neg3} of {len(b3)}", "dimensions with >= 3 usable groups whose own Spearman (Q8_3 × Q13_3) is below zero"],
        ["two_group_dimensions_opposite", f"{opp2} of {len(b2)}", "two-group dimensions where the group higher on Q8_3 is lower on Q13_3"],
        ["top_q8_3_groups", "; ".join(f"{r.group} Q8_3 {r.Q8_3_frequently:.3f} / Q13_3 {r.Q13_3_differentiator:.3f}" for r in top_q8.itertuples()), "three groups whose salespeople most often arrive knowing the business"],
        ["range_q8_3", f"{S.Q8_3_frequently.min():.3f} to {S.Q8_3_frequently.max():.3f}", ""],
        ["range_q13_3", f"{S.Q13_3_differentiator.min():.3f} to {S.Q13_3_differentiator.max():.3f}", ""],
    ])

    lc.setup_plot()
    fig, axes = plt.subplots(1, 2, figsize=(13, 6.2))
    dlist = list(dict.fromkeys(dimv))
    for ax, (a, _, b, _, combo) in zip(axes, PAIRS):
        for i, d in enumerate(dlist):
            m = S[S.dimension == d]
            ax.scatter(m[f"{a}_frequently"], m[f"{b}_differentiator"], marker=MARK[i % len(MARK)], s=46, facecolor="white" if i % 2 else lc.C1,
                       edgecolor=lc.INK, lw=0.8, label=dims.loc[d, "name"], zorder=3)
        ax.scatter([al[f"{a}_frequently"]], [al[f"{b}_differentiator"]], marker="*", s=220, color=lc.C2, edgecolor=lc.INK, zorder=4, label="All 319")
        for r in S.sort_values(f"{a}_frequently").iloc[[0, 1, -2, -1]].itertuples():
            ax.annotate(lc.short(r.group, 34), (getattr(r, f"{a}_frequently"), r.Q13_3_differentiator), fontsize=7, color=lc.MUTED, xytext=(4, 4), textcoords="offset points")
        rr = res[a]
        ax.set_title(f"{a} 'Frequently' (x) and Q13_3 'differentiator' (y)\nSpearman {rr['rho']:+.2f}; restricted null 95% band {rr['null_lo']:+.2f} to {rr['null_hi']:+.2f}; p {rr['p_two']:.3f}",
                     loc="left", fontsize=9.5)
        ax.set_xlabel(f"{a}: {lc.short(lc.item_text(a), 46)} — share 'Frequently'")
        ax.set_ylabel("Q13_3 'addresses … my business problems'\nshare 'Important, and a differentiator'")
        ax.grid(color=lc.GRID, lw=0.5)
    axes[0].legend(fontsize=7, loc="upper center", bbox_to_anchor=(1.1, -0.13), ncol=6, frameon=False)
    fig.suptitle("Where salespeople arrive knowing the business more often, is it less often what sets a meeting apart? (groups, not people)", x=0.01, y=1.04, ha="left", fontsize=11)
    lc.footer(fig, f"{OID} · CM04 correlation across 39 groups (ecological, R07) · each question on its own axis, never subtracted (R01) · null: groups relabelled within "
              f"their own dimension, {PERMS} seeded draws · data: outputs/{OID}_groups.csv")
    lc.save(fig, f"{OID}_scatter.svg")


if __name__ == "__main__":
    main()
