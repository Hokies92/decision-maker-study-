#!/usr/bin/env python3
"""write_analyses.py — the authored catalogue of the 2026-12-06 run: one row per analysis (and per proposal_only item), with
Scott's five-part frame (scope, items compared, vantage point, scale, stakes for the customer), the operation and the line of
demarcation. Text here is authored, not computed: it holds no result numbers (those live in each output's data file and are
read by build_report.py). Question wording quoted VERBATIM from 01_instrument_reconstruction/question_map.csv.
Also appends today's new method candidate (LM06) to exploration/lab/method_candidates.csv if it is not there yet.
Usage: python3 -I exploration/lab/runs/2026-12-06/scripts/write_analyses.py
"""
import csv
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
ROOT = Path(__file__).resolve().parents[5]
S = "exploration/lab/runs/2026-12-06/scripts/"
O = "exploration/lab/runs/2026-12-06/outputs/"
F = ["output_id", "lane", "method_id", "method", "citation", "combo_id", "rule_check", "status", "question", "gate", "scope", "items_compared",
     "vantage_point", "scale", "stakes_for_customer", "operation", "line_of_demarcation", "vendor_view_INFERRED", "limits", "script", "outputs"]


def outs(oid, *names):
    return "; ".join(O + f"{oid}_{n}" for n in names)


