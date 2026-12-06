#!/usr/bin/env python3
"""L20261205-05 — EC02 Search costs: who bears the cost of finding — the vendor searching for the decision-maker, or the
decision-maker searching for a vendor?

Question: at Access, a vendor's vocabulary is about its own search for customers ('prospecting; outbound; cadence; touches',
'warm intro; referral', 'intent signal' — asymmetry lexicon L05–L09, INFERRED in source). Read through Stigler's economics of
search, what do the measured Access results say about the decision-maker's side of the same moment: which routes to a meeting
are cheap for them and which are costly?
Method: EC02 search costs (Stigler 1961) — an interpretive lens (R12): it states no quantity of its own. The numbers shown are
measured results read from the Phase 4 gate profile, each within its own question: Q3 (likely to respond to each method of
being contacted), Q4 (initiate a meeting after each type of referral), Q7 (reasons to take an appointment; several answers),
and Q5 (requests screened out by staff; from L20261205-03). Items of different questions sit on separate axes and are never
subtracted or ratioed (R01). Neighbouring items within one question are called separated only beyond the worst-case bound
for answers of the same people.
Operation: inversion (the vendor's search for customers as the decision-maker's search and screening cost).
Line of demarcation: vendor vocabulary vs decision-maker experience, within the Access gate (R13: search costs speak to Access).
Combinations: EC02:Q3_1__top2 … Q3_6__top2, EC02:Q4_1__top2 … Q4_4__top2 (and __topbox), EC02:Q7_1 … Q7_7, EC02:Q5 (valid.csv).
Writes outputs/L20261205-05_access_routes.csv, outputs/L20261205-05_search_costs.svg, outputs/L20261205-05_summary.csv.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261205-05"
PANELS = [
    ("Q3", [f"Q3_{i}" for i in range(1, 7)], "vendor reaches out (vendor-initiated contact)", "grid"),
    ("Q4", [f"Q4_{i}" for i in range(1, 5)], "someone the decision-maker trusts refers", "grid"),
    ("Q7", [f"Q7_{i}" for i in range(1, 8)], "why the decision-maker takes the appointment", "several"),
]
LEX = {"Q3": "L05", "Q4": "L07", "Q7": "L08"}


def main():
    gp = lc.gate_profile()
    qm = lc.question_map()
    lex = lc.rd("01_instrument_reconstruction/asymmetry_lexicon.csv").set_index("entry_id")
    a = gp[gp.cohort == lc.ALL]
    rows = []
    for q, items, role, fmt in PANELS:
        for it in items:
            r = a[a["item"] == it]
            if fmt == "grid":
                top2 = float(r[r.o.isin([3.0, 4.0])].share_f.sum())
                top1 = float(r[r.o == 4.0].share_f.sum())
                low = float(r[r.o.isin([1.0, 2.0])].share_f.sum())
            else:
                top2, top1, low = float(r.share_f.iloc[0]), float("nan"), float("nan")
            rows.append({"question": q, "item": it, "route_role": role, "item_VERBATIM": lc.item_text(it, qm), "stem_VERBATIM": lc.stem(it, qm),
                         "share_occasionally_or_frequently_or_chosen": round(top2, 4), "share_frequently": round(top1, 4) if top1 == top1 else "",
                         "share_never_or_rarely": round(low, 4) if low == low else "", "lexicon_entry": LEX[q],
                         "vendor_term_INFERRED": lex.loc[LEX[q], "vendor_term"]})
    D = pd.DataFrame(rows)
    # separation from the item ranked first in its own question (same people: worst-case bound)
    sep = []
    for q, g in D.groupby("question", sort=False):
        key = "share_frequently" if q != "Q7" else "share_occasionally_or_frequently_or_chosen"
        vals = g[key].astype(float)
        top = vals.max()
        for i, v in vals.items():
            sep.append((i, "top" if v == top else ("separated from top" if lc.bound_check(top, v, 319)[2] else "not separated from top")))
    D["vs_top_in_question"] = pd.Series(dict(sep))
    lc.write_csv(D, f"{OID}_access_routes.csv")

    s3 = pd.read_csv(lc.OUT / "L20261205-03_summary.csv", dtype=str).set_index("metric").value
    g = D.set_index("item")
    q3top = D[D.question == "Q3"].sort_values("share_frequently", ascending=False).iloc[0]
    q4top = D[D.question == "Q4"].sort_values("share_frequently", ascending=False).iloc[0]
    lc.write_summary(OID, [
        ["q3_top_channel", q3top["item"], f"{q3top.item_VERBATIM}: frequently {float(q3top.share_frequently):.4f}"],
        ["q3_phone_frequently", float(g.loc["Q3_1", "share_frequently"]), ""],
        ["q3_email_frequently", float(g.loc["Q3_3", "share_frequently"]), ""],
        ["q3_linkedin_never_rarely", float(g.loc["Q3_4", "share_never_or_rarely"]), ""],
        ["q3_twitter_never_rarely", float(g.loc["Q3_5", "share_never_or_rarely"]), ""],
        ["q4_top_referral", q4top["item"], f"{q4top.item_VERBATIM}: frequently {float(q4top.share_frequently):.4f}"],
        ["q4_superior_frequently", float(g.loc["Q4_4", "share_frequently"]), ""],
        ["q4_subordinate_frequently", float(g.loc["Q4_3", "share_frequently"]), ""],
        ["q7_already_looking", float(g.loc["Q7_1", "share_occasionally_or_frequently_or_chosen"]), ""],
        ["q7_business_problem", float(g.loc["Q7_2", "share_occasionally_or_frequently_or_chosen"]), ""],
        ["q7_referral", float(g.loc["Q7_4", "share_occasionally_or_frequently_or_chosen"]), ""],
        ["q7_compelling_conversation", float(g.loc["Q7_7", "share_occasionally_or_frequently_or_chosen"]), ""],
        ["q5_over_40pct_screened", float(s3["all_q5_over_40pct"]), "read from L20261205-03"],
    ])

    # ---- visual: three panels, three questions, three axes (R01)
    lc.setup_plot()
    fig, axes = plt.subplots(1, 3, figsize=(13.6, 5.4), gridspec_kw={"width_ratios": [1, 0.8, 1.1]})
    for ax, (q, items, role, fmt) in zip(axes, PANELS):
        g2 = D[D.question == q].reset_index(drop=True)
        y = range(len(g2))
        if fmt == "grid":
            ax.barh(y, g2.share_frequently.astype(float) * 100, color=lc.C1, edgecolor=lc.INK, lw=0.6, label="frequently")
            ax.barh(y, (g2.share_occasionally_or_frequently_or_chosen - g2.share_frequently.astype(float)) * 100,
                    left=g2.share_frequently.astype(float) * 100, color="white", edgecolor=lc.INK, hatch="///", lw=0.6, label="occasionally")
            for i, r in g2.iterrows():
                ax.text(r.share_occasionally_or_frequently_or_chosen * 100 + 1, i, f"{float(r.share_frequently) * 100:.0f}% / {r.share_occasionally_or_frequently_or_chosen * 100:.0f}%", va="center", fontsize=7.6)
            if q == "Q3":
                ax.legend(loc="center right", fontsize=7.5, frameon=True, title="Q3 and Q4", title_fontsize=7.5)
            ax.set_xlabel("Share of 319: frequently / occasionally or more")
        else:
            ax.barh(y, g2.share_occasionally_or_frequently_or_chosen * 100, color=lc.C3, edgecolor=lc.INK, lw=0.6)
            for i, r in g2.iterrows():
                ax.text(r.share_occasionally_or_frequently_or_chosen * 100 + 1, i, f"{r.share_occasionally_or_frequently_or_chosen * 100:.0f}%", va="center", fontsize=7.6)
            ax.set_xlabel("Share of 319 choosing the reason (several answers)")
        ax.set_yticks(list(y))
        ax.set_yticklabels([lc.short(t, 34) for t in g2.item_VERBATIM], fontsize=7.8)
        ax.invert_yaxis()
        ax.set_xlim(0, 118)
        ax.grid(axis="x", color=lc.GRID, lw=0.6)
        ax.set_title(f"{q}: {role}\nvendor term: {lc.short(g2.vendor_term_INFERRED.iloc[0], 40)}", loc="left", fontsize=8.8)
    fig.suptitle(f"Search costs at Access: decision-makers act on their own need ({float(g.loc['Q7_1', 'share_occasionally_or_frequently_or_chosen']) * 100:.0f}% already looking) "
                 f"and on referrals from above; a salesperson's conversation is the reason for {float(g.loc['Q7_7', 'share_occasionally_or_frequently_or_chosen']) * 100:.0f}%, "
                 f"and {float(s3['all_q5_over_40pct']) * 100:.0f}% have most requests screened", x=0.01, ha="left", fontsize=10)
    lc.footer(fig, f"{OID} · EC02 search costs (Stigler 1961): interpretive lens, states no quantity of its own (R12); every number is a measured result from "
              "04_analytics_library/outputs/T01/gate_profile.csv · three questions, three axes, never combined (R01) · vendor terms from the asymmetry lexicon "
              "(INFERRED in source) · group-level data", y=-0.02)
    fig.tight_layout(rect=(0, 0.03, 1, 0.92))
    lc.save(fig, f"{OID}_search_costs.svg")
    print(D[["item", "share_frequently", "share_occasionally_or_frequently_or_chosen", "vs_top_in_question"]].to_string())


if __name__ == "__main__":
    main()
