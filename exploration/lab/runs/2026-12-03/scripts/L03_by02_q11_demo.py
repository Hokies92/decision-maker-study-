#!/usr/bin/env python3
"""L20261203-03 — BY02 probability one group's share exceeds another's, on Q11_6 (Agree): 'The presentation or demo
was compelling' as what makes a meeting valuable.

Combination: BY02:Q11_6 (valid.csv). Operation: IDENTITY — the vendor's own view of the valuable meeting (the demo;
lexicon L12 'pitch; demo; presentation'), tested from inside the study: does any group of decision-makers hold that view?
Pairs (non-overlapping within each dimension, both n >= 25 — R05, R06): ITDM vs BDM (function); North America vs Europe
(region). Counts are reconstructed as round(share × n) from the group table (the share is published to 4 decimals).
Model: Beta(1 + x, 1 + n − x) for each group (uniform prior; Gelman et al. 2013); P(A > B) = ∫ f_A(t) F_B(t) dt on a
fixed 20,001-point grid (deterministic). 95% equal-tailed credible intervals for each share.
Usage: python3 -I exploration/lab/runs/2026-12-03/scripts/L03_by02_q11_demo.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.stats import beta  # noqa: E402

OID = "L20261203-03"
PAIRS = [("C-FUNCTION-ITDM", "C-FUNCTION-BDM"), ("C-REGION-NORTH-AMERICA", "C-REGION-EUROPE")]
ITEM = "Q11_6"


def main():
    gp, coh, dims = lc.gate_profile(), lc.cohorts(), lc.dimensions()
    s = gp[gp["item"] == ITEM].set_index("cohort").share_f
    t = np.linspace(0, 1, 20001)
    rows, post = [], {}
    for c in [lc.ALL] + [c for p in PAIRS for c in p]:
        n = int(coh.loc[c, "n_i"])
        x = int(round(float(s[c]) * n))
        lo, hi = beta.ppf([0.025, 0.975], 1 + x, 1 + n - x)
        post[c] = (x, n)
        rows.append({"row": "group", "cohort": c, "group": lc.label(c, coh, dims), "n": n, "x_reconstructed": x, "share": round(float(s[c]), 4),
                     "posterior_mean": round((1 + x) / (2 + n), 4), "cri95_low": round(float(lo), 4), "cri95_high": round(float(hi), 4),
                     "p_a_gt_b": ""})
    for a, b in PAIRS:
        (xa, na), (xb, nb) = post[a], post[b]
        fa = beta.pdf(t, 1 + xa, 1 + na - xa)
        Fb = beta.cdf(t, 1 + xb, 1 + nb - xb)
        p = float(np.trapezoid(fa * Fb, t))
        rows.append({"row": "pair", "cohort": f"{a} > {b}", "group": f"{lc.label(a, coh, dims)} > {lc.label(b, coh, dims)}", "n": na + nb,
                     "x_reconstructed": "", "share": "", "posterior_mean": "", "cri95_low": "", "cri95_high": "", "p_a_gt_b": round(p, 4)})
    D = pd.DataFrame(rows)
    lc.write_csv(D, f"{OID}_q11_6_demo.csv")

    lc.setup_plot()
    G = D[D.row == "group"].reset_index(drop=True)
    P = D[D.row == "pair"].reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(8.4, 3.9))
    marks = ["D", "o", "s", "^", "v"]
    for i, r in G.iterrows():
        y = len(G) - 1 - i
        ax.plot([r.cri95_low * 100, r.cri95_high * 100], [y, y], color=lc.INK, lw=1.4)
        ax.plot(r.posterior_mean * 100, y, marker=marks[i], color=lc.C2 if i == 0 else lc.C1, ms=8, mec=lc.INK)
        ax.text(r.cri95_high * 100 + 1, y, f"{r.share:.0%} observed (n = {r.n}); 95% interval {r.cri95_low:.0%}–{r.cri95_high:.0%}", va="center", fontsize=8.5)
    ax.set_yticks(range(len(G)), [g for g in G.group[::-1]], fontsize=8.5)
    ax.set_xlim(0, 60)

    ax.set_title("The vendor's valuable meeting, tested in every group (Q11_6, Agree)", loc="left", fontsize=11)
    txt = "   ".join(f"P({r.group.split(' (')[0]} > {r.group.split(' > ')[1].split(' (')[0]}) = {float(r.p_a_gt_b):.2f}" for r in P.itertuples())
    ax.set_xlabel("Share saying 'the presentation or demo was compelling' makes a meeting valuable (Q11_6), %\n\n" + txt)
    lc.footer(fig, f"{OID} · BY02 posterior comparison, Beta(1+x, 1+n−x) (Gelman et al. 2013) · data: 04_analytics_library/outputs/T01/gate_profile.csv · "
              "counts reconstructed as round(share × n) · non-overlapping pairs only (R06) · group-level", y=-0.16)
    lc.save(fig, f"{OID}_q11_6_demo.svg")
    print(OID, D.to_dict("records"))


if __name__ == "__main__":
    main()
