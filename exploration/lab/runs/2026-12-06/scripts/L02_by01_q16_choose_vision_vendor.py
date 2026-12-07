#!/usr/bin/env python3
"""L20261206-02 — BY01 Posterior for a share: how often do decision-makers choose the vendor that worked with them to turn a
vision into a clear path to value — and what range of true shares is credible, in every group?

Question: Q16 ('How often do you choose a vendor who has worked with you to turn a vision into a clear path to value?') is
the most central question the lab had never focused on (L20261205-09). A vendor's 'vision selling' (lexicon L15, vendor
terms 'solution; value proposition; vision selling', INFERRED) assumes that the vendor who shapes the vision wins. What do
decision-makers report, and what range of the true share is credible?
Method: BY01 beta-binomial posterior for a share (Gelman et al. 2013). Prior Beta(1, 1) (uniform), stated. For all respondents
and every group of every non-overlapping, tabulated dimension with n >= 25 (R05): posterior mean and 95% equal-tailed credible
interval for 'Frequently' (option 4) and for 'Never' or 'Rarely' (options 1–2). For all respondents also the Dirichlet(1,1,1,1)
posterior of the four shares, from which P(share 'Frequently' >= 50%) and P('Frequently' > 'Never or rarely') are read
(200,000 draws, fixed seed — byte-identical on re-run). Counts are reconstructed as round(share × n).
Groups are shown side by side, never compared here (comparison is a different method; L20261204-08 tested Q16 on 11 lines and
its result is read from the snapshot in inputs/).
Operation: identity (the vendor's 'vision selling' claim taken at its word) then rotation (every non-overlapping dimension).
Combination: BY01:Q16 (valid.csv).
Writes outputs/L20261206-02_q16_posteriors.csv, outputs/L20261206-02_q16_posteriors.svg, outputs/L20261206-02_summary.csv.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261206-02"
ITEM = "Q16"
DIFFMAP = "exploration/lab/runs/2026-12-06/inputs/from_2026-12-04/L20261204-08_difference_map.csv"


def main():
    gp = lc.gate_profile()
    coh = lc.cohorts()
    dims = lc.dimensions()
    groups = [(lc.ALL, "ALL")]
    for d in lc.exclusive_dims():
        for cid in coh[coh.dimension_id == d].index:
            if lc.usable(cid, coh):
                groups.append((cid, d))
    rows = []
    for cid, d in groups:
        n = int(coh.loc[cid, "n_i"])
        c = lc.counts(gp, ITEM, cid, n, options=[1.0, 2.0, 3.0, 4.0])
        nn = sum(c)
        for mid, k, lab in [("frequently", c[3], "Frequently"), ("never_or_rarely", c[0] + c[1], "Never or Rarely")]:
            p = lc.beta_post(k, nn)
            rows.append({"cohort": cid, "group": lc.label(cid, coh, dims), "dimension": d, "n": n, "n_counted": nn, "measure": mid,
                         "options_VERBATIM": lab, "count_reconstructed": k, "observed_share": round(k / nn, 4),
                         "posterior_mean": round(p["mean"], 4), "cri_lo": round(p["lo"], 4), "cri_hi": round(p["hi"], 4),
                         "prior": "Beta(1,1)"})
    D = pd.DataFrame(rows)
    lc.write_csv(D, f"{OID}_q16_posteriors.csv")

    # Dirichlet for all respondents
    call = lc.counts(gp, ITEM, lc.ALL, 319, options=[1.0, 2.0, 3.0, 4.0])
    rng = np.random.default_rng(20261206)
    draws = rng.dirichlet(np.array(call, float) + 1.0, size=200000)
    p_half = float((draws[:, 3] >= 0.5).mean())
    p_f_gt_low = float((draws[:, 3] > draws[:, 0] + draws[:, 1]).mean())
    p_occ_major = float((draws[:, 2] >= 0.5).mean())

    fr = D[D.measure == "frequently"]
    grp = fr[fr.cohort != lc.ALL]
    lo_g = grp.loc[grp.posterior_mean.idxmin()]
    hi_g = grp.loc[grp.posterior_mean.idxmax()]
    a = fr[fr.cohort == lc.ALL].iloc[0]
    al = D[(D.cohort == lc.ALL) & (D.measure == "never_or_rarely")].iloc[0]
    dm = lc.rd(DIFFMAP)
    dm = dm[dm["item"] == ITEM].drop_duplicates(["dimension"])
    differs = dm[dm.result == "differs (BH)"]
    lc.write_summary(OID, [
        ["all_frequently_posterior_mean", a.posterior_mean, f"95% CrI {a.cri_lo}–{a.cri_hi}; observed {a.observed_share}; prior Beta(1,1)"],
        ["all_never_or_rarely_posterior_mean", al.posterior_mean, f"95% CrI {al.cri_lo}–{al.cri_hi}"],
        ["all_occasionally_observed", round(call[2] / sum(call), 4), ""],
        ["p_frequently_at_least_half", p_half, "Dirichlet(1,1,1,1) posterior, 200,000 draws, seed 20261206"],
        ["p_occasionally_at_least_half", p_occ_major, ""],
        ["p_frequently_exceeds_never_or_rarely", p_f_gt_low, "two shares of one question (same people): read from the joint posterior, not subtracted"],
        ["groups_shown", len(grp), f"every usable group of {len(set(grp.dimension))} non-overlapping dimensions"],
        ["lowest_group_frequently", lo_g.posterior_mean, f"{lo_g.group}; CrI {lo_g.cri_lo}–{lo_g.cri_hi}"],
        ["highest_group_frequently", hi_g.posterior_mean, f"{hi_g.group}; CrI {hi_g.cri_lo}–{hi_g.cri_hi}"],
        ["groups_with_cri_upper_below_half", int((grp.cri_hi < 0.5).sum()), f"of {len(grp)}: the credible 'Frequently' share stays below 50%"],
        ["lines_differing_bh_from_L20261204-08", len(differs), "; ".join(f"{r.line} (V {r.cramers_v}, p_bh {r.p_bh})" for r in differs.itertuples()) or "none"],
    ])

    # ---- visual: forest of posterior 'Frequently' by group, grouped by dimension; All as a reference band
    lc.setup_plot()
    order = [(lc.ALL, "ALL")] + [g for g in groups if g[0] != lc.ALL]
    fig, ax = plt.subplots(figsize=(11.8, 0.27 * len(order) + 2.2))
    y = 0
    yt, yl = [], []
    prev = None
    for cid, d in order:
        if prev is not None and d != prev:
            y += 0.6
        r = fr[fr.cohort == cid].iloc[0]
        rl = D[(D.cohort == cid) & (D.measure == "never_or_rarely")].iloc[0]
        ax.plot([r.cri_lo * 100, r.cri_hi * 100], [y, y], color=lc.C1, lw=1.6)
        ax.plot(r.posterior_mean * 100, y, "o", color=lc.C1, ms=5.5)
        ax.plot([rl.cri_lo * 100, rl.cri_hi * 100], [y + 0.28, y + 0.28], color=lc.C2, lw=1.0)
        ax.plot(rl.posterior_mean * 100, y + 0.28, "s", mfc="white", color=lc.C2, ms=4.5)
        yt.append(y + 0.14)
        nm = "All respondents" if cid == lc.ALL else f"{lc.label(cid, coh, short=True)} · {dims.loc[d, 'name']}"
        yl.append(f"{lc.short(nm, 58)} (n {int(coh.loc[cid, 'n_i'])})")
        y += 1
        prev = d
    ax.axvspan(a.cri_lo * 100, a.cri_hi * 100, color=lc.C1, alpha=0.08, lw=0)
    ax.axvline(50, color=lc.INK, lw=0.8, ls="--")
    ax.text(50.5, -0.9, "half of the group", fontsize=7.5, color=lc.INK)
    ax.set_yticks(yt)
    ax.set_yticklabels(yl, fontsize=7.4)
    ax.invert_yaxis()
    ax.set_xlim(0, 80)
    ax.grid(axis="x", color=lc.GRID, lw=0.6)
    ax.set_xlabel("Posterior share of the group, 95% credible interval (prior Beta(1,1))")
    ax.plot([], [], "o-", color=lc.C1, label="'Frequently' choose the vendor who turned the vision into a path to value")
    ax.plot([], [], "s-", color=lc.C2, mfc="white", label="'Never' or 'Rarely'")
    ax.legend(loc="lower right", fontsize=8, frameon=True, framealpha=0.95)
    ax.set_title(f"Q16: about one in four decision-makers frequently chooses the vendor who turned their vision into a path to value "
                 f"(all {a.posterior_mean * 100:.0f}%, CrI {a.cri_lo * 100:.0f}–{a.cri_hi * 100:.0f}%);\nin {int((grp.cri_hi < 0.5).sum())} of {len(grp)} groups "
                 f"the credible share stays below half — the exception is {hi_g.group.split(' (')[0]} ({hi_g.posterior_mean * 100:.0f}%)", loc="left", fontsize=10.2)
    lc.footer(fig, f"{OID} · BY01 beta-binomial posterior (Gelman et al. 2013), prior Beta(1,1) · every usable group (n >= 25) of every non-overlapping dimension, "
              f"shown side by side, not compared here · L20261204-08 found {len(differs)} line(s) differing after BH: "
              f"{'; '.join(differs.line) or 'none'} · counts reconstructed as round(share × n) · group-level data", y=0.0)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    lc.save(fig, f"{OID}_q16_posteriors.svg")
    print(pd.read_csv(lc.OUT / f"{OID}_summary.csv").to_string())


if __name__ == "__main__":
    main()
