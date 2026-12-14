#!/usr/bin/env python3
"""write_analyses.py — the authored catalogue of the 2026-12-13 run: one row per analysis (and per proposal_only item), with
Scott's five-part frame (scope, items compared, vantage point, scale, stakes for the customer), the operation and the line of
demarcation. Text here is authored, not computed: it holds no result numbers (those live in each output's data file and are
read by build_report.py). Question wording quoted VERBATIM from 01_instrument_reconstruction/question_map.csv.
Also appends today's new method candidate (LM17) to exploration/lab/method_candidates.csv if it is not there yet, and notes the
unchanged re-use of LM04, LM09 and LM16. Structure carried from the 2026-12-12 run (commit a468777).
Usage: python3 -I exploration/lab/runs/2026-12-13/scripts/write_analyses.py
"""
import csv
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
ROOT = Path(__file__).resolve().parents[5]
DATE = "2026-12-13"
S = f"exploration/lab/runs/{DATE}/scripts/"
O = f"exploration/lab/runs/{DATE}/outputs/"
F = ["output_id", "lane", "method_id", "method", "citation", "combo_id", "rule_check", "status", "question", "gate", "scope", "items_compared",
     "vantage_point", "scale", "stakes_for_customer", "operation", "line_of_demarcation", "vendor_view_INFERRED", "limits", "script", "outputs"]
WRITTEN = ("Q21 'What most differentiates a vendor/supplier from their competition?'; Q22/Q23 'Thinking about all of your vendors/suppliers, which 3 companies have sales teams "
           "you find MOST / LEAST effective and please share your thoughts on why'; Q24/Q25 'Thinking about your BEST / WORST vendor/supplier relationships, who is your primary "
           "point of contact…and why?' (VERBATIM, abridged)")
G39 = "39 groups (n >= 25) of 11 non-overlapping dimensions"
Q8 = "Q8 'When you meet with a vendor sales person, in general how often are they prepared for the meeting with you in the following ways?' (VERBATIM)"
Q13 = "Q13 'How important and differentiating are the following for a meeting with a vendor sales person?' (VERBATIM)"
Q12 = ("Q12 'During a long and complex sales cycle, vendors often provide you with a variety of materials, such as collateral…' (VERBATIM, abridged; agreement with nine "
       "statements, e.g. Q12_6 'The content feels like it's written for people like me.', Q12_7 'The information is what I was looking for at that point in time.')")
Q14 = "Q14 'Thinking of a typical meeting with a vendor sales team (or person), how would you characterize their agenda in general?' (VERBATIM, abridged)"
Q17 = "Q17 'Which of the following best describes the process of developing a business case to justify investment…' (VERBATIM, abridged)"
Q18 = "Q18 'Considering the materials that vendors typically provide you with, which of the following best describe how well…' (VERBATIM, abridged)"
Q19 = "Q19 'How important are the following attributes for shaping a vision into a clear program plan?' (VERBATIM)"


def outs(oid, *names):
    return "; ".join(O + f"{oid}_{n}" for n in names)