ROWS = [
    ["L20261206-01", "analytical", "DS01", "Distribution of answer shares",
     "Agresti, A. (2013). Categorical Data Analysis (3rd ed.). Wiley",
     "DS01:Q10; DS01:Q9; IS01:Q10", "valid (valid.csv); one Wilson interval for all respondents (IS01); level (combined) and function lines do not overlap within themselves (R06); every group n >= 42 (R05); Q9 beside Q10, never subtracted (R01); no test here — the 2026-12-04 corrected tests are read from the snapshot", "run",
     "After the first meeting, how often do decision-makers accept the next one — and does the level the lab found least seen (vice presidents, PT13) also give the fewest follow-on meetings?",
     "Agree", "All 319; level (combined): C-level 52, vice president 42, director 151, manager 74; function: IT 160, business 159",
     "Q10 'Only thinking about your initial meeting with a vendor sales person, in general how often do you accept follow-on meetings?'; beside it Q9 'How often would you say that your meetings with sales people are valuable and live up to your expectations of the meeting?' (VERBATIM)",
     "The decision-maker deciding whether there is a second meeting", "Share answering each option (Never, Rarely, Occasionally, Frequently)",
     "Whether the vendor's 'next step' is something the decision-maker grants routinely or rarely",
     "translation; rotation", "first meeting → follow-on (inside Agree); role level; function",
     "A good discovery call earns the next meeting (lexicon L10: discovery call; first call)",
     "Group-level shares; Q10 asks about the initial meeting 'in general', across vendors; level shares are described, not tested here (L20261204-08 found no level difference after correction); no respondent is given a level",
     S + "L01_ds01_q10_follow_on.py", outs("L20261206-01", "q10_distribution.csv", "q10_follow_on.svg", "summary.csv")],
    ["L20261206-02", "analytical", "BY01", "Posterior for a share (beta-binomial)",
     "Gelman, A., Carlin, J. B., Stern, H. S., Dunson, D. B., Vehtari, A., & Rubin, D. B. (2013). Bayesian Data Analysis (3rd ed.). CRC Press",
     "BY01:Q16", "valid (valid.csv); prior stated, Beta(1,1); groups below n = 25 left out (R05); groups shown side by side, not compared (comparison read from L20261204-08)", "run",
     "Q16 is the most central question the lab had never focused on. How often do decision-makers choose the vendor that worked with them to turn a vision into a clear path to value, and what range of the true share is credible in every group?",
     "Vision", "All 319 and 39 usable groups of 11 non-overlapping dimensions",
     "Q16 'How often do you choose a vendor who has worked with you to turn a vision into a clear path to value?' — 'Frequently' and 'Never' or 'Rarely' (VERBATIM)",
     "The decision-maker choosing a vendor", "Posterior share, 95% credible interval; P(share >= 50%) from the Dirichlet posterior",
     "Whether shaping the customer's vision is, in the customer's experience, how a vendor gets chosen",
     "identity; rotation", "the vendor's 'vision selling' taken at its word; every non-overlapping dimension",
     "The vendor who shapes the vision wins the deal (lexicon L15: solution; value proposition; vision selling)",
     "Q16 asks how often decision-makers choose such a vendor, not how often a vendor did this work; counts reconstructed as round(share × n); groups described, not compared",
     S + "L02_by01_q16_choose_vision_vendor.py", outs("L20261206-02", "q16_posteriors.csv", "q16_posteriors.svg", "summary.csv")],
    ["L20261206-03", "analytical", "EC01", "Information asymmetry",
     "Akerlof, G. A. (1970). The market for 'lemons': quality uncertainty and the market mechanism. Quarterly Journal of Economics 84(3), 488–500",
     "EC01:Q20_PurchaseLimit; DS01:Q20_PurchaseLimit", "valid_with_condition (valid.csv): R12 lens states no quantity of its own — numbers are DS01 shares; no interval (IS01:Q20_PurchaseLimit rejected, R02); Q20_2 amounts below n = 25 shown, not analysed (DS01:Q20_2 rejected, R05)", "run",
     "A vendor qualifies a deal by finding the economic buyer and their signing authority. How much purchase authority do decision-makers hold, and how much of it do they let a vendor know?",
     "Case", "All 319; level (combined) and function groups; 23 written-in limits",
     "Q20 'Do you have a purchase limit? If so, what is it?' — 'No purchase limit'; 'Yes, purchase  limit and Im willing to share'; 'Yes, purchase  limit and Im not willing to share'; 'Dont know/Not applicable' (VERBATIM, source spelling); Q20_2 amounts as written",
     "The decision-maker deciding what to disclose", "Share answering each option; within Q20, the share of those with a limit who will not share it",
     "Whether a vendor's qualification rests on information decision-makers choose to keep",
     "inversion", "what the vendor qualifies on vs what the decision-maker discloses; rotation by level and function",
     "We qualify on budget and authority early; the economic buyer will tell us (lexicon L22: economic buyer; signing authority)",
     "Nominal field: no interval allowed (R02); the 23 amounts carry no currency (MISSING) and no statistic (R05); level shares described, not tested here (L20261204-08: p < 0.05 before correction only)",
     S + "L03_ec01_q20_authority.py", outs("L20261206-03", "q20_authority.csv", "q20_amounts.csv", "q20_authority.svg", "summary.csv")],
    ["L20261206-04", "analytical", "EC04", "Signalling",
     "Spence, M. (1973). Job market signaling. Quarterly Journal of Economics 87(3), 355–374",
     "EC04:Q2; DS01:Q2; IS01:Q2; EC04:Q1_1 … EC04:Q1_10; DS02:Q1_1 … DS02:Q1_10", "valid_with_condition (valid.csv): R12 lens, no quantity of its own; Q1 and Q2 on separate panels, never combined (R01); the contact-frequency line is the one that differs after BH in L20261204-08", "run",
     "What does a vendor earn by being 'strategic', and which qualities could credibly signal that it deserves it — the ones only the customer can confirm, or the ones any vendor can claim?",
     "Baseline", "All 319; contact frequency groups (148, 115, 56)",
     "Q2 'Does your firm generally spend more money with strategic providers than with other vendors?'; Q1 'What qualities make a vendor a strategic, value-added provider?' options 1–10 (VERBATIM)",
     "The decision-maker allocating spend across vendors", "Share per option of Q2 (Wilson for the top two); share choosing each Q1 quality, marked by a signal class (INFERRED)",
     "Whether the qualities vendors advertise are the ones decision-makers reward with spend",
     "inversion", "share of wallet read from the decision-maker's side; what a vendor can say about itself vs what only the customer can confirm; rotation by contact frequency",
     "Share of wallet follows our scale, reach and brand (lexicon L04: share of wallet; account expansion)",
     "The signal classes are a judgement, not blind (Q1 shares published the day before); the link between Q1 and Q2 is conceptual only — no arithmetic across them; contact-frequency association describes groups and has no direction",
     S + "L04_ec04_q2_strategic_reward.py", outs("L20261206-04", "q2_reward.csv", "q1_signals.csv", "strategic_reward.svg", "summary.csv")],
    ["L20261206-05", "analytical", "QL02", "Critical incident technique",
     "Flanagan, J. C. (1954). The critical incident technique. Psychological Bulletin 51(4), 327–358",
     "QL02:CODE:gate; QL02:CODE:behaviour", "valid (valid.csv); written answers only, no survey share (R08); best vs worst separated only beyond the worst-case standard error (same people write both); no role level or stakeholder type on any respondent", "run",
     "When decision-makers recall their most and least effective sales teams and their best and worst relationships, at which gate do those incidents sit — and where do they place 'what differentiates' in the abstract?",
     "Target → Case; relationship", "Coded written answers: Q21 289; Q22 + Q24 227; Q23 + Q25 193",
     "Q21 'What most differentiates a vendor/supplier from their competition?'; Q22/Q23 'which 3 companies have sales teams you find MOST / LEAST effective…why'; Q24/Q25 'Thinking about your BEST / WORST vendor/supplier relationships, who is your primary point of contact…' (VERBATIM, abridged); Phase 5 gate and behaviour codes",
     "The decision-maker remembering what happened", "Share of coded answers whose primary gate is each gate (Wilson); behaviours per gate on the effective and ineffective side",
     "Whether the moments that make or break a relationship are where vendors put their effort",
     "translation; mirror", "gates of remembered incidents; best vs worst; abstract (Q21) vs remembered (Q22–Q25)",
     "Deals are won and lost at the business case: price, ROI, the proposal (lexicon L20, L23)",
     "Gate codes are INFERRED (Phase 5; agreement checked); one primary gate per answer; 'relationship' is a cross-gate code; Q22 and Q24 answers from one person count as two",
     S + "L05_ql02_incidents_by_gate.py", outs("L20261206-05", "gate_by_frame.csv", "behaviours_by_gate.csv", "incidents_by_gate.svg", "summary.csv")],
    ["L20261206-06", "analytical", "MK03", "SERVQUAL dimensions",
     "Parasuraman, A., Zeithaml, V. A., & Berry, L. L. (1988). SERVQUAL: a multiple-item scale for measuring consumer perceptions of service quality. Journal of Retailing 64(1), 12–40",
     "MK03:CODE:servqual", "valid (valid.csv); lens, not the SERVQUAL scale; written answers only (R08); separations only beyond the worst-case standard error", "run",
     "Which of the five service dimensions do decision-makers write about — in the abstract (Q21) and in remembered best and worst relationships (Q22–Q25)?",
     "Cross-gate", "Coded written answers: Q21 289; best 227; worst 193",
     "Phase 5 SERVQUAL codes on Q21–Q25: tangibles, reliability, responsiveness, assurance, empathy, none",
     "The decision-maker describing what a vendor is like to deal with", "Share of coded answers carrying each dimension (Wilson); an answer may carry two",
     "Whether the vendor's tangible offer is what decision-makers notice at all",
     "inversion; mirror", "vendor tangibles vs the service dimensions decision-makers write about; best vs worst; abstract vs remembered",
     "We differentiate on what we can show: product, demo, collateral",
     "Codes INFERRED in source; SERVQUAL 'tangibles' here includes the product as written about; shares within the written corpus only",
     S + "L06_mk03_servqual_by_frame.py", outs("L20261206-06", "servqual_by_frame.csv", "servqual_profile.svg", "summary.csv")],
    ["L20261206-07", "holistic", "LM06 (new)", "Cochran–Armitage test for trend along ordered lines",
     "Cochran, W. G. (1954). Some methods for strengthening the common χ² tests. Biometrics 10(4), 417–451; Armitage, P. (1955). Tests for linear trends in proportions and frequencies. Biometrics 11(3), 375–386",
     "LM06 over every binary measure whose parent passes IS03 (valid.csv) × 5 ordered dimensions", "new candidate (method_candidates.csv); same rule checks as IS03: one exclusive dimension at a time (R06), groups n >= 25 only (R05), every expected count >= 5 or not reported (R15), BH across tests; groups, not people (R07)", "run",
     "Along each ordered line — seniority, company size, revenue, contact with salespeople, B2C → B2B — which answers rise or fall steadily, and which break from a straight line?",
     "Baseline → Case", "99 binary measures × 5 ordered lines = 495 cells; 378 reported",
     "Every binary measure with base 319 in the data register (several-answer options; 'Frequently' on frequency items; top two on agreement and importance; 'important and a differentiator'; built the case themselves) plus four named cuts (Q2, Q5, Q6, Q14)",
     "The vendor's segmentation ladder", "Trend z and departure chi-square per cell; BH-adjusted p",
     "Whether 'more senior' or 'bigger' predicts what a decision-maker experiences",
     "translation", "ordered cohort lines (level, employees, revenue, contact frequency, own customers B2C → B2B) across every gate",
     "The more senior or the bigger the customer, the more (or less) of everything — personas built on title and size",
     "Equal-spaced scores; reconstructed counts; items within one question are not independent, so the count of 'VP lowest' is descriptive only; revenue keeps its 4 usable bands",
     S + "L07_lm06_ordered_lines_trend.py", outs("L20261206-07", "trend_tests.csv", "trend_map.svg", "summary.csv")],
    ["L20261206-08", "holistic", "CM04", "Correlation of two measures across groups",
     "Robinson, W. S. (1950). Ecological correlations and the behavior of individuals. American Sociological Review 15(3), 351–357; Spearman, C. (1904). The proof and measurement of association between two things. American Journal of Psychology 15(1), 72–101",
     "CM04:Q8_1__topbox+Q18__self_built … CM04:Q8_7__topbox+Q18__self_built", "valid_with_condition (valid.csv): R07 ecological; both measures are 'received' (no valued-vs-received comparison); correlation only, never subtracted (R01); no p-value because groups of different dimensions share people", "run",
     "Do the groups whose salespeople more often come prepared also less often have to build the business case themselves?",
     "Agree → Case", "39 usable groups of 11 non-overlapping dimensions",
     "Q8_1–Q8_7 'Frequently' under 'When you meet with a vendor sales person, in general how often are they prepared for the meeting with you in the following ways?' against Q18 options 4–5 ('…We had to do most of the business justification ourselves'; 'Limited materials were provided. We had to do all of the business justification ourselves.') (VERBATIM)",
     "Across groups, not inside one", "Spearman rank correlation across groups; sign within each line with >= 4 usable groups",
     "Whether preparation that centres the vendor or the customer travels with who carries the business case",
     "translation", "Agree → Case across groups (ecological)",
     "Preparation and the business case are separate stages owned by different teams",
     "Ecological: says nothing about any person; weak coefficients; signs differ between lines; no p-value",
     S + "L08_cm04_preparation_to_case.py", outs("L20261206-08", "group_points.csv", "correlations.csv", "prep_to_case.svg", "summary.csv")],
    ["L20261206-09", "holistic", "IN01", "Entropy of the answer distribution",
     "Shannon, C. E. (1948). A mathematical theory of communication. Bell System Technical Journal 27, 379–423",
     "IN01:Q2 … IN01:Q20_PurchaseLimit (50 question combinations)", "valid (valid.csv); one question's own distribution per value, items side by side by gate, never subtracted (R01); formula identical to P6.S10 IN01:Q14 and reproduced", "run",
     "Along the gates, is there a 'typical' decision-maker answer — and where one answer dominates, which is it?",
     "Baseline → Case", "All 319; 50 one-answer and grid questions",
     "Every IN01 question combination (Q2 … Q20_PurchaseLimit); stems VERBATIM in the data file",
     "The vendor's persona looking for its typical customer", "Evenness H / log2(k); modal option and share",
     "Whether one 'typical customer' answer can stand for decision-makers at each gate",
     "translation; identity", "typical answer along the gates Baseline → Case",
     "Our ideal customer profile and personas describe the typical decision-maker (lexicon L01)",
     "Evenness depends on the number of options; an even distribution can come from real variety or from answer style; all respondents only",
     S + "L09_in01_typical_answer_by_gate.py", outs("L20261206-09", "evenness_by_item.csv", "typical_answer.svg", "summary.csv")],
    ["L20261206-10", "holistic", "LM04", "Conceptually ordered meta-matrix across outputs",
     "Miles, M. B., Huberman, A. M., & Saldaña, J. (2014). Qualitative Data Analysis: A Methods Sourcebook (3rd ed.). SAGE, ch. 7–8",
     "(LM04 over the 2026-12-05 meta-matrix, carried unchanged, and today's outputs)", "checked against rules.csv by hand: R12 no quantity of its own; R01, R08 no arithmetic across questions or answer forms; written beside structured is colour only; status rule unchanged since 2026-12-04", "run",
     "Which readings of the decision-maker's experience now recur from a different vantage point or along a different line, on different questions — and which rest on a corrected test rather than on direction alone?",
     "all", "All earlier evidence cells (inputs/from_2026-12-05/L20261205-10_meta_matrix.csv) plus today's outputs",
     "Pattern statements (INFERRED)", "Across outputs, not inside one", "Cell roles; status emerging / candidate / withdrawn by the rule fixed on 2026-12-04; a new 'tested' column, not used for status",
     "Which readings of the customer survive a change of vantage",
     "cross-run pattern search", "all lines used so far", "n/a (holistic)",
     "Roles and the 'tested' column are judgements written beside each cell; patterns are INFERRED; none is a finding until Scott says so",
     S + "L10_lm04_pattern_update.py", outs("L20261206-10", "meta_matrix.csv", "meta_matrix.svg", "summary.csv") + "; exploration/lab/patterns.csv"],
    ["P20261206-01", "proposal_only", "CM04", "Correlation of two measures across groups — valued vs received",
     "Robinson, W. S. (1950). American Sociological Review 15(3), 351–357",
     "CM04:Q8_3__topbox+Q13_3__differentiator (and the other Q8 × Q13 pairs)", "the engine passes it (valid_with_condition, R07), but it sets 'received' (Q8) against 'valued' (Q13) across two questions, which the 2026-12-03 review standard keeps out; a correlation is not a difference, so the standard may or may not cover it", "proposal_only",
     "Do the groups that more often get salespeople who know their business also more often call 'addresses my business problems' a differentiator?",
     "Agree, Vision", "", "", "", "", "", "mirror", "valued vs received across groups", "",
     "Needs Scott's ruling: does the 2026-12-03 standard cover correlations across groups, or only differences and ratios?", "", ""],
    ["P20261206-02", "proposal_only", "SM05", "Response-style check",
     "Baumgartner, H., & Steenkamp, J.-B. E. M. (2001). Response styles in marketing research: a cross-national investigation. Journal of Marketing Research 38(2), 143–156",
     "SM05 on Q8 / Q9 / Q10 / Q16 for vice presidents", "not runnable: SM05 needs each person's answers (R04, rejected in rejected.csv); the structured source holds group tables only", "proposal_only",
     "Vice presidents are the lowest level on 47 of 99 measures (L20261206-07). Do they experience less, or do they answer more sparingly?",
     "Agree → Case", "", "", "", "", "", "rotation", "role level", "",
     "Would need respondent-level structured answers (schema slot exists, ADR-009)", "", ""],
    ["P20261206-03", "proposal_only", "IS05", "McNemar test of two items (carried from P20261205-02)",
     "McNemar, Q. (1947). Psychometrika 12(2), 153–157",
     "IS05 on Phase 5 codes: best vs worst frame, same respondent", "not expressible: valid.csv has no IS05 combination over written codes (R04 as coded in the engine); today L05 and L06 used the worst-case bound instead, which is valid whatever the pairing but weaker", "proposal_only",
     "Person by person, does the same decision-maker place their best relationship at a different gate (or SERVQUAL dimension) from their worst?",
     "Cross-gate", "", "", "", "", "", "mirror", "best vs worst (written, paired by respondent)", "",
     "Gap: engine entry for paired tests within written answers (rule change through a fix/ branch); never joins written to structured (R08)", "", ""],
    ["P20261206-04", "proposal_only", "—", "Analogue: the bullet holes on returning aircraft (carried from P20261205-03)",
     "Wald, A. (1943), reprinted (1980) Center for Naval Analyses CRC 432; Mangel, M., & Samaniego, F. J. (1984). JASA 79(386), 259–267",
     "(analogue — no study numbers)", "not expressible: no analogue type in the run catalogue; GOVERNANCE §14 E5a (proposed, PR #62/#66) defines one", "proposal_only",
     "A vendor learns from the meetings it gets — the planes that came back. What does it never see?",
     "Access, Case", "", "", "", "", "", "inversion", "observed vs unobserved", "",
     "Now also pairs with L20261206-03: the purchase limit most decision-makers keep to themselves", "", ""],
    ["P20261206-05", "proposal_only", "MK01", "Importance–performance analysis (carried from P20261205-01)",
     "Martilla, J. A., & James, J. C. (1977). Journal of Marketing 41(1), 77–79",
     "MK01:Q13 (valued) × Q8 (received)", "not expressible: valid.csv holds no MK01 combination (R01, R11); and the 2026-12-03 review standard on valued vs received", "proposal_only",
     "Would a quadrant of what decision-makers call important against how often they receive it show where vendors over- and under-deliver?",
     "Agree, Vision", "", "", "", "", "", "mirror", "valued vs received", "",
     "Gap: a rule decision by Scott; P6.S11 (PR #63) is the route the rules allow", "", ""],
]

