#!/usr/bin/env python3
"""L20261221-03 — Joint display of survey and written results (QL04): introductions, asked and volunteered — how often a referral moves
decision-makers to initiate a meeting (Q4, Access) beside what the Phase 5 coders found when decision-makers wrote about vendors in their
own words (Q21–Q25).

Question (analytical; lead named on 2026-12-20 for PT75). Asked, decision-makers say a referral often moves them: a colleague inside the
company or a superior moves most of them at least occasionally (Q4). Volunteered, yesterday's concordance found no one writing 'referral'
or 'introduction'. Read from the other side of the coders' frame: in the Phase 5 codes, how often does the vendor's concept 'introductions'
(lexicon L07: warm intro; referral) appear in what decision-makers wrote — and what appears where it would stand (a proven record and
references, trust, a continuing relationship, personal attention)?

Method: QL04 joint display (register; Fetters, Curry & Creswell 2013; Guetterman, Fetters & Creswell 2015): concept rows, two sides,
joined by concept only, never on one axis and never differenced (R08). Asked side: Q4_1–Q4_4 'Frequently' (top box) and at least
occasionally (options 3–4), all 319 and the range across the 39 groups; Q7_4 'The appointment was made through a referral from a trusted
colleague' (selected). Volunteered side: the Phase 5 codes (05_open_ended/codes.csv) on Q21–Q25 — lexicon code L07 (the vendor's concept),
and the behaviour codes fixed before reading as standing where an introduction would: B-PROVEN (track record, references), B-HONEST
(honest and trustworthy), B-RELATIONSHIP (continuity), B-PERSONAL (personal attention) — answers coded, by frame (differentiator / best /
worst), per 100 codable answers, with polarity. Combinations QL04:CODE:behaviour+Q4_1__topbox … Q4_4__topbox (valid.csv). Counts of
answers are not people (R08); no test; written beside structured is colour (Scott, 2026-12-03).
Writes outputs/L20261221-03_asked.csv, _volunteered.csv, _joint.svg, _summary.csv. No respondent is given a role level or stakeholder type.
Usage: python3 -I exploration/lab/runs/2026-12-21/scripts/L03_ql04_introductions_asked_and_volunteered.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261221-03"
Q4 = ["Q4_1", "Q4_2", "Q4_3", "Q4_4"]
CODES = [("L07", "lexicon", "introductions (the vendor's concept)"), ("B-PROVEN", "behaviour", "proven track record, references"),
         ("B-HONEST", "behaviour", "honest and trustworthy"), ("B-RELATIONSHIP", "behaviour", "continuity and long relationship"),
         ("B-PERSONAL", "behaviour", "personal attention")]
FRAMES = ["differentiator", "best", "worst"]


def main():
    gp, coh, qm = lc.gate_profile(), lc.cohorts(), lc.question_map()
    valid = set(lc.rd("06_visualization/inventory/valid.csv").combo_id)
    groups = lc.groups39(coh)
    arow = []
    for it in Q4 + ["Q7_4"]:
        if it == "Q7_4":
            a_top = float(gp[(gp["item"] == it) & (gp.cohort == lc.ALL)].share_f.iloc[0])
            vals = [float(gp[(gp["item"] == it) & (gp.cohort == g)].share_f.iloc[0]) for g in groups]
            a_two, vals2 = np.nan, [np.nan]
            combo = "IS01:Q7_4"
        else:
            a_top = lc.top_share(gp, it, lc.ALL, [4])
            a_two = lc.top_share(gp, it, lc.ALL, [3, 4])
            vals = [lc.top_share(gp, it, g, [4]) for g in groups]
            vals2 = [lc.top_share(gp, it, g, [3, 4]) for g in groups]
            combo = f"QL04:CODE:behaviour+{it}__topbox"
        assert combo in valid, combo
        lo, hi = lc.wilson(a_top, 319)
        arow.append({"item": it, "item_text_VERBATIM": lc.item_text(it, qm), "stem_VERBATIM": lc.stem(it, qm), "measure": "Frequently" if it != "Q7_4" else "selected",
                     "all_319": round(a_top, 4), "wilson_lo": round(lo, 4), "wilson_hi": round(hi, 4), "group_min": round(min(vals), 4), "group_max": round(max(vals), 4),
                     "at_least_occasionally_all_319": round(a_two, 4) if a_two == a_two else np.nan,
                     "at_least_occasionally_group_min": round(np.nanmin(vals2), 4) if it != "Q7_4" else np.nan,
                     "at_least_occasionally_group_max": round(np.nanmax(vals2), 4) if it != "Q7_4" else np.nan, "combo_id": combo})
    A = pd.DataFrame(arow)
    lc.write_csv(A, f"{OID}_asked.csv")

    codes, base, codable = lc.written_frames()
    allcodes = lc.rd("05_open_ended/codes.csv")
    allcodes = allcodes[allcodes["item"].isin(lc.FRAME)]
    lex_total = int((allcodes.layer == "lexicon").sum())
    lex_answers = allcodes[allcodes.layer == "lexicon"].answer_id.nunique()
    n_ans = codable.groupby("f").answer_id.nunique()
    vrow = []
    for code, layer, gloss in CODES:
        c = codes[(codes.code == code) & (codes.layer == layer)]
        call = allcodes[(allcodes.code == code) & (allcodes.layer == layer)]
        r = {"code": code, "layer": layer, "gloss": gloss, "answers_all_codes": int(call.answer_id.nunique()), "respondents": int(call.respid.nunique())}
        for f in FRAMES:
            k = int(c[c.f == f].answer_id.nunique())
            r[f"{f}_answers"] = k
            r[f"{f}_per_100"] = round(100 * k / n_ans[f], 2)
            r[f"{f}_plus"] = int(c[(c.f == f) & (c.polarity == "+")].answer_id.nunique())
            r[f"{f}_minus"] = int(c[(c.f == f) & (c.polarity == "-")].answer_id.nunique())
        vrow.append(r)
    V = pd.DataFrame(vrow)
    for f in FRAMES:
        V[f"{f}_codable_answers"] = int(n_ans[f])
    lc.write_csv(V, f"{OID}_volunteered.csv")
    a = A.set_index("item")
    v = V.set_index("code")
    lc.write_summary(OID, [
        ["asked_frequently", "; ".join(f"{it} {a.loc[it, 'all_319']:.3f}" for it in Q4), "Q4 'Frequently', all 319: colleague in the company; colleague outside; subordinate; superior"],
        ["asked_at_least_occasionally", "; ".join(f"{it} {a.loc[it, 'at_least_occasionally_all_319']:.3f}" for it in Q4), "Q4 options 3–4, all 319"],
        ["asked_group_range", "; ".join(f"{it} {a.loc[it, 'group_min']:.2f}–{a.loc[it, 'group_max']:.2f}" for it in Q4), "Q4 'Frequently' across the 39 groups"],
        ["q7_4", f"{a.loc['Q7_4', 'all_319']:.3f}", f"referral from a trusted colleague as a reason the appointment was made; groups {a.loc['Q7_4', 'group_min']:.2f}–{a.loc['Q7_4', 'group_max']:.2f}"],
        ["codable_answers", "; ".join(f"{f} {int(n_ans[f])}" for f in FRAMES), "Q21–Q25 answers with a valence code (Phase 5)"],
        ["lexicon_codes", lex_total, f"lexicon codes on Q21–Q25 ({lex_answers} answers); L07 introductions among them: {int(v.loc['L07', 'answers_all_codes'])}"],
        ["l07", int(v.loc["L07", "answers_all_codes"]), "answers coded with the vendor's concept 'introductions' (L07)"],
    ] + [[c.lower().replace("-", "_"), int(v.loc[c, "answers_all_codes"]),
          "; ".join(f"{f} {int(v.loc[c, f + '_answers'])} ({v.loc[c, f + '_per_100']:.1f} per 100; +{int(v.loc[c, f + '_plus'])}/−{int(v.loc[c, f + '_minus'])})" for f in FRAMES)
          + f"; respondents {int(v.loc[c, 'respondents'])}"] for c, _, _ in CODES[1:]])

    # ---- visual: two panels, side by side, concept rows aligned; no shared axis (R08)
    lc.setup_plot()
    fig = plt.figure(figsize=(17.5, 7.8))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.05, 1], wspace=0.85)
    ax, bx = fig.add_subplot(gs[0]), fig.add_subplot(gs[1])
    y = np.arange(len(A))
    ax.barh(y, A.at_least_occasionally_all_319.fillna(0), color="#e0e0e0", edgecolor=lc.INK, lw=0.5, hatch="..", label="at least occasionally (options 3–4)")
    ax.barh(y, A.all_319, color=lc.C1, edgecolor=lc.INK, lw=0.5, label="'Frequently' (Q4) · selected (Q7_4)")
    for yi, r in enumerate(A.itertuples()):
        ax.plot([r.group_min, r.group_max], [yi + 0.32, yi + 0.32], color=lc.INK, lw=1.2, marker="|", ms=8)
        ax.text(r.all_319 + 0.01, yi - 0.05, f"{r.all_319:.2f}", va="center", fontsize=8, color=lc.INK, fontweight="bold")
        if r.at_least_occasionally_all_319 == r.at_least_occasionally_all_319:
            ax.text(r.at_least_occasionally_all_319 + 0.01, yi - 0.05, f"{r.at_least_occasionally_all_319:.2f}", va="center", fontsize=8, color=lc.MUTED)
    ax.set_yticks(y)
    ax.set_yticklabels([f"{r.item}: {lc.short(r.item_text_VERBATIM, 52)}" for r in A.itertuples()], fontsize=8.2)
    ax.set_ylim(len(A) - 0.4, -0.7)
    ax.set_xlim(0, 1.05)
    ax.set_xlabel("Share of decision-makers (all 319); bar under each = range across the 39 groups ('Frequently')")
    ax.legend(fontsize=7.6, frameon=False, loc="lower right")
    ax.set_title("ASKED (Access) — Q4 'How often do you initiate a meeting after the following\ntypes of referrals?' and Q7_4 (VERBATIM): shares of people", loc="left", fontsize=9.5)
    yy = np.arange(len(V))
    h = 0.26
    hat = {"differentiator": "", "best": "//", "worst": "xx"}
    col = {"differentiator": "#bdbdbd", "best": lc.C3, "worst": lc.C2}
    for k, f in enumerate(FRAMES):
        vals = V[f"{f}_answers"].values
        bx.barh(yy + (k - 1) * h, vals, height=h, color=col[f], hatch=hat[f], edgecolor=lc.INK, lw=0.5, label=f"{f} ({int(n_ans[f])} codable answers)")
        for yi, val in enumerate(vals):
            bx.text(val + 0.4, yi + (k - 1) * h, str(int(val)), va="center", fontsize=7.6)
    bx.set_yticks(yy)
    bx.set_yticklabels([f"{c} — {g}" for c, _, g in CODES], fontsize=8.2)
    bx.set_ylim(len(V) - 0.5, -0.7)
    bx.set_xlabel("Written answers coded (Phase 5), Q21–Q25 — answers, not people")
    bx.legend(fontsize=7.6, frameon=False, loc="lower right")
    bx.set_title(f"VOLUNTEERED (Q21–Q25, in their own words) — the coders' frame:\nthe vendor's concept L07 coded in {int(v.loc['L07', 'answers_all_codes'])} of {lex_answers} answers "
                 f"carrying a lexicon code", loc="left", fontsize=9.5)
    fig.suptitle("Introductions, asked and volunteered — joined by concept only, never on one axis (R08)", x=0.01, ha="left", fontsize=11, y=1.0)
    lc.footer(fig, f"{OID} · QL04 joint display (Fetters, Curry & Creswell 2013) · left: survey shares of people; right: counts of written answers by code and frame — different units, "
                   "separate axes · hatching per frame and values printed, not colour alone · codes from 05_open_ended/codes.csv; written beside structured is colour", y=0.0)
    lc.save(fig, f"{OID}_joint.svg")
    print(open(lc.OUT / f"{OID}_summary.csv").read())


if __name__ == "__main__":
    main()
