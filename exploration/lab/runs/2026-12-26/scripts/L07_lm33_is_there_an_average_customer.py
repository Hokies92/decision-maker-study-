#!/usr/bin/env python3
"""L20261226-07 — LM33 (new) social-choice aggregation of group rankings (Kemeny–Young consensus, Condorcet check) with a parametric
bootstrap null: when every kind of decision-maker ranks the options of a question in its own order, does the ranking of 'all 319' — the
vendor's average customer — stand for them, or does aggregating the segments produce an order no segment holds?

Question (holistic; rotation: every segment in turn takes the place of the average). A vendor that plans for 'the customer' plans for
the all-respondent ranking. Social choice theory says that aggregating several orders can produce an order no voter holds, or none at
all (Condorcet 1785; Arrow 1951). Each of the 39 groups (n >= 25, 11 exclusive dimensions; every respondent appears once in each
dimension, so every respondent carries equal weight) is a voter with its own ranking of a question's options.
Readings (fixed before results; one question at a time, R01): Q1 qualities of a strategic provider (Q1_1 … Q1_10, share selecting);
Q7 reasons to take an appointment (Q7_1 … Q7_7); Q8 what salespeople are prepared with (Q8_1 … Q8_7, 'Frequently'); Q11 a valuable
meeting (Q11_1 … Q11_6); Q13 what sets a meeting apart (Q13_1 … Q13_9, 'Important, and a differentiator'); Q15 why an interest stalled
(Q15_1 … Q15_6); Q19 shaping a vision into a plan (Q19_1, _2, _3, _5, _6, 'Very important'). 'Other' and 'Don't know' left out.
Per question: (1) pairwise majority among the 39 voters (ties count half); Condorcet winner and loser; number of 3-cycles in the strict
majority tournament; (2) the Kemeny–Young consensus ranking (minimum total pairwise disagreement with the 39 voters), exact by dynamic
programming over subsets; (3) Kendall distance (share of item pairs ordered differently; ties half) of each voter from the all-319
ranking, and of the Kemeny ranking from it; (4) null: every group's shares redrawn binomially at its own base from the all-319 shares
(items drawn independently; 999 draws, seed 20261226) — how far segments' orders would sit from the average by sampling alone; one-sided
p for the observed mean distance. Per group: its mean distance over the seven questions (who is least like the average customer).
Rules: ranks inside one question only (R01; DS06 combinations in valid.csv); groups n >= 25 (R05); groups, not people (R07). Limits:
items are drawn independently in the null although answers within a person go together (R04: no joint draw possible). No respondent is
given a role level or stakeholder type. The study date is not used.
Writes outputs/L20261226-07_questions.csv, _groups.csv, _majority.csv, _consensus.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-26/scripts/L07_lm33_is_there_an_average_customer.py
"""
import itertools
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261226-07"
SEED = 20261226
DRAWS = 999
QUESTIONS = {
    "Q1": ([f"Q1_{i}" for i in range(1, 11)], None, "share selecting"),
    "Q7": ([f"Q7_{i}" for i in range(1, 8)], None, "share selecting"),
    "Q8": ([f"Q8_{i}" for i in range(1, 8)], [4], "'Frequently'"),
    "Q11": ([f"Q11_{i}" for i in range(1, 7)], None, "share selecting"),
    "Q13": ([f"Q13_{i}" for i in range(1, 10)], [3], "'Important, and a differentiator'"),
    "Q15": ([f"Q15_{i}" for i in range(1, 7)], None, "share selecting"),
    "Q19": (["Q19_1", "Q19_2", "Q19_3", "Q19_5", "Q19_6"], [1], "'Very important'"),
}
COMBO = {"Q1": "DS06:Q1_1+Q1_2+Q1_3+Q1_4+Q1_5+Q1_6+Q1_7+Q1_8+Q1_9+Q1_10+Q1_11", "Q7": "DS06:Q7_1+Q7_2+Q7_3+Q7_4+Q7_5+Q7_6+Q7_7+Q7_8",
         "Q8": "DS06:Q8_1+Q8_2+Q8_3+Q8_4+Q8_5+Q8_6+Q8_7", "Q11": "DS06:Q11_1+Q11_2+Q11_3+Q11_4+Q11_5+Q11_6+Q11_7",
         "Q13": "DS06:Q13_1+Q13_2+Q13_3+Q13_4+Q13_5+Q13_6+Q13_7+Q13_8+Q13_9", "Q15": "DS06:Q15_1+Q15_2+Q15_3+Q15_4+Q15_5+Q15_6+Q15_7+Q15_8",
         "Q19": "DS06:Q19_1+Q19_2+Q19_3+Q19_5+Q19_6"}


