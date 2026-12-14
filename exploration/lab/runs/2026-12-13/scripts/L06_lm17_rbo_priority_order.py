#!/usr/bin/env python3
"""L20261213-06 — LM17 (new method candidate) Rank-biased overlap of item rankings between groups: personas assume that different kinds
of decision-maker want different things first. Across every gate, do the published segments put the items of a question in a different
order at the top — beyond what sampling alone would reorder?

Method: rank-biased overlap, extrapolated form RBO_ext (Webber, Moffat & Zobel 2010), persistence p = 0.8 (stated before results: the top
three ranks carry about half the weight), between every pair of non-overlapping groups of one dimension (R06), each ranking the items of
one question by its own share (ties broken by item order). Null: a parametric bootstrap in which every group draws each item's share
from the all-319 share at its own size (Binomial(n_g, p_item) / n_g; 499 seeded draws per pair; Efron & Tibshirani 1993); p = share of
null draws with RBO at or below the observed (lower RBO = more reordering); BH over all pairs.
Items and the share that ranks them (stated before results; one statistic per question, never mixed across questions, R01): Q1 selected
(Baseline); Q3 and Q4 'Frequently' (Access); Q7 selected (Access); Q8 'Frequently' (Agree); Q11 selected (Agree); Q12 Agree + Strongly
agree (Vision); Q13 'Important, and a differentiator' (Vision); Q15 selected (Vision); Q19 Very or Somewhat important (Case; the engine's top-two). 'Other' items excluded.
Engine: DS06 (rank items within one question) is valid for each of these item sets (valid.csv; checked by run_all.py); LM17 compares those
rankings between groups (method candidate, exploration/lab/method_candidates.csv).
Limits: the null draws items independently within a group (the source has no respondent-level structured data, R04), which ignores
correlation between items answered by the same people; groups, not people (R07); n >= 25 (R05).
Writes outputs/L20261213-06_pairs.csv, _by_question.csv, _rbo.svg, _summary.csv.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261213-06"
P_PERSIST = 0.8
DRAWS = 499
QS = [("Q1", [f"Q1_{i}" for i in range(1, 11)], None, "Baseline", "selected"),
      ("Q3", [f"Q3_{i}" for i in range(1, 7)], [4.0], "Access", "Frequently"),
      ("Q4", [f"Q4_{i}" for i in range(1, 5)], [4.0], "Access", "Frequently"),
      ("Q7", [f"Q7_{i}" for i in range(1, 8)], None, "Access", "selected"),
      ("Q8", [f"Q8_{i}" for i in range(1, 8)], [4.0], "Agree", "Frequently"),
      ("Q11", [f"Q11_{i}" for i in range(1, 7)], None, "Agree", "selected"),
      ("Q12", [f"Q12_{i}" for i in range(1, 10)], [3.0, 4.0], "Vision", "agree"),
      ("Q13", [f"Q13_{i}" for i in range(1, 10)], [3.0], "Vision", "differentiator"),
      ("Q15", [f"Q15_{i}" for i in range(1, 7)], None, "Vision", "selected"),
      ("Q19", [f"Q19_{i}" for i in (1, 2, 3, 5, 6)], [1.0, 2.0], "Case", "very or somewhat important")]
DS06 = {"Q1": "DS06:Q1_1+Q1_2+Q1_3+Q1_4+Q1_5+Q1_6+Q1_7+Q1_8+Q1_9+Q1_10+Q1_11", "Q3": "DS06:Q3_1__topbox+Q3_2__topbox+Q3_3__topbox+Q3_4__topbox+Q3_5__topbox+Q3_6__topbox",
        "Q4": "DS06:Q4_1__topbox+Q4_2__topbox+Q4_3__topbox+Q4_4__topbox", "Q7": "DS06:Q7_1+Q7_2+Q7_3+Q7_4+Q7_5+Q7_6+Q7_7+Q7_8",
        "Q8": "DS06:Q8_1__topbox+Q8_2__topbox+Q8_3__topbox+Q8_4__topbox+Q8_5__topbox+Q8_6__topbox+Q8_7__topbox", "Q11": "DS06:Q11_1+Q11_2+Q11_3+Q11_4+Q11_5+Q11_6+Q11_7",
        "Q12": "DS06:Q12_1__top2+Q12_2__top2+Q12_3__top2+Q12_4__top2+Q12_5__top2+Q12_6__top2+Q12_7__top2+Q12_8__top2+Q12_9__top2",
        "Q13": "DS06:Q13_1__differentiator+Q13_2__differentiator+Q13_3__differentiator+Q13_4__differentiator+Q13_5__differentiator+Q13_6__differentiator+Q13_7__differentiator+Q13_8__differentiator+Q13_9__differentiator",
        "Q15": "DS06:Q15_1+Q15_2+Q15_3+Q15_4+Q15_5+Q15_6+Q15_7+Q15_8", "Q19": "DS06:Q19_1__top2+Q19_2__top2+Q19_3__top2+Q19_5__top2+Q19_6__top2"}


def rbo_ext(r1, r2, p=P_PERSIST):
    """Extrapolated rank-biased overlap of two complete rankings of the same items (Webber, Moffat & Zobel 2010, eq. 32)."""
    k = len(r1)
    s1, s2, tot = set(), set(), 0.0
    x = 0
    for d in range(1, k + 1):
        a, b = r1[d - 1], r2[d - 1]
        if a == b:
            x += 1
        else:
            x += (a in s2) + (b in s1)
        s1.add(a)
        s2.add(b)
        tot += x / d * p ** d
    return float(x / k * p ** k + (1 - p) / p * tot)


def ranking(v):
    return tuple(np.lexsort((np.arange(len(v)), -np.asarray(v))))


def share(gp, it, g, opts):
    q = gp[(gp["item"] == it) & (gp.cohort == g)]
    if opts is None:
        return float(q.share_f.iloc[0])
    return float(q[q.o.isin(opts)].share_f.sum())


def main():
    gp, coh, dims = lc.gate_profile(), lc.cohorts(), lc.dimensions()
    groups = lc.groups39(coh)
    bydim = {}
    for g in groups:
        bydim.setdefault(coh.loc[g, "dimension_id"], []).append(g)
    rng = np.random.default_rng(20261213)
    rows = []
    for q, items, opts, gate, stat in QS:
        allv = np.array([share(gp, it, lc.ALL, opts) for it in items])
        vals = {g: np.array([share(gp, it, g, opts) for it in items]) for g in groups}
        for d, gs in bydim.items():
            for i in range(len(gs)):
                for j in range(i + 1, len(gs)):
                    a, b = gs[i], gs[j]
                    obs = rbo_ext(ranking(vals[a]), ranking(vals[b]))
                    na, nb = int(coh.loc[a, "n_i"]), int(coh.loc[b, "n_i"])
                    null = np.array([rbo_ext(ranking(rng.binomial(na, allv) / na), ranking(rng.binomial(nb, allv) / nb)) for _ in range(DRAWS)])
                    rows.append({"question": q, "gate": gate, "statistic": stat, "ds06_combo": DS06[q], "dimension": dims.loc[d, "name"],
                                 "group_a": lc.label(a, coh, dims, short=True), "group_b": lc.label(b, coh, dims, short=True), "n_a": na, "n_b": nb,
                                 "rbo": round(obs, 4), "null_median": round(float(np.median(null)), 4), "null_p05": round(float(np.quantile(null, 0.05)), 4),
                                 "p_reorder": round(float((np.sum(null <= obs + 1e-12) + 1) / (DRAWS + 1)), 4),
                                 "top3_a": "; ".join(items[k] for k in ranking(vals[a])[:3]), "top3_b": "; ".join(items[k] for k in ranking(vals[b])[:3])})
    P = pd.DataFrame(rows)
    P["p_bh"] = np.round(lc.bh(P.p_reorder.to_numpy()), 4)
    P["holds_after_bh"] = P.p_bh < 0.05
    P["below_null_p05"] = P.rbo < P.null_p05
    lc.write_csv(P, f"{OID}_pairs.csv")
    Q = P.groupby(["question", "gate"], sort=False).agg(pairs=("rbo", "size"), rbo_median=("rbo", "median"), null_median=("null_median", "median"),
                                                         below_p05=("below_null_p05", "sum"), holding_after_bh=("holds_after_bh", "sum")).reset_index()
    Q["expected_below_p05"] = (Q.pairs * 0.05).round(2)
    Q["all_top1"] = [items[int(np.argmax([share(gp, it, lc.ALL, opts) for it in items]))] for _, items, opts, _, _ in QS]
    for c in ("rbo_median", "null_median"):
        Q[c] = Q[c].round(4)
    lc.write_csv(Q, f"{OID}_by_question.csv")
    D = P.groupby("dimension").below_null_p05.agg(["sum", "size"])
    hold = P[P.holds_after_bh]
    lc.write_summary(OID, [
        ["pairs", len(P), f"{len(QS)} questions × group pairs within 11 non-overlapping dimensions (n >= 25); {DRAWS} null draws each"],
        ["below_null_p05", f"{int(P.below_null_p05.sum())} of {len(P)}", f"expected by chance about {len(P) * 0.05:.1f}"],
        ["holding_after_bh", len(hold), "; ".join(f"{r.question} {r.group_a} vs {r.group_b} ({r.dimension}) RBO {r.rbo:.3f} vs null {r.null_median:.3f}" for r in hold.itertuples()) or "none"],
        ["median_rbo_all", round(float(P.rbo.median()), 4), f"null median {P.null_median.median():.4f} (1 = same order)"],
        ["by_question", "; ".join(f"{r.question} ({r.gate}) RBO {r.rbo_median:.3f} / null {r.null_median:.3f}; below p05 {int(r.below_p05)} of {r.pairs}" for r in Q.itertuples()), ""],
        ["by_dimension_below_p05", "; ".join(f"{d} {int(r['sum'])} of {int(r['size'])}" for d, r in D.sort_values("sum", ascending=False).iterrows()), ""],
        ["most_reordered", "; ".join(f"{r.question} {r.group_a} vs {r.group_b} RBO {r.rbo:.3f} (p {r.p_reorder:.3f}); tops {r.top3_a} | {r.top3_b}" for r in P.nsmallest(4, "rbo").itertuples()), ""],
    ])

    lc.setup_plot()
    fig, ax = plt.subplots(figsize=(13, 7))
    rng2 = np.random.default_rng(1)
    for k, (q, _, _, gate, stat) in enumerate(QS):
        m = P[P.question == q]
        jit = rng2.uniform(-0.18, 0.18, len(m))
        ax.scatter(np.full(len(m), k) + jit, m.rbo, s=16, facecolor=np.where(m.below_null_p05, lc.C2, "white"), edgecolor=lc.INK, lw=0.6, zorder=3,
                   marker="o")
        lo, md = float(m.null_p05.median()), float(m.null_median.median())
        ax.plot([k - 0.32, k + 0.32], [md, md], color=lc.C1, lw=2.2, zorder=4)
        ax.plot([k - 0.32, k + 0.32], [lo, lo], color=lc.C1, lw=1.2, ls="--", zorder=4)
    ax.set_xticks(range(len(QS)))
    ax.set_xticklabels([f"{q}\n{gate}\n({stat.replace('very or somewhat important', 'top two')})" for q, _, _, gate, stat in QS], fontsize=7.5)
    ax.set_ylabel("rank-biased overlap between two groups (1 = same order at the top)")
    ax.set_ylim(0, 1.02)
    ax.grid(axis="y", color=lc.GRID, lw=0.5)
    s = {r.metric: r.value for r in pd.read_csv(lc.OUT / f"{OID}_summary.csv", dtype=str, keep_default_na=False).itertuples()}
    ax.set_title(f"Do segments put different things first? {s['pairs']} group pairs: {s['below_null_p05']} reorder beyond the sampling null's 5th percentile "
                 f"(filled); {s['holding_after_bh']} after BH", loc="left", fontsize=10)
    lc.footer(fig, f"{OID} · LM17 (method candidate) rank-biased overlap, extrapolated, p = {P_PERSIST} (Webber, Moffat & Zobel 2010) · solid line = median of the pairs' null "
              f"medians; dashed = median null 5th percentile · null: each group draws each item from the all-319 share at its own n ({DRAWS} draws) · groups, not "
              f"people (R07) · data: outputs/{OID}_pairs.csv, _by_question.csv")
    lc.save(fig, f"{OID}_rbo.svg")


if __name__ == "__main__":
    main()
