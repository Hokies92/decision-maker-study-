#!/usr/bin/env python3
"""L20261230-07 — DC02 stated importance of attributes, ROTATED along the vendor's relationship line: when a vision is shaped into a program plan
(Q19, register gate Case), do the decision-makers a vendor sees most often (weekly) weigh the help they need as those it sees once a quarter do?

Why this vantage: a vendor learns what customers need mostly from the customers it meets most (PT19: meetings over-represent those who take
many). If the frequently-met weigh the plan's ingredients differently, the vendor's picture of 'what customers want at the plan' is the weekly
customer's picture. Lexicon L19 (solution design / implementation plan) is the vendor's word for this step.
Method: DC02 (register; stated importance, read only on an importance scale, R14): Q19 'How important are the following attributes for shaping a
vision into a clear program plan?' — Q19_1 'A conceptual model or framework to see how the pieces all fit together', Q19_2 'A process map
outlining all the things your people must accomplish', Q19_3 'A set of recommendations for the required skills needed to successfully execute
the initiative', Q19_5 'A technical schematic or framework that shows how the pieces all fit together', Q19_6 'A clear way to make sure the
initiative continuously adds value, with reporting and measurement programs factored in' (VERBATIM; Q19_4 not in the source tables). Two cuts:
'Very important' (option 1) and 'Very' or 'Somewhat important' (options 1–2). Groups: the three contact-frequency groups (quarterly-to-monthly
148, monthly-to-weekly 115, weekly or more 56), in order. Per item and cut: share per group, Cochran–Armitage trend across the three (Cochran
1954; Armitage 1955; lab_common.cochran_armitage), BH across the 10 trend tests; within each group the items ranked by 'Very important' share
(DC02's own read-out; one question, one scale, one base, R11).
Predictions fixed before results: P1 (PT76, more contact does not change the experience): no Q19 item trends along contact frequency beyond BH.
P2 (PT21, measurement and reporting most often very important): Q19_6 has the highest 'Very important' share in each of the three groups.
Rules: one question at a time; items compared only within Q19 (R01, R11); contact-frequency groups do not overlap (R06); groups n >= 25 (R05);
groups, not people (R07). No respondent is given a role level or stakeholder type. The study date is not used.
Writes outputs/L20261230-07_trends.csv, _shares.csv, _plan.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-30/scripts/L07_dc02_the_plan_by_contact.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261230-07"
ITEMS = ["Q19_1", "Q19_2", "Q19_3", "Q19_5", "Q19_6"]
CUTS = {"Very important": [1], "Very or somewhat important": [1, 2]}
COMBO = "DC02:" + "+".join(ITEMS)
SHORT = {"Q19_1": "conceptual model / framework", "Q19_2": "process map of what people must do", "Q19_3": "skills recommendations",
         "Q19_5": "technical schematic", "Q19_6": "continuous value: reporting and measurement"}


def main():
    gp, coh, qm = lc.gate_profile(), lc.cohorts(), lc.question_map()
    valid = set(lc.rd("06_visualization/inventory/valid.csv").combo_id)
    assert COMBO in valid
    order = lc.ORDERED["D-CONTACTFREQ"]
    assert all(lc.usable(g, coh) for g in order)
    srows, trows = [], []
    for it in ITEMS:
        for cut, opts in CUTS.items():
            kn = [lc.k_of(gp, it, g, opts) for g in order]
            ka, na = lc.k_of(gp, it, lc.ALL, opts)
            ca = lc.cochran_armitage([k for k, _ in kn], [n for _, n in kn])
            trows.append({"item": it, "attribute": SHORT[it], "cut": cut, **{f"share_{i + 1}": round(k / n, 4) for i, (k, n) in enumerate(kn)},
                          "share_all319": round(ka / na, 4), "z": round(ca["z"], 4), "p_trend": round(ca["p_trend"], 5), "p_departure": round(ca["p_departure"], 5),
                          "min_expected": round(ca["min_expected"], 2), "expected_ok": ca["expected_ok"], "combo_id": COMBO})
            for g, (k, n) in zip(order + [lc.ALL], kn + [(ka, na)]):
                srows.append({"item": it, "attribute": SHORT[it], "text": lc.item_text(it, qm), "cut": cut, "cohort": g, "group": coh.loc[g, "label"] if g != lc.ALL else "All respondents",
                              "n": n, "k": k, "share": round(k / n, 4), "wilson_lo": round(lc.wilson(k / n, n)[0], 4), "wilson_hi": round(lc.wilson(k / n, n)[1], 4), "combo_id": COMBO})
    T = pd.DataFrame(trows)
    T["p_bh"] = np.round(lc.bh(T.p_trend.values), 5)
    lc.write_csv(T, f"{OID}_trends.csv")
    Sh = pd.DataFrame(srows)
    vi = Sh[Sh.cut == "Very important"]
    rank = {g: list(vi[vi.cohort == g].sort_values(["share", "item"], ascending=[False, True])["item"]) for g in order + [lc.ALL]}
    Sh["rank_very_important_in_group"] = [rank[r.cohort].index(r.item) + 1 if r.cut == "Very important" else "" for r in Sh.itertuples()]
    lc.write_csv(Sh, f"{OID}_shares.csv")
    p1 = "held" if (T.p_bh < 0.05).sum() == 0 else "not held"
    p2 = "held" if all(rank[g][0] == "Q19_6" for g in order) else "not held"
    # worst-case bound on the first-vs-second item inside each group (same people, same question)
    lead = []
    for g in order + [lc.ALL]:
        a, b = rank[g][0], rank[g][1]
        sa = float(vi[(vi.cohort == g) & (vi.item == a)].share.iloc[0])
        sb = float(vi[(vi.cohort == g) & (vi.item == b)].share.iloc[0])
        n = int(vi[(vi.cohort == g) & (vi.item == a)].n.iloc[0])
        d, se, rob = lc.bound_check(sa, sb, n)
        lead.append(f"{'All' if g == lc.ALL else coh.loc[g, 'label'][:22]}: {a} {sa:.2f} over {b} {sb:.2f} ({'robust' if rob else 'not robust'} at the worst-case bound)")
    lc.write_summary(OID, [
        ["tests", len(T), "5 items × 2 cuts, Cochran–Armitage across the three contact-frequency groups (quarterly–monthly 148, monthly–weekly 115, weekly+ 56)"],
        ["beyond_bh", int((T.p_bh < 0.05).sum()), "; ".join(f"{r.attribute} [{r.cut}] z {r.z:+.2f} (BH {r.p_bh:.4f})" for r in T[T.p_bh < 0.05].itertuples()) or "none"],
        ["uncorrected", int((T.p_trend < 0.05).sum()), "; ".join(f"{r.attribute} [{r.cut}] {r.share_1:.2f} → {r.share_2:.2f} → {r.share_3:.2f} (p {r.p_trend:.4f})" for r in T[T.p_trend < 0.05].itertuples()) or "none"],
        ["p1_no_trend", p1, "P1 (PT76): no Q19 item trends along contact frequency beyond BH"],
        ["p2_measurement_first", p2, "P2 (PT21): first by 'Very important' share — " + "; ".join(f"{coh.loc[g, 'label'][:22]} {rank[g][0]}" for g in order)],
        ["leaders", "; ".join(lead), "first item over second inside each group (worst-case bound, same people)"],
        ["weekly_above", f"very important: above quarterly {int((T[T.cut == 'Very important'].share_3 > T[T.cut == 'Very important'].share_1).sum())} of 5, above monthly {int((T[T.cut == 'Very important'].share_3 > T[T.cut == 'Very important'].share_2).sum())} of 5; "
                         f"top two: above quarterly {int((T[T.cut == 'Very or somewhat important'].share_3 > T[T.cut == 'Very or somewhat important'].share_1).sum())} of 5",
         "items on which the weekly-contact group's share exceeds the other groups' (direction only)"],
        ["very_important", "; ".join(f"{r.attribute} {r.share_1:.2f} → {r.share_2:.2f} → {r.share_3:.2f}" for r in T[T.cut == 'Very important'].itertuples()), "share 'Very important', quarterly–monthly → monthly–weekly → weekly+"],
        ["top_two", "; ".join(f"{r.attribute} {r.share_1:.2f} → {r.share_2:.2f} → {r.share_3:.2f}" for r in T[T.cut == 'Very or somewhat important'].itertuples()), "share 'Very' or 'Somewhat important'"],
    ])

    # ---- visual: per item, 'Very important' share across the three groups (lines with markers), Wilson intervals; top-two shares as open markers
    lc.setup_plot()
    fig, axs = plt.subplots(1, 2, figsize=(14.5, 6.2), sharey=False)
    mk = ["o", "s", "D", "^", "v"]
    for ax, cut in zip(axs, CUTS):
        d = Sh[(Sh.cut == cut) & (Sh.cohort != lc.ALL)]
        for k, it in enumerate(ITEMS):
            s = d[d["item"] == it].set_index("cohort").loc[order]
            xs = np.arange(3) + (k - 2) * 0.05
            ax.errorbar(xs, s.share, yerr=[s.share - s.wilson_lo, s.wilson_hi - s.share], marker=mk[k], ms=6, capsize=2, lw=1.2, color=[lc.C1, lc.C2, lc.C3, lc.C4, lc.C5][k],
                        label=f"{it} · {SHORT[it]}")
        # end labels, spaced so that coinciding values do not overlap (label position only; the value is in the text)
        ends = sorted(((float(d[(d["item"] == it) & (d.cohort == order[-1])].share.iloc[0]), it) for it in ITEMS))
        gap = 0.018 if cut == "Very important" else 0.009
        pos = []
        for v, it in ends:
            pos.append(max(v, pos[-1] + gap) if pos else v)
        for (v, it), yy in zip(ends, pos):
            r = T[(T["item"] == it) & (T.cut == cut)].iloc[0]
            ax.text(2.18, yy, f"{it} {v:.2f} · z {r.z:+.2f} p {r.p_trend:.3f}" + (" BH<0.05" if r.p_bh < 0.05 else ""), fontsize=7, va="center")
        ax.set_xticks(range(3))
        ax.set_xticklabels([f"{lc.short(coh.loc[g, 'label'], 60).replace(' or ', ' or\n', 1).replace(' and ', ' and\n', 1)}\n(n {int(coh.loc[g, 'n_i'])})" for g in order], fontsize=7.4)
        ax.set_xlim(-0.3, 3.15)
        ax.set_ylabel(f"share '{cut}'", fontsize=8.5)
        ax.set_title(f"{cut}", loc="left", fontsize=9.5)
        ax.grid(axis="y", color=lc.GRID, lw=0.5)
    axs[0].legend(fontsize=7.2, frameon=False, loc="upper left", bbox_to_anchor=(0, -0.16), ncol=2)
    fig.suptitle("Shaping a vision into a program plan (Q19): do the customers a vendor meets most weigh the help they need differently?", x=0.01, ha="left", fontsize=11)
    fig.tight_layout(rect=(0, 0.06, 1, 0.95))
    lc.footer(fig, f"{OID} · DC02 stated importance (register) · Cochran–Armitage trend across ordered contact frequency, BH across 10 · Wilson 95% intervals · counts round(share × base) · "
              "markers and labels, not colour alone · groups, not people (R07)", y=0.01)
    lc.save(fig, f"{OID}_plan.svg")
    print(open(lc.OUT / f"{OID}_summary.csv").read())


if __name__ == "__main__":
    main()