LM06 = {"method_id": "LM06", "discipline": "Categorical data analysis (inferential statistics)", "method": "Cochran–Armitage test for trend in proportions, with Armitage's partition",
        "question": "Along an ordered line of groups (seniority, size, revenue, contact frequency, B2C → B2B), does a share rise or fall steadily, or does a group break from the straight line?",
        "arity": "cohort", "formats": "several;grid;derived;one (binary measure)", "min_level": "binary", "needs_partition": "no", "operation": "test", "needs_respondent_level": "no",
        "output": "Per measure × ordered line: trend z (1 df) and departure from trend chi-square (k−2 df), Benjamini–Hochberg across cells",
        "caveat": "Describes groups, not people (R07); equal-spaced scores assume equal steps between ordered groups; counts reconstructed from shares; a significant departure says a group is out of line, not why",
        "citation": "Cochran, W. G. (1954). Some methods for strengthening the common χ² tests. Biometrics 10(4), 417–451; Armitage, P. (1955). Tests for linear trends in proportions and frequencies. Biometrics 11(3), 375–386",
        "prerequisites_testable": "(1) one binary measure with base 319 whose parent item passes IS03 in valid.csv; (2) the groups of ONE exclusive, tabulated dimension with a natural order (R06); (3) only groups with n >= 25 (R05), at least 3 of them; (4) every expected count >= 5, else not reported (R15); (5) BH across all reported cells; (6) no respondent-level data",
        "origin": "new (analysis lab)", "proposed_on": "2026-12-06", "first_used_by": "L20261206-07", "status": "candidate — not in method_register.csv; for Scott"}

if __name__ == "__main__":
    with open(RUN / "analyses.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(F)
        w.writerows(ROWS)
    mc = ROOT / "exploration/lab/method_candidates.csv"
    with open(mc, newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
        cols = list(rows[0].keys())
    if not any(r["method_id"] == "LM06" for r in rows):
        with open(mc, "a", newline="", encoding="utf-8") as fh:
            csv.DictWriter(fh, fieldnames=cols, lineterminator="\n").writerow({k: LM06.get(k, "") for k in cols})
    # LM04: note today's unchanged re-use (idempotent: rewrite the status text)
    with open(mc, newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    for r in rows:
        if r["method_id"] == "LM04":
            base = r["status"].split("; used again unchanged by L20261206-10")[0]
            r["status"] = base + "; used again unchanged by L20261206-10 (2026-12-06), with a 'tested' column reported beside status, not used for it"
    with open(mc, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
