#!/usr/bin/env python3
"""L20261207-03 — EC03 transaction costs: when vendor material arrives and a business case has to be made, what work falls to
the decision-maker?

Method: EC03 transaction costs (Williamson 1985), an interpretive lens (R12: it states no quantity of its own). The numbers are
DS03 top-two shares of Q12 (agreement, 'Agree' + 'Strongly agree', the cut-point used by variable_dictionary.csv) and DS01
shares of Q17 and Q18, with Wilson intervals (IS01). The lens orders Q12's nine statements along the decision-maker's work
with the material (INFERRED classification, fixed before the numbers were read): receive and sort → judge → share inside the
company → replace with other sources; then Q17 (how hard building a case is) and Q18 (how much of it the decision-maker builds).
Each statement is marked as a cost the decision-maker bears or a cost the vendor's material removes.
Rules: Q12 items share one stem, scale and base (R11), so two of them may be set side by side; a difference between two is
called robust only beyond the worst-case standard error for two shares from the same people (bound_check). Q12, Q17 and Q18
are separate questions: separate panels, no arithmetic across them (R01). Translation operation along Vision → Case;
inversion: the vendor counts content delivered, the decision-maker counts the work it creates (lexicon, INFERRED).
Rotation by function (IT vs business decision-makers; two non-overlapping groups, n 160 and 159): two-proportion z-tests,
Benjamini–Hochberg across the 11 tests. No respondent is given a role level or stakeholder type.
Writes outputs/L20261207-03_costs.csv, outputs/L20261207-03_pairs.csv, outputs/L20261207-03_function.csv,
outputs/L20261207-03_costs.svg, outputs/L20261207-03_summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-07/scripts/L03_ec03_material_to_case_costs.py
"""
import itertools
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.stats import norm  # noqa: E402

OID = "L20261207-03"
# step of the decision-maker's work, and who bears the cost when the statement is agreed with (INFERRED, fixed in advance)
Q12 = [("Q12_2", "1 receive and sort", "cost to decision-maker"), ("Q12_8", "1 receive and sort", "cost to decision-maker"),
       ("Q12_1", "2 judge", "cost to decision-maker"), ("Q12_4", "2 judge", "cost to decision-maker"),
       ("Q12_5", "2 judge", "cost removed"), ("Q12_6", "2 judge", "cost removed"), ("Q12_7", "2 judge", "cost removed"),
       ("Q12_3", "3 share inside the company", "cost removed"),
       ("Q12_9", "4 replace with other sources", "cost to decision-maker")]
Q17_HARD = [2, 3, 4, 5]  # Sometimes / Always / Extremely challenging / need external help
Q18_SELF = [4, 5]        # had to do most / all of the justification ourselves
FN = ["C-FUNCTION-ITDM", "C-FUNCTION-BDM"]
SHORT = {"Sometimes, always or extremely challenging, or needs external help": "challenging, or needs help", "Very easy, we do it all the time": "very easy",
         "Had to do most or all of the business justification ourselves": "built most or all ourselves",
         "Simple task, or can quantify with limited customization": "simple, or limited customization"}


def share(gp, item, cid, opts):
    q = gp[(gp["item"] == item) & (gp.cohort == cid) & gp.o.isin(opts)]
    return float(q.share_f.sum())


