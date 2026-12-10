#!/usr/bin/env python3
"""write_analyses.py — the authored catalogue of the 2026-12-09 run: one row per analysis (and per proposal_only item), with
Scott's five-part frame (scope, items compared, vantage point, scale, stakes for the customer), the operation and the line of
demarcation. Text here is authored, not computed: it holds no result numbers (those live in each output's data file and are
read by build_report.py). Question wording quoted VERBATIM from 01_instrument_reconstruction/question_map.csv.
Also appends today's new method candidate (LM11) to exploration/lab/method_candidates.csv if it is not there yet, and notes LM04's
unchanged re-use. Structure carried from the 2026-12-08 run (commit e46b10c).
Usage: python3 -I exploration/lab/runs/2026-12-09/scripts/write_analyses.py
"""
import csv
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
ROOT = Path(__file__).resolve().parents[5]
S = "exploration/lab/runs/2026-12-09/scripts/"
O = "exploration/lab/runs/2026-12-09/outputs/"
F = ["output_id", "lane", "method_id", "method", "citation", "combo_id", "rule_check", "status", "question", "gate", "scope", "items_compared",
     "vantage_point", "scale", "stakes_for_customer", "operation", "line_of_demarcation", "vendor_view_INFERRED", "limits", "script", "outputs"]
WRITTEN = ("Q22/Q23 'Thinking about all of your vendors/suppliers, which 3 companies have sales teams you find MOST / LEAST effective and please share your "
           "thoughts on why'; Q24/Q25 'Thinking about your BEST / WORST vendor/supplier relationships, who is your primary point of contact…and why?' (VERBATIM, abridged)")
Q4 = "Q4 'How often do you initiate a meeting after the following types of referrals?' (VERBATIM)"


def outs(oid, *names):
    return "; ".join(O + f"{oid}_{n}" for n in names)


