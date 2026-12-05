#!/usr/bin/env python3
"""L20261204-02 — DS03 top-box and top-two-box share, on the seven Q8 preparation items (Agree): where is the line drawn?

Question: how prepared are salespeople, if the line is drawn where a vendor would draw it ('at least occasionally',
top-two box) and where a decision-maker relies on it ('frequently', top box)? Does the order of the seven items, and
the gap between 'their company and products' and 'my specific business', survive the move of the line?
Combinations (valid.csv, status valid): DS03:Q8_1 … DS03:Q8_7. Same stem, same 4-point frequency scale, same 319 people.
Operation: MIRROR across the scale's cut-point (Dillman et al. 2014: 'the cut-point is a choice; report it'), and
INVERSION of the reading: the vendor's threshold (it happens) against the decision-maker's (I can count on it).
Also shown: the bottom-two share (Never + Rarely) — the experience of absence.
Robustness: differences between two items are called robust only above 1.96 × the worst-case standard error for two
shares from the same people (lab_common.bound_check). Within-group order checked in every usable group of every
non-overlapping dimension (R05, R06); groups across dimensions overlap (R07).
Usage: python3 -I exploration/lab/runs/2026-12-04/scripts/L02_ds03_q8_threshold_mirror.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261204-02"
ITEMS = [f"Q8_{i}" for i in range(1, 8)]


def shares(gp, item, cohort):
    q = gp[(gp["item"] == item) & (gp.cohort == cohort)].set_index("o").share_f
    g = lambda o: float(q.get(o, 0.0))  # noqa: E731
    return g(4.0), g(3.0) + g(4.0), g(1.0) + g(2.0)


def main():
    gp, coh, dims, qm = lc.gate_profile(), lc.cohorts(), lc.dimensions(), lc.question_map()
    rows = []
    for it in ITEMS:
        top, top2, bot2 = shares(gp, it, lc.ALL)
        rows.append({"item": it, "wording_VERBATIM": lc.item_text(it, qm), "topbox_frequently": round(top, 4),
                     "top2_occasionally_or_frequently": round(top2, 4), "bottom2_never_or_rarely": round(bot2, 4)})
    A = pd.DataFrame(rows)
    A["rank_topbox"] = A.topbox_frequently.rank(ascending=False, method="min").astype(int)
    A["rank_top2"] = A.top2_occasionally_or_frequently.rank(ascending=False, method="min").astype(int)
    lc.write_csv(A, f"{OID}_q8_thresholds.csv")

    # gap own products (Q8_1) vs my specific business (Q8_3) under each threshold, all respondents, with bound
    B = []
    a1, a3 = A.set_index("item").loc["Q8_1"], A.set_index("item").loc["Q8_3"]
    for name, col in [("top box (Frequently)", "topbox_frequently"), ("top two (Occasionally or Frequently)", "top2_occasionally_or_frequently"),
                      ("bottom two (Never or Rarely)", "bottom2_never_or_rarely")]:
        d, se, ok = lc.bound_check(float(a1[col]), float(a3[col]), 319)
        B.append({"threshold": name, "Q8_1_own_products": float(a1[col]), "Q8_3_my_business": float(a3[col]),
                  "difference_pts_Q8_1_minus_Q8_3": round((float(a1[col]) - float(a3[col])) * 100, 1),
                  "worst_case_se_pts": round(se * 100, 2), "robust": ok})
    B = pd.DataFrame(B)

    # within-group: does Q8_1 > Q8_3 hold at both thresholds in every usable group?
    G = []
    for c in coh.index:
        d = coh.loc[c, "dimension_id"]
        if c != lc.ALL and (d not in lc.exclusive_dims() or not lc.usable(c, coh)):
            continue
        if gp[(gp["item"] == "Q8_1") & (gp.cohort == c)].empty:
            continue
        t1, w1, _ = shares(gp, "Q8_1", c)
        t3, w3, _ = shares(gp, "Q8_3", c)
        G.append({"cohort": c, "group": lc.label(c, coh, dims), "n": int(coh.loc[c, "n_i"]),
                  "topbox_gap_pts": round((t1 - t3) * 100, 1), "top2_gap_pts": round((w1 - w3) * 100, 1)})
    G = pd.DataFrame(G)
    lc.write_csv(pd.concat([B.assign(scope="all respondents"), G.assign(scope="group")], ignore_index=True), f"{OID}_q8_gap_by_threshold.csv")

    groups = G[G.cohort != lc.ALL]
    lc.write_summary(OID, [
        ["topbox_Q8_1", a1.topbox_frequently, "Frequently: knowledgeable about their company and products"],
        ["topbox_Q8_3", a3.topbox_frequently, "Frequently: knowledgeable about my specific business"],
        ["top2_Q8_1", a1.top2_occasionally_or_frequently, "Occasionally or frequently"],
        ["top2_Q8_3", a3.top2_occasionally_or_frequently, "Occasionally or frequently"],
        ["gap_topbox_pts", B.iloc[0].difference_pts_Q8_1_minus_Q8_3, "robust" if B.iloc[0].robust else "not established"],
        ["gap_top2_pts", B.iloc[1].difference_pts_Q8_1_minus_Q8_3, "robust" if B.iloc[1].robust else "not established"],
        ["bottom2_Q8_3", a3.bottom2_never_or_rarely, "Never or rarely knowledgeable about my specific business"],
        ["groups", len(groups), "usable groups of non-overlapping dimensions"],
        ["groups_gap_positive_both_thresholds", int(((groups.topbox_gap_pts > 0) & (groups.top2_gap_pts > 0)).sum()), ""],
        ["min_items_top2", A.top2_occasionally_or_frequently.min(), "lowest top-two share of the seven"],
        ["rank_changes", int((A.rank_topbox != A.rank_top2).sum()), "items whose rank differs between thresholds"],
    ])

    # ---- visual: three marks per item on one scale (same question, same scale, same people)
    lc.setup_plot()
    P = A.sort_values("topbox_frequently", ascending=True).reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(9.6, 5.4))
    for y, r in P.iterrows():
        ax.plot([r.topbox_frequently * 100, r.top2_occasionally_or_frequently * 100], [y, y], color=lc.GRID, lw=3, zorder=1)
        ax.scatter([r.topbox_frequently * 100], [y], marker="o", s=70, color=lc.C1, zorder=3, label="Frequently (decision-maker can count on it)" if y == 0 else None)
        ax.scatter([r.top2_occasionally_or_frequently * 100], [y], marker="o", s=70, facecolor="white", edgecolor=lc.C1, lw=1.6, zorder=3,
                   label="Occasionally or frequently (vendor can say 'we do it')" if y == 0 else None)
        ax.scatter([r.bottom2_never_or_rarely * 100], [y], marker="x", s=60, color=lc.C2, zorder=3, label="Never or rarely (absent)" if y == 0 else None)
        ax.text(r.topbox_frequently * 100, y + 0.28, f"{r.topbox_frequently:.0%} · rank {r.rank_topbox}", ha="center", fontsize=7.5, color=lc.C1)
        ax.text(r.top2_occasionally_or_frequently * 100, y + 0.28, f"{r.top2_occasionally_or_frequently:.0%} · rank {r.rank_top2}", ha="center", fontsize=7.5, color=lc.INK)
        ax.text(r.bottom2_never_or_rarely * 100, y - 0.38, f"{r.bottom2_never_or_rarely:.0%}", ha="center", fontsize=7.5, color=lc.C2)
    ax.set_yticks(range(len(P)))
    ax.set_yticklabels([f"{r.item} · {lc.short(r.wording_VERBATIM, 46)}" for r in P.itertuples()], fontsize=8.5)
    ax.set_xlim(0, 100)
    ax.set_ylim(-0.7, len(P) - 0.3)
    ax.set_xlabel("% of all 319 decision-makers — Q8 'how often are they prepared for the meeting with you in the following ways?'")
    ax.legend(loc="upper center", bbox_to_anchor=(0.45, -0.12), ncol=3, fontsize=8, frameon=False)
    gt, g2 = B.iloc[0], B.iloc[1]
    ax.set_title(f"Move the line and the gap shrinks but does not close: own products vs my business {gt.difference_pts_Q8_1_minus_Q8_3:+.0f} pts at 'frequently', "
                 f"{g2.difference_pts_Q8_1_minus_Q8_3:+.0f} at 'occasionally or more'", loc="left", fontsize=10)
    lc.footer(fig, f"{OID} · DS03 top-box and top-two-box share (Dillman, Smyth & Christian 2014) · data: 04_analytics_library/outputs/T01/gate_profile.csv · "
              f"unit: share of all respondents (n = 319) · robust = beyond 1.96 × worst-case SE for two items answered by the same people · "
              f"Q8_1 > Q8_3 at both thresholds in {int(((groups.topbox_gap_pts > 0) & (groups.top2_gap_pts > 0)).sum())} of {len(groups)} usable groups (groups overlap across dimensions, R07)", y=-0.13)
    lc.save(fig, f"{OID}_q8_thresholds.svg")
    print(A.to_string()); print(B.to_string()); print(groups.describe())


if __name__ == "__main__":
    main()