def main():
    gp, coh, qm = lc.gate_profile(), lc.cohorts(), lc.question_map()
    N = int(coh.loc[lc.ALL, "n_i"])
    rows = []
    for item, step, side in Q12:
        p = share(gp, item, lc.ALL, [3, 4])
        lo, hi = lc.wilson(p, N)
        rows.append({"question": "Q12", "item": item, "statement_VERBATIM": lc.item_text(item, qm), "step_INFERRED": step, "cost_side_INFERRED": side,
                     "measure": "Agree or Strongly agree", "share": round(p, 4), "wilson_lo": round(lo, 4), "wilson_hi": round(hi, 4), "n": N})
    for item, opts, meas in [("Q17", Q17_HARD, "Sometimes, always or extremely challenging, or needs external help"),
                             ("Q17", [1], "Very easy, we do it all the time"),
                             ("Q18", Q18_SELF, "Had to do most or all of the business justification ourselves"),
                             ("Q18", [1, 2], "Simple task, or can quantify with limited customization")]:
        p = share(gp, item, lc.ALL, opts)
        lo, hi = lc.wilson(p, N)
        rows.append({"question": item, "item": item, "statement_VERBATIM": lc.stem(item, qm), "step_INFERRED": "5 build the case",
                     "cost_side_INFERRED": "cost to decision-maker" if opts in (Q17_HARD, Q18_SELF) else "cost removed", "measure": meas,
                     "share": round(p, 4), "wilson_lo": round(lo, 4), "wilson_hi": round(hi, 4), "n": N})
    C = pd.DataFrame(rows)
    lc.write_csv(C, f"{OID}_costs.csv")

    # within Q12: every pair, worst-case bound (same people, same stem and scale)
    q12 = C[C.question == "Q12"].set_index("item")
    pr = []
    for a, b in itertools.combinations(q12.index, 2):
        d, se, rob = lc.bound_check(q12.loc[a, "share"], q12.loc[b, "share"], N)
        pr.append({"item_a": a, "item_b": b, "share_a": q12.loc[a, "share"], "share_b": q12.loc[b, "share"], "abs_difference": round(d, 4),
                   "worst_case_se": round(se, 4), "robust": rob})
    PR = pd.DataFrame(pr)
    lc.write_csv(PR, f"{OID}_pairs.csv")

    # rotation by function
    fr = []
    for r in C.itertuples():
        opts = [3, 4] if r.question == "Q12" else (Q17_HARD if r.measure.startswith("Sometimes") else [1] if r.measure.startswith("Very") else
                                                   Q18_SELF if r.measure.startswith("Had") else [1, 2])
        ps = [share(gp, r.item, c, opts) for c in FN]
        ns = [int(coh.loc[c, "n_i"]) for c in FN]
        pool = (ps[0] * ns[0] + ps[1] * ns[1]) / sum(ns)
        se = math.sqrt(pool * (1 - pool) * (1 / ns[0] + 1 / ns[1]))
        z = (ps[0] - ps[1]) / se if se > 0 else 0.0
        fr.append({"item": r.item, "measure": r.measure, "share_IT": round(ps[0], 4), "share_business": round(ps[1], 4), "z": round(z, 4),
                   "p": float(2 * norm.sf(abs(z))), "min_expected": round(min(pool, 1 - pool) * min(ns), 2)})
    F = pd.DataFrame(fr)
    F = F[~F.measure.isin(["Very easy, we do it all the time", "Simple task, or can quantify with limited customization"])].reset_index(drop=True)
    F["p_bh"] = lc.bh(F.p.values).round(4)
    F["p"] = F.p.round(4)
    lc.write_csv(F, f"{OID}_function.csv")

    cost = q12[q12.cost_side_INFERRED == "cost to decision-maker"]
    rem = q12[q12.cost_side_INFERRED == "cost removed"]
    q17 = C[(C.question == "Q17") & C.measure.str.startswith("Sometimes")].iloc[0]
    q18 = C[(C.question == "Q18") & C.measure.str.startswith("Had")].iloc[0]
    q18e = C[(C.question == "Q18") & C.measure.str.startswith("Simple")].iloc[0]
    top = q12.sort_values("share", ascending=False)
    lc.write_summary(OID, [
        ["q12_cost_statements_majority", int((cost.share > 0.5).sum()), f"of {len(cost)}: " + "; ".join(f"{i} {cost.loc[i, 'share']:.3f}" for i in cost.index)],
        ["q12_cost_removed_statements_majority", int((rem.share > 0.5).sum()), f"of {len(rem)}: " + "; ".join(f"{i} {rem.loc[i, 'share']:.3f}" for i in rem.index)],
        ["q12_highest", top.iloc[0].share, f"{top.index[0]} '{top.iloc[0].statement_VERBATIM}'"],
        ["q12_lowest", top.iloc[-1].share, f"{top.index[-1]} '{top.iloc[-1].statement_VERBATIM}'"],
        ["q12_pairs_robust", int(PR.robust.sum()), f"of {len(PR)} pairs beyond the worst-case standard error"],
        ["q12_trash_vs_useful", f"{q12.loc['Q12_8', 'share']:.4f} vs {q12.loc['Q12_5', 'share']:.4f}",
         "robust" if PR[((PR.item_a == "Q12_8") & (PR.item_b == "Q12_5")) | ((PR.item_a == "Q12_5") & (PR.item_b == "Q12_8"))].robust.iloc[0] else "not separated beyond the worst-case SE"],
        ["q17_challenging", q17.share, f"Wilson {q17.wilson_lo:.3f}–{q17.wilson_hi:.3f}; 'Very easy' {C[(C.question == 'Q17') & C.measure.str.startswith('Very')].share.iloc[0]:.4f}"],
        ["q18_most_or_all_self", q18.share, f"Wilson {q18.wilson_lo:.3f}–{q18.wilson_hi:.3f}; simple or limited customization {q18e.share:.4f}"],
        ["function_tests", len(F), f"BH-significant: {int((F.p_bh < 0.05).sum())}; smallest p_bh {F.p_bh.min():.4f} ({F.loc[F.p_bh.idxmin(), 'item']})"],
    ])

    # ---- visual
    lc.setup_plot()
    fig, axes = plt.subplots(3, 1, figsize=(10.5, 9.2), gridspec_kw={"height_ratios": [9, 1.6, 1.6], "hspace": 0.55})
    ax = axes[0]
    y = np.arange(len(q12))
    for i, (it, r) in enumerate(q12.iterrows()):
        bear = r.cost_side_INFERRED == "cost to decision-maker"
        ax.barh(i, r.share * 100, color=lc.C2 if bear else "white", ec=lc.C2 if bear else lc.C1, hatch="" if bear else "////", height=0.62)
        ax.hlines(i, r.wilson_lo * 100, r.wilson_hi * 100, color=lc.INK, lw=1)
        ax.text(r.wilson_hi * 100 + 1, i, f"{r.share * 100:.0f}%  {'▲ work for the decision-maker' if bear else '▽ work the material saves'}", va="center", fontsize=7.8)
    ax.set_yticks(y)
    ax.set_yticklabels([f"{r.step_INFERRED[2:]} · {lc.short(r.statement_VERBATIM, 70)}" for _, r in q12.iterrows()], fontsize=8)
    ax.invert_yaxis()
    ax.set_xlim(0, 100)
    ax.axvline(50, color=lc.GRID, lw=0.8)
    ax.set_title("Q12 vendor material: share who agree (Agree + Strongly agree), all 319, Wilson 95%", loc="left", fontsize=9.5)
    for k, (axx, it, rws) in enumerate([(axes[1], "Q17", C[C.question == "Q17"]), (axes[2], "Q18", C[C.question == "Q18"])]):
        left = 0
        for r in rws.itertuples():
            bear = r.cost_side_INFERRED == "cost to decision-maker"
            axx.barh(0, r.share * 100, left=left, color=lc.C2 if bear else "white", ec=lc.C2 if bear else lc.C1, hatch="" if bear else "////", height=0.6)
            axx.text(left + r.share * 50, 0, f"{r.share * 100:.0f}%", ha="center", va="center", fontsize=8, color="white" if bear else lc.INK, fontweight="bold")
            axx.text(left + r.share * 50, -0.55, SHORT[r.measure], ha="center", va="top", fontsize=7.5)
            left += r.share * 100
        axx.set_xlim(0, 100)
        axx.set_yticks([])
        axx.spines["left"].set_visible(False)
        axx.text(100, 0.42, "other answers not shown", ha="right", fontsize=7, color=lc.MUTED)
        axx.set_title(f"{it} " + ("'Which of the following best describes the process of developing a business case…' (Vision)" if it == "Q17" else
                                  "'…how well those materials helps you develop convincing reasons to invest?' (Case)"), loc="left", fontsize=9)
        axx.set_ylim(-1.3, 0.5)
    fig.suptitle("Vendor material both saves and makes work; the two statements most agreed with are work it makes (too much to sort; style over substance)",
                 x=0.01, ha="left", fontsize=10.5, y=0.995)
    lc.footer(fig, f"{OID} · EC03 transaction costs (Williamson 1985) — lens, no quantity of its own (R12); numbers are DS03 top-two shares (Q12) and DS01 shares (Q17, Q18) · "
              "steps and cost sides are a judgement fixed before reading the numbers (INFERRED) · Q12, Q17, Q18 are separate questions on separate panels, never "
              "combined (R01) · filled = work for the decision-maker; hatched = work the material saves (pattern and label, not colour alone)", y=0.035)
    lc.save(fig, f"{OID}_costs.svg")
    print(C[["item", "measure", "share", "step_INFERRED", "cost_side_INFERRED"]].to_string())
    print(F.to_string())
    print(PR[PR.robust].to_string())


if __name__ == "__main__":
    main()