ROWS = [
    ["L20261209-01", "analytical", "DS06", "Rank items within one question",
     "Agresti, A. (2013). Categorical Data Analysis (3rd ed.). Wiley",
     "DS06:Q11_1+Q11_2+Q11_3+Q11_4+Q11_5+Q11_6+Q11_7", "valid (valid.csv); items of one question share stem, scale and base (R11), compared within a group only beyond the worst-case SE; groups described side by side, not tested against each other; Q11_7 'Other' listed, not ranked", "run",
     "What makes a meeting valuable to the decision-maker — and where does the vendor's own measure of a good meeting, the compelling presentation or demo, rank in every kind of decision-maker?",
     "Agree", "All 319 and 39 groups (n >= 25) of 11 non-overlapping dimensions",
     "Q11 'What would you consider a valuable meeting with a vendor sales person?' (VERBATIM, several answers): Q11_6 'The presentation or demo was compelling.' vs Q11_1 'The meeting helps me think about how to solve a business problem.', Q11_3 'The sales person clearly shows they understand my business issues and can clearly articulate to me how to solve them.', Q11_5 'It's clear that the sales person understands my role and my problems.'",
     "The decision-maker judging whether an hour with a salesperson was worth it", "Share choosing each item; rank within the group; problem items above the demo beyond the worst-case SE",
     "Whether what a vendor rehearses for the meeting is what the decision-maker counts as value",
     "inversion; rotation", "vendor's measure (the demo) vs decision-maker's problem, in every non-overlapping dimension",
     "A great demo makes a great meeting (lexicon L12: pitch; demo; presentation)",
     "Valued side only (what would make a meeting valuable), not what meetings deliver; several answers: shares do not add to 100%; groups share people across dimensions",
     S + "L01_ds06_q11_valuable_meeting.py", outs("L20261209-01", "q11_by_group.csv", "q11_ranks.svg", "summary.csv")],
    ["L20261209-02", "analytical", "DS07", "Difference between two items of the same question",
     "Agresti, A. (2013). Categorical Data Analysis (3rd ed.). Wiley",
     "DS07:Q4_3__topbox+Q4_4__topbox; DS07:Q4_3__top2+Q4_4__top2; DS07:Q4_1__topbox+Q4_2__topbox; DS07:Q4_1__top2+Q4_2__top2", "valid (valid.csv); both items of one question share stem, scale and base (R11); difference computed within one group only and called separated only beyond the worst-case SE; groups described side by side, not tested", "run",
     "Which referral makes a decision-maker start a meeting themselves — one from above or one from below, one from inside the company or one from outside — and does that hold from the top of the org chart to the bottom?",
     "Access", "All 319 and 39 groups (n >= 25) of 11 non-overlapping dimensions",
     Q4 + ": Q4_4 'Referral from a superior' vs Q4_3 'Referral from a subordinate'; Q4_1 'Referral from a colleague in the company' vs Q4_2 'Referral from a colleague outside of the company'",
     "The decision-maker deciding whose word is enough to open their calendar", "Share 'Frequently' and share 'Occasionally or frequently'; difference in points beyond the worst-case SE",
     "Whether the referral a vendor works for is the kind that moves the person it wants to meet",
     "mirror; rotation", "up vs down the org chart; inside vs outside the company — at every level and in every group",
     "A referral is a referral; get a warm intro (lexicon L07: warm intro; referral)",
     "Self-reported frequency in general, not of one referral; 'superior' and 'subordinate' change meaning with the decision-maker's level (C-level has few superiors); groups share people",
     S + "L02_ds07_q4_referral_mirror.py", outs("L20261209-02", "q4_mirror.csv", "q4_mirror.svg", "summary.csv")],
    ["L20261209-03", "analytical", "IS03", "Two-proportion test between groups",
     "Newcombe, R. G. (1998). Interval estimation for the difference between independent proportions. Statistics in Medicine 17, 873–890; Benjamini, Y., & Hochberg, Y. (1995). Controlling the false discovery rate. JRSS B 57(1), 289–300",
     "IS03:Q4_1; IS03:Q4_2; IS03:Q4_3; IS03:Q4_4", "valid_with_condition (valid.csv): non-overlapping groups only (R06), both n >= 25 (R05); every expected count >= 5 (R15); 16 tests corrected together; chosen after L20261209-02 — exploratory, not confirmatory", "run",
     "Turned between groups, does the referral that moves a decision-maker change with their level (C-level vs vice president, director, manager) or with their function (IT vs business)?",
     "Access", "Level — combined (4 groups) and function (2 groups); all n >= 25",
     Q4 + ": share 'Frequently' for each of the four referral sources",
     "The decision-maker at a given level of the org chart", "Share 'Frequently' (Wilson 95%); difference with Newcombe 95% interval; Benjamini–Hochberg-adjusted p",
     "Whether a vendor should expect a different referral to work for a C-level decision-maker than for a manager",
     "translation; rotation", "role level (C-level → manager); function (IT vs business)",
     "Top-down: get referred from the top and the rest follows (lexicon L07)",
     "Exploratory follow-up chosen after seeing L20261209-02; counts reconstructed from group shares; four levels and two functions only; a null result is not proof of no difference",
     S + "L03_is03_q4_referrals_by_level.py", outs("L20261209-03", "tests.csv", "shares.csv", "q4_by_level.svg", "summary.csv")],
    ["L20261209-04", "analytical", "QL03", "Keyness of best vs worst accounts",
     "Dunning, T. (1993). Accurate methods for the statistics of surprise and coincidence. Computational Linguistics 19(1), 61–74; Hardie, A. (2014). Log ratio: an informal introduction. CASS; Rayson, P., Berridge, D., & Francis, B. (2004). Extending the Cochran rule for the comparison of word frequencies between corpora. JADT",
     "QL03:Q22; QL03:Q23; QL03:Q24; QL03:Q25", "valid (valid.csv); written answers only (R08); vendor names and the questions' own words removed; no role level or stakeholder type on any respondent", "run",
     "Which words mark the best and the worst at the level of the vendor's sales team, which at the level of the one person who carries the relationship — and which hold at both?",
     "Relationship (cross-gate)", "Non-empty, codable answers to Q22, Q23, Q24, Q25 (word tokens)", WRITTEN,
     "The decision-maker judging the vendor's organisation and, separately, its representative", "Dunning G2 (key >= 15.13, indicative >= 6.63) and log ratio per word, best vs worst, at each level",
     "Whether a vendor that manages its sales team and its account managers by one scorecard is measuring what decision-makers use to tell good from bad at each level",
     "mirror; rotation", "best ↔ worst at two levels of the vendor: the sales team vs the person",
     "One reputation, one scorecard (lexicon L26: win/loss analysis; L25: account manager)",
     "Small corpora (530–800 word tokens per question): only one word reaches the key tier, so classes are drawn on key-or-indicative words — a change made after the first count, stated in the report (exploratory); Q22/Q23 name companies, Q24/Q25 a contact role, which steers the words",
     S + "L04_ql03_keyness_team_vs_person.py", outs("L20261209-04", "keyness.csv", "classes.csv", "keyness.svg", "summary.csv")],
    ["L20261209-05", "analytical", "BY03", "Partial pooling across groups",
     "Gelman, A., Carlin, J. B., Stern, H. S., Dunson, D. B., Vehtari, A., & Rubin, D. B. (2013). Bayesian Data Analysis (3rd ed.). CRC Press, ch. 5; DerSimonian, R., & Laird, N. (1986). Meta-analysis in clinical trials. Controlled Clinical Trials 7, 177–188",
     "BY03:Q2", "valid_with_condition (valid.csv): describes groups, not individuals (R07); groups below n = 25 not used (R05)", "run",
     "Does being a strategic provider earn more of the customer's spending — and once sampling noise is removed, for which kinds of decision-maker does it earn more?",
     "Baseline", "9 non-overlapping dimensions with >= 3 groups of n >= 25",
     "Q2 'Does your firm generally spend more money with strategic providers than with other vendors?' (VERBATIM): 'Yes, significantly more' and 'Yes' at all (significantly, moderately or somewhat more)",
     "The decision-maker's firm deciding where its spending goes", "Raw and partially pooled share per group; between-group spread τ (DerSimonian–Laird)",
     "Whether 'become strategic and the wallet follows' is a promise for every customer or for some",
     "identity; rotation", "the vendor's promise taken at its word, along every non-overlapping dimension",
     "Become strategic and you win share of wallet (lexicon L04: share of wallet; account expansion)",
     "Stated tendency of the firm, not measured spending; τ on the share scale with few groups per dimension is rough; groups share people across dimensions",
     S + "L05_by03_q2_strategic_wallet.py", outs("L20261209-05", "q2_pooling.csv", "q2_pooling.svg", "summary.csv")],
    ["L20261209-06", "holistic", "LM11 (new)", "Ordinal consensus (Tastle–Wierman) with a segmentation null",
     "Tastle, W. J., & Wierman, M. J. (2007). Consensus and dissention: A measure of ordinal dispersion. International Journal of Approximate Reasoning 45(3), 531–545; Efron, B., & Tibshirani, R. J. (1993). An Introduction to the Bootstrap. Chapman & Hall",
     "LM11 on every ordinal one-answer and grid item asked of all 319 (method candidate; the items' DS01/IN01 combinations are in valid.csv)", "method candidate (not in the engine), prerequisites checked: ordered scale, non-substantive options dropped; consensus compared within one item only, never differenced across items (R01); groups one non-overlapping dimension at a time (R06), n >= 25 (R05); group-level (R07)", "run",
     "Along the gates, on which answers do decision-makers agree with one another — and does splitting them into the usual groups make each group more of one mind?",
     "Baseline → Case", "47 ordinal items × all 319; 517 item × dimension pairs (groups n >= 25)",
     "Every ordinal item asked of all 319: Q2, Q3_1–6, Q4_1–4, Q8_1–7, Q9, Q10, Q12_1–9, Q13_1–9, Q14, Q16, Q17, Q18, Q19_1–3, Q19_5–6",
     "The vendor planning for 'the customer' as one persona", "Consensus 0–1 with a 95% bootstrap interval; segmentation gain against a null band",
     "Whether one message, one persona or one segment can speak to decision-makers who do not agree with one another",
     "translation; rotation", "gates Baseline → Case; the whole vs its usual segments (every non-overlapping dimension)",
     "Know your persona; segment and target (lexicon L01: ideal customer profile; persona)",
     "Consensus treats category ranks as equally spaced; it reads agreement in answers, not agreement in reasons; the null redraws groups independently although the dimensions share people (approximate)",
     S + "L06_lm11_ordinal_consensus.py", outs("L20261209-06", "consensus_by_item.csv", "segmentation_gain.csv", "consensus.svg", "summary.csv")],
    ["L20261209-07", "holistic", "CM01", "Correspondence analysis",
     "Greenacre, M. (2007). Correspondence Analysis in Practice (2nd ed.). Chapman & Hall/CRC",
     "CM01:Q17; CM01:Q18", "valid_with_condition (valid.csv): describes groups, not individuals (R07); groups below n = 25 not used (R05); one question per map, never one table across questions (R01)", "run",
     "Seen as a map, along which axis do the published groups separate when they describe building the business case — and is there more spread than sampling alone would draw?",
     "Case", "39 usable groups (n >= 25) of 11 non-overlapping dimensions × substantive options",
     "Q17 'Which of the following best describes the process of developing a business case to justify investment for you/your organization?'; Q18 'Considering the materials that vendors typically provide you with, which of the following best describe how well those materials helps you develop convincing reasons to invest?' (VERBATIM)",
     "The decision-maker building the case to invest", "Symmetric CA map; inertia per axis; total inertia against a null band (groups redrawn from all 319)",
     "Whether the business-case experience is shaped by who the decision-maker is, or is shared",
     "rotation", "every non-overlapping dimension at once (correspondence / topology) at Case",
     "Tailor the ROI story to the persona (lexicon L20: business case; ROI calculator; value engineering)",
     "Groups of different dimensions share respondents (the null band is approximate); counts reconstructed from shares; Don't know and Other dropped",
     S + "L07_cm01_case_maps.py", outs("L20261209-07", "rows.csv", "columns.csv", "inertia.csv", "case_maps.svg", "summary.csv")],
    ["L20261209-08", "holistic", "NS02", "Community detection on threads",
     "Newman, M. E. J. (2018). Networks (2nd ed.). Oxford University Press; Blondel, V. D., Guillaume, J.-L., Lambiotte, R., & Lefebvre, E. (2008). Fast unfolding of communities in large networks. J. Stat. Mech. P10008; Danon, L., Díaz-Guilera, A., Duch, J., & Arenas, A. (2005). Comparing community structure identification. J. Stat. Mech. P09008",
     "NS02:THREAD-GRAPH", "valid (valid.csv); links defined by the instrument; no survey numbers", "run",
     "Which questions belong together by the instrument's own links, how far is that from the gate sequence, how stable is it — and which of those clusters has the lab looked at least?",
     "All gates", "37 threads (25 questions + 12 screener threads) of the questions-only thread graph; every lab catalogue 2026-12-03 to today",
     "04_analytics_library/outputs/T06/thread_network_questions.graphml (instrument links); each run's analyses.csv (lab coverage)",
     "The instrument's designer, and the lab looking at its own attention", "Communities and stable cores; modularity; NMI with the gates; focused lab outputs per core",
     "Whether reading the decision-maker's path gate by gate splits apart what the instrument asks together",
     "translation; inversion", "gate sequence vs the instrument's own clusters; the lab's attention vs the design",
     "The funnel is a sequence of stages, worked one at a time (lexicon L23: stalled; no decision; closed-lost)",
     "Links are those the instrument defines (routing, shared concepts), not statistical association; coverage counting is a stated rule (INFERRED); greedy communities are Phase 4 T06 recomputed",
     S + "L08_ns02_thread_communities.py", outs("L20261209-08", "threads.csv", "cores.csv", "communities.svg", "summary.csv")],
    ["L20261209-09", "holistic", "QL04", "Joint display of survey and written results",
     "Fetters, M. D., Curry, L. A., & Creswell, J. W. (2013). Achieving integration in mixed methods designs. Health Services Research 48(6pt2), 2134–2156; Farmer, T., Robinson, K., Elliott, S. J., & Eyles, J. (2006). Developing and implementing a triangulation protocol for qualitative health research. Qualitative Health Research 16(3), 377–394",
     "QL04:CODE:behaviour+Q19_1__top2; +Q19_2__top2; +Q19_3__top2; +Q19_5__top2; +Q19_6__top2", "valid_with_condition (valid.csv): R12 interpretation only — states no quantity of its own; joined by concept only, never by respondent (R04); two panels, never one axis (R08, R01)", "run",
     "Does the plan-stage help decision-makers call important (Q19) appear in the relationships they remember — and on which side, best or worst?",
     "Case", "All 319 (survey); decision-makers with a codable written answer (best, worst; Q21 as colour)",
     "Q19 'How important are the following attributes for shaping a vision into a clear program plan?' items 1, 2, 3, 5, 6 ↔ Phase 5 behaviour codes linked by concept (INFERRED)",
     "The decision-maker turning a vision into a plan, and later remembering the relationship", "Survey: very vs somewhat important beyond the worst-case SE; written: satisfier / dissatisfier / both / rare; convergence agree / expand / disagree / silent",
     "Whether the plan-stage deliverables a vendor offers are what decision-makers remember a relationship by",
     "mirror", "structured vs written, concept by concept, at the Case gate",
     "Hand over a framework, a process map, a skills plan and a schematic (lexicon L15: vision selling; L19: implementation handoff)",
     "Concept links are a judgement (INFERRED) and loose for Q19_1, Q19_3 and Q19_5; Q19_2 has no code; one coder; written frames pool two questions each",
     S + "L09_ql04_joint_display_q19.py", outs("L20261209-09", "joint_display.csv", "joint_display.svg", "summary.csv")],
    ["L20261209-10", "holistic", "LM04", "Conceptually ordered meta-matrix across outputs (pattern update)",
     "Miles, M. B., Huberman, A. M., & Saldaña, J. (2014). Qualitative Data Analysis: A Methods Sourcebook (3rd ed.). SAGE, ch. 7–8",
     "LM04 over all committed lab outputs (method candidate)", "method candidate, unchanged since 2026-12-04; states no quantity of its own (R12); status rule fixed in advance; same-answer cells count as robustness only; written beside structured is colour and never counts", "run",
     "Which readings now recur from another vantage point, on other questions — and which met a contrast today?",
     "All gates", "Every pattern × every lab output so far (seven runs) and the earlier step outputs",
     "Every evidence cell, earlier and new (outputs/L20261209-10_meta_matrix.csv)",
     "The lab looking at its own readings", "Roles per cell; status emerging / candidate / withdrawn",
     "Whether a reading that looks true from one side holds from another",
     "cross-run pattern search", "all operations and lines used so far",
     "One study, one conclusion",
     "Role assignment is a judgement written next to each cell (INFERRED)",
     S + "L10_lm04_pattern_update.py", outs("L20261209-10", "meta_matrix.csv", "meta_matrix.svg", "summary.csv")],
    # ---------------------------------------------------------------- proposal only
    ["P20261209-01", "proposal_only", "CM04", "Correlation of two measures across groups",
     "Robinson, W. S. (1950). Ecological correlations and the behavior of individuals. American Sociological Review 15(3), 351–357",
     "CM04 on Q4_4__topbox × Q7_4", "not expressible: valid.csv holds CM04 combinations for Q4 against Q8, Q12, Q13, Q18 and Q19, none against Q7 (the engine's CM04 formats exclude several-answer Q7 as the second field)", "proposal_only",
     "Do the groups that more often act on a superior's referral (Q4_4) also more often say a meeting came through a referral from a trusted colleague (Q7_4)?",
     "Access", "", "", "", "", "", "translation", "two ways of asking about referrals, across groups (ecological)", "",
     "Would read Q4 (initiating) beside Q7 (accepting) across groups — the referral seen from two questions", "", ""],
    ["P20261209-02", "proposal_only", "IS05", "McNemar test of two items (carried from P20261208-01)",
     "McNemar, Q. (1947). Note on the sampling error of the difference between correlated proportions or percentages. Psychometrika 12, 153–157",
     "IS05 on Q24 × Q25 contact role, paired by respondent", "not expressible: valid.csv holds IS05 combinations for structured fields only, all rejected (R04); written fields are respondent-level but the engine has no IS05 text combination", "proposal_only",
     "Do the same decision-makers name a different kind of contact for their best and their worst relationship?",
     "Relationship (cross-gate)", "", "", "", "", "", "mirror", "best ↔ worst (written, paired by respondent)", "",
     "Gap: an engine entry for paired tests on written codes (fix/ branch to scripts/p6_build_inventory.py); L20261209-04 reads the same two questions by words instead", "", ""],
    ["P20261209-03", "proposal_only", "MK01", "Importance–performance analysis (carried from P20261208-03)",
     "Martilla, J. A., & James, J. C. (1977). Importance-performance analysis. Journal of Marketing 41(1), 77–79",
     "MK01:Q19 (valued) × Q18 (received)", "not expressible: valid.csv holds no MK01 combination (R01, R11); the 2026-12-03 review standard on valued vs received", "proposal_only",
     "Would a quadrant of plan-stage help called important (Q19) against how well vendor material serves the case (Q18) show where vendors over- and under-deliver at Case?",
     "Case", "", "", "", "", "", "mirror", "valued vs received", "",
     "Today L20261209-09 sets Q19 (valued) beside written accounts by concept instead — the route the rules allow", "", ""],
    ["P20261209-04", "proposal_only", "EC05", "Monetary cost of lost or stalled decisions (carried from P20261208-04)",
     "Dixon, M., & McKenna, T. (2022). The JOLT Effect. Portfolio",
     "EC05:Q15_1 … Q15_8; EC05:Q18__self_built", "needs_data (valid.csv): R09 — money figures need money data", "proposal_only",
     "What does a stalled decision cost the decision-maker and the vendor?",
     "Vision → Case", "", "", "", "", "", "translation", "Vision → Case", "",
     "Would need deal value or cost-of-delay data that this study never collected", "", ""],
]

