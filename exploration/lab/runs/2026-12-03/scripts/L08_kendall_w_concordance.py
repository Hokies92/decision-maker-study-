#!/usr/bin/env python3
"""L20261203-08 — Kendall's W coefficient of concordance (NEW method, exploration/lab/method_candidates.csv LM01):
do the groups of one dimension put the items of one question in the same order?

Lane: holistic (pattern across every multi-item question, Target → Case). Operation: TRANSLATION along the gates, with the
valued / received / differentiator line marked on every row. A vendor that sees 'the customer' from one vantage assumes
one ranking of what matters; W = 1 means every group of the dimension ranks the items identically (one customer),
W near 0 means the groups rank them unrelatedly (many customers).
Per (question, dimension): items of ONE question on ONE scale and base (R01, R11 respected: nothing is differenced or
ratioed across questions; W values are only shown side by side); judges = the groups of ONE non-overlapping dimension
(R06), each n >= 25 (R05), at least 3 groups; ranks of group-level shares (average ranks for ties, tie-corrected W —
Kendall & Babington Smith 1939; Siegel & Castellan 1988). Test: chi-square = m(k − 1)W on k − 1 df, Benjamini–Hochberg
across all cells (BH 1995). Describes groups, not people (R07). 'Other' items are left out (open category).
Usage: python3 -I exploration/lab/runs/2026-12-03/scripts/L08_kendall_w_concordance.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.stats import chi2, rankdata  # noqa: E402

OID = "L20261203-08"
# question -> (gate, perspective, items, options counted as 'yes', measure label)  — perspective INFERRED from the stem
SETS = [
    ("Q1", "Baseline", "valued", [f"Q1_{i}" for i in range(1, 11)], None, "chosen"),
    ("Q3", "Access", "received (own response)", [f"Q3_{i}" for i in range(1, 7)], [4.0], "Frequently"),
    ("Q4", "Access", "received (own response)", [f"Q4_{i}" for i in range(1, 5)], [4.0], "Frequently"),
    ("Q7", "Access", "reason given", [f"Q7_{i}" for i in range(1, 8)], None, "chosen"),
    ("Q8", "Agree", "received", [f"Q8_{i}" for i in range(1, 8)], [4.0], "Frequently"),
    ("Q11", "Agree", "valued", [f"Q11_{i}" for i in range(1, 7)], None, "chosen"),
    ("Q12", "Vision", "received", [f"Q12_{i}" for i in range(1, 10)], [3.0, 4.0], "Agree + Strongly agree"),
    ("Q13", "Vision", "differentiator", [f"Q13_{i}" for i in range(1, 10)], [3.0], "Important, and a differentiator"),
    ("Q15", "Vision", "reason given", [f"Q15_{i}" for i in range(1, 7)], None, "chosen"),
    ("Q19", "Case", "valued", ["Q19_1", "Q19_2", "Q19_3", "Q19_5", "Q19_6"], [1.0, 2.0], "Very + Somewhat important"),
]


def bh(p):
    p = np.asarray(p, float)
    o = np.argsort(p)
    adj = np.empty_like(p)
    m, run = len(p), 1.0
    for rank, i in enumerate(o[::-1]):
        run = min(run, p[i] * m / (m - rank))
        adj[i] = run
    return adj


def kendall_w(M):
    """M: m judges × k items of scores; ranks within each judge (higher score = rank 1)."""
    m, k = M.shape
    R = np.vstack([rankdata(-row, method="average") for row in M])
    Rj = R.sum(axis=0)
    S = float(((Rj - Rj.mean()) ** 2).sum())
    T = 0.0
    for row in R:
        _, cnt = np.unique(row, return_counts=True)
        T += float((cnt ** 3 - cnt).sum())
    W = 12 * S / (m * m * (k ** 3 - k) - m * T)
    return W, R


def main():
    gp, coh, dims = lc.gate_profile(), lc.cohorts(), lc.dimensions()
    ex = lc.exclusive_dims()
    rows = []
    for q, gate, persp, items, opts, meas in SETS:
        sub = gp[gp["item"].isin(items)]
        if opts is not None:
            sub = sub[sub.o.isin(opts)]
        val = sub.groupby(["cohort", "item"]).share_f.sum().unstack()[items]
        allv = val.loc[lc.ALL].values.astype(float)
        spread = round(float(allv.max() - allv.min()) * 100, 1)  # within one question: how far apart the items sit (flat = fragile order)
        for d in ex:
            cs = sorted(c for c in coh.index if coh.loc[c, "dimension_id"] == d and lc.usable(c, coh))
            if len(cs) < 3:
                continue
            M = val.loc[cs].values.astype(float)
            W, R = kendall_w(M)
            m, k = M.shape
            x2 = m * (k - 1) * W
            p = float(chi2.sf(x2, k - 1))
            top = [items[i] for i in np.argsort(R.mean(axis=0))[:1]][0]
            rows.append({"question": q, "gate": gate, "perspective_INFERRED": persp, "measure": meas, "items": k, "dimension": dims.loc[d, "name"],
                         "groups": m, "groups_list": ";".join(cs), "kendall_w": round(W, 4), "chi2": round(x2, 3), "df": k - 1, "p": p,
                         "top_item_by_mean_rank": top, "item_spread_all_pts": spread})
    D = pd.DataFrame(rows)
    D["p_bh"] = bh(D.p.values).round(4)
    D["p"] = D.p.round(4)
    D["concordant_at_5pct"] = D.p_bh < 0.05
    lc.write_csv(D, f"{OID}_kendall_w.csv")

    # ---- heatmap: rows = questions in gate order, columns = dimensions; number in every cell (not colour alone)
    qs = [s[0] for s in SETS]
    dl = list(dict.fromkeys(D.dimension))
    H = D.pivot(index="question", columns="dimension", values="kendall_w").loc[qs, dl]
    Sg = D.pivot(index="question", columns="dimension", values="concordant_at_5pct").loc[qs, dl]
    lc.setup_plot()
    fig, ax = plt.subplots(figsize=(12, 6.6))
    im = ax.imshow(H.values, cmap="Blues", vmin=0, vmax=1, aspect="auto")
    for i in range(H.shape[0]):
        for j in range(H.shape[1]):
            v = H.values[i, j]
            ax.text(j, i, f"{v:.2f}{'' if Sg.values[i, j] else ' ·'}", ha="center", va="center", fontsize=8.5, color="white" if v > 0.6 else lc.INK)
    meta = {s[0]: (s[1], s[2]) for s in SETS}
    ax.set_yticks(range(len(qs)), [f"{q} · {meta[q][0]} · {meta[q][1]}" for q in qs], fontsize=8.5)
    ax.set_xticks(range(len(dl)), [d.replace(" — ", "\n").replace("Frequency of contact with salespeople", "Contact\nfrequency").replace("Company's own customers (B2B/B2C)", "Own customers\n(B2B/B2C)") for d in dl], fontsize=7.5, rotation=35, ha="right")
    ax.set_title("One customer or many? Agreement between groups on the order of items, question by question (Kendall's W)", loc="left", fontsize=11)
    cb = fig.colorbar(im, ax=ax, fraction=0.025, pad=0.01)
    cb.set_label("W: 0 = unrelated orders, 1 = identical order")
    lc.footer(fig, f"{OID} · Kendall's W, tie-corrected (Kendall & Babington Smith 1939) — new method LM01 · data: 04_analytics_library/outputs/T01/gate_profile.csv · "
              "judges = groups of one dimension (non-overlapping, n ≥ 25, ≥ 3 groups) · ' ·' = not significant after Benjamini–Hochberg · "
              "W values sit side by side only; no arithmetic across questions (R01) · group-level (R07)")
    lc.save(fig, f"{OID}_kendall_w.svg")
    print(OID, len(D), "cells; W range", D.kendall_w.min(), D.kendall_w.max())
    print(D.groupby("question").kendall_w.agg(["min", "median", "max"]).loc[qs].round(2).to_string())
    print(D.groupby("perspective_INFERRED").kendall_w.median().round(2))
    print(D.groupby("question").item_spread_all_pts.first().loc[qs].to_string())


if __name__ == "__main__":
    main()
