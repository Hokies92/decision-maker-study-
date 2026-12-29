#!/usr/bin/env python3
"""L20261228-05 — BY03 partial pooling across groups, rotated to the vendor's vertical key: vendors organise salespeople by industry
('verticals'), assuming the customer's experience differs by industry. Once sampling noise is taken out, do the six industries with n >= 25
differ in what decision-makers receive from the meeting to the case — and which industry, if any, is better served?

Lead: the 42 receiving readings (L20261225-07 / L20261226-01; 21 items Agree → Case, two cut-points each, oriented so higher = the better
experience; orientation INFERRED, carried) have been read along level, function, decision stage and the ordered lines, not along industry.
Rotation: same readings, the industry line (D-INDUSTRY7).
Design (stated before results): groups = the six industry groups with n >= 25 (finance and insurance 60, manufacturing and high tech 97,
public sector 26, retail and wholesale trade 33, services 60, utilities and telecommunications 29); media, entertainment and leisure (14)
shown raw, never pooled or compared (R05). For each reading: counts reconstructed round(share × base); between-industry variance tau² by
the DerSimonian & Laird (1986) moment estimator on the share scale and each industry's share pulled toward the weighted mean by
B = v / (v + tau²) (BY03; Gelman et al. 2013, ch. 5) — function carried unchanged from L20261218-04 (commit on explore/lab-2026-12-18), which
carried it from L20261209-05; heterogeneity Q against chi-square on 5 df, BH across the 42 readings. Prediction from the vendor's vertical
key (stated before results): industries differ beyond sampling (tau > 0) in most of the 42 readings. Per industry: in how many readings its
pooled share is above the pooled mean (the better side).
Rules: one item and one cut per reading (R01); industry groups do not overlap (R06); groups n >= 25 (R05); groups, not people (R07). No
respondent is given a role level or stakeholder type. The study date is not used.
Writes outputs/L20261228-05_pooling.csv, _industries.csv, _vertical.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-28/scripts/L05_by03_the_vertical_key.py
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261228-05"
SPECS = "exploration/lab/runs/2026-12-28/inputs/from_2026-12-26/L20261226-01_specs.csv"
CUTOPTS = {  # carried unchanged from L20261227-03 (orientation INFERRED, carried)
    "Frequently": [4], "Frequently or occasionally": [3, 4], "Agree or strongly agree": [3, 4], "Strongly agree": [4],
    "Disagree or strongly disagree (item against the material)": [1, 2], "Strongly disagree (item against the material)": [1],
    "options 3–5": [3, 4, 5], "options 4–5": [4, 5], "options 1–3": [1, 2, 3], "options 1–2": [1, 2]}
Q8 = "+".join(f"Q8_{i}" for i in range(1, 8))


def combo(it, cut):
    if it.startswith("Q8_"):
        return "BY03:" + "+".join(f"Q8_{i}__{'topbox' if cut == 'Frequently' else 'top2'}" for i in range(1, 8))
    if it.startswith("Q12_"):
        return "BY03:" + "+".join(f"Q12_{i}" for i in range(1, 10))
    return f"BY03:{it}"


def pool(x, n):
    """Carried unchanged from L20261218-04 (and L20261209-05): DerSimonian–Laird tau² on the share scale and the shrinkage of each group
    toward the weighted mean."""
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
    gp, coh = lc.gate_profile(), lc.cohorts()
    valid = set(lc.rd("06_visualization/inventory/valid.csv").combo_id)
    sp = lc.rd(SPECS)
    reads = list(dict.fromkeys(zip(sp["item"], sp.gate, sp.cut)))
    assert len(reads) == 42
    ind = [c for c in coh.index if coh.loc[c, "dimension_id"] == "D-INDUSTRY7"]
    use = sorted(c for c in ind if lc.usable(c, coh))
    small = sorted(c for c in ind if not lc.usable(c, coh))
    assert len(use) == 6
    rows, rr = [], []
    for it, gate, cut in reads:
        o = CUTOPTS[cut]
        assert combo(it, cut) in valid, combo(it, cut)
        kn = [lc.k_of(gp, it, c, o) for c in use]
        x, n = [k for k, _ in kn], [m for _, m in kn]
        mw, Q, tau2, out = pool(x, n)
        p = float(chi2.sf(Q, len(use) - 1))
        rr.append({"item": it, "gate": gate, "cut": cut, "pooled_mean": round(mw, 4), "Q": round(Q, 3), "df": len(use) - 1, "p_heterogeneity": round(p, 5),
                   "tau": round(math.sqrt(tau2), 4), "raw_range": round(max(xi / ni for xi, ni in zip(x, n)) - min(xi / ni for xi, ni in zip(x, n)), 4),
                   "pooled_range": round(max(t for _, _, t in out) - min(t for _, _, t in out), 4), "combo_id": combo(it, cut)})
        for c, xi, ni, (pi, B, th) in zip(use, x, n, out):
            rows.append({"item": it, "gate": gate, "cut": cut, "cohort": c, "industry": coh.loc[c, "label"], "n": ni, "x_reconstructed": xi, "raw_share": round(pi, 4),
                         "shrinkage_B": round(B, 4), "pooled_share": round(th, 4), "pooled_mean": round(mw, 4), "above_mean": bool(th > mw + 1e-12), "compared": True})
        for c in small:
            k, m = lc.k_of(gp, it, c, o)
            rows.append({"item": it, "gate": gate, "cut": cut, "cohort": c, "industry": coh.loc[c, "label"], "n": m, "x_reconstructed": k, "raw_share": round(k / m, 4),
                         "shrinkage_B": float("nan"), "pooled_share": float("nan"), "pooled_mean": round(mw, 4), "above_mean": False, "compared": False})
    R = pd.DataFrame(rr)
    R["p_bh"] = np.round(lc.bh(R.p_heterogeneity.values), 5)
    lc.write_csv(R, f"{OID}_pooling.csv")
    D = pd.DataFrame(rows)
    D["below_mean"] = D.compared & (D.pooled_share < D.pooled_mean - 1e-12)
    D["raw_minus_mean"] = (D.raw_share - D.pooled_mean).round(4)
    I = (D[D.compared].groupby(["cohort", "industry"]).agg(n=("n", "median"), readings=("item", "size"), above=("above_mean", "sum"), below=("below_mean", "sum"),
                                                           raw_better=("raw_minus_mean", lambda s: int((s > 0).sum())), median_raw_minus_mean=("raw_minus_mean", "median"))
         .reset_index())
    I["share_above"] = (I.above / I.readings).round(3)
    I["median_raw_minus_mean"] = I.median_raw_minus_mean.round(4)
    pos = R[R.tau > 0]
    lc.write_csv(I, f"{OID}_industries.csv")
    D.to_csv(lc.OUT / f"{OID}_cells.csv", index=False, lineterminator="\n")
    pred = "held" if len(pos) > 21 else "not held"
    lc.write_summary(OID, [
        ["readings", len(R), "42 receiving readings × 6 industries n >= 25 (media 14 shown raw, not compared)"],
        ["tau_positive", len(pos), "; ".join(f"{r.item} {r.cut[:18]} τ {r.tau:.3f}" for r in pos.itertuples()) or "none"],
        ["tau_zero", int((R.tau == 0).sum()), "readings where the industries' spread is no larger than sampling gives"],
        ["prediction", pred, f"vendor's vertical key: tau > 0 in most of 42 — {len(pos)} of 42"],
        ["heterogeneity", f"p < 0.05: {int((R.p_heterogeneity < 0.05).sum())}; beyond BH: {int((R.p_bh < 0.05).sum())}",
         "; ".join(f"{r.item} {r.cut[:18]} Q {r.Q:.1f} (p {r.p_heterogeneity:.4f}, BH {r.p_bh:.4f})" for r in R[R.p_heterogeneity < 0.05].itertuples()) or "none"],
        ["ranges", f"raw median {R.raw_range.median():.3f}; pooled median {R.pooled_range.median():.3f}", "median over 42 of the spread between the highest and lowest industry, before and after pooling"],
        ["industries", "; ".join(f"{r.industry}: pooled above {r.above} / below {r.below}; raw on the better side {r.raw_better}/{r.readings} (median {r.median_raw_minus_mean:+.3f})" for r in I.assign(net=I.above - I.below).sort_values(['net', 'industry'], ascending=[False, True]).itertuples()),
         "pooled share above / below the pooled mean (where tau = 0 every industry equals the mean); raw share above the mean, of 42"],
        ["by_gate_tau_positive", "; ".join(f"{g} {int((pos.gate == g).sum())}/{int((R.gate == g).sum())}" for g in ["Agree", "Vision", "Case"]), "readings with tau > 0, by gate"],
        ["small_group", "; ".join(coh.loc[c, "label"] for c in small), "shown raw only (R05)"],
    ])

    # ---- visual: per reading, the six raw shares (open markers) and pooled shares (filled), centred on the pooled mean; tau > 0 rows marked
    lc.setup_plot()
    fig, ax = plt.subplots(figsize=(14, 13))
    mk = dict(zip(use, ["o", "s", "D", "^", "v", "P"]))
    for y, r in R.iterrows():
        d = D[(D["item"] == r["item"]) & (D.cut == r.cut) & D.compared]
        for c in d.itertuples():
            ax.scatter(c.raw_share - r.pooled_mean, y, marker=mk[c.cohort], s=26, facecolor="white", edgecolor=lc.MUTED, lw=0.7, zorder=2)
            ax.scatter(c.pooled_share - r.pooled_mean, y, marker=mk[c.cohort], s=30, color=lc.C1, zorder=3)
        ax.text(0.33, y, f"τ {r.tau:.3f} · Q p {r.p_heterogeneity:.3f}" + (" · BH<0.05" if r.p_bh < 0.05 else ""), va="center", fontsize=6.6,
                fontweight="bold" if r.tau > 0 else "normal")
    ax.axvline(0, color=lc.INK, lw=0.8, ls="--")
    ax.set_yticks(range(len(R)))
    ax.set_yticklabels([f"{r.gate} · {r['item']} · {lc.short(r.cut, 30)}" for _, r in R.iterrows()], fontsize=7)
    ax.set_ylim(len(R) - 0.5, -0.6)
    ax.set_xlim(-0.35, 0.47)
    ax.set_xlabel("share minus the pooled mean of the six industries (open = raw; filled = partially pooled; > 0 = the better experience)")
    hd = [plt.Line2D([], [], marker=mk[c], ls="", color=lc.C1, label=lc.short(coh.loc[c, "label"], 30)) for c in use]
    hd.append(plt.Line2D([], [], marker="o", ls="", markerfacecolor="white", markeredgecolor=lc.MUTED, label="raw (before pooling)"))
    ax.legend(handles=hd, fontsize=7.4, frameon=False, loc="lower center", ncol=4, bbox_to_anchor=(0.45, -0.1))
    ax.set_title("The vendor's vertical key: once sampling noise is taken out, do industries differ in what decision-makers receive from the meeting to the case? "
                 "(bold τ = spread beyond sampling)", loc="left", fontsize=10)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    lc.footer(fig, f"{OID} · BY03 partial pooling (DerSimonian & Laird 1986 moment estimator; Gelman et al. 2013, ch. 5), function carried unchanged · 42 readings and orientation "
              "carried from L20261226-01 (INFERRED) · six industries n >= 25; media (14) not compared (R05) · counts round(share × base) · groups, not people (R07)", y=0.01)
    lc.save(fig, f"{OID}_vertical.svg")
    print(open(lc.OUT / f"{OID}_summary.csv").read())


if __name__ == "__main__":
    main()
