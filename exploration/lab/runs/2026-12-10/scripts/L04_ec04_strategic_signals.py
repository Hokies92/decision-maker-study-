#!/usr/bin/env python3
"""L20261210-04 — EC04 signalling lens on Q1: of the qualities decision-makers say make a vendor a strategic, value-added
provider, which could a salesperson show during the sale, and which show only once the relationship runs? And for the two
most-chosen qualities, how often do decision-makers say salespeople arrive prepared in the matching way?

Method: EC04 Signalling (Spence 1973), an interpretive lens: it states no quantity of its own (R12) and applies to the
Baseline and Agree gates (R13; method register). It reads two measured results, each within its own question:
  (a) Q1 (Baseline, several answers): share choosing each quality, all 319 and every usable group; ranks within the group;
      a gap between two qualities is called separated only beyond the worst-case SE (lab_common.bound_check).
  (b) Q8 (Agree, frequency grid): share 'Frequently' for the preparation items linked to the two leading Q1 qualities, and
      for Q8_1 (knowledge of their own company and products) as the vendor-side reference.
The two questions are never subtracted, divided or put on one axis (R01, R11): they sit in separate panels joined by a
concept line only. Engine combinations: EC04:Q1_1 … EC04:Q1_10; EC04:Q8_1, EC04:Q8_3, EC04:Q8_5 (valid.csv).
Authored, INFERRED (for Scott): (1) the class of each Q1 quality — 'can be shown in the sale' (the decision-maker can see it
before buying, in how the salesperson prepares, responds, negotiates and talks) vs 'shows only in the relationship' (an
experience or credence quality: it can be claimed in the sale but is seen only after purchase; Nelson 1970; Darby & Karni
1973); (2) the concept links Q1_3 ↔ Q8_3 and Q1_2 ↔ Q8_5.
No respondent is given a level or stakeholder. Writes outputs/L20261210-04_q1_signals.csv, _links.csv, _signals.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-10/scripts/L04_ec04_strategic_signals.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261210-04"
Q1 = [f"Q1_{i}" for i in range(1, 11)]
CLASS = {  # INFERRED (authored): can the decision-maker see it before buying?
    "Q1_1": ("shows only in the relationship", "alignment of the vendor's sales goals with the customer's success is claimed in the sale, seen in delivery"),
    "Q1_2": ("shows only in the relationship", "an end result is realised after purchase; the sale can only promise it"),
    "Q1_3": ("can be shown in the sale", "understanding of the business and culture shows in how the salesperson prepares and talks"),
    "Q1_4": ("can be shown in the sale", "ease shows in how the sale itself is run (contracting, process)"),
    "Q1_5": ("shows only in the relationship", "influence both ways builds over a relationship"),
    "Q1_6": ("can be shown in the sale", "responsiveness shows in how the salesperson answers during the sale"),
    "Q1_7": ("can be shown in the sale", "flexibility and reasonableness show in negotiation"),
    "Q1_8": ("can be shown in the sale", "global understanding and capabilities can be demonstrated before purchase"),
    "Q1_9": ("can be shown in the sale", "the language the salesperson uses is heard in the first meeting"),
    "Q1_10": ("shows only in the relationship", "accountability shows when something goes wrong after purchase"),
}
LINKS = [("Q1_3", "Q8_3"), ("Q1_2", "Q8_5")]  # INFERRED concept links (Baseline valued ↔ Agree received)
REF = "Q8_1"


def main():
    gp = lc.gate_profile()
    coh = lc.cohorts()
    qm = lc.question_map()
    groups = [lc.ALL] + [c for d in lc.exclusive_dims() for c in coh.index if coh.loc[c, "dimension_id"] == d and lc.usable(c, coh)]
    rows, lrows = [], []
    for g in groups:
        n = int(coh.loc[g, "n_i"])
        for it in Q1:
            s = float(gp[(gp["item"] == it) & (gp.cohort == g)].share_f.iloc[0])
            rows.append({"cohort": g, "group": lc.label(g, coh), "n": n, "item": it, "item_text_VERBATIM": lc.item_text(it, qm), "share": round(s, 4),
                         "class_INFERRED": CLASS[it][0], "class_reason_INFERRED": CLASS[it][1], "combo_id": f"EC04:{it}"})
        for it in [REF] + [b for _, b in LINKS]:
            q = gp[(gp["item"] == it) & (gp.cohort == g)].dropna(subset=["o"]).set_index("o").share_f
            lrows.append({"cohort": g, "group": lc.label(g, coh), "n": n, "item": it, "item_text_VERBATIM": lc.item_text(it, qm),
                          "share_frequently": round(float(q.get(4.0, np.nan)), 4), "share_occasionally_or_frequently": round(float(q.get(4.0, 0) + q.get(3.0, 0)), 4),
                          "linked_q1_INFERRED": next((a for a, b in LINKS if b == it), "reference (vendor side)"), "combo_id": f"EC04:{it}"})
    D = pd.DataFrame(rows)
    D["rank_in_q1"] = D.groupby("cohort").share.rank(ascending=False, method="min").astype(int)
    lc.write_csv(D, f"{OID}_q1_signals.csv")
    Lk = pd.DataFrame(lrows)
    Lk["rank_among_three"] = Lk.groupby("cohort").share_frequently.rank(ascending=False, method="min").astype(int)
    lc.write_csv(Lk, f"{OID}_links.csv")

    A = D[D.cohort == lc.ALL].set_index("item").sort_values("share", ascending=False)
    G = D[D.cohort != lc.ALL]
    ng = G.cohort.nunique()
    lead = G.loc[G.groupby("cohort").share.idxmax()]
    top2 = G[G.rank_in_q1 <= 2]
    cls_top2 = top2.class_INFERRED.value_counts()
    a3, a2 = A.loc["Q1_3", "share"], A.loc["Q1_2", "share"]
    sep_all = []
    for it in A.index[2:]:
        sep_all.append((it, lc.bound_check(a2, A.loc[it, "share"], 319)[2]))
    LA = Lk[Lk.cohort == lc.ALL].set_index("item")
    LG = Lk[Lk.cohort != lc.ALL]
    ref_first = LG[(LG["item"] == REF) & (LG.rank_among_three == 1)].cohort.nunique()
    sep_ref = 0
    for g, d in LG.groupby("cohort"):
        d = d.set_index("item")
        n = int(d.n.iloc[0])
        if all(lc.bound_check(d.loc[REF, "share_frequently"], d.loc[b, "share_frequently"], n)[2] and d.loc[REF, "share_frequently"] > d.loc[b, "share_frequently"] for _, b in LINKS):
            sep_ref += 1
    lc.write_summary(OID, [
        ["all_q1", "; ".join(f"{i} {r.share:.3f}" for i, r in A.iterrows()), "share choosing each quality, all 319, high to low"],
        ["all_q1_classes", "; ".join(f"{i} {'sale' if r.class_INFERRED.startswith('can') else 'relationship'}" for i, r in A.iterrows()), "class INFERRED, in the order above"],
        ["all_top_two", "Q1_3 and Q1_2", f"{a3:.3f} and {a2:.3f}; Q1_2 above every lower quality beyond the worst-case SE: {all(s for _, s in sep_all)} "
         f"({sum(s for _, s in sep_all)} of {len(sep_all)})"],
        ["groups_usable", ng, "groups with n >= 25 in non-overlapping, tabulated dimensions"],
        ["leader_by_group", "; ".join(f"{k} {v}" for k, v in lead["item"].value_counts().items()), "most-chosen quality, count of groups"],
        ["top_two_class_by_group", "; ".join(f"{k} {v}" for k, v in cls_top2.items()), f"class of the qualities ranked 1–2 in each group ({len(top2)} item-group slots incl. ties)"],
        ["groups_q1_3_or_q1_2_lead", int(lead["item"].isin(["Q1_3", "Q1_2"]).sum()), f"of {ng}"],
        ["received_all", "; ".join(f"{i} {LA.loc[i, 'share_frequently']:.3f}" for i in [REF] + [b for _, b in LINKS]), "Q8 share 'Frequently', all 319 (Agree; another question — beside, not compared to Q1)"],
        ["received_ref_first_groups", ref_first, f"groups where Q8_1 (own company and products) is the most frequent of the three; of {ng}"],
        ["received_ref_above_both_separated", sep_ref, f"groups where Q8_1 is above both linked items beyond the worst-case SE; of {ng}"],
        ["q1_9_language", f"{A.loc['Q1_9', 'share']:.3f}", "the quality least often chosen (communicate in our language)"],
    ])

    # ---- visual: left Q1 (Baseline, valued) bars with class hatching; right Q8 (Agree, received) for linked items; concept lines between panels
    lc.setup_plot()
    fig = plt.figure(figsize=(14, 6.4))
    a1 = fig.add_axes([0.30, 0.12, 0.32, 0.76])
    a2 = fig.add_axes([0.80, 0.42, 0.17, 0.40])
    o = A.index.tolist()
    y = np.arange(len(o))[::-1]
    for yi, it in zip(y, o):
        sale = A.loc[it, "class_INFERRED"].startswith("can")
        a1.barh(yi, A.loc[it, "share"], color=lc.C1 if sale else "white", edgecolor=lc.C1, hatch=None if sale else "////", lw=1.2)
        a1.text(A.loc[it, "share"] + 0.01, yi, f"{A.loc[it, 'share'] * 100:.0f}%", va="center", fontsize=8.5)
    a1.set_yticks(y)
    a1.set_yticklabels([f"{it} {lc.short(lc.item_text(it, qm), 58)}" for it in o], fontsize=8.6)
    a1.set_xlim(0, 0.7)
    a1.set_xlabel("Share of all 319 choosing the quality (several answers)")
    a1.grid(axis="x", color=lc.GRID, lw=0.6)
    a1.set_title("Q1 'What qualities make a vendor a strategic, value-added provider?' (Baseline)", loc="left", fontsize=9.6)
    from matplotlib.patches import Patch
    a1.legend(handles=[Patch(facecolor=lc.C1, edgecolor=lc.C1, label="can be shown in the sale (INFERRED)"),
                       Patch(facecolor="white", edgecolor=lc.C1, hatch="////", label="shows only in the relationship (INFERRED)")],
              loc="lower right", fontsize=8, frameon=False)
    items = [REF] + [b for _, b in LINKS]
    yy = np.arange(len(items))[::-1]
    for yi, it in zip(yy, items):
        v = LA.loc[it, "share_frequently"]
        a2.barh(yi, v, color="white" if it == REF else lc.C3, edgecolor=lc.INK, hatch="..." if it == REF else None)
        a2.text(v + 0.01, yi, f"{v * 100:.0f}%", va="center", fontsize=8.5)
    a2.set_yticks(yy)
    a2.set_yticklabels([f"{it} {lc.short(lc.item_text(it, qm), 40)}" for it in items], fontsize=8)
    a2.set_xlim(0, 0.8)
    a2.set_xlabel("Share 'Frequently' (all 319)")
    a2.set_title("Q8 'how often are they prepared…' (Agree)\nanother question: beside, never compared", loc="left", fontsize=9)
    for q1, q8 in LINKS:
        y1 = y[o.index(q1)]
        y2 = yy[items.index(q8)]
        p1 = fig.transFigure.inverted().transform(a1.transData.transform((A.loc[q1, "share"] + 0.08, y1)))
        p2 = fig.transFigure.inverted().transform(a2.transData.transform((0, y2)))
        fig.add_artist(plt.Line2D([p1[0], p2[0] - 0.005], [p1[1], p2[1]], transform=fig.transFigure, color=lc.MUTED, ls="--", lw=1))
    fig.text(0.635, 0.30, "dashed line = concept link (INFERRED):\nQ1_3 ↔ Q8_3 · Q1_2 ↔ Q8_5\nno arithmetic across the two questions (R01)", fontsize=7.8, color=lc.MUTED)
    lc.footer(fig, f"{OID} · EC04 signalling lens (Spence 1973; Nelson 1970) — states no quantity of its own (R12); reads Q1 shares and Q8 'Frequently' shares, each within its own question · "
              f"data outputs/{OID}_q1_signals.csv, outputs/{OID}_links.csv · classes and links authored, INFERRED, for Scott · several answers: Q1 shares do not add to 100% · readings INFERRED", y=0.03)
    lc.save(fig, f"{OID}_signals.svg")
    print(A[["share", "class_INFERRED", "rank_in_q1"]])
    print(lead["item"].value_counts(), cls_top2, LA, ref_first, sep_ref)


if __name__ == "__main__":
    main()
