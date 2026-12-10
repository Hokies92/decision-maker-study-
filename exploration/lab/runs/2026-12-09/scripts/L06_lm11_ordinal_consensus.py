#!/usr/bin/env python3
"""L20261209-06 — LM11 ordinal consensus (Tastle & Wierman 2007): along the gates, on which answers do decision-makers agree
with one another — and does splitting them into the usual groups make them agree more?

Question: a vendor plans for 'the customer' — one persona, one average. That is only as good as the agreement among decision-makers.
For every ordinal answer the whole sample was asked (one-answer and grid items, base 319, from Baseline to Case), how close are the
319 to one shared answer? And the segmentation vantage (rotation): when decision-makers are split by level, function, company size,
revenue, headquarters, industry, contact frequency or B2B/B2C, is each group more of one mind than the whole — or does the split buy
no agreement beyond what sampling alone would give?
Method: LM11 (new method candidate, exploration/lab/method_candidates.csv) — Tastle & Wierman (2007) consensus for an ordinal
distribution, Cns = 1 + Σ p_i log2(1 − |X_i − μ| / d), X_i = category rank, μ = Σ p_i X_i, d = X_max − X_min. 1 = everyone in one
category; 0 = split evenly between the two extremes. Valid on a group's share distribution (no respondent-level data needed); needs an
ordered scale; non-substantive options (Don't know / Other) are dropped and the rest renormalised (01_instrument_reconstruction/
response_scales.csv, n_substantive). Consensus is compared only within one item (same scale), never across items as a difference
(R01): the gate view places items side by side.
Uncertainty, fixed before computing: all-319 consensus with a 95% parametric bootstrap interval (multinomial, 2,000 draws, seed 20261209).
Segmentation gain for an item and a dimension = n-weighted mean consensus of its usable groups (n >= 25) − all-319 consensus; its null
band = the same statistic when every group is redrawn from the all-319 distribution at its own n (1,000 draws, same seed): a gain
above the null band's 97.5th percentile means the split makes groups more of one mind than sampling alone would.
Data: 04_analytics_library/outputs/T01/gate_profile.csv (group shares); 06_visualization/inventory/data_register.csv (which fields
are ordinal, base 319). Groups, not people; no role level or stakeholder type on any respondent.
Writes outputs/L20261209-06_consensus_by_item.csv, outputs/L20261209-06_segmentation_gain.csv, outputs/L20261209-06_consensus.svg,
outputs/L20261209-06_summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-09/scripts/L06_lm11_ordinal_consensus.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261209-06"
SEED = 20261209
GATES = ["Baseline", "Access", "Agree", "Vision", "Case"]


def consensus(p):
    p = np.asarray(p, float)
    if p.sum() <= 0:
        return float("nan")
    p = p / p.sum()
    x = np.arange(1, len(p) + 1, dtype=float)
    mu = float((p * x).sum())
    d = x[-1] - x[0]
    with np.errstate(divide="ignore", invalid="ignore"):
        t = np.where(p > 0, p * np.log2(1 - np.abs(x - mu) / d), 0.0)
    return float(1 + t.sum())


def main():
    rng = np.random.default_rng(SEED)
    gp, coh, dims = lc.gate_profile(), lc.cohorts(), lc.dimensions()
    reg = lc.rd("06_visualization/inventory/data_register.csv")
    sc = lc.rd("01_instrument_reconstruction/response_scales.csv").set_index("scale_id")
    f = reg[(reg.level == "ordinal") & (reg.kind != "derived") & (reg.base_all == "319") & (reg.gate.isin(GATES)) & reg.answer_format.isin(["one", "grid"])]
    groups = {d: [c for c in coh.index if coh.loc[c, "dimension_id"] == d and lc.usable(c, coh)] for d in lc.exclusive_dims()}
    irows, grows = [], []
    for r in f.itertuples():
        k = int(sc.loc[r.scale_id, "n_substantive"])
        labels = json.loads(sc.loc[r.scale_id, "labels"])[:k]
        q = gp[(gp["item"] == r.field)].dropna(subset=["o"])
        q = q[q.o <= k]

        def dist(c):
            x = q[q.cohort == c].sort_values("o")
            return x.share_f.values

        pa = dist(lc.ALL)
        N = int(coh.loc[lc.ALL, "n_i"])
        ca = consensus(pa)
        pn = pa / pa.sum()
        boots = [consensus(rng.multinomial(N, pn)) for _ in range(2000)]
        lo, hi = np.percentile(boots, [2.5, 97.5])
        irows.append({"item": r.field, "gate": r.gate, "scale_id": r.scale_id, "categories": k, "item_text_VERBATIM": lc.item_text(r.field),
                      "categories_VERBATIM": " | ".join(labels), "shares_all": "; ".join(f"{v:.4f}" for v in pn), "consensus_all": round(ca, 4),
                      "boot_low": round(float(lo), 4), "boot_high": round(float(hi), 4), "modal_category": labels[int(np.argmax(pn))], "modal_share": round(float(pn.max()), 4)})
        for d, cs in groups.items():
            if len(cs) < 2:
                continue
            ns = np.array([int(coh.loc[c, "n_i"]) for c in cs])
            cg = np.array([consensus(dist(c)) for c in cs])
            gain = float((ns * cg).sum() / ns.sum() - ca)
            null = []
            for _ in range(1000):
                cb = np.array([consensus(rng.multinomial(n, pn)) for n in ns])
                null.append(float((ns * cb).sum() / ns.sum() - ca))
            nlo, nhi = np.percentile(null, [2.5, 97.5])
            grows.append({"item": r.field, "gate": r.gate, "dimension": dims.loc[d, "name"], "groups": len(cs), "n_total": int(ns.sum()),
                          "consensus_all": round(ca, 4), "consensus_groups_min": round(float(cg.min()), 4), "consensus_groups_max": round(float(cg.max()), 4),
                          "weighted_mean_within": round(float((ns * cg).sum() / ns.sum()), 4), "gain": round(gain, 4),
                          "null_low": round(float(nlo), 4), "null_high": round(float(nhi), 4), "gain_beyond_null": bool(gain > nhi),
                          "most_agreed_group": coh.loc[cs[int(np.argmax(cg))], "label"], "least_agreed_group": coh.loc[cs[int(np.argmin(cg))], "label"]})
    I = pd.DataFrame(irows)
    I["gate_order"] = I.gate.map({g: i for i, g in enumerate(GATES)})
    I = I.sort_values(["gate_order", "item"], key=lambda s: s if s.name == "gate_order" else s.str.replace(r"(\d+)", lambda m: m.group(1).zfill(3), regex=True)).drop(columns="gate_order")
    G = pd.DataFrame(grows)
    lc.write_csv(I, f"{OID}_consensus_by_item.csv")
    lc.write_csv(G, f"{OID}_segmentation_gain.csv")

    gm = I.groupby("gate", sort=False).consensus_all.agg(["min", "median", "max", "count"]).reindex(GATES)
    lowest = I.nsmallest(5, "consensus_all")
    highest = I.nlargest(5, "consensus_all")
    beyond = G[G.gain_beyond_null]
    by_dim = beyond.groupby("dimension").size().sort_values(ascending=False)
    lc.write_summary(OID, [
        ["items", len(I), "ordinal items asked of all 319 (one-answer and grid), Baseline to Case"],
        ["consensus_range", f"{I.consensus_all.min():.4f} to {I.consensus_all.max():.4f}", "Tastle–Wierman, all 319"],
        ["by_gate_median", "; ".join(f"{g} {r['median']:.3f} ({int(r['count'])} items)" for g, r in gm.iterrows()), "median consensus of the gate's items"],
        ["lowest_items", "; ".join(f"{r.item} {r.consensus_all:.3f}" for r in lowest.itertuples()), "least agreement among decision-makers"],
        ["highest_items", "; ".join(f"{r.item} {r.consensus_all:.3f}" for r in highest.itertuples()), "most agreement"],
        ["item_dimension_pairs", len(G), "every item × every non-overlapping dimension with >= 2 usable groups"],
        ["gain_beyond_null", len(beyond), f"of {len(G)}: splitting by the dimension makes groups more of one mind than sampling alone (one-sided, 97.5th percentile)"],
        ["expected_by_chance", f"{len(G) * 0.025:.1f}", "pairs expected beyond the null band by chance alone"],
        ["gain_beyond_null_by_dimension", "; ".join(f"{k} {v}" for k, v in by_dim.items()) or "none", ""],
        ["gain_beyond_null_pairs", "; ".join(f"{r.item} × {r.dimension} {r.gain:+.3f}" for r in beyond.itertuples()) or "none", ""],
        ["median_gain", f"{G.gain.median():+.4f}", "median gain over all pairs (consensus points)"],
    ])

    # ---- visual: left, consensus by item along the gates (dots + bootstrap bars); right, segmentation gain heat-table as glyphs
    lc.setup_plot()
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(15.5, 13), gridspec_kw={"width_ratios": [1, 1.25]}, sharey=True)
    y = np.arange(len(I))
    marks = {"Baseline": "D", "Access": "o", "Agree": "s", "Vision": "^", "Case": "v"}
    for i, r in enumerate(I.itertuples()):
        a1.plot([r.boot_low, r.boot_high], [i, i], color=lc.INK, lw=1.1)
        a1.plot(r.consensus_all, i, marks[r.gate], color=lc.C1, ms=6.5, mec=lc.INK)
        a1.text(1.005, i, f"{r.consensus_all:.2f}", va="center", fontsize=7)
    prev = None
    for i, r in enumerate(I.itertuples()):
        if r.gate != prev:
            a1.axhline(i - 0.5, color=lc.GRID, lw=0.8)
            a1.text(0.31, i - 0.15, r.gate.upper(), fontsize=8, fontweight="bold", va="top")
            prev = r.gate
    a1.set_yticks(y)
    a1.set_yticklabels([f"{r.item} {lc.short(r.item_text_VERBATIM, 40)}" for r in I.itertuples()], fontsize=7.2)
    a1.invert_yaxis()
    a1.set_xlim(0.3, 1.06)
    a1.set_xlabel("Consensus of all 319 (Tastle–Wierman; 1 = one shared answer) with 95% bootstrap interval")
    a1.grid(axis="x", color=lc.GRID, lw=0.5)
    dl = list(dict.fromkeys(G.dimension))
    for j, dname in enumerate(dl):
        x = G[G.dimension == dname].set_index("item")
        for i, it in enumerate(I["item"]):
            if it not in x.index:
                continue
            g = x.loc[it]
            size = 18 + 900 * max(g.gain, 0)
            if g.gain_beyond_null:
                a2.scatter(j, i, s=size, marker="o", color=lc.C2, edgecolor=lc.INK, lw=0.6, zorder=3)
            else:
                a2.scatter(j, i, s=10, marker=".", color=lc.MUTED, zorder=2)
    a2.set_xticks(range(len(dl)))
    a2.set_xticklabels([lc.short(d, 26) for d in dl], rotation=50, ha="right", fontsize=7.6)
    a2.set_xlim(-0.6, len(dl) - 0.4)
    a2.grid(axis="y", color="#f0f0f0", lw=0.4)
    a2.set_title("Does splitting by this line make groups more of one mind?\n● (filled, sized by gain) = beyond what sampling alone gives · · = not beyond", loc="left", fontsize=8.6)
    nb = len(beyond)
    fig.suptitle(f"Agreement among decision-makers, gate by gate: consensus {I.consensus_all.min():.2f}–{I.consensus_all.max():.2f}; splitting into the usual groups buys agreement "
                 f"beyond sampling in {nb} of {len(G)} item × line pairs (≈{len(G) * 0.025:.0f} expected by chance)", x=0.01, ha="left", fontsize=10.2)
    lc.footer(fig, f"{OID} · LM11 ordinal consensus (Tastle & Wierman 2007; method candidate) · non-substantive options dropped · bootstrap: multinomial, 2,000 draws (all) and "
              "1,000 draws per item × line (null: every group redrawn from the all-319 distribution at its own n), seed 20261209 · groups n >= 25 of non-overlapping "
              "dimensions · consensus is compared within one item only, never differenced across items (R01) · groups, not people", y=0.005)
    fig.tight_layout(rect=(0, 0.02, 1, 0.95))
    lc.save(fig, f"{OID}_consensus.svg")
    print(pd.read_csv(lc.OUT / f"{OID}_summary.csv")[["metric", "value"]].to_string())


if __name__ == "__main__":
    main()
