#!/usr/bin/env python3
"""L20261204-09 — CM02 cohort profile clustering at three gates, each tested against what sampling noise alone would make.

Question: do the published groups of decision-makers fall into distinct types — at Access (how they respond to contact,
Q3), at Agree (how prepared salespeople are, Q8) and at Vision (what sets a meeting apart, Q13) — or is any apparent
grouping no more than the noise that groups of 25–160 people would show anyway?
Combinations (valid.csv, valid_with_condition R07/R05): CM02:Q3_1__top2+…+Q3_6__top2, CM02:Q8_1__topbox+…+Q8_7__topbox,
CM02:Q13_1__differentiator+…+Q13_9__differentiator.
Operation: TRANSLATION along the gates (Access → Agree → Vision), the same clustering at each.
Method (Kaufman & Rousseeuw 1990): each usable group of every non-overlapping tabulated dimension (n >= 25) is a profile of
item shares (percentage points); average-linkage hierarchical clustering on Euclidean distance; k = 2…6 chosen by the
highest mean silhouette width. Holistic lane.
Null (parametric bootstrap, fixed seed): every group is redrawn 300 times from the all-respondent shares with its own n
(binomial per item), clustered the same way, and the best silhouette recorded. Structure counts as more than noise only if
the observed best silhouette exceeds the 95th percentile of the null. Items are drawn independently in the null (the
within-person correlation between items is unknown, R04) — a simplification stated as a limit.
Groups from different dimensions share respondents (R07): the clustering describes published groups, not people.
Usage: python3 -I exploration/lab/runs/2026-12-04/scripts/L09_cm02_cluster_vs_noise.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.cluster.hierarchy import dendrogram, fcluster, linkage  # noqa: E402
from sklearn.metrics import silhouette_score  # noqa: E402

OID = "L20261204-09"
SETS = {
    "Access (Q3: likely to respond — occasionally or frequently)": ("Q3", [f"Q3_{i}" for i in range(1, 7)], [3.0, 4.0]),
    "Agree (Q8: prepared — frequently)": ("Q8", [f"Q8_{i}" for i in range(1, 8)], [4.0]),
    "Vision (Q13: important, and a differentiator)": ("Q13", [f"Q13_{i}" for i in range(1, 10)], [3.0]),
}
B = 300
SEED = 20261204


def best_k(X):
    Z = linkage(X, "average", metric="euclidean")
    best = (-1.0, 2, None)
    for k in range(2, 7):
        lab = fcluster(Z, k, criterion="maxclust")
        if len(set(lab)) < 2 or len(set(lab)) >= len(X):
            continue
        s = silhouette_score(X, lab, metric="euclidean")
        if s > best[0] + 1e-12:
            best = (float(s), k, lab)
    return best, Z


def main():
    gp, coh, dims = lc.gate_profile(), lc.cohorts(), lc.dimensions()
    groups = [c for c in coh.index if c != lc.ALL and coh.loc[c, "dimension_id"] in lc.exclusive_dims() and lc.usable(c, coh)]
    rng = np.random.default_rng(SEED)
    res, members, dends = [], [], {}
    for name, (q, items, opts) in SETS.items():
        def prof(c):
            return [float(gp[(gp["item"] == it) & (gp.cohort == c) & gp.o.isin(opts)].share_f.sum()) for it in items]
        gs = [c for c in groups if not gp[(gp["item"] == items[0]) & (gp.cohort == c)].empty]
        X = np.array([prof(c) for c in gs]) * 100
        ns = np.array([int(coh.loc[c, "n_i"]) for c in gs])
        p0 = np.array(prof(lc.ALL))
        (sil, k, lab), Z = best_k(X)
        null = []
        for _ in range(B):
            Xs = rng.binomial(ns[:, None], p0[None, :]) / ns[:, None] * 100
            null.append(best_k(Xs)[0][0])
        null = np.array(null)
        q95 = float(np.quantile(null, 0.95))
        pval = float((1 + (null >= sil).sum()) / (B + 1))
        # which line does each cluster align with? share of a cluster's groups from each dimension
        dfm = pd.DataFrame({"cohort": gs, "group": [lc.label(c, coh, dims) for c in gs], "line": [dims.loc[coh.loc[c, "dimension_id"], "name"] for c in gs],
                            "n": ns, "cluster": lab, "set": name, "question": q})
        for j, it in enumerate(items):
            dfm[it] = X[:, j].round(1)
        members.append(dfm)
        sizes = dfm.cluster.value_counts().sort_index()
        small = dfm.groupby("cluster").apply(lambda g: "; ".join(g.group) if len(g) <= 4 else f"{len(g)} groups", include_groups=False)
        res.append({"set": name, "question": q, "items": len(items), "groups": len(gs), "best_k": k, "silhouette": round(sil, 3),
                    "null_median": round(float(np.median(null)), 3), "null_q95": round(q95, 3), "p_vs_null": round(pval, 4),
                    "beyond_noise": sil > q95, "cluster_sizes": "; ".join(f"{i}:{v}" for i, v in sizes.items()),
                    "small_clusters": " | ".join(f"{i}: {v}" for i, v in small.items() if not v.endswith("groups"))})
        dends[name] = (Z, [lc.label(c, coh, dims, short=True) + f" [{dims.loc[coh.loc[c, 'dimension_id'], 'name'][:14]}]" for c in gs], null, sil, q95, k)
    R = pd.DataFrame(res)
    M = pd.concat(members, ignore_index=True)
    lc.write_csv(R, f"{OID}_clustering_vs_noise.csv")
    lc.write_csv(M, f"{OID}_cluster_members.csv")
    lc.write_summary(OID, [[f"{r.question}_beyond_noise", bool(r.beyond_noise), f"silhouette {r.silhouette} vs null 95th pct {r.null_q95} (p {r.p_vs_null}); k {r.best_k}; sizes {r.cluster_sizes}"]
                           for r in R.itertuples()] + [["null_draws", B, f"seed {SEED}"]])

    # ---- visual: top row — observed silhouette against the null distribution per gate; bottom — dendrogram of the gate with most structure
    lc.setup_plot()
    fig = plt.figure(figsize=(11.6, 9.6))
    gsp = fig.add_gridspec(2, 3, height_ratios=[1, 2.3], hspace=0.45)
    for j, (name, (Z, labels, null, sil, q95, k)) in enumerate(dends.items()):
        ax = fig.add_subplot(gsp[0, j])
        ax.hist(null, bins=24, color="#cfcfcf", edgecolor="white", hatch="..")
        ax.axvline(q95, color=lc.MUTED, ls="--", lw=1)
        ax.axvline(sil, color=lc.C2, lw=2.2)
        r = R.iloc[j]
        ax.set_title(lc.short(name, 46), loc="left", fontsize=8.6)
        ax.text(0.98, 0.95, f"observed {sil:.2f}\nnoise 95th pct {q95:.2f}\n{'BEYOND NOISE' if r.beyond_noise else 'within noise'} (p {r.p_vs_null:.3f})",
                transform=ax.transAxes, ha="right", va="top", fontsize=7.6, fontweight="bold" if r.beyond_noise else "normal")
        ax.set_xlabel("best mean silhouette (k = 2–6)", fontsize=7.8)
        ax.set_yticks([])
    pick = R.sort_values(["beyond_noise", "silhouette"], ascending=False).iloc[0].set
    Z, labels, null, sil, q95, k = dends[pick]
    ax = fig.add_subplot(gsp[1, :])
    dendrogram(Z, labels=labels, orientation="right", ax=ax, color_threshold=Z[-(k - 1), 2] if k > 1 else 0, above_threshold_color=lc.MUTED, leaf_font_size=7)
    ax.set_xlabel("average-linkage distance between group profiles (percentage points)", fontsize=8)
    ax.set_title(f"Dendrogram — {pick}: {len(labels)} groups, k = {k}", loc="left", fontsize=9.5)
    nb = int(R.beyond_noise.sum())
    fig.suptitle(f"Do groups of decision-makers form distinct types? Beyond sampling noise at {nb} of 3 gates", x=0.01, ha="left", fontsize=10.5)
    lc.footer(fig, f"{OID} · CM02 cohort profile clustering (Kaufman & Rousseeuw 1990), average linkage, silhouette; null: {B} parametric-bootstrap redraws from the "
              "all-respondent shares with each group's own n (seeded) · data: 04_analytics_library/outputs/T01/gate_profile.csv · groups: every usable group (n >= 25) of every "
              "non-overlapping dimension; groups from different dimensions share respondents (R07) · items independent in the null (simplification)", y=0.01)
    lc.save(fig, f"{OID}_cluster_vs_noise.svg")
    print(R.to_string())


if __name__ == "__main__":
    main()
