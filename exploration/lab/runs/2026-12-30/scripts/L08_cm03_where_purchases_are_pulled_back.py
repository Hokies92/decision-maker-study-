#!/usr/bin/env python3
"""L20261230-08 — CM03 principal components of cohort profiles on the reasons a purchase was pulled back (Q15): one map of the 39 kinds of
decision-maker. Is there a main line along which the kinds of decision-maker differ in why they walked away — and does it run between the
vendor's side and the inside of the decision-maker's own company?

Why this vantage (holistic; rotation across every segment line at once): a vendor's loss review codes each lost deal by one reason (lexicon L26
win/loss analysis) and reads segments one key at a time. Q15 asks decision-makers for every reason that applied. Read as a profile across all
six reasons, every segment key at once, the map shows whether a structure exists at all before any segment is compared. Earlier readings of
Q15 were one group or one reason at a time (DC01 2026-12-04, -12, -16; BY02 2026-12-29; CM02 clustering 2026-12-17).
Method: CM03 (register; Jolliffe 2002): groups × reasons matrix of shares choosing each reason, Q15_1 'I pursued the opportunity with a
different vendor.', Q15_2 'I could not envision how the value would be delivered.', Q15_3 'It became too risky of a purchase.', Q15_4 'Others
internally got involved and the effort to keep the momentum became too great.', Q15_5 'I struggled to get others on board internally.', Q15_6 'I
didn't have a clear path in my mind on who I'd delegate this assignment to for successful execution.' (VERBATIM; 'Other' and 'Don't know' left
out); columns centred, not scaled (shares share one unit); SVD. Null for the structure (sampling alone): 999 parametric draws in which every
group's share of every reason is Binomial(n_group, all-319 share) / n_group, seed 20261230 — the eigenvalues a map of pure sampling noise would
give; observed eigenvalue 1 and 2 against the null's 95th percentile. Descriptive read-outs: loadings; per dimension, the share of PC1 variance
between its groups (eta², descriptive — groups overlap across dimensions).
Classes fixed before results (INFERRED): the vendor's side = Q15_1, Q15_2, Q15_3; inside the decision-maker's company = Q15_4, Q15_5, Q15_6.
Predictions fixed before results: P1 (PT62, segments do not form types by why decisions stall): eigenvalue 1 is not beyond the sampling null's
95th percentile. P2 (PT04, the internal stall): PC1's loadings split by class — the three vendor-side reasons on one side, the three internal
reasons on the other.
Rules: one question's items only (R01, R11); several answers are separate yes/no fields, so the profile is not a partition (R03 respected:
no composition method); groups n >= 25 (R05); groups overlap across dimensions — the map describes groups, not people (R07). No respondent is
given a role level or stakeholder type. The study date is not used.
Writes outputs/L20261230-08_scores.csv, _loadings.csv, _eigen.csv, _map.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-30/scripts/L08_cm03_where_purchases_are_pulled_back.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261230-08"
SEED, DRAWS = 20261230, 999
ITEMS = [f"Q15_{i}" for i in range(1, 7)]
VENDOR, INSIDE = ["Q15_1", "Q15_2", "Q15_3"], ["Q15_4", "Q15_5", "Q15_6"]
SHORT = {"Q15_1": "went with a different vendor", "Q15_2": "could not envision the value", "Q15_3": "too risky", "Q15_4": "others got involved; momentum lost",
         "Q15_5": "could not get others on board", "Q15_6": "no one to delegate execution to"}
COMBO = "CM03:" + "+".join(f"Q15_{i}" for i in range(1, 9))


def eig(M):
    Z = M - M.mean(0)
    U, s, Vt = np.linalg.svd(Z, full_matrices=False)
    return s ** 2 / (M.shape[0] - 1), U * s, Vt


def main():
    gp, coh = lc.gate_profile(), lc.cohorts()
    valid = set(lc.rd("06_visualization/inventory/valid.csv").combo_id)
    assert COMBO in valid
    groups = lc.groups39(coh)
    rng = np.random.default_rng(SEED)
    n = np.array([lc.base_n(gp, "Q15_1", g) for g in groups])
    M = np.array([[lc.sel_share(gp, it, g) for it in ITEMS] for g in groups])
    pall = np.array([lc.sel_share(gp, it, lc.ALL) for it in ITEMS])
    ev, F, Vt = eig(M)
    # orient PC1 so that 'went with a different vendor' loads positive (orientation fixed, not read from results)
    for k in range(Vt.shape[0]):
        if Vt[k, 0] < 0:
            Vt[k] *= -1
            F[:, k] *= -1
    nul = np.array([eig(rng.binomial(n[:, None], pall[None, :], size=M.shape) / n[:, None])[0][:3] for _ in range(DRAWS)])
    E = pd.DataFrame({"component": [1, 2, 3, 4, 5, 6], "eigenvalue": np.round(ev, 6), "share_of_variance": np.round(ev / ev.sum(), 4),
                      "null_p95": [round(float(np.quantile(nul[:, k], 0.95)), 6) if k < 3 else float("nan") for k in range(6)],
                      "null_mean": [round(float(nul[:, k].mean()), 6) if k < 3 else float("nan") for k in range(6)],
                      "p_null": [round(float((1 + (nul[:, k] >= ev[k]).sum()) / (DRAWS + 1)), 5) if k < 3 else float("nan") for k in range(6)]})
    lc.write_csv(E, f"{OID}_eigen.csv")
    Ld = pd.DataFrame({"item": ITEMS, "reason": [SHORT[i] for i in ITEMS], "class_INFERRED": ["vendor's side" if i in VENDOR else "inside the company" for i in ITEMS],
                       "share_all319": np.round(pall, 4), "loading_pc1": np.round(Vt[0], 4), "loading_pc2": np.round(Vt[1], 4), "combo_id": COMBO})
    lc.write_csv(Ld, f"{OID}_loadings.csv")
    Sc = pd.DataFrame({"cohort": groups, "label": [lc.tagged(g, coh) for g in groups], "dimension": [coh.loc[g, "dimension_id"] for g in groups], "n": n,
                       **{f"share_{it}": np.round(M[:, j], 4) for j, it in enumerate(ITEMS)}, "pc1": np.round(F[:, 0], 4), "pc2": np.round(F[:, 1], 4), "combo_id": COMBO})
    lc.write_csv(Sc, f"{OID}_scores.csv")
    eta = []
    tot = ((Sc.pc1 - Sc.pc1.mean()) ** 2).sum()
    for d, s in Sc.groupby("dimension"):
        if len(s) < 2:
            continue
        eta.append((d, len(s), float(s.pc1.max() - s.pc1.min())))
    eta.sort(key=lambda t: -t[2])
    p1 = "held" if E.p_null.iloc[0] >= 0.05 else "not held"
    v_side = np.sign(Ld.set_index("item").loc[VENDOR].loading_pc1)
    i_side = np.sign(Ld.set_index("item").loc[INSIDE].loading_pc1)
    p2 = "held" if (len(set(v_side)) == 1 and len(set(i_side)) == 1 and v_side.iloc[0] != i_side.iloc[0]) else "not held"
    ext = Sc.sort_values("pc1")
    lc.write_summary(OID, [
        ["groups", len(groups), "39 groups n >= 25; six reasons (Q15_1 … Q15_6)"],
        ["eigen", "; ".join(f"PC{r.component} {r.share_of_variance:.2f}" for r in E.head(3).itertuples()), "share of between-group variance per component"],
        ["pc1_vs_null", f"λ1 {E.eigenvalue.iloc[0]:.5f} vs null 95th {E.null_p95.iloc[0]:.5f} (p {E.p_null.iloc[0]:.4f})", f"PC2 λ {E.eigenvalue.iloc[1]:.5f} vs null 95th {E.null_p95.iloc[1]:.5f} (p {E.p_null.iloc[1]:.4f})"],
        ["p1_no_structure", p1, "P1 (PT62): eigenvalue 1 not beyond the sampling null's 95th percentile"],
        ["p2_vendor_vs_inside", p2, "P2 (PT04): PC1 loadings — " + "; ".join(f"{r.reason} {r.loading_pc1:+.2f}" for r in Ld.itertuples())],
        ["pc2_loadings", "; ".join(f"{r.reason} {r.loading_pc2:+.2f}" for r in Ld.itertuples()), "PC2"],
        ["pc1_ends", f"low: {'; '.join(ext.head(3).label)} · high: {'; '.join(ext.tail(3).label[::-1])}", "groups at the two ends of PC1"],
        ["pc1_spread_by_dimension", "; ".join(f"{lc.DIM_TAG.get(d, d)} {r:.3f} ({k})" for d, k, r in eta), "range of PC1 scores among each dimension's groups (number of groups), descriptive"],
    ])

    # ---- visual: biplot — groups as markers by dimension with labels for the ends; reason loadings as arrows (scaled); variance and null in title
    lc.setup_plot()
    fig, (ax, axe) = plt.subplots(1, 2, figsize=(15.5, 8), gridspec_kw={"width_ratios": [1.7, 0.6]})
    dims = sorted(Sc.dimension.unique())
    mk = {d: m for d, m in zip(dims, "osD^vP<>*hX")}
    for d in dims:
        s = Sc[Sc.dimension == d]
        ax.scatter(s.pc1, s.pc2, marker=mk[d], s=38, facecolor="white", edgecolor=lc.C1, lw=1.1, label=lc.DIM_TAG.get(d, d), zorder=3)
    lab = pd.concat([ext.head(4), ext.tail(4), Sc.reindex(Sc.pc2.abs().sort_values(ascending=False).index).head(3)]).drop_duplicates("cohort")
    for r in lab.itertuples():
        ax.annotate(r.label, (r.pc1, r.pc2), xytext=(4, 3), textcoords="offset points", fontsize=7)
    sc = 0.8 * max(Sc.pc1.abs().max(), Sc.pc2.abs().max())
    for r in Ld.itertuples():
        ax.annotate("", xy=(r.loading_pc1 * sc, r.loading_pc2 * sc), xytext=(0, 0), arrowprops=dict(arrowstyle="->", color=lc.C2 if r.item in INSIDE else lc.C3, lw=1.4,
                                                                                                    ls="--" if r.item in INSIDE else "-"))
        ax.text(r.loading_pc1 * sc * 1.08, r.loading_pc2 * sc * 1.08, f"{r.item} {r.reason}", fontsize=7.2, color=lc.INK, ha="center")
    ax.axhline(0, color=lc.GRID, lw=0.6)
    ax.axvline(0, color=lc.GRID, lw=0.6)
    ax.set_xlabel(f"PC1 ({E.share_of_variance.iloc[0]:.0%} of between-group variance; λ1 vs sampling null p {E.p_null.iloc[0]:.3f})", fontsize=8.5)
    ax.set_ylabel(f"PC2 ({E.share_of_variance.iloc[1]:.0%}; p {E.p_null.iloc[1]:.3f})", fontsize=8.5)
    ax.legend(fontsize=7, frameon=False, ncol=3, loc="lower left", title="dimension (marker)", title_fontsize=7)
    ax.set_title("39 kinds of decision-maker by why they pulled back from a purchase (arrows: solid = vendor's side, dashed = inside the company)", loc="left", fontsize=9.5)
    ks = np.arange(1, 4)
    axe.bar(ks - 0.18, E.eigenvalue.head(3), width=0.36, color=lc.C1, label="observed")
    axe.bar(ks + 0.18, E.null_p95.head(3), width=0.36, color="white", edgecolor=lc.INK, hatch="//", label="sampling null, 95th pct")
    for k in range(3):
        axe.text(k + 1 - 0.18, E.eigenvalue.iloc[k], f"{E.eigenvalue.iloc[k] * 1000:.2f}", ha="center", va="bottom", fontsize=7)
        axe.text(k + 1 + 0.18, E.null_p95.iloc[k], f"{E.null_p95.iloc[k] * 1000:.2f}", ha="center", va="bottom", fontsize=7)
    axe.set_xticks(ks)
    axe.set_xticklabels([f"PC{k}" for k in ks])
    axe.set_ylabel("eigenvalue (shown × 1,000 on the bars)", fontsize=8)
    axe.legend(fontsize=7.5, frameon=False)
    axe.set_title("Structure vs sampling noise", loc="left", fontsize=9.5)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    lc.footer(fig, f"{OID} · CM03 principal components of cohort profiles (register; Jolliffe 2002) · centred shares · parametric binomial sampling null, 999 draws · "
              "classes of reasons INFERRED, fixed before results · markers by dimension, arrow style by class, never colour alone · groups, not people (R07)", y=0.01)
    lc.save(fig, f"{OID}_map.svg")
    print(open(lc.OUT / f"{OID}_summary.csv").read())


if __name__ == "__main__":
    main()
