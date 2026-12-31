#!/usr/bin/env python3
"""L20261230-01 — BY03 partial pooling across groups, translated to a third gate as a REPLICATION NAMED IN ADVANCE: PT107 reads that where
industries differ, the public sector is served worse (Agree → Case, 2026-12-28) and, translated to the door, harder to reach (Access, held
narrowly on 2026-12-29: 5 of 9 readings with spread beyond sampling, none beyond BH). On 2026-12-29 the next reading was fixed in advance
('Where to look next', report of 2026-12-29): the same BY03 design on the Baseline answers (Q1, Q2), with the prediction 'public sector below
the pooled mean in more than half the readings where tau > 0'; if it fails, PT107 should go back to candidate under the cooling-off proposal.

Design (stated before results; the pooling function and industry set carried unchanged from L20261229-01, commit a711d62):
readings = Q1_1 … Q1_10 (share choosing each quality as one that makes a vendor a strategic, value-added provider; several answers; 'Other'
Q1_11 left out) and Q2 (does the firm spend more with strategic providers) at two cuts ('Yes, significantly more'; any 'Yes … more') — 12
readings. Groups: finance and insurance 60, manufacturing and high tech 97, public sector 26, retail and wholesale trade 33, services 60,
utilities and telecommunications 29; media, entertainment and leisure (14) shown raw, never pooled or compared (R05). Per reading: counts
round(share × base); DerSimonian & Laird (1986) tau² on the share scale; each industry pulled toward the weighted mean by B = v / (v + tau²);
heterogeneity Q on 5 df, BH across the 12 readings.
Prediction fixed on 2026-12-29 (before today's results), applied literally:
    P1 (PT107 translated to Baseline): among readings with tau > 0, the public sector's pooled share sits below the pooled mean in more than half.
Orientation (stated, INFERRED): at Baseline 'below the mean' means fewer in the public sector name the quality or report spending more with
strategic providers; whether that is 'served worse' is a reading, not a measurement — the fixed prediction is tested as written.
Rules: one item and one cut per reading (R01); industry groups do not overlap (R06); groups n >= 25 (R05); groups, not people (R07). No
respondent is given a role level or stakeholder type. The study date is not used.
Writes outputs/L20261230-01_pooling.csv, _cells.csv, _industries.csv, _baseline.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-30/scripts/L01_by03_the_vertical_key_at_baseline.py
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261230-01"
Q1_COMBO = "BY03:" + "+".join(f"Q1_{i}" for i in range(1, 12))
CUTS = {"chosen": None, "Yes, significantly more": [1], "Yes, more (any)": [1, 2, 3]}


def readings():
    return [(f"Q1_{i}", "chosen") for i in range(1, 11)] + [("Q2", "Yes, significantly more"), ("Q2", "Yes, more (any)")]


def pool(x, n):
    """Carried unchanged from L20261229-01 (and L20261228-05, L20261218-04, L20261209-05): DerSimonian–Laird tau² on the share scale and the
    shrinkage of each group toward the weighted mean."""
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
    from scipy.stats import chi2
    gp, coh, qm = lc.gate_profile(), lc.cohorts(), lc.question_map()
    valid = set(lc.rd("06_visualization/inventory/valid.csv").combo_id)
    assert Q1_COMBO in valid and "BY03:Q2" in valid
    ind = [c for c in coh.index if coh.loc[c, "dimension_id"] == "D-INDUSTRY7"]
    use = sorted(c for c in ind if lc.usable(c, coh))
    small = sorted(c for c in ind if not lc.usable(c, coh))
    assert len(use) == 6
    pub = [c for c in use if "PUBLIC" in c][0]
    rows, rr = [], []
    for it, cut in readings():
        o = CUTS[cut]
        kn = [lc.k_of(gp, it, c, o) for c in use]
        x, n = [k for k, _ in kn], [m for _, m in kn]
        mw, Q, tau2, out = pool(x, n)
        rr.append({"item": it, "label": lc.short(lc.item_text(it, qm) if it != "Q2" else "spends more with strategic providers", 60), "cut": cut,
                   "pooled_mean": round(mw, 4), "Q": round(Q, 3), "df": len(use) - 1, "p_heterogeneity": round(float(chi2.sf(Q, len(use) - 1)), 5),
                   "tau": round(math.sqrt(tau2), 4), "raw_range": round(max(xi / ni for xi, ni in zip(x, n)) - min(xi / ni for xi, ni in zip(x, n)), 4),
                   "public_raw": round(x[use.index(pub)] / n[use.index(pub)], 4), "public_pooled": round(out[use.index(pub)][2], 4),
                   "combo_id": Q1_COMBO if it.startswith("Q1_") else "BY03:Q2"})
        for c, xi, ni, (pi, B, th) in zip(use, x, n, out):
            rows.append({"item": it, "cut": cut, "cohort": c, "industry": coh.loc[c, "label"], "n": ni, "x_reconstructed": xi, "raw_share": round(pi, 4),
                         "shrinkage_B": round(B, 4), "pooled_share": round(th, 4), "pooled_mean": round(mw, 4), "compared": True})
        for c in small:
            k, m = lc.k_of(gp, it, c, o)
            rows.append({"item": it, "cut": cut, "cohort": c, "industry": coh.loc[c, "label"], "n": m, "x_reconstructed": k, "raw_share": round(k / m, 4),
                         "shrinkage_B": float("nan"), "pooled_share": float("nan"), "pooled_mean": round(mw, 4), "compared": False})
    R = pd.DataFrame(rr)
    R["p_bh"] = np.round(lc.bh(R.p_heterogeneity.values), 5)
    R["public_side"] = np.where(R.tau == 0, "at the mean (tau 0)", np.where(R.public_pooled < R.pooled_mean - 1e-12, "below the mean", "above the mean"))
    lc.write_csv(R, f"{OID}_pooling.csv")
    D = pd.DataFrame(rows)
    D["raw_minus_mean"] = (D.raw_share - D.pooled_mean).round(4)
    D["above_mean"] = D.compared & (D.pooled_share > D.pooled_mean + 1e-12)
    D["below_mean"] = D.compared & (D.pooled_share < D.pooled_mean - 1e-12)
    D.to_csv(lc.OUT / f"{OID}_cells.csv", index=False, lineterminator="\n")
    I = (D[D.compared].groupby(["cohort", "industry"]).agg(n=("n", "median"), readings=("item", "size"), above=("above_mean", "sum"), below=("below_mean", "sum"),
                                                           raw_above=("raw_minus_mean", lambda s: int((s > 0).sum())), median_raw_minus_mean=("raw_minus_mean", "median"))
         .reset_index())
    I["median_raw_minus_mean"] = I.median_raw_minus_mean.round(4)
    lc.write_csv(I, f"{OID}_industries.csv")
    pos = R[R.tau > 0]
    pub_below = int((pos.public_side == "below the mean").sum())
    p1 = "held" if len(pos) and pub_below > len(pos) / 2 else ("not testable (no reading with tau > 0)" if not len(pos) else "not held")
    pr = I[I.cohort == pub].iloc[0]
    lc.write_summary(OID, [
        ["readings", len(R), "12 Baseline readings (Q1_1 … Q1_10 chosen; Q2 at two cuts) × 6 industries n >= 25 (media 14 shown raw, not compared)"],
        ["tau_positive", len(pos), "; ".join(f"{r.item} {r.cut[:22]} τ {r.tau:.3f}" for r in pos.itertuples()) or "none"],
        ["share_tau_positive", round(len(pos) / len(R), 4), "share of readings with spread beyond sampling (2026-12-28 room: 16 of 42 = 0.381; 2026-12-29 door: 9 of 22 = 0.409)"],
        ["p1_public_sector", p1, f"P1 (fixed 2026-12-29): public sector pooled below the mean in {pub_below} of {len(pos)} readings with tau > 0"],
        ["public_sector_raw", f"above {int(pr.raw_above)} of {int(pr.readings)}; median raw minus mean {pr.median_raw_minus_mean:+.3f}", f"public sector (n {int(pr.n)}), raw shares against the pooled mean, all 12 readings"],
        ["heterogeneity", f"p < 0.05: {int((R.p_heterogeneity < 0.05).sum())}; beyond BH: {int((R.p_bh < 0.05).sum())}",
         "; ".join(f"{r.item} {r.cut[:22]} Q {r.Q:.1f} (p {r.p_heterogeneity:.4f}, BH {r.p_bh:.4f})" for r in R[R.p_heterogeneity < 0.05].itertuples()) or "none"],
        ["ranges", f"raw median {R.raw_range.median():.3f}", "median over 12 of the spread between the highest and lowest industry (raw)"],
        ["industries", "; ".join(f"{r.industry}: raw above {r.raw_above}/{r.readings} (median {r.median_raw_minus_mean:+.3f}); pooled above {r.above} / below {r.below}"
                                 for r in I.sort_values(["median_raw_minus_mean", "industry"], ascending=[False, True]).itertuples()),
         "raw share above the pooled mean (of 12) and median raw minus mean; pooled above / below where tau > 0"],
        ["public_where_spread", "; ".join(f"{r.item} {r.cut[:16]}: public {r.public_raw:.2f} raw → {r.public_pooled:.2f} pooled vs mean {r.pooled_mean:.2f}" for r in pos.itertuples()) or "none",
         "the readings that decide P1"],
        ["small_group", "; ".join(coh.loc[c, "label"] for c in small), "shown raw only (R05)"],
    ])

    # ---- visual: per reading, raw (open) and pooled (filled) shares of the six industries centred on the pooled mean; public sector drawn large
    lc.setup_plot()
    fig, ax = plt.subplots(figsize=(14, 6.6))
    mk = dict(zip(use, ["o", "s", "D", "^", "v", "P"]))
    for y, r in R.iterrows():
        d = D[(D["item"] == r["item"]) & (D.cut == r.cut) & D.compared]
        for c in d.itertuples():
            big = c.cohort == pub
            ax.scatter(c.raw_share - r.pooled_mean, y, marker=mk[c.cohort], s=70 if big else 24, facecolor="white", edgecolor=lc.C2 if big else lc.MUTED, lw=1.2 if big else 0.7, zorder=2)
            ax.scatter(c.pooled_share - r.pooled_mean, y, marker=mk[c.cohort], s=70 if big else 28, color=lc.C2 if big else lc.C1, zorder=3)
        ax.text(0.36, y, f"τ {r.tau:.3f} · Q p {r.p_heterogeneity:.3f}" + (" · BH<0.05" if r.p_bh < 0.05 else ""), va="center", fontsize=7, fontweight="bold" if r.tau > 0 else "normal")
    ax.axvline(0, color=lc.INK, lw=0.8, ls="--")
    ax.axhline(9.5, color=lc.INK, lw=0.5, ls=":")
    ax.set_yticks(range(len(R)))
    ax.set_yticklabels([f"{r['item']} · {lc.short(r.label, 44)}" + ("" if r.cut == "chosen" else f" · {r.cut}") for _, r in R.iterrows()], fontsize=7.4)
    ax.set_ylim(len(R) - 0.5, -0.6)
    ax.set_xlim(-0.4, 0.55)
    ax.set_xlabel("share minus the pooled mean of the six industries (open = raw; filled = partially pooled; > 0 = more name it / spend more)")
    hd = [plt.Line2D([], [], marker=mk[c], ls="", color=lc.C2 if c == pub else lc.C1, markersize=9 if c == pub else 6, label=lc.short(coh.loc[c, "label"], 30)) for c in use]
    hd.append(plt.Line2D([], [], marker="o", ls="", markerfacecolor="white", markeredgecolor=lc.MUTED, label="raw (before pooling)"))
    ax.legend(handles=hd, fontsize=7.4, frameon=False, loc="lower center", ncol=4, bbox_to_anchor=(0.45, -0.24))
    ax.set_title("At Baseline: do industries differ in what makes a vendor strategic — and is the public sector (large marker) below the mean? (bold τ = spread beyond sampling)",
                 loc="left", fontsize=10)
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    lc.footer(fig, f"{OID} · BY03 partial pooling (DerSimonian & Laird 1986; Gelman et al. 2013, ch. 5), function carried unchanged from L20261229-01 · replication of PT107 "
              "named in advance on 2026-12-29 (P1 fixed then) · six industries n >= 25; media (14) not compared (R05) · counts round(share × base) · groups, not people (R07)", y=0.01)
    lc.save(fig, f"{OID}_baseline.svg")
    print(open(lc.OUT / f"{OID}_summary.csv").read())


if __name__ == "__main__":
    main()
