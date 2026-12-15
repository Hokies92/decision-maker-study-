#!/usr/bin/env python3
"""L20261214-02 — CM04 correlation of two measures across groups: PT35 rotated from 'sets apart' to 'makes a meeting valuable'.

PT35 (emerging, for Scott's eye) rests on two CM04 outputs that both read Q8 × Q13 (what sets a meeting apart). Lead named on
2026-12-13: the same tilt on Q11 (what makes a meeting valuable). Two engine combinations exist and are run, nothing else:
    CM04:Q11_3+Q8_5__topbox  'The sales person clearly shows they understand my business issues…' × 'Understands my issues and where they can help'
    CM04:Q11_5+Q8_4__topbox  'It's clear that the sales person understands my role and my problems.' × 'Can relate to my role and responsibilities…'
Prediction stated before results (INFERRED): negative — where salespeople more often arrive with it (Q8 'Frequently'), fewer
decision-makers name it as what makes a meeting valuable (Q11, selected). One-sided p reported beside the two-sided p.
Units: the 39 published groups (n >= 25, 11 non-overlapping dimensions). p from a restricted permutation (groups relabelled within
their own dimension; 9,999 seeded draws; Anderson & ter Braak 2003), as on 2026-12-12 and -13, so the three outputs are comparable.
Rules: R07 groups, not people (ecological: says nothing about whether the same person both meets and values it); R01/R11 Q8 and Q11
each on its own axis — ranked across groups, never subtracted.
Writes outputs/L20261214-02_pairs.csv, _groups.csv, _scatter.svg, _summary.csv.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.stats import rankdata  # noqa: E402

OID = "L20261214-02"
PERMS = 9999
PAIRS = [("Q11_3", "Q8_5"), ("Q11_5", "Q8_4")]


def zrank(v):
    r = rankdata(v)
    r = r - r.mean()
    return r / np.sqrt((r ** 2).sum())


def main():
    gp, coh, qm = lc.gate_profile(), lc.cohorts(), lc.question_map()
    groups = lc.groups39(coh)
    dimv = np.array([coh.loc[g, "dimension_id"] for g in groups])
    blocks = [np.where(dimv == d)[0] for d in dict.fromkeys(dimv)]

    def val(item, g, opt=None):
        q = gp[(gp["item"] == item) & (gp.cohort == g)]
        if opt is not None:
            q = q[q.o == opt]
        return float(q.share_f.iloc[0])

    G = pd.DataFrame({"cohort": groups, "group": [lc.label(g, coh) for g in groups], "dimension": dimv, "n": [int(coh.loc[g, "n_i"]) for g in groups]})
    for a, b in PAIRS:
        G[f"{a}_selected"] = [val(a, g) for g in groups]
        G[f"{b}_frequently"] = [val(b, g, 4.0) for g in groups]
    lc.write_csv(G.round(4), f"{OID}_groups.csv")

    rng = np.random.default_rng(20261214)
    rows = []
    for a, b in PAIRS:
        y, x = zrank(G[f"{a}_selected"].values), zrank(G[f"{b}_frequently"].values)
        rho = float(x @ y)
        null = np.empty(PERMS)
        for t in range(PERMS):
            idx = np.arange(len(groups))
            for bl in blocks:
                idx[bl] = bl[rng.permutation(len(bl))]
            null[t] = x @ y[idx]
        rows.append({"combo_id": f"CM04:{a}+{b}__topbox", "valued_item": a, "valued_label_VERBATIM": lc.item_text(a, qm), "received_item": b,
                     "received_label_VERBATIM": lc.item_text(b, qm), "spearman": round(rho, 4),
                     "p_two": round(float(((np.abs(null) >= abs(rho) - 1e-12).sum() + 1) / (PERMS + 1)), 4),
                     "p_negative": round(float(((null <= rho + 1e-12).sum() + 1) / (PERMS + 1)), 4),
                     "null_lo": round(float(np.quantile(null, 0.025)), 4), "null_hi": round(float(np.quantile(null, 0.975)), 4), "groups": len(groups),
                     "prediction_INFERRED": "negative"})
    P = pd.DataFrame(rows)
    P["p_bh_two"] = lc.bh(P.p_two.values).round(4)
    lc.write_csv(P, f"{OID}_pairs.csv")
    r1, r2 = P.iloc[0], P.iloc[1]
    lc.write_summary(OID, [
        ["pairs", len(P), "the two CM04 combinations the engine holds for Q11 × Q8"],
        ["groups", len(groups), "n >= 25, 11 non-overlapping dimensions"],
        ["issues", f"{r1.spearman:+.3f}", f"Q11_3 × Q8_5: one-sided p (negative) {r1.p_negative:.4f}; two-sided {r1.p_two:.4f}; BH {r1.p_bh_two:.4f}; null 95% {r1.null_lo:+.3f} to {r1.null_hi:+.3f}"],
        ["role", f"{r2.spearman:+.3f}", f"Q11_5 × Q8_4: one-sided p (negative) {r2.p_negative:.4f}; two-sided {r2.p_two:.4f}; BH {r2.p_bh_two:.4f}; null 95% {r2.null_lo:+.3f} to {r2.null_hi:+.3f}"],
        ["both_negative", bool((P.spearman < 0).all()), ""],
        ["one_sided_below_05", int((P.p_negative < 0.05).sum()), "of 2"],
        ["range_valued_issues", f"{G['Q11_3_selected'].min():.3f} to {G['Q11_3_selected'].max():.3f}", "Q11_3 selected, across groups"],
        ["range_received_issues", f"{G['Q8_5_frequently'].min():.3f} to {G['Q8_5_frequently'].max():.3f}", "Q8_5 'Frequently', across groups"],
        ["range_valued_role", f"{G['Q11_5_selected'].min():.3f} to {G['Q11_5_selected'].max():.3f}", "Q11_5 selected"],
        ["range_received_role", f"{G['Q8_4_frequently'].min():.3f} to {G['Q8_4_frequently'].max():.3f}", "Q8_4 'Frequently'"],
    ])

    lc.setup_plot()
    fig, axes = plt.subplots(1, 2, figsize=(12, 5.2))
    dims = list(dict.fromkeys(dimv))
    marks = ["o", "s", "^", "D", "v", "P", "X", "<", ">", "h", "*"]
    for ax, (a, b), r in zip(axes, PAIRS, P.itertuples()):
        for k, d in enumerate(dims):
            q = G[G.dimension == d]
            ax.scatter(q[f"{b}_frequently"], q[f"{a}_selected"], marker=marks[k % len(marks)], s=34, facecolor="white" if k % 2 else lc.C1,
                       edgecolor=lc.C1 if k % 2 == 0 else lc.C2, lw=1.1, label=lc.dimensions().loc[d, "name"])
        ax.set_xlabel(f"{b} 'Frequently' — {lc.short(lc.item_text(b, qm), 46)}  (received)", fontsize=8.5)
        ax.set_ylabel(f"{a} selected — {lc.short(lc.item_text(a, qm), 46)}  (valued)", fontsize=8.5)
        ax.set_title(f"Spearman {r.spearman:+.3f} · one-sided p (negative) {r.p_negative:.3f} · 39 groups", loc="left", fontsize=9.5)
        ax.grid(color=lc.GRID, lw=0.5)
    axes[1].legend(fontsize=6.5, frameon=False, loc="center left", bbox_to_anchor=(1.0, 0.5), title="line of demarcation", title_fontsize=7)
    fig.suptitle("PT35 rotated to 'valuable': where salespeople more often arrive with it, do fewer decision-makers name it as what makes a meeting valuable?",
                 x=0.01, ha="left", fontsize=10.5)
    lc.footer(fig, f"{OID} · CM04 rank correlation across the 39 published groups (ecological, R07: groups, not people) · restricted permutation within dimension, "
              "9,999 draws · Q8 and Q11 on separate axes, never subtracted (R01) · prediction 'negative' stated before results", y=0.0)
    lc.save(fig, f"{OID}_scatter.svg")
    print(P.to_string())


if __name__ == "__main__":
    main()
