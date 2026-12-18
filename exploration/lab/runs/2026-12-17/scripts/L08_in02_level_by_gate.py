#!/usr/bin/env python3
"""L20261217-08 — IN02 divergence of each level from all 319, gate by gate (translation Target → Case), with the lab's vice-president
readings gathered beside it (cross-run).

Question (lead of 2026-12-16, PT55 with PT13 and PT39). The vice-president readings now span Access, Agree, Vision and Case. Translated
along every gate at once: is the vice president the level that departs most from all decision-makers at each gate — the vendor's
blind spot all the way along — or does each level depart at its own gate?

Method: IN02 divergence of a group from all respondents (Kullback & Leibler 1951): D(group ‖ all 319) of each level group's answer
distribution on each one-answer or grid question with an IN02 combination in valid.csv (50 questions, Baseline → Case; screener items left
out). Groups: combined level (C-level, vice president, director, manager) and the published IT and business levels with n >= 25 (R05).
Null fixed before results: the subsample null (the lab's default for groups against the whole since 2026-12-16) — 999 seeded draws of the
same number of answers without replacement from the 319 (multivariate hypergeometric); p = share of draws at least as divergent; ratio =
observed / null mean. Per level × gate: questions with p < 0.05 (against 5% by chance) and the median ratio — a summary of separate
questions, never a sum or difference of results across questions (R01). Beside it, from the lab's own files (inputs/from_2026-12-16/
patterns.csv): the patterns whose statement names the vice president, with status and supporting outputs — cross-run, no new numbers.
Writes outputs/L20261217-08_cells.csv, _level_gate.csv, _vp_patterns.csv, _heatmap.svg, _summary.csv. Groups, not people (R07).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261217-08"
DRAWS = 999
SEED = 20261217
INP = "exploration/lab/runs/2026-12-17/inputs/from_2026-12-16/patterns.csv"
GATES = ["BASELINE", "ACCESS", "AGREE", "VISION", "CASE"]
ORDER = ["C-level", "Vice president", "Director", "Manager"]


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
    for d in ("D-LEVEL", "D-LEVEL-IT", "D-LEVEL-BUS"):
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
    lc.write_csv(LG, f"{OID}_level_gate.csv")
    P = lc.rd(INP)
    vp = P[P.statement_INFERRED.str.contains("vice president", case=False)][["pattern_id", "status", "statement_INFERRED", "output_ids_supporting", "first_seen"]]
    lc.write_csv(vp, f"{OID}_vp_patterns.csv")
    comb = LG[LG.dimension == "D-LEVEL"]
    most = {g: comb[comb.gate == g].sort_values(["median_ratio"], ascending=False).iloc[0] for g in GATES}
    tot = C.groupby("group").below_05.sum()
    comb_tot = C[C.dimension == "D-LEVEL"].groupby("group").agg(q=("item", "size"), b=("below_05", "sum"), r=("ratio", "median"))
    lc.write_summary(OID, [
        ["cells", len(C), f"{C['item'].nunique()} questions × {len(groups)} level groups (combined, IT, business; n >= 25)"],
        ["below_05", int(C.below_05.sum()), f"share {C.below_05.mean():.3f} (chance 0.05); BH < 0.05: {int((C.p_bh < 0.05).sum())}"],
        ["combined_by_level", "; ".join(f"{g} {int(comb_tot.loc[g, 'b'])}/{int(comb_tot.loc[g, 'q'])} (median ratio {comb_tot.loc[g, 'r']:.2f})" for g in ORDER), "questions with p < 0.05 / questions, combined level"],
        ["most_divergent_by_gate", "; ".join(f"{g.title()} {most[g].group} ({most[g].median_ratio:.2f}; {int(most[g].below_05)}/{int(most[g].questions)})" for g in GATES), "combined level with the highest median ratio at each gate"],
        ["vp_by_gate", "; ".join(f"{r.gate.title()} {int(r.below_05)}/{int(r.questions)} (ratio {r.median_ratio:.2f})" for r in comb[comb.group == "Vice president"].itertuples()), "combined vice president"],
        ["c_level_by_gate", "; ".join(f"{r.gate.title()} {int(r.below_05)}/{int(r.questions)} (ratio {r.median_ratio:.2f})" for r in comb[comb.group == "C-level"].itertuples()), "combined C-level"],
        ["cross_levels", "; ".join(f"{r.group} ({'IT' if r.dimension == 'D-LEVEL-IT' else 'business'}) {int(r.below_05)}/{int(r.questions)}" for r in LG[LG.dimension != 'D-LEVEL'].groupby(['dimension', 'group'], sort=False).agg(below_05=('below_05', 'sum'), questions=('questions', 'sum')).reset_index().itertuples()), "published function × level groups, all gates"],
        ["bh_cells", "; ".join(f"{r.group} ({r.dimension[8:] or 'combined'}) {r.item} ratio {r.ratio:.1f}" for r in C[C.p_bh < 0.05].itertuples()) or "none", "cells surviving BH"],
        ["vp_patterns", "; ".join(f"{r.pattern_id} {r.status}" for r in vp.itertuples()), "lab patterns whose statement names the vice president (through 2026-12-16)"],
    ])

    lc.setup_plot()
    fig, ax = plt.subplots(figsize=(10, 5.6))
    labels = [f"{coh.loc[g, 'label']} · {'all levels' if coh.loc[g, 'dimension_id'] == 'D-LEVEL' else ('IT' if coh.loc[g, 'dimension_id'] == 'D-LEVEL-IT' else 'business')} ({coh.loc[g, 'n_i']})" for g in groups]
    M = np.array([[LG[(LG.cohort == g) & (LG.gate == gt)].median_ratio.iloc[0] for gt in GATES] for g in groups])
    B = [[LG[(LG.cohort == g) & (LG.gate == gt)].iloc[0] for gt in GATES] for g in groups]
    im = ax.imshow(M, cmap="Greys", vmin=0.5, vmax=max(2.0, float(np.nanmax(M))), aspect="auto")
    for i in range(len(groups)):
        for j in range(len(GATES)):
            r = B[i][j]
            ax.text(j, i, f"{r.median_ratio:.2f}\n{int(r.below_05)}/{int(r.questions)}", ha="center", va="center", fontsize=7.6,
                    color="white" if r.median_ratio > 1.4 else lc.INK, fontweight="bold" if r.share_below_05 >= 0.2 else "normal")
    ax.axhline(3.5, color=lc.C2, lw=1.2)
    ax.axhline(6.5, color=lc.C2, lw=1.2)
    ax.set_xticks(range(len(GATES)))
    ax.set_xticklabels([g.title() for g in GATES])
    ax.set_yticks(range(len(groups)))
    ax.set_yticklabels(labels, fontsize=8.4)
    ax.set_xlabel("Gate (Baseline → Case); in each cell: median ratio of divergence to the subsample null, and questions with p < 0.05 / questions")
    cb = fig.colorbar(im, ax=ax, fraction=0.03, pad=0.02)
    cb.set_label("median KL ratio (1 = as a random group)", fontsize=8)
    ax.set_title("How far each level departs from all 319, gate by gate", loc="left", fontsize=10.5)
    lc.footer(fig, f"{OID} · IN02 Kullback–Leibler divergence of each level group from all 319 on each of {C['item'].nunique()} questions, against 999 seeded subsample draws "
                   "(without replacement, fixed before results) · bold = at least one in five questions below 0.05 · numbers in every cell, not colour alone · counts reconstructed · groups, not people (R07)")
    lc.save(fig, f"{OID}_heatmap.svg")
    print(LG.to_string())
    print(vp.to_string())


if __name__ == "__main__":
    main()
