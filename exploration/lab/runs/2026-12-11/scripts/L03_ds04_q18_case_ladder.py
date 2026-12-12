#!/usr/bin/env python3
"""L20261211-03 — DS04 median category on Q18: holding the vendor's material at the Case gate, where does the typical
decision-maker stand on the ladder from 'a simple task' to 'we had to do all of the business justification ourselves' — and is
that rung the same in every kind of decision-maker?

Q18 (VERBATIM): 'Considering the materials that vendors typically provide you with, which of the following best describe how well
those materials helps you develop convincing reasons to invest?' One answer, scale SC-MATERIALS7, listed best to worst:
  1 'It would be a simple task for me to develop convincing business justification for the purchase.'
  2 'I can quantify specific impacts and how they change for different environments. Limited customization necessary.'
  3 'I can quantify specific impacts, but not how they change for different environments. Significant customization necessary'
  4 'I can identify potential impact, but not quantify them. We had to do most of the business justification ourselves.'
  5 'Limited materials were provided. We had to do all of the business justification ourselves.'
  (6 'Other, please specify:' and 7 'Don't know/Not applicable' are outside the ladder: excluded from the median's base, counted.)
Method: DS04 Median category (engine combination DS04:Q18, valid.csv). The median is the rung where the cumulative share of the
substantive answers first reaches one half. Fragility (added standard, stated): the median is called fragile when the Wilson 95%
interval of the cumulative share at the rung below it or at the median rung itself contains 0.5 — then one rung either side is as
plausible. Groups (n >= 25) side by side, never tested (R05, R06). No respondent is given a level or stakeholder type.
Vantage (INFERRED): the vendor's word for this rung is 'business case; ROI calculator; value engineering' (lexicon L20).
Writes outputs/L20261211-03_q18_ladder.csv, _q18_ladder.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-11/scripts/L03_ds04_q18_case_ladder.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261211-03"
RUNGS = [1.0, 2.0, 3.0, 4.0, 5.0]
SHORT = {1: "1 simple task", 2: "2 quantify, and how it changes", 3: "3 quantify, not how it changes", 4: "4 identify, not quantify — most ourselves",
         5: "5 limited material — all ourselves"}
HATCH = {1: "", 2: "..", 3: "//", 4: "xx", 5: "OO"}
FILL = {1: "#e8f1fa", 2: "#b9d4ee", 3: "#6fa7d8", 4: "#2f6fae", 5: "#173a5e"}


def main():
    gp = lc.gate_profile()
    coh = lc.cohorts()
    qm = lc.question_map()
    groups = [lc.ALL] + lc.groups39(coh)
    T = lc.share_table(gp, "Q18", groups, RUNGS + [6.0, 7.0])
    labels = gp[(gp["item"] == "Q18") & (gp.cohort == lc.ALL)].dropna(subset=["o"]).set_index("o").option_label
    rows = []
    for g in groups:
        n = int(coh.loc[g, "n_i"])
        sub = T.loc[g, RUNGS]
        base_share = float(sub.sum())
        nsub = int(round(base_share * n))
        p = (sub / base_share).values
        cum = np.cumsum(p)
        med = int(RUNGS[int(np.argmax(cum >= 0.5))])
        frag = False
        for k in (med - 2, med - 1):  # cumulative share at the rung below the median and at the median
            if 0 <= k < len(cum) - 1:
                lo, hi = lc.wilson(float(cum[k]), nsub)
                frag = frag or (lo <= 0.5 <= hi)
        rec = {"cohort": g, "group": lc.label(g, coh), "dimension": coh.loc[g, "dimension_id"], "n": n, "n_on_ladder": nsub,
               "share_other": round(float(T.loc[g, 6.0]), 4), "share_dont_know": round(float(T.loc[g, 7.0]), 4)}
        for r, pr, c in zip(RUNGS, p, cum):
            rec[f"rung{int(r)}_share_of_ladder"] = round(float(pr), 4)
            rec[f"rung{int(r)}_cumulative"] = round(float(c), 4)
        rec["median_rung"] = med
        rec["median_rung_VERBATIM"] = labels.get(float(med), "")
        rec["median_fragile"] = bool(frag)
        rec["share_rungs_4_5_self_built"] = round(float(p[3] + p[4]), 4)
        rec["share_rungs_1_2_quantify_with_change"] = round(float(p[0] + p[1]), 4)
        rec["combo_id"] = "DS04:Q18"
        rows.append(rec)
    D = pd.DataFrame(rows)
    lc.write_csv(D, f"{OID}_q18_ladder.csv")

    A = D[D.cohort == lc.ALL].iloc[0]
    G = D[D.cohort != lc.ALL]
    mc = G.median_rung.value_counts().sort_index()
    lc.write_summary(OID, [
        ["all_median_rung", int(A.median_rung), f"{A.median_rung_VERBATIM} (fragile: {bool(A.median_fragile)})"],
        ["all_ladder", "; ".join(f"rung {int(r)} {A[f'rung{int(r)}_share_of_ladder']:.3f}" for r in RUNGS), f"share of the {int(A.n_on_ladder)} on the ladder"],
        ["all_cumulative", "; ".join(f"≤{int(r)} {A[f'rung{int(r)}_cumulative']:.3f}" for r in RUNGS[:-1]), "cumulative share of the ladder"],
        ["all_outside_ladder", f"Other {A.share_other:.3f}; Don't know {A.share_dont_know:.3f}", "share of all 319"],
        ["all_self_built_4_5", f"{A.share_rungs_4_5_self_built:.3f}", "share of the ladder at rungs 4–5 ('most' or 'all of the business justification ourselves')"],
        ["all_quantify_with_change_1_2", f"{A.share_rungs_1_2_quantify_with_change:.3f}", "share of the ladder at rungs 1–2"],
        ["groups_usable", len(G), "groups with n >= 25 in non-overlapping, tabulated dimensions"],
        ["median_rung_by_group", "; ".join(f"rung {int(k)}: {v}" for k, v in mc.items()), "count of groups"],
        ["groups_median_fragile", int(G.median_fragile.sum()), "groups whose median rung is within sampling reach of the next rung"],
        ["groups_median_not_3", "; ".join(f"{r.group} (rung {int(r.median_rung)}{', fragile' if r.median_fragile else ''})" for r in G[G.median_rung != 3].itertuples()) or "none",
         "groups whose median is not rung 3"],
        ["self_built_range", f"{G.share_rungs_4_5_self_built.min():.3f} to {G.share_rungs_4_5_self_built.max():.3f}",
         f"min {G.loc[G.share_rungs_4_5_self_built.idxmin(), 'group']}; max {G.loc[G.share_rungs_4_5_self_built.idxmax(), 'group']}"],
        ["groups_rung1_below_0.15", int((G.rung1_share_of_ladder < 0.15).sum()), "groups where fewer than 15% find it 'a simple task'"],
    ])

    # ---- visual: one stacked bar per group (hatched rungs), median rung marked with its number
    lc.setup_plot()
    order = [lc.ALL] + sorted(G.cohort, key=lambda g: (-float(D.set_index("cohort").loc[g, "share_rungs_4_5_self_built"])))
    Dd = D.set_index("cohort")
    y = np.arange(len(order))[::-1]
    fig, ax = plt.subplots(figsize=(14, 12.5))
    fig.subplots_adjust(top=0.9)
    left = np.zeros(len(order))
    for r in RUNGS:
        w = np.array([Dd.loc[g, f"rung{int(r)}_share_of_ladder"] for g in order])
        ax.barh(y, w, left=left, height=0.72, color=FILL[int(r)], edgecolor=lc.INK, lw=0.4, hatch=HATCH[int(r)], label=SHORT[int(r)])
        for yi, wi, li in zip(y, w, left):
            if wi >= 0.07:
                ax.text(li + wi / 2, yi, f"{wi * 100:.0f}", ha="center", va="center", fontsize=6.4,
                        color="white" if r >= 4 else lc.INK, bbox=dict(boxstyle="round,pad=0.12", fc=FILL[int(r)], ec="none", alpha=0.9))
        left = left + w
    ax.axvline(0.5, color=lc.C2, lw=1.2, ls="--")
    for yi, g in zip(y, order):
        m = int(Dd.loc[g, "median_rung"])
        ax.text(1.015, yi, f"median {m}{' ~' if Dd.loc[g, 'median_fragile'] else ''}", va="center", fontsize=7, color=lc.INK)
    ax.set_yticks(y)
    ax.set_yticklabels(["ALL 319" if g == lc.ALL else lc.short(lc.label(g, coh), 48) for g in order], fontsize=7)
    ax.get_yticklabels()[0].set_fontweight("bold")
    ax.set_xlim(0, 1.12)
    ax.set_xticks([0, 0.25, 0.5, 0.75, 1])
    ax.set_xticklabels(["0%", "25%", "50%", "75%", "100%"])
    ax.set_xlabel("Share of those on the ladder (Other and Don't know excluded); dashed line = half; '~' = median within sampling reach of the next rung")
    ax.legend(loc="upper center", bbox_to_anchor=(0.45, -0.045), ncol=5, fontsize=7.6, frameon=False)
    fig.text(0.01, 0.955, "Q18 'Considering the materials that vendors typically provide you with, which of the following best describe how well those materials helps you "
             "develop convincing reasons to invest?'", fontsize=10, ha="left")
    fig.text(0.01, 0.93, "Groups ordered by the share at rungs 4–5 (most or all of the business justification done by the decision-maker)", fontsize=9, ha="left", color=lc.MUTED)
    lc.footer(fig, f"{OID} · DS04 median category · data outputs/{OID}_q18_ladder.csv · groups n >= 25, side by side, not tested (R05, R06) · groups share people across "
              "dimensions · rung labels abridged; full VERBATIM wording in the data file · readings INFERRED", y=0.035)
    lc.save(fig, f"{OID}_q18_ladder.svg")
    print(A.to_string())
    print(mc, G.median_fragile.sum())


if __name__ == "__main__":
    main()