def kendall(a, b):
    """Share of item pairs ordered differently by two score vectors (higher = ranked higher); a tie in either counts half."""
    m = len(a)
    s = 0.0
    for i, j in itertools.combinations(range(m), 2):
        x, y = np.sign(a[i] - a[j]), np.sign(b[i] - b[j])
        s += 0.5 if (x == 0 or y == 0) else (1.0 if x != y else 0.0)
    return s / (m * (m - 1) / 2)


def majority(S):
    """W[a, b] = number of voters (rows of S) with a above b; ties half."""
    m = S.shape[1]
    W = np.zeros((m, m))
    for a in range(m):
        for b in range(m):
            if a != b:
                W[a, b] = (S[:, a] > S[:, b]).sum() + 0.5 * (S[:, a] == S[:, b]).sum()
    return W


def kemeny(W):
    """Exact Kemeny–Young ranking by dynamic programming over subsets: placing v after the set P costs sum_{u in P} W[v, u] (voters who
    put v above an item placed before it). Returns (order, total disagreement)."""
    m = W.shape[0]
    INF = float("inf")
    dp = [INF] * (1 << m)
    par = [-1] * (1 << m)
    dp[0] = 0.0
    for S in range(1 << m):
        if dp[S] == INF:
            continue
        for v in range(m):
            if not S >> v & 1:
                c = dp[S] + sum(W[v, u] for u in range(m) if S >> u & 1)
                T = S | (1 << v)
                if c < dp[T] - 1e-12:
                    dp[T], par[T] = c, v
    order, S = [], (1 << m) - 1
    while S:
        v = par[S]
        order.append(v)
        S ^= 1 << v
    return order[::-1], dp[(1 << m) - 1]


def cycles3(W, voters):
    beat = W > voters / 2
    m = W.shape[0]
    return sum(1 for a, b, c in itertools.combinations(range(m), 3)
               if (beat[a, b] and beat[b, c] and beat[c, a]) or (beat[b, a] and beat[c, b] and beat[a, c]))


