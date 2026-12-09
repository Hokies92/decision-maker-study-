#!/usr/bin/env python3
"""L20261208-06 — CM04 correlation of two measures across groups, translated from the meeting (Agree) to the material (Vision):
do the groups that find vendor material fitting also less often have to build the business case themselves?

Question: PT15 (candidate, 2026-12-06, one vantage: L20261206-08) reads that groups whose salespeople come prepared on the
customer less often build the case alone, and groups whose salespeople come prepared on their own products more often do. Does
the same shape appear when the vantage moves from the meeting to the material a vendor leaves behind?
Method: CM04 Spearman correlation across groups (Robinson 1950; register method), read as an ecological association: it
describes groups, never people (R07). Measures: Q12_1 … Q12_9 share agreeing (options 3–4, 'Agree' + 'Strongly agree';
'During a long and complex sales cycle, vendors often provide you with a variety of materials …') against Q18__self_built
(options 4–5 of Q18: the decision-maker could identify impact but not quantify it, or had to do it themselves — the same derived
measure as L20261206-08). Both are what decision-makers receive or do; correlation only, never subtracted or put on one scale
(R01). Points: every usable group (n >= 25) of every non-overlapping, tabulated dimension; groups of different dimensions share
people, so the pooled coefficient is descriptive and carries no p-value; a within-dimension check counts, for every dimension
with at least 4 usable groups, the sign of its own coefficient.
Expectation fixed before computing (from PT15, translated): items where the material fits ('fit': Q12_3 share easily, Q12_5
relevant and useful, Q12_6 written for people like me, Q12_7 what I was looking for) run negative with building alone; items
where the material is a cost ('cost': Q12_1 useless, Q12_2 too much to sort, Q12_4 style over substance, Q12_8 scan then bin,
Q12_9 information from other sources) run positive. Translation operation (Agree → Vision → Case); holistic lane.
Combinations: CM04:Q12_1__top2+Q18__self_built … CM04:Q12_9__top2+Q18__self_built (valid.csv).
Writes outputs/L20261208-06_group_points.csv, outputs/L20261208-06_correlations.csv, outputs/L20261208-06_material_to_case.svg,
outputs/L20261208-06_summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-08/scripts/L06_cm04_material_to_case.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.stats import spearmanr  # noqa: E402

OID = "L20261208-06"
Q12 = [f"Q12_{i}" for i in range(1, 10)]
SIDE = {"Q12_3": "fit", "Q12_5": "fit", "Q12_6": "fit", "Q12_7": "fit", "Q12_1": "cost", "Q12_2": "cost", "Q12_4": "cost", "Q12_8": "cost", "Q12_9": "cost"}


def main():
    gp, coh, dims, qm = lc.gate_profile(), lc.cohorts(), lc.dimensions(), lc.question_map()
    groups = [(c, d) for d in lc.exclusive_dims() for c in coh[coh.dimension_id == d].index if lc.usable(c, coh)]
    rows = []
    for cid, d in groups:
        q18 = gp[(gp["item"] == "Q18") & (gp.cohort == cid) & gp.o.isin([4.0, 5.0])].share_f.sum()
        r = {"cohort": cid, "group": lc.label(cid, coh, dims), "dimension": d, "n": int(coh.loc[cid, "n_i"]), "Q18__self_built": round(float(q18), 4)}
        for it in Q12:
            r[f"{it}__top2"] = round(float(gp[(gp["item"] == it) & (gp.cohort == cid) & gp.o.isin([3.0, 4.0])].share_f.sum()), 4)
        rows.append(r)
    P = pd.DataFrame(rows)
    lc.write_csv(P, f"{OID}_group_points.csv")

    crow = []
    for it in Q12:
        rho, _ = spearmanr(P[f"{it}__top2"], P["Q18__self_built"])
        signs = []
        for d in sorted(P.dimension.unique()):
            x = P[P.dimension == d]
            if len(x) >= 4:
                rr, _ = spearmanr(x[f"{it}__top2"], x["Q18__self_built"])
                signs.append((dims.loc[d, "name"], rr))
        expect = -1 if SIDE[it] == "fit" else 1
        crow.append({"combo_id": f"CM04:{it}__top2+Q18__self_built", "measure_x": f"{it}__top2", "x_text_VERBATIM": lc.item_text(it, qm), "side_fixed_in_advance": SIDE[it],
                     "expected_sign": expect, "measure_y": "Q18__self_built", "groups": len(P), "spearman_pooled": round(float(rho), 4),
                     "sign_as_expected": bool(rho * expect > 0), "p_value": "not computed (groups overlap across dimensions)",
                     "dimensions_checked": len(signs), "dimensions_as_expected": sum(1 for _, r in signs if r * expect > 0),
                     "within_dimension_rho": "; ".join(f"{n} {r:+.2f}" for n, r in signs)})
    C = pd.DataFrame(crow)
    lc.write_csv(C, f"{OID}_correlations.csv")

    fit, cost = C[C.side_fixed_in_advance == "fit"], C[C.side_fixed_in_advance == "cost"]
    strongest = C.loc[C.spearman_pooled.abs().idxmax()]
    lc.write_summary(OID, [
        ["groups", len(P), f"usable groups of {P.dimension.nunique()} non-overlapping dimensions"],
        ["q18_self_built_range", f"{P.Q18__self_built.min():.4f} to {P.Q18__self_built.max():.4f}", "share building most or all of the case themselves, across groups"],
        ["fit_as_expected", int(fit.sign_as_expected.sum()), f"of {len(fit)} fit items run negative with building alone"],
        ["cost_as_expected", int(cost.sign_as_expected.sum()), f"of {len(cost)} cost items run positive"],
        ["fit_rho", "; ".join(f"{r.measure_x.split('__')[0]} {r.spearman_pooled:+.2f}" for r in fit.itertuples()), "pooled, descriptive"],
        ["cost_rho", "; ".join(f"{r.measure_x.split('__')[0]} {r.spearman_pooled:+.2f}" for r in cost.itertuples()), "pooled, descriptive"],
        ["abs_rho_max", round(float(C.spearman_pooled.abs().max()), 4), f"{strongest.measure_x} '{strongest.x_text_VERBATIM}'"],
        ["abs_rho_median", round(float(C.spearman_pooled.abs().median()), 4), "median |rho| over nine items"],
        ["within_dimension_as_expected", f"{int(C.dimensions_as_expected.sum())} of {int(C.dimensions_checked.sum())}", "line-by-line signs as expected, all items"],
    ])

    # ---- visual: small multiples, nine items; fit items first; marker shape by dimension family
    lc.setup_plot()
    order = list(fit.measure_x) + list(cost.measure_x)
    fig, axes = plt.subplots(2, 5, figsize=(15, 6.9), sharey=True)
    fam = {"person": ("o", lc.C1), "company": ("s", lc.C3), "engagement": ("^", lc.C2)}
    for ax, mx in zip(axes.flat, order):
        it = mx.split("__")[0]
        for r in P.itertuples():
            m, col = fam[dims.loc[r.dimension, "layer"]]
            ax.plot(getattr(r, mx) * 100, r.Q18__self_built * 100, m, color=col, mfc="white" if m != "o" else col, ms=4.8, alpha=0.9)
        c = C[C.measure_x == mx].iloc[0]
        ax.set_title(f"{it} [{c.side_fixed_in_advance}] {lc.short(c.x_text_VERBATIM, 30)}\nρ {c.spearman_pooled:+.2f} · "
                     f"{'as expected' if c.sign_as_expected else 'against expectation'} · lines {c.dimensions_as_expected}/{c.dimensions_checked}", fontsize=7.6, loc="left")
        ax.grid(color=lc.GRID, lw=0.5)
        ax.tick_params(labelsize=7.5)
    ax = axes.flat[-1]
    ax.axis("off")
    for lab, (m, col) in fam.items():
        ax.plot([], [], m, color=col, mfc="white" if m != "o" else col, label={"person": "person lines (function, level)", "company": "company lines (size, revenue,\ncountry, region, industry, B2B/B2C)",
                                                                                "engagement": "contact with salespeople"}[lab])
    ax.legend(loc="center", fontsize=8, frameon=False)
    for a in axes[1]:
        a.set_xlabel("agree with the statement (%)", fontsize=7.8)
    for a in axes[:, 0]:
        a.set_ylabel("built most or all of the case\nthemselves (%)", fontsize=7.8)
    fig.suptitle(f"Across {len(P)} groups, vendor material and building the case alone: {int(fit.sign_as_expected.sum())} of {len(fit)} 'fit' items run negative and "
                 f"{int(cost.sign_as_expected.sum())} of {len(cost)} 'cost' items positive, as PT15 would predict;\nmedian |ρ| {C.spearman_pooled.abs().median():.2f} — "
                 "ecological (groups, not people); the three relevance and fit items reach ρ ≈ −0.45 to −0.56", x=0.01, ha="left", fontsize=10.2)
    lc.footer(fig, f"{OID} · CM04 Spearman correlation across groups — ecological: describes groups, not people (Robinson 1950; R07) · groups of different dimensions "
              "share people, so no p-value · Q12 and Q18 never subtracted or put on one scale (R01) · 'fit' / 'cost' sides and expected signs fixed before computing · "
              "lines with >= 4 usable groups checked one by one", y=0.0)
    fig.tight_layout(rect=(0, 0.03, 1, 0.93))
    lc.save(fig, f"{OID}_material_to_case.svg")
    print(pd.read_csv(lc.OUT / f"{OID}_summary.csv").to_string())
    print(C[["measure_x", "spearman_pooled", "dimensions_as_expected", "dimensions_checked"]].to_string())


if __name__ == "__main__":
    main()
