#!/usr/bin/env python3
"""L20261204-04 — DC02 stated importance of attributes, on Q13 (Vision) and Q19 (Case): table stakes or differentiator?

Question: of the meeting qualities decision-makers call important, which do they say set a vendor apart, and which are
only the price of entry? And when a vision has to become a program plan (Q19), which aid is most often 'very important'?
Combinations (valid.csv, status valid): DC02:Q13_1+…+Q13_9 and DC02:Q19_1+Q19_2+Q19_3+Q19_5+Q19_6.
Operation: MIRROR inside one answer scale — Q13's three points split 'important' into 'important, but not a
differentiator' (table stakes) and 'important, and a differentiator'. Each item is reflected across that line.
Line of demarcation: valued (important) vs differentiator.
Arithmetic stays inside one item of one question (R01): table-stakes share minus differentiator share for the same item,
same people, same partition; its standard error is exact for a multinomial (Var(p2 − p3) = (p2 + p3 − (p2 − p3)²)/n).
Class (INFERRED rule, fixed before looking): 'differentiator' if the differentiator share is above the table-stakes share
by more than 1.96 SE; 'table stakes' if below by more than 1.96 SE; otherwise 'split'.
Q19 is a separate question on a separate scale: its own panel, its own ranking, no arithmetic against Q13 (R01, R11).
Q19 ranks: neighbouring items are separated only if the gap exceeds 1.96 × the worst-case SE (lab_common.bound_check).
Keeney & Raiffa (1976): stated importance, not revealed importance.
Usage: python3 -I exploration/lab/runs/2026-12-04/scripts/L04_dc02_q13_table_stakes.py
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261204-04"
Q13 = [f"Q13_{i}" for i in range(1, 10)]
Q19 = ["Q19_1", "Q19_2", "Q19_3", "Q19_5", "Q19_6"]
N = 319


def main():
    gp, qm = lc.gate_profile(), lc.question_map()
    a = gp[gp.cohort == lc.ALL]
    rows = []
    for it in Q13:
        q = a[a["item"] == it].set_index("o").share_f
        p1, p2, p3 = (float(q.get(o, 0.0)) for o in (1.0, 2.0, 3.0))
        diff = p3 - p2
        se = math.sqrt(max(p2 + p3 - diff * diff, 0) / N)
        cls = "differentiator" if diff > 1.96 * se else ("table stakes" if diff < -1.96 * se else "split")
        rows.append({"item": it, "wording_VERBATIM": lc.item_text(it, qm), "not_important": round(p1, 4),
                     "important_not_differentiator": round(p2, 4), "important_and_differentiator": round(p3, 4),
                     "important_any": round(p2 + p3, 4), "differentiator_minus_table_stakes_pts": round(diff * 100, 1),
                     "se_pts": round(se * 100, 2), "class_INFERRED": cls})
    A = pd.DataFrame(rows)
    A["rank_important_any"] = A.important_any.rank(ascending=False, method="min").astype(int)
    A["rank_differentiator"] = A.important_and_differentiator.rank(ascending=False, method="min").astype(int)
    from scipy.stats import spearmanr
    rho, prho = spearmanr(A.important_any, A.important_and_differentiator)
    lc.write_csv(A, f"{OID}_q13_table_stakes.csv")

    rows = []
    for it in Q19:
        q = a[a["item"] == it].set_index("o").share_f
        rows.append({"item": it, "wording_VERBATIM": lc.item_text(it, qm), "very_important": round(float(q.get(1.0, 0.0)), 4),
                     "somewhat_important": round(float(q.get(2.0, 0.0)), 4),
                     "unimportant_any": round(float(q.get(3.0, 0.0)) + float(q.get(4.0, 0.0)), 4)})
    B = pd.DataFrame(rows).sort_values("very_important", ascending=False).reset_index(drop=True)
    sep = [""]
    for i in range(1, len(B)):
        d, se, ok = lc.bound_check(B.very_important[i - 1], B.very_important[i], N)
        sep.append(f"{'robust' if ok else 'not established'} gap to item above ({d*100:.1f} pts; worst-case SE {se*100:.1f})")
    B["separation_from_item_above"] = sep
    lc.write_csv(B, f"{OID}_q19_very_important.csv")

    cnt = A.class_INFERRED.value_counts()
    lc.write_summary(OID, [
        ["q13_items", len(A), ""],
        ["q13_differentiator_class", int(cnt.get("differentiator", 0)), "; ".join(A[A.class_INFERRED == "differentiator"]["item"])],
        ["q13_table_stakes_class", int(cnt.get("table stakes", 0)), "; ".join(A[A.class_INFERRED == "table stakes"]["item"])],
        ["q13_split_class", int(cnt.get("split", 0)), "; ".join(A[A.class_INFERRED == "split"]["item"])],
        ["q13_important_any_min", A.important_any.min(), "lowest share calling an item important at all"],
        ["q13_spearman_importance_vs_differentiator", round(float(rho), 3), f"p {prho:.3f}; 9 items of one question"],
        ["q19_top_item", B.loc[0, "item"], f"very important {B.loc[0, 'very_important']:.1%}"],
        ["q19_top_separated", "robust" in B.loc[1, "separation_from_item_above"], B.loc[1, "separation_from_item_above"]],
    ])

    # ---- visual: two panels. Left: Q13 stacked (table stakes | differentiator) per item. Right: Q19 very important.
    lc.setup_plot()
    fig, (ax, bx) = plt.subplots(2, 1, figsize=(9.8, 8.6), gridspec_kw={"height_ratios": [9, 4.2], "hspace": 0.55})
    P = A.sort_values("differentiator_minus_table_stakes_pts").reset_index(drop=True)
    for y, r in P.iterrows():
        ax.barh(y, -r.important_not_differentiator * 100, color="#BFBFBF", hatch="....", edgecolor="white", lw=0.4,
                label="Important, but not a differentiator (table stakes)" if y == 0 else None)
        ax.barh(y, r.important_and_differentiator * 100, color=lc.C1, edgecolor="white", lw=0.4, label="Important, and a differentiator" if y == 0 else None)
        ax.text(-r.important_not_differentiator * 100 - 1, y, f"{r.important_not_differentiator:.0%}", ha="right", va="center", fontsize=7.6)
        ax.text(r.important_and_differentiator * 100 + 1, y, f"{r.important_and_differentiator:.0%}  [{r.class_INFERRED}]", ha="left", va="center", fontsize=7.6,
                fontweight="bold" if r.class_INFERRED == "differentiator" else "normal")
    ax.set_yticks(range(len(P)))
    ax.set_yticklabels([f"{r.item} · {lc.short(r.wording_VERBATIM, 50)}" for r in P.itertuples()], fontsize=8)
    ax.axvline(0, color=lc.INK, lw=0.8)
    ax.set_xlim(-80, 105)
    ax.set_xticks([-80, -60, -40, -20, 0, 20, 40, 60, 80])
    ax.set_xticklabels(["80", "60", "40", "20", "0", "20", "40", "60", "80"])
    ax.set_xlabel("% of all 319 · Q13 'How important and differentiating are the following for a meeting…?'", fontsize=8.5)
    ax.legend(loc="upper center", bbox_to_anchor=(0.45, -0.13), ncol=2, fontsize=8, frameon=False)
    ax.set_title(f"Q13 (Vision): {int(cnt.get('table stakes', 0))} of 9 qualities are table stakes; {int(cnt.get('differentiator', 0))} set a vendor apart",
                 loc="left", fontsize=10)
    Q = B.iloc[::-1].reset_index(drop=True)
    bx.barh(range(len(Q)), Q.very_important * 100, color=lc.C3, edgecolor="white")
    for y, r in Q.iterrows():
        bx.text(r.very_important * 100 + 1, y, f"{r.very_important:.0%}", va="center", fontsize=7.8)
    bx.set_yticks(range(len(Q)))
    bx.set_yticklabels([f"{r.item} · {lc.short(r.wording_VERBATIM, 60)}" for r in Q.itertuples()], fontsize=7.8)
    bx.set_xlim(0, 60)
    bx.set_xlabel("% 'Very important' · Q19 (Case)", fontsize=8.5)
    bx.set_title("Q19 (Case), a separate question: 'How important are the following attributes for shaping a vision into a clear program plan?' — no item separable from its neighbour", loc="left", fontsize=9)
    lc.footer(fig, f"{OID} · DC02 stated importance (Keeney & Raiffa 1976) · data: 04_analytics_library/outputs/T01/gate_profile.csv · unit: share of all respondents · "
              "class (INFERRED): differentiator / table stakes when the two shares of the same item differ by more than 1.96 exact multinomial SE, else split · "
              "Q13 and Q19 are separate questions and scales: separate panels, no arithmetic between them (R01, R11)", y=-0.02)
    lc.save(fig, f"{OID}_q13_q19_importance.svg")
    print(A[["item", "important_any", "important_not_differentiator", "important_and_differentiator", "differentiator_minus_table_stakes_pts", "se_pts", "class_INFERRED"]].to_string())
    print("spearman", rho, prho); print(B.to_string())


if __name__ == "__main__":
    main()
