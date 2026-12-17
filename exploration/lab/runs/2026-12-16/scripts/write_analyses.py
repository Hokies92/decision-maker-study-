#!/usr/bin/env python3
"""write_analyses.py — the authored catalogue of the 2026-12-16 run: one row per analysis (and per proposal_only item), with Scott's
five-part frame (scope, items compared, vantage point, scale, stakes for the customer), the operation and the line of demarcation.
Text here is authored, not computed: it holds no result numbers (those live in each output's data file and are read by
build_report.py). Question wording quoted VERBATIM from 01_instrument_reconstruction/question_map.csv.
Also appends today's two new method candidates (LM21, LM22) to exploration/lab/method_candidates.csv if they are not there yet, and notes
the unchanged re-use of LM04 and LM16. Structure carried from the 2026-12-15 run (commit 3019015).
Usage: python3 -I exploration/lab/runs/2026-12-16/scripts/write_analyses.py
"""
import csv
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
ROOT = Path(__file__).resolve().parents[5]
DATE = "2026-12-16"
S = f"exploration/lab/runs/{DATE}/scripts/"
O = f"exploration/lab/runs/{DATE}/outputs/"
F = ["output_id", "lane", "method_id", "method", "citation", "combo_id", "rule_check", "status", "question", "gate", "scope", "items_compared",
     "vantage_point", "scale", "stakes_for_customer", "operation", "line_of_demarcation", "vendor_view_INFERRED", "limits", "script", "outputs"]
G39 = "39 groups (n >= 25) of 11 non-overlapping dimensions"
LEVELS = "Level — combined (C-level 52, Vice president 42, Director 151, Manager 74); within IT (C-level 34, Director 70, Manager 44; Vice president 12 shown only) and business (Vice president 30, Director 81, Manager 30; C-level 18 shown only)"
CROSS = "the published function × level groups with n >= 25: IT C-level 34, IT director 70, IT manager 44, business vice president 30, business director 81, business manager 30 (IT vice president 12 and business C-level 18 below R05)"
Q7 = "Q7 'For what reasons do you to take an appointment?' (VERBATIM, source wording): Q7_1 'I was already actively looking for the product that the vendor provides.' … Q7_7 'I had a compelling conversation with the sales person who scheduled the meeting.' (eight options, several answers)"
Q20 = "Q20 'Do you have a purchase limit? If so, what is it?' (VERBATIM): 'No purchase limit' among substantive answers ('Dont know/Not applicable' excluded)"
Q19 = "Q19 'How important are the following attributes for shaping a vision into a clear program plan?' (VERBATIM): Q19_1 'A conceptual model or framework to see how the pieces all fit together', Q19_2 'A process map outlining all the things your people must accomplish', Q19_3 'A set of recommendations for the required skills needed to successfully execute the initiative', Q19_5 'A technical schematic or framework that shows how the pieces all fit together', Q19_6 'A clear way to make sure the initiative continuously adds value, with reporting and measurement programs factored in' (Q19_4 'For quality control, please select' excluded)"
WRITTEN = ("Q21 'What most differentiates a vendor/supplier from their competition?'; Q22/Q23 'Thinking about all of your vendors/suppliers, which 3 companies have sales teams you find MOST / LEAST effective and please share your thoughts on why'; "
           "Q24/Q25 'Thinking about your BEST / WORST vendor/supplier relationships, who is your primary point of contact…and why?' (VERBATIM, abridged)")
ACCESS = ("Q3 'How likely are you to respond to each method of being contacted by a vendor sales person?' (Phone, Voicemail, Email, LinkedIn, Twitter, Letter/mail); Q4 'How often do you initiate a meeting after the following types of referrals?' (four); "
          "Q5 'In your best estimate, what percentage of the requests to meet with you are screened out by a staff member or administrative staff member?'; Q6 'In a typical week, how many vendor sales person appointments do you accept?'; "
          "Q10 'Only thinking about your initial meeting with a vendor sales person, in general how often do you accept follow-on meetings?' (VERBATIM)")
BH = "Benjamini, Y., & Hochberg, Y. (1995). Controlling the false discovery rate. JRSS B 57(1), 289–300"
AGRESTI = "Agresti, A. (2013). Categorical Data Analysis (3rd ed.). Wiley"


def outs(oid, *names):
    return "; ".join(O + f"{oid}_{n}" for n in names)