ROWS = [
    ["L20261213-01", "analytical", "CM04", "Correlation of two measures across groups",
     "Spearman, C. (1904). American Journal of Psychology 15(1), 72–101; Robinson, W. S. (1950). Ecological correlations and the behavior of individuals. American Sociological Review 15(3), 351–357; Anderson, M. J., & ter Braak, C. J. F. (2003). J. Statist. Comput. Simul. 73(2), 85–113; Benjamini & Hochberg (1995)",
     "CM04:Q8_i__topbox+Q13_j__differentiator for i = 1..7, j = 1..9 (63 combinations)",
     "valid_with_condition (valid.csv): R07 — groups, not people (ecological); Q8 and Q13 each on its own axis, never subtracted (R01, R11); one restricted permutation (within dimension) shared by all pairs; BH over 63; concept-matched pairs named before results (INFERRED)", "run",
     "Is 'what is common stops setting a vendor apart' (PT35) tied to the one pair it was seen on, does it recur on other concept-matched pairs, or does it run through the business problem whatever the salesperson prepared?",
     "Agree; Vision", G39,
     Q8 + ": Q8_1 … Q8_7, share 'Frequently'; " + Q13 + ": Q13_1 … Q13_9, share 'Important, and a differentiator'",
     "The kind of decision-maker (segment), seen across every way a salesperson can arrive prepared and every way a meeting can stand out",
     "Spearman rank correlation across groups; restricted-permutation p; BH over 63 pairs",
     "Whether preparing on the customer still sets a vendor apart where salespeople commonly do it",
     "rotation", "every Q8 preparation item × every Q13 differentiator item across the 39 groups (ecological)",
     "Better preparation is always a differentiator (lexicon L11: account research; call prep)",
     "Ecological (R07); 39 points from overlapping people; 63 correlations of shares, not causes; concept matches are authored judgements",
     S + "L01_cm04_scarcity_all_pairs.py", outs("L20261213-01", "pairs.csv", "heatmap.svg", "summary.csv")],
    ["L20261213-02", "analytical", "IS06", "False discovery rate control (over IS03 two-proportion tests)",
     "Benjamini, Y., & Hochberg, Y. (1995). JRSS B 57, 289–300; Agresti, A. (2013). Categorical Data Analysis (3rd ed.). Wiley, §2",
     "IS03:Q12_1 … Q12_9; IS03:Q13_1 … Q13_9; IS03:Q14; IS03:Q16; IS03:Q17; IS03:Q18; IS03:Q19_1, Q19_2, Q19_3, Q19_5, Q19_6 (Q20 has no IS03 entry: skipped)",
     "valid (valid.csv); R06 non-overlapping pairs (ITDM vs BDM; IT vs business within Director and within Manager); R05 IT Vice president (12) and business C-level (18) not compared; one binary outcome per item stated before results; BH over all 81 tests", "run",
     "Carried from the meeting to the material, the agenda, the plan and the case: do business decision-makers still hold vendors to their business more than IT decision-makers do (PT36)?",
     "Vision; Case", "Function (ITDM 160, BDM 159); Director (IT 70, business 81); Manager (IT 44, business 30)",
     Q12 + "; " + Q13 + "; " + Q14 + "; Q16 'How often do you choose a vendor who has worked with you to turn a vision into a clear path to value?'; " + Q17 + "; " + Q18 + "; " + Q19,
     "The IT and the business decision-maker after the meeting, when the material, the plan and the case arrive",
     "Difference in share (IT − business) with 95% interval; z test; BH",
     "Whether a vendor should keep 'IT content for IT, business content for the business' past the first meeting",
     "rotation; translation", "stakeholder type (IT vs business), carried from the meeting to Vision and Case (Q12–Q19)",
     "Speak tech to the IT buyer and business to the business buyer, all the way to the business case (lexicon L01: persona; L02: messaging)",
     "Counts reconstructed from shares; a null is 'no difference of the detectable size'; function is the study's breakout, never assigned to a person",
     S + "L02_is06_function_vision_case.py", outs("L20261213-02", "tests.csv", "forest.svg", "summary.csv")],
    ["L20261213-03", "analytical", "LM16 (candidate)", "Ordinal dominance between groups (Agresti's ordinal superiority / Cliff's delta, Brunner–Munzel test)",
     "Agresti, A. (1980). Biometrics 36(1), 59–67; Cliff, N. (1993). Psychological Bulletin 114(3), 494–509; Brunner, E., & Munzel, U. (2000). Biometrical Journal 42(1), 17–25; Benjamini & Hochberg (1995)",
     "LM16 on Q12_1 … Q12_9, Q14, Q17, Q18, Q19_1, Q19_2, Q19_3, Q19_5, Q19_6 (proxy IS04:<item> valid for each)",
     "method candidate used again unchanged: one-answer or grid, ordered (data register); IS04 combinations valid; non-overlapping groups (R06); n >= 25 (R05); non-substantive options excluded; orientation stated before results; BH over 204 tests", "run",
     "Do vice presidents keep answering lower than other levels (PT13; L20261212-03) once the questions move to the material, the agenda, building the case and help with the plan?",
     "Vision; Case", "Level — combined (C-level 52, Vice president 42, Director 151, Manager 74); within IT (C-level 34, Director 70, Manager 44) and business (Vice president 30, Director 81, Manager 30)",
     Q12 + "; " + Q14 + "; " + Q17 + "; " + Q18 + "; " + Q19,
     "Each level of decision-maker against each other level, from the material to the case",
     "δ = P(first answers higher) − P(second answers higher), −1 to +1; Brunner–Munzel p, BH-adjusted",
     "Whether the vendor's material and case support reach the level just below the top",
     "translation", "role level, along the gates Vision → Case (ordinal dominance)",
     "Go high, and the business case follows (lexicon L01: target account; L22: economic buyer)",
     "Counts reconstructed from shares; 'lean worse' is a count of signs across correlated items, not a test; levels are the study's breakouts; answer style not separable",
     S + "L03_lm16_level_to_case.py", outs("L20261213-03", "pairs.csv", "dominance.svg", "summary.csv")],
    ["L20261213-04", "analytical", "BY01", "Posterior for a share (beta-binomial)",
     "Gelman, A., Carlin, J. B., Stern, H. S., Dunson, D. B., Vehtari, A., & Rubin, D. B. (2013). Bayesian Data Analysis (3rd ed.). CRC Press, ch. 2",
     "BY01:Q14",
     "valid (valid.csv); each group read on its own against a threshold stated before results (P >= 0.975 / <= 0.025), not compared (R05, R06); options 1–2 and 4–5 shown side by side within one answer", "run",
     "The vendor's 'discovery call' taken at its word: in how many kinds of decision-maker does a majority meet an agenda built around the vendor — and in how many does even one in five meet one built around their challenges?",
     "Vision", "All 319 and " + G39, Q14 + ": 1 'They only want to tell me about their products and services and present what they do.'; 2 'They listen for a key word or two so they can launch into a prepared pitch…'; 4 'They try to understand our challenges and offer suggestions…'; 5 'They are genuinely interested in partnering with us…'",
     "The decision-maker across the table, segment by segment",
     "Beta(1, 1) posterior per group: P(share of options 1–2 > 0.5); P(share of options 4–5 > 0.2)",
     "Whether the meeting the vendor calls discovery is experienced as discovery",
     "identity; inversion", "the vendor's 'discovery call' taken at its word: whose agenda, group by group (posterior majority)",
     "Our first meeting is a discovery call about the customer's needs (lexicon L10: discovery)",
     "Re-reads Q14, already read by P6.S10 IN01 and L20261211-07 (robustness, not new evidence); posterior thresholds per group; self-report about a 'typical' meeting",
     S + "L04_by01_agenda_majority.py", outs("L20261213-04", "posteriors.csv", "majority.svg", "summary.csv")],
    ["L20261213-05", "analytical", "QL03", "Keyness (log-likelihood), questionnaire wording vs written answers",
     "Dunning, T. (1993). Accurate methods for the statistics of surprise and coincidence. Computational Linguistics 19(1), 61–74; Rayson, P., & Garside, R. (2000). Comparing corpora using frequency profiling. WCC workshop, ACL; Hardie, A. (2014). Log ratio — an informal introduction. CASS, Lancaster",
     "QL03:Q21; QL03:Q22; QL03:Q23; QL03:Q24; QL03:Q25",
     "valid (valid.csv); written answers only, never joined to a survey share or a respondent's structured answer (R08); the questionnaire's text is a reference corpus of wording, not of results; threshold G² >= 15.13 and frequency >= 10 stated before results", "run",
     "Which words do decision-makers use in their own answers that the questionnaire never offered them — and which of the questionnaire's words do they never use back?",
     "Relationship (cross-gate)", "1,281 written answers to Q21–Q25 against the VERBATIM stems, item labels and answer options of Q1–Q20",
     WRITTEN + " against the questionnaire's own wording (question_map.csv; option labels)",
     "The decision-maker's own words read against the words the study put in front of them",
     "Log-likelihood G² and log2 ratio of relative frequencies",
     "Whether a vendor's categories (purchase, materials, referral) are the ones customers think in",
     "inversion", "the questionnaire's words (asked) vs decision-makers' words (answered)",
     "Our buyer-journey stages and content types are how customers think about buying (lexicon L16: collateral, content; L07: referral; L20: business case)",
     "The reference corpus is small (under 800 content words), so only large differences reach the threshold; no stemming; vendor names are kept (D5-4); words, not meanings",
     S + "L05_ql03_asked_vs_answered.py", outs("L20261213-05", "keyness.csv", "keyness.svg", "summary.csv")],
    ["L20261213-06", "holistic", "LM17 (new)", "Rank-biased overlap of item rankings between groups",
     "Webber, W., Moffat, A., & Zobel, J. (2010). A similarity measure for indefinite rankings. ACM Transactions on Information Systems 28(4), 20:1–20:38; Efron, B., & Tibshirani, R. J. (1993). An Introduction to the Bootstrap. Chapman & Hall; Benjamini & Hochberg (1995)",
     "LM17 on the DS06 rankings of Q1, Q3, Q4, Q7, Q8, Q11, Q12, Q13, Q15, Q19 (DS06 combinations valid; listed in the data file)",
     "new method: DS06 (rank items within one question) valid for each item set; rankings compared only within one question (R01); non-overlapping pairs (R06); n >= 25 (R05); groups, not people (R07); persistence p = 0.8 stated before results", "run",
     "Personas assume different kinds of decision-maker want different things first. At every gate, do segments put a question's items in a different order at the top — beyond what sampling alone would reorder?",
     "Baseline → Case", "570 pairs of groups within 11 non-overlapping dimensions × 10 questions",
     "Q1 'What qualities make a vendor a strategic, value-added provider?'; Q3, Q4 (how decision-makers are reached); Q7 (reasons for taking an appointment); " + Q8 + "; Q11 (a valuable meeting); "
     + Q12 + "; " + Q13 + "; Q15 (reasons for not purchasing); " + Q19,
     "Every segment against every other segment of its kind, on what comes first",
     "RBO 0–1 (1 = same order at the top) against a parametric-bootstrap null; BH",
     "Whether segment-specific messaging changes what a customer hears first, or reorders what all customers put first anyway",
     "rotation", "priority order of the items within each question, segment against segment, Baseline → Case",
     "Each persona has different priorities; lead with what this persona values (lexicon L01: persona; L02: messaging)",
     "Null draws items independently (no respondent-level data, R04), ignoring correlation between items; a method candidate; groups, not people",
     S + "L06_lm17_rbo_priority_order.py", outs("L20261213-06", "pairs.csv", "by_question.csv", "rbo.svg", "summary.csv")],
    ["L20261213-07", "holistic", "BY03", "Partial pooling across groups",
     "Gelman, A., et al. (2013). Bayesian Data Analysis (3rd ed.). CRC, ch. 5; DerSimonian, R., & Laird, N. (1986). Meta-analysis in clinical trials. Controlled Clinical Trials 7(3), 177–188; Higgins, J. P. T., & Thompson, S. G. (2002). Quantifying heterogeneity in a meta-analysis. Statistics in Medicine 21(11), 1539–1558",
     "BY03 on 17 item sets (Q1, Q2, Q3 top box, Q4 top box, Q7, Q8 top box, Q9, Q10, Q11, Q12 top two, Q13 differentiator, Q14, Q15, Q16, Q17, Q18, Q19 top two; listed in the data file)",
     "valid (valid.csv); groups shrunk only within one item and one non-overlapping dimension (R06); n >= 25 (R05); no arithmetic across questions (R01); BH over all cells; groups, not people (R07)", "run",
     "If every segment's share is shrunk toward the others by as much as its sampling error warrants, how much of the spread between segments is left — gate by gate? (PT02, which Scott may restate)",
     "Baseline → Case", "836 cells: 76 items × 11 non-overlapping dimensions (usable groups only)",
     "Every item with a BY03 combination from Q1 to Q19 (VERBATIM stems in question_map.csv), one binary share each",
     "The vendor's segment model, held to the sampling error of each segment",
     "Between-group variance τ² (logit), I², Cochran's Q with BH; spread kept = SD pooled / SD raw",
     "Whether a vendor tailoring by segment is tailoring to differences that are there",
     "translation", "every segment shrunk toward the others by its sampling error, gate by gate (Baseline → Case)",
     "Segment differences are real and worth a play each (lexicon L01: persona; target account)",
     "Normal approximation on logits; one binary cut per item; groups overlap across dimensions; counts reconstructed",
     S + "L07_by03_pooling_along_gates.py", outs("L20261213-07", "cells.csv", "by_gate.csv", "pooling.svg", "summary.csv")],
    ["L20261213-08", "holistic", "LM09 (candidate)", "Two-mode (affiliation) network, patterns × source questions",
     "Borgatti, S. P., & Everett, M. G. (1997). Network analysis of 2-mode data. Social Networks 19(3), 243–269; Breiger, R. L. (1974). The duality of persons and groups. Social Forces 53(2), 181–190; Strona, G., et al. (2014). A fast and unbiased procedure to randomize ecological binary matrices with fixed row and column totals. Nature Communications 5, 4114; Clauset, A., Newman, M. E. J., & Moore, C. (2004). Physical Review E 70, 066111",
     "cross-run (meta-matrix of 2026-12-12 via inputs/from_2026-12-12/L20261212-10_meta_matrix.csv)",
     "method candidate used again unchanged on a new two-mode table; ties only from SUPPORTS and ROBUSTNESS cells; whole-instrument cells counted separately; degree-preserving null", "run",
     "Ten runs in: which questions does the lab's evidence rest on, which questions do the same patterns join, and do those joins follow the gates the questionnaire was built on?",
     "all", "34 patterns × 25 questions from 142 evidence cells (2026-12-03 to 2026-12-12, P6.S10, Phase 5)",
     "Every pattern statement (INFERRED) and the questions its evidence cells name",
     "The lab's own vantage, turned on itself",
     "Within-gate share of projected weight against a curveball null; communities; ties per question",
     "Whether the lab's picture of decision-makers is held together by the questionnaire's structure or by what decision-makers answered",
     "inversion; translation", "the lab's own evidence: questions joined by shared patterns vs the gates and the answer forms",
     "The funnel stages are how the customer's experience connects (the five gates read as a vendor's funnel)",
     "Patterns and roles are INFERRED judgements; written beside structured is colour by rule, so the split by answer form is partly built in; today's cells not included",
     S + "L08_lm09_pattern_question_network.py", outs("L20261213-08", "ties.csv", "questions.csv", "network.svg", "summary.csv")],
    ["L20261213-09", "holistic", "IN02", "Divergence of a group from all respondents",
     "Kullback, S., & Leibler, R. A. (1951). On information and sufficiency. Annals of Mathematical Statistics 22, 79–86; Johnson, N. L., Kotz, S., & Balakrishnan, N. (1997). Discrete Multivariate Distributions. Wiley (multivariate hypergeometric); Benjamini & Hochberg (1995)",
     "IN02:<item> for every one-answer and grid item with an IN02 combination (50; listed in the data file)",
     "valid (valid.csv); each group against all 319, never against another group; n >= 25 (R05); two nulls stated before results; BH over all cells for each null; groups, not people (R07)", "run",
     "Where a segment is set against all 319 — which contains it — does modelling chance as a subsample of those 319 (the proposal narrowed on 2026-12-12) change which segments look different, and at which gates?",
     "Baseline → Case", "1,950 cells: 50 items × " + G39,
     "Every one-answer and grid item from Q2 to Q20 with an IN02 combination (VERBATIM stems in question_map.csv), full answer distribution",
     "Each segment against the whole it belongs to",
     "KL divergence (bits); 95th percentile and p under an independent and a subsample null; BH",
     "Whether 'this segment is different' is a fact about the segment or an artefact of the yardstick",
     "rotation", "each segment against all 319 under an independent vs a subsample null, gate by gate",
     "Our segments are different from the average customer (lexicon L01: persona)",
     "KL with 0.5 added per category; 4,999 draws per cell and null; groups overlap across dimensions; counts reconstructed",
     S + "L09_in02_divergence_subsample_null.py", outs("L20261213-09", "cells.csv", "by_gate.csv", "nulls.svg", "summary.csv")],
    ["L20261213-10", "holistic", "LM04 (candidate)", "Conceptually ordered meta-matrix across outputs (cross-case display)",
     "Miles, M. B., Huberman, A. M., & Saldaña, J. (2014). Qualitative Data Analysis: A Methods Sourcebook (3rd ed.). Sage, ch. 7–8",
     "cross-run (all earlier outputs via inputs/from_2026-12-12/L20261212-10_meta_matrix.csv)",
     "method candidate (exploration/lab/method_candidates.csv); status rule unchanged since 2026-12-04; same-answers rule strict since 2026-12-05", "run",
     "After today's nine analyses, which readings now recur from another vantage on other questions, which met a contrast, and which are new?",
     "all", "All lab outputs 2026-12-03 to today, P6.S10 runs and Phase 5 views",
     "Every pattern statement (INFERRED) against every output's committed data file",
     "The lab's own vantage: what holds across the views taken so far",
     "Cell roles (supports, robustness, mirror, colour, contrasts); status by a rule fixed in advance",
     "Which readings a vendor could rely on as the decision-maker's view rather than one angle on it",
     "translation; rotation; inversion; mirror", "every operation and line used so far (cross-run)",
     "We know our customers — one view is enough",
     "Roles are judgements (INFERRED); 'emerging' is a lab status, not a finding; written-only patterns rest on the same answers",
     S + "L10_lm04_pattern_update.py", outs("L20261213-10", "meta_matrix.csv", "meta_matrix.svg", "summary.csv")],
    ["P20261213-01", "proposal_only", "CM01", "Correspondence analysis of written codes (carried from P20261212-01)",
     "Greenacre, M. (2017). Correspondence Analysis in Practice (3rd ed.). CRC Press",
     "CM01 on written codes (abstract × best × worst)",
     "not expressible: valid.csv holds CM01 combinations for structured fields only; the engine has no CM01 text combination", "proposal_only",
     "On one map, which behaviours sit with the abstract, which with the best and which with the worst?",
     "Relationship (cross-gate)", "", "", "", "", "", "rotation", "abstract vs best vs worst (written)", "",
     "Gap: an engine entry for CM01 on written codes", "", ""],
    ["P20261213-02", "proposal_only", "SM05", "Response-style check (carried from P20261212-02)",
     "Baumgartner, H., & Steenkamp, J.-B. E. M. (2001). Response styles in marketing research. JMR 38(2), 143–156",
     "SM05 on grids, by respondent", "rejected (R04): needs each person's answers; the structured source holds group tables only", "proposal_only",
     "Are the vice presidents' lower answers (L20261212-03, L20261213-03) a response style rather than experience?",
     "Agree → Case", "", "", "", "", "", "rotation", "groups × scales, person by person", "",
     "Without respondent-level structured data the question stays open; L20261213-03 states it as unknown", "", ""],
    ["P20261213-03", "proposal_only", "QL05", "Joint display: written keyness beside survey shares (new today)",
     "Fetters, M. D., Curry, L. A., & Creswell, J. W. (2013). Achieving integration in mixed methods designs. Health Services Research 48(6 Pt 2), 2134–2156",
     "QL05 (quantitized text differenced against survey shares)", "rejected (valid.csv has no QL05 combination; R01, R08): a word rate and a survey share are different answer formats and may not be differenced", "proposal_only",
     "Would the questionnaire's words that never come back (L20261213-05) line up with the items that score low in the survey?",
     "Vision → Case", "", "", "", "", "", "mirror", "structured vs written", "",
     "Only side by side, by concept, through the Phase 6 joint display (P6.S11) — not a lab computation; L20261213-08 shows no pattern yet joins the two", "", ""],
    ["P20261213-04", "proposal_only", "MK01", "Importance–performance analysis (carried from P20261212-04)",
     "Martilla, J. A., & James, J. C. (1977). Journal of Marketing 41(1), 77–79",
     "MK01:Q13 (valued) × Q8 (received)", "not expressible: valid.csv holds no MK01 combination (R01, R11)", "proposal_only",
     "Would a quadrant of what sets a meeting apart (Q13) against how often salespeople come prepared (Q8) show where vendors over- and under-deliver?",
     "Agree → Vision", "", "", "", "", "", "mirror", "valued vs received", "",
     "Today L20261213-01 takes the route the rules allow (CM04 across groups on all 63 pairs); its result is why a quadrant would mislead", "", ""],
    ["P20261213-05", "proposal_only", "EC05", "Monetary cost of lost or stalled decisions (carried from P20261212-05)",
     "Dixon, M., & McKenna, T. (2022). The JOLT Effect. Portfolio",
     "EC05:Q15_1 … Q15_8; EC05:Q18__self_built", "needs_data (valid.csv): R09 — money figures need money data", "proposal_only",
     "What does a stalled decision cost the decision-maker and the vendor?",
     "Vision → Case", "", "", "", "", "", "translation", "Vision → Case", "",
     "Would need deal value or cost-of-delay data that this study never collected", "", ""],
]

