#!/usr/bin/env python3
"""L20270101-09 — BY03 partial pooling across groups, along the line from companies that sell to consumers to companies that sell to
businesses, translated from the door (why a meeting was taken, Q7) to the exit (why a purchase was pulled back, Q15): once sampling noise is
taken out, do decision-makers whose own companies are business vendors take meetings and walk away for other reasons?

Why (inversion; translation): a vendor's playbook is written by people who sell to businesses. Decision-makers whose companies sell mostly or
exclusively to businesses run such playbooks themselves. If their reasons to open the door or to leave differ from those of decision-makers
whose companies sell to consumers, the vendor's own experience of the buyer's side is not the buyer's; if not, it is (PT28, candidate).
The sells-to line has been used once before (L20261231-09, the door's channels and referrals, as two pooled groups); not on Q7 or Q15, and
never with its five groups kept apart.
Design (stated before results): groups = the five sells-to groups (exclusively consumers 28; mostly consumers 71; roughly equally 112; mostly
businesses 64; exclusively businesses 44), all n >= 25. Readings: Q7_1–7 (reasons to take an appointment) and Q15_1–6 (reasons a purchase was
pulled back), 'Other' and 'Don't know' left out (VERBATIM labels in question_map.csv). For each reading: counts reconstructed round(share × base);
between-group variance tau² by the DerSimonian & Laird (1986) moment estimator on the share scale and each group's share pulled toward the
weighted mean by B = v / (v + tau²) (BY03; Gelman et al. 2013, ch. 5) — function carried unchanged from L20261228-05 (which carried it from
L20261218-04 and L20261209-05); heterogeneity Q against chi-square on 4 df; BH across the 13 readings. Order along the line reported as the
Spearman correlation of the five raw shares with the line position (descriptive, five points).
Prediction (fixed today, before results; a prediction of difference): P1 Q7_7 'I had a compelling conversation with the sales person who
scheduled the meeting' — the salesperson's craft — moves decision-makers at companies selling exclusively to businesses less than the rest:
their pooled share below the pooled mean (which requires tau > 0).
Rules: one item per reading (R01); sells-to groups do not overlap (R06); all n >= 25 (R05); groups, not people (R07). No respondent is given a
role level or stakeholder type. The study date is not used.
Writes outputs/L20270101-09_pooling.csv, _cells.csv, _sellsto.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2027-01-01/scripts/L09_by03_vendors_as_customers_door_and_exit.py
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20270101-09"
READS = [(f"Q7_{i}", "Access") for i in range(1, 8)] + [(f"Q15_{i}", "Case") for i in range(1, 7)]
COMBO = {"Q7": "BY03:Q7_1+Q7_2+Q7_3+Q7_4+Q7_5+Q7_6+Q7_7+Q7_8", "Q15": "BY03:Q15_1+Q15_2+Q15_3+Q15_4+Q15_5+Q15_6+Q15_7+Q15_8"}


def pool(x, n):
    """Carried unchanged from L20261228-05 (and L20261218-04, L20261209-05): DerSimonian–Laird tau² on the share scale and the shrinkage of each
    group toward the weighted mean."""
    p = [xi / ni for xi, ni in zip(x, n)]
    m = sum(x) / sum(n)
    v = [m * (1 - m) / ni for ni in n]
    w = [1 / vi for vi in v]
    mw = sum(wi * pi for wi, pi in zip(w, p)) / sum(w)
    Q = sum(wi * (pi - mw) ** 2 for wi, pi in zip(w, p))
    k = len(x)
    tau2 = max(0.0, (Q - (k - 1)) / (sum(w) - sum(wi * wi for wi in w) / sum(w)))
    out = []
    for pi, vi in zip(p, v):
        B = 1.0 if tau2 == 0 else vi / (vi + tau2)
        out.append((pi, B, B * mw + (1 - B) * pi))
    return mw, Q, tau2, out


def main():
    from scipy.stats import chi2, spearmanr
    gp, coh, qm = lc.gate_profile(), lc.cohorts(), lc.question_map()
    valid = set(lc.rd("06_visualization/inventory/valid.csv").combo_id)
    G = lc.ORDERED["D-SELLSTO"]
    assert all(lc.usable(g, coh) for g in G)
    rr, cells = [], []
    for it, gate in READS:
        combo = COMBO[it.split("_")[0]]
        assert combo in valid
        kn = [lc.k_of(gp, it, g) for g in G]
        x, n = [k for k, _ in kn], [m for _, m in kn]
        mw, Q, tau2, out = pool(x, n)
        raw = [xi / ni for xi, ni in zip(x, n)]
        rho = spearmanr(range(len(G)), raw).correlation
        rr.append({"item": it, "gate": gate, "label": lc.item_text(it, qm), "pooled_mean": round(mw, 4), "Q": round(Q, 3), "df": len(G) - 1,
                   "p_heterogeneity": round(float(chi2.sf(Q, len(G) - 1)), 6), "tau": round(math.sqrt(tau2), 4),
                   "raw_range": round(max(raw) - min(raw), 4), "spearman_line": round(float(rho), 3), "combo_id": combo})
        for g, xi, ni, (pi, B, th) in zip(G, x, n, out):
            cells.append({"item": it, "gate": gate, "cohort": g, "group": coh.loc[g, "label"], "n": ni, "x_reconstructed": xi, "raw_share": round(pi, 4),
                          "shrinkage_B": round(B, 4), "pooled_share": round(th, 4), "pooled_mean": round(mw, 4)})
    R = pd.DataFrame(rr)
    R["p_bh"] = np.round(lc.bh(R.p_heterogeneity.values), 6)
    lc.write_csv(R, f"{OID}_pooling.csv")
    C = pd.DataFrame(cells)
    lc.write_csv(C, f"{OID}_cells.csv")
    r7 = R[R["item"] == "Q7_7"].iloc[0]
    c7 = C[(C["item"] == "Q7_7") & (C.cohort == "C-SELLSTO-EXCLUSIVELY-BUSINESSES")].iloc[0]
    p1 = "held" if (r7.tau > 0 and c7.pooled_share < c7.pooled_mean - 1e-12) else ("direction only" if c7.raw_share < c7.pooled_mean else "not held")
    pos = R[R.tau > 0]
    lc.write_summary(OID, [
        ["groups", "; ".join(f"{coh.loc[g, 'label']} {coh.loc[g, 'n_i']}" for g in G), "sells-to groups (S11), consumers → businesses, all n >= 25"],
        ["readings", len(R), "Q7_1–7 (Access) and Q15_1–6 (Case)"],
        ["p1_q7_7_exclusively_businesses", p1, f"P1 (fixed today): Q7_7 — exclusively businesses raw {c7.raw_share:.2f}, pooled {c7.pooled_share:.2f} against the pooled mean "
                                               f"{c7.pooled_mean:.2f}; tau {r7.tau:.3f}; Q p {r7.p_heterogeneity:.4f}"],
        ["tau_positive", f"{len(pos)} of {len(R)}", "; ".join(f"{r.item} τ {r.tau:.3f} (Q p {r.p_heterogeneity:.4f}, BH {r.p_bh:.4f})" for r in pos.itertuples()) or "none"],
        ["beyond_bh", f"{int((R.p_bh < 0.05).sum())} of {len(R)}", "; ".join(f"{r.item} {lc.short(r.label, 40)}" for r in R[R.p_bh < 0.05].itertuples()) or "none"],
        ["by_gate", "; ".join(f"{g}: tau > 0 {int((pos.gate == g).sum())}/{int((R.gate == g).sum())}" for g in ["Access", "Case"]), "readings with spread beyond sampling, by gate"],
        ["order_along_line", "; ".join(f"{r.item} ρ {r.spearman_line:+.2f}" for r in R.itertuples()), "Spearman of the five raw shares with the line position (descriptive)"],
        ["ranges", f"raw median {R.raw_range.median():.3f}; max {R.raw_range.max():.3f} ({R.loc[R.raw_range.idxmax(), 'item']})", "spread between the highest and lowest group, raw"],
    ])

    # ---- visual: per reading, the five raw shares (open, line position by marker) and pooled (filled), centred on the pooled mean
    lc.setup_plot()
    fig, ax = plt.subplots(figsize=(12.5, 7.6))
    mk = dict(zip(G, ["o", "s", "D", "^", "v"]))
    for y, r in R.iterrows():
        d = C[C["item"] == r["item"]]
        for c in d.itertuples():
            ax.scatter(c.raw_share - r.pooled_mean, y, marker=mk[c.cohort], s=30, facecolor="white", edgecolor=lc.MUTED, lw=0.8, zorder=2)
            ax.scatter(c.pooled_share - r.pooled_mean, y, marker=mk[c.cohort], s=34, color=lc.C1, zorder=3)
        ax.text(0.27, y, f"mean {r.pooled_mean:.2f} · τ {r.tau:.3f} · Q p {r.p_heterogeneity:.3f}" + (" · BH *" if r.p_bh < 0.05 else ""), va="center", fontsize=7.2,
                fontweight="bold" if r.tau > 0 else "normal")
    ax.axvline(0, color=lc.INK, lw=0.8, ls="--")
    ax.axhline(6.5, color=lc.MUTED, lw=0.6, ls=":")
    ax.set_yticks(range(len(R)))
    ax.set_yticklabels([f"{r.gate} · {r['item']} {lc.short(r.label, 44)}" for _, r in R.iterrows()], fontsize=7.6)
    ax.set_ylim(len(R) - 0.5, -0.6)
    ax.set_xlim(-0.3, 0.52)
    ax.set_xlabel("share minus the pooled mean (open = raw, filled = partially pooled)")
    for g in G:
        ax.scatter([], [], marker=mk[g], facecolor="white", edgecolor=lc.INK, label=lc.short(coh.loc[g, "label"], 30))
    ax.legend(frameon=False, fontsize=7.5, loc="upper center", bbox_to_anchor=(0.45, -0.08), ncol=5, title="sells to (marker)", title_fontsize=7.5)
    fig.suptitle(f"Do decision-makers whose companies are business vendors open and leave for other reasons? Spread beyond sampling in {len(pos)} of {len(R)} readings",
                 x=0.01, ha="left", fontsize=10.5)
    lc.footer(fig, f"{OID} · BY03 partial pooling (DerSimonian–Laird τ², shrinkage toward the weighted mean) across the five sells-to groups · Q7 above the dotted line, "
              "Q15 below · BH across 13 · counts reconstructed as share × base · groups, not people (R07) · readings INFERRED", y=-0.06)
    lc.save(fig, f"{OID}_sellsto.svg")


if __name__ == "__main__":
    main()