ROWS = [
    ["L20261216-01", "analytical", "DC01", "Reasons per option (Q7) by role level, with the purchase limit (Q20) beside — never joined",
     "Payne, J. W., Bettman, J. R., & Johnson, E. J. (1993). The Adaptive Decision Maker. CUP; IS03: " + AGRESTI + ", §2.4; Wilson, E. B. (1927). JASA 22(158), 209–212; " + BH,
     "DC01:Q7_1 … Q7_8; IS03:Q7_1 … Q7_7; IS04:Q20_PurchaseLimit (shares only)",
     "valid (valid.csv): DC01 share per reason; IS03 two-proportion tests between non-overlapping level groups within one dimension (R06), n >= 25 (R05), R15 per test; BH over all tests; Q7 options never added (R03); Q20 on its own axis, never subtracted or divided against Q7 (R01, R11); the 'own need' / 'vendor's approach' reading frame authored before results", "run",
     "PT49 says the authority to buy without a limit gathers at the top. Rotated to Access: do the decision-makers who can buy alone take meetings for different reasons — their own need rather than the vendor's approach?",
     "Access ↔ Case", LEVELS, Q7 + "; " + Q20,
     "Each level of decision-maker, saying why it takes an appointment, and whether it can buy without a limit",
     "Share giving each reason with Wilson intervals; two-proportion z between levels with BH; Q20 share with Wilson intervals on a separate axis",
     "Whether 'sell to the top, who can sign' changes what gets a meeting",
     "rotation; mirror", "role level: why decision-makers meet (Access) beside who can buy alone (Case)",
     "Go to the top: the economic buyer takes meetings that lead to deals (lexicon L22: economic buyer, signing authority; L08: intent signal)",
     "Q7 is several-answer: shares overlap; counts reconstructed; business C-level (18) and IT vice presidents (12) shown only; side by side is a display, not a join (R01)",
     S + "L01_dc01_reasons_by_level.py", outs("L20261216-01", "reasons.csv", "tests.csv", "q20.csv", "reasons.svg", "summary.csv")],
    ["L20261216-02", "analytical", "LM21", "Mantel–Haenszel stratified comparison (Simpson check): function within level, level within function",
     "Mantel, N., & Haenszel, W. (1959). JNCI 22(4), 719–748; Robins, J., Breslow, N., & Greenland, S. (1986). Biometrics 42(2), 311–323; Breslow, N. E., & Day, N. E. (1980). Statistical Methods in Cancer Research I. IARC; Tarone, R. E. (1985). Biometrika 72(1), 91–95; Greenland, S. (1989). Modeling and variable selection in epidemiologic analysis. AJPH 79(3), 340–349; Simpson, E. H. (1951). JRSS B 13(2), 238–241; " + BH,
     "LM21 over IS03:<field> for the 77 fields of L20261215-09 (DS02/DS03 combinations, each checked in valid.csv)",
     "new method candidate (LM21): each stratum compares two non-overlapping published groups (R06) with n >= 25 (R05); one field at a time (R01); a stratum test reported only when every expected count >= 5 (R15); BH within each analysis; the field list, strata and the 10% change-in-estimate threshold fixed before results; change-in-estimate measured against the same people (strata pooled) after the first run showed that the whole-group crude mixes in the top levels (stated)", "run",
     "Rotation and inversion of the vendor's two persona keys: read inside each other, does IT vs business still separate decision-makers of the same level — and director vs manager decision-makers of the same function?",
     "Target → Case", CROSS + "; crude: ITDM 160 / BDM 159, Director 151 / Manager 74",
     "77 fields across the gates: S5_1–S5_5; Q1_1–Q1_10; Q3, Q4 'Frequently'; Q7_1–Q7_7; Q8, Q9, Q10, Q16 'Frequently'; Q11_1–Q11_6; Q12 agree; Q13 'Important, and a differentiator'; Q15_1–Q15_6; Q19 'Very important' (VERBATIM item texts in the data file)",
     "The decision-maker as the source publishes them, cross-classified by function and level",
     "Crude and Mantel–Haenszel odds ratios with intervals; MH chi-square; Breslow–Day (Tarone) homogeneity; BH",
     "Whether a vendor that writes an 'IT persona' or a 'director persona' is describing anything decision-makers report",
     "rotation; inversion", "function ↔ level: each persona key read inside the other",
     "Personas by function and level predict what a buyer wants (lexicon L01: ideal customer profile; persona)",
     "Only the director and manager strata have both function groups at n >= 25, so the top of the org chart is not stratified; counts reconstructed; strata are published groups, not respondents (R04, R07)",
     S + "L02_lm21_function_or_level.py", outs("L20261216-02", "strata.csv", "strata.svg", "summary.csv")],
    ["L20261216-03", "analytical", "MK02", "Satisfiers and dissatisfiers at the Case gate (abstract, best, worst, 'please specify')",
     "Johnston, R. (1995). The determinants of service quality: satisfiers and dissatisfiers. IJSIM 6(5), 53–71; Kano, N., Seraku, N., Takahashi, F., & Tsuji, S. (1984). Attractive quality and must-be quality. Hinshitsu 14(2), 39–48; " + AGRESTI + ", §3.5 (Fisher's exact test); " + BH,
     "MK02:CODE:behaviour; MK02:CODE:gate",
     "valid (valid.csv); written answers only (R08); answers carrying a Case gate code (primary or secondary) fixed before results; class from polarity; 'please specify' answers shown, never tested against the others; Fisher exact abstract vs remembered for behaviours named >= 5 times, BH", "run",
     "PT50 says that in the abstract decision-makers reach the business case, while remembering real teams they stay at the meeting. At the Case gate itself: what do they name for the case in the abstract, what comes back when they remember a real vendor — and is it credited or found wanting?",
     "Case (written)", "Answers with a Case gate code: Q21, Q22–Q25, Q15/Q18/Q19 'Other (Please specify)'", WRITTEN + "; 'Other (Please specify)' of Q15, Q18, Q19; Phase 5 behaviour and gate codes",
     "The decision-maker writing about the business case, in the abstract and from memory",
     "Answers naming each behaviour per frame; satisfier / dissatisfier / critical by polarity; Fisher's exact test with BH",
     "Whether what a vendor builds for the case (ROI, value quantified) is what decision-makers weigh there",
     "mirror; translation", "abstract ↔ remembered (best ↔ worst) at the Case gate",
     "Win the case with an ROI calculator and a quantified business case (lexicon L20: business case; ROI calculator; value engineering)",
     "Few remembered answers reach the Case gate (best 5, worst 16); one coder (INFERRED); polarity of the same behaviour pooled across frames for the class",
     S + "L03_mk02_case_gate.py", outs("L20261216-03", "behaviours.csv", "tests.csv", "case.svg", "summary.csv")],
    ["L20261216-04", "analytical", "QL03", "Keyness of the Case-gate answers, beside the vendor's Case vocabulary",
     "Dunning, T. (1993). Accurate methods for the statistics of surprise and coincidence. Computational Linguistics 19(1), 61–74; Rayson, P., & Garside, R. (2000). Comparing corpora using frequency profiling. WCC 2000, 1–6; Hardie, A. (2014). Log ratio — an informal introduction. CASS, Lancaster University",
     "QL03:Q21; QL03:Q22; QL03:Q23; QL03:Q24; QL03:Q25",
     "valid (valid.csv); written answers only (R08); target = answers with a Case gate code, reference = every other gated answer; stop-word list and thresholds fixed before results; words the coding frame uses to place an answer at Case marked as partly definitional after the first run showed them on top (stated)", "run",
     "Inversion at the Case gate: the vendor speaks of the business case, ROI, objections and the economic buyer. Which words are particular to what decision-makers write when they write about the case — and do the vendor's words come back?",
     "Case (written)", "Q21–Q25 answers with a gate code (Case vs the rest)", WRITTEN + "; asymmetry lexicon L20–L22 vendor terms (INFERRED)",
     "The decision-maker's own words about the case",
     "Log-likelihood G² per word; log ratio effect size; answers using each vendor term",
     "Whether a vendor's case language is the language decision-makers use for it",
     "inversion", "vendor vocabulary ↔ decision-maker vocabulary at the Case gate",
     "Decision-makers think in ROI and the business case (lexicon L20: business case, ROI calculator, value engineering; L21: objection handling, risk mitigation; L22: economic buyer)",
     "Keyness partly reflects the coding frame (G-CASE includes price, cost, ROI) — words it uses are marked; one coder; small target corpus (71 answers); no stemming",
     S + "L04_ql03_case_keyness.py", outs("L20261216-04", "keyness.csv", "vendor_terms.csv", "keyness.svg", "summary.csv")],
    ["L20261216-05", "analytical", "IS04", "Chi-square test of homogeneity by industry, item by item (calibrated against level, function and region)",
     AGRESTI + ", §3.2; Cohen, J. (1988). Statistical Power Analysis for the Behavioral Sciences (2nd ed.). Erlbaum (detectable w); " + BH,
     "IS04:Q2 … IS04:Q20_PurchaseLimit (every IS04 combination on a Q item in valid.csv; 50)",
     "valid_with_condition (valid.csv): R06 one dimension at a time; R05 groups n >= 25 (Media, 14, shown only); R15 full table, else the all-319 modal answer vs the rest (fallback fixed before results); BH within each dimension; detectable effect reported with every test", "run",
     "Identity: the vendor's vertical playbook taken at its word. Does the industry a decision-maker works in separate what they report, from Baseline to Case — compared with the vendor's other keys?",
     "Baseline → Case", "Industry (six groups n >= 25: Retail and Wholesale Trade 33, Services 60, Utilities and Telecommunications 29, Finance and Insurance 60, Public Sector 26, Manufacturing and HighTech 97); calibration: level (combined), function, headquarters region",
     "Every one-answer and grid item from Q2 to Q20 with an IS04 combination (50 items; VERBATIM wording in the data file)",
     "Each vertical against the others, at every gate",
     "Chi-square of homogeneity, Cramér's V, detectable w at 80% power, BH",
     "Whether a vertical message or a vertical sales team meets a different decision-maker",
     "identity; rotation", "industry (the vendor's vertical) — never before a focal line — beside level, function and region",
     "Verticalise: each industry's buyers want something different (lexicon L01: ideal customer profile; target account; L02: personalization)",
     "Most tables fail R15 in full and are tested on the modal answer only; six groups of 26–97; counts reconstructed; groups, not people (R07)",
     S + "L05_is04_industry.py", outs("L20261216-05", "tests.csv", "industry.svg", "summary.csv")],
    ["L20261216-06", "analytical", "LM16", "Ordinal dominance along company size at the Access gate",
     "Agresti, A. (1980). Generalized odds ratios for ordinal data. Biometrics 36(1), 59–67; Cliff, N. (1993). Dominance statistics. Psychological Bulletin 114(3), 494–509; Brunner, E., & Munzel, U. (2000). Biometrical Journal 42(1), 17–25; " + BH,
     "LM16 over IS04:Q3_1 … Q3_6, IS04:Q4_1 … Q4_4, IS04:Q5, IS04:Q6, IS04:Q10 (each checked in valid.csv)",
     "method candidate (LM16), used again unchanged: one ordered item between two non-overlapping groups (R06), n >= 25 (R05; revenue bands below $750 million shown only); orientation fixed before results (+ = smaller company more reachable; Q5 reversed); BH over all pairs", "run",
     "Rotation of the vendor's ideal-customer key: is the large enterprise the harder door — more screening, fewer appointments, less response to outreach?",
     "Access → Agree", "Employees: 1,000–4,999 (96), 5,000–19,999 (94), 20,000+ (129); revenue: $750–999.9 million (31), $1–4.9 billion (79), $5–9.9 billion (37), $10 billion or greater (117)",
     ACCESS, "The decision-maker in a smaller or a larger company, being approached",
     "Cliff's delta (ordinal dominance) with Brunner–Munzel p, BH",
     "Whether a vendor that pushes harder through the enterprise gatekeeper is pushing on the right door",
     "rotation", "company size (employees; revenue): the vendor's ICP key at Access",
     "Enterprise accounts are gated: get past the gatekeeper (lexicon L06: getting past the gatekeeper; L05: prospecting, cadence)",
     "Q5 is the decision-maker's estimate; revenue bands below $750 million too small; counts reconstructed; groups, not people (R07)",
     S + "L06_lm16_size_access.py", outs("L20261216-06", "pairs.csv", "size.svg", "summary.csv")],
    ["L20261216-07", "holistic", "CM01", "Correspondence analysis (concatenated table) of Q19 — the Case gate as one map",
     "Greenacre, M. (2017). Correspondence Analysis in Practice (3rd ed.). CRC Press, ch. 18; Benzécri, J.-P. (1973). L'Analyse des Données. Dunod",
     "CM01:Q19_1+Q19_2+Q19_3+Q19_5+Q19_6",
     "valid_with_condition (valid.csv): one question, one scale, one base (R01, R11); groups, not people (R07); both nulls (independent draws; subsamples of the 319) fixed before results", "run",
     "Translated from yesterday's Vision map (Q13) to the Case gate: do the kinds of decision-maker want different help to turn a vision into a plan — and along which axis do they separate?",
     "Case", G39 + " × 20 columns (five kinds of help × four answers)", Q19,
     "All kinds of decision-maker at once, on what helps turn a vision into a plan",
     "Principal inertias and contributions; total inertia against two sampling nulls",
     "Whether one plan-building offer serves every kind of decision-maker, or one group discounts it",
     "translation; rotation", "the published groups on one map of the Case gate (Vision → Case, after L20261215-08)",
     "Build the plan for them: frameworks, process maps, ROI reporting (lexicon L15: vision selling; L20: value engineering)",
     "Counts reconstructed; groups share people and one person answers all five items, so both nulls are descriptive; axes 1–2 carry under half of the inertia",
     S + "L07_cm01_case_map.py", outs("L20261216-07", "coords.csv", "inertia.csv", "map.svg", "summary.csv")],
    ["L20261216-08", "holistic", "CM03", "Principal components of the function × level groups, question by question (with PERMANOVA share and exact relabelling null)",
     "Jolliffe, I. T. (2002). Principal Component Analysis (2nd ed.). Springer; Anderson, M. J. (2001). A new method for non-parametric multivariate analysis of variance. Austral Ecology 26(1), 32–46; Good, P. (2005). Permutation, Parametric and Bootstrap Tests of Hypotheses (3rd ed.). Springer",
     "CM03:<set> for every CM03 combination in valid.csv except S2, S3, S6 and top-box / top-two variants (23 sets; listed in the data file)",
     "valid_with_condition (valid.csv): R07 describes groups; R05 the six cross groups n >= 25; profiles of one question at a time (R01); the joint map scales each set to equal weight (display); level- and function-defining sets excluded before results; exact null floors (p 0.1, 0.067) found when the first run returned them, read against chance R² instead (stated)", "run",
     "The persona question of L20261216-02 from the topology vantage: across the whole questionnaire, do the published function × level groups line up by function, by level, or by neither?",
     "Target → Case", CROSS, "Every CM03 question set from S5 to Q19 (full answer profiles; VERBATIM stems in the data file)",
     "Six kinds of decision-maker at once, question by question",
     "R² of the between-group spread by function and by level tier against chance; exact relabelling p; joint PCA",
     "Whether a vendor's persona grid (function × level) is the shape of what decision-makers report",
     "rotation; translation", "function × level cross groups, question by question along the gates",
     "The persona grid: IT vs business × C-level to manager (lexicon L01: persona)",
     "Six groups: the exact null cannot reach 0.05 (floors 0.1 and 0.067); 'top tier' mixes IT C-level and business vice president; groups, not people (R07)",
     S + "L08_cm03_function_level_map.py", outs("L20261216-08", "sets.csv", "coords.csv", "map.svg", "summary.csv")],
    ["L20261216-09", "holistic", "LM22", "Cluster permutation test of association between an output's vantage and the role of its evidence (cross-run)",
     "Gail, M. H., Mark, S. D., Carroll, R. J., Green, S. B., & Pee, D. (1996). On design considerations and randomization-based inference for community intervention trials. Statistics in Medicine 15(11), 1069–1092; Anderson, M. J., & ter Braak, C. J. F. (2003). J. Statist. Comput. Simul. 73(2), 85–113; Good, P. (2005). Permutation, Parametric and Bootstrap Tests of Hypotheses (3rd ed.). Springer; " + BH,
     "(cross-run; no inventory combination)",
     "new method candidate (LM22): evidence cells of the LM04 meta-matrix through 2026-12-15 (today excluded, so the test does not read its own run); operations permuted across outputs with each output's cells kept together; statistic, roles kept and number of draws fixed before results; BH over five operations", "run",
     "Scott's premise turned on the lab itself: does the vendor's own vantage (identity) only ever confirm, while turning the view finds the limits?",
     "Target → Case; written (cross-run)", "253 evidence cells from 109 outputs, 2026-12-03 to 2026-12-15 (SUPPORTS, ROBUSTNESS, CONTRASTS)", "The operations each output took (identity, inversion, mirror, rotation, translation) × the role of each evidence cell",
     "The lab reading its own evidence by the vantage it came from",
     "Share CONTRASTS (and SUPPORTS) among cells of outputs with vs without each operation; cluster permutation p; BH",
     "Whether looking from the vendor's side can ever show the vendor what it gets wrong",
     "inversion; rotation", "the lab's vantage (identity vs turned views) × what its evidence did (confirm vs limit), cross-run",
     "(none — a reading about the lab's evidence; the premise it tests is the vendor's fixed vantage)",
     "Roles authored by the lab (INFERRED); few identity outputs (12); an output with several operations counts under each; outputs are not randomised to operations",
     S + "L09_lm22_vantage_and_verdict.py", outs("L20261216-09", "operations.csv", "vantage.svg", "summary.csv")],
    ["L20261216-10", "holistic", "LM04", "Conceptually ordered meta-matrix across outputs (cross-case display)",
     "Miles, M. B., Huberman, A. M., & Saldaña, J. (2014). Qualitative Data Analysis: A Methods Sourcebook (3rd ed.). SAGE, ch. 7–8",
     "(cross-run; no inventory combination)",
     "method candidate (LM04), unchanged status rule since 2026-12-04; earlier cells read unchanged from inputs/; one earlier output (L20261215-09) re-read for a new pattern (assembled across runs, flagged)", "run",
     "Which readings now recur from another vantage point, on other questions, after today's analyses — and which met a contrast?",
     "Target → Case; written", "Every pattern and every output since 2026-12-03 (P6.S10 and Phase 5 included)", "Patterns PT01–PT59 × outputs (meta-matrix)",
     "The lab reading its own evidence across runs",
     "Cells by role (supports, robustness, mirror, colour, contrasts, withdrawn); status by the fixed rule",
     "Which readings about decision-makers are steady enough to show a vendor",
     "translation; rotation; inversion; mirror", "every operation and line used so far (cross-run)",
     "(none — a reading about the lab's evidence)",
     "Pattern statements INFERRED; roles authored; 'tested' reported, not used for status",
     S + "L10_lm04_pattern_update.py", outs("L20261216-10", "meta_matrix.csv", "meta_matrix.svg", "summary.csv")],
    # ---------------------------------------------------------------- proposal_only
    ["P20261216-01", "proposal_only", "LM20", "Bayesian surprise on the written codes by frame (lead of 2026-12-15, PT52)",
     "Correll, M., & Heer, J. (2017). IEEE TVCG 23(1), 651–660; Spiegelhalter, D. J. (2005). Statistics in Medicine 24(8), 1185–1202",
     "LM20 over CODE:behaviour by frame", "not expressible: LM20's prerequisite (1) needs a DS02 or DS03 combination per field; written codes have none in valid.csv", "proposal_only",
     "Which behaviours depart from the whole more than the number of answers in a frame makes expected — abstract, best, worst?",
     "Written (cross-gate)", "", "", "", "", "", "inversion", "biggest count vs surprising count (written)", "",
     "Gap: an engine entry (or an amended LM20 prerequisite) for written codes by frame; L20261216-03 reads one gate of the same codes without a model", "", ""],
    ["P20261216-02", "proposal_only", "(new) Bivariate respondent cross", "Reasons for taking a meeting among those with no purchase limit, person by person",
     AGRESTI + ", ch. 2", "Q7_k × Q20_PurchaseLimit by respondent", "rejected (R04): needs each person's answers to both questions; the structured source holds group tables only", "proposal_only",
     "PT49 and PT53 meet here: do the people who can buy alone take meetings for their own need more often? Today's reading puts the two questions side by side by level only.",
     "Access ↔ Case", "", "", "", "", "", "mirror", "who can buy alone × why they meet, person by person", "",
     "Respondent-level structured data would answer it", "", ""],
    ["P20261216-03", "proposal_only", "LM21", "Mantel–Haenszel for the top of the org chart: C-level vs the rest within function (PT43)",
     "Mantel, N., & Haenszel, W. (1959). JNCI 22(4), 719–748", "LM21 with strata IT and business, exposure C-level", "rejected (R05): business C-level is 18 and IT vice presidents 12 — the top cells of the published cross are below n = 25", "proposal_only",
     "Is the C-level's favourable answering (PT43) — and its lean to the IT problem (L20261216-01) — the IT share of the top (65% IT) rather than the level?",
     "Access → Case", "", "", "", "", "", "rotation", "level within function at the top", "",
     "Only the IT stratum can be read (IT C-level 34 vs IT director 70 and manager 44); a single-stratum comparison is a different question; shown in L20261216-01 as the within-IT shares", "", ""],
    ["P20261216-04", "proposal_only", "CM01", "Correspondence analysis of written codes (carried from P20261215-03)",
     "Greenacre, M. (2017). Correspondence Analysis in Practice (3rd ed.). CRC Press", "CM01 on written codes (abstract × best × worst)", "not expressible: valid.csv holds CM01 combinations for structured fields only", "proposal_only",
     "On one map, which behaviours and gates sit with the abstract, which with the best and which with the worst?",
     "Written (cross-gate)", "", "", "", "", "", "rotation", "abstract vs best vs worst (written)", "",
     "Gap: an engine entry for CM01 on written codes", "", ""],
    ["P20261216-05", "proposal_only", "CM04", "Q15 reasons for walking away across groups (carried from P20261215-04)",
     "Spearman, C. (1904). American Journal of Psychology 15(1), 72–101; Robinson, W. S. (1950). American Sociological Review 15(3), 351–357",
     "CM04:Q15_2+Q18__self_built", "not expressible: valid.csv holds no CM04 combination with any Q15 item", "proposal_only",
     "Does 'I could not envision how the value would be delivered' travel with groups that are left to build the case themselves?",
     "Vision → Case", "", "", "", "", "", "rotation", "Q15 reasons × Q18 rungs across groups", "",
     "Gap: CM04 entries for Q15 items (fix/ branch to scripts/p6_build_inventory.py)", "", ""],
    ["P20261216-06", "proposal_only", "(new) Fréchet–Hoeffding bounds across two questions", "Bounds on the share who both receive and value a thing (carried from P20261215-05)",
     "Fréchet, M. (1951). Annales de l'Université de Lyon 3(14), 53–77; Duncan, O. D., & Davis, B. (1953). American Sociological Review 18(6), 665–666",
     "(none)", "rejected (R01): the lower bound max(0, a + b − 1) adds shares of two different questions", "proposal_only",
     "PT35 is ecological. Within one group, could the people who meet a prepared salesperson (Q8) and those who call a business-problem meeting a differentiator (Q13) be the same, or must they differ?",
     "Agree → Vision", "", "", "", "", "", "inversion", "groups vs people", "",
     "Needs a rule decision: bounds (not point values) across two questions answered by the same group", "", ""],
    ["P20261216-07", "proposal_only", "SM05", "Response-style check (carried from P20261215-06)",
     "Baumgartner, H., & Steenkamp, J.-B. E. M. (2001). Response styles in marketing research. JMR 38(2), 143–156",
     "SM05 on grids, by respondent", "rejected (R04): needs each person's answers; the structured source holds group tables only", "proposal_only",
     "Is the C-level's favourable answering — and today's IT C-level standing furthest out on the joint map (L20261216-08) — a response style rather than experience?",
     "Access → Case", "", "", "", "", "", "rotation", "groups × scales, person by person", "",
     "Without respondent-level structured data the question stays open", "", ""],
    ["P20261216-08", "proposal_only", "EC05", "Monetary cost of lost or stalled decisions (carried from P20261215-07)",
     "Dixon, M., & McKenna, T. (2022). The JOLT Effect. Portfolio",
     "EC05:Q15_1 … Q15_8; EC05:Q18__self_built", "needs_data (valid.csv): R09 — money figures need money data", "proposal_only",
     "What does a stalled decision cost the decision-maker and the vendor? (Today's L20261216-03 shows price leading what decision-makers write about the case — still not money at stake.)",
     "Vision → Case", "", "", "", "", "", "translation", "Vision → Case", "",
     "Would need deal value or cost-of-delay data that this study never collected", "", ""],
]

