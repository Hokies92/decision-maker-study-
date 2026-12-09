#!/usr/bin/env python3
"""L20261208-07 — QL04 joint display: what the survey calls table stakes or a differentiator in a meeting (Q13), set beside what
decision-makers praise in their best relationships and blame in their worst (written), concept by concept.

Question: PT11 (candidate) reads from Q13 alone that teaching or challenging the decision-maker is table stakes and a meeting
focused on their business problem is what sets a vendor apart; PT20 (candidate) reads from the written answers alone that what
wins and what loses are mostly different behaviours. Does each reading hold when the other source is set beside it — the
structured vs written line, which neither pattern has crossed?
Method: QL04 joint display of survey and written results (Fetters, Curry & Creswell 2013; register method, valid.csv
QL04:CODE:behaviour+Q13_k__differentiator, k = 1 … 9; condition R12: interpretation only). Convergence coding after the
triangulation protocol (Farmer et al. 2006): agree / expand / disagree / silent, by a rule fixed before reading the numbers.
Structured side (all 319; Q13 'How important and differentiating are the following for a meeting with a vendor sales person?'):
    table stakes    'Important, but not a differentiator' above 'Important, and a differentiator' beyond the worst-case SE
    differentiator  the reverse
    split           not separated
Written side (decision-makers with a codable answer; Phase 5 behaviour codes, one coder, INFERRED): the share naming any code of
the concept in the best frame (Q22 + Q24) and in the worst frame (Q23 + Q25), classed as in L20261207-04 (Johnston 1995; Kano et
al. 1984): satisfier, dissatisfier, both sides, rare. Q21 (what differentiates, in the abstract) shown as colour.
Convergence (Kano reading, fixed in advance): table stakes ↔ dissatisfier or both sides = agree (a must-be: noticed when
absent); differentiator ↔ satisfier = agree (attractive: praised when present); table stakes ↔ satisfier, differentiator ↔
dissatisfier = disagree; split ↔ any = expand; any ↔ rare = silent.
Concept links (INFERRED, fixed before counting; one line each in the data file): which behaviour codes carry each Q13 item.
Rules: joined by concept only, never by respondent; survey shares and written counts are never put on one axis or differenced
(R08); no arithmetic across sources (R01); no role level or stakeholder type on any respondent.
Writes outputs/L20261208-07_joint_display.csv, outputs/L20261208-07_joint_display.svg, outputs/L20261208-07_summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-08/scripts/L07_ql04_joint_display_q13_kano.py
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261208-07"
# concept links, fixed before counting (INFERRED): Q13 item -> (concept, behaviour codes, rationale)
LINKS = {
    "Q13_1": ("A conversation, not a pitch", ["B-LISTENS", "B-CUSTOMER-FIRST"], "a conversation rather than a presentation = listening; the customer's agenda before the sale"),
    "Q13_2": ("Structured and to the point", ["B-PREPARED", "B-COMMUNICATES"], "structure and brevity = preparation and clear communication"),
    "Q13_3": ("About my business problem, not only their product", ["B-KNOWS-BUSINESS", "B-SOLVES-PROBLEMS"], "addresses my business problems = knows my business; solves my problem"),
    "Q13_4": ("New knowledge about my industry or business", ["B-INSIGHT"], "brings insight and ideas"),
    "Q13_5": ("Teaches me a new way of approaching my problems", ["B-INSIGHT"], "brings insight and ideas"),
    "Q13_6": ("Insight beyond their products that helps solve my problem", ["B-INSIGHT", "B-SOLVES-PROBLEMS"], "insight; solves my problem"),
    "Q13_7": ("The information I was looking for at that time", ["B-RESPONSIVE", "B-COMMUNICATES"], "right information at the right time = responsive; communicates clearly"),
    "Q13_8": ("Changes my mind or teaches me", ["B-INSIGHT"], "brings insight and ideas"),
    "Q13_9": ("A new or better way to approach my problem", ["B-INSIGHT", "B-SOLVES-PROBLEMS"], "insight; solves my problem"),
}
JUDGE = {("table stakes", "dissatisfier"): "agree", ("table stakes", "both sides"): "agree", ("differentiator", "satisfier"): "agree",
         ("table stakes", "satisfier"): "disagree", ("differentiator", "dissatisfier"): "disagree"}


def written_class(nb, Nb, nw, Nw):
    pb, pw = nb / Nb, nw / Nw
    se = math.sqrt(pb * (1 - pb)) / math.sqrt(Nb) + math.sqrt(pw * (1 - pw)) / math.sqrt(Nw)
    sep = abs(pb - pw) > 1.96 * se
    if sep and pw > pb and pw >= 0.03:
        return "dissatisfier", pb, pw, se, sep
    if sep and pb > pw and pb >= 0.03:
        return "satisfier", pb, pw, se, sep
    if not sep and pb >= 0.05 and pw >= 0.05:
        return "both sides", pb, pw, se, sep
    return "rare", pb, pw, se, sep


def main():
    gp, coh, qm = lc.gate_profile(), lc.cohorts(), lc.question_map()
    N = int(coh.loc[lc.ALL, "n_i"])
    codes, base, _ = lc.written_frames()
    beh = codes[codes.layer == "behaviour"]
    rows = []
    for it, (concept, cl, why) in LINKS.items():
        q = gp[(gp["item"] == it) & (gp.cohort == lc.ALL)].dropna(subset=["o"]).set_index("o").share_f
        ts, df, ni = float(q.get(2.0, 0)), float(q.get(3.0, 0)), float(q.get(1.0, 0))
        d, se_s, rob = lc.bound_check(ts, df, N)
        s_cls = ("table stakes" if ts > df else "differentiator") if rob else "split"
        hit = beh[beh.code.isin(cl)]
        nb, nw, nd = (hit[hit.f == f].respid.nunique() for f in ["best", "worst", "differentiator"])
        w_cls, pb, pw, se_w, sep = written_class(nb, int(base["best"]), nw, int(base["worst"]))
        judge = "silent" if w_cls == "rare" else ("expand" if s_cls == "split" else JUDGE.get((s_cls, w_cls), "expand"))
        rows.append({"item": it, "combo_id": f"QL04:CODE:behaviour+{it}__differentiator", "item_text_VERBATIM": lc.item_text(it, qm), "concept_INFERRED": concept,
                     "linked_codes_INFERRED": ";".join(cl), "link_rationale_INFERRED": why,
                     "survey_n": N, "survey_not_important": round(ni, 4), "survey_table_stakes": round(ts, 4), "survey_differentiator": round(df, 4),
                     "survey_worst_case_se": round(se_s, 4), "survey_class": s_cls,
                     "written_best_respondents": nb, "written_best_base": int(base["best"]), "written_best_share": round(pb, 4),
                     "written_worst_respondents": nw, "written_worst_base": int(base["worst"]), "written_worst_share": round(pw, 4),
                     "written_worst_case_se": round(se_w, 4), "written_class": w_cls,
                     "written_q21_respondents": nd, "written_q21_base": int(base["differentiator"]), "written_q21_share_colour": round(nd / base["differentiator"], 4),
                     "convergence_INFERRED": judge})
    J = pd.DataFrame(rows)
    lc.write_csv(J, f"{OID}_joint_display.csv")
    vc = J.convergence_INFERRED.value_counts()
    ins = J[J.linked_codes_INFERRED.str.contains("B-INSIGHT")]
    lc.write_summary(OID, [
        ["concepts", len(J), "Q13 items 1–9, each linked to behaviour codes (INFERRED)"],
        ["survey_classes", "; ".join(f"{k} {v}" for k, v in J.survey_class.value_counts().items()), "all 319, beyond the worst-case SE"],
        ["survey_differentiator_range", f"{J.survey_differentiator.min():.4f} to {J.survey_differentiator.max():.4f}", "'Important, and a differentiator'"],
        ["written_classes", "; ".join(f"{r.item} {r.written_class}" for r in J.itertuples()), ""],
        ["convergence", "; ".join(f"{k} {v}" for k, v in vc.items()), "agree / expand / disagree / silent (rule fixed in advance)"],
        ["by_item", "; ".join(f"{r.item} {r.survey_class} ↔ {r.written_class} = {r.convergence_INFERRED}" for r in J.itertuples()), ""],
        ["insight_written", f"best {ins.iloc[0].written_best_share:.4f}; worst {ins.iloc[0].written_worst_share:.4f}; Q21 {ins.iloc[0].written_q21_share_colour:.4f}",
         f"'Brings insight and ideas' alone ({ins.iloc[0]['item']}): share of decision-makers naming it"],
        ["business_problem", f"survey: table stakes {J.set_index('item').loc['Q13_3', 'survey_table_stakes']:.4f}, differentiator {J.set_index('item').loc['Q13_3', 'survey_differentiator']:.4f}; "
                             f"written: best {J.set_index('item').loc['Q13_3', 'written_best_share']:.4f}, worst {J.set_index('item').loc['Q13_3', 'written_worst_share']:.4f}",
         "Q13_3 'Addresses not only their product, but my business problems.'"],
    ])

    # ---- visual: two panels sharing rows (never one axis), judgement column on the right
    lc.setup_plot()
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(14.5, 7.2), sharey=True, gridspec_kw={"width_ratios": [1.15, 1]})
    y = np.arange(len(J))
    a1.barh(y, J.survey_table_stakes * 100, color="white", ec=lc.MUTED, hatch="..", label="Important, but not a differentiator")
    a1.barh(y, J.survey_differentiator * 100, left=J.survey_table_stakes * 100, color=lc.C1, label="Important, and a differentiator")
    a1.barh(y, J.survey_not_important * 100, left=(J.survey_table_stakes + J.survey_differentiator) * 100, color="#e6e6e6", label="Not important")
    for i, r in J.iterrows():
        a1.text(r.survey_table_stakes * 50, i, f"{r.survey_table_stakes * 100:.0f}%", ha="center", va="center", fontsize=8, bbox=dict(fc="white", ec="none", pad=0.5))
        a1.text((r.survey_table_stakes + r.survey_differentiator / 2) * 100, i, f"{r.survey_differentiator * 100:.0f}%", ha="center", va="center", fontsize=8, color="white",
                fontweight="bold")
    a1.set_yticks(y)
    a1.set_yticklabels([f"{r.item} {lc.short(r.concept_INFERRED, 44)}" for r in J.itertuples()], fontsize=8.4)
    a1.invert_yaxis()
    a1.set_xlim(0, 100)
    a1.set_xlabel("SURVEY · % of all 319 (Q13)")
    a1.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=2, fontsize=7.8, frameon=False)
    for i, r in J.iterrows():
        a2.plot([r.written_best_share * 100, r.written_worst_share * 100], [i, i], color=lc.GRID, lw=2, zorder=0)
        a2.plot(r.written_best_share * 100, i, "o", color=lc.C3, ms=7)
        a2.plot(r.written_worst_share * 100, i, "v", color="white", mec=lc.C2, mew=1.8, ms=7.5)
        a2.plot(r.written_q21_share_colour * 100, i, "|", color=lc.MUTED, ms=11, mew=1.6)
        a2.text(57, i, f"{r.survey_class} ↔ {r.written_class}\n= {r.convergence_INFERRED.upper()}", va="center", fontsize=7.6,
                fontweight="bold" if r.convergence_INFERRED in ("agree", "disagree") else "normal")
    a2.set_xlim(0, 80)
    a2.axvline(55, color=lc.INK, lw=0.5)
    a2.set_xticks([0, 10, 20, 30, 40, 50])
    a2.grid(axis="x", color=lc.GRID, lw=0.5)
    a2.set_xlabel("WRITTEN · % of decision-makers naming the linked behaviours (codable answers)")
    a2.plot([], [], "o", color=lc.C3, label=f"best (Q22 + Q24, n {int(base['best'])})")
    a2.plot([], [], "v", color="white", mec=lc.C2, mew=1.8, label=f"worst (Q23 + Q25, n {int(base['worst'])})")
    a2.plot([], [], "|", color=lc.MUTED, ms=10, mew=1.6, label=f"Q21 differentiator (colour, n {int(base['differentiator'])})")
    a2.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=2, fontsize=7.8, frameon=False)
    fig.suptitle(f"Joint display, concept by concept: survey (Q13) beside written accounts — {', '.join(f'{k} {v}' for k, v in vc.items())} "
                 "(Kano reading, rule fixed in advance)", x=0.01, ha="left", fontsize=10.4)
    lc.footer(fig, f"{OID} · QL04 joint display (Fetters, Curry & Creswell 2013); convergence coding (Farmer et al. 2006); satisfier / dissatisfier classes (Johnston 1995; "
              "Kano et al. 1984) · two panels, never one axis: survey shares and written counts are not compared numerically (R08, R01) · joined by concept only, never by "
              "respondent · concept links and judgements INFERRED · one coder (written codes)", y=0.0)
    fig.tight_layout(rect=(0, 0.04, 1, 0.92))
    lc.save(fig, f"{OID}_joint_display.svg")
    print(pd.read_csv(lc.OUT / f"{OID}_summary.csv").to_string())


if __name__ == "__main__":
    main()
