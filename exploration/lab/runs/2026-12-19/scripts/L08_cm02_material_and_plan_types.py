#!/usr/bin/env python3
"""L20261219-08 — CM02 cohort profile clustering, translated from Vision to Case: do the published groups fall into types by what vendor
material is like when it arrives (Q12) and by what help they call important for turning a vision into a plan (Q19) — and are they the same
types?

Question. The vendor builds content and enablement by segment: one kit for the C-suite, another for IT, another by industry. Holistic, from
the decision-maker's side: are there kinds of decision-maker for whom vendor material is a different thing (Q12, Vision), or for whom
different help shapes the plan (Q19, Case) — and if the groups do form types, do the same groups form the same types from one gate to the
next?

Method: CM02 cohort profile clustering (Kaufman & Rousseeuw 1990), engine combinations CM02:Q12_1__top2+…+Q12_9__top2 and
CM02:Q19_1__top2+Q19_2__top2+Q19_3__top2+Q19_5__top2+Q19_6__top2 (valid.csv, checked); procedure of L20261218-09 so runs compare: each of
the 39 usable groups (n >= 25, 11 non-overlapping dimensions) is a profile of item shares in percentage points (Q12: agree or strongly agree,
options 3–4, nine statements; Q19: very or somewhat important, options 1–2, five kinds of help; Q19_4 the quality-control item and 'Other'
left out); average-linkage hierarchical clustering on Euclidean distance; k = 2…6 by the highest mean silhouette.
Null fixed before results (subsample null): a grid answers each item separately, so every group's count on every item is redrawn without
replacement from the 319 (hypergeometric per item; items independent — the within-person correlation is unknown, R04), 300 draws,
clustered the same way; structure counts only if the observed best silhouette exceeds the null 95th percentile.
Translation: adjusted Rand index between the Q12 and Q19 partitions at their best k (Hubert & Arabie 1985), against 999 restricted
permutations of the Q19 labels within dimension (descriptive; the same people answer both questions, R07).
Groups of different dimensions share respondents (R07): the clustering describes published groups, not people. Items are never added
(R03 not engaged: each item a separate coordinate). No respondent is given a role level or stakeholder type.
Writes outputs/L20261219-08_clusters.csv, _silhouettes.csv, _profiles.csv, _clusters.svg, _summary.csv.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.cluster.hierarchy import fcluster, linkage  # noqa: E402
from sklearn.metrics import silhouette_score  # noqa: E402

OID = "L20261219-08"
DRAWS = 300
PERMS = 999
SEED = 20261219
Q = {"Q12": ([f"Q12_{k}" for k in range(1, 10)], [3, 4], "agree"), "Q19": (["Q19_1", "Q19_2", "Q19_3", "Q19_5", "Q19_6"], [1, 2], "important")}
SHORT = {"Q12_1": "much is useless", "Q12_2": "too much to sort", "Q12_3": "easy to share inside", "Q12_4": "style over substance", "Q12_5": "relevant and useful",
         "Q12_6": "written for people like me", "Q12_7": "what I was looking for", "Q12_8": "scan, then trash", "Q12_9": "most info from other sources",
         "Q19_1": "conceptual model", "Q19_2": "process map", "Q19_3": "skills recommendations", "Q19_5": "technical schematic", "Q19_6": "way to keep proving value"}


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
    for q, (items, _, _) in Q.items():
        assert "CM02:" + "+".join(f"{i}__top2" for i in items) in valid, q
    gp, coh, qm = lc.gate_profile(), lc.cohorts(), lc.question_map()
    groups = lc.groups39(coh)
    ns = np.array([int(coh.loc[g, "n_i"]) for g in groups])
    dimv = np.array([coh.loc[g, "dimension_id"] for g in groups])
    blocks = [np.where(dimv == d)[0] for d in dict.fromkeys(dimv)]
    rng = np.random.default_rng(SEED)
    res, sil_rows, prof_rows = {}, [], []
    C = pd.DataFrame({"cohort": groups, "group": [coh.loc[g, "label"] for g in groups], "dimension": dimv, "n": ns})
    for q, (items, opts, word) in Q.items():
        X = np.array([[lc.top_share(gp, i, g, opts) * 100 for i in items] for g in groups])
        allp = np.array([lc.top_share(gp, i, lc.ALL, opts) for i in items])
        allk = np.round(allp * 319).astype(int)
        kb, sil, Z = best_sil(X)
        lab = fcluster(Z, kb, criterion="maxclust")
        null_best = np.empty(DRAWS)
        for t in range(DRAWS):
            Xn = np.array([[rng.hypergeometric(allk[j], 319 - allk[j], int(n)) / n * 100 for j in range(len(items))] for n in ns])
            null_best[t] = max(v for v in best_sil(Xn)[1].values() if v == v)
        p95 = float(np.quantile(null_best, 0.95))
        p = (1 + int((null_best >= sil[kb]).sum())) / (DRAWS + 1)
        res[q] = {"kb": kb, "sil": sil, "lab": lab, "p95": p95, "p": p, "null_mean": float(null_best.mean()), "X": X, "allp": allp * 100}
        for k, v in sil.items():
            sil_rows.append({"question": q, "k": k, "mean_silhouette": round(v, 4), "null_best_mean": round(float(null_best.mean()), 4), "null_best_p95": round(p95, 4)})
        C[f"{q}_cluster"] = lab
        for j, i in enumerate(items):
            C[f"{i}_{word}"] = np.round(X[:, j], 2)
        for c in sorted(set(lab)):
            m = C[C[f"{q}_cluster"] == c]
            row = {"question": q, "cluster": c, "groups": len(m), "members": "; ".join(lc.tagged(g, coh) for g in m.cohort),
                   "dimensions": "; ".join(sorted({lc.DIM_TAG.get(d, d) for d in m.dimension}))}
            for j, i in enumerate(items):
                row[i] = round(float(X[lab == c, j].mean()), 2)
                row[f"{i}_minus_all"] = round(float(X[lab == c, j].mean() - allp[j] * 100), 2)
            prof_rows.append(row)
    lc.write_csv(C, f"{OID}_clusters.csv")
    lc.write_csv(pd.DataFrame(sil_rows), f"{OID}_silhouettes.csv")
    Pf = pd.DataFrame(prof_rows)
    lc.write_csv(Pf, f"{OID}_profiles.csv")
    obs_ari = lc.ari(res["Q12"]["lab"], res["Q19"]["lab"])
    nullA = np.empty(PERMS)
    for t in range(PERMS):
        idx = np.arange(len(groups))
        for bl in blocks:
            idx[bl] = bl[rng.permutation(len(bl))]
        nullA[t] = lc.ari(res["Q12"]["lab"], res["Q19"]["lab"][idx])
    pA = (1 + int((nullA >= obs_ari - 1e-12).sum())) / (PERMS + 1)

    out = [["groups", len(groups), "usable groups of 11 non-overlapping dimensions"]]
    for q, (items, _, _) in Q.items():
        r = res[q]
        s = Pf[Pf.question == q].sort_values(["groups", "cluster"]).iloc[0]
        dev = sorted(((s[f"{i}_minus_all"], i) for i in items), key=lambda x: -abs(x[0]))[:4]
        out += [[f"{q}_best_k", r["kb"], f"mean silhouette {r['sil'][r['kb']]:.4f}; by k: " + "; ".join(f"{k} {v:.3f}" for k, v in r["sil"].items())],
                [f"{q}_null", round(r["null_mean"], 4), f"95th pct {r['p95']:.4f}; observed exceeds it: {r['sil'][r['kb']] > r['p95']}; p {r['p']:.4f} (descriptive)"],
                [f"{q}_structure_beyond_null", bool(r["sil"][r["kb"]] > r["p95"]), "rule fixed before results"],
                [f"{q}_cluster_sizes", "; ".join(f"{x.cluster}: {x.groups}" for x in Pf[Pf.question == q].itertuples()), "groups per cluster"],
                [f"{q}_smallest_cluster", s.members, "largest departures from all 319 (points): " + "; ".join(f"{i} {SHORT[i]} {d:+.1f}" for d, i in dev)]]
    out += [["ari_q12_q19", round(obs_ari, 4), f"restricted-permutation null median {float(np.median(nullA)):.4f}; 95th pct {float(np.quantile(nullA, 0.95)):.4f}; p {pA:.4f} (descriptive)"]]
    lc.write_summary(OID, out)

    # ---- visual: two panels — each cluster's mean profile (markers) against all 319 (black ticks)
    lc.setup_plot()
    fig, axes = plt.subplots(1, 2, figsize=(15, 6.8), gridspec_kw={"width_ratios": [1.4, 1]})
    mk = ["o", "s", "^", "D", "v", "P"]
    for ax, (q, (items, _, word)) in zip(axes, Q.items()):
        r = res[q]
        for c in sorted(set(r["lab"])):
            x = Pf[(Pf.question == q) & (Pf.cluster == c)].iloc[0]
            ax.plot([x[i] for i in items], range(len(items)), marker=mk[(c - 1) % 6], ms=7, lw=1,
                    label=f"cluster {c} ({int(x.groups)} groups)" + (f": {lc.short(x.members, 44)}" if x.groups <= 3 else ""))
        ax.plot(r["allp"], range(len(items)), "|", color=lc.INK, ms=18, mew=2, label="all 319")
        ax.set_yticks(range(len(items)))
        ax.set_yticklabels([f"{i} · {SHORT[i]}" for i in items], fontsize=8.4)
        ax.set_ylim(len(items) - 0.5, -0.5)
        ax.set_xlabel(f"Mean share of the cluster's groups who {word} (percent)")
        verdict = "beyond" if r["sil"][r["kb"]] > r["p95"] else "not beyond"
        title = "Q12 What vendor material is like (Vision)" if q == "Q12" else "Q19 Help that shapes the plan (Case)"
        ax.set_title(f"{title}\nbest k = {r['kb']}: silhouette {r['sil'][r['kb']]:.3f}, {verdict} the subsample null (95th pct {r['p95']:.3f})", loc="left", fontsize=9.6)
        ax.legend(fontsize=7.2, frameon=False, loc="lower left")
        ax.grid(axis="x", color=lc.GRID, lw=0.5)
    fig.suptitle(f"Types by vendor material and by the help that shapes the plan? Q12 and Q19 partitions agree by adjusted Rand {obs_ari:.2f} "
                 f"(restricted null 95th pct {float(np.quantile(nullA, 0.95)):.2f})", x=0.01, ha="left", fontsize=10.6)
    lc.footer(fig, f"{OID} · CM02 average-linkage clustering of 39 usable groups; k by mean silhouette; null: {DRAWS} subsample redraws per item (hypergeometric; fixed "
                   "before results) · ARI null: within-dimension relabelling · markers and labels, not colour alone · groups share respondents across dimensions (R07)", y=-0.01)
    fig.tight_layout(rect=(0, 0.03, 1, 0.92))
    lc.save(fig, f"{OID}_clusters.svg")
    print(Pf.to_string())


if __name__ == "__main__":
    main()