NEW = [
    {"method_id": "LM21", "discipline": "Epidemiology / categorical data analysis (stratified analysis)",
     "method": "Mantel–Haenszel stratified comparison with Breslow–Day homogeneity (Simpson check) on published cross groups",
     "question": "Is a difference between two kinds of decision-maker still there among decision-makers who share a second key — or does it carry the second key (confounding), or work differently by it (heterogeneity)?",
     "arity": "cohort pair × strata (one field at a time)", "formats": "several; grid; one (one share per field)", "min_level": "nominal (a share)", "needs_partition": "no",
     "operation": "rotate; invert", "needs_respondent_level": "no",
     "output": "Per field: crude odds ratio (whole groups and strata pooled), MH common odds ratio with RBG interval, MH chi-square, Breslow–Day (Tarone) p, change-in-estimate flag (>10%)",
     "caveat": "Needs the source to publish the cross-classified groups; strata with a group below n = 25 cannot be used; counts reconstructed from shares; describes groups (R07)",
     "citation": "Mantel, N., & Haenszel, W. (1959). JNCI 22(4), 719–748; Robins, J., Breslow, N., & Greenland, S. (1986). Biometrics 42(2), 311–323; Breslow, N. E., & Day, N. E. (1980). IARC; Tarone, R. E. (1985). Biometrika 72(1), 91–95; Greenland, S. (1989). AJPH 79(3), 340–349",
     "prerequisites_testable": "(1) each field has an IS03 combination in 06_visualization/inventory/valid.csv; (2) every stratum compares two non-overlapping published groups, each n >= 25 on the field's base (R05, R06); (3) the strata are levels of a published cross (e.g. D-LEVEL-IT / D-LEVEL-BUS); (4) a stratum test is reported only when every expected count >= 5 (R15); (5) the field list, strata and change-in-estimate threshold are stated before results",
     "origin": "new (analysis lab)", "proposed_on": DATE, "first_used_by": "L20261216-02", "status": "candidate — not in method_register.csv; for Scott"},
    {"method_id": "LM22", "discipline": "Statistics (randomisation inference) applied to the lab's own evidence",
     "method": "Cluster permutation test of association between an output's vantage (operation) and the role of its evidence cells",
     "question": "Does the vantage an output takes predict whether its evidence confirms or limits a reading — beyond what the grouping of cells within outputs gives?",
     "arity": "outputs × evidence cells", "formats": "lab meta-matrix (roles authored)", "min_level": "nominal", "needs_partition": "no",
     "operation": "invert; rotate", "needs_respondent_level": "no",
     "output": "Per operation: share CONTRASTS (and SUPPORTS) among cells of outputs with vs without it; cluster permutation p (operations shuffled across outputs); BH",
     "caveat": "Roles are authored by the lab; outputs are not randomised to operations; an output with several operations counts under each; a reading about the lab, not decision-makers",
     "citation": "Gail, M. H., Mark, S. D., Carroll, R. J., Green, S. B., & Pee, D. (1996). Statistics in Medicine 15(11), 1069–1092; Anderson, M. J., & ter Braak, C. J. F. (2003). J. Statist. Comput. Simul. 73(2), 85–113; Good, P. (2005). Permutation, Parametric and Bootstrap Tests of Hypotheses (3rd ed.). Springer",
     "prerequisites_testable": "(1) the cells come from a committed LM04 meta-matrix of an earlier run (not the run's own cells); (2) every kept cell has a role in {SUPPORTS, ROBUSTNESS, CONTRASTS} and its output an operation field; (3) the permutation keeps each output's cells together; (4) statistic, kept roles and draws stated before results; (5) BH across operations",
     "origin": "new (analysis lab)", "proposed_on": DATE, "first_used_by": "L20261216-09", "status": "candidate — not in method_register.csv; for Scott"},
]

REUSE = {"LM04": ("L20261216-10", "used again unchanged by"), "LM16": ("L20261216-06", "used again unchanged by")}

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
    for m in NEW:
        if not any(r["method_id"] == m["method_id"] for r in rows):
            rows.append({k: m.get(k, "") for k in cols})
    for r in rows:
        if r["method_id"] in REUSE:
            oid, phrase = REUSE[r["method_id"]]
            base = r["status"].split(f"; {phrase} {oid}")[0]
            r["status"] = base + f"; {phrase} {oid} ({DATE})"
    with open(mc, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
