#!/usr/bin/env python3
"""L20261213-09 — IN02 Divergence of a group from all respondents, read against the right null. The proposal narrowed on 2026-12-12:
where a group is set against all 319 — a reference that contains it — chance should be modelled as a subsample drawn from those 319
(without replacement), not as an independent sample. Does the choice of null change which segments look different from everyone, and
at which gates?

Method: IN02 (method_register.csv; Kullback & Leibler 1951): KL(group ‖ all 319) of the full answer distribution of one question (0.5
added to every category count of both distributions). Two nulls, 4,999 seeded draws each per cell: (A) independent — the group's n drawn
multinomially from the all-319 shares; (B) subsample — the group's n drawn without replacement from the 319 reconstructed answers
(multivariate hypergeometric; Johnson, Kotz & Balakrishnan 1997); 4,999 draws so that BH over ~2,000 cells can be reached (999 draws cannot: smallest p 0.001). A cell is 'above' when the observed KL exceeds the null's 95th
percentile; BH over all cells for each null. Engine: IN02:<item> (valid.csv; every one-answer and grid item with an IN02 combination;
checked by run_all.py). Units: the 39 groups (n >= 25, R05); each group read against the whole, not against another group.
Counts reconstructed as round(share × base); the 319 pseudo-answers per item are those counts. Groups, not people (R07).
Writes outputs/L20261213-09_cells.csv, _by_gate.csv, _nulls.svg, _summary.csv.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261213-09"
DRAWS = 4999
GORDER = ["BASELINE", "ACCESS", "AGREE", "VISION", "CASE"]


def kl(c, ref):
    """KL(c ‖ ref) in bits for count vectors (rows of c may be draws), 0.5 added to every category."""
    c = np.atleast_2d(np.asarray(c, float)) + 0.5
    r = np.asarray(ref, float) + 0.5
    p = c / c.sum(1, keepdims=True)
    q = r / r.sum()
    return (p * np.log2(p / q)).sum(1)


def main():
    gp, coh, dims = lc.gate_profile(), lc.cohorts(), lc.dimensions()
    valid = set(lc.rd("06_visualization/inventory/valid.csv").combo_id)
    items = [c.split(":", 1)[1] for c in sorted(valid) if c.startswith("IN02:Q")]
    groups = lc.groups39(coh)
    rng = np.random.default_rng(20261213)
    rows = []
    for it in items:
        qa = gp[(gp["item"] == it) & (gp.cohort == lc.ALL)].dropna(subset=["o"]).sort_values("o")
        opts = qa.o.tolist()
        N = int(round(float(qa.base.astype(float).iloc[0])))
        pop = np.array([int(round(s * N)) for s in qa.share_f])
        gate = qa.gate.iloc[0].upper()
        for g in groups:
            q = gp[(gp["item"] == it) & (gp.cohort == g)].dropna(subset=["o"])
            n = int(round(float(q.base.astype(float).iloc[0])))
            sh = {o: s for o, s in zip(q.o, q.share_f)}
            c = np.array([int(round(sh.get(o, 0.0) * n)) for o in opts])
            obs = float(kl(c, pop)[0])
            nA = kl(rng.multinomial(n, pop / pop.sum(), size=DRAWS), pop)
            nB = kl(rng.multivariate_hypergeometric(pop, min(n, int(pop.sum())), size=DRAWS), pop)
            rows.append({"combo_id": f"IN02:{it}", "item": it, "gate": gate, "cohort": g, "group": lc.label(g, coh, dims), "dimension": dims.loc[coh.loc[g, "dimension_id"], "name"],
                         "n": n, "share_of_319": round(n / N, 4), "kl_bits": round(obs, 5),
                         "indep_median": round(float(np.median(nA)), 5), "indep_p95": round(float(np.quantile(nA, 0.95)), 5),
                         "p_indep": round(float((np.sum(nA >= obs - 1e-12) + 1) / (DRAWS + 1)), 4),
                         "subsample_median": round(float(np.median(nB)), 5), "subsample_p95": round(float(np.quantile(nB, 0.95)), 5),
                         "p_subsample": round(float((np.sum(nB >= obs - 1e-12) + 1) / (DRAWS + 1)), 4)})
    C = pd.DataFrame(rows)
    C["above_indep"] = C.kl_bits > C.indep_p95
    C["above_subsample"] = C.kl_bits > C.subsample_p95
    C["bh_indep"] = np.round(lc.bh(C.p_indep.to_numpy()), 4)
    C["bh_subsample"] = np.round(lc.bh(C.p_subsample.to_numpy()), 4)
    C["holds_indep"] = C.bh_indep < 0.05
    C["holds_subsample"] = C.bh_subsample < 0.05
    lc.write_csv(C, f"{OID}_cells.csv")
    G = C.groupby("gate").agg(cells=("kl_bits", "size"), above_indep=("above_indep", "sum"), above_subsample=("above_subsample", "sum"),
                              holds_indep=("holds_indep", "sum"), holds_subsample=("holds_subsample", "sum")).reindex([g for g in GORDER if g in set(C.gate)]).reset_index()
    G["expected_above"] = (G.cells * 0.05).round(1)
    lc.write_csv(G, f"{OID}_by_gate.csv")
    C["size_band"] = pd.cut(C.share_of_319, [0, 0.15, 0.3, 1.0], labels=["< 15% of 319", "15–30%", "> 30%"])
    S = C.groupby("size_band", observed=True).agg(cells=("kl_bits", "size"), above_indep=("above_indep", "sum"), above_subsample=("above_subsample", "sum"),
                                                  ratio=("subsample_median", "sum"))
    ratio = (C.subsample_median / C.indep_median).groupby(C.size_band, observed=True).median()
    hs = C[C.holds_subsample & ~C.holds_indep]
    D = C.groupby("dimension").holds_subsample.sum().sort_values(ascending=False)
    lc.write_summary(OID, [
        ["cells", len(C), f"{C['item'].nunique()} items × 39 groups"],
        ["above_p95", f"independent {int(C.above_indep.sum())}; subsample {int(C.above_subsample.sum())}", f"cells above each null's 95th percentile; about {len(C) * 0.05:.0f} expected by chance"],
        ["holding_after_bh", f"independent {int(C.holds_indep.sum())}; subsample {int(C.holds_subsample.sum())}", "BH over all cells, for each null"],
        ["null_ratio_by_size", "; ".join(f"{b} {v:.2f}" for b, v in ratio.items()), "median subsample-null median / independent-null median (about 1 − n/319)"],
        ["above_by_size", "; ".join(f"{b}: indep {int(r.above_indep)} / subsample {int(r.above_subsample)} of {int(r.cells)}" for b, r in S.iterrows()), ""],
        ["by_gate", "; ".join(f"{r.gate.title()} {r.cells}: above indep {int(r.above_indep)} / subsample {int(r.above_subsample)} (exp {r.expected_above}); BH {int(r.holds_indep)} / {int(r.holds_subsample)}"
                              for r in G.itertuples()), ""],
        ["holding_only_under_subsample", len(hs), "; ".join(f"{r.item} {r.group}" for r in hs.head(12).itertuples()) or "none"],
        ["by_dimension_holding_subsample", "; ".join(f"{d} {int(v)}" for d, v in D.items() if v) or "none", ""],
        ["largest_kl", "; ".join(f"{r.item} {r.group} {r.kl_bits:.3f} bits" for r in C.nlargest(5, "kl_bits").itertuples()), ""],
    ])

    lc.setup_plot()
    fig, axes = plt.subplots(1, 2, figsize=(14, 6.2), gridspec_kw={"width_ratios": [3, 2]})
    ax = axes[0]
    for lab, col, mk, key in [("independent null", lc.C1, "o", "indep_p95"), ("subsample null", lc.C2, "s", "subsample_p95")]:
        ax.scatter(C.share_of_319, C.kl_bits / C[key], s=10, marker=mk, facecolor="white" if mk == "o" else col, edgecolor=col, lw=0.6, alpha=0.8, label=f"observed ÷ {lab} 95th")
    ax.axhline(1, color=lc.INK, lw=1, ls="--")
    ax.set_yscale("log")
    from matplotlib.ticker import FuncFormatter
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}"))
    ax.set_xlabel("group size as a share of the 319")
    ax.set_ylabel("observed KL ÷ null 95th percentile (above 1 = beyond chance)")
    ax.legend(fontsize=8, frameon=False)
    ax.grid(color=lc.GRID, lw=0.5)
    ax.set_title("The larger the group, the more the two nulls part (each point = one item × one group)", loc="left", fontsize=9)
    ax2 = axes[1]
    y = np.arange(len(G))[::-1]
    ax2.barh(y + 0.2, G.above_indep, height=0.38, color="white", edgecolor=lc.C1, hatch="..", label="above independent 95th")
    ax2.barh(y - 0.2, G.above_subsample, height=0.38, color=lc.C2, edgecolor=lc.INK, label="above subsample 95th")
    for yi, r in zip(y, G.itertuples()):
        ax2.text(max(r.above_indep, r.above_subsample) + 1, yi, f"{int(r.above_indep)} / {int(r.above_subsample)} of {r.cells} (exp {r.expected_above})", va="center", fontsize=8)
        ax2.plot([r.expected_above, r.expected_above], [yi - 0.42, yi + 0.42], color=lc.INK, lw=1.2)
    ax2.set_yticks(y)
    ax2.set_yticklabels([g.title() for g in G.gate])
    ax2.set_xlabel("cells above the null's 95th percentile (black tick = 5% expected)")
    ax2.legend(fontsize=8, frameon=False, loc="lower right")
    ax2.set_title("By gate", loc="left", fontsize=9)
    s = {r.metric: r.value for r in pd.read_csv(lc.OUT / f"{OID}_summary.csv", dtype=str, keep_default_na=False).itertuples()}
    fig.suptitle(f"Each segment against all 319 (which contains it): cells beyond chance — {s['above_p95']}; after BH — {s['holding_after_bh']}", x=0.01, ha="left", fontsize=10.5)
    lc.footer(fig, f"{OID} · IN02 KL divergence of a group from all respondents (Kullback & Leibler 1951) · nulls: multinomial (independent) vs multivariate hypergeometric "
              f"(subsample of the 319), {DRAWS} draws per cell · groups n >= 25 (R05) · groups, not people (R07) · data: outputs/{OID}_cells.csv, _by_gate.csv")
    lc.save(fig, f"{OID}_nulls.svg")


if __name__ == "__main__":
    main()
