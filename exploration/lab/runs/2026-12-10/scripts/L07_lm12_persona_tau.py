#!/usr/bin/env python3
"""L20261210-07 — LM12 (new method candidate) Goodman–Kruskal tau: if a vendor knows which segment a decision-maker belongs to
(level, function, company size, revenue, region, country, industry, contact frequency, who the company sells to), how much
better can it predict what that decision-maker will answer — question by question, gate by gate?

Method: LM12 Goodman–Kruskal tau, proportional reduction in error (Goodman & Kruskal 1954; Agresti 2013, §2.4.6). For one
answer field and one non-overlapping dimension, the table is groups × answer options, counts reconstructed as round(share × n)
from the group shares; tau(answer | group) = [Σ_i Σ_j n_ij²/n_i+ − Σ_j n_+j²/N] / [N − Σ_j n_+j²/N] — the share of the error in
guessing a decision-maker's answer (by proportional prediction) that knowing their group removes (0 = none, 1 = all).
The group × answer table is the cross-classification of two variables of the same people, so tau is not an ecological
association (R07 does not bind); R04 does not bind (no per-person answer pattern is needed).
Prerequisites (testable; exploration/lab/method_candidates.csv): (1) the field is one-answer or a grid row with a partition
(R03; IN02 engine combinations used as the list of eligible fields); (2) groups of ONE non-overlapping, tabulated dimension
(R06); (3) groups below n = 25 dropped and the covered n stated (R05); (4) tau of different fields shown side by side, never
summed or differenced (R01); (5) a null band from tables redrawn under independence (each group multinomial at its own n from
the pooled distribution; 1,000 draws, seed fixed); empirical p, Benjamini–Hochberg across all cells.
No respondent is given a role level or stakeholder type.
Writes outputs/L20261210-07_tau.csv, _tau_by_gate.csv, _tau.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-10/scripts/L07_lm12_persona_tau.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261210-07"
SIMS = 1000


def gk_tau(T):
    T = np.asarray(T, float)
    N = T.sum()
    ni = T.sum(axis=1)
    nj = T.sum(axis=0)
    base = N - (nj ** 2).sum() / N
    if base <= 0:
        return np.nan
    return float(((T ** 2).sum(axis=1) / ni).sum() - (nj ** 2).sum() / N) / base


def main():
    gp = lc.gate_profile()
    coh = lc.cohorts()
    dims = lc.dimensions()
    valid = lc.rd("06_visualization/inventory/valid.csv")
    items = [c.split(":")[1] for c in valid.combo_id if c.startswith("IN02:Q")]
    rng = np.random.default_rng(20261210)
    rows = []
    for it in items:
        a = gp[(gp["item"] == it) & (gp.cohort == lc.ALL)].dropna(subset=["o"]).sort_values("o")
        if a.empty:
            continue
        opts = a.o.values
        gate = a.gate.iloc[0]
        for d in lc.exclusive_dims():
            cids = [c for c in coh.index if coh.loc[c, "dimension_id"] == d and lc.usable(c, coh)]
            if len(cids) < 2:
                continue
            T, ns = [], []
            for c in cids:
                r = gp[(gp["item"] == it) & (gp.cohort == c)].dropna(subset=["o"]).set_index("o").reindex(opts).share_f.fillna(0).values
                n = int(coh.loc[c, "n_i"])
                T.append(np.round(r * n))
                ns.append(n)
            T = np.array(T)
            T = T[:, T.sum(axis=0) > 0]
            tau = gk_tau(T)
            pooled = T.sum(axis=0) / T.sum()
            rs = T.sum(axis=1).astype(int)
            null = np.array([gk_tau(np.array([rng.multinomial(k, pooled) for k in rs])) for _ in range(SIMS)])
            rows.append({"item": it, "gate": gate, "dimension": d, "dimension_name": dims.loc[d, "name"], "groups": len(cids), "n_covered": int(T.sum()),
                         "options": T.shape[1], "tau": round(tau, 5), "null_median": round(float(np.median(null)), 5), "null_p95": round(float(np.quantile(null, 0.95)), 5),
                         "tau_excess": round(tau - float(np.median(null)), 5), "p_empirical": (1 + int((null >= tau).sum())) / (SIMS + 1),
                         "combo_id": f"IN02:{it} (eligibility list; LM12 has no engine entry)"})
    D = pd.DataFrame(rows)
    D["p_bh"] = lc.bh(D.p_empirical.values)
    D["beyond_null_bh"] = D.p_bh < 0.05
    D["beyond_null_p95"] = D.tau > D.null_p95
    lc.write_csv(D, f"{OID}_tau.csv")
    G = (D.groupby("gate", sort=False).agg(cells=("tau", "size"), median_tau=("tau", "median"), max_tau=("tau", "max"), median_excess=("tau_excess", "median"),
                                           beyond_p95=("beyond_null_p95", "sum"), beyond_bh=("beyond_null_bh", "sum")).reset_index())
    G["share_beyond_p95"] = (G.beyond_p95 / G.cells).round(4)
    lc.write_csv(G, f"{OID}_tau_by_gate.csv")
    Dd = D.groupby("dimension_name").agg(median_tau=("tau", "median"), max_tau=("tau", "max"), beyond_p95=("beyond_null_p95", "sum"), cells=("tau", "size")).sort_values("median_tau", ascending=False)
    top = D.sort_values("tau", ascending=False).head(6)
    lc.write_summary(OID, [
        ["cells", len(D), f"{D['item'].nunique()} answer fields × {D.dimension.nunique()} non-overlapping dimensions"],
        ["tau_median_all", f"{D.tau.median():.4f}", f"null median of medians {D.null_median.median():.4f}; tau range {D.tau.min():.4f}–{D.tau.max():.4f}"],
        ["tau_max", f"{D.tau.max():.4f}", f"{D.loc[D.tau.idxmax(), 'item']} by {D.loc[D.tau.idxmax(), 'dimension_name']}"],
        ["cells_tau_ge_0.05", int((D.tau >= 0.05).sum()), "cells where knowing the group removes at least 5% of the error"],
        ["cells_tau_ge_0.02", int((D.tau >= 0.02).sum()), "cells where knowing the group removes at least 2% of the error"],
        ["beyond_null_p95", int(D.beyond_null_p95.sum()), f"expected by chance ≈ {0.05 * len(D):.0f}"],
        ["beyond_null_bh", int(D.beyond_null_bh.sum()), "; ".join(f"{r.item} by {r.dimension_name} τ {r.tau:.3f}" for r in D[D.beyond_null_bh].sort_values("tau", ascending=False).itertuples()) or "none"],
        ["by_gate", "; ".join(f"{r.gate.title()} median τ {r.median_tau:.4f}, beyond p95 {int(r.beyond_p95)} of {int(r.cells)}" for r in G.itertuples()), ""],
        ["by_dimension_median", "; ".join(f"{k} {v:.4f}" for k, v in Dd.median_tau.items()), "median tau across fields, high to low"],
        ["top_cells", "; ".join(f"{r.item} by {r.dimension_name} {r.tau:.3f}" for r in top.itertuples()), "largest tau"],
    ])

    # ---- visual: heatmap fields (gate order) × dimensions; value labels (tau × 100) and marks
    lc.setup_plot()
    its = list(dict.fromkeys(D["item"]))
    dms = Dd.index.tolist()
    M = np.full((len(dms), len(its)), np.nan)
    for r in D.itertuples():
        M[dms.index(r.dimension_name), its.index(r.item)] = r.tau
    fig, ax = plt.subplots(figsize=(17, 5.8))
    im = ax.imshow(M * 100, aspect="auto", cmap="Greys", vmin=0, vmax=max(8, np.nanmax(M) * 100))
    for r in D.itertuples():
        y, x = dms.index(r.dimension_name), its.index(r.item)
        v = r.tau * 100
        ax.text(x, y, f"{v:.0f}" if v >= 0.5 else "·", ha="center", va="center", fontsize=6.5, color="white" if v > 5 else lc.INK)
        if r.beyond_null_bh:
            ax.add_patch(plt.Rectangle((x - 0.48, y - 0.48), 0.96, 0.96, fill=False, ec=lc.C2, lw=1.8))
    gates = [D[D["item"] == i].gate.iloc[0] for i in its]
    x0 = 0
    for xi in range(1, len(its) + 1):
        if xi == len(its) or gates[xi] != gates[x0]:
            ax.text((x0 + xi - 1) / 2, -0.9, gates[x0].title(), ha="center", fontsize=8.5, color=lc.C1)
            if xi < len(its):
                ax.axvline(xi - 0.5, color=lc.C1, lw=1)
            x0 = xi
    ax.set_xticks(range(len(its)))
    ax.set_xticklabels(its, rotation=90, fontsize=7)
    ax.set_yticks(range(len(dms)))
    ax.set_yticklabels(dms, fontsize=8.5)
    cb = fig.colorbar(im, ax=ax, fraction=0.015, pad=0.01)
    cb.set_label("τ × 100: % of guessing error removed by knowing the group", fontsize=8)
    ax.set_title(f"How much does knowing a decision-maker's segment tell a vendor about their answer? Goodman–Kruskal τ, {len(D)} field × segment tables "
                 f"(median {D.tau.median() * 100:.1f}%; boxed = beyond the null after Benjamini–Hochberg)", loc="left", fontsize=10, pad=24)
    lc.footer(fig, f"{OID} · LM12 Goodman–Kruskal tau (Goodman & Kruskal 1954), method candidate · data outputs/{OID}_tau.csv, outputs/{OID}_tau_by_gate.csv · counts round(share × n); groups "
              f"n >= 25 of one non-overlapping dimension; null: {SIMS} tables redrawn under independence at each group's n (seed fixed) · '·' = below 0.5% · fields side by side, never summed "
              "(R01) · readings INFERRED", y=0.0)
    lc.save(fig, f"{OID}_tau.svg")
    print(G.to_string())
    print(Dd.to_string())
    print(top[["item", "dimension_name", "tau", "null_median", "p_bh"]].to_string())


if __name__ == "__main__":
    main()
