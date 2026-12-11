#!/usr/bin/env python3
"""L20261210-03 — IN02 divergence of a group from all respondents, along the line 'who the decision-maker's own company sells
to': do decision-makers whose companies sell to businesses — vendors themselves — answer about vendors differently from those
whose companies sell to consumers? On which questions, and is that line any stronger than the other lines a vendor segments by?

Method: IN02 Divergence of a group from all respondents (Kullback & Leibler 1951): KL(group ‖ all) in bits for every one-answer
or grid question in the survey body that the engine passes (valid.csv IN02:Q…; screeners excluded). Groups: the five groups of
D-SELLSTO (all n >= 25), and, for reference only, every other usable group of a non-overlapping, tabulated dimension.
Null (stated, approximate): for each item × group, 2,000 groups of the same n drawn from the all-respondent distribution
(multinomial, seed fixed); empirical p = share of draws at least as divergent; Benjamini–Hochberg across the D-SELLSTO
family (5 groups × items) and, separately, across every group × item. The null treats the group as an independent draw
although it is part of all respondents (conservative for large groups). Counts are reconstructed as round(share × n) only
for the null; divergence uses the published shares. Divergence of different items is shown side by side, never summed or
differenced (R01). Describes groups, not people (R07). No respondent is given a role level or stakeholder type.
Writes outputs/L20261210-03_divergence.csv, _by_line.csv, _sellsto.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-10/scripts/L03_in02_sellers_on_the_receiving_end.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261210-03"
DIM = "D-SELLSTO"
SIMS = 2000


def kl_bits(p, q):
    p = np.asarray(p, float)
    q = np.asarray(q, float)
    m = p > 0
    return float((p[m] * np.log2(p[m] / q[m])).sum())


def main():
    gp = lc.gate_profile()
    coh = lc.cohorts()
    dims = lc.dimensions()
    valid = lc.rd("06_visualization/inventory/valid.csv")
    items = [c.split(":")[1] for c in valid.combo_id if c.startswith("IN02:Q")]
    groups = [c for d in lc.exclusive_dims() for c in coh.index if coh.loc[c, "dimension_id"] == d and lc.usable(c, coh)]
    rng = np.random.default_rng(20261210)
    rows = []
    for it in items:
        a = gp[(gp["item"] == it) & (gp.cohort == lc.ALL)].dropna(subset=["o"]).sort_values("o")
        if a.empty:
            continue
        opts = a.o.values
        qa = a.share_f.values / a.share_f.values.sum()
        gate = a.gate.iloc[0]
        for g in groups:
            r = gp[(gp["item"] == it) & (gp.cohort == g)].dropna(subset=["o"]).set_index("o").reindex(opts).share_f.fillna(0).values
            if r.sum() <= 0:
                continue
            pg = r / r.sum()
            n = int(coh.loc[g, "n_i"])
            d = kl_bits(pg, qa)
            sim = rng.multinomial(n, qa, size=SIMS) / n
            with np.errstate(divide="ignore", invalid="ignore"):
                t = np.where(sim > 0, sim * np.log2(sim / qa), 0.0).sum(axis=1)
            rows.append({"item": it, "gate": gate, "cohort": g, "group": lc.label(g, coh, short=True), "dimension": coh.loc[g, "dimension_id"],
                         "dimension_name": dims.loc[coh.loc[g, "dimension_id"], "name"], "n": n, "kl_bits": round(d, 5),
                         "null_median": round(float(np.median(t)), 5), "null_p95": round(float(np.quantile(t, 0.95)), 5),
                         "ratio_to_null_median": round(d / float(np.median(t)), 3) if np.median(t) > 0 else np.nan,
                         "p_empirical": (1 + int((t >= d).sum())) / (SIMS + 1), "combo_id": f"IN02:{it}"})
    D = pd.DataFrame(rows)
    D["p_bh_all"] = lc.bh(D.p_empirical.values)
    s = D.dimension == DIM
    D["p_bh_sellsto"] = np.nan
    D.loc[s, "p_bh_sellsto"] = lc.bh(D.loc[s, "p_empirical"].values)
    D["beyond_null_p95"] = D.kl_bits > D.null_p95
    lc.write_csv(D, f"{OID}_divergence.csv")
    L = (D.groupby(["dimension", "dimension_name"]).agg(groups=("cohort", "nunique"), cells=("item", "size"), beyond_p95=("beyond_null_p95", "sum"),
                                                        significant_bh_all=("p_bh_all", lambda x: int((x < 0.05).sum())),
                                                        median_ratio=("ratio_to_null_median", "median"))
         .reset_index())
    L["share_beyond_p95"] = (L.beyond_p95 / L.cells).round(4)
    L = L.sort_values("share_beyond_p95", ascending=False)
    lc.write_csv(L, f"{OID}_by_line.csv")

    S = D[s]
    sig = S[S.p_bh_sellsto < 0.05].sort_values("p_empirical")
    top = S.sort_values("ratio_to_null_median", ascending=False).head(6)
    srow = L[L.dimension == DIM].iloc[0]
    rank = int((L.share_beyond_p95 > srow.share_beyond_p95).sum()) + 1
    byg = S.groupby("group", sort=False).agg(beyond=("beyond_null_p95", "sum"), cells=("item", "size"))
    lc.write_summary(OID, [
        ["items", D["item"].nunique(), "one-answer or grid survey items with an IN02 engine combination"],
        ["sellsto_cells", len(S), f"5 groups × {S['item'].nunique()} items"],
        ["sellsto_beyond_null_p95", int(S.beyond_null_p95.sum()), f"expected by chance ≈ {0.05 * len(S):.1f} (5%)"],
        ["sellsto_significant_bh", len(sig), "; ".join(f"{r.group}: {r.item} KL {r.kl_bits:.3f} (p_BH {r.p_bh_sellsto:.3f})" for r in sig.itertuples()) or "none"],
        ["sellsto_by_group", "; ".join(f"{g} {int(r.beyond)} of {int(r.cells)}" for g, r in byg.iterrows()), "items beyond the null 95th percentile, by group"],
        ["sellsto_top_ratio", "; ".join(f"{r.group}: {r.item} ×{r.ratio_to_null_median:.1f}" for r in top.itertuples()), "largest divergence relative to the null median"],
        ["sellsto_line_rank", f"{rank} of {len(L)}", f"share of cells beyond null p95: {srow.share_beyond_p95:.3f}; lines ranked by that share"],
        ["lines_by_share_beyond_p95", "; ".join(f"{r.dimension_name} {r.share_beyond_p95:.3f}" for r in L.itertuples()), "every non-overlapping dimension (reference)"],
        ["significant_bh_all_lines", int((D.p_bh_all < 0.05).sum()), f"of {len(D)} group × item cells, corrected together"],
        ["beyond_p95_by_gate_all_lines", "; ".join(f"{g.title()} {int(v.sum())} of {len(v)} ({v.mean() * 100:.1f}%)" for g, v in D.groupby("gate", sort=False).beyond_null_p95),
         "every line together, by gate of the item"],
        ["beyond_p95_by_gate_geography", "; ".join(f"{g.title()} {int(v.sum())} of {len(v)} ({v.mean() * 100:.1f}%)" for g, v in
                                                   D[D.dimension.isin(["D-COUNTRY", "D-REGION"])].groupby("gate", sort=False).beyond_null_p95),
         "headquarters country and region, by gate of the item"],
        ["exclusively_businesses_items", "; ".join(f"{r.item} ×{r.ratio_to_null_median:.1f}" for r in S[(S.cohort == "C-SELLSTO-EXCLUSIVELY-BUSINESSES") & S.beyond_null_p95].itertuples()),
         "items beyond the null p95 for decision-makers whose companies sell only to businesses"],
    ])

    # ---- visual: heat-strip of ratio to null median, D-SELLSTO groups × items, marker for beyond p95; right: lines by share beyond p95
    lc.setup_plot()
    fig = plt.figure(figsize=(16, 6.8))
    a1 = fig.add_axes([0.20, 0.17, 0.52, 0.68])
    cax = fig.add_axes([0.73, 0.17, 0.008, 0.68])
    a2 = fig.add_axes([0.885, 0.17, 0.10, 0.68])
    its = [i for i in D["item"].unique()]
    gs = [c for c in lc.ORDERED[DIM]]
    M = np.full((len(gs), len(its)), np.nan)
    B = np.zeros_like(M, dtype=bool)
    for yi, g in enumerate(gs):
        for xi, it in enumerate(its):
            r = S[(S.cohort == g) & (S["item"] == it)]
            if len(r):
                M[yi, xi] = min(r.ratio_to_null_median.iloc[0], 6)
                B[yi, xi] = bool(r.beyond_null_p95.iloc[0])
    im = a1.imshow(M, aspect="auto", cmap="Greys", vmin=0, vmax=6)
    for yi in range(len(gs)):
        for xi in range(len(its)):
            if B[yi, xi]:
                a1.text(xi, yi, "●", ha="center", va="center", fontsize=8, color=lc.C2)
    a1.set_yticks(range(len(gs)))
    a1.set_yticklabels([f"{lc.label(g, coh, short=True)} (n {int(coh.loc[g, 'n_i'])})" for g in gs], fontsize=8.5)
    a1.set_xticks(range(len(its)))
    a1.set_xticklabels(its, rotation=90, fontsize=7)
    gates = [D[D["item"] == i].gate.iloc[0] for i in its]
    for xi in range(1, len(its)):
        if gates[xi] != gates[xi - 1]:
            a1.axvline(xi - 0.5, color=lc.C1, lw=1)
    x0 = 0
    for xi in range(1, len(its) + 1):
        if xi == len(its) or gates[xi] != gates[x0]:
            a1.text((x0 + xi - 1) / 2, -0.85, gates[x0].title(), ha="center", fontsize=8, color=lc.C1)
            x0 = xi
    cb = fig.colorbar(im, cax=cax)
    cb.set_label("divergence ÷ null median (capped at 6)", fontsize=8)
    a1.set_title("Who the decision-maker's own company sells to: how far each group's answers sit from all 319 (● beyond the null 95th percentile)",
                 loc="left", fontsize=9.6, pad=40)
    y = np.arange(len(L))
    a2.barh(y, L.share_beyond_p95, color=[lc.C2 if d == DIM else "white" for d in L.dimension], edgecolor=lc.INK, hatch=None)
    for yi, (v, d) in enumerate(zip(L.share_beyond_p95, L.dimension)):
        a2.text(v + 0.005, yi, f"{v * 100:.0f}%" + ("  ◀ sells-to" if d == DIM else ""), va="center", fontsize=8)
    a2.axvline(0.05, color=lc.MUTED, ls=":", lw=1)
    a2.text(0.052, len(L) - 0.4, "5% = chance", fontsize=7.5, color=lc.MUTED)
    a2.set_yticks(y)
    a2.set_yticklabels([lc.short(n, 30) for n in L.dimension_name], fontsize=8)
    a2.invert_yaxis()
    a2.set_xlim(0, max(0.3, L.share_beyond_p95.max() + 0.08))
    a2.set_title("Every line: share of group × item cells\nbeyond the null 95th percentile", loc="right", fontsize=9.2, pad=30)
    lc.footer(fig, f"{OID} · IN02 Kullback–Leibler divergence of a group from all respondents (Kullback & Leibler 1951), bits · data outputs/{OID}_divergence.csv, outputs/{OID}_by_line.csv · "
              f"null: {SIMS} multinomial draws per cell at the group's n from the all-respondent distribution (seed fixed; approximate — the group is part of all) · items are not summed or "
              "differenced (R01) · groups, not people (R07) · readings INFERRED")
    lc.save(fig, f"{OID}_sellsto.svg")
    print(L.to_string())
    print(sig[["group", "item", "kl_bits", "p_empirical", "p_bh_sellsto"]].to_string())
    print(top[["group", "item", "kl_bits", "ratio_to_null_median", "p_empirical"]].to_string())


if __name__ == "__main__":
    main()
