#!/usr/bin/env python3
"""L20261215-09 — LM20 (new method candidate) Bayesian surprise map: across every gate and every published group, where does a kind of
decision-maker depart from the whole by more than its size makes expected — and is that where the biggest gaps are?

Inversion of the vendor's reading of a crosstab. A vendor reads segment tables by the biggest gap ('the C-level is 20 points higher'); a
big gap in a small group is often noise and a small gap in a large group can be the real departure. Correll & Heer (2017) weight each cell
by how much it changes belief across a set of models: here (stated before results) a base-rate model (the group answers as all 319 do;
likelihood 1 − |p_g − p_all|) and a de Moivre funnel model (the group's departure is what sampling a group of its size from the 319 gives;
likelihood 2·(1 − Φ(|z|)), z = (p_g − p_all) / sqrt(p_all(1 − p_all)/n_g · (319 − n_g)/(318)), the finite-population form because every group
is part of the same 319). Prior 0.5 / 0.5 per cell; surprise = KL(posterior ‖ prior) in bits, signed by the direction of the departure.
Fields (one share per field, chosen before results): several-answer options (Q1_1–Q1_10, Q7_1–Q7_7, Q11_1–Q11_6, Q15_1–Q15_6, S5_1–S5_5:
share selecting; DS02 combinations), 'Frequently' on the frequency grids and items (Q3_1–Q3_6, Q4_1–Q4_4, Q8_1–Q8_7, Q9, Q10, Q16), 'Agree'
or 'Strongly agree' on Q12_1–Q12_9, 'Important, and a differentiator' on Q13_1–Q13_9, 'Very important' on Q19_1–3, 5, 6 (DS03 combinations,
checked; Q19_4 is the quality-control item, excluded). Groups: the 39 (n >= 25 on the item base) of 11 non-overlapping dimensions.
Each cell is a group against the whole on ONE field; nothing is added, subtracted or ranked across fields of different questions
(R01) — counts of top cells by gate and dimension are tallies of separate cells. Groups, not people (R07).
Writes outputs/L20261215-09_cells.csv, _surprise.svg, _summary.csv. No respondent is given a role level or stakeholder type.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.stats import norm, spearmanr  # noqa: E402

OID = "L20261215-09"
FIELDS = ([(f"S5_{i}", None, "DS02", "Target") for i in range(1, 6)] + [(f"Q1_{i}", None, "DS02", "Baseline") for i in range(1, 11)]
          + [(f"Q3_{i}", [4], "DS03", "Access") for i in range(1, 7)] + [(f"Q4_{i}", [4], "DS03", "Access") for i in range(1, 5)]
          + [(f"Q7_{i}", None, "DS02", "Access") for i in range(1, 8)]
          + [(f"Q8_{i}", [4], "DS03", "Agree") for i in range(1, 8)] + [("Q9", [4], "DS03", "Agree"), ("Q10", [4], "DS03", "Agree")]
          + [(f"Q11_{i}", None, "DS02", "Agree") for i in range(1, 7)]
          + [(f"Q12_{i}", [3, 4], "DS03", "Vision") for i in range(1, 10)] + [(f"Q13_{i}", [3], "DS03", "Vision") for i in range(1, 10)]
          + [(f"Q15_{i}", None, "DS02", "Vision") for i in range(1, 7)] + [("Q16", [4], "DS03", "Vision")]
          + [(f"Q19_{i}", [1], "DS03", "Case") for i in (1, 2, 3, 5, 6)])
GATES = ["Target", "Baseline", "Access", "Agree", "Vision", "Case"]
N_ALL = 319


def kl_bits(post, prior):
    return float(sum(p * math.log2(p / q) for p, q in zip(post, prior) if p > 0))


def main():
    valid = set(lc.rd("06_visualization/inventory/valid.csv").combo_id)
    for f, _, m, _ in FIELDS:
        assert f"{m}:{f}" in valid, f
    gp, coh, qm = lc.gate_profile(), lc.cohorts(), lc.question_map()
    groups = lc.groups39(coh)
    gpi = gp.set_index(["item", "cohort"]).sort_index()

    def share(f, opts, g):
        q = gpi.loc[(f, g)]
        q = q if isinstance(q, pd.DataFrame) else q.to_frame().T
        base = int(round(float(q.base.iloc[0])))
        if opts is None:
            return float(q.share_f.iloc[0]), base
        s = q.dropna(subset=["o"]).set_index("o").share_f
        return float(sum(float(s.get(float(o), 0.0)) for o in opts)), base

    rows = []
    prior = (0.5, 0.5)
    for f, opts, m, gate in FIELDS:
        pa, na = share(f, opts, lc.ALL)
        for g in groups:
            p, n = share(f, opts, g)
            if n < lc.MIN_N:
                continue
            d = p - pa
            se = math.sqrt(max(pa * (1 - pa), 1e-12) / n * max(N_ALL - n, 0) / (N_ALL - 1)) if n < N_ALL else 0.0
            z = d / se if se > 0 else 0.0
            lb = max(1 - abs(d), 1e-12)
            lf = max(2 * norm.sf(abs(z)), 1e-300)
            post = (prior[0] * lb, prior[1] * lf)
            s = sum(post)
            post = (post[0] / s, post[1] / s)
            su = kl_bits(post, prior)
            rows.append({"field": f, "question": f.split("_")[0], "gate": gate, "answer_counted": "selected" if opts is None else "+".join(str(o) for o in opts),
                         "combo_id": f"{m}:{f}", "item_label_VERBATIM": lc.item_text(f, qm), "cohort": g, "group": lc.label(g, coh), "dimension": coh.loc[g, "dimension_id"],
                         "n": n, "share_group": round(p, 4), "share_all": round(pa, 4), "gap": round(d, 4), "z_fpc": round(z, 3),
                         "lik_base_rate": round(lb, 4), "lik_funnel": float(f"{lf:.4g}"), "post_base_rate": round(post[0], 4), "surprise_bits": round(su, 4),
                         "signed_surprise": round(su if d >= 0 else -su, 4)})
    D = pd.DataFrame(rows)
    q95s = D.surprise_bits.quantile(0.95)
    q95g = D.gap.abs().quantile(0.95)
    D["top5_surprise"] = D.surprise_bits >= q95s
    D["top5_gap"] = D.gap.abs() >= q95g
    lc.write_csv(D, f"{OID}_cells.csv")

    rho = spearmanr(D.gap.abs(), D.surprise_bits)
    both = int((D.top5_surprise & D.top5_gap).sum())
    ts = D[D.top5_surprise]
    tg = D[D.top5_gap]
    gap_only = D[D.top5_gap & ~D.top5_surprise]
    sur_only = D[D.top5_surprise & ~D.top5_gap]
    by_gate = ts.gate.value_counts().reindex(GATES, fill_value=0)
    cells_gate = D.gate.value_counts().reindex(GATES, fill_value=0)
    by_dim = ts.dimension.value_counts()
    cells_dim = D.dimension.value_counts()
    top = D.sort_values("surprise_bits", ascending=False).head(8)
    lc.write_summary(OID, [
        ["cells", len(D), f"{D.field.nunique()} fields × up to 39 groups"],
        ["spearman_gap_vs_surprise", round(float(rho.correlation), 4), "rank agreement between the size of the gap and the surprise"],
        ["top5_overlap", both, f"of {int(D.top5_surprise.sum())} top-5% surprise cells and {int(D.top5_gap.sum())} top-5% gap cells"],
        ["top5_surprise_by_gate", "; ".join(f"{g} {by_gate[g]} of {cells_gate[g]}" for g in GATES), "tallies of separate cells"],
        ["top5_surprise_by_dimension", "; ".join(f"{lc.DIM_TAG[d]} {by_dim.get(d, 0)} of {cells_dim[d]}" for d in cells_dim.index), ""],
        ["top5_gap_median_n", int(tg.n.median()), f"median group size of the biggest gaps; of the most surprising cells {int(ts.n.median())}"],
        ["big_gap_not_surprising", "; ".join(f"{r.field} {lc.tagged(r.cohort, coh, 24)} gap {r.gap:+.2f} (n {r.n})" for r in gap_only.sort_values('gap', key=abs, ascending=False).head(5).itertuples()), "biggest gaps outside the top-5% surprise"],
        ["surprising_small_gap", "; ".join(f"{r.field} {lc.tagged(r.cohort, coh, 24)} gap {r.gap:+.2f} (n {r.n})" for r in sur_only.sort_values('surprise_bits', ascending=False).head(5).itertuples()), "top-5% surprise with a gap outside the top 5%"],
        ["most_surprising", "; ".join(f"{r.field} {lc.tagged(r.cohort, coh, 24)} {r.share_group:.2f} vs {r.share_all:.2f} ({r.surprise_bits:.3f} bits)" for r in top.itertuples()), ""],
        ["positive_share_of_top", round(float((ts.gap > 0).mean()), 3), "share of top-5% surprise cells where the group answers above all 319"],
    ])

    # ---- visual: (left) heatmap groups × fields of signed surprise with top-5% cells marked by a dot; (right) gap vs surprise scatter
    lc.setup_plot()
    fields = [f for f, _, _, _ in FIELDS]
    H = D.pivot_table(index="cohort", columns="field", values="signed_surprise").reindex(index=groups, columns=fields)
    fig = plt.figure(figsize=(16, 11))
    ax = fig.add_axes([0.17, 0.16, 0.56, 0.74])
    lim = float(np.nanmax(np.abs(H.values)))
    im = ax.imshow(H.values, cmap="PuOr_r", vmin=-lim, vmax=lim, aspect="auto")
    for r in ts.itertuples():
        i, j = groups.index(r.cohort), fields.index(r.field)
        ax.text(j, i, "+" if r.gap > 0 else "−", ha="center", va="center", fontsize=7.5, color="white" if abs(r.signed_surprise) > lim * 0.55 else lc.INK, fontweight="bold")
    ax.set_xticks(range(len(fields)))
    ax.set_xticklabels(fields, rotation=90, fontsize=5.6)
    ax.set_yticks(range(len(groups)))
    ax.set_yticklabels([lc.tagged(g, coh, 30) for g in groups], fontsize=6.6)
    prev = None
    for j, (f, _, _, gate) in enumerate(FIELDS):
        if gate != prev:
            ax.axvline(j - 0.5, color=lc.INK, lw=0.8)
            ax.text(j - 0.3, -0.8, gate, fontsize=7.5, va="bottom", fontweight="bold")
            prev = gate
    prevd = None
    for i, g in enumerate(groups):
        d = coh.loc[g, "dimension_id"]
        if d != prevd and prevd is not None:
            ax.axhline(i - 0.5, color=lc.MUTED, lw=0.4)
        prevd = d
    cb = fig.colorbar(im, ax=ax, fraction=0.025, pad=0.01)
    cb.set_label("signed surprise (bits): above (+) / below (−) all 319", fontsize=8)
    a2 = fig.add_axes([0.83, 0.45, 0.16, 0.42])
    a2.scatter(D.gap.abs(), D.surprise_bits, s=np.clip(D.n / 6, 3, 40), facecolor="none", edgecolor=lc.MUTED, lw=0.5)
    a2.scatter(ts.gap.abs(), ts.surprise_bits, s=np.clip(ts.n / 6, 3, 40), marker="D", facecolor=lc.C2, edgecolor=lc.INK, lw=0.4, label="top 5% surprise")
    a2.axvline(q95g, color=lc.INK, ls="--", lw=0.8)
    a2.text(q95g, 0.5, " top 5% gap →", fontsize=6.8, va="center")
    a2.set_xlabel("|gap| from all 319 (the vendor's eye)", fontsize=8)
    a2.set_ylabel("surprise (bits)", fontsize=8)
    a2.legend(fontsize=7, frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.18))
    a2.set_title(f"Gap vs surprise: Spearman {rho.correlation:.2f}\nmarker size = group size", fontsize=8.5, loc="left")
    fig.text(0.17, 0.975, "Where kinds of decision-maker depart from the whole more than their size makes expected — every gate, 39 groups (Bayesian surprise)", fontsize=11)
    fig.text(0.17, 0.958, "+ / − mark the top 5% most surprising cells (group above / below all 319); colour shows the signed surprise", fontsize=8.5, color=lc.MUTED)
    lc.footer(fig, f"{OID} · LM20 (candidate) Bayesian surprise (Correll & Heer 2017): base-rate vs de Moivre funnel model (finite-population z), prior 0.5/0.5, surprise = KL(posterior‖prior) · "
              "one share per field, group vs all 319 on that field only (R01) · tallies by gate and dimension count separate cells · groups, not people (R07)", y=0.03)
    lc.save(fig, f"{OID}_surprise.svg")
    print(top[["field", "group", "n", "share_group", "share_all", "z_fpc", "surprise_bits"]].to_string())


if __name__ == "__main__":
    main()
