#!/usr/bin/env python3
"""L20261216-06 — LM16 ordinal dominance along company size at the Access gate: is the large enterprise the harder door?

Rotation of the vendor's ideal-customer key (lexicon L01: ideal customer profile; L06: getting past the gatekeeper). A vendor expects the
largest accounts to be the hardest to reach — more screening, fewer appointments, less response to outreach. Read from the decision-maker's
side, along the two company-size lines the study publishes (employees; revenue), on every ordered Access answer and the follow-on meeting.

Method: LM16 ordinal dominance (Agresti 1980; Cliff 1993) between every pair of size bands within one dimension (R06), groups n >= 25 (R05;
revenue bands below $750 million, 8–24 each, shown only), Brunner–Munzel test (2000), BH across all tests. Orientation fixed before results:
delta > 0 means the SMALLER company's decision-makers are more reachable — more often respond (Q3), more often initiate a meeting after a
referral (Q4), accept more appointments (Q6), more often accept follow-on meetings (Q10), and have a smaller share of requests screened
out by staff (Q5; its scale is reversed for the orientation only). One item, one scale, one base per comparison (R01, R11).
Counts reconstructed as round(share × base). Groups, not people (R07).
Writes outputs/L20261216-06_pairs.csv, _size.svg, _summary.csv.
"""
import sys
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261216-06"
ITEMS = [f"Q3_{i}" for i in range(1, 7)] + [f"Q4_{i}" for i in range(1, 5)] + ["Q5", "Q6", "Q10"]
DIMS = ["D-EMPLOYEES", "D-REVENUE"]
REVERSED = {"Q5"}


