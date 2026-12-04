#!/usr/bin/env python3
"""L20261203-06 — BY03 partial pooling across groups, on Q9 (Agree): how often meetings with salespeople are valuable and
live up to expectations — share answering 'Frequently'.

Combination: BY03:Q9 (valid.csv). Operation: IDENTITY — the vendor's working assumption is that its meetings are worth the
customer's time ('discovery call; first call', lexicon L10; gap 'the meeting that was not worth it'). The question here:
once sampling noise is taken out, how much do groups really differ on how often the meeting is worth it?
Method: within each non-overlapping dimension with at least 3 groups of n >= 25 (R05, R06), each group's 'Frequently'
share is pulled toward the dimension mean in proportion to its sampling noise — empirical-Bayes partial pooling
(Gelman et al. 2013, ch. 5) with the between-group variance estimated by the DerSimonian & Laird (1986) moment estimator
on the share scale. tau = 0 means the groups' spread is no larger than sampling alone would give (complete pooling).
Counts reconstructed as round(share × n). Group-level only; groups of different dimensions share people (R07).
Usage: python3 -I exploration/lab/runs/2026-12-03/scripts/L06_by03_q9_pooling.py
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261203-06"
ITEM = "Q9"
TOP = 4.0  # 'Frequently'


def main():
    gp, coh, dims = lc.gate_profile(), lc.cohorts(), lc.dimensions()
    ex = lc.exclusive_dims()
    s = gp[(gp["item"] == ITEM) & (gp.o == TOP)].set_index("cohort").share_f
    rows = []
    for d in ex:
        cs = sorted(c for c in coh.index if coh.loc[c, "dimension_id"] == d and lc.usable(c, coh))
        if len(cs) < 3:
            continue
        x = [int(round(float(s[c]) * int(coh.loc[c, "n_i"]))) for c in cs]
        n = [int(coh.loc[c, "n_i"]) for c in cs]
        p = [xi / ni for xi, ni in zip(x, n)]
        m = sum(x) / sum(n)
        v = [m * (1 - m) / ni for ni in n]
        w = [1 / vi for vi in v]
        mw = sum(wi * pi for wi, pi in zip(w, p)) / sum(w)
        Q = sum(wi * (pi - mw) ** 2 for wi, pi in zip(w, p))
        k = len(cs)
        tau2 = max(0.0, (Q - (k - 1)) / (sum(w) - sum(wi * wi for wi in w) / sum(w)))
        for c, xi, ni, pi, vi in zip(cs, x, n, p, v):
            B = 1.0 if tau2 == 0 else vi / (vi + tau2)
            th = B * mw + (1 - B) * pi
            rows.append({"dimension": dims.loc[d, "name"], "cohort": c, "group": coh.loc[c, "label"], "n": ni, "x_reconstructed": xi,
                         "raw_share": round(pi, 4), "dimension_mean": round(mw, 4), "tau": round(math.sqrt(tau2), 4), "Q": round(Q, 3),
                         "groups_in_dimension": k, "shrinkage_B": round(B, 4), "pooled_share": round(th, 4)})
    D = pd.DataFrame(rows)
    allshare = round(float(s[lc.ALL]), 4)
    D["all_respondents_share"] = allshare
    lc.write_csv(D, f"{OID}_q9_pooling.csv")

    S = D.groupby("dimension", sort=False).agg(raw_min=("raw_share", "min"), raw_max=("raw_share", "max"), pooled_min=("pooled_share", "min"),
                                               pooled_max=("pooled_share", "max"), tau=("tau", "first"), k=("groups_in_dimension", "first")).reset_index()
    lc.setup_plot()
    fig, ax = plt.subplots(figsize=(9, 5.4))
    for i, r in S.iterrows():
        y = len(S) - 1 - i
        ax.plot([r.raw_min * 100, r.raw_max * 100], [y + 0.15, y + 0.15], color=lc.C1, lw=5, solid_capstyle="butt")
        ax.plot([r.pooled_min * 100, r.pooled_max * 100], [y - 0.15, y - 0.15], color=lc.C2, lw=5, solid_capstyle="butt")
        if r.pooled_max - r.pooled_min < 0.002:
            ax.plot(r.pooled_min * 100, y - 0.15, marker="D", ms=6, color=lc.C2, mec=lc.INK)
        ax.text(max(r.raw_max, r.pooled_max) * 100 + 0.8, y, f"raw {r.raw_min:.0%}–{r.raw_max:.0%} → pooled {r.pooled_min:.0%}–{r.pooled_max:.0%} (τ = {r.tau:.3f}, {r.k} groups)",
                va="center", fontsize=8)
    ax.axvline(allshare * 100, color=lc.MUTED, ls="--", lw=1)
    ax.text(allshare * 100, -0.75, f"all respondents {allshare:.0%}", fontsize=8, color=lc.MUTED, ha="center", va="top")
    ax.set_yticks(range(len(S)), list(S.dimension[::-1]), fontsize=8.5)
    ax.set_xlim(0, 60)
    ax.set_xlabel("Share saying meetings are 'Frequently' valuable and live up to expectations (Q9), %  — upper bar raw range, lower bar after pooling")
    ax.set_title("Is the meeting worth it? Group differences once sampling noise is removed (Q9, Agree)", loc="left", fontsize=11)
    lc.footer(fig, f"{OID} · BY03 partial pooling (Gelman et al. 2013, ch. 5); DerSimonian & Laird (1986) τ · data: 04_analytics_library/outputs/T01/gate_profile.csv · "
              "dimensions with ≥ 3 groups of n ≥ 25 · group-level; groups of different dimensions overlap (R07)")
    lc.save(fig, f"{OID}_q9_pooling.svg")
    print(OID, "all", allshare); print(S.to_string())


if __name__ == "__main__":
    main()
