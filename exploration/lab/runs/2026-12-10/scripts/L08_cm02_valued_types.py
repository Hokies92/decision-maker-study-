#!/usr/bin/env python3
"""L20261210-08 — CM02 cohort profile clustering on the two 'valued' questions the lab has never clustered: what makes a vendor a
strategic provider (Q1, Baseline) and what makes a meeting valuable (Q11, Agree). Do the published groups fall into distinct
types of decision-maker by what they value — more than sampling noise would make — and do the groups that define a strategic
vendor alike also define a valuable meeting alike?

Method: CM02 Cohort profile clustering (Kaufman & Rousseeuw 1990), as in L20261204-09 (same procedure, so the two runs are
comparable): each usable group (n >= 25) of every non-overlapping, tabulated dimension is a profile of item shares
(percentage points); average-linkage hierarchical clustering on Euclidean distance; k = 2…6 by the highest mean silhouette.
Null (parametric bootstrap, seed fixed): every group redrawn 300 times from the all-respondent shares at its own n (binomial
per item; items independent — the within-person correlation is unknown, R04), clustered the same way; structure counts only
if the observed best silhouette exceeds the null 95th percentile.
Translation Baseline → Agree: the two partitions (each at its own best k, and both at k = 2 and 3) are compared by the adjusted
Rand index (Hubert & Arabie 1985) — a comparison of which groups fall together, never of the shares themselves (R01); a
permutation null (2,000 label shuffles) gives its p. Groups from different dimensions share respondents (R07): the clustering
describes published groups, not people. Engine combinations CM02:Q1_1+…+Q1_11 and CM02:Q11_1+…+Q11_7 (valid.csv); 'Other'
(Q1_11, Q11_7) left out of the profiles.
Writes outputs/L20261210-08_clusters.csv, _silhouettes.csv, _clusters.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-10/scripts/L08_cm02_valued_types.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.cluster.hierarchy import dendrogram, fcluster, linkage  # noqa: E402
from sklearn.metrics import adjusted_rand_score, silhouette_score  # noqa: E402

OID = "L20261210-08"
SETS = {"Q1": ("Baseline — Q1 'What qualities make a vendor a strategic, value-added provider?'", [f"Q1_{i}" for i in range(1, 11)]),
        "Q11": ("Agree — Q11 'What would you consider a valuable meeting with a vendor sales person?'", [f"Q11_{i}" for i in range(1, 7)])}
B = 300
SEED = 20261210
KS = range(2, 7)


def best_k(X):
    Z = linkage(X, "average", metric="euclidean")
    sil = {k: silhouette_score(X, fcluster(Z, k, "maxclust")) if len(set(fcluster(Z, k, "maxclust"))) > 1 else -1 for k in KS}
    k = max(sil, key=sil.get)
    return Z, k, sil


def main():
    gp = lc.gate_profile()
    coh = lc.cohorts()
    groups = [c for d in lc.exclusive_dims() for c in coh.index if coh.loc[c, "dimension_id"] == d and lc.usable(c, coh)]
    rng = np.random.default_rng(SEED)
    out, silrows, parts, Zs = [], [], {}, {}
    for q, (title, items) in SETS.items():
        X = np.array([[float(gp[(gp["item"] == it) & (gp.cohort == g)].share_f.iloc[0]) * 100 for it in items] for g in groups])
        allp = np.array([float(gp[(gp["item"] == it) & (gp.cohort == lc.ALL)].share_f.iloc[0]) for it in items])
        ns = np.array([int(coh.loc[g, "n_i"]) for g in groups])
        Z, k, sil = best_k(X)
        null = []
        for _ in range(B):
            Xn = rng.binomial(ns[:, None], allp[None, :]) / ns[:, None] * 100
            null.append(max(best_k(Xn)[2].values()))
        null = np.array(null)
        p95 = float(np.quantile(null, 0.95))
        lab = fcluster(Z, k, "maxclust")
        parts[q] = {kk: fcluster(Z, kk, "maxclust") for kk in KS}
        parts[q]["best"] = lab
        Zs[q] = Z
        for kk in KS:
            silrows.append({"question": q, "k": kk, "silhouette": round(sil[kk], 4), "chosen": kk == k, "null_p95_best": round(p95, 4),
                            "null_median_best": round(float(np.median(null)), 4), "beyond_null": bool(sil[k] > p95) if kk == k else ""})
        for g, l, row in zip(groups, lab, X):
            out.append({"question": q, "cohort": g, "group": lc.label(g, coh), "n": int(coh.loc[g, "n_i"]), "cluster_best_k": int(l), "best_k": k,
                        **{it: round(v / 100, 4) for it, v in zip(items, row)}, "combo_id": f"CM02:{'+'.join(items)}"})
    O = pd.DataFrame(out)
    lc.write_csv(O, f"{OID}_clusters.csv")
    S = pd.DataFrame(silrows)
    # adjusted Rand between partitions with a permutation null
    ari = []
    for kk in ["best", 2, 3]:
        a, b = parts["Q1"][kk], parts["Q11"][kk]
        obs = adjusted_rand_score(a, b)
        perm = np.array([adjusted_rand_score(a, rng.permutation(b)) for _ in range(2000)])
        ari.append({"k": str(kk), "ari": round(obs, 4), "p_perm": (1 + int((perm >= obs).sum())) / 2001})
    A = pd.DataFrame(ari)
    S = pd.concat([S, A.assign(question="Q1 vs Q11 (adjusted Rand)")], ignore_index=True)
    lc.write_csv(S, f"{OID}_silhouettes.csv")

    ch = S[S.chosen == True]  # noqa: E712
    summ = []
    for q in SETS:
        r = ch[ch.question == q].iloc[0]
        o = O[O.question == q]
        sizes = o.cluster_best_k.value_counts().sort_index()
        small = o[o.cluster_best_k.isin(sizes[sizes <= 3].index)]
        med = o[SETS[q][1]].median()
        dev = "; ".join(f"{x.group}: " + ", ".join(f"{it} {x._asdict()[it] * 100:.0f}% vs median {med[it] * 100:.0f}%"
                                                   for it in (pd.Series({it: abs(x._asdict()[it] - med[it]) for it in SETS[q][1]}).sort_values(ascending=False).index[:2]))
                        for x in small.itertuples())
        summ += [[f"{q}_small_cluster_profile", dev or "none", "two items where each small-cluster group sits furthest from the median group"]]
        summ += [[f"{q}_best_k", int(r.k), f"mean silhouette {r.silhouette:.3f}; null p95 {r.null_p95_best:.3f} (median {r.null_median_best:.3f}); beyond null: {r.beyond_null}"],
                 [f"{q}_cluster_sizes", "; ".join(f"cluster {k} {v}" for k, v in sizes.items()), "groups per cluster"],
                 [f"{q}_small_clusters", "; ".join(f"{x.group} (cluster {x.cluster_best_k})" for x in small.itertuples()) or "none", "members of clusters with <= 3 groups"]]
    summ += [["ari", "; ".join(f"k {r.k}: ARI {r.ari:.3f} (p {r.p_perm:.3f})" for r in A.itertuples()), "agreement of the Q1 and Q11 partitions; 0 = no more than chance"],
             ["groups", len(groups), "groups with n >= 25 in non-overlapping, tabulated dimensions"]]
    lc.write_summary(OID, summ)

    # ---- visual: two dendrograms side by side (leaf labels = groups), with silhouette vs null noted
    lc.setup_plot()
    fig, axes = plt.subplots(1, 2, figsize=(17, 10))
    fig.subplots_adjust(wspace=0.75)
    for ax, q in zip(axes, SETS):
        r = ch[ch.question == q].iloc[0]
        dendrogram(Zs[q], labels=[lc.short(lc.label(g, coh), 46) for g in groups], orientation="left", ax=ax, color_threshold=0, above_threshold_color=lc.INK,
                   leaf_font_size=7)
        ax.set_xlabel("Average-linkage distance (percentage points)")
        ax.set_title(f"{SETS[q][0][:9]}{lc.short(SETS[q][0][9:], 70)}\nbest k = {int(r.k)}, silhouette {r.silhouette:.2f} vs null 95th pct {r.null_p95_best:.2f} → "
                     f"{'beyond noise' if r.beyond_null else 'within noise'}", loc="left", fontsize=9)
        ax.grid(axis="x", color=lc.GRID, lw=0.5)
    fig.suptitle(f"Do decision-makers fall into types by what they value? Adjusted Rand between the two partitions: "
                 + "; ".join(f"k {r.k} {r.ari:.2f} (p {r.p_perm:.2f})" for r in A.itertuples()), x=0.01, ha="left", fontsize=10.5, y=1.0)
    lc.footer(fig, f"{OID} · CM02 cohort profile clustering (Kaufman & Rousseeuw 1990), adjusted Rand (Hubert & Arabie 1985) · data outputs/{OID}_clusters.csv, outputs/{OID}_silhouettes.csv · "
              f"null: {B} redraws per question at each group's n from the all-respondent shares (items independent) · groups share people across dimensions (R07) · readings INFERRED", y=0.0)
    lc.save(fig, f"{OID}_clusters.svg")
    print(S.to_string())


if __name__ == "__main__":
    main()
