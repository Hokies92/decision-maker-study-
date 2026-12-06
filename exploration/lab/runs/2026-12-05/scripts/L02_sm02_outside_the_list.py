#!/usr/bin/env python3
"""L20261205-02 — SM02 Non-substantive answer share: where decision-makers stepped outside the answer list.

Question: the answer lists of the survey are one vantage on the decision-maker's experience (written by the designer). How
often did decision-makers step outside them — 'Other (please specify)' or 'Don't know / not applicable' — and when they wrote
something in, what was it about?
Method: SM02 non-substantive answer share (Groves et al. 2009) with Wilson 95% intervals; items are listed side by side and
never subtracted or ratioed across questions (R01). Written-in answers ('please specify', 05_open_ended/corpus.csv, frame
'specify') are shown in a separate panel as colour: their counts are answers, not shares of people, and are never put on the
structured axis (R08). Their content is read through the Phase 5 codes (05_open_ended/codes.csv: behaviour layer; coder
provenance INFERRED in source).
Operation: mirror (structured list vs written-in words). Line of demarcation: structured vs written.
Combinations: SM02:Q1_11, SM02:Q7_8, SM02:Q11_7, SM02:Q15_7, SM02:Q15_8, SM02:Q17, SM02:Q18, SM02:Q20_PurchaseLimit (valid.csv).
Writes outputs/L20261205-02_nonsubstantive.csv, outputs/L20261205-02_written_in.csv, outputs/L20261205-02_outside_the_list.svg,
outputs/L20261205-02_summary.csv.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261205-02"
# (item, option value or '' for a several-answer option, kind) — options read from the gate profile labels
SPEC = [("Q1_11", "", "other"), ("Q7_8", "", "other"), ("Q11_7", "", "other"), ("Q15_7", "", "other"), ("Q15_8", "", "dont_know"),
        ("Q17", 6, "dont_know"), ("Q18", 6, "other"), ("Q18", 7, "dont_know"), ("Q20_PurchaseLimit", 4, "dont_know")]
WRITTEN_FOR = {"Q1_11": "Q1_Other", "Q7_8": "Q7_Other", "Q15_7": "Q15_Other", "Q18": "Q18_Other"}


def main():
    gp = lc.gate_profile()
    qm = lc.question_map()
    a = gp[gp.cohort == lc.ALL]
    rows = []
    for it, opt, kind in SPEC:
        q = a[a["item"] == it]
        r = q[q.o == float(opt)] if opt != "" else q
        s, n = float(r.share_f.iloc[0]), int(float(r.base.iloc[0]))
        lo, hi = lc.wilson(s, n)
        rows.append({"item": it, "option": opt, "kind": kind, "gate": r.gate.iloc[0], "stem_VERBATIM": lc.stem(it, qm),
                     "option_label_VERBATIM": r.option_label.iloc[0], "base": n, "share": round(s, 4), "lo": round(lo, 4), "hi": round(hi, 4),
                     "count_reconstructed": int(round(s * n))})
    S = pd.DataFrame(rows)
    lc.write_csv(S, f"{OID}_nonsubstantive.csv")

    # written-in answers (colour; answers, not people)
    corp = lc.rd("05_open_ended/corpus.csv")
    codes = lc.rd("05_open_ended/codes.csv")
    sp = corp[(corp.frame == "specify") & (corp.non_answer == "False")]
    beh = codes[(codes.layer == "behaviour") & codes.answer_id.isin(sp.answer_id)]
    wrows = []
    for item, g in sp.groupby("item"):
        b = beh[beh.answer_id.isin(g.answer_id)].code.value_counts()
        wrows.append({"written_item": item, "answers": len(g), "answers_with_behaviour_code": int(beh[beh.answer_id.isin(g.answer_id)].answer_id.nunique()),
                      "behaviour_codes": "; ".join(f"{k} {v}" for k, v in sorted(b.items(), key=lambda kv: (-kv[1], kv[0])))})
    W = pd.DataFrame(wrows).sort_values(["answers", "written_item"], ascending=[False, True]).reset_index(drop=True)
    lc.write_csv(W, f"{OID}_written_in.csv")

    q15 = sp[sp["item"] == "Q15_Other"]
    # price / budget words: dictionary written after reading the Q15 write-ins (exploratory; stated, INFERRED)
    import re
    PRICE = re.compile(r"\b(budget\w*|cost\w*|kosten|expensive|price\w*|pricing|fund\w*)\b", re.I)
    q15 = sp[sp["item"] == "Q15_Other"]
    q15_dict = int(q15.text.map(lambda t: bool(PRICE.search(t))).sum())
    q15_price = beh[beh.answer_id.isin(q15.answer_id) & (beh.code == "B-PRICE")].answer_id.nunique()
    oth = S[S.kind == "other"]
    dk = S[S.kind == "dont_know"]
    lc.write_summary(OID, [
        ["items", len(S), "non-substantive options in valid SM02 combinations"],
        ["max_other_share", oth.share.max(), oth.loc[oth.share.idxmax(), "item"]],
        ["max_dont_know_share", dk.share.max(), dk.loc[dk.share.idxmax(), "item"]],
        ["items_below_5pct", int((S.share < 0.05).sum()), f"of {len(S)}"],
        ["written_in_answers", int(W.answers.sum()), f"{len(W)} written-in items (frame 'specify', non-answers dropped)"],
        ["largest_written_in", W.written_item.iloc[0], f"{int(W.answers.iloc[0])} answers"],
        ["q15_other_answers", len(q15), "why an interested decision-maker did not buy, in their words"],
        ["q15_other_price_coded", int(q15_price), "Q15_Other answers coded B-PRICE (Phase 5 behaviour layer)"],
        ["q15_other_price_words", q15_dict, "Q15_Other answers with a price or budget word (dictionary fixed after reading; INFERRED)"],
        ["q15_7_share", float(S[S["item"] == "Q15_7"].share.iloc[0]), "'Other' chosen in the structured Q15 list"],
    ])

    # ---- visual: two panels, two axes (R08): structured shares left, written-in answers right
    lc.setup_plot()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.4, 5.6), gridspec_kw={"width_ratios": [1.1, 1]})
    S2 = S.iloc[::-1].reset_index(drop=True)
    for i, r in S2.iterrows():
        hatch = "" if r.kind == "other" else "///"
        ax1.barh(i, r.share * 100, color=lc.C6 if r.kind == "other" else "white", edgecolor=lc.INK, hatch=hatch, lw=0.7)
        ax1.plot([r.lo * 100, r.hi * 100], [i, i], color=lc.INK, lw=1)
        ax1.text(r.hi * 100 + 0.3, i, f"{r.share * 100:.1f}%", va="center", fontsize=8)
    ax1.set_yticks(range(len(S2)))
    ax1.set_yticklabels([f"{r['item']} · {lc.short(r.option_label_VERBATIM, 30)}" for _, r in S2.iterrows()], fontsize=8)
    ax1.set_xlabel("Share of all 319 (Wilson 95% interval)")
    ax1.set_xlim(0, max(10, S.hi.max() * 100 + 3))
    ax1.grid(axis="x", color=lc.GRID, lw=0.6)
    ax1.set_title("Structured: chose 'Other' (solid) or 'Don't know / N/A' (hatched)", loc="left", fontsize=9.5)
    W2 = W.iloc[::-1].reset_index(drop=True)
    ax2.barh(range(len(W2)), W2.answers, color="white", edgecolor=lc.INK, lw=0.7)
    for i, r in W2.iterrows():
        top = r.behaviour_codes.split(";")[0] if r.behaviour_codes else "(no behaviour code)"
        ax2.text(r.answers + 0.4, i, lc.short(top, 30), va="center", fontsize=7.6, color=lc.MUTED)
    ax2.set_yticks(range(len(W2)))
    ax2.set_yticklabels(W2.written_item, fontsize=8)
    ax2.set_xlabel("Written-in answers (count of answers, not people)")
    ax2.set_xlim(0, W.answers.max() * 1.9)
    ax2.set_title("Written: 'please specify' answers and their most frequent code", loc="left", fontsize=9.5)
    fig.suptitle(f"Outside the answer list: at most {S.share.max() * 100:.1f}% of decision-makers leave it — but the Q15 write-ins name price and budget, "
                 f"which the list does not ({q15_dict} of {len(q15)})", x=0.01, ha="left", fontsize=10.5)
    lc.footer(fig, f"{OID} · SM02 non-substantive answer share (Groves et al. 2009) · two panels, two axes: shares of people and counts of written answers are never "
              "put on one axis or differenced (R08) and items of different questions are never subtracted (R01) · codes from 05_open_ended/codes.csv (INFERRED in source) "
              "· grid 'Other' rows (Q8_8, Q12_10, Q13_10, Q19_7) are not SM02 combinations in valid.csv and are not shown on the left")
    fig.tight_layout(rect=(0, 0.02, 1, 0.95))
    lc.save(fig, f"{OID}_outside_the_list.svg")
    print(S[["item", "option", "share", "base"]].to_string())
    print(W.to_string())


if __name__ == "__main__":
    main()
