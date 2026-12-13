#!/usr/bin/env python3
"""L20261212-09 — CY01 Requisite variety, re-read against the right null: how much of the variety in decision-makers' answers could a
segment map hold — and does the answer change when chance is modelled as what it is here, groups cut from one sample of 319?

On 2026-12-05 (L20261205-08) the share of answer variety lying between the published groups was small in every line. On 2026-12-11 the
lab proposed (rule proposal, for Scott) that group spread be judged against a subsample null — groups as parts of the same people,
drawn without replacement — rather than a null that redraws each group independently. This run applies both nulls side by side to the
same cells, so Scott can see what the proposal changes before deciding. Nothing in the rules changes.
Measured quantity: the entropy decomposition of IN01/IN02 (Shannon 1948; Theil 1972) — for one item and one non-overlapping dimension,
between-group share = I(group; answer) / H(answer), from counts reconstructed as round(share × n) over the groups with n >= 25 (R05).
Lens: CY01 requisite variety (Ashby 1956) — the between-group share is the most a segment-level play could absorb; the rest only the
person in the room can (R12: the lens states no quantity of its own). Engine: CY01:<item> combinations in valid.csv (Agree, Vision; R13).
Nulls (999 seeded draws per cell): SUBSAMPLE — the pooled answers of the usable groups are shuffled and cut into groups of the same
sizes (multivariate hypergeometric); INDEPENDENT — each group redrawn from the pooled shares (multinomial), as in earlier runs.
BH across cells for the subsample null. Every answer option counts, 'Don't know' included. No respondent is given a level or
stakeholder type. Groups, not people (R07).
Writes outputs/L20261212-09_cells.csv, _variety.svg, _summary.csv.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261212-09"
PERMS = 999


def ent(c):
    c = np.asarray(c, float)
    p = c[c > 0] / c.sum()
    return float(-(p * np.log2(p)).sum())


def between_share_batch(C):
    """C: draws × groups × categories counts -> I(group; answer) / H(answer) per draw."""
    N = C.sum(axis=(1, 2))
    col = C.sum(axis=1)
    pc = col / N[:, None]
    with np.errstate(divide="ignore", invalid="ignore"):
        H = -np.nansum(np.where(pc > 0, pc * np.log2(pc), 0), axis=1)
        ng = C.sum(axis=2)
        pcg = C / ng[:, :, None]
        Hg = -np.nansum(np.where(pcg > 0, pcg * np.log2(pcg), 0), axis=2)
        Hw = (ng / N[:, None] * Hg).sum(1)
        return np.where(H > 0, (H - Hw) / H, 0.0)


def main():
    gp, coh, dims = lc.gate_profile(), lc.cohorts(), lc.dimensions()
    valid = lc.rd("06_visualization/inventory/valid.csv")
    items = [c.split(":", 1)[1] for c in valid.combo_id if c.startswith("CY01:")]
    reg = lc.rd("06_visualization/inventory/data_register.csv").set_index("field")
    rng = np.random.default_rng(20261212)
    rows = []
    for it in items:
        opts = sorted(gp[(gp["item"] == it) & (gp.cohort == lc.ALL)].dropna(subset=["o"]).o.unique())
        for d in lc.exclusive_dims():
            gs = [c for c in coh.index if coh.loc[c, "dimension_id"] == d and lc.usable(c, coh)]
            if len(gs) < 2:
                continue
            Cnt = np.array([lc.counts(gp, it, g, int(coh.loc[g, "n_i"]), options=opts) for g in gs])
            obs = float(between_share_batch(Cnt[None])[0])
            sizes = Cnt.sum(1)
            pooled = np.repeat(np.arange(len(opts)), Cnt.sum(0))
            P = rng.permuted(np.tile(pooled, (PERMS, 1)), axis=1)
            onehot = np.eye(len(opts), dtype=int)[P]
            cuts = np.concatenate([[0], np.cumsum(sizes)])
            Csub = np.stack([onehot[:, cuts[k]:cuts[k + 1], :].sum(1) for k in range(len(gs))], axis=1)
            sub = between_share_batch(Csub)
            pp = Cnt.sum(0) / Cnt.sum()
            Cind = np.stack([rng.multinomial(int(sizes[k]), pp, size=PERMS) for k in range(len(gs))], axis=1)
            ind = between_share_batch(Cind)
            rows.append({"item": it, "gate": reg.loc[it, "gate"], "dimension": d, "dimension_name": dims.loc[d, "name"], "groups": len(gs), "n": int(sizes.sum()),
                         "H_answer_bits": round(ent(Cnt.sum(0)), 4), "between_share": round(obs, 5),
                         "subsample_median": round(float(np.median(sub)), 5), "subsample_p95": round(float(np.quantile(sub, 0.95)), 5),
                         "p_subsample": float((np.sum(sub >= obs - 1e-12) + 1) / (PERMS + 1)),
                         "independent_median": round(float(np.median(ind)), 5), "independent_p95": round(float(np.quantile(ind, 0.95)), 5),
                         "p_independent": float((np.sum(ind >= obs - 1e-12) + 1) / (PERMS + 1)),
                         "excess_over_subsample_median": round(obs - float(np.median(sub)), 5), "combo_id": f"CY01:{it}"})
    C = pd.DataFrame(rows)
    C["p_subsample_bh"] = np.round(lc.bh(C.p_subsample.to_numpy()), 5)
    C["p_independent_bh"] = np.round(lc.bh(C.p_independent.to_numpy()), 5)
    C["p_subsample"] = C.p_subsample.round(5)
    C["p_independent"] = C.p_independent.round(5)
    lc.write_csv(C, f"{OID}_cells.csv")
    above_sub = C[C.between_share > C.subsample_p95]
    above_ind = C[C.between_share > C.independent_p95]
    bh_sub = C[C.p_subsample_bh < 0.05]
    bh_ind = C[C.p_independent_bh < 0.05]
    ratio = float((C.independent_median / C.subsample_median).median())
    byd = C.groupby("dimension_name").agg(cells=("item", "size"), median_share=("between_share", "median"), median_excess=("excess_over_subsample_median", "median"),
                                          above=("between_share", lambda s: int((s > C.loc[s.index, "subsample_p95"]).sum()))).sort_values("median_excess", ascending=False)
    lc.write_summary(OID, [
        ["cells", len(C), f"{C['item'].nunique()} items (CY01 combinations, Agree and Vision) × non-overlapping dimensions with >= 2 usable groups"],
        ["median_between_share", round(float(C.between_share.median()), 5), f"max {C.between_share.max():.4f} ({C.loc[C.between_share.idxmax(), 'item']} by {C.loc[C.between_share.idxmax(), 'dimension_name']})"],
        ["median_within_share", round(1 - float(C.between_share.median()), 5), "share of the answer variety lying within groups (median cell)"],
        ["null_medians", f"subsample {C.subsample_median.median():.5f}; independent {C.independent_median.median():.5f}", f"median over cells; independent / subsample median ratio {ratio:.3f}"],
        ["above_p95", f"subsample {len(above_sub)}; independent {len(above_ind)}", f"cells above each null's 95th percentile (5% of {len(C)} = {0.05 * len(C):.1f} by chance)"],
        ["holding_after_bh", f"subsample {len(bh_sub)}; independent {len(bh_ind)}",
         "; ".join(f"{r.item} by {r.dimension_name} ({r.between_share:.3f})" for r in bh_sub.itertuples()) or "none under the subsample null"],
        ["by_dimension_top3", "; ".join(f"{k}: median excess {r.median_excess:+.4f}, above p95 {int(r.above)} of {int(r.cells)}" for k, r in byd.head(3).iterrows()), "ranked by median excess over the subsample null"],
        ["by_dimension_bottom2", "; ".join(f"{k}: median excess {r.median_excess:+.4f}, above p95 {int(r.above)} of {int(r.cells)}" for k, r in byd.tail(2).iterrows()), ""],
    ])

    lc.setup_plot()
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(14, 6.4), gridspec_kw={"width_ratios": [3, 2]})
    for k, (d, m) in enumerate(C.groupby("dimension_name", sort=False)):
        x = np.full(len(m), k, float) + np.linspace(-0.3, 0.3, len(m))
        ax.scatter(x, m.between_share, s=14, facecolor=np.where(m.between_share > m.subsample_p95, lc.C2, "white"), edgecolor=lc.INK, lw=0.5, zorder=3)
        ax.scatter(x, m.subsample_p95, marker="_", s=30, color=lc.C1, zorder=2)
        ax.scatter(x, m.independent_p95, marker="_", s=30, color=lc.MUTED, zorder=2)
    names = list(dict.fromkeys(C.dimension_name))
    ax.set_xticks(range(len(names)))
    ax.set_xticklabels([lc.short(n, 26) for n in names], rotation=35, ha="right", fontsize=8)
    ax.set_ylabel("share of answer variety between groups, I(group; answer) / H(answer)")
    ax.set_title("Each dot is one item × one line of demarcation; filled = above the subsample null's 95th percentile", loc="left", fontsize=9.5)
    ax.grid(axis="y", color=lc.GRID, lw=0.5)
    ax.text(0.01, 0.97, "dark tick: subsample null 95th · grey tick: independent-draw null 95th", transform=ax.transAxes, fontsize=7.5, va="top")
    ax2.scatter(C.independent_median, C.subsample_median, s=12, facecolor="white", edgecolor=lc.INK, lw=0.5)
    lim = max(C.independent_median.max(), C.subsample_median.max()) * 1.05
    ax2.plot([0, lim], [0, lim], color=lc.MUTED, lw=0.8, ls="--")
    ax2.set_xlim(0, lim)
    ax2.set_ylim(0, lim)
    ax2.set_xlabel("independent-draw null, median")
    ax2.set_ylabel("subsample null, median")
    ax2.set_title(f"What the proposed null changes: chance spread is {1 / ratio:.0%} of\nthe earlier null's (median over cells); dashed line = equal", loc="left", fontsize=9.5)
    ax2.grid(color=lc.GRID, lw=0.5)
    fig.suptitle("How much of what decision-makers answer could a segment map hold? Agree and Vision, every line of demarcation", x=0.01, ha="left", fontsize=11)
    lc.footer(fig, f"{OID} · CY01 lens (Ashby 1956) on the IN01/IN02 entropy decomposition (Shannon 1948; Theil 1972) · groups n >= 25 (R05), non-overlapping (R06), "
              f"groups not people (R07) · two nulls, {PERMS} seeded draws per cell · data: outputs/{OID}_cells.csv", y=-0.13)
    lc.save(fig, f"{OID}_variety.svg")


if __name__ == "__main__":
    main()
