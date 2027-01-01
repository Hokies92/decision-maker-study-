#!/usr/bin/env python3
"""L20261231-05 — IN02 divergence of groups from all respondents, read as an entropy decomposition (with IN01 entropy): where decision-makers
agree least (L20261230-04), is the spread inside every kind of decision-maker, or a mix of kinds that each agree among themselves?

Lead named on 2026-12-30 ('Where to look next'): "the least agreement sits on screening (Q5). Whether the flat spread on Q5 is a spread inside
every group or a mix of groups that each agree is a within/between decomposition (CY01 lens on A) for a later run."
Why this vantage: a vendor that meets a spread of answers reaches for a segment ('enterprise customers screen more'). If the spread sits inside
every segment, no segment key turns it into a typical customer — the variety is the customer's, and the salesperson's repertoire must match it
(the requisite-variety lens, CY01, Ashby 1956; read as interpretation only).
Design (stated before results): the six items with the least agreement in L20261230-04 (Q5, Q3_4, Q3_6, Q18, Q13_4, Q13_5), substantive options
only; every exclusive, tabulated dimension (11), groups n >= 25 only (the pooled distribution is the mix of those groups). Counts reconstructed
as round(share × base). Shannon entropy (bits) of the pooled answer = within-group entropy (weighted by n) + between-group information
I = sum_g w_g KL(group || pooled) (Shannon 1948; Kullback & Leibler 1951; Theil 1967). Between share = I / H. Null: each group's counts drawn
from the pooled distribution with its own n (9,999 draws); one-sided p; BH across the 66 item × dimension cells. Companion: van der Eijk's A
of the pooled answer against the n-weighted mean A inside the groups (LM39, carried in lab_common).
Predictions (fixed before results, today): P1 for Q5 the between share is below 5% in every dimension (the spread lives inside groups);
P2 the between share is below 5% in at least 90% of the 66 cells.
Rules: one item at a time (R01); groups inside a dimension do not overlap (R06); groups below n = 25 left out of each decomposition (R05);
groups, not people (R07). No respondent is given a role level or stakeholder type. The study date is not used.
Writes outputs/L20261231-05_cells.csv, _items.csv, _decomposition.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-31/scripts/L05_in02_spread_inside_or_between.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261231-05"
ITEMS = ["Q5", "Q3_4", "Q3_6", "Q18", "Q13_4", "Q13_5"]
DRAWS = 9999


def H(c):
    c = np.asarray(c, float)
    return lc.entropy_bits(c) if c.sum() > 0 else 0.0


def decompose(T):
    """T: groups × options counts. Returns (H_total, H_within, I)."""
    n = T.sum(1)
    w = n / n.sum()
    pooled = T.sum(0)
    Ht = H(pooled)
    Hw = float(sum(wi * H(r) for wi, r in zip(w, T)))
    return Ht, Hw, Ht - Hw


def main():
    gp = lc.gate_profile()
    coh = lc.cohorts()
    dims = lc.dimensions()
    qm = lc.question_map()
    rng = np.random.default_rng(20261231)
    rows = []
    for it in ITEMS:
        for d in lc.exclusive_dims():
            groups = [c for c in coh.index if coh.loc[c, "dimension_id"] == d and lc.usable(c, coh)]
            if len(groups) < 2:
                continue
            T = []
            for g in groups:
                s, _ = lc.substantive(gp, it, g)
                n = lc.base_n(gp, it, g)
                T.append(np.round(np.asarray(s) * n).astype(int))
            T = np.array(T)
            Ht, Hw, I = decompose(T)
            pooled = T.sum(0) / T.sum()
            ns = T.sum(1)
            null = np.empty(DRAWS)
            for k in range(DRAWS):
                Tn = np.array([rng.multinomial(ni, pooled) for ni in ns])
                null[k] = decompose(Tn)[2]
            p = float((1 + (null >= I - 1e-12).sum()) / (DRAWS + 1))
            A_pool = lc.vdeijk_A(T.sum(0))[0]
            A_in = float(sum(ni * lc.vdeijk_A(r)[0] for ni, r in zip(ns, T)) / ns.sum())
            rows.append({"item": it, "label": lc.short(lc.fragment(it, qm), 60), "dimension": d, "dimension_name": dims.loc[d, "name"], "groups": len(groups), "n": int(ns.sum()),
                         "H_total_bits": round(Ht, 4), "H_within_bits": round(Hw, 4), "I_between_bits": round(I, 5), "between_share": round(I / Ht, 5),
                         "null_mean_share": round(float(null.mean()) / Ht, 5), "null_q95_share": round(float(np.quantile(null, 0.95)) / Ht, 5), "p_null": round(p, 6),
                         "A_pooled": round(A_pool, 4), "A_within_mean": round(A_in, 4), "combo_id": f"IN01:{it}; IN02:{it}"})
    C = pd.DataFrame(rows)
    C["p_bh"] = np.round(lc.bh(C.p_null.values), 6)
    C["excess_share"] = np.round(C.between_share - C.null_mean_share, 5)
    lc.write_csv(C, f"{OID}_cells.csv")
    It = C.groupby("item", sort=False).agg(H_total=("H_total_bits", "first"), max_between=("between_share", "max"), median_between=("between_share", "median"),
                                            median_excess=("excess_share", "median"), beyond_bh=("p_bh", lambda s: int((s < 0.05).sum())),
                                            A_pooled_all=("A_pooled", "median"), A_within_median=("A_within_mean", "median")).reset_index()
    lc.write_csv(It.round(5), f"{OID}_items.csv")
    q5 = C[C["item"] == "Q5"]
    p1 = "held" if (q5.between_share < 0.05).all() else "not held"
    share_small = float((C.between_share < 0.05).mean())
    p2 = "held" if share_small >= 0.9 else "not held"
    bb = C[C.p_bh < 0.05].sort_values("p_bh")
    lc.write_summary(OID, [
        ["cells", len(C), "6 items × 11 exclusive dimensions (groups n >= 25)"],
        ["between_share", f"median {C.between_share.median():.4f}; max {C.between_share.max():.4f}", "share of the answer's entropy that lies between the groups of a dimension (I / H)"],
        ["excess_over_null", f"median {C.excess_share.median():+.4f}", "between share minus what sampling alone gives with the same group sizes"],
        ["p1_q5_inside", p1, f"P1 (fixed today): Q5 between share below 0.05 in every dimension — max {q5.between_share.max():.4f} ({q5.sort_values('between_share').iloc[-1].dimension_name})"],
        ["p2_mostly_inside", p2, f"P2 (fixed today): between share < 0.05 in >= 90% of cells — {share_small:.3f}"],
        ["beyond_bh", f"{len(bb)} of {len(C)}", "; ".join(f"{r.item} × {r.dimension_name}: share {r.between_share:.3f} (null mean {r.null_mean_share:.3f}, BH {r.p_bh:.4f})" for r in bb.itertuples()) or "none"],
        ["agreement_inside", "; ".join(f"{r.item}: pooled A {r.A_pooled_all:+.3f}, median within-group A {r.A_within_median:+.3f}" for r in It.itertuples()), "LM39 companion: agreement of the pooled answer (median over the 11 decompositions) and inside groups (n-weighted mean, median over the 11)"],
        ["by_item", "; ".join(f"{r.item}: max share {r.max_between:.3f}, beyond BH {r.beyond_bh}" for r in It.itertuples()), "per item"],
    ])

    # ---- visual: item × dimension grid of between shares; numbers in every cell; bold frame where beyond BH
    lc.setup_plot()
    dl = list(dict.fromkeys(C.dimension))
    fig, ax = plt.subplots(figsize=(11.5, 4.6))
    vmax = max(0.06, C.between_share.max())
    for i, it in enumerate(ITEMS):
        for j, d in enumerate(dl):
            r = C[(C["item"] == it) & (C.dimension == d)]
            if not len(r):
                continue
            r = r.iloc[0]
            shade = 1 - min(r.between_share / vmax, 1) * 0.75
            ax.add_patch(plt.Rectangle((j - 0.5, i - 0.5), 1, 1, color=(shade, shade, shade), ec="white"))
            ax.text(j, i, f"{r.between_share * 100:.1f}%", ha="center", va="center", fontsize=8, color=lc.INK if shade > 0.55 else "white",
                    fontweight="bold" if r.p_bh < 0.05 else "normal")
            if r.p_bh < 0.05:
                ax.add_patch(plt.Rectangle((j - 0.46, i - 0.46), 0.92, 0.92, fill=False, ec=lc.C2, lw=2))
    ax.set_xlim(-0.5, len(dl) - 0.5)
    ax.set_ylim(len(ITEMS) - 0.5, -0.5)
    ax.set_xticks(range(len(dl)))
    ax.set_xticklabels([lc.dimensions().loc[d, "name"].replace(" — ", "\n") for d in dl], fontsize=7.4, rotation=30, ha="right")
    ax.set_yticks(range(len(ITEMS)))
    short_lab = {"Q5": "share of requests staff screen out"}
    ax.set_yticklabels([f"{it} · {short_lab.get(it) or lc.short(lc.fragment(it, qm), 38)}" for it in ITEMS], fontsize=8)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.tick_params(length=0)
    ax.set_title(f"Where decision-makers agree least, the spread is inside the segments: at most {C.between_share.max() * 100:.1f}% of an answer's "
                 f"entropy lies between groups ({len(bb)} of {len(C)} cells beyond BH, framed)", loc="left", fontsize=10.2)
    lc.footer(fig, f"{OID} · IN01/IN02 entropy decomposition H = within + between (I = Σ w·KL(group‖pooled)); multinomial null with the same group sizes, 9,999 draws, BH "
              "across 66 · substantive options only; groups n >= 25 (R05) · darker = larger between share · groups, not people (R07) · readings INFERRED", y=-0.3)
    lc.save(fig, f"{OID}_decomposition.svg")


if __name__ == "__main__":
    main()
