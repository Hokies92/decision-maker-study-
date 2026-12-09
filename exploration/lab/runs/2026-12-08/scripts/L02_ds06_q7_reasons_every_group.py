#!/usr/bin/env python3
"""L20261208-02 — DS06 rank items within one question, rotated through every group: does the decision-maker's own need lead
the reasons for taking an appointment everywhere, and where does the salesperson's conversation rank?

Question: Q7 'For what reasons do you to take an appointment?' (VERBATIM, several answers). PT05 (candidate since 2026-12-03)
reads, for all 319, that decision-makers take meetings because of their own need far more than because of the salesperson's
conversation. Rotation operation: the same ranking in every usable group (n >= 25) of every non-overlapping dimension — level,
function, company size and revenue, headquarters, industry, contact frequency, B2B/B2C — the line of demarcation PT05 has not
been seen along.
Method: DS06 rank items within one question (Agresti 2013; register method). Items share stem, scale and base (R11), so two
items are compared inside one group only beyond the worst-case standard error for two shares from the same people (bound_check;
2026-12-03 review standard). Groups are described side by side; no test across groups (they share people across dimensions).
Items ranked: Q7_1 … Q7_7. Q7_8 'Other (Please specify)' (4 answers) is listed in the data file but not ranked.
Fixed before reading the counts: 'own need' = Q7_1 (already actively looking) and Q7_2 (a business problem I currently have);
'the salesperson's conversation' = Q7_7 (a compelling conversation with the sales person who scheduled the meeting).
Combination: DS06:Q7_1+Q7_2+Q7_3+Q7_4+Q7_5+Q7_6+Q7_7+Q7_8 (valid.csv).
Writes outputs/L20261208-02_q7_by_group.csv, outputs/L20261208-02_q7_ranks.svg, outputs/L20261208-02_summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-08/scripts/L02_ds06_q7_reasons_every_group.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261208-02"
ITEMS = [f"Q7_{i}" for i in range(1, 8)]
SHORT = {"Q7_1": "already looking for the product", "Q7_2": "a business problem I have", "Q7_3": "an IT problem I have",
         "Q7_4": "referral from a trusted colleague", "Q7_5": "timing worked out", "Q7_6": "met this vendor before",
         "Q7_7": "compelling conversation with the salesperson"}


def share(gp, it, c):
    q = gp[(gp["item"] == it) & (gp.cohort == c)]
    return float(q.share_f.iloc[0]) if len(q) else float("nan")


def main():
    gp, coh, dims, qm = lc.gate_profile(), lc.cohorts(), lc.dimensions(), lc.question_map()
    groups = [(lc.ALL, "ALL")] + [(c, d) for d in lc.exclusive_dims() for c in coh.index[coh.dimension_id == d]]
    rows = []
    for c, d in groups:
        n = int(coh.loc[c, "n_i"])
        s = {it: share(gp, it, c) for it in ITEMS + ["Q7_8"]}
        order = sorted(ITEMS, key=lambda k: -s[k])
        r = {"cohort": c, "dimension": d, "dimension_name": "All respondents" if d == "ALL" else dims.loc[d, "name"],
             "group": lc.label(c, coh, dims, short=True), "n": n, "usable": n >= lc.MIN_N}
        for it in ITEMS + ["Q7_8"]:
            r[it] = round(s[it], 4)
        for it in ITEMS:
            r[f"rank_{it}"] = order.index(it) + 1
        r["leader"] = order[0]
        for own in ["Q7_1", "Q7_2"]:
            dd, se, rob = lc.bound_check(s[own], s["Q7_7"], n)
            r[f"{own}_minus_Q7_7_abs"] = round(dd, 4)
            r[f"{own}_vs_Q7_7_worst_se"] = round(se, 4)
            r[f"{own}_above_Q7_7_robust"] = bool(rob and s[own] > s["Q7_7"])
        dd, se, rob = lc.bound_check(s["Q7_1"], s["Q7_2"], n)
        r["Q7_1_vs_Q7_2_robust"] = bool(rob)
        r["Q7_1_vs_Q7_2_leader"] = "Q7_1" if s["Q7_1"] > s["Q7_2"] else ("Q7_2" if s["Q7_2"] > s["Q7_1"] else "tie")
        rows.append(r)
    G = pd.DataFrame(rows)
    lc.write_csv(G, f"{OID}_q7_by_group.csv")

    U = G[G.usable & (G.dimension != "ALL")]
    allr = G[G.dimension == "ALL"].iloc[0]
    both = U[U.Q7_1_above_Q7_7_robust & U.Q7_2_above_Q7_7_robust]
    either = U[U.Q7_1_above_Q7_7_robust | U.Q7_2_above_Q7_7_robust]
    r7 = U.rank_Q7_7.value_counts().sort_index()
    own_lead = U[U.leader.isin(["Q7_1", "Q7_2"])]
    lead_rob = U[U.Q7_1_vs_Q7_2_robust]
    best7 = U.loc[U.Q7_7.idxmax()]
    lc.write_summary(OID, [
        ["groups_usable", len(U), "n >= 25, non-overlapping dimensions (All respondents reported separately)"],
        ["all_shares", "; ".join(f"{it} {allr[it]:.3f}" for it in sorted(ITEMS, key=lambda k: -allr[k])), "All 319, highest first"],
        ["all_rank_q7_7", int(allr.rank_Q7_7), "rank of 'compelling conversation with the salesperson' of 7, all respondents"],
        ["groups_rank_q7_7", "; ".join(f"rank {k}: {v}" for k, v in r7.items()), "rank of Q7_7 across usable groups"],
        ["groups_own_need_leads", len(own_lead), f"of {len(U)}: Q7_1 or Q7_2 is the most chosen reason"],
        ["groups_both_own_above_conversation", len(both), f"of {len(U)}: Q7_1 and Q7_2 each above Q7_7 beyond the worst-case SE"],
        ["groups_either_own_above_conversation", len(either), f"of {len(U)}"],
        ["groups_not_separated", "; ".join(f"{r.group} ({r.dimension_name})" for r in U[~U.index.isin(either.index)].itertuples()) or "none", "neither own-need item separated from Q7_7"],
        ["q7_1_vs_q7_2", f"Q7_1 leads in {int((U.Q7_1_vs_Q7_2_leader == 'Q7_1').sum())}, Q7_2 in {int((U.Q7_1_vs_Q7_2_leader == 'Q7_2').sum())}",
         f"separated beyond the worst-case SE in {len(lead_rob)} groups: " + ("; ".join(f"{r.group} ({r.Q7_1_vs_Q7_2_leader})" for r in lead_rob.itertuples()) or "none")],
        ["q7_7_range", f"{U.Q7_7.min():.4f} to {U.Q7_7.max():.4f}", f"highest: {best7.group} ({best7.dimension_name}) {best7.Q7_7:.3f}"],
    ])

    # ---- visual: one row per usable group; three highlighted items with distinct markers, the other four as small grey ticks
    lc.setup_plot()
    P = pd.concat([G[G.dimension == "ALL"], U]).reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(11.5, 13))
    y = np.arange(len(P))
    for i, r in P.iterrows():
        for it in ["Q7_3", "Q7_4", "Q7_5", "Q7_6"]:
            ax.plot(r[it] * 100, i, "|", color=lc.MUTED, ms=7)
        ax.plot([min(r.Q7_7, r.Q7_1, r.Q7_2) * 100, max(r.Q7_7, r.Q7_1, r.Q7_2) * 100], [i, i], color=lc.GRID, lw=1.2, zorder=0)
        ax.plot(r.Q7_1 * 100, i, "o", color=lc.C1, ms=6.5)
        ax.plot(r.Q7_2 * 100, i, "s", color=lc.C3, ms=6, mfc="white", mew=1.6)
        ax.plot(r.Q7_7 * 100, i, "^", color=lc.C2, ms=7)
        mark = "both" if (r.Q7_1_above_Q7_7_robust and r.Q7_2_above_Q7_7_robust) else ("one" if (r.Q7_1_above_Q7_7_robust or r.Q7_2_above_Q7_7_robust) else "neither")
        ax.text(101, i, {"both": "both ✓", "one": "one ✓", "neither": "not separated"}[mark], va="center", fontsize=7.5,
                color=lc.INK if mark != "neither" else lc.C2, fontweight="bold" if mark == "neither" else "normal")
    ax.set_yticks(y)
    ax.set_yticklabels([("All respondents" if r.dimension == "ALL" else f"{lc.short(r.group, 34)} · {lc.short(r.dimension_name, 36)}") + f" (n {r.n})" for r in P.itertuples()], fontsize=7.6)
    ax.invert_yaxis()
    ax.set_xlim(0, 112)
    ax.set_xlabel("% of the group choosing the reason (several answers allowed)")
    ax.grid(axis="x", color=lc.GRID, lw=0.5)
    ax.plot([], [], "o", color=lc.C1, label="Q7_1 already looking for the product (own need)")
    ax.plot([], [], "s", color=lc.C3, mfc="white", mew=1.6, label="Q7_2 a business problem I have (own need)")
    ax.plot([], [], "^", color=lc.C2, label="Q7_7 compelling conversation with the salesperson")
    ax.plot([], [], "|", color=lc.MUTED, label="other reasons (IT problem, referral, timing, met before)")
    ax.legend(loc="lower left", bbox_to_anchor=(0.0, 1.0), ncol=2, fontsize=8, frameon=False)
    fig.suptitle(f"Q7 'For what reasons do you to take an appointment?' — own need above the salesperson's conversation, beyond the worst-case SE,\n"
                 f"for both own-need items in {len(both)} of {len(U)} groups; the conversation ranks last of seven in {int(r7.get(7, 0))}", x=0.01, ha="left", fontsize=10)
    lc.footer(fig, f"{OID} · DS06 rank items within one question (Agresti 2013) · right column: own-need items above Q7_7 beyond 1.96 × the worst-case SE for two shares "
              "from the same people ('both ✓', 'one ✓', 'not separated') · groups n >= 25 of non-overlapping dimensions, described side by side, not tested "
              "against each other (they share people) · several answers: shares do not add to 100%", y=0.005)
    fig.tight_layout(rect=(0, 0.02, 1, 0.95))
    lc.save(fig, f"{OID}_q7_ranks.svg")
    print(pd.read_csv(lc.OUT / f"{OID}_summary.csv").to_string())


if __name__ == "__main__":
    main()
