#!/usr/bin/env python3
"""L20261203-02 — DS07 difference between two items of the same question, on Q12_1 vs Q12_5 (Vision): vendor material.

Combination: DS07:Q12_1__top2+Q12_5__top2 (valid.csv, status valid). Same stem, same 4-point agreement scale, same 319 people.
Operation: MIRROR. One item reflected across its own wording: 'Much of the material is useless' (Q12_1) and
'The materials provided are relevant and useful to me' (Q12_5) — the same material judged from its two faces.
Measure: agree share (Agree + Strongly agree) per item, per group; difference in points (allowed: same question, R01).
Also reported: the Fréchet lower bound on the share agreeing with BOTH statements, max(0, a + b − 1) (Fréchet 1951) —
arithmetic on two shares of the same question and base; a bound on the group, not a statement about any person.
Groups: all respondents and every group of a non-overlapping dimension with n >= 25 (R05, R06).
Usage: python3 -I exploration/lab/runs/2026-12-03/scripts/L02_ds07_q12_mirror.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261203-02"


def agree(gp, item):
    x = gp[(gp["item"] == item) & gp.o.isin([3.0, 4.0])]
    return x.groupby("cohort").share_f.sum()


def main():
    gp, coh, dims = lc.gate_profile(), lc.cohorts(), lc.dimensions()
    ex = lc.exclusive_dims()
    a, b = agree(gp, "Q12_1"), agree(gp, "Q12_5")
    rows = []
    for c in a.index:
        d = coh.loc[c, "dimension_id"]
        if c != lc.ALL and d not in ex:
            continue
        rows.append({"cohort": c, "group": lc.label(c, coh, dims), "dimension": "All" if c == lc.ALL else dims.loc[d, "name"],
                     "n": int(coh.loc[c, "n_i"]), "usable": c == lc.ALL or lc.usable(c, coh),
                     "agree_useless_Q12_1": round(float(a[c]), 4), "agree_relevant_useful_Q12_5": round(float(b[c]), 4),
                     "difference_pts_Q12_5_minus_Q12_1": round(float(b[c] - a[c]) * 100, 1),
                     "frechet_min_both": round(max(0.0, float(a[c] + b[c] - 1)), 4)})
    D = pd.DataFrame(rows).sort_values(["usable", "frechet_min_both", "cohort"], ascending=[False, False, True]).reset_index(drop=True)
    lc.write_csv(D, f"{OID}_q12_mirror.csv")

    U = D[D.usable].copy()
    lc.setup_plot()
    fig, ax = plt.subplots(figsize=(7.2, 6.2))
    ax.fill_between([0, 100], [100, 0], [100, 100], color="#f2f2f2", zorder=0)
    ax.text(89, 89, "above the dashed line:\nshares add to more than 100%,\nso some people must agree to both", ha="right", va="top", fontsize=8, color=lc.MUTED)
    ax.plot([0, 100], [100, 0], color=lc.MUTED, lw=1, ls="--", zorder=0)
    G = U[U.cohort != lc.ALL]
    ax.scatter(G.agree_useless_Q12_1 * 100, G.agree_relevant_useful_Q12_5 * 100, s=28, marker="o", facecolor="none", edgecolor=lc.C1, label="groups (n ≥ 25)")
    al = U[U.cohort == lc.ALL].iloc[0]
    ax.scatter([al.agree_useless_Q12_1 * 100], [al.agree_relevant_useful_Q12_5 * 100], s=90, marker="D", color=lc.C2, edgecolor=lc.INK, label="all respondents", zorder=3)
    ax.annotate(f"All: useless {al.agree_useless_Q12_1:.0%}, relevant and useful {al.agree_relevant_useful_Q12_5:.0%}\n"
                f"at least {al.frechet_min_both:.0%} agree to both", (al.agree_useless_Q12_1 * 100, al.agree_relevant_useful_Q12_5 * 100),
                xytext=(10, 18), textcoords="offset points", fontsize=8.5)
    ax.set_xlim(40, 90)
    ax.set_ylim(30, 90)
    ax.set_xlabel("Agree: 'Much of the material is useless.' (Q12_1) — % of group")
    ax.set_ylabel("Agree: 'The materials provided are relevant and useful to me.' (Q12_5) — %")
    ax.set_title("The same material, both faces (Q12, Vision)", loc="left", fontsize=11)
    ax.legend(loc="lower right", fontsize=8, frameon=False)
    lc.footer(fig, f"{OID} · DS07 difference within one question (Agresti 2013); Fréchet bound (Fréchet 1951) · "
              "data: 04_analytics_library/outputs/T01/gate_profile.csv · unit: share of people in a group · groups overlap across dimensions (R07: describes groups, not people)")
    lc.save(fig, f"{OID}_q12_mirror.svg")
    print(OID, al.to_dict(), "groups above line:", int((G.frechet_min_both > 0).sum()), "of", len(G))


if __name__ == "__main__":
    main()
