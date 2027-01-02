#!/usr/bin/env python3
"""L20270101-07 — IS03 two-proportion test between groups (with the LM29 equivalence test beside it), the inversion of L20261231-09 rotated
from the door to what sets a vendor apart: do decision-makers whose own companies sell to businesses — vendors themselves — call the same
things 'a differentiator' as everyone else?

Why (inversion; rotation): a vendor's positioning lists what it believes sets it apart. Decision-makers whose companies sell to businesses
write such lists at work. If they read the Q13 list differently — naming fewer of the vendor-side claims as differentiators — the customer
who knows the playbook discounts it; if not, knowing the playbook changes nothing. L20261231-09 read the same inversion at the door (no
difference beyond BH on 17 readings; equivalence within ten points on 4). PT28 (candidate) says these decision-makers answer 'almost exactly
as everyone else'.
Design (stated before results; carried from L20261231-09, commit 58ede7e, except the items and the prediction): Q13 'Which of the following
are important to you in a vendor, and which differentiate one vendor from another?' nine items (VERBATIM wording in question_map.csv; Q13_10
has base 13 and is left out), scale 'Not important' → 'Important, but not a differentiator' → 'Important, and a differentiator'. Two cuts per
item: 'a differentiator' (option 3) and 'important at all' (options 2–3). Insiders = sells mostly or exclusively to businesses (108); others =
the other three sells-to groups (211); counts summed within one item (R01). Two-sided z test (pooled SE) per reading, BH across 18; TOST at
±0.10 (90% CI) beside it; class per reading: equivalent / different / inconclusive.
Prediction (fixed today, before results; a prediction of difference, so it can fail): P1 insiders name 'a differentiator' less often than
others on more than half of the nine items (held = at least 5 of 9 with a negative difference; beyond BH reported beside it).
Rules: one item and cut at a time (R01); insiders and others do not overlap (R06), both n >= 25 (R05); groups, not people (R07). No respondent
is given a role level or stakeholder type. The study date is not used.
Writes outputs/L20270101-07_readings.csv, _differentiators.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2027-01-01/scripts/L07_is03_the_vendor_as_customer_on_differentiators.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20270101-07"
MARGIN = 0.10
INS = ["C-SELLSTO-MOSTLY-BUSINESSES", "C-SELLSTO-EXCLUSIVELY-BUSINESSES"]
OTH = ["C-SELLSTO-EXCLUSIVELY-CONSUMERS", "C-SELLSTO-MOSTLY-CONSUMERS-BUT-SOME-BU", "C-SELLSTO-CONSUMERS-AND-BUSINESSES-ROU"]
READ = [(f"Q13_{i}", "a differentiator", [3]) for i in range(1, 10)] + [(f"Q13_{i}", "important at all", [2, 3]) for i in range(1, 10)]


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
    dv = T[T.cut == "a differentiator"]
    neg = int((dv.difference < 0).sum())
    p1 = "held" if neg >= 5 else "not held"
    big = T.reindex(T.difference.abs().sort_values(ascending=False).index).head(3)
    lc.write_summary(OID, [
        ["groups", f"insiders {T.insiders_n.iloc[0]}; others {T.others_n.iloc[0]}", "insiders = companies selling mostly or exclusively to businesses"],
        ["classes", f"equivalent {eq}; different {df_}; inconclusive {len(T) - eq - df_}", f"18 readings at a ±{MARGIN:.2f} margin (TOST, 90% CI); different = z test beyond BH"],
        ["p1_insiders_discount", p1, f"P1 (fixed today): insiders lower on 'a differentiator' in {neg} of 9 (held if >= 5); beyond BH {int((dv.p_diff_bh < 0.05).sum())}"],
        ["differentiator_gaps", "; ".join(f"{r.item} {r.insiders_share:.2f} vs {r.others_share:.2f}" for r in dv.itertuples()), "insiders vs others, 'Important, and a differentiator'"],
        ["equivalent", "; ".join(f"{r.item} {lc.short(r.cut, 12)} {r.difference:+.3f} [{r.ci90_lo:+.3f}, {r.ci90_hi:+.3f}]" for r in T[T['class'] == 'equivalent'].itertuples()) or "none", "readings shown alike within ten points"],
        ["largest_gaps", "; ".join(f"{r.item} {lc.short(r.label, 28)} {lc.short(r.cut, 12)}: {r.insiders_share:.2f} vs {r.others_share:.2f} (p {r.p_diff:.4f}, BH {r.p_diff_bh:.4f})" for r in big.itertuples()), "three largest differences, insiders minus others"],
        ["median_abs_difference", f"{T.difference.abs().median():.3f}", "median absolute difference across the 18 readings"],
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
    short_lab = {}
    ax.set_yticklabels([f"{r.item} {short_lab.get(r.item) or lc.short(r.label, 30)} · {lc.short(r.cut, 14)}" for r in T.itertuples()], fontsize=7.6)
    ax.invert_yaxis()
    ax.set_xlim(-0.32, 0.6)
    ax.set_xlabel("insiders − others (share); grey band = ±10 points; bar = 90% interval")
    for k, (m, c) in shp.items():
        ax.scatter([], [], marker=m, color=c, label=k)
    ax.legend(loc="lower left", frameon=False, fontsize=8)
    ax.set_title(f"The vendor as customer, on what sets a vendor apart: insiders lower on 'a differentiator' in {neg} of 9; alike within ten points on {eq} of 18, different on {df_}", loc="left", fontsize=10)
    lc.footer(fig, f"{OID} · IS03 two-proportion z test (BH across 18) with LM29 TOST at ±0.10 (Schuirmann 1987; Lakens 2017) · insiders = sells mostly or exclusively to businesses (108), others = the three other sells-to "
              "groups (211), counts summed within one item (R01) · different = z test beyond BH across 18 · groups, not people (R07) · readings INFERRED")
    lc.save(fig, f"{OID}_differentiators.svg")


if __name__ == "__main__":
    main()
