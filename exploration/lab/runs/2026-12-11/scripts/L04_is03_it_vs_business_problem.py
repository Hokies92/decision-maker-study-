#!/usr/bin/env python3
"""L20261211-04 — IS03 two-proportion test between groups: the study's stakeholder line, mirrored. A vendor's persona says:
bring the IT problem to the IT decision-maker and the business problem to the business decision-maker. When decision-makers take
an appointment, does the IT decision-maker take it for the IT problem and the business decision-maker for the business problem?

Items (Q7 'For what reasons do you to take an appointment?', VERBATIM, several answers):
  Q7_2 'The vendor addressed a business problem that I currently have.'
  Q7_3 'The vendor addressed an IT problem that I currently have.'
  (Q7_1, Q7_4–Q7_7 tested the same way for context.)
Method: IS03 Two-proportion test between groups (Agresti 2013, §2.2; Benjamini & Hochberg 1995). Engine combinations IS03:Q7_1 …
IS03:Q7_7 (valid_with_condition: non-overlapping groups only, R06; n >= 25, R05). Groups: function (ITDM n = 160 vs BDM n = 159);
and, within a level, IT vs business where both groups have n >= 25 (Director 70 vs 81; Manager 44 vs 30). Vice president (IT 12)
and C-level (business 18) are shown, never tested. Counts reconstructed as round(share × n). Every expected count >= 5 (R15). All
tests corrected together (BH). Within one group, Q7_2 against Q7_3 is judged by the worst-case SE for two shares from the same
people (lab_common.bound_check) — a description, not a test. No respondent is given a level or stakeholder type; the function and
level are the published groups' own.
Writes outputs/L20261211-04_tests.csv, _q7_by_function.csv, _mirror.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-11/scripts/L04_is03_it_vs_business_problem.py
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.stats import norm  # noqa: E402

OID = "L20261211-04"
ITEMS = [f"Q7_{i}" for i in range(1, 8)]
FOCUS = ["Q7_2", "Q7_3"]
PAIRS = [("Function", "C-FUNCTION-ITDM", "C-FUNCTION-BDM", ITEMS),
         ("Director", "C-LEVEL-IT-DIRECTOR", "C-LEVEL-BUS-DIRECTOR", FOCUS),
         ("Manager", "C-LEVEL-IT-MANAGER", "C-LEVEL-BUS-MANAGER", FOCUS)]
SHOWN_ONLY = [("Vice president", "C-LEVEL-IT-VICE-PRESIDENT", "C-LEVEL-BUS-VICE-PRESIDENT"), ("C-level", "C-LEVEL-IT-C-LEVEL", "C-LEVEL-BUS-C-LEVEL")]


def share(gp, item, cid):
    return float(gp[(gp["item"] == item) & (gp.cohort == cid)].share_f.iloc[0])


def two_prop(x1, n1, x2, n2):
    p1, p2 = x1 / n1, x2 / n2
    p = (x1 + x2) / (n1 + n2)
    se = math.sqrt(p * (1 - p) * (1 / n1 + 1 / n2))
    z = (p1 - p2) / se if se > 0 else float("nan")
    exp_min = min(n1 * p, n1 * (1 - p), n2 * p, n2 * (1 - p))
    return z, float(2 * norm.sf(abs(z))), exp_min


def main():
    gp = lc.gate_profile()
    coh = lc.cohorts()
    qm = lc.question_map()
    tests = []
    for lab, it_c, bus_c, items in PAIRS:
        n1, n2 = int(coh.loc[it_c, "n_i"]), int(coh.loc[bus_c, "n_i"])
        for it in items:
            p1, p2 = share(gp, it, it_c), share(gp, it, bus_c)
            x1, x2 = int(round(p1 * n1)), int(round(p2 * n2))
            z, p, em = two_prop(x1, n1, x2, n2)
            tests.append({"comparison": lab, "item": it, "item_text_VERBATIM": lc.item_text(it, qm), "it_group": it_c, "n_it": n1, "share_it": round(p1, 4),
                          "count_it": x1, "business_group": bus_c, "n_business": n2, "share_business": round(p2, 4), "count_business": x2,
                          "diff_it_minus_business": round(p1 - p2, 4), "z": round(z, 4), "p": p, "min_expected": round(em, 2), "expected_ok_R15": bool(em >= 5),
                          "combo_id": f"IS03:{it}"})
    T = pd.DataFrame(tests)
    T["p_bh"] = lc.bh(T.p.values)
    T["significant_bh"] = T.p_bh < 0.05
    T["p"] = T.p.round(6)
    T["p_bh"] = T.p_bh.round(6)
    lc.write_csv(T, f"{OID}_tests.csv")

    # within-group order of the two problems, every function and level group (shown, not tested)
    groups = [lc.ALL, "C-FUNCTION-ITDM", "C-FUNCTION-BDM"] + [g for _, a, b, _ in PAIRS[1:] for g in (a, b)] + [g for _, a, b in SHOWN_ONLY for g in (a, b)]
    rows = []
    for g in groups:
        n = int(coh.loc[g, "n_i"])
        for it in ITEMS:
            p = share(gp, it, g)
            lo, hi = lc.wilson(p, n)
            rows.append({"cohort": g, "group": lc.label(g, coh), "n": n, "usable_n25": bool(n >= lc.MIN_N), "item": it, "share": round(p, 4),
                         "wilson_lo": round(lo, 4), "wilson_hi": round(hi, 4)})
    B = pd.DataFrame(rows)
    W = B.pivot_table(index="cohort", columns="item", values="share", aggfunc="first")
    sep = []
    for g in groups:
        n = int(coh.loc[g, "n_i"])
        d, se, ok = lc.bound_check(W.loc[g, "Q7_2"], W.loc[g, "Q7_3"], n)
        sep.append({"cohort": g, "q7_2_minus_q7_3": round(W.loc[g, "Q7_2"] - W.loc[g, "Q7_3"], 4), "worstcase_se": round(se, 4), "separated": bool(ok and n >= lc.MIN_N)})
    B = B.merge(pd.DataFrame(sep), on="cohort")
    lc.write_csv(B, f"{OID}_q7_by_function.csv")

    Tf = T[T.comparison == "Function"].set_index("item")
    S = pd.DataFrame(sep).set_index("cohort")
    lc.write_summary(OID, [
        ["all_q7_2_q7_3", f"Q7_2 {W.loc[lc.ALL, 'Q7_2']:.3f}; Q7_3 {W.loc[lc.ALL, 'Q7_3']:.3f}", f"business problem minus IT problem {S.loc[lc.ALL, 'q7_2_minus_q7_3']:+.3f}; "
         f"worst-case SE {S.loc[lc.ALL, 'worstcase_se']:.3f}; separated {bool(S.loc[lc.ALL, 'separated'])}"],
        ["itdm_q7_2_q7_3", f"Q7_2 {W.loc['C-FUNCTION-ITDM', 'Q7_2']:.3f}; Q7_3 {W.loc['C-FUNCTION-ITDM', 'Q7_3']:.3f}",
         f"business minus IT {S.loc['C-FUNCTION-ITDM', 'q7_2_minus_q7_3']:+.3f}; separated {bool(S.loc['C-FUNCTION-ITDM', 'separated'])}"],
        ["bdm_q7_2_q7_3", f"Q7_2 {W.loc['C-FUNCTION-BDM', 'Q7_2']:.3f}; Q7_3 {W.loc['C-FUNCTION-BDM', 'Q7_3']:.3f}",
         f"business minus IT {S.loc['C-FUNCTION-BDM', 'q7_2_minus_q7_3']:+.3f}; separated {bool(S.loc['C-FUNCTION-BDM', 'separated'])}"],
        ["function_q7_2", f"ITDM {Tf.loc['Q7_2', 'share_it']:.3f} vs BDM {Tf.loc['Q7_2', 'share_business']:.3f}", f"z {Tf.loc['Q7_2', 'z']:.2f}; p {Tf.loc['Q7_2', 'p']:.4f}; p_BH {Tf.loc['Q7_2', 'p_bh']:.4f}"],
        ["function_q7_3", f"ITDM {Tf.loc['Q7_3', 'share_it']:.3f} vs BDM {Tf.loc['Q7_3', 'share_business']:.3f}", f"z {Tf.loc['Q7_3', 'z']:.2f}; p {Tf.loc['Q7_3', 'p']:.4f}; p_BH {Tf.loc['Q7_3', 'p_bh']:.4f}"],
        ["q7_3_function_effect", f"phi {abs(Tf.loc['Q7_3', 'z']) / (319 ** 0.5):.3f}; tau {(Tf.loc['Q7_3', 'z'] ** 2) / 319:.3f}",
         "2 × 2 effect size from z (phi = |z|/sqrt(N)); for a 2 × 2 table Goodman–Kruskal tau = phi² (to set beside L20261210-07, whose largest tau was 0.079)"],
        ["tests", len(T), f"function × 7 items; Director and Manager × Q7_2, Q7_3; every expected count >= 5: {bool(T.expected_ok_R15.all())}"],
        ["significant_bh", int(T.significant_bh.sum()), "; ".join(f"{r.comparison} {r.item} (IT {r.share_it:.3f} vs business {r.share_business:.3f}, p_BH {r.p_bh:.4f})"
                                                           for r in T[T.significant_bh].itertuples()) or "none"],
        ["level_pairs", "; ".join(f"{r.comparison} {r.item}: IT {r.share_it:.3f} vs business {r.share_business:.3f} (p_BH {r.p_bh:.3f})" for r in T[T.comparison != "Function"].itertuples()),
         "within a level, IT vs business"],
        ["groups_business_problem_first", "; ".join(f"{lc.label(g, coh, short=True) if g != lc.ALL else 'All'}{'' if g in ('C-FUNCTION-ITDM', 'C-FUNCTION-BDM', lc.ALL) else ' (' + coh.loc[g, 'dimension_id'].replace('D-LEVEL-', '') + ')'} "
                                                     f"{S.loc[g, 'q7_2_minus_q7_3']:+.3f}{'*' if S.loc[g, 'separated'] else ''}" for g in groups),
         "Q7_2 minus Q7_3 in each group; * = beyond the worst-case SE (n >= 25 only)"],
        ["shown_not_tested", "; ".join(f"{lab}: IT n {int(coh.loc[a, 'n_i'])}, business n {int(coh.loc[b, 'n_i'])}" for lab, a, b in SHOWN_ONLY), "a group below n = 25 on one side (R05)"],
    ])

    # ---- visual: left — Q7_2 and Q7_3 for IT and business groups (dumbbells with Wilson intervals); right — all Q7 by function
    lc.setup_plot()
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(18, 7.5), gridspec_kw={"width_ratios": [1, 1], "wspace": 1.0})
    fig.subplots_adjust(top=0.84)
    rowsg = [("All 319", lc.ALL), ("ITDM", "C-FUNCTION-ITDM"), ("BDM", "C-FUNCTION-BDM"),
             ("Manager — IT", "C-LEVEL-IT-MANAGER"), ("Manager — business", "C-LEVEL-BUS-MANAGER"),
             ("Director — IT", "C-LEVEL-IT-DIRECTOR"), ("Director — business", "C-LEVEL-BUS-DIRECTOR"),
             ("Vice president — IT (n<25)", "C-LEVEL-IT-VICE-PRESIDENT"), ("Vice president — business", "C-LEVEL-BUS-VICE-PRESIDENT"),
             ("C-level — IT", "C-LEVEL-IT-C-LEVEL"), ("C-level — business (n<25)", "C-LEVEL-BUS-C-LEVEL")]
    Bi = B.set_index(["cohort", "item"])
    y = np.arange(len(rowsg))[::-1]
    for yi, (lab, g) in zip(y, rowsg):
        small = int(coh.loc[g, "n_i"]) < lc.MIN_N
        p2, p3 = Bi.loc[(g, "Q7_2"), "share"], Bi.loc[(g, "Q7_3"), "share"]
        a1.plot([p3, p2], [yi, yi], color=lc.GRID, lw=3, zorder=1)
        for it, mk, col, dy in (("Q7_2", "D", lc.C1, 0.12), ("Q7_3", "s", lc.C2, -0.12)):
            r = Bi.loc[(g, it)]
            a1.hlines(yi + dy, r.wilson_lo, r.wilson_hi, color=col, lw=1, alpha=0.7)
            a1.scatter(r.share, yi + dy, marker=mk, s=40, color="white" if small else col, edgecolor=col, lw=1.4, zorder=3)
        a1.text(1.02, yi, f"{(p2 - p3) * 100:+.0f}{'*' if S.loc[g, 'separated'] else ''}", va="center", fontsize=8)
    a1.scatter([], [], marker="D", color=lc.C1, label="Q7_2 business problem")
    a1.scatter([], [], marker="s", color=lc.C2, label="Q7_3 IT problem")
    a1.scatter([], [], marker="o", facecolor="white", edgecolor=lc.MUTED, label="hollow = group n < 25 (shown, never compared)")
    a1.set_yticks(y)
    a1.set_yticklabels([l for l, _ in rowsg], fontsize=8.5)
    a1.set_xlim(0, 1)
    a1.set_xlabel("Share choosing the reason (Wilson 95%); right margin: business minus IT, points (* beyond the worst-case SE)")
    a1.legend(loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=2, fontsize=7.8, frameon=False)
    a1.set_title("The two problems, in IT and business groups", loc="left", fontsize=10)
    a1.grid(axis="x", color=lc.GRID, lw=0.5)
    # right: all Q7 items, ITDM vs BDM, BH marks
    yy = np.arange(len(ITEMS))[::-1]
    for yi, it in zip(yy, ITEMS):
        r = Tf.loc[it]
        a2.plot([r.share_it, r.share_business], [yi, yi], color=lc.GRID, lw=3, zorder=1)
        a2.scatter(r.share_it, yi, marker="^", s=46, color=lc.C3, zorder=3)
        a2.scatter(r.share_business, yi, marker="o", s=46, color=lc.C4, zorder=3)
        a2.text(1.02, yi, f"p_BH {('<0.001' if r.p_bh < 0.001 else f'{r.p_bh:.3f}')}{' ●' if r.significant_bh else ''}", va="center", fontsize=8)
    a2.scatter([], [], marker="^", color=lc.C3, label="ITDM (n = 160)")
    a2.scatter([], [], marker="o", color=lc.C4, label="BDM (n = 159)")
    a2.set_yticks(yy)
    a2.set_yticklabels([f"{it} {lc.short(lc.item_text(it, qm), 46)}" for it in ITEMS], fontsize=8)
    for t, it in zip(a2.get_yticklabels(), ITEMS):
        if it in FOCUS:
            t.set_fontweight("bold")
    a2.set_xlim(0, 1)
    a2.set_xlabel("Share choosing the reason; right margin: BH-adjusted p (● < 0.05)")
    a2.legend(loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=2, fontsize=7.8, frameon=False)
    a2.set_title("Every reason, ITDM vs BDM (two-proportion tests)", loc="left", fontsize=10)
    a2.grid(axis="x", color=lc.GRID, lw=0.5)
    fig.text(0.01, 0.95, "Q7 'For what reasons do you to take an appointment?' — does each decision-maker take the meeting for the problem a persona would assign them?",
             fontsize=11, ha="left")
    lc.footer(fig, f"{OID} · IS03 two-proportion test (Agresti 2013), Benjamini–Hochberg over {len(T)} tests · data outputs/{OID}_tests.csv, outputs/{OID}_q7_by_function.csv · "
              "non-overlapping groups, n >= 25 (R05, R06); expected counts >= 5 (R15) · counts reconstructed from group shares · several answers: shares do not add to 100% · "
              "function and level are the published groups', not assigned to anyone", y=-0.06)
    lc.save(fig, f"{OID}_mirror.svg")
    print(T[["comparison", "item", "share_it", "share_business", "z", "p_bh", "expected_ok_R15"]].to_string())
    print(S)


if __name__ == "__main__":
    main()
