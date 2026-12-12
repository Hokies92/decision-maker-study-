#!/usr/bin/env python3
"""L20261211-01 — IS01 confidence interval for a share: the customer's business, wanted at Vision and brought at Agree.
Seen side by side in every group, never subtracted.

Question: a meeting that 'addresses not only their product, but my business problems' (Q13_3) — how often do decision-makers call
it a differentiator, and how sure is that share, in every group? Beside it, from the Agree gate: how often salespeople arrive
'knowledgeable about my specific business' (Q8_3) and 'understands my issues and where they can help' (Q8_5), against how often
they arrive 'knowledgeable about their company and products' (Q8_1).

Method: IS01 Confidence interval for a share — Wilson score interval (Wilson 1927; Agresti & Coull 1998). Engine combinations
IS01:Q13_3__differentiator, IS01:Q13_2__differentiator, IS01:Q8_1__topbox, IS01:Q8_3__topbox, IS01:Q8_5__topbox (valid.csv).
Rules: Q13 and Q8 are different questions with different scales (SC-DIFF3, SC-FREQ4): shown in two panels with their own axes and
never subtracted, ratioed or ranked against each other (R01, R11). Within Q8 the three items share stem, scale and base, so Q8_1
against Q8_3 and Q8_5 is a within-question comparison, called separated only beyond 1.96 × the worst-case SE for two shares
from the same people (lab_common.bound_check). Within Q13, Q13_3 is compared only with Q13_2 (the one item above it for all 319)
by the same bound. Groups (n >= 25) are described side by side, never tested against each other (R05, R06). Counts = round(share × n).
Vantage (INFERRED): the concept link 'the customer's business' (Q13_3 ↔ Q8_3, Q8_5) is an authored judgement for Scott, as in
L20261210-04 (which linked Q1_3). This is the second question for PT29. No respondent is given a level or stakeholder type.
Writes outputs/L20261211-01_intervals.csv, _wanted_brought.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-11/scripts/L01_is01_business_wanted_vs_brought.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261211-01"
# (item, option counted, measure label, combo)
MEASURES = [("Q13_3", 3.0, "differentiator", "IS01:Q13_3__differentiator"), ("Q13_2", 3.0, "differentiator", "IS01:Q13_2__differentiator"),
            ("Q8_1", 4.0, "frequently", "IS01:Q8_1__topbox"), ("Q8_3", 4.0, "frequently", "IS01:Q8_3__topbox"), ("Q8_5", 4.0, "frequently", "IS01:Q8_5__topbox")]
LINK_INFERRED = "the customer's business: Q13_3 (wanted, Vision) ↔ Q8_3 and Q8_5 (brought, Agree); Q8_1 = the vendor's own products (reference)"


def main():
    gp = lc.gate_profile()
    coh = lc.cohorts()
    qm = lc.question_map()
    groups = [lc.ALL] + lc.groups39(coh)
    rows = []
    for g in groups:
        n = int(coh.loc[g, "n_i"])
        for it, opt, meas, combo in MEASURES:
            q = gp[(gp["item"] == it) & (gp.cohort == g) & (gp.o == opt)]
            if q.empty:
                continue
            p = float(q.share_f.iloc[0])
            lo, hi = lc.wilson(p, n)
            rows.append({"cohort": g, "group": lc.label(g, coh), "dimension": coh.loc[g, "dimension_id"], "n": n, "item": it,
                         "question": it.split("_")[0], "item_text_VERBATIM": lc.item_text(it, qm), "measure": meas,
                         "share": round(p, 4), "count": int(round(p * n)), "wilson_lo": round(lo, 4), "wilson_hi": round(hi, 4), "combo_id": combo})
    D = pd.DataFrame(rows)
    # within-question separations, per group
    sep = []
    for g, d in D.groupby("cohort", sort=False):
        d = d.set_index("item")
        n = int(d.n.iloc[0])
        r = {"cohort": g}
        for a, b in [("Q8_1", "Q8_3"), ("Q8_1", "Q8_5"), ("Q13_2", "Q13_3")]:
            diff, se, ok = lc.bound_check(d.loc[a, "share"], d.loc[b, "share"], n)
            r[f"{a}_vs_{b}_gap"] = round(d.loc[a, "share"] - d.loc[b, "share"], 4)
            r[f"{a}_vs_{b}_worstcase_se"] = round(se, 4)
            r[f"{a}_vs_{b}_separated"] = bool(ok)
        sep.append(r)
    S = pd.DataFrame(sep)
    D = D.merge(S, on="cohort")
    lc.write_csv(D, f"{OID}_intervals.csv")

    W = D.pivot_table(index="cohort", columns="item", values="share", aggfunc="first")
    A = W.loc[lc.ALL]
    Gs = [g for g in groups if g != lc.ALL]
    Sg = S.set_index("cohort").loc[Gs]
    ng = len(Gs)
    q133_lo = D[(D["item"] == "Q13_3")].set_index("cohort").wilson_lo
    q83_hi = D[(D["item"] == "Q8_3")].set_index("cohort").wilson_hi
    q85_hi = D[(D["item"] == "Q8_5")].set_index("cohort").wilson_hi
    q81_lo = D[(D["item"] == "Q8_1")].set_index("cohort").wilson_lo
    a = D[D.cohort == lc.ALL].set_index("item")
    lc.write_summary(OID, [
        ["all_q13_3_differentiator", f"{A['Q13_3']:.3f}", f"Wilson 95% {a.loc['Q13_3', 'wilson_lo']:.3f}–{a.loc['Q13_3', 'wilson_hi']:.3f}; count {int(a.loc['Q13_3', 'count'])} of 319"],
        ["all_q13_2_differentiator", f"{A['Q13_2']:.3f}", f"Wilson 95% {a.loc['Q13_2', 'wilson_lo']:.3f}–{a.loc['Q13_2', 'wilson_hi']:.3f}"],
        ["all_q13_2_vs_q13_3_separated", bool(S.set_index('cohort').loc[lc.ALL, 'Q13_2_vs_Q13_3_separated']),
         f"gap {S.set_index('cohort').loc[lc.ALL, 'Q13_2_vs_Q13_3_gap']:.3f}; worst-case SE {S.set_index('cohort').loc[lc.ALL, 'Q13_2_vs_Q13_3_worstcase_se']:.3f}"],
        ["all_q8_frequently", f"Q8_1 {A['Q8_1']:.3f}; Q8_3 {A['Q8_3']:.3f}; Q8_5 {A['Q8_5']:.3f}",
         f"Wilson 95%: Q8_1 {a.loc['Q8_1', 'wilson_lo']:.3f}–{a.loc['Q8_1', 'wilson_hi']:.3f}; Q8_3 {a.loc['Q8_3', 'wilson_lo']:.3f}–{a.loc['Q8_3', 'wilson_hi']:.3f}; "
         f"Q8_5 {a.loc['Q8_5', 'wilson_lo']:.3f}–{a.loc['Q8_5', 'wilson_hi']:.3f}"],
        ["groups_usable", ng, "groups with n >= 25 in non-overlapping, tabulated dimensions"],
        ["groups_q13_3_lower_bound_ge_0.5", int((q133_lo.loc[Gs] >= 0.5).sum()), "groups where even the lower Wilson bound of 'a differentiator' for Q13_3 is at least half"],
        ["groups_q8_3_upper_bound_le_0.5", int((q83_hi.loc[Gs] <= 0.5).sum()), "groups where even the upper Wilson bound of Q8_3 'Frequently' is at most half"],
        ["groups_q8_5_upper_bound_le_0.5", int((q85_hi.loc[Gs] <= 0.5).sum()), "groups where even the upper Wilson bound of Q8_5 'Frequently' is at most half"],
        ["groups_q8_1_above_q8_3_separated", int(Sg["Q8_1_vs_Q8_3_separated"].sum()), "groups where Q8_1 'Frequently' exceeds Q8_3 beyond the worst-case SE (within Q8)"],
        ["groups_q8_1_above_q8_5_separated", int(Sg["Q8_1_vs_Q8_5_separated"].sum()), "groups where Q8_1 'Frequently' exceeds Q8_5 beyond the worst-case SE (within Q8)"],
        ["groups_q8_1_lower_bound_above_q8_3_upper", int((q81_lo.loc[Gs] > q83_hi.loc[Gs]).sum()), "groups whose Wilson intervals for Q8_1 and Q8_3 do not overlap (stricter than needed)"],
        ["groups_q13_2_above_q13_3_separated", int(Sg["Q13_2_vs_Q13_3_separated"].sum()), "groups where Q13_2 'well structured' is a differentiator more often than Q13_3 beyond the worst-case SE"],
        ["q13_3_range", f"{W.loc[Gs, 'Q13_3'].min():.3f} to {W.loc[Gs, 'Q13_3'].max():.3f}",
         f"min {lc.label(W.loc[Gs, 'Q13_3'].idxmin(), coh)}; max {lc.label(W.loc[Gs, 'Q13_3'].idxmax(), coh)}"],
        ["q8_3_range", f"{W.loc[Gs, 'Q8_3'].min():.3f} to {W.loc[Gs, 'Q8_3'].max():.3f}",
         f"min {lc.label(W.loc[Gs, 'Q8_3'].idxmin(), coh)}; max {lc.label(W.loc[Gs, 'Q8_3'].idxmax(), coh)}"],
        ["concept_link_INFERRED", LINK_INFERRED, "authored, for Scott's review"],
    ])

    # ---- visual: two panels, shared group order (by Q13_3), own axes; never one axis
    lc.setup_plot()
    order = [lc.ALL] + sorted(Gs, key=lambda g: W.loc[g, "Q13_3"])[::-1]
    order = order[::-1]
    y = np.arange(len(order))
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(15, 13.5), sharey=True, gridspec_kw={"wspace": 0.08})
    fig.subplots_adjust(top=0.955)
    Dc = D.set_index(["cohort", "item"])

    def draw(ax, it, marker, colour, dy, lab, filled=True):
        p = np.array([Dc.loc[(g, it), "share"] for g in order])
        lo = np.array([Dc.loc[(g, it), "wilson_lo"] for g in order])
        hi = np.array([Dc.loc[(g, it), "wilson_hi"] for g in order])
        ax.hlines(y + dy, lo, hi, color=colour, lw=1.4, alpha=0.85)
        ax.scatter(p, y + dy, marker=marker, s=28, color=colour if filled else "white", edgecolor=colour, lw=1.3, zorder=3, label=lab)

    draw(a1, "Q13_3", "D", lc.C1, 0.0, "Q13_3 'Addresses not only their product, but my business problems.'")
    draw(a1, "Q13_2", "o", lc.MUTED, -0.28, "Q13_2 'Is well structured and to the point.' (the item above it)", filled=False)
    a1.set_xlim(0, 1)
    a1.axvline(0.5, color=lc.GRID, lw=1, ls="--")
    a1.set_xlabel("Share 'Important, and a differentiator' (Wilson 95% interval)")
    a1.set_title("WANTED — Vision gate, Q13 (valued: what would set a meeting apart)", loc="left", fontsize=10)
    a1.legend(loc="upper center", bbox_to_anchor=(0.5, -0.04), fontsize=7.6, frameon=False)
    draw(a2, "Q8_1", "s", lc.C2, 0.28, "Q8_1 'Knowledgeable about their company and products' (vendor's own)")
    draw(a2, "Q8_3", "D", lc.C1, 0.0, "Q8_3 'Knowledgeable about my specific business'")
    draw(a2, "Q8_5", "^", lc.C3, -0.28, "Q8_5 'Understands my issues and where they can help'")
    a2.set_xlim(0, 1)
    a2.axvline(0.5, color=lc.GRID, lw=1, ls="--")
    a2.set_xlabel("Share 'Frequently' (Wilson 95% interval)")
    a2.set_title("BROUGHT — Agree gate, Q8 (received: how salespeople arrive prepared)", loc="left", fontsize=10)
    a2.legend(loc="upper center", bbox_to_anchor=(0.5, -0.04), fontsize=7.6, frameon=False)
    a1.set_yticks(y)
    a1.set_yticklabels([("ALL 319" if g == lc.ALL else lc.short(lc.label(g, coh), 46)) for g in order], fontsize=7)
    for t, g in zip(a1.get_yticklabels(), order):
        if g == lc.ALL:
            t.set_fontweight("bold")
    for ax in (a1, a2):
        ax.grid(axis="x", color=lc.GRID, lw=0.5)
        ax.set_ylim(-0.8, len(order) - 0.2)
    fig.suptitle("The customer's business — wanted (Q13_3, Vision) and brought (Q8_3, Q8_5, Agree): two questions, two scales, side by side, never subtracted",
                 x=0.01, ha="left", fontsize=11, y=0.995)
    lc.footer(fig, f"{OID} · IS01 Wilson score interval (Wilson 1927) · data outputs/{OID}_intervals.csv · groups n >= 25, ordered by Q13_3; side by side, not tested "
              "(R05, R06) · Q13 and Q8 have different stems, scales and bases: no arithmetic across panels (R01, R11) · within Q8, Q8_1 vs Q8_3/Q8_5 judged by the "
              "worst-case SE · concept link (the customer's business) authored, INFERRED · groups share people across dimensions", y=0.035)
    lc.save(fig, f"{OID}_wanted_brought.svg")
    print(A)
    print(Sg.sum(numeric_only=True))


if __name__ == "__main__":
    main()
