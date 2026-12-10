#!/usr/bin/env python3
"""L20261209-01 — DS06 rank items within one question, rotated through every group: what makes a meeting valuable to the
decision-maker — and where does the vendor's own measure of a good meeting, the compelling presentation or demo, rank?

Question: Q11 'What would you consider a valuable meeting with a vendor sales person?' (VERBATIM, several answers). The vendor's
vantage (identity, lexicon L12 'pitch; demo; presentation', INFERRED) is Q11_6 'The presentation or demo was compelling.' The
inversion: the same meeting read from the decision-maker's side — the items about their problem, their business, their role.
The rotation: the ranking repeated in every usable group (n >= 25) of every non-overlapping dimension. The 2026-12-03 run
(L20261203-03, BY02) compared Q11_6 between two pairs of groups only; the whole ranking in every group is new.
Method: DS06 rank items within one question (Agresti 2013; register method). Items share stem, scale and base (R11), so two items
are compared inside one group only beyond the worst-case standard error for two shares from the same people (bound_check;
2026-12-03 review standard). Groups are described side by side; no test across groups (they share people across dimensions).
Fixed before reading the counts:
    the vendor's measure      Q11_6 (compelling presentation or demo)
    the decision-maker's side Q11_1 (helps me think about how to solve a business problem), Q11_3 (understands my business issues
                              and can articulate how to solve them), Q11_5 (understands my role and my problems)
    a group 'puts the problem above the demo' when all three are above Q11_6 beyond the worst-case SE
    PT11 check (all 319 only): the business-problem items Q11_1 and Q11_3 each above the insight item Q11_4 ('shares insights with
                              me that I did not consider before') beyond the worst-case SE
Q11_7 'Other (Please specify)' is listed, not ranked.
Combination: DS06:Q11_1+Q11_2+Q11_3+Q11_4+Q11_5+Q11_6+Q11_7 (valid.csv).
Writes outputs/L20261209-01_q11_by_group.csv, outputs/L20261209-01_q11_ranks.svg, outputs/L20261209-01_summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-09/scripts/L01_ds06_q11_valuable_meeting.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261209-01"
ITEMS = [f"Q11_{i}" for i in range(1, 7)]
PROBLEM = ["Q11_1", "Q11_3", "Q11_5"]
DEMO = "Q11_6"
SHORT = {"Q11_1": "helps me think how to solve a business problem", "Q11_2": "paints a clear picture of a future vision",
         "Q11_3": "understands my business issues, says how to solve them", "Q11_4": "shares insights I had not considered",
         "Q11_5": "understands my role and my problems", "Q11_6": "the presentation or demo was compelling"}


def share(gp, it, c):
    q = gp[(gp["item"] == it) & (gp.cohort == c)]
    return float(q.share_f.iloc[0]) if len(q) else float("nan")


def main():
    gp, coh, dims = lc.gate_profile(), lc.cohorts(), lc.dimensions()
    groups = [(lc.ALL, "ALL")] + [(c, d) for d in lc.exclusive_dims() for c in coh.index[coh.dimension_id == d]]
    rows = []
    for c, d in groups:
        n = int(coh.loc[c, "n_i"])
        s = {it: share(gp, it, c) for it in ITEMS + ["Q11_7"]}
        order = sorted(ITEMS, key=lambda k: (-s[k], k))
        r = {"cohort": c, "dimension": d, "dimension_name": "All respondents" if d == "ALL" else dims.loc[d, "name"],
             "group": lc.label(c, coh, dims, short=True), "n": n, "usable": n >= lc.MIN_N}
        for it in ITEMS + ["Q11_7"]:
            r[it] = round(s[it], 4)
        for it in ITEMS:
            r[f"rank_{it}"] = order.index(it) + 1
        r["leader"] = order[0]
        above = 0
        for it in PROBLEM:
            dd, se, rob = lc.bound_check(s[it], s[DEMO], n)
            r[f"{it}_vs_demo_worst_se"] = round(se, 4)
            r[f"{it}_above_demo_robust"] = bool(rob and s[it] > s[DEMO])
            r[f"{it}_below_demo_robust"] = bool(rob and s[it] < s[DEMO])
            above += int(rob and s[it] > s[DEMO])
        r["problem_items_above_demo"] = above
        rows.append(r)
    G = pd.DataFrame(rows)
    lc.write_csv(G, f"{OID}_q11_by_group.csv")

    U = G[G.usable & (G.dimension != "ALL")]
    allr = G[G.dimension == "ALL"].iloc[0]
    N = int(allr.n)
    allp = {it: float(allr[it]) for it in ITEMS}
    pt11 = []
    for it in ["Q11_1", "Q11_3"]:
        dd, se, rob = lc.bound_check(allp[it], allp["Q11_4"], N)
        pt11.append((it, allp[it], se, bool(rob and allp[it] > allp["Q11_4"])))
    three = U[U.problem_items_above_demo == 3]
    below_any = U[U[[f"{it}_below_demo_robust" for it in PROBLEM]].any(axis=1)]
    rdemo = U[f"rank_{DEMO}"].value_counts().sort_index()
    lead = U.leader.value_counts()
    top_demo = U.loc[U[DEMO].idxmax()]
    lc.write_summary(OID, [
        ["groups_usable", len(U), "n >= 25, non-overlapping dimensions (All respondents reported separately)"],
        ["all_shares", "; ".join(f"{it} {allp[it]:.3f}" for it in sorted(ITEMS, key=lambda k: -allp[k])), "All 319, highest first"],
        ["all_rank_demo", int(allr[f"rank_{DEMO}"]), "rank of Q11_6 'The presentation or demo was compelling.' of 6, all respondents"],
        ["all_problem_above_demo", int(allr.problem_items_above_demo), "of 3 problem items above Q11_6 beyond the worst-case SE, all respondents"],
        ["groups_rank_demo", "; ".join(f"rank {k}: {v}" for k, v in rdemo.items()), "rank of Q11_6 across usable groups"],
        ["groups_all_three_above_demo", len(three), f"of {len(U)}: Q11_1, Q11_3 and Q11_5 each above Q11_6 beyond the worst-case SE"],
        ["groups_two_plus_above_demo", int((U.problem_items_above_demo >= 2).sum()), f"of {len(U)}: at least two of the three problem items above Q11_6 beyond the worst-case SE"],
        ["groups_demo_above_a_problem_item", len(below_any), "; ".join(f"{r.group} ({r.dimension_name})" for r in below_any.itertuples()) or "none"],
        ["groups_not_all_three", "; ".join(f"{r.group} ({r.dimension_name}) {r.problem_items_above_demo}/3" for r in U[U.problem_items_above_demo < 3].itertuples()) or "none",
         "groups where fewer than three problem items are separated above the demo"],
        ["leaders", "; ".join(f"{k} {v}" for k, v in lead.items()), "most chosen item, by usable group"],
        ["demo_range", f"{U[DEMO].min():.4f} to {U[DEMO].max():.4f}", f"highest: {top_demo.group} ({top_demo.dimension_name}) {top_demo[DEMO]:.3f}"],
        ["pt11_check", f"{sum(x[3] for x in pt11)} of 2", "; ".join(f"{it} {p:.3f} vs Q11_4 {allp['Q11_4']:.3f} (worst-case SE {se:.3f}) {'separated' if ok else 'not separated'}"
                                                         for it, p, se, ok in pt11)],
    ])

    # ---- visual: one row per usable group; the demo and the three problem items highlighted, other two as grey ticks
    lc.setup_plot()
    P = pd.concat([G[G.dimension == "ALL"], U]).reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(11.5, 13))
    y = np.arange(len(P))
    for i, r in P.iterrows():
        for it in ["Q11_2", "Q11_4"]:
            ax.plot(r[it] * 100, i, "|", color=lc.MUTED, ms=7)
        lo = min(r[k] for k in PROBLEM + [DEMO]) * 100
        hi = max(r[k] for k in PROBLEM + [DEMO]) * 100
        ax.plot([lo, hi], [i, i], color=lc.GRID, lw=1.2, zorder=0)
        ax.plot(r.Q11_1 * 100, i, "o", color=lc.C1, ms=6.5)
        ax.plot(r.Q11_3 * 100, i, "s", color=lc.C3, ms=6, mfc="white", mew=1.6)
        ax.plot(r.Q11_5 * 100, i, "D", color=lc.C4, ms=5.5, mfc="white", mew=1.5)
        ax.plot(r[DEMO] * 100, i, "^", color=lc.C2, ms=7.5)
        k = int(r.problem_items_above_demo)
        ax.text(101, i, f"{k}/3 above demo", va="center", fontsize=7.5, color=lc.INK if k == 3 else lc.C2,
                fontweight="normal" if k == 3 else "bold")
    ax.set_yticks(y)
    ax.set_yticklabels([("All respondents" if r.dimension == "ALL" else f"{lc.short(r.group, 34)} · {lc.short(r.dimension_name, 36)}") + f" (n {r.n})"
                        for r in P.itertuples()], fontsize=7.6)
    ax.invert_yaxis()
    ax.set_xlim(0, 116)
    ax.set_xticks(range(0, 101, 20))
    ax.set_xlabel("% of the group calling it a valuable meeting (several answers allowed)")
    ax.grid(axis="x", color=lc.GRID, lw=0.5)
    ax.plot([], [], "o", color=lc.C1, label="Q11_1 " + SHORT["Q11_1"])
    ax.plot([], [], "s", color=lc.C3, mfc="white", mew=1.6, label="Q11_3 " + SHORT["Q11_3"])
    ax.plot([], [], "D", color=lc.C4, mfc="white", mew=1.5, label="Q11_5 " + SHORT["Q11_5"])
    ax.plot([], [], "^", color=lc.C2, label="Q11_6 " + SHORT["Q11_6"] + " (the vendor's measure)")
    ax.plot([], [], "|", color=lc.MUTED, label="Q11_2 vision; Q11_4 insights")
    ax.legend(loc="lower left", bbox_to_anchor=(0.0, 1.0), ncol=2, fontsize=7.8, frameon=False)
    fig.suptitle(f"Q11 'What would you consider a valuable meeting with a vendor sales person?' — the compelling demo ranks last of six in {int(rdemo.get(6, 0))} of {len(U)} groups;\n"
                 f"at least two of the three problem items are above it beyond the worst-case SE in {int((U.problem_items_above_demo >= 2).sum())}, all three in {len(three)}", x=0.01, ha="left", fontsize=10)
    lc.footer(fig, f"{OID} · DS06 rank items within one question (Agresti 2013) · right column: problem items above Q11_6 beyond 1.96 × the worst-case SE for two shares "
              "from the same people · groups n >= 25 of non-overlapping dimensions, described side by side, not tested against each other (they share people) · "
              "several answers: shares do not add to 100% · valued side only (what would make a meeting valuable), not what meetings deliver", y=0.005)
    fig.tight_layout(rect=(0, 0.02, 1, 0.95))
    lc.save(fig, f"{OID}_q11_ranks.svg")
    print(pd.read_csv(lc.OUT / f"{OID}_summary.csv").to_string())


if __name__ == "__main__":
    main()
