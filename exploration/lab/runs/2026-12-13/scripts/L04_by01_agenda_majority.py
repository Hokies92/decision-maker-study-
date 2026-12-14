#!/usr/bin/env python3
"""L20261213-04 — BY01 Posterior for a share, group by group: the vendor's 'discovery call' taken at its word. In how many kinds of
decision-maker does a majority meet an agenda built around the vendor (Q14 options 1–2) — and in how many does even one in five meet an
agenda built around their own challenges (options 4–5)?

Method: BY01 (method_register.csv; Gelman et al. 2013 ch. 2; uniform Beta(1, 1) prior). Engine combination: BY01:Q14 (valid.csv).
Thresholds stated before results: 'majority' = P(share of options 1–2 > 0.5) >= 0.975; 'not a majority' = <= 0.025; between = unsettled.
Q14 is one question, one answer; options 1–2 and 4–5 are shares of the same answer and are shown side by side (their sum with option 3 is 1).
Units: all 319 and the 39 published groups (n >= 25, 11 non-overlapping dimensions); groups are read one at a time, not compared (R05, R06).
Counts reconstructed as round(share × base). No respondent is given a role level or stakeholder type.
Writes outputs/L20261213-04_posteriors.csv, _majority.svg, _summary.csv.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.stats import beta  # noqa: E402

OID = "L20261213-04"
VEND, MID, CUST = [1.0, 2.0], [3.0], [4.0, 5.0]


def main():
    gp, coh, dims = lc.gate_profile(), lc.cohorts(), lc.dimensions()
    rows = []
    for g in [lc.ALL] + lc.groups39(coh):
        q = gp[(gp["item"] == "Q14") & (gp.cohort == g)].dropna(subset=["o"])
        n = int(round(float(q.base.astype(float).iloc[0])))
        sh = {float(o): float(s) for o, s in zip(q.o, q.share_f)}
        kv = int(round(sum(sh.get(o, 0) for o in VEND) * n))
        kc = int(round(sum(sh.get(o, 0) for o in CUST) * n))
        pv = lc.beta_post(kv, n)
        pc = lc.beta_post(kc, n)
        p_major = float(beta.sf(0.5, pv["A"], pv["B"]))
        p_c20 = float(beta.sf(0.2, pc["A"], pc["B"]))
        rows.append({"combo_id": "BY01:Q14", "cohort": g, "group": lc.label(g, coh, dims), "dimension": "ALL" if g == lc.ALL else dims.loc[coh.loc[g, "dimension_id"], "name"],
                     "n": n, "vendor_centred_k": kv, "vendor_centred_share": round(kv / n, 4), "vendor_post_mean": round(pv["mean"], 4),
                     "vendor_lo": round(pv["lo"], 4), "vendor_hi": round(pv["hi"], 4), "p_majority_vendor_centred": round(p_major, 4),
                     "reading": "majority" if p_major >= 0.975 else "not a majority" if p_major <= 0.025 else "unsettled",
                     "customer_centred_k": kc, "customer_centred_share": round(kc / n, 4), "customer_lo": round(pc["lo"], 4), "customer_hi": round(pc["hi"], 4),
                     "p_customer_centred_over_one_in_five": round(p_c20, 4)})
    D = pd.DataFrame(rows)
    lc.write_csv(D, f"{OID}_posteriors.csv")
    G = D[D.cohort != lc.ALL]
    al = D[D.cohort == lc.ALL].iloc[0]
    lc.write_summary(OID, [
        ["all_319", f"vendor-centred (1–2) {al.vendor_centred_share:.3f} ({al.vendor_lo:.3f} to {al.vendor_hi:.3f}); about the decision-maker (4–5) {al.customer_centred_share:.3f} "
                    f"({al.customer_lo:.3f} to {al.customer_hi:.3f})", f"P(majority vendor-centred) {al.p_majority_vendor_centred:.4f}"],
        ["groups", len(G), "39 groups, n >= 25"],
        ["groups_majority", int((G.reading == "majority").sum()), "; ".join(G[G.reading == "majority"].group)],
        ["groups_unsettled", int((G.reading == "unsettled").sum()), "; ".join(f"{r.group} P {r.p_majority_vendor_centred:.3f}" for r in G[G.reading == "unsettled"].itertuples())],
        ["groups_not_majority", int((G.reading == "not a majority").sum()), "; ".join(G[G.reading == "not a majority"].group) or "none"],
        ["groups_point_above_half", int((G.vendor_centred_share > 0.5).sum()), "groups whose observed share of options 1–2 is above one half"],
        ["vendor_range", f"{G.vendor_centred_share.min():.3f} to {G.vendor_centred_share.max():.3f}",
         f"min {G.loc[G.vendor_centred_share.idxmin(), 'group']}; max {G.loc[G.vendor_centred_share.idxmax(), 'group']}"],
        ["customer_range", f"{G.customer_centred_share.min():.3f} to {G.customer_centred_share.max():.3f}",
         f"min {G.loc[G.customer_centred_share.idxmin(), 'group']}; max {G.loc[G.customer_centred_share.idxmax(), 'group']}"],
        ["groups_customer_over_one_in_five", int((G.p_customer_centred_over_one_in_five >= 0.975).sum()), "groups where P(share of options 4–5 > 0.2) >= 0.975"],
        ["option_shares_all", "; ".join(f"{int(o)} {s:.3f}" for o, s in gp[(gp['item'] == 'Q14') & (gp.cohort == lc.ALL)].dropna(subset=['o'])[['o', 'share_f']].itertuples(index=False)),
         "Q14 options 1–5, all 319"],
    ])

    lc.setup_plot()
    S = D.copy()
    S["order"] = range(len(S))
    fig, ax = plt.subplots(figsize=(12, 13))
    y = np.arange(len(S))[::-1]
    for yi, r in zip(y, S.itertuples()):
        ax.plot([r.vendor_lo, r.vendor_hi], [yi + 0.15, yi + 0.15], color=lc.C2, lw=2)
        ax.plot(r.vendor_post_mean, yi + 0.15, "s", color=lc.C2, mec=lc.INK, ms=6, mfc=lc.C2 if r.reading == "majority" else "white")
        ax.plot([r.customer_lo, r.customer_hi], [yi - 0.15, yi - 0.15], color=lc.C1, lw=2, ls=(0, (3, 1)))
        ax.plot(r.customer_centred_share, yi - 0.15, "o", color=lc.C1, mec=lc.INK, ms=5)
    ax.axvline(0.5, color=lc.INK, lw=0.8, ls="--")
    ax.text(0.505, len(S) - 0.3, "one half", fontsize=8, color=lc.INK)
    ax.set_yticks(y)
    ax.set_yticklabels([("▶ " if r.cohort == lc.ALL else "") + lc.short(r.group, 54) for r in S.itertuples()], fontsize=7.6)
    ax.set_xlim(0, 1)
    ax.set_xlabel("share of decision-makers (posterior mean and 95% interval)")
    ax.grid(axis="x", color=lc.GRID, lw=0.5)
    s = {r.metric: r.value for r in pd.read_csv(lc.OUT / f"{OID}_summary.csv", dtype=str, keep_default_na=False).itertuples()}
    ax.set_title(f"Q14 'how would you characterize their agenda': squares = built around the vendor (options 1–2), filled when a majority (P >= 0.975) — "
                 f"{s['groups_majority']} of 39 groups;\ncircles, dashed = built around the decision-maker's challenges or success (options 4–5)", loc="left", fontsize=9.5)
    lc.footer(fig, f"{OID} · BY01 Beta(1, 1) posterior per group, read one group at a time (not compared) · Q14 one answer: 1 'only want to tell me about their products' "
              "2 'listen for a key word … prepared pitch' 3 'legitimately interested in trying to help us understand how their products … would work' 4 'try to understand our "
              f"challenges and offer suggestions' 5 'genuinely interested in partnering' (VERBATIM, abridged) · data: outputs/{OID}_posteriors.csv")
    lc.save(fig, f"{OID}_majority.svg")


if __name__ == "__main__":
    main()
