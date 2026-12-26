#!/usr/bin/env python3
"""L20261225-03 — DC02 stated importance of attributes, from the vendor's own vantage (identity): does the vendor's tier key —
company size — predict what decision-makers call important, and a differentiator, in a meeting with a salesperson (Q13)?

Question. Vendors tier accounts by size: enterprise accounts get the insight-led, 'teach them something' motion; smaller accounts get the
efficient, well-structured pitch. Taken on its own terms (identity): if the tier key is the right lens at the meeting, the teaching items
should be differentiators more often the larger the company, and structure and timing more often the smaller.
Predictions (INFERRED, fixed before reading): rising with company size — Q13_4 new knowledge, Q13_5 teaches a new way, Q13_6 insights
outside their products, Q13_8 changes my mind or teaches me, Q13_9 a new or better way; falling — Q13_2 well structured and to the point,
Q13_7 what I was looking for at that point in time; no prediction — Q13_1 a conversation, Q13_3 my business problems.
Design (stated before results): DC02 on Q13_1 … Q13_9 (scale: 'Not important' / 'Important, but not a differentiator' / 'Important, and
a differentiator'). Primary line: company employees (1–4,999: 96; 5,000–19,999: 94; 20,000+: 129). Robustness line: company revenue,
bands with n >= 25 ($750–999.9M 31; $1–4.9B 79; $5–9.9B 37; $10B+ 117; smaller bands shown only, R05). Test per item and line: IS04
chi-square of homogeneity on the three answers (R15: every expected count >= 5 or not reported); BH across the reported tests. A
prediction is borne out when its item differs beyond BH and the largest band's differentiator share is above (rising) or below
(falling) the smallest band's; reversed when beyond BH the other way. Item order inside each band: DS06-style ranking by differentiator
share, compared by Spearman rho (descriptive).
Added after the first run (stated, exploratory): R15 left most three-answer tables unreported because few say 'Not important'; a
binary reading (differentiator vs not) per item and line is reported beside, with its own BH, as exploration only. The verdicts above
stay on the reading fixed in advance.
Rules: one item per test (R01); non-overlapping bands of one dimension (R06); n >= 25 (R05); groups, not people (R07). No respondent is
given a role level or stakeholder type. The study date is not used.
Writes outputs/L20261225-03_tests.csv, _shares.csv, _tiers.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-25/scripts/L03_dc02_tiers_and_the_meeting.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.stats import spearmanr  # noqa: E402

OID = "L20261225-03"
ITEMS = [f"Q13_{i}" for i in range(1, 10)]
PRED = {"Q13_4": "rising", "Q13_5": "rising", "Q13_6": "rising", "Q13_8": "rising", "Q13_9": "rising", "Q13_2": "falling", "Q13_7": "falling", "Q13_1": "none", "Q13_3": "none"}
LINES = {"D-EMPLOYEES": lc.ORDERED["D-EMPLOYEES"], "D-REVENUE": [c for c in lc.ORDERED["D-REVENUE"]]}


def main():
    gp, coh, qm = lc.gate_profile(), lc.cohorts(), lc.question_map()
    shares, tests = [], []
    for dim, groups in LINES.items():
        use = [g for g in groups if lc.usable(g, coh)]
        for it in ITEMS:
            tab = []
            for g in groups:
                n = lc.base_n(gp, it, g)
                c = lc.counts(gp, it, g, n, options=[1.0, 2.0, 3.0])
                shares.append({"dimension": dim, "cohort": g, "label": coh.loc[g, "label"], "n": n, "usable": g in use, "item": it,
                               "not_important": round(c[0] / n, 4), "important_not_diff": round(c[1] / n, 4), "differentiator": round(c[2] / n, 4),
                               "important_any": round((c[1] + c[2]) / n, 4)})
                if g in use:
                    tab.append(c)
            res = lc.chi_test(tab)
            resb = lc.chi_test([[c[2], c[0] + c[1]] for c in tab])
            d0 = shares[-len(groups):]
            du = [s for s in d0 if s["usable"]]
            tests.append({"dimension": dim, "item": it, "item_text_VERBATIM": lc.item_text(it, qm), "prediction_INFERRED": PRED[it],
                          "groups": len(use), "chi2": round(res["chi2"], 4), "df": res["df"], "p": round(res["p"], 5), "cramers_v": round(res["cramers_v"], 4),
                          "min_expected": round(res["min_expected"], 3), "reported_R15": res["expected_ok"],
                          "diff_smallest": du[0]["differentiator"], "diff_largest": du[-1]["differentiator"], "largest_minus_smallest": round(du[-1]["differentiator"] - du[0]["differentiator"], 4),
                          "detectable_w": round(lc.detectable_w(res["n"], res["df"]), 4),
                          "binary_chi2": round(resb["chi2"], 4), "binary_p": round(resb["p"], 5), "binary_min_expected": round(resb["min_expected"], 3), "binary_reported_R15": resb["expected_ok"], "combo_id": f"DC02:Q13_1+Q13_2+Q13_3+Q13_4+Q13_5+Q13_6+Q13_7+Q13_8+Q13_9"})
    S = pd.DataFrame(shares)
    T = pd.DataFrame(tests)
    rep = T.reported_R15
    adj = dict(zip(T.index[rep], lc.bh(T.loc[rep, "p"])))
    T["p_bh"] = [round(float(adj[i]), 5) if i in adj else "" for i in T.index]
    T["p_bh"] = T["p_bh"].astype(object)
    rb = T.binary_reported_R15
    adjb = dict(zip(T.index[rb], lc.bh(T.loc[rb, "binary_p"])))
    T["binary_p_bh"] = [round(float(adjb[i]), 5) if i in adjb else "" for i in T.index]
    T["binary_p_bh"] = T["binary_p_bh"].astype(object)

    def verdict(r):
        if r.prediction_INFERRED == "none" or not r.reported_R15:
            return "no prediction" if r.prediction_INFERRED == "none" else "not reported (R15)"
        up = r.largest_minus_smallest > 0
        sig = r.p_bh != "" and float(r.p_bh) < 0.05
        if r.prediction_INFERRED == "rising":
            return ("borne out" if up else "reversed") if sig else ("direction as predicted" if up else "direction against")
        return ("borne out" if not up else "reversed") if sig else ("direction as predicted" if not up else "direction against")
    T["verdict"] = [verdict(r) for r in T.itertuples()]
    lc.write_csv(S, f"{OID}_shares.csv")
    lc.write_csv(T, f"{OID}_tests.csv")
    E = T[T.dimension == "D-EMPLOYEES"]
    R = T[T.dimension == "D-REVENUE"]
    se = S[(S.dimension == "D-EMPLOYEES")]
    orders = {g: se[se.cohort == g].set_index("item").differentiator.reindex(ITEMS).values for g in LINES["D-EMPLOYEES"]}
    rho_sl = spearmanr(orders[LINES["D-EMPLOYEES"][0]], orders[LINES["D-EMPLOYEES"][-1]]).statistic
    top = {g: ITEMS[int(np.argmax(v))] for g, v in orders.items()}
    allc = {it: lc.top_share(gp, it, lc.ALL, [3]) for it in ITEMS}
    vc = T[T.prediction_INFERRED != "none"].verdict.value_counts()
    lc.write_summary(OID, [
        ["bases", "1–4,999 employees 96; 5,000–19,999 94; 20,000+ 129", "revenue robustness: $750–999.9M 31; $1–4.9B 79; $5–9.9B 37; $10B+ 117 (bands below 25 shown only)"],
        ["tests_reported", int(rep.sum()), f"of {len(T)} (9 items × 2 lines); not reported (R15): " + ("; ".join(f"{r.item} {r.dimension[2:].lower()} (min exp {r.min_expected:.2f})" for r in T[~rep].itertuples()) or "none")],
        ["bh_below_05", int((T.p_bh.replace("", 1).astype(float) < 0.05).sum()), "; ".join(f"{r.item} {r.dimension[2:].lower()} p {r.p:.4f} V {r.cramers_v:.3f}" for r in T.itertuples() if r.p_bh != "" and float(r.p_bh) < 0.05) or "none"],
        ["p_below_05", int((T.p < 0.05).sum()), "; ".join(f"{r.item} {r.dimension[2:].lower()} p {r.p:.4f}" for r in T.itertuples() if r.p < 0.05) or "none"],
        ["verdicts", "; ".join(f"{k} {v}" for k, v in vc.items()), "7 predictions × 2 lines (borne out / reversed need BH; 'direction' any p)"],
        ["binary_exploratory", f"reported {int(rb.sum())} of {len(T)}; p < 0.05 {int((T.binary_p < 0.05).sum())}; beyond BH {int(sum(1 for x in T.binary_p_bh if x != '' and float(x) < 0.05))}",
         "; ".join(f"{r.item} {r.dimension[2:].lower()} p {r.binary_p:.4f}" for r in T.itertuples() if r.binary_p < 0.05) or "none — differentiator vs not, added after the first run"],
        ["employees_differentiator", "; ".join(f"{r.item} {r.diff_smallest:.2f}→{r.diff_largest:.2f} ({r.prediction_INFERRED}; p {r.p:.3f})" for r in E.itertuples()), "differentiator share, smallest → largest band"],
        ["revenue_differentiator", "; ".join(f"{r.item} {r.diff_smallest:.2f}→{r.diff_largest:.2f} (p {r.p:.3f})" for r in R.itertuples()), "$750–999.9M → $10B+"],
        ["top_item", "; ".join(f"{coh.loc[g, 'label']}: {it} {orders[g][ITEMS.index(it)]:.2f}" for g, it in top.items()), f"all 319: {max(allc, key=allc.get)} {max(allc.values()):.2f}"],
        ["rank_agreement", round(float(rho_sl), 4), "Spearman rho of the differentiator order, smallest vs largest employee band (descriptive)"],
        ["detectable_w_employees", f"{E.detectable_w.min():.3f}–{E.detectable_w.max():.3f}", "smallest Cramér's V the employee tests detect with 80% power"],
        ["important_any_min", f"{se.important_any.min():.2f}", "lowest share calling any item at least important, any employee band"],
    ])

    # ---- visual: differentiator share by item, three employee bands as markers on one line per item; prediction arrows in labels
    lc.setup_plot()
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(15, 6.6), gridspec_kw={"width_ratios": [1.5, 1]})
    mk = [("o", "white", "1–4,999 employees (96)"), ("s", "#bdbdbd", "5,000–19,999 (94)"), ("D", lc.C1, "20,000+ (129)")]
    arrow = {"rising": "↑ predicted rising", "falling": "↓ predicted falling", "none": "· no prediction"}
    order = sorted(ITEMS, key=lambda i: -allc[i])
    for k, it in enumerate(order):
        vals = [se[(se.cohort == g) & (se["item"] == it)].differentiator.iloc[0] for g in LINES["D-EMPLOYEES"]]
        ax.plot([min(vals), max(vals)], [k, k], color=lc.GRID, lw=3, zorder=1)
        for (m, fc, lab), v in zip(mk, vals):
            ax.scatter(v, k, marker=m, s=62, facecolor=fc, edgecolor=lc.INK, lw=0.8, zorder=3, label=lab if k == 0 else None)
        r = E[E["item"] == it].iloc[0]
        ax.text(0.93, k, f"{arrow[r.prediction_INFERRED]} · p {r.p:.2f} · {r.verdict}", va="center", fontsize=7.5, color=lc.MUTED)
    ax.set_yticks(range(len(order)))
    ax.set_yticklabels([f"{it} · {lc.short(lc.item_text(it, qm), 50)}" for it in order], fontsize=8)
    ax.set_ylim(len(order) - 0.5, -0.6)
    ax.set_xlim(0, 1.45)
    ax.set_xticks([0, 0.25, 0.5, 0.75])
    ax.set_xlabel("share 'Important, and a differentiator'")
    ax.grid(axis="x", color=lc.GRID, lw=0.5)
    ax.legend(fontsize=7.5, frameon=False, loc="upper left", bbox_to_anchor=(0.0, -0.1), ncol=3)
    ax.set_title("Q13 'How important and differentiating are the following for a meeting…?' by company employees", loc="left", fontsize=9)
    x = np.arange(len(ITEMS))
    rr = R.set_index("item").reindex(ITEMS)
    bx.bar(x, rr.largest_minus_smallest, color=[lc.C3 if PRED[i] == "rising" else (lc.C2 if PRED[i] == "falling" else "#bdbdbd") for i in ITEMS],
           hatch=None, edgecolor=lc.INK, lw=0.5)
    for xi, it in zip(x, ITEMS):
        v = rr.loc[it, "largest_minus_smallest"]
        bx.text(xi, v + (0.01 if v >= 0 else -0.03), f"{v:+.2f}", ha="center", fontsize=7)
        bx.text(xi, -0.36, {"rising": "↑", "falling": "↓", "none": "·"}[PRED[it]], ha="center", fontsize=10)
    bx.axhline(0, color=lc.INK, lw=0.6)
    bx.set_xticks(x)
    bx.set_xticklabels(ITEMS, rotation=45, fontsize=8)
    bx.set_ylim(-0.4, 0.4)
    bx.set_ylabel("$10B+ minus $750–999.9M, differentiator share\n(within one item only)")
    bx.set_title("Robustness: revenue, largest vs smallest usable band (arrow = prediction)", loc="left", fontsize=9)
    fig.suptitle("The vendor's tier key at the meeting: does company size predict what decision-makers call a differentiator?", x=0.01, ha="left", fontsize=11)
    fig.tight_layout(rect=(0, 0.08, 1, 0.95))
    lc.footer(fig, f"{OID} · DC02 stated importance of attributes; IS04 chi-square per item (R15), BH across reported tests · predictions are the lab's reading of the vendor's tier playbook "
              "(INFERRED), fixed before reading · counts reconstructed from rounded shares · differences only within one item (R01) · groups, not people (R07)", y=0.02)
    lc.save(fig, f"{OID}_tiers.svg")
    print(open(lc.OUT / f"{OID}_summary.csv").read())


if __name__ == "__main__":
    main()
