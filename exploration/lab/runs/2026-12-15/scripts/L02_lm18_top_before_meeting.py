#!/usr/bin/env python3
"""L20261215-02 — LM18 merging p-values under arbitrary dependence, translated from the meeting onward (L20261214-03) to the gates
before it: does the C-level answer more favourably to vendors at Baseline and Access too (PT43 translated)?

Lead named on 2026-12-14: PT43 reads that the C-level reports the better experience from the meeting to the case (Q8–Q18), against
every other level. Translated along the gates: on the decision-maker's own openness to vendors before and at the first meeting —
Baseline Q2 (spending with strategic providers), Access Q3_1–Q3_6 (responding to each contact method), Q4_1–Q4_4 (initiating a meeting
after each kind of referral), Q5 (share of meeting requests screened out by staff), Q6 (appointments accepted in a typical week), and
Agree Q10 (accepting follow-on meetings, not read on 2026-12-14) — does the same top-to-rest shape appear?
Orientation authored before results (INFERRED): 'less open to vendors' = Q2 a later answer (less spending with strategic providers);
Q3, Q4, Q10 a lower frequency; Q5 a higher screened-out band; Q6 fewer appointments. 14 items, each IS04-valid (checked), ordered,
one answer or grid. Per item and pair: Agresti/Cliff delta and two-sided Brunner–Munzel p (lab_common.ordinal_dominance) on
reconstructed counts; one-sided p toward 'less open' is p/2 when the observed delta points that way, else 1 − p/2. Merged per focal
level with the mergers valid under any dependence (Vovk & Wang 2020: 2 × mean; e × geometric mean; Bonferroni); Cauchy (Liu & Xie 2020)
as a sensitivity only. Every level of each dimension is the focal group in turn (the control adopted on 2026-12-14). Business C-level
(18) and IT vice presidents (12) are below n = 25: not compared (R05).
Structure carried from L20261214-03 (commit 83960a2); only the items, their orientation and the gate split changed.
Writes outputs/L20261215-02_items.csv, _merged.csv, _merged.svg, _summary.csv.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261215-02"
ITEMS = ([("Q2", "Baseline", [1, 2, 3, 4, 5, 6], "higher")]
         + [(f"Q3_{i}", "Access", [1, 2, 3, 4], "lower") for i in range(1, 7)]
         + [(f"Q4_{i}", "Access", [1, 2, 3, 4], "lower") for i in range(1, 5)]
         + [("Q5", "Access", [1, 2, 3, 4, 5], "higher"), ("Q6", "Access", list(range(1, 15)), "lower"), ("Q10", "Agree", [1, 2, 3, 4], "lower")])
GATES = ["Baseline", "Access", "Agree"]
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
                                 "item_label_VERBATIM": lc.item_text(it, qm), "less_open_direction_INFERRED": f"{worse} on the coded scale",
                                 "combo_proxy": f"IS04:{it}", "delta_focal_vs_other": round(od["delta"], 4), "focal_leans_less_open": bool(toward_worse),
                                 "p_two_brunner_munzel": float(f"{od['p']:.6g}"), "p_one_sided_less_open": float(f"{p1:.6g}")})
    I = pd.DataFrame(rows)
    lc.write_csv(I, f"{OID}_items.csv")

    mrows = []
    for (fam, focal), q in I.groupby(["family", "focal"], sort=False):
        for scope, qq in [("all partners, all gates", q)] + [(f"vs {o}", q[q.other == o]) for o in q.other.unique()] + \
                         [(f"gate {g}", q[q.gate == g]) for g in GATES]:
            m = lc.merge_p(qq.p_one_sided_less_open.values)
            mo = lc.merge_p(np.where(qq.focal_leans_less_open.values, 1 - qq.p_two_brunner_munzel.values / 2, qq.p_two_brunner_munzel.values / 2))
            mrows.append({"family": fam, "focal": focal, "scope": scope, "m": m["m"], "leans_less_open": int(qq.focal_leans_less_open.sum()),
                          "merged_2x_mean_VovkWang": float(f"{m['arith2']:.4g}"), "merged_e_x_geomean_VovkWang": float(f"{m['geom_e']:.4g}"),
                          "bonferroni": float(f"{m['bonferroni']:.4g}"), "cauchy_sensitivity": float(f"{m['cauchy']:.4g}"),
                          "valid_merged_p": float(f"{min(m['arith2'], m['geom_e'], m['bonferroni']):.4g}"),
                          "valid_merged_p_more_open": float(f"{min(mo['arith2'], mo['geom_e'], mo['bonferroni']):.4g}")})
    M = pd.DataFrame(mrows)
    M["note"] = ("valid_merged_p = the smallest of three mergers each valid under any dependence, toward 'less open'; valid_merged_p_more_open = the same toward "
                 "'more open' (added after the first run showed the C-level leaning more open on most items); taking the smallest of three and both directions costs at most a factor 6 (reported, not applied)")
    lc.write_csv(M, f"{OID}_merged.csv")

    def get(fam, focal, scope="all partners, all gates"):
        return M[(M.family == fam) & (M.focal == focal) & (M.scope == scope)].iloc[0]

    c = get("Level — combined", "C-level")
    ctrl = M[(M.scope == "all partners, all gates") & (M.family == "Level — combined")]
    ci = I[(I.family == "Level — combined") & (I.focal == "C-level")]
    lc.write_summary(OID, [
        ["items", len(ITEMS), "Q2 (Baseline); Q3_1–Q3_6, Q4_1–Q4_4, Q5, Q6 (Access); Q10 (Agree)"],
        ["c_level_all", f"{c.leans_less_open} of {c.m} lean less open", f"merged p: 2×mean {c['merged_2x_mean_VovkWang']}; e×GM {c['merged_e_x_geomean_VovkWang']}; Bonferroni {c.bonferroni}; Cauchy (sensitivity) {c.cauchy_sensitivity}"],
        ["c_level_more_open_items", int((~ci.focal_leans_less_open).sum()), f"of {len(ci)} C-level comparisons lean MORE open"],
        ["c_level_by_gate", "; ".join(f"{r.scope} {r.leans_less_open}/{r.m}" for r in M[(M.family == 'Level — combined') & (M.focal == 'C-level') & M.scope.str.startswith('gate')].itertuples()), "comparisons leaning less open, by gate"],
        ["control_levels", "; ".join(f"{r.focal} {r.leans_less_open}/{r.m} (less open p {r.valid_merged_p:.3g}; more open p {r.valid_merged_p_more_open:.3g})" for r in ctrl.itertuples()), "each level as focal group against the rest of the combined dimension"],
        ["c_level_more_open_p", c.valid_merged_p_more_open, f"smallest valid merger toward MORE open; × 6 for choosing among three mergers and two directions = {min(1, 6 * c.valid_merged_p_more_open):.4g}"],
        ["control_it", "; ".join(f"{r.focal} {r.leans_less_open}/{r.m} (valid merged p {r.valid_merged_p})" .replace("(valid merged p", "(less open p") for r in M[(M.scope == 'all partners, all gates') & (M.family == 'Level — IT')].itertuples()) + " | more open p: " + "; ".join(f"{r.focal} {r.valid_merged_p_more_open:.3g}" for r in M[(M.scope == 'all partners, all gates') & (M.family == 'Level — IT')].itertuples()), "IT vice presidents (12) not compared"],
        ["control_bus", "; ".join(f"{r.focal} {r.leans_less_open}/{r.m} (valid merged p {r.valid_merged_p})" .replace("(valid merged p", "(less open p") for r in M[(M.scope == 'all partners, all gates') & (M.family == 'Level — business')].itertuples()) + " | more open p: " + "; ".join(f"{r.focal} {r.valid_merged_p_more_open:.3g}" for r in M[(M.scope == 'all partners, all gates') & (M.family == 'Level — business')].itertuples()), "business C-level (18) not compared"],
        ["levels_passing_05", "; ".join(f"{r.focal} ({r.family.split('— ')[1]})" for r in M[(M.scope == 'all partners, all gates') & (M.valid_merged_p < 0.05)].itertuples()) or "none", "valid merged p < 0.05 toward less open (before the × 3 for choosing the smallest merger)"],
        ["lowest_item_p", "; ".join(f"{r.focal} vs {r.other} {r.item} {r.p_one_sided_less_open:.4f}" for r in I[I.family == 'Level — combined'].nsmallest(5, 'p_one_sided_less_open').itertuples()), "one-sided, toward less open"],
        ["c_level_most_open_items", "; ".join(f"{r.item} vs {r.other} delta {r.delta_focal_vs_other}" for r in ci.assign(o=ci.p_one_sided_less_open).nlargest(5, 'o').itertuples()), "C-level comparisons leaning most toward MORE open"],
    ])

    # ---- visual: leans-worse share (bar, hatched) and valid merged p (marker) per focal level; dashed line at 0.05
    lc.setup_plot()
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(12.5, 4.6), gridspec_kw={"width_ratios": [1.1, 1]})
    C = M[M.scope == "all partners, all gates"].reset_index(drop=True)
    y = np.arange(len(C))
    a1.barh(y, C.leans_less_open / C.m, color=[lc.C2 if "c-level" in f.lower() else lc.C6 for f in C.focal], hatch="//", edgecolor=lc.INK, lw=0.5)
    for i, r in C.iterrows():
        a1.text(r.leans_less_open / r.m + 0.01, i, f"{r.leans_less_open}/{r.m}", va="center", fontsize=8)
    a1.axvline(0.5, color=lc.MUTED, ls=":", lw=1)
    a1.set_yticks(y)
    a1.set_yticklabels([f"{r.focal} ({r.family.split('— ')[1]})" for r in C.itertuples()], fontsize=8)
    a1.invert_yaxis()
    a1.set_xlim(0, 1.05)
    a1.set_xlabel("share of comparisons leaning less open to vendors (sign only)", fontsize=9)
    a2.scatter(C.valid_merged_p, y - 0.15, marker="D", s=40, color=[lc.C2 if "c-level" in f.lower() else lc.C1 for f in C.focal], edgecolor=lc.INK, zorder=3,
               label="◆ toward 'less open' (smallest valid merger)")
    a2.scatter(C.valid_merged_p_more_open, y + 0.15, marker="^", s=40, facecolor="white", edgecolor=[lc.C2 if "c-level" in f.lower() else lc.C1 for f in C.focal], lw=1.3, zorder=3,
               label="△ toward 'more open' (smallest valid merger)")
    for i, r in C.iterrows():
        a2.text(max(r.valid_merged_p, 1e-6) * 1.3, i - 0.15, f"{r.valid_merged_p:.2g}", fontsize=7, va="center")
        a2.text(max(r.valid_merged_p_more_open, 1e-6) * 1.3, i + 0.18, f"{r.valid_merged_p_more_open:.2g}", fontsize=7, va="center", color=lc.MUTED)
    a2.axvline(0.05, color=lc.INK, ls="--", lw=0.8)
    a2.set_xscale("log")
    a2.set_xlim(1e-6, 3)
    a2.set_xticks([1e-6, 1e-4, 1e-2, 0.05, 1])
    a2.set_xticklabels(["0.000001", "0.0001", "0.01", "0.05", "1"])
    a2.minorticks_off()
    a2.set_yticks(y)
    a2.set_yticklabels([])
    a2.invert_yaxis()
    a2.set_xlabel("merged one-sided p, valid under any dependence (smallest of three mergers, each direction)", fontsize=9)
    a2.legend(fontsize=7, frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.13), ncol=2)
    fig.suptitle("Before the meeting: which level leans less open to vendors? 14 items, Baseline → Access → Agree (Q10), merged without assuming how items correlate", x=0.01, ha="left", fontsize=10.5)
    lc.footer(fig, f"{OID} · LM18 (candidate), translated from L20261214-03: p-values merged under arbitrary dependence (Vovk & Wang 2020) · per item Brunner–Munzel on reconstructed counts, one-sided "
              "toward less open to vendors (orientation authored before results) · each focal level against every other usable level of its dimension · "
              "levels are the study's breakouts; no respondent given a level", y=-0.1)
    lc.save(fig, f"{OID}_merged.svg")
    print(C[["family", "focal", "m", "leans_less_open", "merged_2x_mean_VovkWang", "merged_e_x_geomean_VovkWang", "bonferroni", "cauchy_sensitivity"]].to_string())


if __name__ == "__main__":
    main()
