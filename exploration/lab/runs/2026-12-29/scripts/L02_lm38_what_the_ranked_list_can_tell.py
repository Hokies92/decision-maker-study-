#!/usr/bin/env python3
"""L20261229-02 — LM38 joint confidence sets for ranks (NEW method candidate, exploration/lab/method_candidates.csv): a vendor reads a survey
as a ranked list — 'the top three things customers want', 'the number-one reason they take a meeting', 'the main reason deals are lost'
(identity: the vendor's view). Inverted: which of those ranks do the decision-makers' answers actually settle, once every statement about
the order has to hold at the same time — and which are a tie the list hides?

Method (Klein, Wright & Wieczorek 2020; Mogstad, Romano, Shaikh & Wilhelm 2024): for the K items of one question, every pairwise difference
is tested with the worst-case standard error for two shares from the same people, (sd_a + sd_b) / sqrt(n) (Cauchy–Schwarz — the bound the
lab adopted at the 2026-12-03 review; valid whatever the within-person correlation, which the group tables do not give, R04), two-sided z,
Holm across the K(K−1)/2 pairs so that all statements hold together at 5%. An item's rank set is [1 + items surely above it, K − items surely
below it]. Implemented in lab_common.rank_sets() (added today).
Design (stated before results): questions = every ranked question the engine lists under DS06, one per gate, with the substantive items
('Other' and 'Don't know' left out): Baseline Q1 (qualities of a strategic provider, 10 items, several answers); Access Q7 (reasons to take an
appointment, 7); Agree Q8 (how often salespeople arrive prepared, 'Frequently', 7) and Q11 (a valuable meeting, 6, several answers) and Q13
('Important, and a differentiator', 9); Vision Q19 ('Very' or 'Somewhat important' for shaping a vision into a plan, 5); Case Q15 (reasons a
purchase was pulled back, 6, several answers). Groups: all 319; rotation to the vendor's first persona key, IT (160) and business (159)
decision-makers, each read on its own (no IT–business comparison is made here). Readings fixed before results, per question: (a) how many of
the vendor's top three (by share) are surely in the top three (rank set within 1–3); (b) whether the item ranked last is surely last; (c) the
number of distinct rank positions the data settle (items whose rank set is a single number). PT23 (performance ranks last) is read on Q7_7 and
Q11_6 — answers already behind it, so robustness only.
Rules: one question at a time, never a rank across questions (R01); items of one question share stem, scale and base (R11); worst-case bound
for same-people pairs; no group comparison. No respondent is given a role level or stakeholder type. The study date is not used.
Writes outputs/L20261229-02_ranks.csv, _questions.csv, _ranks.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-29/scripts/L02_lm38_what_the_ranked_list_can_tell.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261229-02"
QUESTIONS = [  # (question, gate, items, options (None = several-answer share), reading, engine combo)
    ("Q1", "Baseline", [f"Q1_{i}" for i in range(1, 11)], None, "chosen", "DS06:Q1_1+Q1_2+Q1_3+Q1_4+Q1_5+Q1_6+Q1_7+Q1_8+Q1_9+Q1_10+Q1_11"),
    ("Q7", "Access", [f"Q7_{i}" for i in range(1, 8)], None, "chosen", "DS06:Q7_1+Q7_2+Q7_3+Q7_4+Q7_5+Q7_6+Q7_7+Q7_8"),
    ("Q8", "Agree", [f"Q8_{i}" for i in range(1, 8)], [4], "'Frequently'", "DS06:" + "+".join(f"Q8_{i}__topbox" for i in range(1, 8))),
    ("Q11", "Agree", [f"Q11_{i}" for i in range(1, 7)], None, "chosen", "DS06:Q11_1+Q11_2+Q11_3+Q11_4+Q11_5+Q11_6+Q11_7"),
    ("Q13", "Agree", [f"Q13_{i}" for i in range(1, 10)], [3], "'Important, and a differentiator'", "DS06:" + "+".join(f"Q13_{i}__differentiator" for i in range(1, 10))),
    ("Q19", "Vision", ["Q19_1", "Q19_2", "Q19_3", "Q19_5", "Q19_6"], [1, 2], "'Very' or 'Somewhat important'", "DS06:Q19_1__top2+Q19_2__top2+Q19_3__top2+Q19_5__top2+Q19_6__top2"),
    ("Q15", "Case", [f"Q15_{i}" for i in range(1, 7)], None, "chosen", "DS06:Q15_1+Q15_2+Q15_3+Q15_4+Q15_5+Q15_6+Q15_7+Q15_8"),
]
GROUPS = [lc.ALL, "C-FUNCTION-ITDM", "C-FUNCTION-BDM"]
GLAB = {lc.ALL: "All 319", "C-FUNCTION-ITDM": "IT decision-makers", "C-FUNCTION-BDM": "Business decision-makers"}


def main():
    gp, qm = lc.gate_profile(), lc.question_map()
    valid = set(lc.rd("06_visualization/inventory/valid.csv").combo_id)
    rows, qrows = [], []
    for q, gate, items, opts, reading, combo in QUESTIONS:
        assert combo in valid, combo
        for g in GROUPS:
            n = min(lc.base_n(gp, it, g) for it in items)
            s = [lc.sel_share(gp, it, g) if opts is None else lc.top_share(gp, it, g, opts) for it in items]
            lo, hi, above, below, S = lc.rank_sets(s, n)
            order = sorted(range(len(items)), key=lambda i: (-s[i], items[i]))
            for pos, i in enumerate(order, start=1):
                rows.append({"question": q, "gate": gate, "group": g, "group_label": GLAB[g], "n": n, "item": items[i], "text": lc.item_text(items[i], qm),
                             "reading": reading, "share": round(s[i], 4), "rank_by_share": pos, "rank_lo": int(lo[i]), "rank_hi": int(hi[i]),
                             "surely_above": int(above[i]), "surely_below": int(below[i]), "combo_id": combo})
            K = len(items)
            top3 = order[:3]
            sure_top3 = [items[i] for i in top3 if hi[i] <= 3]
            last = order[-1]
            settled = [items[i] for i in range(K) if lo[i] == hi[i]]
            pairs = K * (K - 1) // 2
            qrows.append({"question": q, "gate": gate, "group": g, "group_label": GLAB[g], "n": n, "items": K, "pairs": pairs, "pairs_ordered": int(S.sum()),
                          "share_pairs_ordered": round(S.sum() / pairs, 4), "vendor_top3": "; ".join(items[i] for i in top3), "top3_surely_in_top3": len(sure_top3),
                          "top3_sure_items": "; ".join(sure_top3) or "none", "last_item": items[last], "last_surely_last": bool(lo[last] == K),
                          "first_item": items[order[0]], "first_surely_first": bool(hi[order[0]] == 1), "ranks_settled": len(settled),
                          "settled_items": "; ".join(f"{it} (rank {lo[items.index(it)]})" for it in settled) or "none",
                          "median_rank_set_width": float(pd.Series([hi[i] - lo[i] + 1 for i in range(K)]).median()), "combo_id": combo})
    R = pd.DataFrame(rows)
    lc.write_csv(R, f"{OID}_ranks.csv")
    Q = pd.DataFrame(qrows)
    lc.write_csv(Q, f"{OID}_questions.csv")
    A = Q[Q.group == lc.ALL].set_index("question")
    ra = R[R.group == lc.ALL].set_index("item")

    def line(g):
        d = Q[Q.group == g]
        return "; ".join(f"{r.question} top-3 sure {r.top3_surely_in_top3}/3, first sure {'yes' if r.first_surely_first else 'no'}, last sure {'yes' if r.last_surely_last else 'no'}, "
                         f"settled {r.ranks_settled}/{r.items}" for r in d.itertuples())
    lc.write_summary(OID, [
        ["questions", len(QUESTIONS), "one ranked question per gate (Agree: three) × 3 groups; Holm across pairs within each question × group"],
        ["all319", line(lc.ALL), "vendor's top three surely in the top three; item ranked first surely first; item ranked last surely last; rank positions settled"],
        ["it", line("C-FUNCTION-ITDM"), "IT decision-makers (160), read on their own"],
        ["business", line("C-FUNCTION-BDM"), "business decision-makers (159), read on their own"],
        ["top3_sure_total", f"{int(A.top3_surely_in_top3.sum())} of {3 * len(A)}", "all 319: of the vendor's 7 top-three lists, items surely in the top three"],
        ["settled_total", f"{int(A.ranks_settled.sum())} of {int(A['items'].sum())}", "all 319: items whose rank set is one number"],
        ["pairs_ordered", "; ".join(f"{q} {A.loc[q, 'pairs_ordered']}/{A.loc[q, 'pairs']}" for q in A.index), "all 319: pairs the data order at 5% jointly (Holm, worst-case bound)"],
        ["first", "; ".join(f"{q} {A.loc[q, 'first_item']} {ra.loc[A.loc[q, 'first_item'], 'share']:.3f} [{ra.loc[A.loc[q, 'first_item'], 'rank_lo']}–{ra.loc[A.loc[q, 'first_item'], 'rank_hi']}]" for q in A.index),
         "all 319: the item ranked first, its share and rank set"],
        ["last", "; ".join(f"{q} {A.loc[q, 'last_item']} {ra.loc[A.loc[q, 'last_item'], 'share']:.3f} [{ra.loc[A.loc[q, 'last_item'], 'rank_lo']}–{ra.loc[A.loc[q, 'last_item'], 'rank_hi']}]" for q in A.index),
         "all 319: the item ranked last, its share and rank set"],
        ["pt23", f"Q7_7 rank set [{ra.loc['Q7_7', 'rank_lo']}–{ra.loc['Q7_7', 'rank_hi']}] of 7; Q11_6 [{ra.loc['Q11_6', 'rank_lo']}–{ra.loc['Q11_6', 'rank_hi']}] of 6",
         "compelling conversation (Q7_7) and compelling presentation or demo (Q11_6), all 319"],
        ["q15_case", "; ".join(f"{r.item} {r.share:.3f} [{r.rank_lo}–{r.rank_hi}]" for r in R[(R.group == lc.ALL) & (R.question == "Q15")].itertuples()),
         "Case: reasons a purchase was pulled back, all 319 (share, rank set)"],
    ])

    # ---- visual: one panel per question; each item a rank interval for all 319 (thick) and IT / business (thin, offset); share printed
    lc.setup_plot()
    fig, axs = plt.subplots(2, 4, figsize=(19, 11.5))
    axs = axs.ravel()
    sty = {lc.ALL: (lc.C1, 5.5, 0.0, "o"), "C-FUNCTION-ITDM": (lc.C2, 1.8, 0.22, "s"), "C-FUNCTION-BDM": (lc.C3, 1.8, -0.22, "^")}
    for ax, (q, gate, items, opts, reading, _) in zip(axs, QUESTIONS):
        d = R[(R.question == q) & (R.group == lc.ALL)].sort_values("rank_by_share")
        ylab = list(d["item"])
        K = len(items)
        for g in GROUPS:
            c, lw, off, m = sty[g]
            dg = R[(R.question == q) & (R.group == g)].set_index("item")
            for y, it in enumerate(ylab):
                r = dg.loc[it]
                ax.plot([r.rank_lo - 0.3, r.rank_hi + 0.3], [y + off, y + off], color=c, lw=lw, solid_capstyle="butt", alpha=0.9)
                ax.scatter(r.rank_by_share, y + off, marker=m, s=18 if g != lc.ALL else 30, color="white", edgecolor=lc.INK, lw=0.6, zorder=3)
        for y, it in enumerate(ylab):
            r = d.set_index("item").loc[it]
            ax.text(K + 0.9, y, f"{r.share:.2f}", va="center", fontsize=7)
        ax.set_yticks(range(len(ylab)))
        ax.set_yticklabels([f"{it} {lc.short(lc.item_text(it, qm), 34)}" for it in ylab], fontsize=6.8)
        ax.set_ylim(len(ylab) - 0.5, -0.6)
        ax.set_xlim(0.4, K + 1.6)
        ax.set_xticks(range(1, K + 1))
        ax.tick_params(axis="x", labelsize=7)
        ax.set_xlabel("rank (1 = most chosen) · bar = ranks the data allow", fontsize=7.4)
        ax.set_title(f"{gate} · {q} · {reading}", loc="left", fontsize=8.6)
    ax = axs[-1]
    ax.axis("off")
    hd = [plt.Line2D([], [], color=sty[g][0], lw=sty[g][1], label=GLAB[g]) for g in GROUPS]
    hd.append(plt.Line2D([], [], marker="o", ls="", markerfacecolor="white", markeredgecolor=lc.INK, label="rank by share (the vendor's list)"))
    ax.legend(handles=hd, loc="upper left", fontsize=9, frameon=False)
    ax.text(0, 0.35, "A bar that covers one rank: the data settle it.\nA bar that spans several ranks: the list's order\nthere is not shown, all pairs judged together\n(Holm, 5%, worst-case bound for answers\nfrom the same people). Number at right:\nshare of all 319.", fontsize=8.6, va="top")
    fig.suptitle("The vendor's ranked lists, one per gate: which ranks do the decision-makers' answers settle?", x=0.01, ha="left", fontsize=12)
    fig.tight_layout(rect=(0, 0.03, 1, 0.96))
    lc.footer(fig, f"{OID} · LM38 joint confidence sets for ranks (Klein, Wright & Wieczorek 2020; Mogstad, Romano, Shaikh & Wilhelm 2024) with the worst-case standard error for shares "
              "of the same people · one question at a time (R01) · 'Other' and 'Don't know' left out · IT and business read on their own, not compared · groups, not people (R07)", y=0.008)
    lc.save(fig, f"{OID}_ranks.svg")
    print(open(lc.OUT / f"{OID}_summary.csv").read())


if __name__ == "__main__":
    main()
