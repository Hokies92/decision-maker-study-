#!/usr/bin/env python3
"""L20261209-09 — QL04 joint display at the Case gate: the help decision-makers call important for turning a vision into a plan
(Q19), set beside what they praise in their best relationships and blame in their worst (written), concept by concept.

Question: PT21 (candidate) reads from Q19 alone that decision-makers call every kind of plan-stage help important but few call any of it
very important, the most often very important being a way to keep proving value. Does the written side — the relationships decision-
makers remember — carry these kinds of help at all, and on which side? This is the structured vs written line PT21 has not crossed, and
the first joint display at the Case gate (the earlier displays read Agree and Vision: L20261203-09, L20261208-07).
Method: QL04 joint display of survey and written results (Fetters, Curry & Creswell 2013; register method; valid.csv
QL04:CODE:behaviour+Q19_k__top2, condition R12: interpretation only). Convergence coding after the triangulation protocol (Farmer et al.
2006): agree / expand / disagree / silent, by a rule fixed before reading the numbers.
Structured side (all 319; Q19 'How important are the following attributes for shaping a vision into a clear program plan?'):
    must        'Very important' above 'Somewhat important' beyond the worst-case SE
    secondary   'Somewhat important' above 'Very important' beyond the worst-case SE
    split       not separated
Written side (decision-makers with a codable answer; Phase 5 behaviour codes, one coder, INFERRED), classed as in L20261208-07 (Johnston
1995; Kano et al. 1984): satisfier, dissatisfier, both sides, rare (rare = under 3% on the leading side or under 5% on both).
Convergence (fixed in advance): any ↔ rare = silent; must ↔ dissatisfier or both sides = agree; must ↔ satisfier = expand;
secondary ↔ satisfier = expand; secondary ↔ dissatisfier or both sides = disagree; split ↔ not rare = expand; no linked code = no counterpart.
Concept links (INFERRED, fixed before counting; rationale in the data file). Q19_2 (a process map of what your people must accomplish) has
no behaviour code that carries it and is shown with no written counterpart rather than forced onto a code.
Rules: joined by concept only, never by respondent; survey shares and written counts are never put on one axis or differenced (R08); no
arithmetic across sources (R01); no role level or stakeholder type on any respondent.
Writes outputs/L20261209-09_joint_display.csv, outputs/L20261209-09_joint_display.svg, outputs/L20261209-09_summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-09/scripts/L09_ql04_joint_display_q19.py
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261209-09"
LINKS = {
    "Q19_1": ("A model of how the pieces fit", ["B-INSIGHT"], "a conceptual model or framework = the big picture, strategic perspective"),
    "Q19_2": ("A process map of what our people must do", [], "no behaviour code carries a plan of the customer's own work; left without a written counterpart"),
    "Q19_3": ("Recommendations on the skills needed", ["B-ACCESS-TO-RESOURCES"], "skills to execute = the vendor mobilising specialists and people"),
    "Q19_5": ("A technical schematic", ["B-PRODUCT-EXPERTISE"], "a technical schematic = knowledge of the vendor's own technology"),
    "Q19_6": ("A way to keep proving value (reporting, measurement)", ["B-QUANTIFIES-VALUE", "B-FOLLOW-THROUGH"],
              "continuously adds value with reporting and measurement = quantifies value; delivers what was sold"),
}
JUDGE = {("must", "dissatisfier"): "agree", ("must", "both sides"): "agree", ("must", "satisfier"): "expand", ("secondary", "satisfier"): "expand",
         ("secondary", "dissatisfier"): "disagree", ("secondary", "both sides"): "disagree"}


def written_class(nb, Nb, nw, Nw):
    pb, pw = nb / Nb, nw / Nw
    se = math.sqrt(pb * (1 - pb)) / math.sqrt(Nb) + math.sqrt(pw * (1 - pw)) / math.sqrt(Nw)
    sep = abs(pb - pw) > 1.96 * se
    if sep and pw > pb and pw >= 0.03:
        return "dissatisfier", pb, pw, se
    if sep and pb > pw and pb >= 0.03:
        return "satisfier", pb, pw, se
    if not sep and pb >= 0.05 and pw >= 0.05:
        return "both sides", pb, pw, se
    return "rare", pb, pw, se


def main():
    gp, coh, qm = lc.gate_profile(), lc.cohorts(), lc.question_map()
    N = int(coh.loc[lc.ALL, "n_i"])
    codes, base, _ = lc.written_frames()
    beh = codes[codes.layer == "behaviour"]
    rows = []
    for it, (concept, cl, why) in LINKS.items():
        q = gp[(gp["item"] == it) & (gp.cohort == lc.ALL)].dropna(subset=["o"]).set_index("o").share_f
        vi, si = float(q.get(1.0, 0)), float(q.get(2.0, 0))
        un = float(q.get(3.0, 0)) + float(q.get(4.0, 0))
        d, se_s, rob = lc.bound_check(vi, si, N)
        s_cls = ("must" if vi > si else "secondary") if rob else "split"
        if cl:
            hit = beh[beh.code.isin(cl)]
            nb, nw, nd = (hit[hit.f == f].respid.nunique() for f in ["best", "worst", "differentiator"])
            w_cls, pb, pw, se_w = written_class(nb, int(base["best"]), nw, int(base["worst"]))
            judge = "silent" if w_cls == "rare" else ("expand" if s_cls == "split" else JUDGE.get((s_cls, w_cls), "expand"))
        else:
            nb = nw = nd = 0
            w_cls, pb, pw, se_w, judge = "no linked code", 0.0, 0.0, 0.0, "no counterpart"
        rows.append({"item": it, "combo_id": f"QL04:CODE:behaviour+{it}__top2", "item_text_VERBATIM": lc.item_text(it, qm), "concept_INFERRED": concept,
                     "linked_codes_INFERRED": ";".join(cl), "link_rationale_INFERRED": why, "survey_n": N,
                     "survey_very_important": round(vi, 4), "survey_somewhat_important": round(si, 4), "survey_unimportant": round(un, 4),
                     "survey_worst_case_se": round(se_s, 4), "survey_class": s_cls,
                     "written_best_respondents": nb, "written_best_base": int(base["best"]), "written_best_share": round(pb, 4),
                     "written_worst_respondents": nw, "written_worst_base": int(base["worst"]), "written_worst_share": round(pw, 4),
                     "written_worst_case_se": round(se_w, 4), "written_class": w_cls,
                     "written_q21_respondents": nd, "written_q21_base": int(base["differentiator"]),
                     "written_q21_share_colour": round(nd / base["differentiator"], 4), "convergence_INFERRED": judge})
    J = pd.DataFrame(rows)
    lc.write_csv(J, f"{OID}_joint_display.csv")
    vc = J.convergence_INFERRED.value_counts()
    j6 = J.set_index("item").loc["Q19_6"]
    lc.write_summary(OID, [
        ["concepts", len(J), "Q19 items 1, 2, 3, 5, 6 (Q19_4 quality control and Q19_7 Other excluded, as in L20261208-01)"],
        ["survey_classes", "; ".join(f"{r.item} {r.survey_class}" for r in J.itertuples()), "all 319: very vs somewhat important beyond the worst-case SE"],
        ["written_classes", "; ".join(f"{r.item} {r.written_class}" for r in J.itertuples()), ""],
        ["convergence", "; ".join(f"{k} {v}" for k, v in vc.items()), "agree / expand / disagree / silent / no counterpart (rule fixed in advance)"],
        ["by_item", "; ".join(f"{r.item} {r.survey_class} ↔ {r.written_class} = {r.convergence_INFERRED}" for r in J.itertuples()), ""],
        ["q19_6_proving_value", f"survey very {j6.survey_very_important:.4f}, somewhat {j6.survey_somewhat_important:.4f}; written best {j6.written_best_share:.4f} "
                                f"({int(j6.written_best_respondents)}), worst {j6.written_worst_share:.4f} ({int(j6.written_worst_respondents)}), Q21 {j6.written_q21_share_colour:.4f}",
         "Q19_6 'A clear way to make sure the initiative continuously adds value' ↔ quantifies value; keeps promises"],
        ["written_bases", f"best {int(base['best'])}; worst {int(base['worst'])}; Q21 {int(base['differentiator'])}", "decision-makers with a codable answer in the frame"],
    ])

    # ---- visual: two panels sharing rows, never one axis
    lc.setup_plot()
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(14.5, 5.4), sharey=True, gridspec_kw={"width_ratios": [1.15, 1]})
    y = np.arange(len(J))
    a1.barh(y, J.survey_very_important * 100, color=lc.C1, label="Very important")
    a1.barh(y, J.survey_somewhat_important * 100, left=J.survey_very_important * 100, color="white", ec=lc.MUTED, hatch="..", label="Somewhat important")
    a1.barh(y, J.survey_unimportant * 100, left=(J.survey_very_important + J.survey_somewhat_important) * 100, color="#e6e6e6", label="Somewhat or not at all unimportant")
    for i, r in J.iterrows():
        a1.text(r.survey_very_important * 50, i, f"{r.survey_very_important * 100:.0f}%", ha="center", va="center", fontsize=8, color="white", fontweight="bold")
        a1.text((r.survey_very_important + r.survey_somewhat_important / 2) * 100, i, f"{r.survey_somewhat_important * 100:.0f}%", ha="center", va="center", fontsize=8,
                bbox=dict(fc="white", ec="none", pad=0.5))
    a1.set_yticks(y)
    a1.set_yticklabels([f"{r.item} {lc.short(r.concept_INFERRED, 44)}" for r in J.itertuples()], fontsize=8.4)
    a1.invert_yaxis()
    a1.set_xlim(0, 100)
    a1.set_xlabel("SURVEY · % of all 319 (Q19, valued)")
    a1.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=3, fontsize=7.8, frameon=False)
    for i, r in J.iterrows():
        if r.written_class != "no linked code":
            a2.plot([r.written_best_share * 100, r.written_worst_share * 100], [i, i], color=lc.GRID, lw=2, zorder=0)
            a2.plot(r.written_best_share * 100, i, "o", color=lc.C3, ms=7)
            a2.plot(r.written_worst_share * 100, i, "v", color="white", mec=lc.C2, mew=1.8, ms=7.5)
            a2.plot(r.written_q21_share_colour * 100, i, "|", color=lc.MUTED, ms=11, mew=1.6)
        else:
            a2.text(0.5, i, "no behaviour code carries it", va="center", fontsize=7.6, color=lc.MUTED, style="italic")
        a2.text(27, i, f"{r.survey_class} ↔ {r.written_class}\n= {r.convergence_INFERRED.upper()}", va="center", fontsize=7.6,
                fontweight="bold" if r.convergence_INFERRED in ("agree", "disagree") else "normal")
    a2.set_xlim(0, 42)
    a2.axvline(25.5, color=lc.INK, lw=0.5)
    a2.set_xticks([0, 5, 10, 15, 20, 25])
    a2.grid(axis="x", color=lc.GRID, lw=0.5)
    a2.set_xlabel("WRITTEN · % of decision-makers naming the linked behaviours (codable answers)")
    a2.plot([], [], "o", color=lc.C3, label=f"best (Q22 + Q24, n {int(base['best'])})")
    a2.plot([], [], "v", color="white", mec=lc.C2, mew=1.8, label=f"worst (Q23 + Q25, n {int(base['worst'])})")
    a2.plot([], [], "|", color=lc.MUTED, ms=10, mew=1.6, label=f"Q21 differentiator (colour, n {int(base['differentiator'])})")
    a2.legend(loc="lower left", bbox_to_anchor=(0, 1.0), ncol=2, fontsize=7.8, frameon=False)
    fig.suptitle(f"Joint display at the Case gate, concept by concept: survey (Q19) beside written accounts — {', '.join(f'{k} {v}' for k, v in vc.items())} "
                 "(rule fixed in advance)", x=0.01, ha="left", fontsize=10.4)
    lc.footer(fig, f"{OID} · QL04 joint display (Fetters, Curry & Creswell 2013); convergence coding (Farmer et al. 2006); satisfier / dissatisfier classes (Johnston 1995; "
              "Kano et al. 1984) · two panels, never one axis: survey shares and written counts are not compared numerically (R08, R01) · joined by concept only, never by "
              "respondent · concept links and judgements INFERRED · one coder (written codes)", y=0.0)
    fig.tight_layout(rect=(0, 0.05, 1, 0.9))
    lc.save(fig, f"{OID}_joint_display.svg")
    print(pd.read_csv(lc.OUT / f"{OID}_summary.csv")[["metric", "value"]].to_string())


if __name__ == "__main__":
    main()
