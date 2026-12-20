#!/usr/bin/env python3
"""L20261219-06 — CM04 correlation of two measures across groups: what vendor material is like when it arrives (Q12, Vision) beside what
help decision-makers call important for turning a vision into a plan (Q19, Case) — received mirrored against valued, one gate along.

Question (lead of 2026-12-18: PT35 mirror at Case). Yesterday, across groups, a meeting about the business problem was valued more where the
pitch was commoner (Q11 × Q14): what is scarce is valued. One gate along: in groups where more decision-makers find vendor material
relevant and useful — or useless — do more or fewer call a way to keep proving value, or a conceptual model of how the pieces fit,
important for the plan?

Engine combinations (valid.csv, checked), fixed before results:
    CM04:Q12_5__top2+Q19_6__top2  'The materials provided are relevant and useful to me.' × 'A clear way to make sure the initiative continuously adds value…'
    CM04:Q12_5__top2+Q19_1__top2  'The materials provided are relevant and useful to me.' × 'A conceptual model or framework to see how the pieces all fit together'
    CM04:Q12_1__top2+Q19_6__top2  'Much of the material is useless.' × 'A clear way to make sure the initiative continuously adds value…'
    CM04:Q12_1__top2+Q19_1__top2  'Much of the material is useless.' × 'A conceptual model or framework to see how the pieces all fit together'
Measures: Q12 agreement = 'Agree' or 'Strongly agree' (options 3–4); Q19 importance = 'Very important' or 'Somewhat important' (options
1–2, the engine's __top2). No direction predicted; two-sided p. The top-two Q19 share is near its ceiling in most groups; a 'very important'
measure would discriminate more, but the engine has no Q19 top-box field, so it is not run here (proposal P20261219-02; a first draft
computed it and it was withdrawn before publication — its numbers are not reported).
Units: the 39 published groups (n >= 25, 11 non-overlapping dimensions). Spearman rank correlation; p from 9,999 restricted permutations
within dimension (Anderson & ter Braak 2003), procedure of L20261218-06 unchanged. BH across the four correlations.
Rules: R07 groups, not people (ecological); R01/R11 each measure on its own axis, ranked across groups, never subtracted.
Writes outputs/L20261219-06_groups.csv, _pairs.csv, _scatter.svg, _summary.csv. No respondent is given a role level or stakeholder type.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.stats import rankdata  # noqa: E402

OID = "L20261219-06"
PERMS = 9999
SEED = 20261219
RECEIVED = {"Q12_5": "relevant and useful", "Q12_1": "much of it is useless"}
VALUED = {"Q19_6": "a way to keep proving value", "Q19_1": "a conceptual model of how the pieces fit"}
MEASURES = {"top2": [1.0, 2.0]}


def zrank(v):
    r = rankdata(v)
    r = r - r.mean()
    return r / np.sqrt((r ** 2).sum())


def main():
    valid = set(lc.rd("06_visualization/inventory/valid.csv").combo_id)
    for r in RECEIVED:
        for v in VALUED:
            assert f"CM04:{r}__top2+{v}__top2" in valid, (r, v)
    gp, coh, qm = lc.gate_profile(), lc.cohorts(), lc.question_map()
    groups = lc.groups39(coh)
    dimv = np.array([coh.loc[g, "dimension_id"] for g in groups])
    blocks = [np.where(dimv == d)[0] for d in dict.fromkeys(dimv)]
    cohorts = [lc.ALL] + groups
    G = pd.DataFrame({"cohort": cohorts, "group": ["All 319"] + [lc.label(g, coh) for g in groups],
                      "dimension": ["All"] + list(dimv), "n": [319] + [int(coh.loc[g, "n_i"]) for g in groups]})
    for r in RECEIVED:
        G[f"{r}_agree"] = [lc.top_share(gp, r, g, [3, 4]) for g in cohorts]
    for v in VALUED:
        for m, o in MEASURES.items():
            G[f"{v}_{m}"] = [lc.top_share(gp, v, g, o) for g in cohorts]
    lc.write_csv(G.round(4), f"{OID}_groups.csv")
    g39 = G[G.cohort != lc.ALL].reset_index(drop=True)
    rng = np.random.default_rng(SEED)
    rows = []
    for m in MEASURES:
        for r in RECEIVED:
            for v in VALUED:
                x, y = zrank(g39[f"{r}_agree"].values), zrank(g39[f"{v}_{m}"].values)
                rho = float(x @ y)
                null = np.empty(PERMS)
                for t in range(PERMS):
                    idx = np.arange(len(groups))
                    for bl in blocks:
                        idx[bl] = bl[rng.permutation(len(bl))]
                    null[t] = float(x[idx] @ y)
                p = (1 + int((np.abs(null) >= abs(rho) - 1e-12).sum())) / (PERMS + 1)
                rows.append({"measure": m, "received": r, "received_text_VERBATIM": lc.item_text(r, qm), "valued": v, "valued_text_VERBATIM": lc.item_text(v, qm),
                             "spearman_rho": round(rho, 4), "p_restricted_perm": round(p, 5), "null_p2_5": round(float(np.quantile(null, 0.025)), 4),
                             "null_p97_5": round(float(np.quantile(null, 0.975)), 4), "groups": len(groups), "combo_id": f"CM04:{r}__top2+{v}__top2"})
    P = pd.DataFrame(rows)
    P["p_bh"] = 0.0
    for m in MEASURES:
        ix = P.measure == m
        P.loc[ix, "p_bh"] = lc.bh(P.loc[ix, "p_restricted_perm"].values).round(5)
    lc.write_csv(P, f"{OID}_pairs.csv")
    a319 = G[G.cohort == lc.ALL].iloc[0]

    def pr(m, r, v):
        x = P[(P.measure == m) & (P.received == r) & (P.valued == v)].iloc[0]
        return x.spearman_rho, f"rho {x.spearman_rho:+.3f} (p {x.p_restricted_perm:.4f}; BH {x.p_bh:.4f}; null 95% {x.null_p2_5:+.2f} to {x.null_p97_5:+.2f})"

    out = [["all_319", f"Q12_5 agree {a319.Q12_5_agree:.3f}; Q12_1 agree {a319.Q12_1_agree:.3f}; Q19_6 important {a319.Q19_6_top2:.3f}; "
                       f"Q19_1 important {a319.Q19_1_top2:.3f}", "shares, all 319 (each on its own axis)"],
           ["groups", len(groups), "usable groups of 11 non-overlapping dimensions; restricted permutation within dimension"]]
    for m in MEASURES:
        for r in RECEIVED:
            for v in VALUED:
                rho, txt = pr(m, r, v)
                out.append([f"{m}_{r}_vs_{v}", rho, txt])
    out += [["bh_below_05", int((P.p_bh < 0.05).sum()), "of 4 correlations"],
            ["p_below_05", int((P.p_restricted_perm < 0.05).sum()), "of 4 correlations, before correction"],
            ["ranges", f"Q12_5 {g39.Q12_5_agree.min():.2f}–{g39.Q12_5_agree.max():.2f}; Q12_1 {g39.Q12_1_agree.min():.2f}–{g39.Q12_1_agree.max():.2f}; "
                       f"Q19_6 {g39.Q19_6_top2.min():.2f}–{g39.Q19_6_top2.max():.2f}; "
                       f"Q19_1 {g39.Q19_1_top2.min():.2f}–{g39.Q19_1_top2.max():.2f}", "across the 39 groups"]]
    lc.write_summary(OID, out)

    # ---- visual: 2 × 2 scatter panels, each on its own scale
    lc.setup_plot()
    fig, axes = plt.subplots(2, 2, figsize=(13.5, 11))
    mk = {d: mm for d, mm in zip(dict.fromkeys(dimv), ["o", "s", "^", "D", "v", "P", "X", "<", ">", "h", "*"])}
    for i, r in enumerate(RECEIVED):
        for j, v in enumerate(VALUED):
            ax = axes[i, j]
            t = P[(P.measure == "top2") & (P.received == r) & (P.valued == v)].iloc[0]
            for d in mk:
                s = g39[g39.dimension == d]
                ax.scatter(s[f"{r}_agree"], s[f"{v}_top2"], marker=mk[d], s=34, facecolor="white", edgecolor=lc.C1 if r == "Q12_5" else lc.C2, lw=1.1, label=lc.DIM_TAG.get(d, d))
            ax.scatter([a319[f"{r}_agree"]], [a319[f"{v}_top2"]], marker="+", s=160, color=lc.INK, lw=2, label="All 319")
            for q in pd.concat([g39.nlargest(2, f"{v}_top2"), g39.nsmallest(2, f"{v}_top2"), g39.nlargest(1, f"{r}_agree"), g39.nsmallest(1, f"{r}_agree")]).drop_duplicates("cohort").itertuples():
                ax.annotate(lc.tagged(q.cohort, coh, 22), (getattr(q, f"{r}_agree"), getattr(q, f"{v}_top2")), fontsize=6.6, xytext=(4, 3), textcoords="offset points")
            ax.set_xlabel(f"{r} agree: '{RECEIVED[r]}' (share of the group)")
            ax.set_ylabel(f"{v} very or somewhat important:\n'{VALUED[v]}'")
            ax.set_title(f"{r} × {v} — Spearman {t.spearman_rho:+.2f}\n(restricted p {t.p_restricted_perm:.3f}; BH {t.p_bh:.3f})", loc="left", fontsize=9.4)
            ax.grid(color=lc.GRID, lw=0.5)
    axes[0, 1].legend(fontsize=6.8, frameon=True, framealpha=0.95, loc="lower right", ncol=2, title="marker = dimension", title_fontsize=6.8)
    fig.suptitle("Received beside valued, across the 39 published groups: what vendor material is like (Q12, Vision) and the help that turns a vision into a plan (Q19, Case)",
                 x=0.01, ha="left", fontsize=10.4)
    lc.footer(fig, f"{OID} · CM04 Spearman across groups; p from {PERMS:,} restricted permutations within dimension · each measure on its own axis, never subtracted (R01, R11) · "
                   "groups, not people (R07, ecological) · groups of different dimensions share respondents", y=-0.01)
    fig.tight_layout(rect=(0, 0.03, 1, 0.95))
    lc.save(fig, f"{OID}_scatter.svg")
    print(P.to_string())


if __name__ == "__main__":
    main()
