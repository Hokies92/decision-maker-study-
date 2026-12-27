#!/usr/bin/env python3
"""L20261226-04 — EC04 signalling (interpretive lens), classes taken from the vendor's own vocabulary instead of the lab's: in the meeting,
do decision-makers value and receive what the vendor names as its performance (pitch, demo, insight) or what it names as work on this
customer (account research, personalization, partnership) — and what do they value that the vendor's vocabulary does not name at all?

Lead (2026-12-25, 'where to look next'): L20261225-04 read the meeting as signals, with costly / cheap classes authored by the lab. A second
classification shows whether the inversion depends on the lab's classes. Today the classes come from 01_instrument_reconstruction/
asymmetry_lexicon.csv: each structured item is placed by the lexicon entry that cites it (decision_maker_cites), and each entry by its
vendor term (fixed before results, INFERRED): PERFORMANCE — L12 'pitch; demo; presentation', L13 'insight selling; thought leadership';
WORK ON THE CUSTOMER — L11 'account research; call prep', L02 'messaging; personalization; relevance', L14 'consultative selling;
partnership'; VISION — L15 'solution; value proposition; vision selling'; UNNAMED — items no lexicon entry cites (the vendor vocabulary has
no term for them). Inversion: the vendor's names for its own moves against the decision-makers' answers to the same items.
Readings (one binary share per item, all 319, fixed before results): Q8 (received) 'Frequently'; Q11 (valued) share selecting; Q13
(valued) 'Important, and a differentiator'; Q14 (received agenda) share choosing each option. Comparisons only inside one question (R01):
class means side by side, and every pair of items from different classes tested with the worst-case standard error for two shares of
the same people (Cauchy–Schwarz bound, the lab's standard since 2026-12-03; DS07 combinations). For Q14 (one answer, options add to 100%)
the class shares are summed options of one partition (DS01). The lens states no quantity of its own (R12); it names what the shares mean,
and it is applied only where the register lets it speak (R13: EC04 speaks to Baseline and Agree — Q8 and Q11); Q13 and Q14 (Vision in
the data register) are classed the same way and shown beside, read with DS07 / DS01, without the lens.
Rules: no arithmetic across questions (R01); within-person joins impossible (R04); all 319 (no groups compared). No respondent is given a
role level or stakeholder type. The study date is not used.
Writes outputs/L20261226-04_items.csv, _pairs.csv, _signals.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-26/scripts/L04_ec04_signals_in_the_vendors_own_words.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261226-04"
CLASS_OF_ENTRY = {"L12": "PERFORMANCE", "L13": "PERFORMANCE", "L11": "WORK ON THE CUSTOMER", "L02": "WORK ON THE CUSTOMER", "L14": "WORK ON THE CUSTOMER", "L15": "VISION"}
QUESTIONS = {
    "Q8": ([f"Q8_{i}" for i in range(1, 8)], "grid", [4], "received: 'Frequently'"),
    "Q11": ([f"Q11_{i}" for i in range(1, 7)], "several", None, "valued: share selecting"),
    "Q13": ([f"Q13_{i}" for i in range(1, 10)], "grid", [3], "valued: 'Important, and a differentiator'"),
    "Q14": ([f"Q14:opt{i}" for i in range(1, 6)], "one", None, "received agenda: share choosing"),
}
STY = {"PERFORMANCE": ("D", lc.C2, "///"), "WORK ON THE CUSTOMER": ("o", lc.C1, ""), "VISION": ("^", lc.C3, "..."), "UNNAMED": ("s", "white", "")}


def lexicon_map():
    lx = lc.lexicon()
    m = {}
    for eid, r in lx.iterrows():
        for cite in r.decision_maker_cites.split("|"):
            tok = cite.strip().split(" ")[0]
            if tok:
                m.setdefault(tok, []).append(eid)
    return m, lx


def main():
    gp = lc.gate_profile()
    m, lx = lexicon_map()
    rows = []
    for q, (items, fmt, opts, reading) in QUESTIONS.items():
        for it in items:
            entries = [e for e in m.get(it, []) if e in CLASS_OF_ENTRY] or [e for e in m.get(it, [])]
            cls = CLASS_OF_ENTRY.get(entries[0], "UNNAMED") if entries else "UNNAMED"
            if q == "Q14":
                o = int(it.split("opt")[1])
                share = lc.top_share(gp, "Q14", lc.ALL, [o])
                n = lc.base_n(gp, "Q14", lc.ALL)
                lab = gp[(gp["item"] == "Q14") & (gp.cohort == lc.ALL) & (gp.o == o)].option_label.iloc[0]
            else:
                k, n = lc.k_of(gp, it, lc.ALL, opts)
                share = k / n
                lab = lc.item_text(it)
            rows.append({"question": q, "item": it, "wording_VERBATIM": lab, "reading": reading, "n": n, "share": round(share, 4),
                         "lexicon_entries": "; ".join(entries) or "none", "vendor_term": "; ".join(lx.loc[e, "vendor_term"] for e in entries) or "(no vendor term)",
                         "class_INFERRED": cls, "combo_id": f"EC04:{it}" if q in ("Q8", "Q11") else ("DS01:Q14" if q == "Q14" else f"DS01:{it}")})
    T = pd.DataFrame(rows)
    T["rank_in_question"] = T.groupby("question").share.rank(ascending=False, method="min").astype(int)
    lc.write_csv(T, f"{OID}_items.csv")
    P = []
    for q in ["Q8", "Q11", "Q13"]:
        t = T[T.question == q]
        for a in t.itertuples():
            for b in t.itertuples():
                if a.item < b.item and a.class_INFERRED != b.class_INFERRED:
                    d, se, rob = lc.bound_check(a.share, b.share, int(a.n))
                    hi = a if a.share >= b.share else b
                    sfx = "__differentiator" if q == "Q13" else ""
                    P.append({"question": q, "item_a": a.item, "class_a": a.class_INFERRED, "share_a": a.share, "item_b": b.item, "class_b": b.class_INFERRED,
                              "share_b": b.share, "abs_difference": round(d, 4), "worst_case_se": round(se, 4), "robust": rob, "higher_class": hi.class_INFERRED,
                              "combo_id": f"DS07:{a.item}{sfx}+{b.item}{sfx}"})
    PP = pd.DataFrame(P)
    lc.write_csv(PP, f"{OID}_pairs.csv")

    def cls_means(q):
        t = T[T.question == q]
        if q == "Q14":
            g = t.groupby("class_INFERRED").share.sum()
            return "; ".join(f"{k} {v:.2f} (sum of options)" for k, v in g.sort_values(ascending=False).items())
        g = t.groupby("class_INFERRED").share.agg(["mean", "count"])
        return "; ".join(f"{k} {r['mean']:.2f} ({int(r['count'])} items)" for k, r in g.sort_values("mean", ascending=False).iterrows())

    def robust_wins(q, cls):
        p = PP[(PP.question == q) & PP.robust]
        return int(((p.class_a == cls) | (p.class_b == cls)).sum()), int((p.higher_class == cls).sum())
    top = {q: T[(T.question == q)].sort_values("share", ascending=False).iloc[0] for q in QUESTIONS}
    unn = T[T.class_INFERRED == "UNNAMED"]
    lc.write_summary(OID, [
        ["classes", "; ".join(f"{k} {v}" for k, v in T.class_INFERRED.value_counts().items()), "items placed by the lexicon entry that cites them (INFERRED class of each vendor term)"],
        ["q8_received", cls_means("Q8"), "Q8 'Frequently', all 319"],
        ["q11_valued", cls_means("Q11"), "Q11 share selecting, all 319"],
        ["q13_valued", cls_means("Q13"), "Q13 share 'a differentiator', all 319"],
        ["q14_agenda", cls_means("Q14"), "Q14 option shares summed by class"],
        ["top_item_each", "; ".join(f"{q} {r['item']} {r.share:.2f} ({r.class_INFERRED})" for q, r in top.items()), "the most frequent item of each question and its class"],
        ["unnamed_items", len(unn), "; ".join(f"{r.item} {r.share:.2f} (rank {r.rank_in_question})" for r in unn.itertuples())],
        ["robust_pairs", int(PP.robust.sum()), f"of {len(PP)} cross-class pairs inside Q8, Q11, Q13 beyond the worst-case bound"],
        ["performance_robust", "; ".join(f"{q}: in {robust_wins(q, 'PERFORMANCE')[0]} robust pairs, higher in {robust_wins(q, 'PERFORMANCE')[1]}" for q in ["Q11", "Q13"]), "PERFORMANCE against the other classes"],
        ["unnamed_robust", "; ".join(f"{q}: in {robust_wins(q, 'UNNAMED')[0]} robust pairs, higher in {robust_wins(q, 'UNNAMED')[1]}" for q in ["Q8", "Q11", "Q13"]), "UNNAMED against the other classes"],
        ["work_robust", "; ".join(f"{q}: in {robust_wins(q, 'WORK ON THE CUSTOMER')[0]} robust pairs, higher in {robust_wins(q, 'WORK ON THE CUSTOMER')[1]}" for q in ["Q8", "Q11", "Q13"]), "WORK ON THE CUSTOMER against the other classes"],
    ])

    # ---- visual: four panels, one per question; items sorted by share; marker + hatch by class; vendor term printed beside each item
    lc.setup_plot()
    fig, axes = plt.subplots(2, 2, figsize=(17, 11))
    for ax, q in zip(axes.flat, QUESTIONS):
        t = T[T.question == q].sort_values("share")
        y = np.arange(len(t))
        for yi, r in zip(y, t.itertuples()):
            mk, fc, ht = STY[r.class_INFERRED]
            ax.barh(yi, r.share, color="white", edgecolor=lc.INK, hatch=ht, lw=0.6, height=0.62)
            ax.scatter(r.share, yi, marker=mk, s=60, facecolor=fc, edgecolor=lc.INK, zorder=3)
            ax.text(r.share + 0.015, yi, f"{r.share:.2f}  {r.class_INFERRED.lower()} — {lc.short(r.vendor_term, 44)}", va="center", fontsize=7.4)
        ax.set_yticks(y)
        ax.set_yticklabels([f"{r.item.replace(':opt', ' option ')}  {lc.short(r.wording_VERBATIM, 52)}" for r in t.itertuples()], fontsize=7.4)
        ax.set_xlim(0, 1.35)
        ax.set_xticks([0, 0.25, 0.5, 0.75, 1])
        ax.set_title(f"{q} — {QUESTIONS[q][3]} (n {int(t.n.iloc[0])})", loc="left", fontsize=9.5)
    hd = [plt.Line2D([], [], marker=STY[k][0], ls="", markerfacecolor=STY[k][1], markeredgecolor=lc.INK, label=k.lower()) for k in STY]
    axes[0, 0].legend(handles=hd, fontsize=8, frameon=False, loc="lower right", title="class from the vendor's own term (INFERRED)", title_fontsize=8)
    fig.suptitle("The meeting in the vendor's own words: performance, work on the customer, vision — and what the vendor has no word for", x=0.01, ha="left", fontsize=12)
    fig.tight_layout(rect=(0, 0.04, 1, 0.96))
    lc.footer(fig, f"{OID} · EC04 signalling lens (Spence 1973) on Q8 and Q11 only (R13); Q13, Q14 classed the same way, read with DS07 / DS01 — classes from asymmetry_lexicon.csv vendor terms, fixed before results (INFERRED) · all 319 · items compared only inside one "
              "question (R01); robust = beyond the worst-case SE for two shares of the same people · the lens states no quantity of its own (R12) · counts reconstructed from rounded shares", y=0.012)
    lc.save(fig, f"{OID}_signals.svg")
    print(open(lc.OUT / f"{OID}_summary.csv").read())


if __name__ == "__main__":
    main()