LM17 = {"method_id": "LM17", "discipline": "Information retrieval (ranking similarity); survey analysis",
        "method": "Rank-biased overlap of item rankings between groups",
        "question": "Do two groups put the items of one question in the same order at the top — beyond what sampling alone would reorder?",
        "arity": "cohort", "formats": "several; grid (one binary share per item)", "min_level": "binary", "needs_partition": "yes",
        "operation": "rotate", "needs_respondent_level": "no",
        "output": "Extrapolated RBO (Webber, Moffat & Zobel 2010) per pair of groups and question, persistence p stated in advance; parametric-bootstrap null (each group draws each item's share from the all-respondent share at its own n); p = share of null draws at or below the observed RBO; BH",
        "caveat": "The null draws items independently within a group, ignoring correlation between items answered by the same people (no respondent-level structured data, R04); rankings compared only within one question (R01); groups, not people (R07)",
        "citation": "Webber, W., Moffat, A., & Zobel, J. (2010). A similarity measure for indefinite rankings. ACM Transactions on Information Systems 28(4), 20:1–20:38; Efron, B., & Tibshirani, R. J. (1993). An Introduction to the Bootstrap. Chapman & Hall",
        "prerequisites_testable": "(1) DS06:<item set> is in 06_visualization/inventory/valid.csv for the question; (2) one binary share per item, the same statistic for every item of the question; (3) the two groups belong to one exclusive, tabulated dimension (R06); (4) both groups n >= 25 (R05); (5) ties broken by item order, stated; (6) persistence p stated before results; (7) BH across all pairs run together",
        "origin": "new (analysis lab)", "proposed_on": DATE, "first_used_by": "L20261213-06", "status": "candidate — not in method_register.csv; for Scott"}

REUSE = {"LM04": "L20261213-10", "LM09": "L20261213-08", "LM16": "L20261213-03"}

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
    for new in (LM17,):
        if not any(r["method_id"] == new["method_id"] for r in rows):
            rows.append({k: new.get(k, "") for k in cols})
    for r in rows:
        if r["method_id"] in REUSE:
            oid = REUSE[r["method_id"]]
            base = r["status"].split(f"; used again unchanged by {oid}")[0]
            r["status"] = base + f"; used again unchanged by {oid} ({DATE})"
    with open(mc, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
