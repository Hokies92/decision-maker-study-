#!/usr/bin/env python3
"""L20261220-07 — CM04 correlation of two measures across groups: what salespeople arrive with (Q8, Agree) beside what the vendor's
material is like (Q12, Vision) — the person and the paper, received at two gates, translated from the meeting to the material.

Question. The vendor builds two channels — the salesperson and the content — and assumes they carry the same message (lexicon L11 account
research; call prep; Q12 stem: collateral, case studies, data sheets, ROI calculators). From the decision-maker's side, across the 39
published groups: where salespeople more often arrive knowing the decision-maker's specific business, is the material more often written
for people like them, and more often relevant? Where salespeople more often arrive knowing their own company and products, is the material
more often style over substance, or useless?

Engine combinations (valid.csv, checked), fixed before results:
    CM04:Q8_3__topbox+Q12_6__top2  'Knowledgeable about my specific business' × 'The content feels like it's written for people like me.'
    CM04:Q8_3__topbox+Q12_5__top2  'Knowledgeable about my specific business' × 'The materials provided are relevant and useful to me.'
    CM04:Q8_1__topbox+Q12_4__top2  'Knowledgeable about their company and products' × 'The material is more focused on style than substance.'
    CM04:Q8_1__topbox+Q12_1__top2  'Knowledgeable about their company and products' × 'Much of the material is useless.'
Measures: Q8 'Frequently' (option 4, the engine's __topbox); Q12 'Agree' or 'Strongly agree' (options 3–4, the engine's __top2). No
direction predicted; two-sided p. Units: the 39 published groups (n >= 25, 11 non-overlapping dimensions). Spearman rank correlation;
p from 9,999 restricted permutations within dimension (Anderson & ter Braak 2003), procedure of L20261219-06 unchanged. BH across the four.
Rules: R07 groups, not people (ecological); R01/R11 each measure on its own axis, ranked across groups, never subtracted.
Writes outputs/L20261220-07_groups.csv, _pairs.csv, _scatter.svg, _summary.csv. No respondent is given a role level or stakeholder type.
Usage: python3 -I exploration/lab/runs/2026-12-20/scripts/L07_cm04_arrival_and_material.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.stats import rankdata  # noqa: E402

OID = "L20261220-07"
PERMS = 9999
SEED = 20261220
PAIRS = [("Q8_3", "Q12_6", "knows my specific business", "written for people like me"),
         ("Q8_3", "Q12_5", "knows my specific business", "relevant and useful"),
         ("Q8_1", "Q12_4", "knows their company and products", "style over substance"),
         ("Q8_1", "Q12_1", "knows their company and products", "much of it is useless")]


def zrank(v):
    r = rankdata(v)
    r = r - r.mean()
    return r / np.sqrt((r ** 2).sum())


def main():
    valid = set(lc.rd("06_visualization/inventory/valid.csv").combo_id)
    for a, b, _, _ in PAIRS:
        assert f"CM04:{a}__topbox+{b}__top2" in valid, (a, b)
    gp, coh, qm = lc.gate_profile(), lc.cohorts(), lc.question_map()
    groups = lc.groups39(coh)
    dimv = np.array([coh.loc[g, "dimension_id"] for g in groups])
    blocks = [np.where(dimv == d)[0] for d in dict.fromkeys(dimv)]
    cohorts = [lc.ALL] + groups
    G = pd.DataFrame({"cohort": cohorts, "group": ["All 319"] + [lc.label(g, coh) for g in groups], "dimension": ["All"] + list(dimv),
                      "n": [319] + [int(coh.loc[g, "n_i"]) for g in groups]})
    for it in sorted({a for a, _, _, _ in PAIRS}):
        G[f"{it}_frequently"] = [lc.top_share(gp, it, g, [4]) for g in cohorts]
    for it in sorted({b for _, b, _, _ in PAIRS}):
        G[f"{it}_agree"] = [lc.top_share(gp, it, g, [3, 4]) for g in cohorts]
    lc.write_csv(G.round(4), f"{OID}_groups.csv")
    g39 = G[G.cohort != lc.ALL].reset_index(drop=True)
    rng = np.random.default_rng(SEED)
    rows = []
    for a, b, la, lb in PAIRS:
        x, y = zrank(g39[f"{a}_frequently"].values), zrank(g39[f"{b}_agree"].values)
        rho = float(x @ y)
        null = np.empty(PERMS)
        for t in range(PERMS):
            idx = np.arange(len(groups))
            for bl in blocks:
                idx[bl] = bl[rng.permutation(len(bl))]
            null[t] = float(x[idx] @ y)
        p = (1 + int((np.abs(null) >= abs(rho) - 1e-12).sum())) / (PERMS + 1)
        rows.append({"arrival": a, "arrival_text_VERBATIM": lc.item_text(a, qm), "material": b, "material_text_VERBATIM": lc.item_text(b, qm),
                     "spearman_rho": round(rho, 4), "p_restricted_perm": round(p, 5), "null_p2_5": round(float(np.quantile(null, 0.025)), 4),
                     "null_p97_5": round(float(np.quantile(null, 0.975)), 4), "groups": len(groups), "combo_id": f"CM04:{a}__topbox+{b}__top2"})
    P = pd.DataFrame(rows)
    P["p_bh"] = lc.bh(P.p_restricted_perm.values).round(5)
    lc.write_csv(P, f"{OID}_pairs.csv")
    a319 = G[G.cohort == lc.ALL].iloc[0]
    out = [["all_319", f"Q8_3 frequently {a319.Q8_3_frequently:.3f}; Q8_1 frequently {a319.Q8_1_frequently:.3f}; Q12_6 agree {a319.Q12_6_agree:.3f}; Q12_5 agree "
                       f"{a319.Q12_5_agree:.3f}; Q12_4 agree {a319.Q12_4_agree:.3f}; Q12_1 agree {a319.Q12_1_agree:.3f}", "shares, all 319 (each on its own axis)"],
           ["groups", len(groups), "usable groups of 11 non-overlapping dimensions; restricted permutation within dimension"]]
    for r in P.itertuples():
        out.append([f"{r.arrival}_vs_{r.material}", r.spearman_rho, f"rho {r.spearman_rho:+.3f} (p {r.p_restricted_perm:.4f}; BH {r.p_bh:.4f}; null 95% {r.null_p2_5:+.2f} to {r.null_p97_5:+.2f})"])
    out += [["bh_below_05", int((P.p_bh < 0.05).sum()), "of 4 correlations"],
            ["p_below_05", int((P.p_restricted_perm < 0.05).sum()), "of 4 correlations, before correction"],
            ["ranges", "; ".join(f"{c.split('_')[0]}_{c.split('_')[1]} {g39[c].min():.2f}–{g39[c].max():.2f}" for c in G.columns if c.endswith(("_frequently", "_agree"))), "across the 39 groups"]]
    lc.write_summary(OID, out)

    # ---- visual: 2 × 2 scatter panels, each on its own scale; marker = dimension; All 319 as a cross
    lc.setup_plot()
    fig, axes = plt.subplots(2, 2, figsize=(13.5, 11))
    mk = {d: mm for d, mm in zip(dict.fromkeys(dimv), ["o", "s", "^", "D", "v", "P", "X", "<", ">", "h", "*"])}
    for ax, (a, b, la, lb) in zip(axes.flat, PAIRS):
        t = P[(P.arrival == a) & (P.material == b)].iloc[0]
        for d in mk:
            s = g39[g39.dimension == d]
            ax.scatter(s[f"{a}_frequently"], s[f"{b}_agree"], marker=mk[d], s=34, facecolor="white", edgecolor=lc.C1 if a == "Q8_3" else lc.C2, lw=1.1, label=lc.DIM_TAG.get(d, d))
        ax.scatter([a319[f"{a}_frequently"]], [a319[f"{b}_agree"]], marker="+", s=160, color=lc.INK, lw=2, label="All 319")
        for q in pd.concat([g39.nlargest(2, f"{b}_agree"), g39.nsmallest(2, f"{b}_agree"), g39.nlargest(1, f"{a}_frequently"), g39.nsmallest(1, f"{a}_frequently")]).drop_duplicates("cohort").itertuples():
            ax.annotate(lc.tagged(q.cohort, coh, 22), (getattr(q, f"{a}_frequently"), getattr(q, f"{b}_agree")), fontsize=6.6, xytext=(4, 3), textcoords="offset points")
        ax.set_xlabel(f"{a} frequently: salesperson '{la}' (share of the group)")
        ax.set_ylabel(f"{b} agree: material '{lb}'")
        ax.set_title(f"{a} × {b} — Spearman {t.spearman_rho:+.2f}\n(restricted p {t.p_restricted_perm:.3f}; BH {t.p_bh:.3f})", loc="left", fontsize=9.4)
        ax.grid(color=lc.GRID, lw=0.5)
    axes[0, 1].legend(fontsize=6.8, frameon=True, framealpha=0.95, loc="lower right", ncol=2, title="marker = dimension", title_fontsize=6.8)
    fig.suptitle("The person and the paper, across the 39 published groups: what salespeople arrive with (Q8, Agree) and what vendor material is like (Q12, Vision)",
                 x=0.01, ha="left", fontsize=10.4)
    lc.footer(fig, f"{OID} · CM04 Spearman across groups; p from {PERMS:,} restricted permutations within dimension · each measure on its own axis, never subtracted (R01, R11) · "
                   "groups, not people (R07, ecological) · groups of different dimensions share respondents · marker by dimension, not colour alone", y=-0.01)
    fig.tight_layout(rect=(0, 0.03, 1, 0.95))
    lc.save(fig, f"{OID}_scatter.svg")
    print(P.to_string())


if __name__ == "__main__":
    main()
