#!/usr/bin/env python3
"""L20261209-02 — DS07 difference between two items of one question, as a mirror across the org chart: which referral makes a
decision-maker start a meeting themselves — one from above or one from below, one from inside the company or one from outside?

Question: Q4 'How often do you initiate a meeting after the following types of referrals?' (VERBATIM; Never / Rarely / Occasionally /
Frequently). The vendor's word is one word, 'referral' or 'warm intro' (lexicon L07, INFERRED); the decision-maker's answer splits it
by where the referral comes from. Two mirrors, fixed before reading the shares:
    up vs down the org chart     Q4_4 'Referral from a superior' vs Q4_3 'Referral from a subordinate'
    inside vs outside the company Q4_1 'Referral from a colleague in the company' vs Q4_2 'Referral from a colleague outside of the company'
Each mirror at two cut-points of the decision-maker's own scale: 'Frequently' (top box) and 'Occasionally or frequently' (top two).
Rotation: every usable group (n >= 25) of every non-overlapping dimension, so the mirror is seen from the top of the org chart
(C-level) to the bottom (manager) — the line along which 'superior' and 'subordinate' change meaning.
Method: DS07 difference between two items of the same question (register method; Agresti 2013). Both items share stem, scale and base
(R11), so the difference is computed — only within one group, only between items of Q4 — and called separated only beyond 1.96 ×
the worst-case standard error for two shares from the same people (bound_check; 2026-12-03 review standard). Groups are described
side by side, not tested against each other (they share people across dimensions).
Combinations (valid.csv): DS07:Q4_3__topbox+Q4_4__topbox, DS07:Q4_3__top2+Q4_4__top2, DS07:Q4_1__topbox+Q4_2__topbox,
DS07:Q4_1__top2+Q4_2__top2.
Writes outputs/L20261209-02_q4_mirror.csv, outputs/L20261209-02_q4_mirror.svg, outputs/L20261209-02_summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-09/scripts/L02_ds07_q4_referral_mirror.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261209-02"
MIRRORS = {"up_down": ("Q4_4", "Q4_3", "superior", "subordinate"), "in_out": ("Q4_1", "Q4_2", "colleague inside", "colleague outside")}
CUTS = {"topbox": [4.0], "top2": [3.0, 4.0]}
LEVEL_ORDER = ["C-LEVEL-C-LEVEL", "C-LEVEL-VICE-PRESIDENT", "C-LEVEL-DIRECTOR", "C-LEVEL-MANAGER"]


def cut_share(gp, it, c, opts):
    q = gp[(gp["item"] == it) & (gp.cohort == c)].dropna(subset=["o"])
    return float(q[q.o.isin(opts)].share_f.sum())


def main():
    gp, coh, dims = lc.gate_profile(), lc.cohorts(), lc.dimensions()
    groups = [(lc.ALL, "ALL")] + [(c, d) for d in lc.exclusive_dims() for c in coh.index[coh.dimension_id == d]]
    rows = []
    for c, d in groups:
        n = int(coh.loc[c, "n_i"])
        for m, (a, b, la, lb) in MIRRORS.items():
            for cut, opts in CUTS.items():
                pa, pb = cut_share(gp, a, c, opts), cut_share(gp, b, c, opts)
                dd, se, rob = lc.bound_check(pa, pb, n)
                rows.append({"cohort": c, "dimension": d, "dimension_name": "All respondents" if d == "ALL" else dims.loc[d, "name"],
                             "group": lc.label(c, coh, dims, short=True), "n": n, "usable": n >= lc.MIN_N, "mirror": m, "cut": cut,
                             "combo_id": f"DS07:{b}__{cut}+{a}__{cut}" if m == "up_down" else f"DS07:{a}__{cut}+{b}__{cut}",
                             "item_a": a, "item_a_label": la, "share_a": round(pa, 4), "item_b": b, "item_b_label": lb, "share_b": round(pb, 4),
                             "diff_a_minus_b_pts": round((pa - pb) * 100, 1), "worst_case_se_pts": round(se * 100, 1),
                             "separated": bool(rob), "direction": ("a above b" if pa > pb else "b above a") if rob else "not separated"})
    D = pd.DataFrame(rows)
    lc.write_csv(D, f"{OID}_q4_mirror.csv")

    U = D[D.usable & (D.dimension != "ALL")]
    A = D[D.dimension == "ALL"].set_index(["mirror", "cut"])
    ng = U.cohort.nunique()

    def tally(m, cut):
        x = U[(U.mirror == m) & (U.cut == cut)]
        return (int((x.direction == "a above b").sum()), int((x.direction == "b above a").sum()), int((x.direction == "not separated").sum()))

    lv = D[(D.cohort.isin(LEVEL_ORDER)) & (D.mirror == "up_down") & (D.cut == "topbox")].set_index("cohort").loc[LEVEL_ORDER]
    rows_s = [["groups_usable", ng, "n >= 25, non-overlapping dimensions (All respondents reported separately)"]]
    for m in MIRRORS:
        for cut in CUTS:
            r = A.loc[(m, cut)]
            up, dn, ns = tally(m, cut)
            rows_s.append([f"all_{m}_{cut}", f"{r.item_a} {r.share_a:.3f} vs {r.item_b} {r.share_b:.3f}",
                           f"difference {r.diff_a_minus_b_pts:+.1f} pts, worst-case SE {r.worst_case_se_pts:.1f} pts, {r.direction} (a = {r.item_a_label}, b = {r.item_b_label})"])
            rows_s.append([f"groups_{m}_{cut}", f"a above b {up}; b above a {dn}; not separated {ns}", f"of {ng} usable groups"])
    rows_s.append(["levels_up_down_topbox", "; ".join(f"{lc.label(c, coh, dims, short=True)} {r.share_a:.3f} vs {r.share_b:.3f} ({r.direction})" for c, r in lv.iterrows()),
                   "superior vs subordinate, 'Frequently', Level — combined (top of the org chart first)"])
    rmax = U[(U.mirror == "up_down") & (U.cut == "topbox")].sort_values("diff_a_minus_b_pts")
    rows_s.append(["up_down_topbox_range", f"{rmax.diff_a_minus_b_pts.min():+.1f} to {rmax.diff_a_minus_b_pts.max():+.1f} pts",
                   f"smallest: {rmax.iloc[0].group} ({rmax.iloc[0].dimension_name}); largest: {rmax.iloc[-1].group} ({rmax.iloc[-1].dimension_name})"])
    lc.write_summary(OID, rows_s)

    # ---- visual: two panels (the two mirrors), 'Frequently' as dumbbells, one row per group
    lc.setup_plot()
    P = pd.concat([D[D.dimension == "ALL"], U])
    order = list(dict.fromkeys(P.cohort))
    fig, axes = plt.subplots(1, 2, figsize=(14, 13), sharey=True)
    for ax, (m, (a, b, la, lb)) in zip(axes, MIRRORS.items()):
        x = P[(P.mirror == m) & (P.cut == "topbox")].set_index("cohort").loc[order].reset_index()
        for i, r in x.iterrows():
            ax.plot([r.share_a * 100, r.share_b * 100], [i, i], color=lc.GRID, lw=2, zorder=0)
            ax.plot(r.share_a * 100, i, "o", color=lc.C1, ms=6.5)
            ax.plot(r.share_b * 100, i, "s", color=lc.C2, mfc="white", mew=1.6, ms=6)
            tag = {"a above b": f"{la} ▲", "b above a": f"{lb} ▲", "not separated": "–"}[r.direction]
            ax.text(76, i, tag, va="center", fontsize=7.2, fontweight="bold" if r.direction != "not separated" else "normal",
                    color=lc.INK if r.direction != "not separated" else lc.MUTED)
        ax.set_xlim(0, 96)
        ax.set_xticks(range(0, 71, 10))
        ax.axvline(74, color=lc.INK, lw=0.4)
        ax.grid(axis="x", color=lc.GRID, lw=0.5)
        ax.set_xlabel("% who 'Frequently' initiate a meeting after the referral")
        ax.plot([], [], "o", color=lc.C1, label=f"{a} referral from a {la}")
        ax.plot([], [], "s", color=lc.C2, mfc="white", mew=1.6, label=f"{b} referral from a {lb}")
        ax.legend(loc="lower left", bbox_to_anchor=(0, 1.0), fontsize=8, frameon=False)
        ax.set_title({"up_down": "Up vs down the org chart", "in_out": "Inside vs outside the company"}[m], loc="left", fontsize=10, pad=34)
    xr = P[(P.mirror == "up_down") & (P.cut == "topbox")].set_index("cohort").loc[order].reset_index()
    axes[0].set_yticks(range(len(xr)))
    axes[0].set_yticklabels([("All respondents" if r.dimension == "ALL" else f"{lc.short(r.group, 30)} · {lc.short(r.dimension_name, 30)}") + f" (n {r.n})"
                             for r in xr.itertuples()], fontsize=7.4)
    axes[0].invert_yaxis()
    ud = tally("up_down", "topbox")
    io = tally("in_out", "topbox")
    fig.suptitle(f"Q4 'How often do you initiate a meeting after the following types of referrals?' — 'Frequently': a superior's referral above a subordinate's in "
                 f"{ud[0]} of {ng} groups;\na colleague inside the company above one outside in {io[0]} of {ng} (beyond the worst-case SE; ▲ marks the side that is higher)",
                 x=0.01, ha="left", fontsize=10)
    lc.footer(fig, f"{OID} · DS07 difference between two items of one question (Agresti 2013) · separated = beyond 1.96 × the worst-case SE for two shares from the same people · "
              "the top-two cut ('Occasionally or frequently') is in the data file · groups n >= 25 of non-overlapping dimensions, described side by side, not tested "
              "against each other · counts are shares of the published group tables", y=0.005)
    fig.tight_layout(rect=(0, 0.02, 1, 0.95))
    lc.save(fig, f"{OID}_q4_mirror.svg")
    print(pd.read_csv(lc.OUT / f"{OID}_summary.csv")[["metric", "value"]].to_string())


if __name__ == "__main__":
    main()
