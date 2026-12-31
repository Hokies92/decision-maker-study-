#!/usr/bin/env python3
"""L20261230-09 — DS03 top-box and top-two-box share, read as two vantage points on one list: the vendor's 'favourable' reading (top two:
'Frequently or occasionally', 'Agree or strongly agree', 'Important', 'Very or somewhat important') against the decision-maker's emphatic answer
(top box only). Inside each grid question, do the two cuts put the items in the same order — and where they do not, is the reversal settled?

Why this vantage (identity → inversion): vendor dashboards and survey reports summarise a rating grid by the favourable share (lexicon L03 value
proposition, L02 messaging: 'eight in ten customers agree…'). The decision-maker's strongest answers may rank the same items differently: an item
nearly everyone calls 'important' may be the one few call 'a differentiator'. Reading one list two ways inside the same question is the cleanest
inversion the tables allow — same people, same question, same base (R11).
Method: DS03 (register) on every multi-item grid question with an ordered scale and a DS03 combination per item in valid.csv: Q3_1 … Q3_6
(likely to respond, by channel), Q4_1 … Q4_4 (initiates a meeting after a referral), Q8_1 … Q8_7 (salespeople prepared), Q12_1 … Q12_9
(vendor material, agreement), Q13_1 … Q13_9 (important / a differentiator in a meeting), Q19_1, 2, 3, 5, 6 (help shaping the plan). Cuts:
FREQ4 top box 'Frequently', top two + 'Occasionally'; AGREE4 'Strongly agree' / + 'Agree'; DIFF3 'Important, and a differentiator' / + 'Important,
but not a differentiator'; IMPORT4 'Very important' / + 'Somewhat important' (VERBATIM labels). Per question: items ranked by each cut; Kendall's
tau-b between the two orders (Kendall 1938; 1945); pairs of items whose order flips between the cuts; a flip is SETTLED when both orderings
exceed 1.96 × the worst-case standard error for two shares of the same people (lab_common.bound_check; Cauchy–Schwarz). All 319, then each of the
39 groups n >= 25 (tau-b only, descriptive).
Predictions fixed before results: P1: for all 319, the two cuts name the same first item in all six questions. P2: the median tau-b across the six
questions (all 319) is at least 0.6.
Rules: one question at a time, never a rank across questions (R01); items of one question share stem, scale and base (R11); groups n >= 25 (R05);
groups, not people (R07). No respondent is given a role level or stakeholder type. The study date is not used.
Writes outputs/L20261230-09_items.csv, _questions.csv, _flips.csv, _groups.csv, _cuts.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-30/scripts/L09_ds03_the_favourable_and_the_emphatic.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261230-09"
QS = {"Q3": ([f"Q3_{i}" for i in range(1, 7)], [4], [3, 4], "Frequently", "Frequently or occasionally"),
      "Q4": ([f"Q4_{i}" for i in range(1, 5)], [4], [3, 4], "Frequently", "Frequently or occasionally"),
      "Q8": ([f"Q8_{i}" for i in range(1, 8)], [4], [3, 4], "Frequently", "Frequently or occasionally"),
      "Q12": ([f"Q12_{i}" for i in range(1, 10)], [4], [3, 4], "Strongly agree", "Agree or strongly agree"),
      "Q13": ([f"Q13_{i}" for i in range(1, 10)], [3], [2, 3], "Important, and a differentiator", "Important (either)"),
      "Q19": ([f"Q19_{i}" for i in (1, 2, 3, 5, 6)], [1], [1, 2], "Very important", "Very or somewhat important")}


def tau_b(a, b):
    from scipy.stats import kendalltau
    return float(kendalltau(a, b).statistic)


def main():
    gp, coh, qm = lc.gate_profile(), lc.cohorts(), lc.question_map()
    valid = set(lc.rd("06_visualization/inventory/valid.csv").combo_id)
    groups = lc.groups39(coh)
    irows, qrows, frows, grows = [], [], [], []
    for q, (items, tb, t2, ltb, lt2) in QS.items():
        for it in items:
            assert f"DS03:{it}" in valid, it
        n = lc.base_n(gp, items[0], lc.ALL)
        s1 = np.array([lc.top_share(gp, it, lc.ALL, tb) for it in items])
        s2 = np.array([lc.top_share(gp, it, lc.ALL, t2) for it in items])
        r1 = pd.Series(s1).rank(ascending=False, method="average").values
        r2 = pd.Series(s2).rank(ascending=False, method="average").values
        for k, it in enumerate(items):
            irows.append({"question": q, "item": it, "text": lc.short(lc.item_text(it, qm), 80), "n": n, "topbox_cut": ltb, "share_topbox": round(s1[k], 4), "rank_topbox": r1[k],
                          "top2_cut": lt2, "share_top2": round(s2[k], 4), "rank_top2": r2[k], "rank_shift": r2[k] - r1[k], "combo_id": f"DS03:{it}"})
        flips = settled = 0
        for i in range(len(items)):
            for j in range(i + 1, len(items)):
                d1, d2 = s1[i] - s1[j], s2[i] - s2[j]
                if d1 * d2 < 0:
                    flips += 1
                    _, se1, rob1 = lc.bound_check(s1[i], s1[j], n)
                    _, se2, rob2 = lc.bound_check(s2[i], s2[j], n)
                    st = rob1 and rob2
                    settled += st
                    frows.append({"question": q, "item_a": items[i], "item_b": items[j], "topbox_a": round(s1[i], 4), "topbox_b": round(s1[j], 4), "top2_a": round(s2[i], 4),
                                  "top2_b": round(s2[j], 4), "topbox_robust": rob1, "top2_robust": rob2, "settled_reversal": st,
                                  "text_a": lc.short(lc.item_text(items[i], qm), 60), "text_b": lc.short(lc.item_text(items[j], qm), 60)})
        tb_first, t2_first = items[int(np.argmax(s1))], items[int(np.argmax(s2))]
        gt = []
        for g in groups:
            g1 = [lc.top_share(gp, it, g, tb) for it in items]
            g2 = [lc.top_share(gp, it, g, t2) for it in items]
            t = tau_b(g1, g2)
            gt.append(t)
            grows.append({"question": q, "cohort": g, "label": lc.tagged(g, coh), "n": lc.base_n(gp, items[0], g), "tau_b": round(t, 4),
                          "first_topbox": items[int(np.argmax(g1))], "first_top2": items[int(np.argmax(g2))], "same_first": items[int(np.argmax(g1))] == items[int(np.argmax(g2))]})
        qrows.append({"question": q, "items": len(items), "pairs": len(items) * (len(items) - 1) // 2, "tau_b": round(tau_b(s1, s2), 4), "flips": flips, "settled_reversals": settled,
                      "first_topbox": tb_first, "first_top2": t2_first, "same_first": tb_first == t2_first, "groups_median_tau_b": round(float(np.median(gt)), 4),
                      "groups_min_tau_b": round(float(np.min(gt)), 4), "groups_same_first": int(sum(1 for r in grows if r["question"] == q and r["same_first"]))})
    I, Q, Fl, Gr = pd.DataFrame(irows), pd.DataFrame(qrows), pd.DataFrame(frows), pd.DataFrame(grows)
    for d, nm in ((I, "items"), (Q, "questions"), (Fl, "flips"), (Gr, "groups")):
        lc.write_csv(d, f"{OID}_{nm}.csv")
    p1 = "held" if Q.same_first.all() else "not held"
    p2 = "held" if Q.tau_b.median() >= 0.6 else "not held"
    st = Fl[Fl.settled_reversal]
    lc.write_summary(OID, [
        ["questions", len(Q), "Q3, Q4, Q8, Q12, Q13, Q19 — every multi-item grid with an ordered scale and DS03 combinations"],
        ["tau_b", "; ".join(f"{r.question} {r.tau_b:+.2f}" for r in Q.itertuples()), f"Kendall tau-b between the top-box and top-two orders, all 319; median {Q.tau_b.median():+.2f}"],
        ["flips", "; ".join(f"{r.question} {r.flips}/{r.pairs} (settled {r.settled_reversals})" for r in Q.itertuples()), "item pairs whose order reverses between the cuts; settled = both orders beyond the worst-case bound"],
        ["p1_same_first", p1, "P1: first item by top box vs top two — " + "; ".join(f"{r.question} {r.first_topbox}/{r.first_top2}" for r in Q.itertuples())],
        ["p2_median_tau", p2, f"P2: median tau-b {Q.tau_b.median():+.2f} (held if >= 0.6)"],
        ["settled_reversals", len(st), "; ".join(f"{r.question}: '{lc.short(r.text_a, 34)}' {r.topbox_a:.2f} vs '{lc.short(r.text_b, 34)}' {r.topbox_b:.2f} emphatic, but {r.top2_a:.2f} vs {r.top2_b:.2f} favourable" for r in st.itertuples()) or "none"],
        ["largest_rank_shift", "; ".join(f"{r.item} '{lc.short(r.text, 40)}' rank {r.rank_topbox:g} → {r.rank_top2:g}" for r in I.reindex(I.rank_shift.abs().sort_values(ascending=False).index).head(4).itertuples()),
         "rank by top box → rank by top two (all 319)"],
        ["groups", "; ".join(f"{r.question} median {r.groups_median_tau_b:+.2f} (min {r.groups_min_tau_b:+.2f}; same first {r.groups_same_first}/39)" for r in Q.itertuples()), "tau-b in each of the 39 groups, descriptive"],
    ])

    # ---- visual: slope chart per question — left = rank by top box (emphatic), right = rank by top two (favourable); settled reversals bold
    lc.setup_plot()
    fig, axs = plt.subplots(2, 3, figsize=(17, 11))
    for ax, (q, (items, tb, t2, ltb, lt2)) in zip(axs.flat, QS.items()):
        d = I[I.question == q].copy()
        K = len(d)
        # plotting positions break ties in item order so that labels do not overlap (the data file keeps average ranks)
        d["rank_topbox"] = d.share_topbox.rank(ascending=False, method="first").values
        d["rank_top2"] = d.share_top2.rank(ascending=False, method="first").values
        stq = st[st.question == q]
        hot = set(stq.item_a) | set(stq.item_b)
        for r in d.itertuples():
            bold = r.item in hot
            ax.plot([0, 1], [r.rank_topbox, r.rank_top2], color=lc.C2 if bold else lc.MUTED, lw=2.2 if bold else 0.9, ls="-" if r.rank_shift == 0 else ("--" if not bold else "-"))
            ax.text(-0.04, r.rank_topbox, f"{lc.short(r.text, 34)} {r.share_topbox:.2f}", ha="right", va="center", fontsize=6.6, fontweight="bold" if bold else "normal")
            ax.text(1.04, r.rank_top2, f"{r.share_top2:.2f} {r.item}", ha="left", va="center", fontsize=6.6, fontweight="bold" if bold else "normal")
        qq = Q[Q.question == q].iloc[0]
        ax.set_ylim(K + 0.6, 0.4)
        ax.set_xlim(-1.2, 1.35)
        ax.set_xticks([0, 1])
        ax.set_xticklabels([f"emphatic\n'{lc.short(ltb, 22)}'", f"favourable\n'{lc.short(lt2, 22)}'"], fontsize=7.4)
        ax.set_yticks([])
        for sp in ("left", "bottom"):
            ax.spines[sp].set_visible(False)
        ax.set_title(f"{q}: τb {qq.tau_b:+.2f} · flips {qq.flips}/{qq.pairs} · settled {qq.settled_reversals}", loc="left", fontsize=9)
    fig.suptitle("The favourable reading and the emphatic answer: does the same list keep its order? (rank 1 at top; orange = a reversal settled at the worst-case bound)", x=0.01, ha="left", fontsize=11)
    fig.tight_layout(rect=(0, 0.03, 1, 0.96))
    lc.footer(fig, f"{OID} · DS03 top-box and top-two-box share (register) · Kendall tau-b (Kendall 1938) · worst-case standard error for same-people shares · all 319 · "
              "line weight and style mark reversals, not colour alone · groups, not people (R07)", y=0.01)
    lc.save(fig, f"{OID}_cuts.svg")
    print(open(lc.OUT / f"{OID}_summary.csv").read())


if __name__ == "__main__":
    main()
