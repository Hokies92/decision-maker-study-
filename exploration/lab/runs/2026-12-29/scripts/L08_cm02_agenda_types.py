#!/usr/bin/env python3
"""L20261229-08 — CM02 cohort profile clustering on the agenda decision-makers meet (Q14, Vision): the vendor tailors its pitch by segment —
a C-suite narrative, an IT deep dive, an industry story (identity: the segmented playbook). From the decision-makers' side: do the published
groups fall into types by the agenda salespeople actually bring — product talk, a keyword-triggered pitch, interest in how the product would
work for them, interest in their challenges, partnership — or is it one agenda for everyone?

Lead: CM02 has never been read on Q14 (engine combination CM02:Q14, valid.csv, never used); Q14 was read as a composition (LM34, 2026-12-27)
and by correspondence (CM01), not as types.
Method: CM02 cohort profile clustering (Kaufman & Rousseeuw 1990), procedure of L20261219-08 so runs compare: each of the 39 usable groups is
a profile of the five option shares in percentage points; average-linkage hierarchical clustering on Euclidean distance; k = 2 … 6 by the
highest mean silhouette.
Null fixed before results (subsample null): a one-answer item is a partition, so each group's five counts are redrawn jointly without
replacement from the 319 (multivariate hypergeometric of the group's n), 300 seeded draws (seed 20261229), clustered the same way; structure
counts only if the observed best silhouette exceeds the null 95th percentile.
Prediction fixed before results (PT01, PT62): no structure beyond the null — the agenda is one vendor-centred agenda in every kind of
decision-maker.
Rules: one question, its own five options (R03 satisfied: Q14 is one-answer); groups of different dimensions share respondents, so the types
describe published groups, not people (R07); n >= 25 (R05). No respondent is given a role level or stakeholder type. The study date is not used.
Writes outputs/L20261229-08_clusters.csv, _silhouettes.csv, _profiles.csv, _agenda.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-29/scripts/L08_cm02_agenda_types.py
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

OID = "L20261229-08"
DRAWS, SEED = 300, 20261229
OPTS = [1, 2, 3, 4, 5]
SHORT = {1: "only their products", 2: "keyword → prepared pitch", 3: "how their product would work for us", 4: "our challenges, suggestions", 5: "partnering for our success"}


def best_sil(X):
    """Carried unchanged from L20261219-08."""
    Z = linkage(X, method="average", metric="euclidean")
    out = {}
    for k in range(2, 7):
        lab = fcluster(Z, k, criterion="maxclust")
        out[k] = float(silhouette_score(X, lab)) if len(set(lab)) > 1 else float("nan")
    kb = max(out, key=lambda k: (out[k], -k))
    return kb, out, Z


def main():
    valid = set(lc.rd("06_visualization/inventory/valid.csv").combo_id)
    assert "CM02:Q14" in valid
    gp, coh = lc.gate_profile(), lc.cohorts()
    groups = lc.groups39(coh)
    ns = np.array([lc.base_n(gp, "Q14", g) for g in groups])
    X = np.array([[lc.top_share(gp, "Q14", g, [o]) * 100 for o in OPTS] for g in groups])
    na = lc.base_n(gp, "Q14", lc.ALL)
    allc = np.array(lc.counts(gp, "Q14", lc.ALL, na, options=OPTS), dtype=np.int64)
    allp = allc / allc.sum() * 100
    rng = np.random.default_rng(SEED)
    kb, sil, Z = best_sil(X)
    lab = fcluster(Z, kb, criterion="maxclust")
    null_best = np.empty(DRAWS)
    for t in range(DRAWS):
        Xn = np.array([rng.multivariate_hypergeometric(allc, int(n)) / n * 100 for n in ns])
        null_best[t] = max(v for v in best_sil(Xn)[1].values() if v == v)
    p95 = float(np.quantile(null_best, 0.95))
    p = (1 + int((null_best >= sil[kb]).sum())) / (DRAWS + 1)
    beyond = bool(sil[kb] > p95)
    C = pd.DataFrame({"cohort": groups, "label": [lc.tagged(g, coh) for g in groups], "dimension": [coh.loc[g, "dimension_id"] for g in groups], "n": ns, "cluster": lab,
                      **{f"opt{o}_share": np.round(X[:, j], 2) for j, o in enumerate(OPTS)}, "toward_customer_4_5": np.round(X[:, 3] + X[:, 4], 2), "combo_id": "CM02:Q14"})
    lc.write_csv(C, f"{OID}_clusters.csv")
    lc.write_csv(pd.DataFrame([{"k": k, "mean_silhouette": round(v, 4), "null_best_mean": round(float(null_best.mean()), 4), "null_best_p95": round(p95, 4)} for k, v in sil.items()]),
                 f"{OID}_silhouettes.csv")
    prof = []
    for c in sorted(set(lab)):
        m = C[C.cluster == c]
        row = {"cluster": int(c), "groups": len(m), "members": "; ".join(m.label), "dimensions": "; ".join(sorted({lc.DIM_TAG.get(d, d) for d in m.dimension}))}
        for j, o in enumerate(OPTS):
            row[f"opt{o}"] = round(float(X[lab == c, j].mean()), 2)
            row[f"opt{o}_minus_all"] = round(float(X[lab == c, j].mean() - allp[j]), 2)
        prof.append(row)
    Pf = pd.DataFrame(prof)
    lc.write_csv(Pf, f"{OID}_profiles.csv")
    small = Pf.sort_values(["groups", "cluster"]).iloc[0]
    tc = C.sort_values(["toward_customer_4_5", "cohort"], ascending=[False, True])
    lc.write_summary(OID, [
        ["groups", len(groups), "usable groups (n >= 25) of 11 non-overlapping dimensions; profile = five Q14 option shares"],
        ["all319", "; ".join(f"opt{o} {allp[j]:.1f}" for j, o in enumerate(OPTS)), "all 319, percent (options 4–5: " + f"{allp[3] + allp[4]:.1f})"],
        ["best_k", kb, f"mean silhouette {sil[kb]:.4f}; by k: " + "; ".join(f"{k} {v:.3f}" for k, v in sil.items())],
        ["null", round(float(null_best.mean()), 4), f"95th pct {p95:.4f}; observed exceeds it: {beyond}; p {p:.4f}"],
        ["structure_beyond_null", beyond, "rule fixed before results"],
        ["prediction", "held" if not beyond else "not held", "PT01 / PT62: no structure beyond the subsample null"],
        ["cluster_sizes", "; ".join(f"{r.cluster}: {r.groups}" for r in Pf.itertuples()), "groups per cluster"],
        ["smallest_cluster", small.members, "departures from all 319 (points): " + "; ".join(f"opt{o} {SHORT[o]} {small[f'opt{o}_minus_all']:+.1f}" for o in OPTS)],
        ["toward_customer_top", "; ".join(f"{r.label} {r.toward_customer_4_5:.1f}" for r in tc.head(4).itertuples()), "groups meeting the most agendas about their challenges or partnership (options 4–5, percent)"],
        ["toward_customer_bottom", "; ".join(f"{r.label} {r.toward_customer_4_5:.1f}" for r in tc.tail(4).itertuples()), "the fewest"],
        ["range_4_5", f"{C.toward_customer_4_5.min():.1f} to {C.toward_customer_4_5.max():.1f}", "options 4–5 across the 39 groups (percent)"],
    ])

    # ---- visual: (left) stacked option shares per group, ordered by cluster then by options 4–5; (right) silhouette against the null
    lc.setup_plot()
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(16, 11), gridspec_kw={"width_ratios": [2.4, 1]})
    order = C.sort_values(["cluster", "toward_customer_4_5", "cohort"], ascending=[True, False, True]).reset_index(drop=True)
    hat = ["", "//", "..", "xx", "\\\\"]
    cols = [lc.C2, lc.C5, lc.C6, lc.C1, lc.C3]
    for y, r in order.iterrows():
        left = 0.0
        for j, o in enumerate(OPTS):
            v = r[f"opt{o}_share"]
            ax.barh(y, v, left=left, color=cols[j], hatch=hat[j], edgecolor="white", lw=0.4, height=0.8)
            left += v
        ax.text(101, y, f"c{r.cluster} · 4–5: {r.toward_customer_4_5:.0f}%", va="center", fontsize=6.8)
    left = 0.0
    for j, o in enumerate(OPTS):
        ax.barh(-1.5, allp[j], left=left, color=cols[j], hatch=hat[j], edgecolor=lc.INK, lw=0.6, height=0.9)
        left += allp[j]
    ax.set_yticks([-1.5] + list(range(len(order))))
    ax.set_yticklabels(["ALL 319"] + list(order.label), fontsize=6.8)
    ax.set_ylim(len(order) - 0.4, -2.3)
    ax.set_xlim(0, 118)
    ax.set_xlabel("share of the group's answers (percent)")
    ax.legend(handles=[plt.Rectangle((0, 0), 1, 1, facecolor=cols[j], hatch=hat[j], edgecolor=lc.INK, label=f"{o} {SHORT[o]}") for j, o in enumerate(OPTS)],
              fontsize=7.4, frameon=False, loc="lower center", ncol=3, bbox_to_anchor=(0.45, -0.09))
    ax.set_title("Q14 agenda, by group; c = cluster (average linkage, best k by silhouette)", loc="left", fontsize=9)
    ks = list(sil)
    bx.plot(ks, [sil[k] for k in ks], marker="o", color=lc.C1, label="observed mean silhouette")
    bx.axhline(p95, color=lc.C2, ls="--", label=f"null best, 95th pct ({p95:.3f})")
    bx.axhline(float(null_best.mean()), color=lc.MUTED, ls=":", label=f"null best, mean ({null_best.mean():.3f})")
    bx.set_xlabel("k (clusters)")
    bx.set_ylabel("mean silhouette")
    bx.legend(fontsize=7.6, frameon=False, loc="upper right")
    bx.set_title(f"Structure beyond the subsample null: {'yes' if beyond else 'no'} (p {p:.3f})", loc="left", fontsize=9)
    fig.suptitle("Does any kind of decision-maker meet a different agenda? Types of the agenda salespeople bring (Q14), across 39 groups", x=0.01, ha="left", fontsize=11.5)
    fig.tight_layout(rect=(0, 0.04, 1, 0.96))
    lc.footer(fig, f"{OID} · CM02 cohort profile clustering (Kaufman & Rousseeuw 1990), procedure of L20261219-08 · subsample null: 300 multivariate hypergeometric draws of each group's n "
              "from all 319 · hatching and labels, not colour alone · groups share respondents across dimensions: types describe groups, not people (R07)", y=0.01)
    lc.save(fig, f"{OID}_agenda.svg")
    print(open(lc.OUT / f"{OID}_summary.csv").read())


if __name__ == "__main__":
    main()
