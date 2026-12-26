#!/usr/bin/env python3
"""
L20261225-08 — LM22 cluster permutation test (method candidate, unchanged from L20261216-09 and L20261221-09), re-read four runs on:
does turning the view (rotation, inversion, mirror, translation) find the limits of a reading more often than the vendor's own view
(identity) does — and does the 2026-12-21 reading (PT59: 'never' became 'rarely') hold on the evidence produced since?

Lead (2026-12-25, holistic, cross-run): PT59 has not been re-read since 2026-12-21; four runs of cells have been added, including two
identity cells on 2026-12-24 (L20261224-03). Re-read unchanged on (a) every cell through 2026-12-24 and (b) out of sample, only the cells
first produced on 2026-12-21 to -24 — the split fixed before results (the window after the last re-read). Code carried unchanged from
L20261221-09 (branch explore/lab-2026-12-21); only the input file, the window, the seeds and the labels change.

Original description (L20261216-09):
Holistic, cross-run pattern search on the lab's own evidence. Scott's premise: a vendor sees its customers from one fixed vantage and
'knows for sure what just ain't so'. If that holds for the lab too, the evidence cells produced from the identity vantage should more often
confirm a reading (SUPPORTS, ROBUSTNESS), and those produced by turning the view should more often find its limits (CONTRASTS).

Data: every evidence cell of the LM04 meta-matrix through 2026-12-24 (inputs/from_2026-12-24/L20261224-10_meta_matrix.csv, read unchanged;
today's cells are not included, so the test does not read its own run). Cells with the roles SUPPORTS, ROBUSTNESS and CONTRASTS are kept
(COLOUR, MIRROR, WITHDRAWN have no direction). Each output's operation field is split into the five operations (identity, inversion, mirror,
rotation, translation; an output tagged with several counts under each).
Method (fixed before results): for each operation, the share of its cells that are CONTRASTS, against the same share for cells of outputs
without that operation. Cells of one output are not independent (one output, one design), so the null permutes the operation tag-sets
across OUTPUTS, keeping every output's cells together (cluster permutation; Gail, Mark, Carroll, Green & Pee 1996; Anderson & ter Braak
2003), 9,999 seeded draws, two-sided p = share of draws with |difference| >= observed; BH over the five operations. Supporting statistic:
the same for the share of SUPPORTS among the kept cells.
The roles were authored by the lab (INFERRED); the result describes the lab's evidence, not decision-makers.
Writes outputs/L20261225-08_operations.csv, _vantage.svg, _summary.csv. No respondent is given a role level or stakeholder type.
Usage: python3 -I exploration/lab/runs/2026-12-25/scripts/L08_lm22_vantage_reread_through_dec24.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261225-08"
OPS = ["identity", "inversion", "mirror", "rotation", "translation"]
DRAWS = 9999
META = "exploration/lab/runs/2026-12-25/inputs/from_2026-12-24/L20261224-10_meta_matrix.csv"
NEW_RUNS = {"2026-12-21", "2026-12-22", "2026-12-23", "2026-12-24"}


def tags(s):
    return frozenset(o for o in OPS if re.search(r"\b" + o + r"\b", str(s).lower()))


def stat(cells, out_tags, role):
    """For each operation: share of role among cells of outputs with the operation minus share among cells of outputs without it."""
    t = cells.output_id.map(out_tags)
    is_r = (cells.role == role).values
    res = {}
    for o in OPS:
        has = t.map(lambda s: o in s).values.astype(bool)
        a = is_r[has].mean() if has.any() else np.nan
        b = is_r[~has].mean() if (~has).any() else np.nan
        res[o] = (a, b, a - b, int(has.sum()))
    return res


def analyse(K, seed):
    out_tags = K.groupby("output_id").operation.first().map(tags)
    K = K[K.output_id.map(lambda o: len(out_tags[o]) > 0)]
    outs = sorted(K.output_id.unique())
    obs_c = stat(K, out_tags, "CONTRASTS")
    obs_s = stat(K, out_tags, "SUPPORTS")
    rng = np.random.default_rng(seed)
    tagvals = [out_tags[o] for o in outs]
    exceed_c = {o: 0 for o in OPS}
    exceed_s = {o: 0 for o in OPS}
    null_c = {o: [] for o in OPS}
    for _ in range(DRAWS):
        perm = rng.permutation(len(outs))
        pt = {outs[i]: tagvals[perm[i]] for i in range(len(outs))}
        sc = stat(K, pt, "CONTRASTS")
        ss = stat(K, pt, "SUPPORTS")
        for o in OPS:
            null_c[o].append(sc[o][0])
            if abs(sc[o][2]) >= abs(obs_c[o][2]) - 1e-12:
                exceed_c[o] += 1
            if abs(ss[o][2]) >= abs(obs_s[o][2]) - 1e-12:
                exceed_s[o] += 1
    rows = []
    for o in OPS:
        a, b, d, n = obs_c[o]
        rows.append({"operation": o, "cells": n, "outputs": int(sum(1 for x in outs if o in out_tags[x])),
                     "contrasts_share_with": round(a, 4), "contrasts_share_without": round(b, 4), "contrasts_diff": round(d, 4),
                     "p_contrasts": round((1 + exceed_c[o]) / (DRAWS + 1), 4), "null_contrasts_share_lo": round(float(np.quantile(null_c[o], 0.025)), 4),
                     "null_contrasts_share_hi": round(float(np.quantile(null_c[o], 0.975)), 4),
                     "supports_share_with": round(obs_s[o][0], 4), "supports_share_without": round(obs_s[o][1], 4), "supports_diff": round(obs_s[o][2], 4),
                     "p_supports": round((1 + exceed_s[o]) / (DRAWS + 1), 4)})
    D = pd.DataFrame(rows)
    D["p_contrasts_bh"] = [round(x, 4) for x in lc.bh(D.p_contrasts)]
    D["p_supports_bh"] = [round(x, 4) for x in lc.bh(D.p_supports)]
    return D, K, out_tags, outs


def main():
    M = lc.rd(META)
    K0 = M[M.role.isin(["SUPPORTS", "ROBUSTNESS", "CONTRASTS"])].copy()
    first_run = M.groupby("output_id").run.first()
    D, K, out_tags, outs = analyse(K0, 20261225)
    Kn0 = K0[K0.output_id.map(first_run).isin(NEW_RUNS)]
    Dn, Kn, out_tags_n, outs_n = analyse(Kn0, 20261226)
    D.insert(0, "cells_set", "all through 2026-12-24")
    Dn.insert(0, "cells_set", "new since 2026-12-21 (out of sample)")
    lc.write_csv(pd.concat([D, Dn], ignore_index=True), f"{OID}_operations.csv")
    only_id = [x for x in outs if out_tags[x] == frozenset({"identity"})]
    with_id = K[K.output_id.map(lambda x: "identity" in out_tags[x])]
    with_idn = Kn[Kn.output_id.map(lambda x: "identity" in out_tags_n[x])]
    di, dni = D.set_index("operation"), Dn.set_index("operation")
    lc.write_summary(OID, [
        ["cells", len(K), f"SUPPORTS {int((K.role == 'SUPPORTS').sum())}; ROBUSTNESS {int((K.role == 'ROBUSTNESS').sum())}; CONTRASTS {int((K.role == 'CONTRASTS').sum())}; outputs {len(outs)} (through 2026-12-24)"],
        ["cells_new", len(Kn), f"SUPPORTS {int((Kn.role == 'SUPPORTS').sum())}; ROBUSTNESS {int((Kn.role == 'ROBUSTNESS').sum())}; CONTRASTS {int((Kn.role == 'CONTRASTS').sum())}; outputs {len(outs_n)} (first produced 2026-12-21 to -24)"],
        ["overall_contrasts_share", round(float((K.role == 'CONTRASTS').mean()), 4), f"all cells; new cells {float((Kn.role == 'CONTRASTS').mean()):.4f}"],
        ["contrasts_by_operation", "; ".join(f"{r.operation} {r.contrasts_share_with:.3f} vs {r.contrasts_share_without:.3f} (p {r.p_contrasts:.3f}; BH {r.p_contrasts_bh:.3f}; {r.cells} cells)" for r in D.itertuples()),
         "all cells: share CONTRASTS among cells of outputs with the operation vs without"],
        ["contrasts_by_operation_new", "; ".join(f"{r.operation} {r.contrasts_share_with:.3f} vs {r.contrasts_share_without:.3f} (p {r.p_contrasts:.3f}; BH {r.p_contrasts_bh:.3f}; {r.cells} cells)" for r in Dn.itertuples()),
         "new cells only (out of sample)"],
        ["supports_by_operation", "; ".join(f"{r.operation} {r.supports_share_with:.3f} vs {r.supports_share_without:.3f} (p {r.p_supports:.3f})" for r in D.itertuples()), "share SUPPORTS, all cells"],
        ["identity_outputs", int(di.loc["identity", "outputs"]), f"of which identity only: {len(only_id)}; identity cells by role: " + "; ".join(f"{k} {v}" for k, v in with_id.role.value_counts().items())],
        ["identity_new", int(dni.loc["identity", "outputs"]), "identity outputs since 2026-12-21; cells by role: " + ("; ".join(f"{k} {v}" for k, v in with_idn.role.value_counts().items()) or "none")],
        ["identity_contrasts", int((with_id.role == "CONTRASTS").sum()), f"CONTRASTS cells from outputs taking the identity vantage, all cells (new: {int((with_idn.role == 'CONTRASTS').sum())})"],
        ["bh_below_05", int((D.p_contrasts_bh < 0.05).sum() + (D.p_supports_bh < 0.05).sum()), "; ".join(f"{r.operation}" for r in D[(D.p_contrasts_bh < 0.05) | (D.p_supports_bh < 0.05)].itertuples()) or "none"],
        ["bh_below_05_new", int((Dn.p_contrasts_bh < 0.05).sum() + (Dn.p_supports_bh < 0.05).sum()), "; ".join(f"{r.operation}" for r in Dn[(Dn.p_contrasts_bh < 0.05) | (Dn.p_supports_bh < 0.05)].itertuples()) or "none"],
    ])

    # ---- visual: per operation, share CONTRASTS with (diamond) vs without (open circle), cluster-permutation 95% band; two panels (all / new)
    lc.setup_plot()
    fig, axes = plt.subplots(2, 1, figsize=(11, 8.6))
    for ax, DD, ttl in [(axes[0], D, f"All cells through 2026-12-24 ({len(K)} cells, {len(outs)} outputs)"),
                        (axes[1], Dn, f"Out of sample: cells first produced 2026-12-21 to -24 ({len(Kn)} cells, {len(outs_n)} outputs)")]:
        for k, r in enumerate(DD.itertuples()):
            ax.plot([r.null_contrasts_share_lo, r.null_contrasts_share_hi], [k, k], color=lc.GRID, lw=8, solid_capstyle="butt", zorder=1)
            ax.scatter(r.contrasts_share_without, k, marker="o", facecolors="white", edgecolors=lc.MUTED, s=60, lw=1.3, zorder=2)
            ax.scatter(r.contrasts_share_with, k, marker="D", color=lc.C2 if r.operation != "identity" else lc.C1, edgecolors=lc.INK, s=70, lw=0.6, zorder=3)
            ax.text(max(r.contrasts_share_with, r.null_contrasts_share_hi) + 0.015, k, f"{r.contrasts_share_with:.2f} vs {r.contrasts_share_without:.2f} · p {r.p_contrasts:.3f} · {r.cells} cells", va="center", fontsize=8)
        ax.set_yticks(range(len(DD)))
        ax.set_yticklabels([f"{r.operation} ({r.outputs} outputs)" for r in DD.itertuples()], fontsize=9)
        ax.set_ylim(len(DD) - 0.5, -0.6)
        ax.set_xlim(-0.02, 0.7)
        ax.set_title(ttl, loc="left", fontsize=9.5)
    axes[1].set_xlabel("share of the lab's evidence cells that CONTRAST (limit) the reading they bear on")
    fig.suptitle("Does turning the view find the limits of a reading more often than the vendor's own view does? (re-read four runs on, through 2026-12-24)", x=0.01, ha="left", fontsize=10.5)
    axes[0].scatter([], [], marker="D", color=lc.C2, edgecolors=lc.INK, label="outputs that take the operation")
    axes[0].scatter([], [], marker="o", facecolors="white", edgecolors=lc.MUTED, label="outputs that do not")
    axes[0].plot([], [], color=lc.GRID, lw=8, label="95% of shuffles (operations permuted across outputs)")
    axes[0].legend(loc="upper left", bbox_to_anchor=(1.01, 1.0), fontsize=8, frameon=False)
    lc.footer(fig, f"{OID} · LM22 cluster permutation test, unchanged from L20261216-09 / L20261221-09 (operations shuffled across outputs, each output's cells kept together; {DRAWS} draws; BH over five "
                   "operations) · cells of the LM04 meta-matrix through 2026-12-24, roles authored by the lab (INFERRED) · an output with several operations counts under each · "
                   "a reading about the lab's evidence, not decision-makers", y=0.0)
    fig.tight_layout(rect=(0, 0.03, 1, 0.95))
    lc.save(fig, f"{OID}_vantage.svg")
    print(pd.concat([D, Dn]).to_string())


if __name__ == "__main__":
    main()
