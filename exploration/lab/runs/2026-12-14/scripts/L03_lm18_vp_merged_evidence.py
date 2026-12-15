#!/usr/bin/env python3
"""L20261214-03 — LM18 (new method candidate) merging p-values under arbitrary dependence: do vice presidents' 'worse experience'
leans (PT39) add up to evidence, once nothing is assumed about how the items are correlated within people?

Lead named on 2026-12-13: PT39 rests on a count of signs across correlated items, which is not a test. With group tables only, the
correlation between items within respondents is unknown (R04), so any combination that assumes independence (Fisher, Stouffer) or a
known correlation is invalid here. Vovk & Wang (2020) give mergers that are valid whatever the dependence: twice the arithmetic mean of
the p-values, and e times their geometric mean. Bonferroni (m × min p) is shown for reference; the Cauchy combination (Liu & Xie 2020)
is shown as a sensitivity only (it is valid only asymptotically under dependence).

Items (authored before results, INFERRED orientation of 'worse experience'): Agree — Q8_1…Q8_7 prepared (less often = worse), Q9 meetings
valuable (less often = worse); Vision — Q12_1…Q12_9 material (positive statements Q12_3, _5, _6, _7: less agreement = worse; negative
statements Q12_1, _2, _4, _8, _9: more agreement = worse), Q14 agenda (more vendor-centred = worse), Q17 developing the business case
(harder = worse); Case — Q18 how well material supports the case (more left to the decision-maker = worse). 20 items, each IS04-valid
(checked), ordered, one answer or grid; non-substantive options excluded.
Per item and pair: Agresti/Cliff delta and two-sided Brunner–Munzel p (lab_common.ordinal_dominance); the one-sided p in the 'worse'
direction is p/2 when the observed delta points that way, else 1 − p/2.
Focal comparisons: vice presidents against C-level, directors and managers (combined levels, all n >= 25), and business vice
presidents against business directors and managers (business C-level, 18, is below n = 25: not compared, R05). Control stated before
results: the same merge with each other level as the focal group, against the rest of its dimension — if every level 'leans worse'
against someone, the VP reading is not particular to vice presidents.
Writes outputs/L20261214-03_items.csv, _merged.csv, _merged.svg, _summary.csv.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261214-03"
ITEMS = ([(f"Q8_{i}", "Agree", [1, 2, 3, 4], "lower") for i in range(1, 8)] + [("Q9", "Agree", [1, 2, 3, 4], "lower")]
         + [(f"Q12_{i}", "Vision", [1, 2, 3, 4], "higher" if i in (1, 2, 4, 8, 9) else "lower") for i in range(1, 10)]
         + [("Q14", "Vision", [1, 2, 3, 4, 5], "lower"), ("Q17", "Vision", [1, 2, 3, 4, 5], "higher"), ("Q18", "Case", [1, 2, 3, 4, 5], "higher")])
DIMS = {"Level — combined": ["C-LEVEL-C-LEVEL", "C-LEVEL-VICE-PRESIDENT", "C-LEVEL-DIRECTOR", "C-LEVEL-MANAGER"],
        "Level — business": ["C-LEVEL-BUS-VICE-PRESIDENT", "C-LEVEL-BUS-DIRECTOR", "C-LEVEL-BUS-MANAGER"],
        "Level — IT": ["C-LEVEL-IT-C-LEVEL", "C-LEVEL-IT-DIRECTOR", "C-LEVEL-IT-MANAGER"]}
SHORT = {"C-LEVEL-C-LEVEL": "C-level", "C-LEVEL-VICE-PRESIDENT": "Vice president", "C-LEVEL-DIRECTOR": "Director", "C-LEVEL-MANAGER": "Manager",
         "C-LEVEL-BUS-VICE-PRESIDENT": "Bus. vice president", "C-LEVEL-BUS-DIRECTOR": "Bus. director", "C-LEVEL-BUS-MANAGER": "Bus. manager",
         "C-LEVEL-IT-C-LEVEL": "IT C-level", "C-LEVEL-IT-DIRECTOR": "IT director", "C-LEVEL-IT-MANAGER": "IT manager"}


def cnts(gp, it, g, order):
    q = gp[(gp["item"] == it) & (gp.cohort == g)].dropna(subset=["o"])
    base = int(round(float(q.base.astype(float).iloc[0])))
    sh = {int(o): float(s) for o, s in zip(q.o, q.share_f)}
    return [int(round(sh.get(o, 0.0) * base)) for o in order]


def main():
    valid = set(lc.rd("06_visualization/inventory/valid.csv").combo_id)
    for it, _, _, _ in ITEMS:
        assert f"IS04:{it}" in valid, it
    gp, qm = lc.gate_profile(), lc.question_map()
    rows = []
    for fam, gs in DIMS.items():
        cnt = {(g, it): cnts(gp, it, g, order) for g in gs for it, _, order, _ in ITEMS}
        for focal in gs:
            for other in gs:
                if other == focal:
                    continue
                for it, gate, order, worse in ITEMS:
                    od = lc.ordinal_dominance(cnt[(focal, it)], cnt[(other, it)])
                    toward_worse = od["delta"] < 0 if worse == "lower" else od["delta"] > 0
                    p1 = od["p"] / 2 if toward_worse else 1 - od["p"] / 2
                    rows.append({"family": fam, "focal": SHORT[focal], "other": SHORT[other], "item": it, "gate": gate,
                                 "item_label_VERBATIM": lc.item_text(it, qm), "worse_direction_INFERRED": f"{worse} on the coded scale",
                                 "combo_proxy": f"IS04:{it}", "delta_focal_vs_other": round(od["delta"], 4), "focal_leans_worse": bool(toward_worse),
                                 "p_two_brunner_munzel": round(od["p"], 5), "p_one_sided_worse": round(p1, 5)})
    I = pd.DataFrame(rows)
    lc.write_csv(I, f"{OID}_items.csv")

    mrows = []
    for (fam, focal), q in I.groupby(["family", "focal"], sort=False):
        for scope, qq in [("all partners, all gates", q)] + [(f"vs {o}", q[q.other == o]) for o in q.other.unique()] + \
                         [(f"gate {g}", q[q.gate == g]) for g in ["Agree", "Vision", "Case"]]:
            m = lc.merge_p(qq.p_one_sided_worse.values)
            mrows.append({"family": fam, "focal": focal, "scope": scope, "m": m["m"], "leans_worse": int(qq.focal_leans_worse.sum()),
                          "merged_2x_mean_VovkWang": round(m["arith2"], 4), "merged_e_x_geomean_VovkWang": round(m["geom_e"], 4),
                          "bonferroni": round(m["bonferroni"], 4), "cauchy_sensitivity": round(m["cauchy"], 4),
                          "valid_merged_p": round(min(m["arith2"], m["geom_e"], m["bonferroni"]), 4)})
    M = pd.DataFrame(mrows)
    M["note"] = "valid_merged_p = the smallest of three mergers each valid under any dependence; taking the smallest of three costs at most a factor 3 (reported, not applied)"
    lc.write_csv(M, f"{OID}_merged.csv")

    def get(fam, focal, scope="all partners, all gates"):
        return M[(M.family == fam) & (M.focal == focal) & (M.scope == scope)].iloc[0]

    vp, bvp = get("Level — combined", "Vice president"), get("Level — business", "Bus. vice president")
    ctrl = M[(M.scope == "all partners, all gates") & (M.family == "Level — combined")]
    lc.write_summary(OID, [
        ["items", len(ITEMS), "Q8_1–Q8_7, Q9 (Agree); Q12_1–Q12_9, Q14, Q17 (Vision); Q18 (Case)"],
        ["vp_all", f"{vp.leans_worse} of {vp.m} lean worse", f"merged p: 2×mean {vp['merged_2x_mean_VovkWang']}; e×GM {vp['merged_e_x_geomean_VovkWang']}; Bonferroni {vp.bonferroni}; Cauchy (sensitivity) {vp.cauchy_sensitivity}"],
        ["vp_valid_merged_p", vp.valid_merged_p, "smallest valid merger; × 3 for having chosen the smallest = " + f"{min(1, 3 * vp.valid_merged_p):.4f}"],
        ["vp_by_partner", "; ".join(f"{r.scope} {r.leans_worse}/{r.m}, e×GM {r.merged_e_x_geomean_VovkWang}" for r in M[(M.family == 'Level — combined') & (M.focal == 'Vice president') & M.scope.str.startswith('vs')].itertuples()), ""],
        ["vp_by_gate", "; ".join(f"{r.scope} {r.leans_worse}/{r.m}, e×GM {r.merged_e_x_geomean_VovkWang}" for r in M[(M.family == 'Level — combined') & (M.focal == 'Vice president') & M.scope.str.startswith('gate')].itertuples()), ""],
        ["bus_vp_all", f"{bvp.leans_worse} of {bvp.m} lean worse", f"merged p: 2×mean {bvp['merged_2x_mean_VovkWang']}; e×GM {bvp['merged_e_x_geomean_VovkWang']}; Bonferroni {bvp.bonferroni}"],
        ["control_levels", "; ".join(f"{r.focal} {r.leans_worse}/{r.m} (valid merged p {r.valid_merged_p})" for r in ctrl.itertuples()), "each level as focal group against the rest of the combined dimension"],
        ["control_it", "; ".join(f"{r.focal} {r.leans_worse}/{r.m} (valid merged p {r.valid_merged_p})" for r in M[(M.scope == 'all partners, all gates') & (M.family == 'Level — IT')].itertuples()), "IT vice presidents (12) not compared"],
        ["vp_lowest_item_p", "; ".join(f"{r.item} vs {r.other} {r.p_one_sided_worse:.4f}" for r in I[(I.family == 'Level — combined') & (I.focal == 'Vice president')].nsmallest(4, 'p_one_sided_worse').itertuples()), "one-sided, worse direction"],
    ])

    # ---- visual: leans-worse share (bar, hatched) and valid merged p (marker) per focal level; dashed line at 0.05
    lc.setup_plot()
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(12.5, 4.6), gridspec_kw={"width_ratios": [1.1, 1]})
    C = M[M.scope == "all partners, all gates"].reset_index(drop=True)
    y = np.arange(len(C))
    a1.barh(y, C.leans_worse / C.m, color=[lc.C2 if "vice" in f.lower() else lc.C6 for f in C.focal], hatch="//", edgecolor=lc.INK, lw=0.5)
    for i, r in C.iterrows():
        a1.text(r.leans_worse / r.m + 0.01, i, f"{r.leans_worse}/{r.m}", va="center", fontsize=8)
    a1.axvline(0.5, color=lc.MUTED, ls=":", lw=1)
    a1.set_yticks(y)
    a1.set_yticklabels([f"{r.focal} ({r.family.split('— ')[1]})" for r in C.itertuples()], fontsize=8)
    a1.invert_yaxis()
    a1.set_xlim(0, 1.05)
    a1.set_xlabel("share of comparisons leaning to the worse experience (sign only)", fontsize=9)
    a2.scatter(C.valid_merged_p, y, marker="D", s=40, color=[lc.C2 if "vice" in f.lower() else lc.C1 for f in C.focal], edgecolor=lc.INK, zorder=3)
    a2.scatter(C.cauchy_sensitivity, y, marker="x", s=30, color=lc.MUTED, label="Cauchy combination (sensitivity, not valid under dependence)", zorder=2)
    for i, r in C.iterrows():
        a2.text(r.valid_merged_p * 1.25, i - 0.2, f"{r.valid_merged_p:.3f}", fontsize=7.5)
    a2.axvline(0.05, color=lc.INK, ls="--", lw=0.8)
    a2.set_xscale("log")
    a2.set_xlim(1e-4, 1.5)
    a2.set_xticks([1e-4, 1e-3, 1e-2, 0.05, 0.2, 1])
    a2.set_xticklabels(["0.0001", "0.001", "0.01", "0.05", "0.2", "1"])
    a2.minorticks_off()
    a2.set_yticks(y)
    a2.set_yticklabels([])
    a2.invert_yaxis()
    a2.set_xlabel("merged one-sided p, valid under any dependence (◆ smallest of three)", fontsize=9)
    a2.legend(fontsize=7, frameon=False, loc="lower left")
    fig.suptitle("Do the levels' 'worse experience' leans add up? 20 items from Agree to Case, merged without assuming how items correlate", x=0.01, ha="left", fontsize=10.5)
    lc.footer(fig, f"{OID} · LM18 (candidate): p-values merged under arbitrary dependence (Vovk & Wang 2020) · per item Brunner–Munzel on reconstructed counts, one-sided "
              "toward the worse experience (orientation authored before results) · each focal level against every other usable level of its dimension · "
              "levels are the study's breakouts; no respondent given a level", y=-0.04)
    lc.save(fig, f"{OID}_merged.svg")
    print(C[["family", "focal", "m", "leans_worse", "merged_2x_mean_VovkWang", "merged_e_x_geomean_VovkWang", "bonferroni", "cauchy_sensitivity"]].to_string())


if __name__ == "__main__":
    main()
