#!/usr/bin/env python3
"""L20261218-06 — CM04 correlation of two measures across groups: what makes a meeting valuable (Q11, Agree) beside whose agenda the
typical meeting serves (Q14, Vision) — mirror of valued against received, translated one gate along.

Question. The vendor's meeting playbook says: run a compelling demo, and the meeting is valuable (lexicon L12 'pitch; demo; presentation').
Decision-makers say what makes a meeting valuable (Q11) and, separately, what the typical meeting is like (Q14). Across the published
groups: where the typical meeting is more often the vendor's pitch, do more decision-makers or fewer call a meeting valuable for helping
them think about a business problem — and for a compelling demo?

Engine combinations (valid.csv, checked; the only two CM04 entries with Q14):
    CM04:Q11_1+Q14  'The meeting helps me think about how to solve a business problem.' × Q14
    CM04:Q11_6+Q14  'The presentation or demo was compelling.' × Q14
Q14 measure (fixed before results): the pitch share — options 1–2, 'They only want to tell me about their products and services…' and
'They listen for a key word or two so they can launch into a prepared pitch…' (VERBATIM, abridged) — the measure of the IN01:Q14 run
Scott called useful (06_visualization/inventory/verdicts.csv, 2026-11-10). Second measure, reported beside it: the customer-centred share
(options 4–5). Predictions stated before results (INFERRED): Q11_1 × pitch share negative (where meetings are more often a pitch, fewer
value a meeting for the business problem, or the reverse: positive, scarcity makes it valued); Q11_6 × pitch share positive (where the
pitch is the norm, the demo is what is judged). Two-sided p reported; no one-sided claim.
Units: the 39 published groups (n >= 25, 11 non-overlapping dimensions). Spearman rank correlation; p from a restricted permutation
(groups relabelled within their own dimension; 9,999 seeded draws; Anderson & ter Braak 2003), as in L20261214-02, so outputs compare.
BH across the four correlations.
Rules: R07 groups, not people (ecological: says nothing about whether the same person meets the pitch and values the demo); R01/R11
Q11 and Q14 each on its own axis — ranked across groups, never subtracted or put on one scale.
Writes outputs/L20261218-06_groups.csv, _pairs.csv, _scatter.svg, _summary.csv. No respondent is given a role level or stakeholder type.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.stats import rankdata  # noqa: E402

OID = "L20261218-06"
PERMS = 9999
SEED = 20261218
VALUED = {"Q11_1": "helps me think about how to solve a business problem", "Q11_6": "the presentation or demo was compelling"}
RECEIVED = {"pitch_1_2": ([1.0, 2.0], "pitch share (Q14 options 1–2)"), "customer_4_5": ([4.0, 5.0], "customer-centred share (Q14 options 4–5)")}


def zrank(v):
    r = rankdata(v)
    r = r - r.mean()
    return r / np.sqrt((r ** 2).sum())


def main():
    valid = set(lc.rd("06_visualization/inventory/valid.csv").combo_id)
    for a in VALUED:
        assert f"CM04:{a}+Q14" in valid, a
    gp, coh = lc.gate_profile(), lc.cohorts()
    groups = lc.groups39(coh)
    dimv = np.array([coh.loc[g, "dimension_id"] for g in groups])
    blocks = [np.where(dimv == d)[0] for d in dict.fromkeys(dimv)]
    sh = gp[gp["item"].isin(list(VALUED))].groupby(["item", "cohort"]).share_f.max()  # several-answer: one row per item × group
    q14 = gp[gp["item"] == "Q14"].dropna(subset=["o"])

    G = pd.DataFrame({"cohort": [lc.ALL] + groups, "group": ["All 319"] + [lc.label(g, coh) for g in groups],
                      "dimension": ["All"] + list(dimv), "n": [319] + [int(coh.loc[g, "n_i"]) for g in groups]})
    for a in VALUED:
        G[f"{a}_selected"] = [float(sh.loc[(a, g)]) for g in G.cohort]
    for k, (opts, _) in RECEIVED.items():
        s = q14[q14.o.isin(opts)].groupby("cohort").share_f.sum()
        G[f"Q14_{k}"] = [float(s[g]) for g in G.cohort]
    lc.write_csv(G.round(4), f"{OID}_groups.csv")
    g39 = G[G.cohort != lc.ALL].reset_index(drop=True)

    rng = np.random.default_rng(SEED)
    rows = []
    for a in VALUED:
        for k, (_, klab) in RECEIVED.items():
            y, x = zrank(g39[f"{a}_selected"].values), zrank(g39[f"Q14_{k}"].values)
            rho = float(x @ y)
            null = np.empty(PERMS)
            for t in range(PERMS):
                idx = np.arange(len(groups))
                for bl in blocks:
                    idx[bl] = bl[rng.permutation(len(bl))]
                null[t] = float(x[idx] @ y)
            p = (1 + int((np.abs(null) >= abs(rho) - 1e-12).sum())) / (PERMS + 1)
            rows.append({"valued": a, "valued_text_VERBATIM": lc.item_text(a), "received_measure": klab, "spearman_rho": round(rho, 4), "p_restricted_perm": round(p, 5),
                         "null_p2_5": round(float(np.quantile(null, 0.025)), 4), "null_p97_5": round(float(np.quantile(null, 0.975)), 4),
                         "groups": len(groups), "combo_id": f"CM04:{a}+Q14"})
    P = pd.DataFrame(rows)
    P["p_bh"] = lc.bh(P.p_restricted_perm.values).round(5)
    lc.write_csv(P, f"{OID}_pairs.csv")
    a319 = G[G.cohort == lc.ALL].iloc[0]

    def pr(a, k):
        r = P[(P.valued == a) & (P.received_measure == RECEIVED[k][1])].iloc[0]
        return r, f"rho {r.spearman_rho:+.3f} (p {r.p_restricted_perm:.4f}; BH {r.p_bh:.4f}; null 95% {r.null_p2_5:+.2f} to {r.null_p97_5:+.2f})"

    hi = g39.sort_values("Q14_pitch_1_2", ascending=False).head(5)
    lo = g39.sort_values("Q14_pitch_1_2").head(5)
    lc.write_summary(OID, [
        ["all_319", f"Q11_1 {a319.Q11_1_selected:.3f}; Q11_6 {a319.Q11_6_selected:.3f}; pitch share {a319.Q14_pitch_1_2:.3f}; customer-centred {a319.Q14_customer_4_5:.3f}", "shares, all 319 (each on its own axis)"],
        ["groups", len(groups), "usable groups of 11 non-overlapping dimensions; restricted permutation within dimension"],
        ["q11_1_vs_pitch", pr("Q11_1", "pitch_1_2")[0].spearman_rho, pr("Q11_1", "pitch_1_2")[1]],
        ["q11_6_vs_pitch", pr("Q11_6", "pitch_1_2")[0].spearman_rho, pr("Q11_6", "pitch_1_2")[1]],
        ["q11_1_vs_customer", pr("Q11_1", "customer_4_5")[0].spearman_rho, pr("Q11_1", "customer_4_5")[1]],
        ["q11_6_vs_customer", pr("Q11_6", "customer_4_5")[0].spearman_rho, pr("Q11_6", "customer_4_5")[1]],
        ["bh_below_05", int((P.p_bh < 0.05).sum()), "of 4 correlations"],
        ["pitch_range", f"{g39.Q14_pitch_1_2.min():.2f}–{g39.Q14_pitch_1_2.max():.2f}", "Q14 options 1–2 across the 39 groups"],
        ["most_pitch_groups", "; ".join(f"{lc.tagged(r.cohort, coh)} pitch {r.Q14_pitch_1_2:.2f} · Q11_1 {r.Q11_1_selected:.2f} · Q11_6 {r.Q11_6_selected:.2f}" for r in hi.itertuples()), "five groups with the highest pitch share"],
        ["least_pitch_groups", "; ".join(f"{lc.tagged(r.cohort, coh)} pitch {r.Q14_pitch_1_2:.2f} · Q11_1 {r.Q11_1_selected:.2f} · Q11_6 {r.Q11_6_selected:.2f}" for r in lo.itertuples()), "five groups with the lowest pitch share"],
    ])

    # ---- visual: two scatter panels (rank space would hide the values; plotted on each measure's own scale, axes never shared)
    lc.setup_plot()
    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.8))
    mk = {d: m for d, m in zip(dict.fromkeys(dimv), ["o", "s", "^", "D", "v", "P", "X", "<", ">", "h", "*"])}
    for ax, a in zip(axes, VALUED):
        r = P[(P.valued == a) & (P.received_measure == RECEIVED["pitch_1_2"][1])].iloc[0]
        for d in mk:
            s = g39[g39.dimension == d]
            ax.scatter(s.Q14_pitch_1_2, s[f"{a}_selected"], marker=mk[d], s=36, facecolor="white", edgecolor=lc.C1 if a == "Q11_1" else lc.C2, lw=1.1,
                       label=lc.DIM_TAG.get(d, d))
        ax.scatter([a319.Q14_pitch_1_2], [a319[f"{a}_selected"]], marker="+", s=160, color=lc.INK, lw=2, label="All 319")
        for t in pd.concat([g39.nlargest(2, f"{a}_selected"), g39.nsmallest(2, f"{a}_selected"), g39.nlargest(1, "Q14_pitch_1_2"), g39.nsmallest(1, "Q14_pitch_1_2")]).drop_duplicates("cohort").itertuples():
            ax.annotate(lc.tagged(t.cohort, coh, 22), (t.Q14_pitch_1_2, getattr(t, f"{a}_selected")), fontsize=6.8, xytext=(4, 3), textcoords="offset points")
        ax.set_xlabel("Q14 pitch share: the typical meeting is the vendor's\nproducts or a prepared pitch (options 1–2)")
        ax.set_ylabel(f"{a} selected (share of the group)")
        ax.set_title(f"{a} × Q14 — Spearman {r.spearman_rho:+.2f} (restricted p {r.p_restricted_perm:.3f}; BH {r.p_bh:.3f})", loc="left", fontsize=9.8)
        ax.grid(color=lc.GRID, lw=0.5)
    axes[1].legend(fontsize=7, frameon=True, framealpha=0.95, loc="upper left", ncol=2, title="marker = dimension", title_fontsize=7)
    fig.suptitle("Valued beside received, across the 39 published groups: what makes a meeting valuable (Q11, Agree) and whose agenda the typical meeting serves (Q14, Vision)",
                 x=0.01, ha="left", fontsize=10.4)
    lc.footer(fig, f"{OID} · CM04 Spearman across groups; p from {PERMS:,} restricted permutations within dimension · each measure on its own axis, never subtracted (R01, R11) · "
                   "groups, not people (R07, ecological) · groups of different dimensions share respondents", y=-0.01)
    fig.tight_layout(rect=(0, 0.03, 1, 0.93))
    lc.save(fig, f"{OID}_scatter.svg")
    print(P.to_string())


if __name__ == "__main__":
    main()