def main():
    valid = set(lc.rd("06_visualization/inventory/valid.csv").combo_id)
    for it in ITEMS:
        assert f"IS04:{it}" in valid, it
    gp, coh, qm = lc.gate_profile(), lc.cohorts(), lc.question_map()
    gpi = gp.set_index(["item", "cohort"]).sort_index()
    rows, shown = [], []
    for dim in DIMS:
        order = lc.ORDERED[dim]
        use = [g for g in order if int(coh.loc[g, "n_i"]) >= lc.MIN_N]
        shown += [f"{coh.loc[g, 'label']} ({coh.loc[g, 'n']})" for g in order if g not in use]
        for it in ITEMS:
            opts = sorted(gpi.loc[(it, lc.ALL)].dropna(subset=["o"]).o)
            cnt = {}
            for g in use:
                q = gpi.loc[(it, g)].dropna(subset=["o"]).set_index("o")
                base = int(round(float(q.base.iloc[0])))
                c = [int(round(float(q.share_f.get(o, 0.0)) * base)) for o in opts]
                cnt[g] = c[::-1] if it in REVERSED else c
            for a, b in combinations(use, 2):  # a = smaller band (order is low -> high)
                r = lc.ordinal_dominance(cnt[a], cnt[b])
                rows.append({"dimension": dim, "item": it, "item_VERBATIM": lc.short(lc.stem(it, qm) + (" — " + lc.item_text(it, qm) if "_" in it else ""), 150),
                             "smaller": coh.loc[a, "label"], "larger": coh.loc[b, "label"], "n_smaller": sum(cnt[a]), "n_larger": sum(cnt[b]),
                             "extreme_pair": a == use[0] and b == use[-1], "delta_smaller_more_reachable": round(r["delta"], 4),
                             "p_smaller_higher": round(r["p_x_gt_y"], 4), "p_tie": round(r["p_tie"], 4), "p": float(f"{r['p']:.6g}"),
                             "orientation": "reversed (less screened = more reachable)" if it in REVERSED else "as asked (higher = more reachable)"})
    D = pd.DataFrame(rows)
    D["p_bh"] = [float(f"{x:.6g}") for x in lc.bh(D.p)]
    lc.write_csv(D, f"{OID}_pairs.csv")
    ex = D[D.extreme_pair]
    sig = D[D.p_bh < 0.05].sort_values("p")
    pos = (ex.delta_smaller_more_reachable > 0).sum()
    lc.write_summary(OID, [
        ["tests", len(D), f"pairs of size bands within employees or revenue × {len(ITEMS)} items; shown only: {'; '.join(shown)}"],
        ["bh_below_05", len(sig), "; ".join(f"{r.item} {r.smaller} vs {r.larger} delta {r.delta_smaller_more_reachable:+.2f} (BH {r.p_bh:.3g})" for r in sig.itertuples()) or "none"],
        ["unadjusted_below_05", int((D.p < 0.05).sum()), "; ".join(f"{r.item} {r.smaller} vs {r.larger} {r.delta_smaller_more_reachable:+.2f} (p {r.p:.3g})" for r in D[D.p < 0.05].sort_values('p').head(8).itertuples()) or "none"],
        ["extreme_pairs_smaller_more_reachable", int(pos), f"of {len(ex)} smallest-vs-largest comparisons lean toward the smaller company being more reachable"],
        ["employees_extreme", "; ".join(f"{r.item} {r.delta_smaller_more_reachable:+.2f}" for r in ex[ex.dimension == 'D-EMPLOYEES'].itertuples()), "1,000–4,999 vs 20,000+ employees; + = smaller more reachable"],
        ["revenue_extreme", "; ".join(f"{r.item} {r.delta_smaller_more_reachable:+.2f}" for r in ex[ex.dimension == 'D-REVENUE'].itertuples()), "$750–999.9 million vs $10 billion or greater"],
        ["q5_screening_extremes", "; ".join(f"{r.dimension.replace('D-', '').lower()} {r.delta_smaller_more_reachable:+.2f} (p {r.p:.3g})" for r in ex[ex['item'] == 'Q5'].itertuples()), "positive = the smaller company's decision-makers have fewer requests screened out"],
        ["median_abs_delta", round(float(D.delta_smaller_more_reachable.abs().median()), 4), "all pairs"],
    ])

    # ---- visual: per item, smallest-vs-largest delta for employees (circle) and revenue (square); filled = BH < 0.05; adjacent pairs as small ticks
    lc.setup_plot()
    fig, ax = plt.subplots(figsize=(11, 6.2))
    sty = {"D-EMPLOYEES": ("o", lc.C1, -0.14, "employees: 1,000–4,999 vs 20,000+"), "D-REVENUE": ("s", lc.C2, 0.14, "revenue: $750–999.9m vs $10bn+")}
    for dim, (m, c, off, lab) in sty.items():
        d = ex[ex.dimension == dim].set_index("item").reindex(ITEMS)
        sig_ = d.p_bh < 0.05
        y = np.arange(len(ITEMS)) + off
        ax.scatter(d.delta_smaller_more_reachable[~sig_], y[~sig_.values], marker=m, facecolors="white", edgecolors=c, s=55, lw=1.4, label=lab, zorder=3)
        ax.scatter(d.delta_smaller_more_reachable[sig_], y[sig_.values], marker=m, color=c, edgecolors=lc.INK, s=60, lw=0.6, zorder=3)
        oth = D[(D.dimension == dim) & ~D.extreme_pair]
        for k, it in enumerate(ITEMS):
            v = oth[oth["item"] == it].delta_smaller_more_reachable
            ax.scatter(v, [k + off] * len(v), marker="|", color=c, s=30, alpha=0.7)
    ax.axvline(0, color=lc.INK, lw=0.9)
    ax.set_yticks(range(len(ITEMS)))
    ax.set_yticklabels([f"{it} · {lc.short(lc.item_text(it, qm) if '_' in it else lc.stem(it, qm), 46)}" for it in ITEMS], fontsize=8.5)
    ax.set_ylim(len(ITEMS) - 0.4, -0.6)
    ax.set_xlim(-0.5, 0.55)
    ax.set_xlabel("ordinal dominance (Cliff's delta): + = the smaller company's decision-makers more reachable, − = the larger company's")
    ax.text(0.54, -0.45, "smaller company more reachable →", ha="right", fontsize=8, color=lc.MUTED)
    ax.text(-0.49, -0.45, "← larger company more reachable", ha="left", fontsize=8, color=lc.MUTED)
    ax.legend(loc="upper left", bbox_to_anchor=(1.01, 1.0), fontsize=8, frameon=False, title="smallest vs largest band\n(filled = BH < 0.05); | = other pairs", title_fontsize=8)
    ax.set_title("Is the large enterprise the harder door? Reachability by company size at Access", loc="left", fontsize=10.5)
    lc.footer(fig, f"{OID} · LM16 ordinal dominance with Brunner–Munzel tests, every pair of size bands within one dimension, BH over {len(D)} tests · Q5 (share screened out) reversed for "
                   "orientation · revenue bands below $750 million shown only (n < 25) · counts reconstructed · groups, not people (R07)")
    lc.save(fig, f"{OID}_size.svg")
    print(pd.read_csv(lc.OUT / f"{OID}_summary.csv").to_string())


if __name__ == "__main__":
    main()
