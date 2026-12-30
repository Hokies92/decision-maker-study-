#!/usr/bin/env python3
"""L20261229-01 — BY03 partial pooling across groups, translated from the room to the door, as a REPLICATION NAMED IN ADVANCE on answers
not yet behind the pattern: PT107 (2026-12-28) reads that where industries differ at all, the public sector is served worse from the meeting
to the case (42 receiving readings, Agree → Case). Translated to Access — the door, where PT02 says groups differ most: do the six industries
with n >= 25 differ in how they are reached, and is the public sector on the harder-to-reach side?

Design (stated before results; the pooling function and industry set carried unchanged from L20261228-05, commit 74d4277):
readings = Q3_1 … Q3_6 (likely to respond to phone, voicemail, email, LinkedIn, Twitter, letter/mail) and Q4_1 … Q4_4 (initiates a meeting
after a referral from a colleague inside, a colleague outside, a subordinate, a superior), each at two cuts ('Frequently'; 'Frequently or
occasionally'), and Q5 (share of meeting requests screened out by staff) at two cuts ('0%–20%'; '40% or fewer') — 22 readings, oriented so
that higher = easier to reach (orientation INFERRED: for Q5 fewer requests screened out). Groups: finance and insurance 60, manufacturing and
high tech 97, public sector 26, retail and wholesale trade 33, services 60, utilities and telecommunications 29; media, entertainment and
leisure (14) shown raw, never pooled or compared (R05). Per reading: counts round(share × base); DerSimonian & Laird (1986) tau² on the
share scale; each industry pulled toward the weighted mean by B = v / (v + tau²); heterogeneity Q on 5 df, BH across the 22 readings.
Predictions fixed before results:
    P1 (PT02 translated): the industries' spread exceeds sampling (tau > 0) in a larger share of the Access readings than of the 42 Agree →
       Case readings of L20261228-05 (16 of 42 = 0.381).
    P2 (PT107 translated, the replication): among readings with tau > 0, the public sector's pooled share sits below the pooled mean (harder
       to reach) in more than half.
Rules: one item and one cut per reading (R01); industry groups do not overlap (R06); groups n >= 25 (R05); groups, not people (R07). No
respondent is given a role level or stakeholder type. The study date is not used.
Writes outputs/L20261229-01_pooling.csv, _cells.csv, _industries.csv, _door.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-29/scripts/L01_by03_the_vertical_key_at_the_door.py
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261229-01"
ROOM_SHARE = 16 / 42  # L20261228-05: readings with tau > 0 at Agree → Case (read from that run's summary, carried as a fixed number)
CUTS = {"Frequently": [4], "Frequently or occasionally": [3, 4], "0%–20% screened out": [1], "40% or fewer screened out": [1, 2]}
LABEL = {"Q3_1": "responds to phone", "Q3_2": "responds to voicemail", "Q3_3": "responds to email", "Q3_4": "responds to LinkedIn",
         "Q3_5": "responds to Twitter", "Q3_6": "responds to letter/mail", "Q4_1": "meets after referral: colleague inside",
         "Q4_2": "meets after referral: colleague outside", "Q4_3": "meets after referral: subordinate", "Q4_4": "meets after referral: superior",
         "Q5": "staff screen out few requests"}


def readings():
    out = []
    for it in [f"Q3_{i}" for i in range(1, 7)] + [f"Q4_{i}" for i in range(1, 5)]:
        for cut in ("Frequently", "Frequently or occasionally"):
            out.append((it, cut))
    out += [("Q5", "0%–20% screened out"), ("Q5", "40% or fewer screened out")]
    return out


def combo(it, cut):
    if it == "Q5":
        return "BY03:Q5"
    q, k = it.split("_")[0], {"Q3": 6, "Q4": 4}[it.split("_")[0]]
    suf = "topbox" if cut == "Frequently" else "top2"
    return "BY03:" + "+".join(f"{q}_{i}__{suf}" for i in range(1, k + 1))


def pool(x, n):
    """Carried unchanged from L20261228-05 (and L20261218-04, L20261209-05): DerSimonian–Laird tau² on the share scale and the shrinkage of
    each group toward the weighted mean."""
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
    ind = [c for c in coh.index if coh.loc[c, "dimension_id"] == "D-INDUSTRY7"]
    use = sorted(c for c in ind if lc.usable(c, coh))
    small = sorted(c for c in ind if not lc.usable(c, coh))
    assert len(use) == 6
    pub = [c for c in use if "PUBLIC" in c][0]
    rows, rr = [], []
    for it, cut in readings():
        o = CUTS[cut]
        assert combo(it, cut) in valid, combo(it, cut)
        kn = [lc.k_of(gp, it, c, o) for c in use]
        x, n = [k for k, _ in kn], [m for _, m in kn]
        mw, Q, tau2, out = pool(x, n)
        rr.append({"item": it, "label": LABEL[it], "cut": cut, "pooled_mean": round(mw, 4), "Q": round(Q, 3), "df": len(use) - 1,
                   "p_heterogeneity": round(float(chi2.sf(Q, len(use) - 1)), 5), "tau": round(math.sqrt(tau2), 4),
                   "raw_range": round(max(xi / ni for xi, ni in zip(x, n)) - min(xi / ni for xi, ni in zip(x, n)), 4),
                   "public_raw": round(x[use.index(pub)] / n[use.index(pub)], 4), "public_pooled": round(out[use.index(pub)][2], 4), "combo_id": combo(it, cut)})
        for c, xi, ni, (pi, B, th) in zip(use, x, n, out):
            rows.append({"item": it, "cut": cut, "cohort": c, "industry": coh.loc[c, "label"], "n": ni, "x_reconstructed": xi, "raw_share": round(pi, 4),
                         "shrinkage_B": round(B, 4), "pooled_share": round(th, 4), "pooled_mean": round(mw, 4), "compared": True})
        for c in small:
            k, m = lc.k_of(gp, it, c, o)
            rows.append({"item": it, "cut": cut, "cohort": c, "industry": coh.loc[c, "label"], "n": m, "x_reconstructed": k, "raw_share": round(k / m, 4),
                         "shrinkage_B": float("nan"), "pooled_share": float("nan"), "pooled_mean": round(mw, 4), "compared": False})
    R = pd.DataFrame(rr)
    R["p_bh"] = np.round(lc.bh(R.p_heterogeneity.values), 5)
    R["public_side"] = np.where(R.tau == 0, "at the mean (tau 0)", np.where(R.public_pooled < R.pooled_mean - 1e-12, "harder to reach", "easier to reach"))
    lc.write_csv(R, f"{OID}_pooling.csv")
    D = pd.DataFrame(rows)
    D["raw_minus_mean"] = (D.raw_share - D.pooled_mean).round(4)
    D["above_mean"] = D.compared & (D.pooled_share > D.pooled_mean + 1e-12)
    D["below_mean"] = D.compared & (D.pooled_share < D.pooled_mean - 1e-12)
    D.to_csv(lc.OUT / f"{OID}_cells.csv", index=False, lineterminator="\n")
    I = (D[D.compared].groupby(["cohort", "industry"]).agg(n=("n", "median"), readings=("item", "size"), above=("above_mean", "sum"), below=("below_mean", "sum"),
                                                           raw_easier=("raw_minus_mean", lambda s: int((s > 0).sum())), median_raw_minus_mean=("raw_minus_mean", "median"))
         .reset_index())
    I["median_raw_minus_mean"] = I.median_raw_minus_mean.round(4)
    lc.write_csv(I, f"{OID}_industries.csv")
    pos = R[R.tau > 0]
    share_pos = len(pos) / len(R)
    pub_below = int((pos.public_side == "harder to reach").sum())
    p1 = "held" if share_pos > ROOM_SHARE else "not held"
    p2 = "held" if len(pos) and pub_below > len(pos) / 2 else ("not testable (no reading with tau > 0)" if not len(pos) else "not held")
    pr = I[I.cohort == pub].iloc[0]
    lc.write_summary(OID, [
        ["readings", len(R), "22 Access readings (Q3 × 2 cuts, Q4 × 2 cuts, Q5 × 2 cuts) × 6 industries n >= 25 (media 14 shown raw, not compared)"],
        ["tau_positive", len(pos), "; ".join(f"{r.item} {r.cut[:22]} τ {r.tau:.3f}" for r in pos.itertuples()) or "none"],
        ["p1_door_vs_room", p1, f"P1: share of readings with tau > 0 at Access {share_pos:.3f} against {ROOM_SHARE:.3f} at Agree → Case (L20261228-05)"],
        ["p2_public_sector", p2, f"P2: public sector pooled below the mean in {pub_below} of {len(pos)} readings with tau > 0"],
        ["public_sector_raw", f"easier side {int(pr.raw_easier)} of {int(pr.readings)}; median raw minus mean {pr.median_raw_minus_mean:+.3f}", f"public sector (n {int(pr.n)}), raw shares against the pooled mean, all 22 readings"],
        ["heterogeneity", f"p < 0.05: {int((R.p_heterogeneity < 0.05).sum())}; beyond BH: {int((R.p_bh < 0.05).sum())}",
         "; ".join(f"{r.item} {r.cut[:22]} Q {r.Q:.1f} (p {r.p_heterogeneity:.4f}, BH {r.p_bh:.4f})" for r in R[R.p_heterogeneity < 0.05].itertuples()) or "none"],
        ["ranges", f"raw median {R.raw_range.median():.3f}", "median over 22 of the spread between the highest and lowest industry (raw)"],
        ["industries", "; ".join(f"{r.industry}: raw easier {r.raw_easier}/{r.readings} (median {r.median_raw_minus_mean:+.3f}); pooled above {r.above} / below {r.below}"
                                 for r in I.sort_values(["median_raw_minus_mean", "industry"], ascending=[False, True]).itertuples()),
         "raw share above the pooled mean (of 22) and median raw minus mean; pooled above / below where tau > 0"],
        ["by_question_tau_positive", "; ".join(f"{q} {int(pos['item'].str.startswith(q + '_').sum() + (pos['item'] == q).sum())}/{int(R['item'].str.startswith(q + '_').sum() + (R['item'] == q).sum())}" for q in ("Q3", "Q4", "Q5")), "readings with tau > 0, by question"],
        ["small_group", "; ".join(coh.loc[c, "label"] for c in small), "shown raw only (R05)"],
    ])

    # ---- visual: per reading, raw (open) and pooled (filled) shares of the six industries centred on the pooled mean; public sector drawn large
    lc.setup_plot()
    fig, ax = plt.subplots(figsize=(14, 8.6))
    mk = dict(zip(use, ["o", "s", "D", "^", "v", "P"]))
    for y, r in R.iterrows():
        d = D[(D["item"] == r["item"]) & (D.cut == r.cut) & D.compared]
        for c in d.itertuples():
            big = c.cohort == pub
            ax.scatter(c.raw_share - r.pooled_mean, y, marker=mk[c.cohort], s=70 if big else 24, facecolor="white", edgecolor=lc.C2 if big else lc.MUTED, lw=1.2 if big else 0.7, zorder=2)
            ax.scatter(c.pooled_share - r.pooled_mean, y, marker=mk[c.cohort], s=70 if big else 28, color=lc.C2 if big else lc.C1, zorder=3)
        ax.text(0.37, y, f"τ {r.tau:.3f} · Q p {r.p_heterogeneity:.3f}" + (" · BH<0.05" if r.p_bh < 0.05 else ""), va="center", fontsize=7, fontweight="bold" if r.tau > 0 else "normal")
    ax.axvline(0, color=lc.INK, lw=0.8, ls="--")
    for yy in (11.5, 19.5):
        ax.axhline(yy, color=lc.INK, lw=0.5, ls=":")
    ax.set_yticks(range(len(R)))
    ax.set_yticklabels([f"{r['item']} · {r.label} · {lc.short(r.cut, 26)}" for _, r in R.iterrows()], fontsize=7.4)
    ax.set_ylim(len(R) - 0.5, -0.6)
    ax.set_xlim(-0.4, 0.55)
    ax.set_xlabel("share minus the pooled mean of the six industries (open = raw; filled = partially pooled; > 0 = easier to reach)")
    hd = [plt.Line2D([], [], marker=mk[c], ls="", color=lc.C2 if c == pub else lc.C1, markersize=9 if c == pub else 6, label=lc.short(coh.loc[c, "label"], 30)) for c in use]
    hd.append(plt.Line2D([], [], marker="o", ls="", markerfacecolor="white", markeredgecolor=lc.MUTED, label="raw (before pooling)"))
    ax.legend(handles=hd, fontsize=7.4, frameon=False, loc="lower center", ncol=4, bbox_to_anchor=(0.45, -0.17))
    ax.set_title("At the door: do industries differ in how they are reached — and is the public sector (large marker) on the harder side? (bold τ = spread beyond sampling)",
                 loc="left", fontsize=10)
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    lc.footer(fig, f"{OID} · BY03 partial pooling (DerSimonian & Laird 1986; Gelman et al. 2013, ch. 5), function carried unchanged from L20261228-05 · replication of PT107 named in "
              "advance (P1, P2 fixed before results) · orientation INFERRED · six industries n >= 25; media (14) not compared (R05) · counts round(share × base) · groups, not people (R07)", y=0.01)
    lc.save(fig, f"{OID}_door.svg")
    print(open(lc.OUT / f"{OID}_summary.csv").read())


if __name__ == "__main__":
    main()
