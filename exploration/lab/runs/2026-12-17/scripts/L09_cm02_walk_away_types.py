#!/usr/bin/env python3
"""L20261217-09 — CM02 cohort profile clustering on why decision-makers walked away (Q15, Vision): do the published groups fall into
types by the reason a decision stalled — more than drawing groups from the same 319 gives?

Question. The vendor files a lost deal by its own categories (lexicon L23 'stalled; no decision; closed-lost'; L24 'lost to competitor')
and segments its pipeline by persona. Q15 has never been clustered (P20261216-05 found CM04 on Q15 not expressible). Holistic, from the
decision-maker's side: are there kinds of decision-maker who walk away for different reasons — and if so, which of the vendor's keys
(function, level, size, geography, contact, industry) do the clusters follow?

Method: CM02 cohort profile clustering (Kaufman & Rousseeuw 1990), engine combination CM02:Q15_1+Q15_2+Q15_3+Q15_4+Q15_5+Q15_6+Q15_7+Q15_8
(valid.csv, checked); procedure as L20261204-09 and L20261210-08 so runs compare: each usable group (n >= 25; 39 groups of the 11
non-overlapping dimensions) is a profile of option shares (percentage points); average-linkage hierarchical clustering on Euclidean
distance; k = 2…6 by the highest mean silhouette. 'Other' (Q15_7) and 'Don't know/Not applicable' (Q15_8) left out of the profiles, fixed
before results. Null fixed before results: the subsample null (lab default since 2026-12-16) — every group's count on every option redrawn
300 times without replacement from the 319 (hypergeometric per option; options independent, the within-person correlation is unknown, R04),
clustered the same way; structure counts only if the observed best silhouette exceeds the null 95th percentile. Each cluster is described
by its mean profile and the dimensions its groups come from. Groups from different dimensions share respondents (R07): the clustering
describes published groups, not people. Several answers: shares are never added across options (R03).
Writes outputs/L20261217-09_clusters.csv, _silhouettes.csv, _profiles.csv, _clusters.svg, _summary.csv.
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

OID = "L20261217-09"
ITEMS = [f"Q15_{i}" for i in range(1, 7)]
DRAWS = 300
SEED = 20261217
SHORT = {"Q15_1": "went with another vendor", "Q15_2": "could not envision the value", "Q15_3": "too risky", "Q15_4": "others got involved; lost momentum",
         "Q15_5": "could not get others on board", "Q15_6": "no clear path on who would deliver"}


def best_sil(X):
    Z = linkage(X, method="average", metric="euclidean")
    out = {}
    for k in range(2, 7):
        lab = fcluster(Z, k, criterion="maxclust")
        out[k] = float(silhouette_score(X, lab)) if len(set(lab)) > 1 else float("nan")
    kb = max(out, key=lambda k: (out[k], -k))
    return kb, out, Z


def main():
    valid = set(lc.rd("06_visualization/inventory/valid.csv").combo_id)
    assert "CM02:Q15_1+Q15_2+Q15_3+Q15_4+Q15_5+Q15_6+Q15_7+Q15_8" in valid
    gp, coh, qm = lc.gate_profile(), lc.cohorts(), lc.question_map()
    dims = lc.dimensions()
    groups = lc.groups39(coh)
    sh = gp[gp["item"].isin(ITEMS)].set_index(["item", "cohort"]).share_f
    X = np.array([[float(sh.loc[(it, g)]) * 100 for it in ITEMS] for g in groups])
    allk = np.array([int(round(float(sh.loc[(it, lc.ALL)]) * 319)) for it in ITEMS])
    kb, sil, Z = best_sil(X)
    lab = fcluster(Z, kb, criterion="maxclust")
    rng = np.random.default_rng(SEED)
    ns = np.array([int(coh.loc[g, "n_i"]) for g in groups])
    null_best = np.empty(DRAWS)
    for t in range(DRAWS):
        Xn = np.array([[rng.hypergeometric(allk[j], 319 - allk[j], n) / n * 100 for j in range(len(ITEMS))] for n in ns])
        null_best[t] = max(v for v in best_sil(Xn)[1].values() if v == v)
    p95 = float(np.quantile(null_best, 0.95))
    p = (1 + int((null_best >= sil[kb]).sum())) / (DRAWS + 1)
    S = pd.DataFrame({"k": list(sil), "mean_silhouette": [round(v, 4) for v in sil.values()]})
    S["null_best_mean"] = round(float(null_best.mean()), 4)
    S["null_best_p95"] = round(p95, 4)
    lc.write_csv(S, f"{OID}_silhouettes.csv")
    C = pd.DataFrame({"cohort": groups, "group": [coh.loc[g, "label"] for g in groups], "dimension": [coh.loc[g, "dimension_id"] for g in groups],
                      "dimension_name": [dims.loc[coh.loc[g, "dimension_id"], "name"] for g in groups], "n": ns, "cluster": lab})
    for j, it in enumerate(ITEMS):
        C[it] = np.round(X[:, j], 2)
    lc.write_csv(C, f"{OID}_clusters.csv")
    allp = allk / 319 * 100
    prof = []
    for c in sorted(set(lab)):
        m = C[C.cluster == c]
        row = {"cluster": c, "groups": len(m), "members": "; ".join(lc.tagged(g, coh) for g in m.cohort), "dimensions": "; ".join(sorted(set(m.dimension_name)))}
        for j, it in enumerate(ITEMS):
            row[it] = round(float(m[it].mean()), 2)
            row[f"{it}_minus_all"] = round(float(m[it].mean() - allp[j]), 2)
        prof.append(row)
    Pf = pd.DataFrame(prof)
    lc.write_csv(Pf, f"{OID}_profiles.csv")
    small = Pf.sort_values("groups").iloc[0]
    lc.write_summary(OID, [
        ["groups", len(groups), f"usable groups of 11 non-overlapping dimensions; profiles of {len(ITEMS)} options (Q15_1–Q15_6)"],
        ["best_k", kb, f"mean silhouette {sil[kb]:.4f}; by k: " + "; ".join(f"{k} {v:.3f}" for k, v in sil.items())],
        ["null_best_silhouette", round(float(null_best.mean()), 4), f"95th pct {p95:.4f}; observed exceeds it: {sil[kb] > p95}; p {p:.4f} (descriptive)"],
        ["structure_beyond_null", bool(sil[kb] > p95), "rule fixed before results"],
        ["cluster_sizes", "; ".join(f"{r.cluster}: {r.groups}" for r in Pf.itertuples()), "groups per cluster"],
        ["smallest_cluster", small.members, f"departure from all 319 (points): " + "; ".join(f"{it} {small[f'{it}_minus_all']:+.1f}" for it in ITEMS)],
        ["all_319", "; ".join(f"{it} {allp[j]:.1f}" for j, it in enumerate(ITEMS)), "percent of all 319 selecting each reason"],
        ["profiles", " | ".join(f"cluster {r.cluster} ({r.groups}): " + ", ".join(f"{it} {getattr(r, it):.0f}" for it in ITEMS) for r in Pf.itertuples()), "mean profile per cluster (percent)"],
    ])

    lc.setup_plot()
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(16, 8), gridspec_kw={"width_ratios": [1.05, 1], "wspace": 0.35})
    dendrogram(Z, labels=[f"{lc.tagged(g, coh, 28)} [{c}]" for g, c in zip(groups, lab)], orientation="left", ax=ax, color_threshold=0, above_threshold_color=lc.INK, leaf_font_size=7)
    ax.set_xlabel("Average-linkage distance (percentage points)")
    ax.set_title("Groups by why they walked away (Q15 profiles)", loc="left", fontsize=10.2)
    mk = ["o", "s", "^", "D", "v", "P"]
    for c in sorted(set(lab)):
        r = Pf[Pf.cluster == c].iloc[0]
        ax2.plot([r[it] for it in ITEMS], range(len(ITEMS)), marker=mk[(c - 1) % 6], ms=7, lw=1, label=f"cluster {c} ({int(r.groups)} groups)")
    ax2.plot(allp, range(len(ITEMS)), "|", color=lc.INK, ms=18, mew=2, label="all 319")
    ax2.set_yticks(range(len(ITEMS)))
    ax2.set_yticklabels([f"{it} · {SHORT[it]}" for it in ITEMS], fontsize=8.6)
    ax2.set_ylim(len(ITEMS) - 0.5, -0.5)
    ax2.yaxis.tick_right()
    ax2.spines["right"].set_visible(True)
    ax2.spines["left"].set_visible(False)
    ax2.set_xlabel("Mean share of the cluster's groups selecting the reason (percent; several answers)")
    ax2.legend(fontsize=7.8, frameon=False, loc="lower right")
    verdict = "beyond" if sil[kb] > p95 else "not beyond"
    ax2.set_title(f"Best k = {kb}: silhouette {sil[kb]:.3f}, {verdict} the subsample null (95th pct {p95:.3f})", loc="left", fontsize=10.2)
    lc.footer(fig, f"{OID} · CM02 average-linkage clustering of 39 usable groups on Q15_1–Q15_6 shares; k by mean silhouette; null: {DRAWS} subsample redraws per option (hypergeometric, "
                   "options independent; fixed before results) · [n] = cluster · markers and labels, not colour alone · groups share respondents across dimensions (R07)")
    lc.save(fig, f"{OID}_clusters.svg")
    print(S.to_string())
    print(Pf.to_string())


if __name__ == "__main__":
    main()