def main():
    gp, coh = lc.gate_profile(), lc.cohorts()
    groups = lc.groups39(coh)
    rng = np.random.default_rng(SEED)
    qrows, grows, mrows = [], [], []
    for q, (items, opts, reading) in QUESTIONS.items():
        n_g = np.array([lc.base_n(gp, items[0], g) for g in groups])
        S = np.array([[(lc.top_share(gp, it, g, opts) if opts else lc.sel_share(gp, it, g)) for it in items] for g in groups])
        s0 = np.array([(lc.top_share(gp, it, lc.ALL, opts) if opts else lc.sel_share(gp, it, lc.ALL)) for it in items])
        V = len(groups)
        W = majority(S)
        cw = [items[a] for a in range(len(items)) if all(W[a, b] > V / 2 for b in range(len(items)) if b != a)]
        cl = [items[a] for a in range(len(items)) if all(W[a, b] < V / 2 for b in range(len(items)) if b != a)]
        order, cost = kemeny(W)
        kscore = np.empty(len(items))
        for pos, v in enumerate(order):
            kscore[v] = len(items) - pos
        d_groups = np.array([kendall(S[i], s0) for i in range(V)])
        d_kem = kendall(kscore, s0)
        null = np.empty(DRAWS)
        for t in range(DRAWS):
            Sn = rng.binomial(n_g[:, None], s0[None, :]) / n_g[:, None]
            null[t] = np.mean([kendall(Sn[i], s0) for i in range(V)])
        p = float((1 + (null >= d_groups.mean() - 1e-12).sum()) / (DRAWS + 1))
        top0 = items[int(np.argmax(s0))]
        top_same = int(sum(items[int(np.argmax(S[i]))] == top0 for i in range(V)))
        top3_0 = set(np.array(items)[np.argsort(-s0)[:3]])
        top3_same = int(sum(set(np.array(items)[np.argsort(-S[i])[:3]]) == top3_0 for i in range(V)))
        qrows.append({"question": q, "reading": reading, "items": len(items), "voters": V,
                      "all319_order": " > ".join(np.array(items)[np.argsort(-s0, kind="stable")]),
                      "kemeny_order": " > ".join(items[v] for v in order), "kemeny_disagreement": round(cost, 1),
                      "kemeny_vs_all319_distance": round(d_kem, 4), "condorcet_winner": "; ".join(cw) or "none", "condorcet_loser": "; ".join(cl) or "none",
                      "majority_3cycles": cycles3(W, V), "mean_distance_groups": round(d_groups.mean(), 4), "max_distance_group": lc.tagged(groups[int(np.argmax(d_groups))], coh),
                      "max_distance": round(d_groups.max(), 4), "null_mean_distance": round(null.mean(), 4), "null_hi95": round(float(np.quantile(null, 0.95)), 4),
                      "p_more_than_sampling": round(p, 4), "groups_same_top": top_same, "groups_same_top3": top3_same, "all319_top": top0, "combo_id": COMBO[q]})
        for i, g in enumerate(groups):
            grows.append({"question": q, "cohort": g, "label": lc.tagged(g, coh), "dimension": coh.loc[g, "dimension_id"], "n": int(n_g[i]),
                          "distance_from_all319": round(d_groups[i], 4), "top_item": items[int(np.argmax(S[i]))]})
        for a in range(len(items)):
            for b in range(len(items)):
                if a != b:
                    mrows.append({"question": q, "item_a": items[a], "item_b": items[b], "voters_a_above_b": W[a, b]})
    Q = pd.DataFrame(qrows)
    G = pd.DataFrame(grows)
    lc.write_csv(Q, f"{OID}_questions.csv")
    lc.write_csv(pd.DataFrame(mrows), f"{OID}_majority.csv")
    GM = G.groupby(["cohort", "label", "dimension", "n"], as_index=False).distance_from_all319.mean().rename(columns={"distance_from_all319": "mean_distance"})
    GM["mean_distance"] = GM.mean_distance.round(4)
    GM = GM.sort_values(["mean_distance", "cohort"], ascending=[False, True])
    G2 = G.merge(GM[["cohort", "mean_distance"]], on="cohort")
    lc.write_csv(G2, f"{OID}_groups.csv")
    lc.write_summary(OID, [
        ["questions", len(Q), "; ".join(f"{r.question} ({r.items} items)" for r in Q.itertuples())],
        ["condorcet_winners", "; ".join(f"{r.question} {r.condorcet_winner}" for r in Q.itertuples()), "item a majority of the 39 groups put above every other item"],
        ["kemeny_equals_all319", int((Q.kemeny_vs_all319_distance == 0).sum()), "; ".join(f"{r.question} {r.kemeny_vs_all319_distance:.3f}" for r in Q.itertuples()) + " (Kendall distance, Kemeny vs all 319)"],
        ["cycles", int(Q.majority_3cycles.sum()), "; ".join(f"{r.question} {r.majority_3cycles}" for r in Q.itertuples()) + " (3-cycles in the strict majority tournament)"],
        ["distance_vs_sampling", "; ".join(f"{r.question} {r.mean_distance_groups:.3f} vs {r.null_mean_distance:.3f} (p {r.p_more_than_sampling:.3f})" for r in Q.itertuples()),
         "mean Kendall distance of the 39 groups from the all-319 order, against binomial redraws at each group's base"],
        ["beyond_sampling", int((Q.p_more_than_sampling < 0.05).sum()), "; ".join(r.question for r in Q[Q.p_more_than_sampling < 0.05].itertuples()) or "none"],
        ["same_top", "; ".join(f"{r.question} {r.groups_same_top}/39 ({r.all319_top})" for r in Q.itertuples()), "groups whose own top item is the all-319 top item"],
        ["same_top3", "; ".join(f"{r.question} {r.groups_same_top3}/39" for r in Q.itertuples()), "groups whose top three (as a set) are the all-319 top three"],
        ["least_typical", "; ".join(f"{r.label} {r.mean_distance:.3f}" for r in GM.head(5).itertuples()), "mean distance from the all-319 order over the seven questions"],
        ["most_typical", "; ".join(f"{r.label} {r.mean_distance:.3f}" for r in GM.tail(5).iloc[::-1].itertuples()), "closest to the all-319 order"],
    ])

    # ---- visual: (left) per question, observed mean distance vs null band; (right) groups' mean distance (dot per group, marker by dimension)
    lc.setup_plot()
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(16, 8.2), gridspec_kw={"width_ratios": [1, 1.25]})
    for k, r in enumerate(Q.itertuples()):
        ax.plot([0, r.null_hi95], [k, k], color=lc.GRID, lw=9, solid_capstyle="butt")
        ax.scatter(r.null_mean_distance, k, marker="|", s=180, color=lc.INK)
        ax.scatter(r.mean_distance_groups, k, marker="D", s=70, color=lc.C2, edgecolor=lc.INK, zorder=3)
        ax.text(max(r.mean_distance_groups, r.null_hi95) + 0.005, k,
                f"{r.mean_distance_groups:.3f} vs {r.null_mean_distance:.3f} · p {r.p_more_than_sampling:.3f} · Condorcet winner {r.condorcet_winner} · same top {r.groups_same_top}/39",
                va="center", fontsize=7.6)
    ax.set_yticks(range(len(Q)))
    ax.set_yticklabels([f"{r.question} ({r.items} items)\n{r.reading}" for r in Q.itertuples()], fontsize=8)
    ax.set_ylim(len(Q) - 0.5, -0.6)
    ax.set_xlim(0, 0.5)
    ax.set_xlabel("mean Kendall distance of the 39 groups' orders from the all-319 order")
    ax.set_title("Do segments order the options differently from the average customer more than sampling would?\n(band: up to the 95th percentile of 999 binomial redraws; | null mean)",
                 loc="left", fontsize=9)
    dims = list(dict.fromkeys(GM.sort_values("dimension").dimension))
    dmark = {d: m for d, m in zip(dims, ["o", "s", "D", "^", "v", "P", "X", "<", ">", "*", "d"])}
    order = GM.sort_values(["mean_distance", "cohort"], ascending=[True, True]).reset_index(drop=True)
    for i, r in order.iterrows():
        bx.scatter(r.mean_distance, i, marker=dmark[r.dimension], s=40, facecolor="white", edgecolor=lc.INK, lw=0.8)
        bx.text(r.mean_distance + 0.004, i, f"{r.label} ({r.n})", va="center", fontsize=6.6)
    bx.set_yticks([])
    bx.set_xlabel("mean distance from the all-319 order over the seven questions")
    bx.set_xlim(0, order.mean_distance.max() + 0.12)
    hd = [plt.Line2D([], [], marker=dmark[d], ls="", markerfacecolor="white", markeredgecolor=lc.INK, label=lc.DIM_TAG.get(d, d)) for d in dmark]
    bx.legend(handles=hd, fontsize=7, frameon=False, loc="lower right", title="dimension", title_fontsize=7)
    bx.set_title("Who is least like the average customer? (top = farthest)", loc="left", fontsize=9)
    bx.set_ylim(-1, len(order))
    fig.suptitle("Is there an average customer? Seven questions, 39 kinds of decision-maker as voters", x=0.01, ha="left", fontsize=12)
    fig.tight_layout(rect=(0, 0.05, 1, 0.95))
    lc.footer(fig, f"{OID} · LM33 social-choice aggregation: Kemeny–Young consensus (Kemeny 1959; Young & Levenglick 1978), Condorcet check (Condorcet 1785) — method candidate, new today · "
              "parametric bootstrap null, items drawn independently (R04: no joint draw) · ranks inside one question only (R01) · counts reconstructed from rounded shares · groups, not people (R07)",
              y=0.02)
    lc.save(fig, f"{OID}_consensus.svg")
    print(open(lc.OUT / f"{OID}_summary.csv").read())


if __name__ == "__main__":
    main()
