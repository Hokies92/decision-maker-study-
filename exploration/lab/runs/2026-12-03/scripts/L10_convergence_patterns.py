#!/usr/bin/env python3
"""L20261203-10 — Convergence coding across runs (NEW method, exploration/lab/method_candidates.csv LM02): which patterns
recur when the data is seen from a different vantage point or along a different line of demarcation?

Lane: holistic (cross-run pattern search). Method: triangulation protocol, convergence coding (Farmer, Robinson, Elliott &
Eyles 2006): each candidate pattern is set against each output that speaks to it, and each pairing is coded
AGREE / PARTIAL / SILENT / DISSONANT by a rule stated below and computed from the output's committed data file.
Outputs read: today's L20261203-01 … -09 data files, and the earlier inventory run (P6.S10, verdicts 'useful' by Scott,
06_visualization/inventory/runs/). No lab output has been accepted yet (exploration/lab/accepted/index.csv is empty).
Status rule (Scott, 2026-12-03): a pattern is EMERGING only when it recurs from a different vantage point or along a
different line of demarcation — here, at least two AGREE codes from two different outputs whose (operation, line of
demarcation) pairs differ (two vantages read off one output's data do not count as recurrence).
Otherwise it is a CANDIDATE. Pattern statements are INFERRED; the codes are mechanical; the thresholds are INFERRED and
stated in the 'rule' column. Nothing is differenced or ratioed across questions (R01); written and structured results are
compared by direction only, never by number (R08).
Writes: outputs/L20261203-10_convergence.csv, outputs/L20261203-10_convergence.svg, and exploration/lab/patterns.csv.
Usage: python3 -I exploration/lab/runs/2026-12-03/scripts/L10_convergence_patterns.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.stats import chi2  # noqa: E402

OID = "L20261203-10"
O = lc.OUT
S10 = lc.ROOT / "06_visualization/inventory/runs"


def f(name):
    return pd.read_csv(O / name)


def main():
    l1, l2, l3, l4 = f("L20261203-01_q7_ranks.csv"), f("L20261203-02_q12_mirror.csv"), f("L20261203-03_q11_6_demo.csv"), f("L20261203-04_q15_5_by_level.csv")
    l5, l6, l8, l9 = f("L20261203-05_q17_divergence.csv"), f("L20261203-06_q9_pooling.csv"), f("L20261203-08_kendall_w.csv"), f("L20261203-09_joint_display.csv")
    l7n, l7s = f("L20261203-07_nodes.csv"), f("L20261203-07_summary.csv")
    ds07 = pd.read_csv(S10 / "ds07_q8_own_vs_my_business.csv")
    in01 = pd.read_csv(S10 / "in01_q14_entropy.csv")
    is04 = pd.read_csv(S10 / "is04_q18_by_group.csv")
    q18 = lc.gate_profile()
    q18 = q18[(q18["item"] == "Q18") & (q18.cohort == lc.ALL)]
    ec03_own = float(q18[q18.o.isin([3.0, 4.0, 5.0])].share_f.sum())  # same measure the S10 EC03 run reports

    A1 = l1[l1.cohort == lc.ALL].set_index("item")
    u2 = l2[l2.usable & (l2.cohort != lc.ALL)]
    a2 = l2[l2.cohort == lc.ALL].iloc[0]
    pairs3 = l3[l3.row == "pair"]
    t4 = l4[l4.row == "test"].iloc[0]
    u5 = l5[l5.usable]
    chance5 = float(chi2.sf(5, 5))  # P(chi-square(k-1) > its mean), k = 6 options: share of random groups expected above the reference
    tau6 = l6.groupby("dimension").tau.first()
    w8 = l8[l8.question != "Q19"]
    j9 = l9.set_index("concept_id")
    worst_top = l7n[l7n.side == "worst"].sort_values(["weighted_degree", "code"], ascending=[False, True]).iloc[0].code
    best_top = l7n[l7n.side == "best"].sort_values(["weighted_degree", "code"], ascending=[False, True]).iloc[0].code
    s7 = l7s.set_index("side")
    dsg = ds07[ds07.cohort != lc.ALL]
    ina = in01[in01.cohort == lc.ALL].iloc[0]

    def code(cond_agree, cond_partial=False, cond_dissonant=False):
        return "AGREE" if cond_agree else "DISSONANT" if cond_dissonant else "PARTIAL" if cond_partial else "SILENT"

    E = []

    def ev(pid, src, operation, line, signal, rule, c):
        E.append({"pattern_id": pid, "output_id": src, "operation": operation, "line_of_demarcation": line, "signal": signal, "rule_INFERRED": rule, "code": c})

    # PT01 — the meeting is organised around the vendor, not the customer
    ev("PT01", "S10 DS07:Q8_1+Q8_3", "identity", "received: own products vs my business (Q8, Agree)",
       f"{float(ds07[ds07.cohort == lc.ALL].difference_pts.iloc[0]):+.0f} pts; higher in {int((dsg.difference_pts > 0).sum())}/{len(dsg)} groups",
       "AGREE if own-products share is higher in every usable group", code(bool((dsg.difference_pts > 0).all())))
    ev("PT01", "S10 IN01:Q14", "identity", "typical agenda (Q14, Vision)", f"pitch share {ina.pitch_share:.0%}",
       "AGREE if the two pitch answers hold at least half of all answers", code(ina.pitch_share >= 0.5))
    ev("PT01", "L20261203-01", "inversion", "salesperson action vs decision-maker state (Q7, Access)",
       f"'compelling conversation' rank {int(A1.loc['Q7_7', 'rank_in_group'])} of {len(A1)} ({A1.loc['Q7_7', 'share']:.0%})",
       "AGREE if the salesperson's own conversation is the last-ranked reason to take a meeting", code(int(A1.loc["Q7_7", "rank_in_group"]) == len(A1)))
    ev("PT01", "L20261203-03", "identity", "valued: the demo (Q11, Agree) — function and region",
       f"all {float(l3[l3.cohort == lc.ALL].share.iloc[0]):.0%}; highest group upper bound {float(l3[l3.row == 'group'].cri95_high.max()):.0%}",
       "AGREE if no group's 95% upper bound for 'the demo makes a meeting valuable' reaches 30%", code(float(l3[l3.row == "group"].cri95_high.max()) < 0.30))
    ev("PT01", "L20261203-07", "mirror", "best vs worst written accounts",
       f"centre of worst network: {worst_top}; of best: {best_top}",
       "AGREE if the most connected code in worst accounts is B-CUSTOMER-FIRST (puts my needs before their sale)", code(worst_top == "B-CUSTOMER-FIRST"))
    ev("PT01", "L20261203-09", "rotation", "structured vs written (concept 'the pitch')",
       f"P05 valued {j9.loc['P05', 'valued_share_all']:.0%}; written worst {int(j9.loc['P05', 'written_worst_answers'])} vs best {int(j9.loc['P05', 'written_best_answers'])} answers",
       "AGREE if the pitch concept is named more in worst than in best accounts (direction only, R08)",
       code(int(j9.loc["P05", "written_worst_answers"]) > int(j9.loc["P05", "written_best_answers"])))

    # PT02 — across level, function, size, industry and contact frequency the experience is shared (differences are sampling-sized)
    sig = int(is04.differs_at_5pct.astype(str).str.lower().eq("true").sum())
    ev("PT02", "S10 IS04:Q18", "rotation", "every non-overlapping dimension (Q18, Case)", f"{sig} of {len(is04)} dimensions differ after adjustment",
       "AGREE if none differs", code(sig == 0))
    share5 = float(u5.above_sampling_reference.mean())
    ev("PT02", "L20261203-05", "rotation", "every non-overlapping dimension (Q17, Vision)",
       f"{int(u5.above_sampling_reference.sum())}/{len(u5)} groups above the sampling reference; ≈{chance5:.0%} expected by chance",
       "AGREE if the share of groups above the reference is no more than chance", code(share5 <= chance5, share5 <= chance5 + 0.1))
    z6 = int((tau6 == 0).sum())
    ev("PT02", "L20261203-06", "identity", "every dimension with ≥ 3 usable groups (Q9, Agree)", f"tau = 0 in {z6} of {len(tau6)} dimensions; largest tau {tau6.idxmax()} {tau6.max():.3f}",
       "AGREE if tau = 0 in at least two thirds of dimensions; PARTIAL if in at least one third", code(z6 >= 2 * len(tau6) / 3, z6 >= len(tau6) / 3))
    ev("PT02", "L20261203-08", "translation", "every multi-item question, gates Target→Case", f"median W {w8.kendall_w.median():.2f} outside Q19; Q19 median {l8[l8.question == 'Q19'].kendall_w.median():.2f} (items within 9 pts)",
       "AGREE if median W outside the flat-item question Q19 is at least 0.7", code(w8.kendall_w.median() >= 0.7))
    ev("PT02", "L20261203-04", "translation", "role level (Q15, Vision)", f"C-level vs Manager p = {t4.p_two_sided:.2f}",
       "AGREE if the pre-specified level test is not significant at 5%", code(t4.p_two_sided >= 0.05))
    ev("PT02", "L20261203-03", "identity", "function and region (Q11, Agree)", "; ".join(f"P = {r.p_a_gt_b:.2f}" for r in pairs3.itertuples()),
       "AGREE if no pair reaches P(A > B) of 0.95", code(bool((pairs3.p_a_gt_b.astype(float) < 0.95).all())))
    ev("PT02", "L20261203-02", "mirror", "every non-overlapping dimension (Q12, Vision)", f"agree 'useless' {u2.agree_useless_Q12_1.min():.0%}–{u2.agree_useless_Q12_1.max():.0%} across groups",
       "SILENT: the mirror output measures within-group overlap, not between-group difference", "SILENT")

    # PT03 — vendor material is accepted and found wanting at the same time
    above = int((u2.frechet_min_both > 0).sum())
    ev("PT03", "L20261203-02", "mirror", "positive vs negative wording of one item set (Q12, Vision)",
       f"at least {a2.frechet_min_both:.0%} of all agree it is both useless and relevant; above the line in {above}/{len(u2)} groups",
       "AGREE if the both-faces bound is above zero for all respondents and in at least 90% of groups", code(a2.frechet_min_both > 0 and above >= 0.9 * len(u2)))
    ev("PT03", "S10 EC03:Q18", "identity", "materials and the business case (Q18, Case)", f"{ec03_own:.0%} needed significant customization or did most or all of it themselves",
       "AGREE if a majority could not build the case from vendor material alone", code(ec03_own > 0.5))
    ev("PT03", "L20261203-09", "rotation", "valued vs received vs written (concept 'equipped to make the case')",
       f"P07 valued {j9.loc['P07', 'valued_share_all']:.0%}; did most or all of the case themselves {float(j9.loc['P07', 'received_share_all']):.0%}; written best {int(j9.loc['P07', 'written_best_answers'])}, worst {int(j9.loc['P07', 'written_worst_answers'])}",
       "PARTIAL: the two survey shares sit side by side (no arithmetic, R01); the written side is nearly silent on the case", "PARTIAL")
    ev("PT03", "L20261203-08", "translation", "received material ranking (Q12) among all questions",
       f"Q12 median W {l8[l8.question == 'Q12'].kendall_w.median():.2f} vs all-question median {l8.kendall_w.median():.2f}",
       "PARTIAL if groups agree less on the order of material statements than on the median question", code(False, l8[l8.question == "Q12"].kendall_w.median() < l8.kendall_w.median()))

    # PT04 — the stall happens inside the customer's company
    ev("PT04", "L20261203-04", "translation", "role level (Q15, Vision)", f"'struggled to get others on board' {float(l4[l4.cohort == lc.ALL].share.iloc[0]):.0%} of all; not the top reason",
       "PARTIAL: present in every level, but another vendor (Q15_1) is the most-cited reason", "PARTIAL")
    ev("PT04", "S10 EC03:Q18", "identity", "materials and the business case (Q18, Case)", f"{ec03_own:.0%} carried significant case work themselves",
       "AGREE if a majority carry the case work inside their own company", code(ec03_own > 0.5))
    ev("PT04", "L20261203-09", "rotation", "written accounts (concept 'equipped to make the case')", f"best {int(j9.loc['P07', 'written_best_answers'])}, worst {int(j9.loc['P07', 'written_worst_answers'])} answers",
       "SILENT if fewer than 10 written answers name it on either side", code(False, cond_partial=max(int(j9.loc['P07', 'written_best_answers']), int(j9.loc['P07', 'written_worst_answers'])) >= 10))

    # PT05 — the initiative to meet sits with the decision-maker's own state
    top = A1.sort_values("share", ascending=False).iloc[0]
    ev("PT05", "L20261203-01", "inversion", "salesperson action vs decision-maker state (Q7, Access)", f"top reason {top.name} ({top.share:.0%}, {top.initiative_INFERRED})",
       "AGREE if the top-ranked reason is a decision-maker's-state reason", code(top.initiative_INFERRED == "decision-maker's state"))
    fn = l1[(l1["item"] == "Q7_1") & l1.usable]
    ev("PT05", "L20261203-01", "rotation", "function and level groups (Q7, Access)", f"'already looking' ranked first in {int((fn.rank_in_group == 1).sum())}/{len(fn)} groups",
       "AGREE if 'already looking' is first in every group shown; PARTIAL if in at least half", code(bool((fn.rank_in_group == 1).all()), (fn.rank_in_group == 1).mean() >= 0.5))

    # PT06 — praise is plural, blame is singular (written)
    ev("PT06", "L20261203-07", "mirror", "best vs worst written accounts",
       f"codes per answer best {float(s7.loc['best', 'mean_codes_per_answer']):.2f} vs worst {float(s7.loc['worst', 'mean_codes_per_answer']):.2f}; density {float(s7.loc['best', 'density']):.2f} vs {float(s7.loc['worst', 'density']):.2f}",
       "AGREE if best accounts carry more codes per answer and a denser network than worst accounts",
       code(float(s7.loc["best", "mean_codes_per_answer"]) > float(s7.loc["worst", "mean_codes_per_answer"]) and float(s7.loc["best", "density"]) > float(s7.loc["worst", "density"])))

    # PT07 — headquarters country is the line along which the experience splits
    ev("PT07", "L20261203-06", "identity", "headquarters country (Q9, Agree)", f"country tau {tau6.get('Headquarters country', 0):.3f}, the largest of {len(tau6)} dimensions",
       "AGREE if country has the largest between-group spread of all dimensions", code(tau6.idxmax() == "Headquarters country"))
    cty = is04[is04.dimension == "Headquarters country"].iloc[0]
    ev("PT07", "S10 IS04:Q18", "rotation", "headquarters country (Q18, Case)", f"country p = {cty.p:.3f} (smallest of {len(is04)}), adjusted {cty.p_bh:.3f}",
       "AGREE if country differs after adjustment; PARTIAL if it has the smallest unadjusted p but does not survive", code(cty.p_bh < 0.05, cty.p == is04.p.min()))
    c5 = u5[u5.dimension == "Headquarters country"]
    ev("PT07", "L20261203-05", "rotation", "headquarters country (Q17, Vision)", f"{int(c5.above_sampling_reference.sum())}/{len(c5)} country groups above the sampling reference",
       "AGREE if most country groups sit above the reference; DISSONANT if none does", code(c5.above_sampling_reference.mean() > 0.5, False, c5.above_sampling_reference.sum() == 0))

    D = pd.DataFrame(E)
    lc.write_csv(D, f"{OID}_convergence.csv")

    STATEMENTS = {
        "PT01": "What happens in the room is organised around the vendor — its products, its pitch, its agenda — not around the decision-maker's business",
        "PT02": "Across level, function, company size, industry and contact frequency the experience is shared: group differences are mostly the size sampling alone would give",
        "PT03": "Vendor material is accepted and found wanting at the same time: at least one in six agree it is both relevant and useless, and most must customise it heavily or build the case themselves",
        "PT04": "The decision stalls inside the decision-maker's own company — carrying the case and bringing others on board",
        "PT05": "The initiative to meet sits with the decision-maker's own state (already looking, timing), not with the salesperson's action",
        "PT06": "Praise is plural, blame is singular: good accounts name several behaviours together; bad accounts converge on one failure",
        "PT07": "Headquarters country, not level, function or company size, is the line along which the experience splits",
    }
    P = []
    for pid, st in STATEMENTS.items():
        x = D[D.pattern_id == pid]
        ag = x[x.code == "AGREE"]
        distinct = ag[["operation", "line_of_demarcation"]].drop_duplicates()
        status = "emerging" if (len(distinct) >= 2 and ag.output_id.nunique() >= 2) else "candidate"
        P.append({"pattern_id": pid, "statement_INFERRED": st, "status": status,
                  "output_ids_supporting": ";".join(ag.output_id), "output_ids_dissonant": ";".join(x[x.code == "DISSONANT"].output_id),
                  "lines_vantages_holding": " | ".join(f"{r.operation}: {r.line_of_demarcation}" for r in ag.itertuples()),
                  "agree": len(ag), "partial": int((x.code == "PARTIAL").sum()), "silent": int((x.code == "SILENT").sum()),
                  "dissonant": int((x.code == "DISSONANT").sum()), "first_seen": lc.RUN, "last_seen": lc.RUN})
    PT = pd.DataFrame(P)
    PT.to_csv(lc.ROOT / "exploration/lab/patterns.csv", index=False, lineterminator="\n")

    # ---- visual: pattern × evidence matrix with glyphs (not colour alone)
    glyph = {"AGREE": "●", "PARTIAL": "◐", "SILENT": "○", "DISSONANT": "✕"}
    srcs = list(dict.fromkeys(D.output_id))
    lc.setup_plot()
    fig, ax = plt.subplots(figsize=(12.5, 5.6))
    for i, pid in enumerate(STATEMENTS):
        for j, s in enumerate(srcs):
            x = D[(D.pattern_id == pid) & (D.output_id == s)]
            if len(x):
                cds = list(x.code)
                txt = "".join(glyph[c] for c in cds)
                colr = lc.C1 if "AGREE" in cds else lc.C2 if "DISSONANT" in cds else lc.MUTED
                ax.text(j, i, txt, ha="center", va="center", fontsize=13, color=colr)
    ax.set_xticks(range(len(srcs)), [s.replace("L20261203-", "today ").replace("S10 ", "S10 ") for s in srcs], fontsize=7.5, rotation=35, ha="right")
    st = PT.set_index("pattern_id")
    ax.set_yticks(range(len(STATEMENTS)), [f"{p} [{st.loc[p, 'status'].upper()}] {STATEMENTS[p][:70]}…" for p in STATEMENTS], fontsize=7.5)
    ax.set_xlim(-0.6, len(srcs) - 0.4)
    ax.set_ylim(len(STATEMENTS) - 0.5, -0.5)
    ax.grid(color=lc.GRID, lw=0.5)
    ax.set_axisbelow(True)
    ax.set_title("Which patterns recur from another vantage point? Convergence coding across today's run and the S10 run", loc="left", fontsize=11)
    lc.footer(fig, f"{OID} · convergence coding (Farmer et al. 2006) — new method LM02 · ● agree  ◐ partial  ○ silent  ✕ dissonant · "
              "EMERGING = AGREE from at least two different outputs and (operation, line) pairs (Scott, 2026-12-03) · rules and statements INFERRED · data: each output's CSV and 06_visualization/inventory/runs/")
    lc.save(fig, f"{OID}_convergence.svg")
    print(OID); print(PT[["pattern_id", "status", "agree", "partial", "silent", "dissonant"]].to_string()); print(D[["pattern_id", "output_id", "code", "signal"]].to_string())


if __name__ == "__main__":
    main()
