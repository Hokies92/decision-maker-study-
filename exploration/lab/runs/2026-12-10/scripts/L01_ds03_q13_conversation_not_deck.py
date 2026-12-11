#!/usr/bin/env python3
"""L20261210-01 — DS03 top-box and top-two-box share on Q13: is a meeting that is NOT a performance ("structured as a
conversation, not a PowerPoint presentation") something that sets a vendor apart, or only something expected — and where
does it rank among the nine meeting qualities, for all 319 and in every kind of decision-maker?

Method: DS03 Top-box and top-two-box share (Dillman, Smyth & Christian 2014). Engine combinations DS03:Q13_1 … DS03:Q13_9
(valid.csv). Scale SC-DIFF3: 1 Not important · 2 Important, but not a differentiator · 3 Important, and a differentiator.
Top box = 'Important, and a differentiator'; top two = important at all. Both cut-points reported (the cut is a choice).
Items of one question share stem, scale and base (R11): ranked within one group only; a gap between two items is called
separated only beyond 1.96 × the worst-case SE for two shares from the same people (lab_common.bound_check). Groups are
described side by side, never tested against each other. Q13_10 'Other' is not ranked.
Vantage (INFERRED): PT23 says what the salesperson performs ranks last (Q7 conversation, Q11 demo). Q13_1 is the inverse
item — the meeting that refuses the deck. This reads it from the Vision gate. No respondent is given a level or stakeholder.
Writes outputs/L20261210-01_q13_by_group.csv, _q13_boxes.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-10/scripts/L01_ds03_q13_conversation_not_deck.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261210-01"
ITEMS = [f"Q13_{i}" for i in range(1, 10)]
FOCUS = "Q13_1"


def main():
    gp = lc.gate_profile()
    coh = lc.cohorts()
    qm = lc.question_map()
    groups = [lc.ALL] + [c for d in lc.exclusive_dims() for c in coh.index if coh.loc[c, "dimension_id"] == d and lc.usable(c, coh)]
    rows = []
    for g in groups:
        n = int(coh.loc[g, "n_i"])
        for it in ITEMS:
            q = gp[(gp["item"] == it) & (gp.cohort == g)].dropna(subset=["o"]).set_index("o").share_f
            if q.empty:
                continue
            top, mid, low = float(q.get(3.0, 0)), float(q.get(2.0, 0)), float(q.get(1.0, 0))
            rows.append({"cohort": g, "group": lc.label(g, coh), "dimension": coh.loc[g, "dimension_id"], "n": n, "item": it,
                         "item_text_VERBATIM": lc.item_text(it, qm), "differentiator_topbox": round(top, 4),
                         "important_top2": round(top + mid, 4), "not_important": round(low, 4), "combo_id": f"DS03:{it}"})
    D = pd.DataFrame(rows)
    D["rank_topbox"] = D.groupby("cohort").differentiator_topbox.rank(ascending=False, method="min").astype(int)
    D["rank_top2"] = D.groupby("cohort").important_top2.rank(ascending=False, method="min").astype(int)
    # separation of the focus item from the item just above / below it, per group, by the worst-case bound
    sep = []
    for g, d in D.groupby("cohort", sort=False):
        d = d.set_index("item")
        n = int(d.n.iloc[0])
        f = d.loc[FOCUS, "differentiator_topbox"]
        above = [i for i in ITEMS if d.loc[i, "differentiator_topbox"] > f]
        below = [i for i in ITEMS if d.loc[i, "differentiator_topbox"] < f]
        sep_above = [i for i in above if lc.bound_check(d.loc[i, "differentiator_topbox"], f, n)[2]]
        sep_below = [i for i in below if lc.bound_check(d.loc[i, "differentiator_topbox"], f, n)[2]]
        sep.append({"cohort": g, "items_above_focus": len(above), "items_above_focus_separated": len(sep_above),
                    "items_below_focus": len(below), "items_below_focus_separated": len(sep_below)})
    D = D.merge(pd.DataFrame(sep), on="cohort")
    lc.write_csv(D, f"{OID}_q13_by_group.csv")

    A = D[D.cohort == lc.ALL].set_index("item")
    G = D[D.cohort != lc.ALL]
    gf = G[G["item"] == FOCUS]
    ng = gf.cohort.nunique()
    order_top = A.sort_values("differentiator_topbox", ascending=False)
    order_t2 = A.sort_values("important_top2", ascending=False)
    lead_by_group = G.loc[G.groupby("cohort").differentiator_topbox.idxmax()]["item"].value_counts()
    fa = A.loc[FOCUS]
    lc.write_summary(OID, [
        ["all_topbox", "; ".join(f"{i} {r.differentiator_topbox:.3f}" for i, r in order_top.iterrows()), "share 'Important, and a differentiator', all 319, high to low"],
        ["all_top2", "; ".join(f"{i} {r.important_top2:.3f}" for i, r in order_t2.iterrows()), "share important at all, all 319, high to low"],
        ["focus_all_rank_topbox", int(fa.rank_topbox), f"{FOCUS} differentiator share {fa.differentiator_topbox:.3f}; {int(fa.items_above_focus_separated)} of "
         f"{int(fa.items_above_focus)} items above it separated beyond the worst-case SE; {int(fa.items_below_focus_separated)} of {int(fa.items_below_focus)} below it separated"],
        ["focus_all_rank_top2", int(fa.rank_top2), f"{FOCUS} important at all {fa.important_top2:.3f}"],
        ["groups_usable", ng, "groups with n >= 25 in non-overlapping, tabulated dimensions"],
        ["focus_rank_topbox_by_group", "; ".join(f"rank {k}: {v}" for k, v in gf.rank_topbox.value_counts().sort_index().items()), "rank of Q13_1 by differentiator share, count of groups"],
        ["focus_rank_top2_by_group", "; ".join(f"rank {k}: {v}" for k, v in gf.rank_top2.value_counts().sort_index().items()), "rank of Q13_1 by important-at-all share, count of groups"],
        ["groups_focus_top3_topbox", int((gf.rank_topbox <= 3).sum()), "groups where Q13_1 is among the three most-often differentiating items"],
        ["groups_focus_last3_top2", int((gf.rank_top2 >= 7).sum()), "groups where Q13_1 is among the three least-often important items"],
        ["focus_topbox_range", f"{gf.differentiator_topbox.min():.3f} to {gf.differentiator_topbox.max():.3f}",
         f"min {gf.loc[gf.differentiator_topbox.idxmin(), 'group']}; max {gf.loc[gf.differentiator_topbox.idxmax(), 'group']}"],
        ["leader_topbox_by_group", "; ".join(f"{k} {v}" for k, v in lead_by_group.items()), "item most often called a differentiator, count of groups"],
        ["groups_focus_separated_below_any", int((gf.items_above_focus_separated > 0).sum()), "groups where at least one item is a differentiator more often than Q13_1 beyond the worst-case SE"],
        ["groups_focus_separated_above_any", int((gf.items_below_focus_separated > 0).sum()), "groups where Q13_1 is a differentiator more often than at least one item beyond the worst-case SE"],
    ])

    # ---- visual: all 319, both cut-points, dot plot; focus item marked
    lc.setup_plot()
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(16, 7.2), gridspec_kw={"width_ratios": [1.25, 1], "wspace": 0.72})
    o = order_top.index.tolist()[::-1]
    y = np.arange(len(o))
    a1.hlines(y, A.loc[o, "differentiator_topbox"], A.loc[o, "important_top2"], color=lc.GRID, lw=3)
    a1.scatter(A.loc[o, "differentiator_topbox"], y, marker="D", s=46, color=lc.C1, label="Important, and a differentiator (top box)", zorder=3)
    a1.scatter(A.loc[o, "important_top2"], y, marker="o", s=46, facecolor="white", edgecolor=lc.C2, lw=1.6, label="Important at all (top two)", zorder=3)
    for yi, it in zip(y, o):
        a1.text(A.loc[it, "differentiator_topbox"] - 0.012, yi + 0.18, f"{A.loc[it, 'differentiator_topbox'] * 100:.0f}%", ha="right", fontsize=8, color=lc.C1)
        a1.text(A.loc[it, "important_top2"] + 0.012, yi + 0.18, f"{A.loc[it, 'important_top2'] * 100:.0f}%", ha="left", fontsize=8, color=lc.C2)
    a1.set_yticks(y)
    a1.set_yticklabels([("▶ " if it == FOCUS else "") + f"{it} {lc.short(lc.item_text(it, qm), 54)}" for it in o], fontsize=8.6)
    for t, it in zip(a1.get_yticklabels(), o):
        if it == FOCUS:
            t.set_fontweight("bold")
    a1.set_xlim(0, 1.08)
    a1.set_xlabel("Share of all 319")
    a1.grid(axis="x", color=lc.GRID, lw=0.6)
    a1.legend(loc="upper center", bbox_to_anchor=(0.5, -0.1), ncol=2, fontsize=8, frameon=False)
    a1.set_title("All 319: nine qualities of a meeting, ordered by how often each sets a vendor apart", loc="left", fontsize=10)
    # right: rank of Q13_1 by differentiator share, in every group
    gfs = gf.sort_values(["rank_topbox", "differentiator_topbox"], ascending=[True, False])
    yy = np.arange(len(gfs))
    a2.scatter(gfs.rank_topbox, yy, marker="D", s=26, color=lc.C1, label="rank as a differentiator")
    a2.scatter(gfs.rank_top2 + 0.18, yy, marker="o", s=22, facecolor="white", edgecolor=lc.C2, lw=1.2, label="rank as important at all")
    a2.set_yticks(yy)
    a2.set_yticklabels([lc.short(lc.label(c, coh), 44) for c in gfs.cohort], fontsize=6.6)
    a2.set_xticks(range(1, 10))
    a2.set_xlim(0.5, 9.7)
    a2.invert_yaxis()
    a2.set_xlabel("Rank of Q13_1 among nine items (1 = most often)")
    a2.grid(axis="x", color=lc.GRID, lw=0.6)
    a2.legend(loc="upper center", bbox_to_anchor=(0.5, -0.1), ncol=2, fontsize=7.5, frameon=False)
    a2.set_title(f"Q13_1 in each of {ng} groups (n >= 25)", loc="left", fontsize=10)
    fig.suptitle("Q13 'How important and differentiating are the following for a meeting with a vendor sales person?' — Q13_1 'Is structured as a "
                 "conversation, not a PowerPoint presentation.'", x=0.01, ha="left", fontsize=10.5, y=1.02)
    lc.footer(fig, f"{OID} · DS03 top-box / top-two-box (Dillman et al. 2014) · data outputs/{OID}_q13_by_group.csv · items of one question compared within a group only, "
              "beyond the worst-case SE; groups side by side, not tested (R05, R06, R11) · groups share people across dimensions · valued side only (what would matter in a meeting), "
              "not what meetings deliver · readings INFERRED", y=-0.07)
    lc.save(fig, f"{OID}_q13_boxes.svg")
    print(A[["differentiator_topbox", "important_top2", "rank_topbox", "rank_top2"]])
    print(gf[["group", "differentiator_topbox", "rank_topbox", "rank_top2"]].to_string())


if __name__ == "__main__":
    main()
