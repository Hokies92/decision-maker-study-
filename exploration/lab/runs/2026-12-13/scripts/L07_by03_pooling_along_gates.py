#!/usr/bin/env python3
"""L20261213-07 — BY03 Partial pooling across groups, gate by gate: if every published segment's share is shrunk toward the others by
as much as its sampling error warrants, how much of the spread between segments is left — at Baseline, Access, Agree, Vision and Case?
A test of PT02 ('from Agree to Case the experience is largely the same whoever the decision-maker is; groups differ mainly at Access,
and mainly by geography'), which met three contrasts on 2026-12-12 and which Scott may restate.

Method: BY03 (method_register.csv; Gelman et al. 2013 ch. 5; empirical-Bayes normal–normal model on the logit scale, between-group
variance τ² by the DerSimonian–Laird moment estimator (DerSimonian & Laird 1986), I² = share of the spread beyond sampling (Higgins &
Thompson 2002), Cochran's Q test of homogeneity). One cell = one item's binary share × one non-overlapping dimension's usable groups
(n >= 25, R05, R06). BH over all cells. 'Spread kept' = SD of the pooled (shrunk) group estimates / SD of the raw group shares.
Items and their binary share (stated before results; same choices as L20261213-06 plus the one-answer questions): Q1, Q7, Q11, Q15
selected; Q3, Q4, Q8 'Frequently'; Q12 agree (3–4); Q13 differentiator; Q19 very or somewhat important (top two); Q2 'Yes, significantly
more'; Q9, Q10, Q16 'Frequently'; Q14 vendor-centred agenda (1–2); Q17 'Always'/'Extremely' challenging or no capability (3–5); Q18 built
the case themselves (4–5). Engine combinations BY03:<item set> (valid.csv; listed in the data file and checked by run_all.py).
Counts reconstructed as round(share × base) with 0.5 added to each cell for the logit. Groups, not people (R07).
Writes outputs/L20261213-07_cells.csv, _by_gate.csv, _pooling.svg, _summary.csv.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.stats import chi2  # noqa: E402

OID = "L20261213-07"
SETS = [("Q1", [f"Q1_{i}" for i in range(1, 11)], None, "BASELINE", "BY03:Q1_1+Q1_2+Q1_3+Q1_4+Q1_5+Q1_6+Q1_7+Q1_8+Q1_9+Q1_10+Q1_11"),
        ("Q2", ["Q2"], [1.0], "BASELINE", "BY03:Q2"),
        ("Q3", [f"Q3_{i}" for i in range(1, 7)], [4.0], "ACCESS", "BY03:Q3_1__topbox+Q3_2__topbox+Q3_3__topbox+Q3_4__topbox+Q3_5__topbox+Q3_6__topbox"),
        ("Q4", [f"Q4_{i}" for i in range(1, 5)], [4.0], "ACCESS", "BY03:Q4_1__topbox+Q4_2__topbox+Q4_3__topbox+Q4_4__topbox"),
        ("Q7", [f"Q7_{i}" for i in range(1, 8)], None, "ACCESS", "BY03:Q7_1+Q7_2+Q7_3+Q7_4+Q7_5+Q7_6+Q7_7+Q7_8"),
        ("Q8", [f"Q8_{i}" for i in range(1, 8)], [4.0], "AGREE", "BY03:Q8_1__topbox+Q8_2__topbox+Q8_3__topbox+Q8_4__topbox+Q8_5__topbox+Q8_6__topbox+Q8_7__topbox"),
        ("Q9", ["Q9"], [4.0], "AGREE", "BY03:Q9"),
        ("Q10", ["Q10"], [4.0], "AGREE", "BY03:Q10"),
        ("Q11", [f"Q11_{i}" for i in range(1, 7)], None, "AGREE", "BY03:Q11_1+Q11_2+Q11_3+Q11_4+Q11_5+Q11_6+Q11_7"),
        ("Q12", [f"Q12_{i}" for i in range(1, 10)], [3.0, 4.0], "VISION", "BY03:Q12_1__top2+Q12_2__top2+Q12_3__top2+Q12_4__top2+Q12_5__top2+Q12_6__top2+Q12_7__top2+Q12_8__top2+Q12_9__top2"),
        ("Q13", [f"Q13_{i}" for i in range(1, 10)], [3.0], "VISION", "BY03:Q13_1__differentiator+Q13_2__differentiator+Q13_3__differentiator+Q13_4__differentiator+Q13_5__differentiator+Q13_6__differentiator+Q13_7__differentiator+Q13_8__differentiator+Q13_9__differentiator"),
        ("Q14", ["Q14"], [1.0, 2.0], "VISION", "BY03:Q14"),
        ("Q15", [f"Q15_{i}" for i in range(1, 7)], None, "VISION", "BY03:Q15_1+Q15_2+Q15_3+Q15_4+Q15_5+Q15_6+Q15_7+Q15_8"),
        ("Q16", ["Q16"], [4.0], "VISION", "BY03:Q16"),
        ("Q17", ["Q17"], [3.0, 4.0, 5.0], "VISION", "BY03:Q17"),
        ("Q18", ["Q18"], [4.0, 5.0], "CASE", "BY03:Q18"),
        ("Q19", [f"Q19_{i}" for i in (1, 2, 3, 5, 6)], [1.0, 2.0], "CASE", "BY03:Q19_1__top2+Q19_2__top2+Q19_3__top2+Q19_5__top2+Q19_6__top2")]
GATES = ["BASELINE", "ACCESS", "AGREE", "VISION", "CASE"]


def kn(gp, it, g, opts):
    q = gp[(gp["item"] == it) & (gp.cohort == g)]
    n = int(round(float(q.base.astype(float).iloc[0])))
    s = float(q.share_f.iloc[0]) if opts is None else float(q[q.o.isin(opts)].share_f.sum())
    return int(round(s * n)), n


def dl(k, n):
    """DerSimonian–Laird on logits with 0.5 continuity correction. Returns tau2, Q, df, p, I2, shrunk shares, raw shares."""
    k, n = np.asarray(k, float), np.asarray(n, float)
    y = np.log((k + 0.5) / (n - k + 0.5))
    v = 1 / (k + 0.5) + 1 / (n - k + 0.5)
    w = 1 / v
    mu = (w * y).sum() / w.sum()
    Q = float((w * (y - mu) ** 2).sum())
    df = len(y) - 1
    c = w.sum() - (w ** 2).sum() / w.sum()
    tau2 = max(0.0, (Q - df) / c)
    I2 = max(0.0, (Q - df) / Q) if Q > 0 else 0.0
    wr = 1 / (v + tau2)
    mur = (wr * y).sum() / wr.sum()
    B = v / (v + tau2) if tau2 > 0 else np.ones_like(v)
    post = B * mur + (1 - B) * y
    return tau2, Q, df, float(chi2.sf(Q, df)), I2, 1 / (1 + np.exp(-post)), k / n


def main():
    gp, coh, dims = lc.gate_profile(), lc.cohorts(), lc.dimensions()
    groups = lc.groups39(coh)
    bydim = {}
    for g in groups:
        bydim.setdefault(coh.loc[g, "dimension_id"], []).append(g)
    rows = []
    for q, items, opts, gate, combo in SETS:
        for it in items:
            for d, gs in bydim.items():
                kk, nn = zip(*[kn(gp, it, g, opts) for g in gs])
                tau2, Q, df, p, I2, shrunk, raw = dl(kk, nn)
                sd_raw = float(np.std(raw, ddof=1)) if len(gs) > 1 else 0.0
                sd_post = float(np.std(shrunk, ddof=1)) if len(gs) > 1 else 0.0
                rows.append({"question": q, "item": it, "gate": gate, "by03_combo": combo, "dimension": dims.loc[d, "name"], "groups": len(gs),
                             "tau2_logit": round(tau2, 5), "cochran_q": round(Q, 4), "df": df, "p": round(p, 6), "i2": round(I2, 4),
                             "raw_range": round(float(raw.max() - raw.min()), 4), "pooled_range": round(float(shrunk.max() - shrunk.min()), 4),
                             "spread_kept": round(sd_post / sd_raw, 4) if sd_raw > 0 else 0.0})
    C = pd.DataFrame(rows)
    C["p_bh"] = np.round(lc.bh(C.p.to_numpy()), 6)
    C["holds_after_bh"] = C.p_bh < 0.05
    lc.write_csv(C, f"{OID}_cells.csv")
    G = C.groupby("gate").agg(cells=("p", "size"), items=("item", "nunique"), p_below_05=("p", lambda x: int((x < 0.05).sum())),
                              holding_after_bh=("holds_after_bh", "sum"), median_i2=("i2", "median"), share_tau_zero=("tau2_logit", lambda x: float((x == 0).mean())),
                              median_spread_kept=("spread_kept", "median"), median_raw_range=("raw_range", "median"), median_pooled_range=("pooled_range", "median")).reindex(GATES).reset_index()
    for c in ("median_i2", "share_tau_zero", "median_spread_kept", "median_raw_range", "median_pooled_range"):
        G[c] = G[c].round(4)
    G["expected_p_below_05"] = (G.cells * 0.05).round(1)
    lc.write_csv(G, f"{OID}_by_gate.csv")
    Dm = C.groupby("dimension").agg(cells=("p", "size"), hold=("holds_after_bh", "sum"), kept=("spread_kept", "median")).sort_values("hold", ascending=False)
    hold = C[C.holds_after_bh]
    lc.write_summary(OID, [
        ["cells", len(C), f"{C['item'].nunique()} items × 11 non-overlapping dimensions (usable groups only)"],
        ["share_tau_zero", round(float((C.tau2_logit == 0).mean()), 4), "cells where pooling shrinks every group to the common value (no spread beyond sampling)"],
        ["median_spread_kept", round(float(C.spread_kept.median()), 4), "median SD of pooled estimates / SD of raw shares"],
        ["p_below_05", f"{int((C.p < 0.05).sum())} of {len(C)}", f"Cochran's Q p < 0.05; about {len(C) * 0.05:.0f} expected by chance"],
        ["holding_after_bh", len(hold), "; ".join(f"{r.item} by {r.dimension} (I² {r.i2:.2f}; BH p {r.p_bh:.4f})" for r in hold.itertuples()) or "none"],
        ["by_gate", "; ".join(f"{r.gate.title()} {r.cells} cells: Q p<.05 {r.p_below_05} (exp {r.expected_p_below_05}); BH {int(r.holding_after_bh)}; τ²=0 {r.share_tau_zero:.2f}; "
                              f"spread kept {r.median_spread_kept:.2f}" for r in G.itertuples()), ""],
        ["by_dimension_holding", "; ".join(f"{d} {int(r.hold)} of {int(r.cells)}" for d, r in Dm.iterrows()), "cells holding after BH, by dimension"],
        ["largest_i2", "; ".join(f"{r.item} by {r.dimension} I² {r.i2:.2f} (raw range {r.raw_range:.3f} → pooled {r.pooled_range:.3f})" for r in C.nlargest(5, "i2").itertuples()), ""],
    ])

    lc.setup_plot()
    fig, axes = plt.subplots(1, 2, figsize=(14, 6.2), gridspec_kw={"width_ratios": [3, 2]})
    ax = axes[0]
    rng = np.random.default_rng(3)
    for k, gt in enumerate(GATES):
        m = C[C.gate == gt]
        ax.scatter(np.full(len(m), k) + rng.uniform(-0.25, 0.25, len(m)), m.spread_kept, s=12, facecolor=np.where(m.holds_after_bh, lc.C2, "white"),
                   edgecolor=lc.INK, lw=0.5, zorder=3)
        md = float(m.spread_kept.median())
        ax.plot([k - 0.35, k + 0.35], [md, md], color=lc.C1, lw=2.5, zorder=4)
        ax.text(k + 0.37, md, f"{md:.2f}", va="center", fontsize=8, color=lc.C1)
    ax.set_xticks(range(len(GATES)))
    ax.set_xticklabels([g.title() for g in GATES])
    ax.set_ylabel("spread kept after pooling (SD pooled / SD raw)")
    ax.set_ylim(-0.03, 1.03)
    ax.grid(axis="y", color=lc.GRID, lw=0.5)
    ax.set_title("Each dot = one item × one dimension; filled = differs after BH; line = median", loc="left", fontsize=9)
    ax2 = axes[1]
    y = np.arange(len(G))[::-1]
    ax2.barh(y + 0.18, G.p_below_05, height=0.34, color=lc.C2, edgecolor=lc.INK, label="Cochran's Q p < 0.05")
    ax2.barh(y - 0.18, G.expected_p_below_05, height=0.34, color="white", edgecolor=lc.INK, hatch="//", label="expected by chance (5%)")
    for yi, r in zip(y, G.itertuples()):
        ax2.text(r.p_below_05 + 0.3, yi + 0.18, f"{r.p_below_05} of {r.cells} · BH {int(r.holding_after_bh)}", va="center", fontsize=8)
    ax2.set_yticks(y)
    ax2.set_yticklabels([g.title() for g in G.gate])
    ax2.set_xlabel("cells")
    ax2.legend(fontsize=8, frameon=False, loc="lower right")
    ax2.set_title("Cells whose groups differ beyond sampling", loc="left", fontsize=9)
    s = {r.metric: r.value for r in pd.read_csv(lc.OUT / f"{OID}_summary.csv", dtype=str, keep_default_na=False).itertuples()}
    fig.suptitle(f"Shrink every segment toward the others by its sampling error: median spread kept {s['median_spread_kept']}; in {float(s['share_tau_zero']) * 100:.0f}% of "
                 f"{s['cells']} cells nothing is left; {s['holding_after_bh']} cells differ after BH", x=0.01, ha="left", fontsize=10.5)
    lc.footer(fig, f"{OID} · BY03 partial pooling, empirical Bayes on logits (DerSimonian & Laird 1986; I², Higgins & Thompson 2002) · non-overlapping groups n >= 25 "
              f"(R05, R06) · groups, not people (R07) · data: outputs/{OID}_cells.csv, _by_gate.csv")
    lc.save(fig, f"{OID}_pooling.svg")


if __name__ == "__main__":
    main()
