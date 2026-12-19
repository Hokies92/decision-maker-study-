#!/usr/bin/env python3
"""L20261218-04 — BY03 partial pooling across groups, on Q5 (Access): once sampling noise is taken out, which kinds of decision-maker
have most of their meeting requests screened out — and is the gatekeeper a trait of any segment?

Question: Q5 'In your best estimate, what percentage of the requests to meet with you are screened out by…' (VERBATIM, abridged; five
bands from '0%-20%' to '81%-100%'). The vendor's word is 'getting past the gatekeeper' (lexicon L06, INFERRED): screening is an obstacle
placed by someone else, to be got around. Inversion: the screen is the decision-maker's own filter; read who filters most. Two cut-points
of the decision-maker's own scale, fixed before results: 'most requests screened out' (61%-100%, options 4–5) and 'more than 40%'
(options 3–5). Rotation: every non-overlapping dimension with at least 3 groups of n >= 25. Earlier runs read Q5 inside each group
(L20261217-05, -08) and by level (PT13); partial pooling on Q5 is new.
Method: BY03 partial pooling (Gelman et al. 2013, ch. 5): within each dimension each group's share is pulled toward the dimension mean
in proportion to its sampling noise; between-group variance by the DerSimonian & Laird (1986) moment estimator on the share scale
(carried unchanged from L20261209-05, commit a7a86ef). tau = 0 means the groups' spread is no larger than sampling alone
gives. Counts reconstructed as round(share × n). Group-level only; groups of different dimensions share people (R07).
Combination: BY03:Q5 (valid.csv, valid_with_condition R07/R05).
Writes outputs/L20261218-04_pooling.csv, _pooling.svg, _summary.csv. No respondent is given a role level or stakeholder type.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261218-04"
ITEM = "Q5"
CUTS = {"most_screened": ([4.0, 5.0], "'61%-80%' or '81%-100%' screened out"), "over_40": ([3.0, 4.0, 5.0], "more than 40% screened out ('41%-60%' or higher)")}


def pool(x, n):
    """Carried unchanged from L20261209-05: DerSimonian–Laird tau² on the share scale and the shrinkage of each group toward the weighted mean."""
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
    valid = set(lc.rd("06_visualization/inventory/valid.csv").combo_id)
    assert "BY03:Q5" in valid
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
                rows.append({"cut": cut, "cut_label": lab, "dimension_id": d, "dimension": dims.loc[d, "name"], "cohort": c, "group": coh.loc[c, "label"], "n": ni,
                             "x_reconstructed": xi, "raw_share": round(pi, 4), "dimension_mean": round(mw, 4), "Q": round(Q, 3), "groups_in_dimension": len(cs),
                             "tau": round(math.sqrt(tau2), 4), "shrinkage_B": round(B, 4), "pooled_share": round(th, 4),
                             "all_respondents_share": round(float(s[lc.ALL]), 4), "combo_id": "BY03:Q5"})
    D = pd.DataFrame(rows)
    lc.write_csv(D, f"{OID}_pooling.csv")
    S = D.groupby(["cut", "dimension"], sort=False).agg(raw_min=("raw_share", "min"), raw_max=("raw_share", "max"), pooled_min=("pooled_share", "min"),
                                                         pooled_max=("pooled_share", "max"), tau=("tau", "first"), k=("groups_in_dimension", "first")).reset_index()
    out = [["dimensions", int(S.dimension.nunique()), "non-overlapping dimensions with >= 3 groups of n >= 25"]]
    for cut in CUTS:
        x = S[S.cut == cut]
        a = D[D.cut == cut].iloc[0].all_respondents_share
        pos = x[x.tau > 0]
        dd = D[D.cut == cut]
        out.append([f"all_{cut}", f"{a:.4f}", CUTS[cut][1] + ", all 319"])
        out.append([f"dims_tau_positive_{cut}", len(pos), "; ".join(f"{r.dimension} τ {r.tau:.3f}: pooled {r.pooled_min:.3f}–{r.pooled_max:.3f}" for r in pos.itertuples()) or "none"])
        out.append([f"dims_tau_zero_{cut}", int((x.tau == 0).sum()), "; ".join(x[x.tau == 0].dimension) or "none"])
        out.append([f"raw_range_{cut}", f"{dd.raw_share.min():.4f} to {dd.raw_share.max():.4f}",
                    f"lowest {lc.tagged(dd.loc[dd.raw_share.idxmin(), 'cohort'], coh)}; highest {lc.tagged(dd.loc[dd.raw_share.idxmax(), 'cohort'], coh)}"])
        out.append([f"pooled_range_{cut}", f"{dd.pooled_share.min():.4f} to {dd.pooled_share.max():.4f}",
                    f"lowest {lc.tagged(dd.loc[dd.pooled_share.idxmin(), 'cohort'], coh)}; highest {lc.tagged(dd.loc[dd.pooled_share.idxmax(), 'cohort'], coh)}"])
        lev = dd[dd.dimension_id == "D-LEVEL"]
        out.append([f"level_{cut}", "; ".join(f"{r.group} raw {r.raw_share:.3f} → {r.pooled_share:.3f}" for r in lev.itertuples()), "combined level (PT13 reads this line)"])
        emp = dd[dd.dimension_id == "D-EMPLOYEES"]
        out.append([f"employees_{cut}", "; ".join(f"{r.group} raw {r.raw_share:.3f} → {r.pooled_share:.3f}" for r in emp.itertuples()),
                    "company employees (PT58 reads this line; metric added after the first run, see report)"])
    lc.write_summary(OID, out)

    # ---- visual: two panels (cuts); per dimension raw range (upper bar) and pooled range (lower bar), tau printed
    lc.setup_plot()
    fig, axes = plt.subplots(1, 2, figsize=(14, 5.8), sharey=True)
    dl = list(dict.fromkeys(S.dimension))
    for ax, cut in zip(axes, CUTS):
        x = S[S.cut == cut].set_index("dimension").loc[dl].reset_index()
        a = D[D.cut == cut].iloc[0].all_respondents_share
        for i, r in x.iterrows():
            y = len(x) - 1 - i
            ax.plot([r.raw_min * 100, r.raw_max * 100], [y + 0.15, y + 0.15], color=lc.C1, lw=5, solid_capstyle="butt", label="raw range" if i == 0 else None)
            ax.plot([r.pooled_min * 100, r.pooled_max * 100], [y - 0.15, y - 0.15], color=lc.C2, lw=5, solid_capstyle="butt", label="pooled range" if i == 0 else None)
            if r.pooled_max - r.pooled_min < 0.002:
                ax.plot(r.pooled_min * 100, y - 0.15, marker="D", ms=6, color=lc.C2, mec=lc.INK)
            ax.text(83, y, f"τ {r.tau:.3f}" + (" (no spread beyond noise)" if r.tau == 0 else ""), va="center", fontsize=7.6)
        ax.axvline(a * 100, color=lc.MUTED, ls="--", lw=1)
        ax.text(a * 100, -0.8, f"all 319: {a * 100:.0f}%", fontsize=8, color=lc.MUTED, ha="center", va="top")
        ax.set_xlim(0, 115)
        ax.set_xticks(range(0, 81, 20))
        ax.grid(axis="x", color=lc.GRID, lw=0.5)
        ax.set_title(CUTS[cut][1], loc="left", fontsize=9.6)
        ax.set_xlabel("% of the group: upper bar raw range, lower bar pooled (◆ one value)", fontsize=8)
    axes[1].legend(loc="lower right", fontsize=7.6, frameon=True, framealpha=0.95)
    axes[0].set_yticks(range(len(dl)), dl[::-1], fontsize=8.4)
    axes[0].set_ylim(-1.3, len(dl) - 0.4)
    npos = S[(S.cut == "most_screened") & (S.tau > 0)].dimension.nunique()
    fig.suptitle(f"Q5 — what share of requests to meet are screened out: once sampling noise is removed, groups differ on 'most screened out' along {npos} of "
                 f"{S.dimension.nunique()} lines (Access)", x=0.01, ha="left", fontsize=10.2)
    lc.footer(fig, f"{OID} · BY03 partial pooling (Gelman et al. 2013, ch. 5); DerSimonian & Laird (1986) τ on the share scale · dimensions with >= 3 groups of n >= 25 · "
              "group-level; groups of different dimensions share people (R07) · counts reconstructed from group shares", y=-0.01)
    fig.tight_layout(rect=(0, 0.03, 1, 0.94))
    lc.save(fig, f"{OID}_pooling.svg")
    print(pd.read_csv(lc.OUT / f"{OID}_summary.csv")[["metric", "value", "note"]].to_string())


if __name__ == "__main__":
    main()
