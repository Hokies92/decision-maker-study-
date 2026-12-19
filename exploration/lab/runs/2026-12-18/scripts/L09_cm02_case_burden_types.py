#!/usr/bin/env python3
"""L20261218-09 — CM02 cohort profile clustering at the business case, translated from Vision to Case: do the published groups fall into
types by how hard the case is to build (Q17) and by how much of it vendor material leaves to them (Q18) — and are they the same types?

Question. The vendor tiers its accounts and builds its value engineering for the tier (lexicon L20 'business case; ROI calculator; value
engineering'). Holistic, from the decision-maker's side: are there kinds of decision-maker for whom the case is a different job — and if
the groups do form types on Q17 (Vision), do the same groups form the same types on Q18 (Case)?

Method: CM02 cohort profile clustering (Kaufman & Rousseeuw 1990), engine combinations CM02:Q17 and CM02:Q18 (valid.csv, checked); procedure
as L20261217-09 so runs compare: each usable group (n >= 25; 39 groups of the 11 non-overlapping dimensions) is a profile of option shares
in percentage points; average-linkage hierarchical clustering on Euclidean distance; k = 2…6 by the highest mean silhouette.
Profiles (fixed before results): Q17 options 1–5, 'Don't know/Not applicable' left out and the rest renormalised; Q18 options 1–5, 'Other,
please specify' and 'Don't know/Not applicable' left out and the rest renormalised.
Null fixed before results (subsample null, lab default since 2026-12-16; one answer per person here, so each group's counts are redrawn
jointly — multivariate hypergeometric from the 319's counts, 300 draws), clustered the same way; structure counts only if the observed
best silhouette exceeds the null 95th percentile.
Translation: adjusted Rand index between the Q17 and Q18 partitions at their best k (Hubert & Arabie 1985), against 999 restricted
permutations of the Q18 labels within dimension (descriptive; the same people answer both questions, R07).
Groups of different dimensions share respondents (R07): the clustering describes published groups, not people. No respondent is given a
role level or stakeholder type.
Writes outputs/L20261218-09_clusters.csv, _silhouettes.csv, _profiles.csv, _clusters.svg, _summary.csv.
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

OID = "L20261218-09"
DRAWS = 300
PERMS = 999
SEED = 20261218
OPTS = {"Q17": [1, 2, 3, 4, 5], "Q18": [1, 2, 3, 4, 5]}
SHORT = {"Q17": {1: "very easy", 2: "sometimes challenging", 3: "always challenging", 4: "extremely challenging, done before", 5: "no capability, need help"},
         "Q18": {1: "simple task", 2: "quantify; limited customisation", 3: "quantify; significant customisation", 4: "identify, not quantify; most ourselves",
                 5: "limited materials; all ourselves"}}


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
    assert "CM02:Q17" in valid and "CM02:Q18" in valid
    gp, coh = lc.gate_profile(), lc.cohorts()
    groups = lc.groups39(coh)
    ns = np.array([int(coh.loc[g, "n_i"]) for g in groups])
    dimv = np.array([coh.loc[g, "dimension_id"] for g in groups])
    blocks = [np.where(dimv == d)[0] for d in dict.fromkeys(dimv)]
    rng = np.random.default_rng(SEED)
    res, sil_rows, prof_rows = {}, [], []
    C = pd.DataFrame({"cohort": groups, "group": [coh.loc[g, "label"] for g in groups], "dimension": dimv, "n": ns})
    for q, opts in OPTS.items():
        T = gp[gp["item"] == q].dropna(subset=["o"]).pivot_table(index="cohort", columns="o", values="share_f", aggfunc="first").fillna(0.0)
        raw = np.array([[float(T.loc[g, float(o)]) for o in opts] for g in groups])
        X = raw / raw.sum(1, keepdims=True) * 100
        a = np.array([float(T.loc[lc.ALL, float(o)]) for o in opts])
        allk = np.round(a * 319).astype(int)
        allp = allk / allk.sum() * 100
        kb, sil, Z = best_sil(X)
        lab = fcluster(Z, kb, criterion="maxclust")
        null_best = np.empty(DRAWS)
        for t in range(DRAWS):
            Xn = []
            for n in ns:
                d = rng.multivariate_hypergeometric(allk, int(n))
                Xn.append(d / d.sum() * 100)
            null_best[t] = max(v for v in best_sil(np.array(Xn))[1].values() if v == v)
        p95 = float(np.quantile(null_best, 0.95))
        p = (1 + int((null_best >= sil[kb]).sum())) / (DRAWS + 1)
        res[q] = {"kb": kb, "sil": sil, "lab": lab, "p95": p95, "p": p, "null_mean": float(null_best.mean()), "X": X, "allp": allp}
        for k, v in sil.items():
            sil_rows.append({"question": q, "k": k, "mean_silhouette": round(v, 4), "null_best_mean": round(float(null_best.mean()), 4), "null_best_p95": round(p95, 4)})
        C[f"{q}_cluster"] = lab
        for j, o in enumerate(opts):
            C[f"{q}_{o}"] = np.round(X[:, j], 2)
        for c in sorted(set(lab)):
            m = C[C[f"{q}_cluster"] == c]
            row = {"question": q, "cluster": c, "groups": len(m), "members": "; ".join(lc.tagged(g, coh) for g in m.cohort),
                   "dimensions": "; ".join(sorted({lc.DIM_TAG.get(d, d) for d in m.dimension}))}
            for j, o in enumerate(opts):
                row[f"opt{o}"] = round(float(X[lab == c, j].mean()), 2)
                row[f"opt{o}_minus_all"] = round(float(X[lab == c, j].mean() - allp[j]), 2)
            prof_rows.append(row)
    lc.write_csv(C, f"{OID}_clusters.csv")
    lc.write_csv(pd.DataFrame(sil_rows), f"{OID}_silhouettes.csv")
    Pf = pd.DataFrame(prof_rows)
    lc.write_csv(Pf, f"{OID}_profiles.csv")
    obs_ari = lc.ari(res["Q17"]["lab"], res["Q18"]["lab"])
    nullA = np.empty(PERMS)
    for t in range(PERMS):
        idx = np.arange(len(groups))
        for bl in blocks:
            idx[bl] = bl[rng.permutation(len(bl))]
        nullA[t] = lc.ari(res["Q17"]["lab"], res["Q18"]["lab"][idx])
    pA = (1 + int((nullA >= obs_ari - 1e-12).sum())) / (PERMS + 1)

    def small(q):
        x = Pf[Pf.question == q].sort_values(["groups", "cluster"]).iloc[0]
        return x

    out = [["groups", len(groups), "usable groups of 11 non-overlapping dimensions"]]
    for q in OPTS:
        r = res[q]
        s = small(q)
        out += [[f"{q}_best_k", r["kb"], f"mean silhouette {r['sil'][r['kb']]:.4f}; by k: " + "; ".join(f"{k} {v:.3f}" for k, v in r["sil"].items())],
                [f"{q}_null", round(r["null_mean"], 4), f"95th pct {r['p95']:.4f}; observed exceeds it: {r['sil'][r['kb']] > r['p95']}; p {r['p']:.4f} (descriptive)"],
                [f"{q}_structure_beyond_null", bool(r["sil"][r["kb"]] > r["p95"]), "rule fixed before results"],
                [f"{q}_cluster_sizes", "; ".join(f"{x.cluster}: {x.groups}" for x in Pf[Pf.question == q].itertuples()), "groups per cluster"],
                [f"{q}_smallest_cluster", s.members, "departure from all 319 (points): " + "; ".join(f"{o} {SHORT[q][o]} {s[f'opt{o}_minus_all']:+.1f}" for o in OPTS[q])],
                [f"{q}_all_319", "; ".join(f"{o} {r['allp'][j]:.1f}" for j, o in enumerate(OPTS[q])), "percent (renormalised over options 1–5)"]]
    out += [["ari_q17_q18", round(obs_ari, 4), f"restricted-permutation null median {float(np.median(nullA)):.4f}; 95th pct {float(np.quantile(nullA, 0.95)):.4f}; p {pA:.4f} (descriptive)"]]
    lc.write_summary(OID, out)

    # ---- visual: two panels, one per question — each cluster's mean profile (markers) against all 319 (black bars), with silhouette vs null
    lc.setup_plot()
    fig, axes = plt.subplots(1, 2, figsize=(15, 6.2))
    mk = ["o", "s", "^", "D", "v", "P"]
    for ax, q in zip(axes, OPTS):
        r = res[q]
        opts = OPTS[q]
        for c in sorted(set(r["lab"])):
            x = Pf[(Pf.question == q) & (Pf.cluster == c)].iloc[0]
            ax.plot([x[f"opt{o}"] for o in opts], range(len(opts)), marker=mk[(c - 1) % 6], ms=7, lw=1,
                    label=f"cluster {c} ({int(x.groups)} groups)" + (f": {lc.short(x.members, 40)}" if x.groups <= 3 else ""))
        ax.plot(r["allp"], range(len(opts)), "|", color=lc.INK, ms=18, mew=2, label="all 319")
        ax.set_yticks(range(len(opts)))
        ax.set_yticklabels([f"{o} · {SHORT[q][o]}" for o in opts], fontsize=8.4)
        ax.set_ylim(len(opts) - 0.5, -0.5)
        ax.set_xlabel("Mean share of the cluster's groups (percent; options 1–5 renormalised)")
        verdict = "beyond" if r["sil"][r["kb"]] > r["p95"] else "not beyond"
        title = "Q17 How hard is it to develop the business case? (Vision)" if q == "Q17" else "Q18 How far does vendor material take the case? (Case)"
        ax.set_title(f"{title}\nbest k = {r['kb']}: silhouette {r['sil'][r['kb']]:.3f}, {verdict} the subsample null (95th pct {r['p95']:.3f})", loc="left", fontsize=9.6)
        ax.legend(fontsize=7.2, frameon=False, loc="lower right")
        ax.grid(axis="x", color=lc.GRID, lw=0.5)
    fig.suptitle(f"Types by the burden of the business case? Q17 and Q18 partitions agree by adjusted Rand {obs_ari:.2f} (restricted null 95th pct {float(np.quantile(nullA, 0.95)):.2f})",
                 x=0.01, ha="left", fontsize=10.6)
    lc.footer(fig, f"{OID} · CM02 average-linkage clustering of 39 usable groups; k by mean silhouette; null: {DRAWS} joint subsample redraws (multivariate hypergeometric; fixed "
                   "before results) · ARI null: within-dimension relabelling · markers and labels, not colour alone · groups share respondents across dimensions (R07)", y=-0.01)
    fig.tight_layout(rect=(0, 0.03, 1, 0.92))
    lc.save(fig, f"{OID}_clusters.svg")
    print(Pf.to_string())


if __name__ == "__main__":
    main()
