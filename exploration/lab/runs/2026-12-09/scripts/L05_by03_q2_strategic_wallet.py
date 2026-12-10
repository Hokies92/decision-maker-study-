#!/usr/bin/env python3
"""L20261209-05 — BY03 partial pooling across groups, on Q2 (Baseline): does being a strategic provider earn more of the
customer's spending — and, once sampling noise is taken out, for whom does it earn more?

Question: Q2 'Does your firm generally spend more money with strategic providers than with other vendors?' (VERBATIM; six options
from 'Yes, significantly more' to 'No, moderately or significantly less'). The vendor's word is 'share of wallet; account expansion'
(lexicon L04, INFERRED): become strategic and the wallet follows. Identity operation: the vendor's promise taken at its word, read
at two cut-points of the decision-maker's own scale — 'Yes, significantly more' (option 1) and 'more at all' (options 1–3).
Rotation: every non-overlapping dimension with at least 3 groups of n >= 25. The 2026-12-06 run (L20261206-04, EC04) read Q2 for all
319 and by contact frequency; whether the groups differ once noise is removed is new.
Method: BY03 partial pooling (Gelman et al. 2013, ch. 5): within each dimension each group's share is pulled toward the dimension mean
in proportion to its sampling noise, the between-group variance estimated by the DerSimonian & Laird (1986) moment estimator on the
share scale (carried unchanged from L20261203-06, commit c682174). tau = 0 means the groups' spread is no larger than sampling alone
gives. Counts reconstructed as round(share × n). Group-level only; groups of different dimensions share people (R07).
Combination: BY03:Q2 (valid.csv, valid_with_condition R07/R05).
Writes outputs/L20261209-05_q2_pooling.csv, outputs/L20261209-05_q2_pooling.svg, outputs/L20261209-05_summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-09/scripts/L05_by03_q2_strategic_wallet.py
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261209-05"
ITEM = "Q2"
CUTS = {"significantly_more": ([1.0], "'Yes, significantly more'"), "more_at_all": ([1.0, 2.0, 3.0], "'Yes' — significantly, moderately or somewhat more")}


def pool(x, n):
    p = [xi / ni for xi, ni in zip(x, n)]
    m = sum(x) / sum(n)
    v = [m * (1 - m) / ni for ni in n]
    w = [1 / vi for vi in v]
    mw = sum(wi * pi for wi, pi in zip(w, p)) / sum(w)
    Q = sum(wi * (pi - mw) ** 2 for wi, pi in zip(w, p))
    k = len(x)
    tau2 = max(0.0, (Q - (k - 1)) / (sum(w) - sum(wi * wi for wi in w) / sum(w)))
    out = []
    for pi, vi in zip(p, v):
        B = 1.0 if tau2 == 0 else vi / (vi + tau2)
        out.append((pi, B, B * mw + (1 - B) * pi))
    return mw, Q, tau2, out


def main():
    gp, coh, dims = lc.gate_profile(), lc.cohorts(), lc.dimensions()
    q = gp[(gp["item"] == ITEM)].dropna(subset=["o"])
    rows = []
    for cut, (opts, lab) in CUTS.items():
        s = q[q.o.isin(opts)].groupby("cohort").share_f.sum()
        for d in lc.exclusive_dims():
            cs = sorted(c for c in coh.index if coh.loc[c, "dimension_id"] == d and lc.usable(c, coh))
            if len(cs) < 3:
                continue
            n = [int(coh.loc[c, "n_i"]) for c in cs]
            x = [int(round(float(s[c]) * ni)) for c, ni in zip(cs, n)]
            mw, Q, tau2, out = pool(x, n)
            for c, xi, ni, (pi, B, th) in zip(cs, x, n, out):
                rows.append({"cut": cut, "cut_label": lab, "dimension": dims.loc[d, "name"], "cohort": c, "group": coh.loc[c, "label"], "n": ni,
                             "x_reconstructed": xi, "raw_share": round(pi, 4), "dimension_mean": round(mw, 4), "Q": round(Q, 3), "groups_in_dimension": len(cs),
                             "tau": round(math.sqrt(tau2), 4), "shrinkage_B": round(B, 4), "pooled_share": round(th, 4), "all_respondents_share": round(float(s[lc.ALL]), 4)})
    D = pd.DataFrame(rows)
    lc.write_csv(D, f"{OID}_q2_pooling.csv")
    S = D.groupby(["cut", "dimension"], sort=False).agg(raw_min=("raw_share", "min"), raw_max=("raw_share", "max"), pooled_min=("pooled_share", "min"),
                                                         pooled_max=("pooled_share", "max"), tau=("tau", "first"), k=("groups_in_dimension", "first")).reset_index()
    out = [["dimensions", int(S.dimension.nunique()), "non-overlapping dimensions with >= 3 groups of n >= 25"]]
    for cut in CUTS:
        x = S[S.cut == cut]
        a = D[D.cut == cut].iloc[0].all_respondents_share
        pos = x[x.tau > 0]
        out.append([f"all_{cut}", f"{a:.4f}", CUTS[cut][1] + ", all 319"])
        out.append([f"dims_tau_positive_{cut}", len(pos), "; ".join(f"{r.dimension} τ {r.tau:.3f}: pooled {r.pooled_min:.3f}–{r.pooled_max:.3f}" for r in pos.itertuples()) or "none"])
        out.append([f"dims_tau_zero_{cut}", int((x.tau == 0).sum()), "; ".join(x[x.tau == 0].dimension) or "none"])
        out.append([f"raw_range_{cut}", f"{D[D.cut == cut].raw_share.min():.4f} to {D[D.cut == cut].raw_share.max():.4f}", "across all usable groups in these dimensions"])
        out.append([f"pooled_range_{cut}", f"{D[D.cut == cut].pooled_share.min():.4f} to {D[D.cut == cut].pooled_share.max():.4f}", "after partial pooling"])
    cf = D[(D.cut == "significantly_more") & (D.dimension == "Frequency of contact with salespeople")]
    out.append(["contact_frequency_significantly_more", "; ".join(f"{r.group} raw {r.raw_share:.3f} → {r.pooled_share:.3f}" for r in cf.itertuples()),
                "the line PT18 reads (direction unknown)"])
    lc.write_summary(OID, out)

    # ---- visual: two panels (cuts); per dimension raw range (upper) and pooled range (lower)
    lc.setup_plot()
    fig, axes = plt.subplots(1, 2, figsize=(14, 5.8), sharey=True)
    dl = list(dict.fromkeys(S.dimension))
    for ax, cut in zip(axes, CUTS):
        x = S[S.cut == cut].set_index("dimension").loc[dl].reset_index()
        a = D[D.cut == cut].iloc[0].all_respondents_share
        for i, r in x.iterrows():
            y = len(x) - 1 - i
            ax.plot([r.raw_min * 100, r.raw_max * 100], [y + 0.15, y + 0.15], color=lc.C1, lw=5, solid_capstyle="butt")
            ax.plot([r.pooled_min * 100, r.pooled_max * 100], [y - 0.15, y - 0.15], color=lc.C2, lw=5, solid_capstyle="butt")
            if r.pooled_max - r.pooled_min < 0.002:
                ax.plot(r.pooled_min * 100, y - 0.15, marker="D", ms=6, color=lc.C2, mec=lc.INK)
            ax.text(103, y, f"τ {r.tau:.3f}" + (" (no spread beyond noise)" if r.tau == 0 else ""), va="center", fontsize=7.6)
        ax.axvline(a * 100, color=lc.MUTED, ls="--", lw=1)
        ax.text(a * 100, -0.8, f"all 319: {a * 100:.0f}%", fontsize=8, color=lc.MUTED, ha="center", va="top")
        ax.set_xlim(0, 135)
        ax.set_xticks(range(0, 101, 20))
        ax.grid(axis="x", color=lc.GRID, lw=0.5)
        ax.set_title(CUTS[cut][1], loc="left", fontsize=9.6)
        ax.set_xlabel("% of the group: upper bar raw range, lower bar pooled (◆ one value)", fontsize=8)
    axes[0].set_yticks(range(len(dl)), dl[::-1], fontsize=8.4)
    axes[0].set_ylim(-1.3, len(dl) - 0.4)
    npos = S[(S.cut == "significantly_more") & (S.tau > 0)].dimension.nunique()
    fig.suptitle(f"Q2 'Does your firm generally spend more money with strategic providers than with other vendors?' — once sampling noise is removed, "
                 f"groups differ on 'significantly more' along {npos} of {S.dimension.nunique()} lines", x=0.01, ha="left", fontsize=10.2)
    lc.footer(fig, f"{OID} · BY03 partial pooling (Gelman et al. 2013, ch. 5); DerSimonian & Laird (1986) τ on the share scale · dimensions with >= 3 groups of n >= 25 · "
              "group-level; groups of different dimensions share people (R07) · counts reconstructed from group shares", y=-0.01)
    fig.tight_layout(rect=(0, 0.03, 1, 0.94))
    lc.save(fig, f"{OID}_q2_pooling.svg")
    print(pd.read_csv(lc.OUT / f"{OID}_summary.csv")[["metric", "value", "note"]].to_string())


if __name__ == "__main__":
    main()
