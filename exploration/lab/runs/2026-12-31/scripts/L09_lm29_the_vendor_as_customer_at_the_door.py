#!/usr/bin/env python3
"""L20261231-09 — LM29 two one-sided tests (TOST) for equivalence, used again unchanged, with the roles inverted: at the door, do decision-makers
whose own companies sell mainly to businesses — vendors themselves, with salespeople of their own — answer a salesperson as everyone else does?

Why this vantage (inversion): PT28 reads that decision-makers whose companies sell to businesses answer about vendors almost exactly as
everyone else does — from the meeting onward, and as 'no difference shown', which L20261224-04 found rarely amounts to equivalence. The
inversion asks it at the door and as a claim of sameness that can be tested: a salesperson's own employer is, elsewhere, the customer of
other salespeople. If these 'insiders' open the door as others do, knowing the playbook does not change how the playbook lands.
Design (stated before results): insiders = 'Mostly businesses' (64) + 'Exclusively businesses' (44), counts summed within one item (R01);
others = the three other sells-to groups (28 + 71 + 112). Readings: Q3 channels (six) at the top box ('Frequently') and top two; Q4 referral
sources (four) at the top box; Q5 'staff screen out 40% or fewer of requests' (options 1–2). TOST at a margin of ten points (as
L20261224-04); each reading classed equivalent (90% CI inside ±0.10) / different (two-sided z test beyond BH across 17) / inconclusive.
Prediction (fixed before results, today): P1 insiders are shown equivalent within ten points on at least half of the 17 readings.
Rules: one item and cut at a time (R01); insiders and others do not overlap (R06), both n >= 25 (R05); the margin is a choice, stated; groups,
not people (R07). No respondent is given a role level or stakeholder type. The study date is not used.
Writes outputs/L20261231-09_readings.csv, _equivalence.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-31/scripts/L09_lm29_the_vendor_as_customer_at_the_door.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261231-09"
MARGIN = 0.10
INS = ["C-SELLSTO-MOSTLY-BUSINESSES", "C-SELLSTO-EXCLUSIVELY-BUSINESSES"]
OTH = ["C-SELLSTO-EXCLUSIVELY-CONSUMERS", "C-SELLSTO-MOSTLY-CONSUMERS-BUT-SOME-BU", "C-SELLSTO-CONSUMERS-AND-BUSINESSES-ROU"]
READ = ([(f"Q3_{i}", "Frequently", [4]) for i in range(1, 7)] + [(f"Q3_{i}", "Frequently or occasionally", [3, 4]) for i in range(1, 7)]
        + [(f"Q4_{i}", "Frequently", [4]) for i in range(1, 5)] + [("Q5", "40% or fewer screened out", [1, 2])])


def main():
    gp = lc.gate_profile()
    qm = lc.question_map()
    rows = []
    for it, cut, opts in READ:
        k1, n1 = lc.k_pooled(gp, it, INS, opts)
        k2, n2 = lc.k_pooled(gp, it, OTH, opts)
        t = lc.tost_two_prop(k1, n1, k2, n2, MARGIN)
        rows.append({"item": it, "label": lc.item_text(it, qm), "cut": cut, "insiders_k": k1, "insiders_n": n1, "insiders_share": round(k1 / n1, 4),
                     "others_k": k2, "others_n": n2, "others_share": round(k2 / n2, 4), "difference": round(t["d"], 4), "ci90_lo": round(t["ci90"][0], 4),
                     "ci90_hi": round(t["ci90"][1], 4), "p_tost": round(t["p_tost"], 6), "p_diff": round(t["p_diff"], 6), "combo_id": f"IS03:{it}"})
    T = pd.DataFrame(rows)
    T["p_diff_bh"] = np.round(lc.bh(T.p_diff.values), 6)
    T["class"] = np.where(T.p_tost < 0.05, "equivalent", np.where(T.p_diff_bh < 0.05, "different", "inconclusive"))
    lc.write_csv(T, f"{OID}_readings.csv")
    eq = int((T["class"] == "equivalent").sum())
    df_ = int((T["class"] == "different").sum())
    p1 = "held" if eq >= len(T) / 2 else "not held"
    big = T.reindex(T.difference.abs().sort_values(ascending=False).index).head(3)
    lc.write_summary(OID, [
        ["groups", f"insiders {T.insiders_n.iloc[0]}; others {T.others_n.iloc[0]}", "insiders = companies selling mostly or exclusively to businesses"],
        ["classes", f"equivalent {eq}; different {df_}; inconclusive {len(T) - eq - df_}", f"17 readings at a ±{MARGIN:.2f} margin (TOST, 90% CI); different = z test beyond BH"],
        ["p1_insiders_alike", p1, f"P1 (fixed today): equivalent on at least half of 17 — {eq} of 17"],
        ["equivalent", "; ".join(f"{r.item} {lc.short(r.cut, 12)} {r.difference:+.3f} [{r.ci90_lo:+.3f}, {r.ci90_hi:+.3f}]" for r in T[T['class'] == 'equivalent'].itertuples()) or "none", "readings shown alike within ten points"],
        ["largest_gaps", "; ".join(f"{r.item} {lc.short(r.label, 28)} {lc.short(r.cut, 12)}: {r.insiders_share:.2f} vs {r.others_share:.2f} (p {r.p_diff:.4f}, BH {r.p_diff_bh:.4f})" for r in big.itertuples()), "three largest differences, insiders minus others"],
        ["median_abs_difference", f"{T.difference.abs().median():.3f}", "median absolute difference across the 17 readings"],
        ["ci_halfwidth", f"median {((T.ci90_hi - T.ci90_lo) / 2).median():.3f}", "half-width of the 90% interval — how far the design can show sameness"],
    ])

    # ---- visual: 90% intervals of the difference against the ±10-point band; marker shape by class
    lc.setup_plot()
    fig, ax = plt.subplots(figsize=(10, 6.2))
    y = np.arange(len(T))
    ax.axvspan(-MARGIN, MARGIN, color="#eeeeee", zorder=0)
    ax.axvline(0, color=lc.MUTED, lw=0.8)
    shp = {"equivalent": ("s", lc.C3), "different": ("D", lc.C2), "inconclusive": ("o", lc.MUTED)}
    for i, r in T.iterrows():
        m, c = shp[r["class"]]
        ax.plot([r.ci90_lo, r.ci90_hi], [i, i], color=c, lw=2)
        ax.scatter(r.difference, i, marker=m, color=c, s=40, zorder=3)
        ax.text(0.33, i, f"{r.insiders_share:.2f} vs {r.others_share:.2f} · {r['class']}", va="center", fontsize=7.5)
    ax.set_yticks(y)
    short_lab = {"Q5": "staff screen out"}
    ax.set_yticklabels([f"{r.item} {short_lab.get(r.item) or lc.short(r.label, 30)} · {lc.short(r.cut, 14)}" for r in T.itertuples()], fontsize=7.6)
    ax.invert_yaxis()
    ax.set_xlim(-0.32, 0.6)
    ax.set_xlabel("insiders − others (share); grey band = ±10 points; bar = 90% interval")
    for k, (m, c) in shp.items():
        ax.scatter([], [], marker=m, color=c, label=k)
    ax.legend(loc="lower left", frameon=False, fontsize=8)
    ax.set_title(f"The vendor as customer at the door: insiders shown alike within ten points on {eq} of 17 readings, different on {df_}", loc="left", fontsize=10.5)
    lc.footer(fig, f"{OID} · LM29 TOST at ±0.10 (Schuirmann 1987; Lakens 2017) · insiders = sells mostly or exclusively to businesses (108), others = the three other sells-to "
              "groups (211), counts summed within one item (R01) · different = z test beyond BH across 17 · groups, not people (R07) · readings INFERRED")
    lc.save(fig, f"{OID}_equivalence.svg")


if __name__ == "__main__":
    main()
