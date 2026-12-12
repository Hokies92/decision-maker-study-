#!/usr/bin/env python3
"""L20261211-02 — DS07 difference between two items of the same question: teaching, worded the vendor's way and the
decision-maker's way. Does the same idea count for more when it is phrased as what the decision-maker gets than as what the
salesperson does to them?

Pairs (all within one question, same stem, scale and base — R11):
  Q13 (Vision; 'How important and differentiating are the following for a meeting with a vendor sales person?'):
    Q13_8 'Changes my mind or teaches me.'                         (the salesperson acts on the decision-maker)
      vs Q13_9 'Provides me with a new or better way to approach my problem.'   (the decision-maker's problem, the outcome)
    Q13_5 'Teaches me a new way of approaching my problems.'       (teaching, about the decision-maker's problems)
      vs Q13_9                                                     (same content, without the word 'teaches')
    each at two cut-points: 'Important, and a differentiator' and important at all (top two).
  Q11 (Agree; 'What would you consider a valuable meeting with a vendor sales person?', several answers):
    Q11_4 'The sales person shares insights with me that I did not consider before.'   (insight selling)
      vs Q11_1 'The meeting helps me think about how to solve a business problem.'
      vs Q11_3 'The sales person clearly shows they understand my business issues and can clearly articulate to me how to solve them.'
Method: DS07 Difference between two items of the same question (engine combinations DS07:Q13_8+Q13_9, DS07:Q13_5+Q13_9,
DS07:Q13_8__differentiator+Q13_9__differentiator, DS07:Q13_5__differentiator+Q13_9__differentiator, DS07:Q11_1+Q11_4,
DS07:Q11_3+Q11_4 in valid.csv). Wording classes (vendor's act vs decision-maker's outcome) are authored, INFERRED, read against
asymmetry lexicon L13 'insight selling; thought leadership' and L28 'educating the customer; challenging the customer'.
A gap is called separated only beyond 1.96 × the worst-case SE for two shares from the same people (lab_common.bound_check),
whatever the within-person correlation. Groups (n >= 25) side by side, never tested against each other (R05, R06). Q13 and Q11 are
never compared with each other (R01). No respondent is given a level or stakeholder type.
Writes outputs/L20261211-02_pairs_by_group.csv, _wordings.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-11/scripts/L02_ds07_teaching_two_wordings.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261211-02"
# pair id, vendor-act item, outcome item, measure, combo
PAIRS = [
    ("P1", "Q13_8", "Q13_9", "differentiator", "DS07:Q13_8__differentiator+Q13_9__differentiator"),
    ("P2", "Q13_8", "Q13_9", "top2", "DS07:Q13_8+Q13_9"),
    ("P3", "Q13_5", "Q13_9", "differentiator", "DS07:Q13_5__differentiator+Q13_9__differentiator"),
    ("P4", "Q13_5", "Q13_9", "top2", "DS07:Q13_5+Q13_9"),
    ("P5", "Q11_4", "Q11_1", "chosen", "DS07:Q11_1+Q11_4"),
    ("P6", "Q11_4", "Q11_3", "chosen", "DS07:Q11_3+Q11_4"),
]
MEAS_LABEL = {"differentiator": "'Important, and a differentiator'", "top2": "important at all", "chosen": "chosen as a mark of a valuable meeting"}


def share(gp, it, g, meas):
    q = gp[(gp["item"] == it) & (gp.cohort == g)]
    if meas == "chosen":
        return float(q.share_f.iloc[0])
    s = q.dropna(subset=["o"]).set_index("o").share_f
    return float(s.get(3.0, 0)) + (float(s.get(2.0, 0)) if meas == "top2" else 0.0)


def main():
    gp = lc.gate_profile()
    coh = lc.cohorts()
    qm = lc.question_map()
    groups = [lc.ALL] + lc.groups39(coh)
    rows = []
    for g in groups:
        n = int(coh.loc[g, "n_i"])
        for pid, a, b, meas, combo in PAIRS:
            pa, pb = share(gp, a, g, meas), share(gp, b, g, meas)
            diff, se, ok = lc.bound_check(pa, pb, n)
            rows.append({"cohort": g, "group": lc.label(g, coh), "dimension": coh.loc[g, "dimension_id"], "n": n, "pair": pid,
                         "item_vendor_act": a, "item_vendor_act_VERBATIM": lc.item_text(a, qm), "item_outcome": b,
                         "item_outcome_VERBATIM": lc.item_text(b, qm), "measure": meas, "share_vendor_act": round(pa, 4),
                         "share_outcome": round(pb, 4), "gap_vendor_minus_outcome": round(pa - pb, 4), "worstcase_se": round(se, 4),
                         "separated": bool(ok), "direction": "vendor-act higher" if pa > pb else ("outcome higher" if pb > pa else "equal"),
                         "combo_id": combo, "wording_class_INFERRED": "vendor's act on the decision-maker vs the decision-maker's problem or outcome"})
    D = pd.DataFrame(rows)
    lc.write_csv(D, f"{OID}_pairs_by_group.csv")

    A = D[D.cohort == lc.ALL].set_index("pair")
    G = D[D.cohort != lc.ALL]
    ng = G.cohort.nunique()
    summ = []
    for pid, a, b, meas, combo in PAIRS:
        r = A.loc[pid]
        gg = G[G.pair == pid]
        summ.append([f"{pid}_all", f"{a} {r.share_vendor_act:.3f} vs {b} {r.share_outcome:.3f}",
                     f"{MEAS_LABEL[meas]}; gap {r.gap_vendor_minus_outcome:+.3f}; worst-case SE {r.worstcase_se:.3f}; separated {bool(r.separated)}"])
        summ.append([f"{pid}_groups", f"outcome higher {int((gg.gap_vendor_minus_outcome < 0).sum())}; vendor-act higher {int((gg.gap_vendor_minus_outcome > 0).sum())}; "
                     f"equal {int((gg.gap_vendor_minus_outcome == 0).sum())}",
                     f"of {ng} groups; separated: outcome higher {int(((gg.gap_vendor_minus_outcome < 0) & gg.separated).sum())}, vendor-act higher "
                     f"{int(((gg.gap_vendor_minus_outcome > 0) & gg.separated).sum())}"])
    summ += [["groups_usable", ng, "groups with n >= 25 in non-overlapping, tabulated dimensions"],
             ["pairs", len(PAIRS), "P1–P4 within Q13 (Vision), P5–P6 within Q11 (Agree); Q13 and Q11 never compared"],
             ["looks_outcome_higher", int((G.gap_vendor_minus_outcome < 0).sum()), f"of {len(G)} pair × group looks"],
             ["looks_separated", int(G.separated.sum()), f"of {len(G)} looks; outcome higher among them {int((G.separated & (G.gap_vendor_minus_outcome < 0)).sum())}"],
             ["wording_class_INFERRED", "vendor's act (teaches, changes my mind, shares insights) vs the decision-maker's problem or outcome", "authored; lexicon L13, L28"]]
    lc.write_summary(OID, summ)

    # ---- visual: one panel per pair, gap per group with the worst-case band; filled marker = separated
    lc.setup_plot()
    order = [lc.ALL] + sorted([g for g in groups if g != lc.ALL], key=lambda g: (coh.loc[g, "dimension_id"], g))
    y = np.arange(len(order))[::-1]
    fig, axes = plt.subplots(1, len(PAIRS), figsize=(19, 12.5), sharey=True, gridspec_kw={"wspace": 0.12})
    fig.subplots_adjust(top=0.86)
    for ax, (pid, a, b, meas, combo) in zip(axes, PAIRS):
        d = D[D.pair == pid].set_index("cohort").loc[order]
        gap = d.gap_vendor_minus_outcome.values
        band = 1.96 * d.worstcase_se.values
        ax.hlines(y, -band, band, color=lc.GRID, lw=4, zorder=1)
        sep = d.separated.values
        ax.scatter(gap[sep], y[sep], marker="D", s=26, color=lc.C2, zorder=3, label="beyond the worst-case band")
        ax.scatter(gap[~sep], y[~sep], marker="o", s=24, facecolor="white", edgecolor=lc.C1, lw=1.2, zorder=3, label="inside the band")
        ax.axvline(0, color=lc.INK, lw=0.8)
        ax.set_xlim(-0.42, 0.42)
        ax.set_xticks([-0.3, -0.15, 0, 0.15, 0.3])
        ax.set_xticklabels(["−30", "−15", "0", "+15", "+30"], fontsize=8)
        ax.grid(axis="x", color=lc.GRID, lw=0.5)
        ax.set_title(f"{pid}: {a} minus {b}\n{MEAS_LABEL[meas]}\nall 319: {A.loc[pid, 'share_vendor_act'] * 100:.0f}% vs {A.loc[pid, 'share_outcome'] * 100:.0f}%",
                     fontsize=8.6, loc="left")
        ax.set_xlabel("gap, points\n← outcome higher · act higher →", fontsize=8)
    axes[0].set_yticks(y)
    axes[0].set_yticklabels(["ALL 319" if g == lc.ALL else lc.short(lc.label(g, coh), 44) for g in order], fontsize=6.8)
    axes[0].get_yticklabels()[0].set_fontweight("bold")
    axes[0].legend(loc="upper center", bbox_to_anchor=(2.0, -0.07), ncol=2, fontsize=8, frameon=False)
    key = ("Vendor's act: Q13_8 'Changes my mind or teaches me.' · Q13_5 'Teaches me a new way of approaching my problems.' · Q11_4 'The sales person shares insights with me that I did not consider before.'\n"
           "Decision-maker's problem or outcome: Q13_9 'Provides me with a new or better way to approach my problem.' · Q11_1 'The meeting helps me think about how to solve a business problem.' · "
           "Q11_3 'The sales person clearly shows they understand my business issues…'")
    fig.text(0.01, 0.955, "Teaching, worded two ways: what the salesperson does to the decision-maker against what the decision-maker gets — within one question at a time",
             fontsize=11.5, ha="left")
    fig.text(0.01, 0.905, key, fontsize=8, ha="left", color=lc.MUTED)
    lc.footer(fig, f"{OID} · DS07 difference of two items of one question · data outputs/{OID}_pairs_by_group.csv · grey band = ±1.96 × worst-case SE for two shares from "
              "the same people · Q13 (Vision) and Q11 (Agree) never compared with each other (R01) · groups n >= 25, side by side, not tested (R05, R06) · "
              "wording classes authored, INFERRED (lexicon L13, L28)", y=0.03)
    lc.save(fig, f"{OID}_wordings.svg")
    print(A[["share_vendor_act", "share_outcome", "gap_vendor_minus_outcome", "separated"]])
    print(G.groupby("pair").apply(lambda x: pd.Series({"neg": (x.gap_vendor_minus_outcome < 0).sum(), "negsep": ((x.gap_vendor_minus_outcome < 0) & x.separated).sum(),
                                                       "possep": ((x.gap_vendor_minus_outcome > 0) & x.separated).sum()})))


if __name__ == "__main__":
    main()
