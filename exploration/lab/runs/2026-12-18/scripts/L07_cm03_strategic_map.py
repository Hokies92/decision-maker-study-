#!/usr/bin/env python3
"""L20261218-07 — CM03 principal components of group profiles on Q1 (Baseline): along what line do the vendor's segments differ on what
makes a vendor 'strategic, value-added' — and is that line more than drawing groups from the same 319 gives?

Question. L20261218-02 reads Q1 one group at a time (what each ranks first). Holistic, on one map: when the published groups differ on
what makes a vendor strategic, what is the axis of difference — the vendor's positioning against the decision-maker's business, the
basics of working together against both, or something else — and which segment keys sit at its ends?

Method: CM03 principal components of cohort profiles (Jolliffe 2002), engine combination CM03:Q1_1+…+Q1_11 (valid.csv, checked). Each of
the 39 usable groups (n >= 25, 11 non-overlapping dimensions) is a profile of the ten quality shares (Q1_1–Q1_10; 'Other' Q1_11 left out,
fixed before results); profile minus the all-319 profile, scaled by sqrt(n) so sampling noise is of comparable size in every group (the
map step of L20261211-08, carried unchanged); SVD. Loadings tell which qualities set the axis; scores place the groups.
Null fixed before results (lab default since 2026-12-16, subsample null): every group's count on every quality redrawn 500 times without
replacement from the 319 (hypergeometric per quality; qualities independent — the within-person correlation is unknown, R04), mapped the
same way; the first axis counts as structure only if its share of variation exceeds the null 95th percentile.
Classes of the qualities (INFERRED), the same as L20261218-02: decision-maker's words (L03): Q1_2, Q1_3; working together: Q1_4, Q1_6, Q1_7,
Q1_9, Q1_10; vendor's positioning: Q1_1, Q1_5, Q1_8.
Several answers: shares are never added across qualities (R03). Groups of different dimensions share respondents (R07): the map
describes published groups, not people. No respondent is given a role level or stakeholder type.
Writes outputs/L20261218-07_scores.csv, _loadings.csv, _map.svg, _summary.csv.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261218-07"
ITEMS = [f"Q1_{k}" for k in range(1, 11)]
DRAWS = 500
SEED = 20261218
CLASS = {"Q1_2": "decision-maker's words (L03)", "Q1_3": "decision-maker's words (L03)", "Q1_4": "working together", "Q1_6": "working together",
         "Q1_7": "working together", "Q1_9": "working together", "Q1_10": "working together", "Q1_1": "vendor's positioning", "Q1_5": "vendor's positioning",
         "Q1_8": "vendor's positioning"}


def svd_map(P, ns):
    Z = P * np.sqrt(ns)[:, None]
    Z = Z - Z.mean(0)
    U, s, Vt = np.linalg.svd(Z, full_matrices=False)
    var = s ** 2 / (s ** 2).sum()
    return U * s, Vt, var


def main():
    valid = set(lc.rd("06_visualization/inventory/valid.csv").combo_id)
    assert "CM03:" + "+".join(f"Q1_{k}" for k in range(1, 12)) in valid
    gp, coh, qm = lc.gate_profile(), lc.cohorts(), lc.question_map()
    groups = lc.groups39(coh)
    ns = np.array([int(coh.loc[g, "n_i"]) for g in groups], float)
    sh = gp[gp["item"].isin(ITEMS)].groupby(["item", "cohort"]).share_f.max()
    allp = np.array([float(sh.loc[(i, lc.ALL)]) for i in ITEMS])
    X = np.array([[float(sh.loc[(i, g)]) for i in ITEMS] for g in groups])
    S, Vt, var = svd_map(X - allp, ns)
    # sign convention fixed before results: axis 1 oriented so that the vendor's positioning qualities load positive on average
    pos_ix = [ITEMS.index(i) for i in ITEMS if CLASS[i] == "vendor's positioning"]
    for k in range(2):
        if Vt[k, pos_ix].mean() < 0:
            Vt[k] *= -1
            S[:, k] *= -1
    rng = np.random.default_rng(SEED)
    allk = np.round(allp * 319).astype(int)
    null1 = np.empty(DRAWS)
    for t in range(DRAWS):
        Xn = np.array([[rng.hypergeometric(allk[j], 319 - allk[j], int(n)) / n for j in range(len(ITEMS))] for n in ns])
        null1[t] = svd_map(Xn - allp, ns)[2][0]
    p95 = float(np.quantile(null1, 0.95))
    p = (1 + int((null1 >= var[0]).sum())) / (DRAWS + 1)
    Sc = pd.DataFrame({"cohort": groups, "group": [coh.loc[g, "label"] for g in groups], "dimension": [coh.loc[g, "dimension_id"] for g in groups], "n": ns.astype(int),
                       "axis1": np.round(S[:, 0], 4), "axis2": np.round(S[:, 1], 4)})
    for j, i in enumerate(ITEMS):
        Sc[i] = np.round(X[:, j], 4)
    lc.write_csv(Sc, f"{OID}_scores.csv")
    Ld = pd.DataFrame({"item": ITEMS, "item_text_VERBATIM": [lc.item_text(i, qm) for i in ITEMS], "class_INFERRED": [CLASS[i] for i in ITEMS],
                       "all_319_share": np.round(allp, 4), "loading_axis1": np.round(Vt[0], 4), "loading_axis2": np.round(Vt[1], 4)})
    lc.write_csv(Ld, f"{OID}_loadings.csv")
    L1 = Ld.sort_values("loading_axis1")
    cls_load = Ld.groupby("class_INFERRED").loading_axis1.mean()
    ends = Sc.sort_values("axis1")
    dim_spread = Sc.groupby("dimension").axis1.agg(lambda v: float(v.max() - v.min())).sort_values(ascending=False)

    def tg(c):
        return lc.tagged(c, coh)

    lc.write_summary(OID, [
        ["groups", len(groups), "usable groups of 11 non-overlapping dimensions; profiles of ten qualities (Q1_1–Q1_10)"],
        ["variance_axes", f"axis 1 {var[0]:.3f}; axis 2 {var[1]:.3f}; axis 3 {var[2]:.3f}", "share of the scaled group variation"],
        ["null_axis1", f"{float(np.median(null1)):.3f}", f"median of {DRAWS} subsample redraws; 95th pct {p95:.3f}; observed exceeds it: {bool(var[0] > p95)}; p {p:.4f} (descriptive)"],
        ["structure_beyond_null", bool(var[0] > p95), "rule fixed before results"],
        ["axis1_negative_end_items", "; ".join(f"{r.item} {r.loading_axis1:+.2f}" for r in L1.head(3).itertuples()), "qualities loading most negative on axis 1"],
        ["axis1_positive_end_items", "; ".join(f"{r.item} {r.loading_axis1:+.2f}" for r in L1.tail(3).iloc[::-1].itertuples()), "qualities loading most positive on axis 1"],
        ["axis1_class_mean_loading", "; ".join(f"{c} {v:+.2f}" for c, v in cls_load.items()), "mean loading by class (INFERRED classes); positioning oriented positive by convention fixed before results"],
        ["axis1_negative_groups", "; ".join(f"{tg(r.cohort)} {r.axis1:+.2f}" for r in ends.head(4).itertuples()), "groups at the negative end"],
        ["axis1_positive_groups", "; ".join(f"{tg(r.cohort)} {r.axis1:+.2f}" for r in ends.tail(4).iloc[::-1].itertuples()), "groups at the positive end"],
        ["axis1_spread_by_dimension", "; ".join(f"{lc.DIM_TAG.get(d, d)} {v:.2f}" for d, v in dim_spread.items()), "range of axis-1 scores within each dimension"],
        ["axis2_items", "; ".join(f"{r.item} {r.loading_axis2:+.2f}" for r in Ld.reindex(Ld.loading_axis2.abs().sort_values(ascending=False).index).head(4).itertuples()), "largest |loading| on axis 2"],
    ])

    # ---- visual: biplot — groups (markers by dimension, labelled at the ends) and quality arrows (labelled, line style by class)
    lc.setup_plot()
    fig, ax = plt.subplots(figsize=(12, 8.4))
    mk = {d: m for d, m in zip(dict.fromkeys(Sc.dimension), ["o", "s", "^", "D", "v", "P", "X", "<", ">", "h", "*"])}
    for d, m in mk.items():
        s = Sc[Sc.dimension == d]
        ax.scatter(s.axis1, s.axis2, marker=m, s=40, facecolor="white", edgecolor=lc.C1, lw=1.1, label=lc.DIM_TAG.get(d, d), zorder=3)
    lab = pd.concat([ends.head(4), ends.tail(4), Sc.nlargest(2, "axis2"), Sc.nsmallest(2, "axis2")]).drop_duplicates("cohort")
    for r in lab.itertuples():
        ax.annotate(tg(r.cohort), (r.axis1, r.axis2), fontsize=7, xytext=(4, 3), textcoords="offset points")
    sc = 0.8 * np.abs(S[:, :2]).max()
    ls = {"decision-maker's words (L03)": "-", "working together": "--", "vendor's positioning": ":"}
    for r in Ld.itertuples():
        x, y = r.loading_axis1 * sc, r.loading_axis2 * sc
        ax.annotate("", xy=(x, y), xytext=(0, 0), arrowprops=dict(arrowstyle="->", color=lc.C2, lw=1.2, ls=ls[r.class_INFERRED]))
        ax.text(x * 1.07, y * 1.07, f"{r.item} {lc.short(r.item_text_VERBATIM, 28)}", fontsize=7.2, color=lc.INK, ha="center")
    for c, l in ls.items():
        ax.plot([], [], color=lc.C2, ls=l, label=f"arrow: {c}")
    ax.axhline(0, color=lc.GRID, lw=0.6)
    ax.axvline(0, color=lc.GRID, lw=0.6)
    xs = np.concatenate([S[:, 0], Vt[0] * sc * 1.15])
    ys = np.concatenate([S[:, 1], Vt[1] * sc * 1.15])
    ax.set_xlim(xs.min() - 0.5, xs.max() + 0.9)
    ax.set_ylim(ys.min() - 0.3, ys.max() + 0.3)
    ax.set_xlabel(f"Axis 1 ({var[0]:.0%} of scaled group variation; subsample null 95th pct {p95:.0%})")
    ax.set_ylabel(f"Axis 2 ({var[1]:.0%})")
    ax.legend(fontsize=7, frameon=False, loc="upper left", bbox_to_anchor=(1.01, 1.0), ncol=1, title="marker = dimension (groups)", title_fontsize=7)
    ax.set_title("What makes a vendor 'strategic, value-added' (Q1, Baseline): one map of the 39 published groups and the ten qualities", loc="left", fontsize=10.5)
    lc.footer(fig, f"{OID} · CM03 principal components of group profiles (deviation from all 319, scaled by √n) · null: {DRAWS} subsample redraws (fixed before results) · "
                   "classes INFERRED · several answers, never added (R03) · groups share respondents across dimensions; the map describes groups, not people (R07)")
    lc.save(fig, f"{OID}_map.svg")
    print(Ld.to_string())
    print(ends[["group", "dimension", "n", "axis1", "axis2"]].to_string())


if __name__ == "__main__":
    main()