LM11 = {"method_id": "LM11", "discipline": "Statistics (ordinal dispersion)", "method": "Ordinal consensus (Tastle–Wierman) with a segmentation null",
        "question": "How close are respondents to one shared answer on an ordered scale — and does splitting them into groups make each group more of one mind than sampling alone would?",
        "arity": "one; cohort", "formats": "one; grid (ordinal, substantive options)", "min_level": "ordinal", "needs_partition": "yes (the field's answer shares)",
        "operation": "describe; rotate", "needs_respondent_level": "no",
        "output": "Consensus 0–1 per item (all respondents) with a multinomial bootstrap interval; per item × dimension: n-weighted within-group consensus minus whole-sample consensus, read against a null band from groups redrawn from the whole-sample distribution at their own n",
        "caveat": "Treats category ranks as equally spaced; measures agreement in answers, not in reasons; the null treats groups as independent draws although dimensions share people (approximate); never difference consensus across items (R01)",
        "citation": "Tastle, W. J., & Wierman, M. J. (2007). Consensus and dissention: A measure of ordinal dispersion. International Journal of Approximate Reasoning 45(3), 531–545; Efron, B., & Tibshirani, R. J. (1993). An Introduction to the Bootstrap. Chapman & Hall",
        "prerequisites_testable": "(1) the field is ordinal in 06_visualization/inventory/data_register.csv with answer format one or grid and base = all respondents; (2) non-substantive options (01_instrument_reconstruction/response_scales.csv, beyond n_substantive) dropped and shares renormalised; (3) consensus compared within one item only (R01); (4) groups one non-overlapping dimension at a time (R06), n >= 25 (R05); (5) bootstrap seeds fixed; (6) no respondent-level data",
        "origin": "new (analysis lab)", "proposed_on": "2026-12-09", "first_used_by": "L20261209-06", "status": "candidate — not in method_register.csv; for Scott"}

if __name__ == "__main__":
    with open(RUN / "analyses.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(F)
        for r in ROWS:
            assert len(r) == len(F), (r[0], len(r))
        w.writerows(ROWS)
    mc = ROOT / "exploration/lab/method_candidates.csv"
    with open(mc, newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
        cols = list(rows[0].keys())
    if not any(r["method_id"] == LM11["method_id"] for r in rows):
        rows.append({k: LM11.get(k, "") for k in cols})
    for r in rows:
        if r["method_id"] == "LM04":
            base = r["status"].split("; used again unchanged by L20261209-10")[0]
            r["status"] = base + "; used again unchanged by L20261209-10 (2026-12-09)"
    with open(mc, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
