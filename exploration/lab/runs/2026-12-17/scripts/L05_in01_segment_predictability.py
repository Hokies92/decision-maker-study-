#!/usr/bin/env python3
"""L20261217-05 — IN01 entropy inside the vendor's segments: does knowing a decision-maker's segment make their answer more predictable?

Question. A persona promises that people in one segment answer alike (lexicon L01 'ideal customer profile; persona'). Inverted: inside each
segment, are the answers less spread out than inside a group of the same size drawn from all 319 decision-makers? If segments carried what
decision-makers experience, many segment × question cells would be more uniform than chance; if not, about one in twenty would.

Method: IN01 entropy of the answer distribution (Shannon 1948; Cover & Thomas 2006), normalised by log(number of answers) — engine
combinations IN01:<item> for the 50 one-answer or grid questions Q2–Q20 (valid.csv, checked; screener items S1–S12 left out because they
define the segments). For each usable group (n >= 25, R05; the 39 groups of the 11 non-overlapping dimensions) and each question: the
group's normalised entropy against the subsample null fixed before results — 999 seeded draws of the same number of answers WITHOUT
replacement from the 319 (multivariate hypergeometric; the lab's stated default for groups against the whole since 2026-12-16).
p_uniform = share of draws with entropy <= the group's ((1 + count) / (999 + 1)); a cell is 'more uniform than chance' at p_uniform < 0.05.
Read as a count against the 5% expected by chance, per dimension and per gate; Benjamini–Hochberg across all cells reported beside.
Counts reconstructed as round(share × n). Each cell is one group's answers to one question; nothing is added across questions (R01).
Writes outputs/L20261217-05_cells.csv, _by_dimension.csv, _entropy.svg, _summary.csv. Groups, not people (R07).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261217-05"
DRAWS = 999
SEED = 20261217


def H(c):
    c = np.asarray(c, float)
    k = c.shape[-1]
    p = c / c.sum(axis=-1, keepdims=True)
    with np.errstate(divide="ignore", invalid="ignore"):
        h = -np.nansum(np.where(p > 0, p * np.log(p), 0.0), axis=-1)
    return h / np.log(k)


def main():
    valid = set(lc.rd("06_visualization/inventory/valid.csv").combo_id)
    items = [c.split(":", 1)[1] for c in sorted(valid) if c.startswith("IN01:Q")]
    gp, coh, dims = lc.gate_profile(), lc.cohorts(), lc.dimensions()
    gp = gp.dropna(subset=["o"])
    groups = lc.groups39(coh)
    rng = np.random.default_rng(SEED)
    rows = []
    for it in sorted(items, key=lambda x: (lc.GATE_ORDER.index(gp[gp["item"] == x].gate.iloc[0].upper()), x)):
        q = gp[gp["item"] == it]
        gate = q.gate.iloc[0].upper()
        opts = sorted(q.o.unique())
        alls = q[q.cohort == lc.ALL].set_index("o").share_f.reindex(opts).fillna(0.0)
        allc = np.array([int(round(s * 319)) for s in alls], dtype=np.int64)
        h_all = float(H(allc))
        for g in groups:
            n = int(coh.loc[g, "n_i"])
            s = q[q.cohort == g].set_index("o").share_f.reindex(opts).fillna(0.0)
            c = np.array([int(round(v * n)) for v in s], dtype=np.int64)
            m = int(c.sum())
            h = float(H(c))
            null = H(rng.multivariate_hypergeometric(allc, min(m, int(allc.sum())), size=DRAWS))
            p_u = (1 + int((null <= h + 1e-12).sum())) / (DRAWS + 1)
            p_d = (1 + int((null >= h - 1e-12).sum())) / (DRAWS + 1)
            rows.append({"item": it, "gate": gate, "cohort": g, "group": coh.loc[g, "label"], "dimension": coh.loc[g, "dimension_id"], "dimension_name": dims.loc[coh.loc[g, "dimension_id"], "name"],
                         "n": n, "answers": m, "k_options": len(opts), "entropy_norm": round(h, 4), "entropy_all_319": round(h_all, 4),
                         "null_mean": round(float(null.mean()), 4), "null_p05": round(float(np.quantile(null, 0.05)), 4), "p_uniform": round(p_u, 4), "p_diverse": round(p_d, 4),
                         "more_uniform_05": p_u < 0.05, "more_diverse_05": p_d < 0.05, "combo_id": f"IN01:{it}"})
    C = pd.DataFrame(rows)
    C["p_uniform_bh"] = np.round(lc.bh(C.p_uniform), 4)
    lc.write_csv(C, f"{OID}_cells.csv")
    D = C.groupby(["dimension", "dimension_name"]).agg(cells=("more_uniform_05", "size"), more_uniform=("more_uniform_05", "sum"), more_diverse=("more_diverse_05", "sum"),
                                                       median_excess=("entropy_norm", lambda s: float(np.median(s.values - C.loc[s.index, "null_mean"].values)))).reset_index()
    D["share_more_uniform"] = (D.more_uniform / D.cells).round(4)
    D["median_excess"] = D.median_excess.round(4)
    order = lc.exclusive_dims()
    D["k"] = D.dimension.map({d: i for i, d in enumerate(order)})
    D = D.sort_values("k").drop(columns="k")
    lc.write_csv(D, f"{OID}_by_dimension.csv")
    Gt = C.groupby("gate").agg(cells=("more_uniform_05", "size"), more_uniform=("more_uniform_05", "sum"), more_diverse=("more_diverse_05", "sum"))
    Gt = Gt.reindex([g for g in lc.GATE_ORDER if g in Gt.index])
    top = C.sort_values("p_uniform").head(8)
    lc.write_summary(OID, [
        ["cells", len(C), f"{C['item'].nunique()} questions × {C.cohort.nunique()} usable groups"],
        ["more_uniform", int(C.more_uniform_05.sum()), f"share {C.more_uniform_05.mean():.3f}; expected by chance 0.05 ({0.05 * len(C):.0f} cells)"],
        ["more_diverse", int(C.more_diverse_05.sum()), f"share {C.more_diverse_05.mean():.3f}; expected by chance 0.05"],
        ["bh_uniform_below_05", int((C.p_uniform_bh < 0.05).sum()), "; ".join(f"{lc.tagged(r.cohort, coh)} {r.item}" for r in C[C.p_uniform_bh < 0.05].itertuples()) or "none"],
        ["by_dimension", "; ".join(f"{r.dimension_name} {int(r.more_uniform)}/{int(r.cells)}" for r in D.itertuples()), "cells more uniform than chance / cells"],
        ["by_gate", "; ".join(f"{g} {int(r.more_uniform)}/{int(r.cells)} (diverse {int(r.more_diverse)})" for g, r in Gt.iterrows()), "more uniform / cells (more diverse)"],
        ["most_uniform_cells", "; ".join(f"{lc.tagged(r.cohort, coh)} {r.item} {r.entropy_norm:.2f} vs null {r.null_mean:.2f} (p {r.p_uniform:.3f})" for r in top.itertuples()), "lowest p_uniform"],
        ["median_entropy_vs_null", f"{np.median(C.entropy_norm - C.null_mean):+.4f}", "median (group entropy − null mean) over all cells"],
    ])

    lc.setup_plot()
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(13, 6), gridspec_kw={"width_ratios": [1.6, 1], "wspace": 0.55})
    y = np.arange(len(D))
    ax.barh(y, D.share_more_uniform, color=lc.C1, edgecolor=lc.INK, lw=0.4, height=0.55, label="more uniform than a random group")
    ax.barh(y + 0.0, -(D.more_diverse / D.cells), color=lc.C2, edgecolor=lc.INK, lw=0.4, height=0.55, hatch="//", label="more spread out than a random group")
    for i, r in enumerate(D.itertuples()):
        ax.text(r.share_more_uniform + 0.005, i, f"{int(r.more_uniform)}/{int(r.cells)}", va="center", fontsize=7.5)
    ax.axvline(0.05, color=lc.INK, ls=":", lw=0.9)
    ax.axvline(-0.05, color=lc.INK, ls=":", lw=0.9)
    ax.text(0.05, -0.8, "chance 5%", fontsize=7.5, ha="center")
    ax.set_yticks(y)
    ax.set_yticklabels(D.dimension_name, fontsize=8.6)
    ax.set_ylim(len(D) - 0.4, -1.2)
    ax.set_xlim(-0.3, 0.3)
    ax.set_xticks([-0.3, -0.2, -0.1, 0, 0.1, 0.2, 0.3])
    ax.set_xticklabels(["30%", "20%", "10%", "0", "10%", "20%", "30%"])
    ax.set_xlabel("Share of segment × question cells (p < 0.05 against 999 random groups of the same size)")
    ax.legend(fontsize=7.8, frameon=False, loc="upper left", bbox_to_anchor=(0.0, -0.12), ncol=2)
    ax.set_title("Does the segment make the answer predictable? By the vendor's segment key", loc="left", fontsize=10.2)
    yy = np.arange(len(Gt))
    ax2.barh(yy, Gt.more_uniform / Gt.cells, color=lc.C1, edgecolor=lc.INK, lw=0.4, height=0.55)
    ax2.barh(yy, -(Gt.more_diverse / Gt.cells), color=lc.C2, edgecolor=lc.INK, lw=0.4, height=0.55, hatch="//")
    for i, (g, r) in enumerate(Gt.iterrows()):
        ax2.text(r.more_uniform / r.cells + 0.005, i, f"{int(r.more_uniform)}/{int(r.cells)}", va="center", fontsize=7.5)
    ax2.axvline(0.05, color=lc.INK, ls=":", lw=0.9)
    ax2.axvline(-0.05, color=lc.INK, ls=":", lw=0.9)
    ax2.set_yticks(yy)
    ax2.set_yticklabels([g.title() for g in Gt.index], fontsize=9)
    ax2.set_ylim(len(Gt) - 0.4, -0.6)
    ax2.set_xlim(-0.3, 0.3)
    ax2.set_xticks([-0.2, 0, 0.2])
    ax2.set_xticklabels(["20%", "0", "20%"])
    ax2.set_title("By gate", loc="left", fontsize=10.2)
    lc.footer(fig, f"{OID} · IN01 normalised Shannon entropy of each usable group's answers to each of {C['item'].nunique()} questions, against 999 seeded draws of the same number of answers "
                   "without replacement from the 319 (subsample null, fixed before results) · solid = more uniform, hatched = more spread out · dotted = 5% chance · counts reconstructed · groups, not people (R07)")
    lc.save(fig, f"{OID}_entropy.svg")
    print(D.to_string())
    print(Gt)


if __name__ == "__main__":
    main()
