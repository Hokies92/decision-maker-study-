#!/usr/bin/env python3
"""L20261219-03 — IN02 divergence of each headquarters country (and region) from all 319, gate by gate (translation Baseline → Case).

Question (lead of 2026-12-18: PT65 beside PT07). The Q1 map put Germany alone at the end where aligned sales goals count as 'strategic'
(L20261218-07), and geography is the line along which groups differ most, chiefly at Access (PT07). Translated along every gate at once:
does each country depart from all decision-makers at one gate only — or does a country carry its own experience all the way from Baseline
to Case? And is Germany the outlier along the gates, or only at Baseline?

Method: IN02 divergence of a group from all respondents (Kullback & Leibler 1951), procedure of L20261217-08 unchanged so runs compare:
D(group ‖ all 319) of each country's (France, Germany, United Kingdom, United States; Canada, 7, below n = 25, left out — R05) and each
region's answer distribution on each one-answer or grid question with an IN02 combination in valid.csv (screener items left out).
Null fixed before results (subsample null): 999 seeded draws of the same number of answers without replacement from the 319
(multivariate hypergeometric); p = share of draws at least as divergent; ratio = observed / null mean. Per country × gate: questions with
p < 0.05 (against 5% by chance) and the median ratio — a summary of separate questions, never a sum or difference of results across
questions (R01). BH across all cells. Beside it, from the lab's own files (inputs/from_2026-12-18/patterns.csv): the patterns whose
statement names geography, a country or a region, with status — cross-run, no new numbers.
Writes outputs/L20261219-03_cells.csv, _country_gate.csv, _geo_patterns.csv, _heatmap.svg, _summary.csv. Groups, not people (R07).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261219-03"
DRAWS = 999
SEED = 20261219
INP = "exploration/lab/runs/2026-12-19/inputs/from_2026-12-18/patterns.csv"
GATES = ["BASELINE", "ACCESS", "AGREE", "VISION", "CASE"]
ORDER = ["France", "Germany", "United Kingdom", "United States", "Europe", "North America"]


def kl(p, q):
    p = np.asarray(p, float)
    q = np.asarray(q, float)
    p = p / p.sum(axis=-1, keepdims=True)
    q = q / q.sum()
    with np.errstate(divide="ignore", invalid="ignore"):
        t = np.where(p > 0, p * np.log(p / q), 0.0)
    return t.sum(axis=-1)


def main():
    valid = set(lc.rd("06_visualization/inventory/valid.csv").combo_id)
    items = [c.split(":", 1)[1] for c in sorted(valid) if c.startswith("IN02:Q")]
    gp, coh = lc.gate_profile(), lc.cohorts()
    gp = gp.dropna(subset=["o"])
    groups = []
    for d in ("D-COUNTRY", "D-REGION"):
        groups += sorted([c for c in coh.index if coh.loc[c, "dimension_id"] == d and lc.usable(c, coh)], key=lambda c: ORDER.index(coh.loc[c, "label"]))
    rng = np.random.default_rng(SEED)
    rows = []
    for it in sorted(items, key=lambda x: (GATES.index(gp[gp["item"] == x].gate.iloc[0].upper()), x)):
        q = gp[gp["item"] == it]
        gate = q.gate.iloc[0].upper()
        opts = sorted(q.o.unique())
        allc = np.array([int(round(s * 319)) for s in q[q.cohort == lc.ALL].set_index("o").share_f.reindex(opts).fillna(0.0)], dtype=np.int64)
        for g in groups:
            n = int(coh.loc[g, "n_i"])
            c = np.array([int(round(v * n)) for v in q[q.cohort == g].set_index("o").share_f.reindex(opts).fillna(0.0)], dtype=np.int64)
            d = float(kl(c, allc))
            null = kl(rng.multivariate_hypergeometric(allc, min(int(c.sum()), int(allc.sum())), size=DRAWS), allc)
            p = (1 + int((null >= d - 1e-12).sum())) / (DRAWS + 1)
            rows.append({"item": it, "gate": gate, "cohort": g, "group": coh.loc[g, "label"], "dimension": coh.loc[g, "dimension_id"], "n": n, "answers": int(c.sum()),
                         "kl": round(d, 5), "null_mean": round(float(null.mean()), 5), "ratio": round(d / float(null.mean()), 4) if null.mean() > 0 else float("nan"),
                         "p_subsample": round(p, 4), "below_05": p < 0.05, "combo_id": f"IN02:{it}"})
    C = pd.DataFrame(rows)
    C["p_bh"] = np.round(lc.bh(C.p_subsample), 4)
    lc.write_csv(C, f"{OID}_cells.csv")
    LG = C.groupby(["dimension", "cohort", "group", "gate"]).agg(questions=("item", "size"), below_05=("below_05", "sum"), median_ratio=("ratio", "median")).reset_index()
    LG["median_ratio"] = LG.median_ratio.round(4)
    LG["share_below_05"] = (LG.below_05 / LG.questions).round(4)
    LG["gk"] = LG.gate.map({g: i for i, g in enumerate(GATES)})
    LG["ck"] = LG.cohort.map({g: i for i, g in enumerate(groups)})
    LG = LG.sort_values(["ck", "gk"]).drop(columns=["gk", "ck"])
    lc.write_csv(LG, f"{OID}_country_gate.csv")
    P = lc.rd(INP)
    geo = P[P.statement_INFERRED.str.contains("geograph|countr|region|Europe|Germany|France|United Kingdom|United States|US-head", case=False, regex=True)][["pattern_id", "status", "statement_INFERRED", "output_ids_supporting", "first_seen"]]
    lc.write_csv(geo, f"{OID}_geo_patterns.csv")
    cty = LG[LG.dimension == "D-COUNTRY"]
    most = {g: cty[cty.gate == g].sort_values(["median_ratio"], ascending=False).iloc[0] for g in GATES}
    tot = C.groupby("group").agg(q=("item", "size"), b=("below_05", "sum"), r=("ratio", "median"))
    out = [["cells", len(C), f"{C['item'].nunique()} questions × {len(groups)} country and region groups (n >= 25)"],
           ["below_05", int(C.below_05.sum()), f"share {C.below_05.mean():.3f} (chance 0.05); BH < 0.05: {int((C.p_bh < 0.05).sum())}"],
           ["by_group", "; ".join(f"{g} {int(tot.loc[g, 'b'])}/{int(tot.loc[g, 'q'])} (median ratio {tot.loc[g, 'r']:.2f})" for g in ORDER), "questions with p < 0.05 / questions, all gates"],
           ["most_divergent_country_by_gate", "; ".join(f"{g.title()} {most[g].group} ({most[g].median_ratio:.2f}; {int(most[g].below_05)}/{int(most[g].questions)})" for g in GATES), "country with the highest median ratio at each gate"]]
    for g in ORDER:
        out.append([f"gate_{g.replace(' ', '_')}", "; ".join(f"{r.gate.title()} {int(r.below_05)}/{int(r.questions)} (ratio {r.median_ratio:.2f})" for r in LG[LG.group == g].itertuples()), f"{g}, by gate"])
    bhg = C[C.p_bh < 0.05].groupby("gate").size()
    out += [["bh_by_gate", "; ".join(f"{g.title()} {int(bhg.get(g, 0))}" for g in GATES), "cells surviving BH, by gate (country and region groups)"],
            ["bh_cells", "; ".join(f"{r.group} {r.item} ({r.gate.title()}) ratio {r.ratio:.1f}" for r in C[C.p_bh < 0.05].itertuples()) or "none", "cells surviving BH"],
            ["geo_patterns", "; ".join(f"{r.pattern_id} {r.status}" for r in geo.itertuples()), "lab patterns whose statement names geography (through 2026-12-18)"]]
    lc.write_summary(OID, out)

    lc.setup_plot()
    fig, ax = plt.subplots(figsize=(10, 4.6))
    labels = [f"{coh.loc[g, 'label']} · {'country' if coh.loc[g, 'dimension_id'] == 'D-COUNTRY' else 'region'} ({coh.loc[g, 'n_i']})" for g in groups]
    M = np.array([[LG[(LG.cohort == g) & (LG.gate == gt)].median_ratio.iloc[0] for gt in GATES] for g in groups])
    B = [[LG[(LG.cohort == g) & (LG.gate == gt)].iloc[0] for gt in GATES] for g in groups]
    im = ax.imshow(M, cmap="Greys", vmin=0.5, vmax=max(2.0, float(np.nanmax(M))), aspect="auto")
    for i in range(len(groups)):
        for j in range(len(GATES)):
            r = B[i][j]
            ax.text(j, i, f"{r.median_ratio:.2f}\n{int(r.below_05)}/{int(r.questions)}", ha="center", va="center", fontsize=7.6,
                    color="white" if r.median_ratio > 1.4 else lc.INK, fontweight="bold" if r.share_below_05 >= 0.2 else "normal")
    ax.axhline(3.5, color=lc.C2, lw=1.2)
    ax.set_xticks(range(len(GATES)))
    ax.set_xticklabels([g.title() for g in GATES])
    ax.set_yticks(range(len(groups)))
    ax.set_yticklabels(labels, fontsize=8.4)
    ax.set_xlabel("Gate (Baseline → Case); in each cell: median ratio of divergence to the subsample null, and questions with p < 0.05 / questions")
    cb = fig.colorbar(im, ax=ax, fraction=0.03, pad=0.02)
    cb.set_label("median KL ratio (1 = as a random group)", fontsize=8)
    ax.set_title("How far each headquarters country and region departs from all 319, gate by gate", loc="left", fontsize=10.5)
    lc.footer(fig, f"{OID} · IN02 Kullback–Leibler divergence of each country and region from all 319 on each of {C['item'].nunique()} questions, against 999 seeded subsample draws "
                   "(without replacement, fixed before results) · bold = at least one in five questions below 0.05 · numbers in every cell, not colour alone · counts reconstructed · groups, not people (R07)")
    lc.save(fig, f"{OID}_heatmap.svg")
    print(LG.to_string())
    print(geo.to_string())


if __name__ == "__main__":
    main()
