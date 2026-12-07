#!/usr/bin/env python3
"""L20261206-08 — CM04 Correlation of two measures across groups: do the groups whose salespeople more often come prepared
(Agree) also less often have to build the business case themselves (Case)?

Question: a vendor treats preparation for the meeting ('account research; call prep', lexicon L11) and the business case
('business case; ROI calculator', L20) as separate stages owned by separate teams (INFERRED vendor view). Seen across the
groups of decision-makers, does what is received at Agree travel with what is received at Case?
Method: CM04 rank correlation of two measures across groups (Spearman), read as an ecological association (Robinson 1950): it
describes groups, never people (R07). Measures: Q8_1 … Q8_7 'Frequently' (topbox; 'When you meet with a vendor sales person,
in general how often are they prepared for the meeting with you in the following ways?') against Q18__self_built (options
4–5 of Q18: the decision-maker did most or all of the business justification themselves). Both are things decision-makers
receive — no comparison of 'valued' with 'received' (2026-12-03 review standard). Correlation only: the two measures are never
subtracted or put on one scale (R01). Points: every usable group (n >= 25) of every non-overlapping, tabulated dimension.
Because groups of different dimensions share people, the pooled coefficient is descriptive and carries no p-value; a
within-dimension check counts, for every dimension with at least 4 usable groups, the sign of its own Spearman coefficient.
Operation: translation (Agree → Case) across the cohort topology; holistic.
Combinations: CM04:Q8_1__topbox+Q18__self_built … CM04:Q8_7__topbox+Q18__self_built (valid.csv).
Writes outputs/L20261206-08_group_points.csv, outputs/L20261206-08_correlations.csv, outputs/L20261206-08_prep_to_case.svg,
outputs/L20261206-08_summary.csv.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.stats import spearmanr  # noqa: E402

OID = "L20261206-08"
Q8 = [f"Q8_{i}" for i in range(1, 8)]


def main():
    gp = lc.gate_profile()
    coh = lc.cohorts()
    dims = lc.dimensions()
    qm = lc.question_map()
    groups = [(c, d) for d in lc.exclusive_dims() for c in coh[coh.dimension_id == d].index if lc.usable(c, coh)]
    rows = []
    for cid, d in groups:
        q18 = gp[(gp["item"] == "Q18") & (gp.cohort == cid) & gp.o.isin([4.0, 5.0])].share_f.sum()
        r = {"cohort": cid, "group": lc.label(cid, coh, dims), "dimension": d, "n": int(coh.loc[cid, "n_i"]), "Q18__self_built": round(float(q18), 4)}
        for it in Q8:
            r[f"{it}__topbox"] = round(float(gp[(gp["item"] == it) & (gp.cohort == cid) & (gp.o == 4.0)].share_f.sum()), 4)
        rows.append(r)
    P = pd.DataFrame(rows)
    lc.write_csv(P, f"{OID}_group_points.csv")

    crow = []
    for it in Q8:
        rho, _ = spearmanr(P[f"{it}__topbox"], P["Q18__self_built"])
        signs = []
        for d in sorted(P.dimension.unique()):
            x = P[P.dimension == d]
            if len(x) >= 4:
                rr, _ = spearmanr(x[f"{it}__topbox"], x["Q18__self_built"])
                signs.append((dims.loc[d, "name"], rr))
        crow.append({"measure_x": f"{it}__topbox", "x_text_VERBATIM": lc.item_text(it, qm), "measure_y": "Q18__self_built", "groups": len(P),
                     "spearman_pooled": round(float(rho), 4), "p_value": "not computed (groups overlap across dimensions)",
                     "dimensions_checked": len(signs), "dimensions_negative": sum(1 for _, r in signs if r < 0),
                     "within_dimension_rho": "; ".join(f"{n} {r:+.2f}" for n, r in signs)})
    C = pd.DataFrame(crow)
    lc.write_csv(C, f"{OID}_correlations.csv")

    neg = C[C.spearman_pooled < 0]
    strongest = C.loc[C.spearman_pooled.abs().idxmax()]
    q83 = C[C.measure_x == "Q8_3__topbox"].iloc[0]
    q81 = C[C.measure_x == "Q8_1__topbox"].iloc[0]
    lc.write_summary(OID, [
        ["groups", len(P), f"usable groups of {P.dimension.nunique()} non-overlapping dimensions"],
        ["q18_self_built_range", f"{P.Q18__self_built.min():.4f} to {P.Q18__self_built.max():.4f}", "share building most or all of the case themselves, across groups"],
        ["measures_negative", len(neg), f"of {len(C)} Q8 measures: groups more often prepared-for build the case themselves less often"],
        ["rho_q8_3_my_business", q83.spearman_pooled, f"within-dimension negative {q83.dimensions_negative} of {q83.dimensions_checked}"],
        ["rho_q8_1_own_products", q81.spearman_pooled, f"within-dimension negative {q81.dimensions_negative} of {q81.dimensions_checked}"],
        ["strongest", strongest.spearman_pooled, f"{strongest.measure_x} '{strongest.x_text_VERBATIM}'"],
        ["all_rho", "; ".join(f"{r.measure_x.split('__')[0]} {r.spearman_pooled:+.2f}" for r in C.itertuples()), "pooled, descriptive"],
    ])

    # ---- visual: small multiples, one per Q8 measure; marker shape by dimension family
    lc.setup_plot()
    fig, axes = plt.subplots(2, 4, figsize=(13.2, 6.9), sharey=True)
    fam = {"person": ("o", lc.C1), "company": ("s", lc.C3), "engagement": ("^", lc.C2)}
    for ax, it in zip(axes.flat, Q8):
        for r in P.itertuples():
            m, col = fam[dims.loc[r.dimension, "layer"]]
            ax.plot(getattr(r, f"{it}__topbox") * 100, r.Q18__self_built * 100, m, color=col, mfc="white" if m != "o" else col, ms=5, alpha=0.9)
        c = C[C.measure_x == f"{it}__topbox"].iloc[0]
        ax.set_title(f"{it} {lc.short(c.x_text_VERBATIM, 34)}\nρ {c.spearman_pooled:+.2f} · negative in {c.dimensions_negative}/{c.dimensions_checked} lines", fontsize=8, loc="left")
        ax.grid(color=lc.GRID, lw=0.5)
        ax.tick_params(labelsize=7.5)
    ax = axes.flat[-1]
    ax.axis("off")
    for k, (lab, (m, col)) in enumerate(fam.items()):
        ax.plot([], [], m, color=col, mfc="white" if m != "o" else col, label={"person": "person lines (function, level)", "company": "company lines (size, revenue, country, region, industry, B2B/B2C)",
                                                                                "engagement": "contact with salespeople"}[lab])
    ax.legend(loc="center", fontsize=8, frameon=False)
    for a in axes[1]:
        a.set_xlabel("salespeople 'Frequently' prepared this way (%)", fontsize=7.8)
    for a in axes[:, 0]:
        a.set_ylabel("built most or all of the case themselves (%)", fontsize=7.8)
    mostneg = C.loc[C.spearman_pooled.idxmin()]
    fig.suptitle(f"Across {len(P)} groups: where salespeople more often know their own products, more decision-makers build the case themselves (ρ {q81.spearman_pooled:+.2f});\n"
                 f"preparation on the customer points the other way in {len(neg)} of 7 measures (down to ρ {mostneg.spearman_pooled:+.2f}, "
                 f"'{lc.short(mostneg.x_text_VERBATIM, 40)}') — weak, ecological", x=0.01, ha="left", fontsize=10.2)
    lc.footer(fig, f"{OID} · CM04 Spearman correlation across groups — ecological: describes groups, not people (Robinson 1950; R07) · groups of different dimensions share "
              "people, so no p-value · Q8 and Q18 are both 'received': correlation only, never subtracted (R01) · within-line signs for lines with >= 4 usable groups", y=0.0)
    fig.tight_layout(rect=(0, 0.03, 1, 0.95))
    lc.save(fig, f"{OID}_prep_to_case.svg")
    print(pd.read_csv(lc.OUT / f"{OID}_summary.csv").to_string())
    print(C.to_string())


if __name__ == "__main__":
    main()
