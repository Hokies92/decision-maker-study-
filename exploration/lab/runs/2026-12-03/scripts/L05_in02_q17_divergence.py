#!/usr/bin/env python3
"""L20261203-05 — IN02 divergence of a group from all respondents, on Q17 (Vision): how hard it is to develop a
business case to justify investment.

Combination: IN02:Q17 (valid.csv). Operation: ROTATION — the same item seen from every vantage the cohort model offers
(function, level, company revenue and employees, country and region, contact frequency, the company's own customers,
industry). A vendor plans for one 'average customer'; this measures how far each group's answer distribution sits from
that average: Kullback–Leibler divergence D(group || all) in bits (Kullback & Leibler 1951). 0 = the group answers exactly
as everyone does. All six answer options are kept (including 'Don't know'), so each distribution adds to 100% (R03).
Groups: every group of a non-overlapping, tabulated dimension with n >= 25 (R05). Groups from different dimensions share
people, so the list describes groups, not individuals (R07). A divergence is a size, not a test.
Reference: a group of n drawn at random from the 319 would show, on average, about (k − 1) / (2 n ln 2) bits of divergence
by sampling alone (k = 6 options; the small-sample bias of the plug-in estimate — Miller 1955). Shown for scale.
Usage: python3 -I exploration/lab/runs/2026-12-03/scripts/L05_in02_q17_divergence.py
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261203-05"
ITEM = "Q17"


def main():
    gp, coh, dims = lc.gate_profile(), lc.cohorts(), lc.dimensions()
    ex = lc.exclusive_dims()
    q = gp[gp["item"] == ITEM].sort_values(["cohort", "o"])
    allp = q[q.cohort == lc.ALL].share_f.values
    allp = allp / allp.sum()
    k = len(allp)
    rows = []
    for c, g in q.groupby("cohort"):
        if c == lc.ALL or coh.loc[c, "dimension_id"] not in ex:
            continue
        n = int(coh.loc[c, "n_i"])
        p = g.share_f.values / g.share_f.values.sum()
        kl = sum(pi * math.log2(pi / qi) for pi, qi in zip(p, allp) if pi > 0)
        rows.append({"cohort": c, "group": lc.label(c, coh, dims), "dimension": dims.loc[coh.loc[c, "dimension_id"], "name"], "n": n,
                     "usable": n >= lc.MIN_N, "kl_bits": round(kl, 4), "sampling_reference_bits": round((k - 1) / (2 * n * math.log(2)), 4),
                     "share_always_or_extremely_challenging": round(float(p[2] + p[3]), 4), "share_very_easy": round(float(p[0]), 4)})
    D = pd.DataFrame(rows).sort_values(["usable", "kl_bits", "cohort"], ascending=[False, False, True]).reset_index(drop=True)
    D["above_sampling_reference"] = D.kl_bits > D.sampling_reference_bits
    lc.write_csv(D, f"{OID}_q17_divergence.csv")

    U = D[D.usable].sort_values("kl_bits").reset_index(drop=True)
    lc.setup_plot()
    fig, ax = plt.subplots(figsize=(9, 9.5))
    for i, r in U.iterrows():
        above = r.kl_bits > r.sampling_reference_bits
        ax.barh(i, r.kl_bits, color=lc.C2 if above else lc.C1, hatch="///" if above else None, edgecolor=lc.INK, linewidth=0.5)
        ax.plot(r.sampling_reference_bits, i, marker="|", ms=12, mew=2, color=lc.INK)
        ax.text(max(r.kl_bits, r.sampling_reference_bits) + 0.002, i, f"{r.kl_bits:.3f}", va="center", fontsize=7.5)
    ax.set_yticks(range(len(U)), [f"{g} · n {n}" for g, n in zip(U.group, U.n)], fontsize=7.5)
    ax.set_xlabel("Divergence from all respondents, D(group ‖ all), bits — | marks what sampling alone gives a random group of that size")
    ax.set_title("How far is each group from the 'average customer'? Business-case difficulty (Q17, Vision)", loc="left", fontsize=11)
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(facecolor=lc.C2, hatch="///", edgecolor=lc.INK, label="above the average sampling divergence (not a test)"),
                       Patch(facecolor=lc.C1, edgecolor=lc.INK, label="within it")], loc="lower right", fontsize=8, frameon=False)
    lc.footer(fig, f"{OID} · IN02 Kullback–Leibler divergence (Kullback & Leibler 1951); sampling reference (Miller 1955) · "
              "data: 04_analytics_library/outputs/T01/gate_profile.csv · groups n ≥ 25 · groups from different dimensions overlap (R07) · a size, not a test")
    lc.save(fig, f"{OID}_q17_divergence.svg")
    print(OID, len(U), "groups;", int(U.above_sampling_reference.sum()), "above reference; top:", U.tail(4)[["group", "kl_bits", "sampling_reference_bits"]].values.tolist())


if __name__ == "__main__":
    main()
