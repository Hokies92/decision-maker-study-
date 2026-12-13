#!/usr/bin/env python3
"""write_analyses.py — the authored catalogue of the 2026-12-12 run: one row per analysis (and per proposal_only item), with
Scott's five-part frame (scope, items compared, vantage point, scale, stakes for the customer), the operation and the line of
demarcation. Text here is authored, not computed: it holds no result numbers (those live in each output's data file and are
read by build_report.py). Question wording quoted VERBATIM from 01_instrument_reconstruction/question_map.csv.
Also appends today's two new method candidates (LM15, LM16) to exploration/lab/method_candidates.csv if they are not there yet,
and notes the unchanged re-use of LM04. Structure carried from the 2026-12-11 run (commit fcd6e76).
Usage: python3 -I exploration/lab/runs/2026-12-12/scripts/write_analyses.py
"""
import csv
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
ROOT = Path(__file__).resolve().parents[5]
DATE = "2026-12-12"
S = f"exploration/lab/runs/{DATE}/scripts/"
O = f"exploration/lab/runs/{DATE}/outputs/"
F = ["output_id", "lane", "method_id", "method", "citation", "combo_id", "rule_check", "status", "question", "gate", "scope", "items_compared",
     "vantage_point", "scale", "stakes_for_customer", "operation", "line_of_demarcation", "vendor_view_INFERRED", "limits", "script", "outputs"]
WRITTEN = ("Q21 'What most differentiates a vendor/supplier from their competition?'; Q22/Q23 'Thinking about all of your vendors/suppliers, which 3 companies have sales teams "
           "you find MOST / LEAST effective and please share your thoughts on why'; Q24/Q25 'Thinking about your BEST / WORST vendor/supplier relationships, who is your primary "
           "point of contact…and why?' (VERBATIM, abridged)")
G39 = "All 319 and 39 groups (n >= 25) of 11 non-overlapping dimensions"
Q8 = "Q8 'When you meet with a vendor sales person, in general how often are they prepared for the meeting with you in the following ways?' (VERBATIM)"
Q13 = "Q13 'How important and differentiating are the following for a meeting with a vendor sales person?' (VERBATIM)"
Q15 = ("Q15 'Think of a situation where you were initially interested in what a vendor was talking to you about, but you changed your mind and did not make a purchase…' "
       "(VERBATIM, abridged; several answers)")


def outs(oid, *names):
    return "; ".join(O + f"{oid}_{n}" for n in names)


ROWS = [
    ["L20261212-01", "analytical", "CM04", "Correlation of two measures across groups",
     "Spearman, C. (1904). The proof and measurement of association between two things. American Journal of Psychology 15(1), 72–101; Robinson, W. S. (1950). Ecological correlations and the behavior of individuals. American Sociological Review 15(3), 351–357; Anderson, M. J., & ter Braak, C. J. F. (2003). Permutation tests for multi-factorial analysis of variance. J. Statist. Comput. Simul. 73(2), 85–113",
     "CM04:Q8_3__topbox+Q13_3__differentiator; CM04:Q8_1__topbox+Q13_3__differentiator",
     "valid_with_condition (valid.csv): R07 — describes groups, not people (ecological); Q8 and Q13 each on its own axis, never subtracted (R01, R11); groups share people across dimensions, so the p-value comes from relabelling within dimension and each dimension's own correlation is shown", "run",
     "Where salespeople more often arrive knowing the decision-maker's business, do fewer decision-makers call a meeting about their business problems a differentiator — does what is common stop setting a vendor apart?",
     "Agree; Vision", "39 groups (n >= 25) of 11 non-overlapping dimensions; all 319 shown for reference",
     Q8 + ": Q8_3 'Knowledgeable about my specific business' (contrast: Q8_1 'Knowledgeable about their company and products'), share 'Frequently'; " + Q13
     + ": Q13_3 'Addresses not only their product, but my business problems.', share 'Important, and a differentiator'",
     "The kind of decision-maker (segment) whose salespeople usually do or do not come knowing their business",
     "Spearman rank correlation across groups, with a within-dimension permutation band",
     "Whether bringing the expected (knowing the business) still sets a vendor apart, or only meets the bar",
     "mirror; rotation", "brought (Q8, Agree) beside valued (Q13, Vision) across the 39 groups (ecological)",
     "Knowing the customer's business is our differentiator (lexicon L11: account research; call prep)",
     "Ecological: says nothing about whether a person who gets prepared salespeople values it less (R07); 39 points from overlapping people; a correlation of shares, not a cause; Q8 and Q13 are different questions and are never put on one scale",
     S + "L01_cm04_common_stops_setting_apart.py", outs("L20261212-01", "groups.csv", "by_dimension.csv", "scatter.svg", "summary.csv")],
    ["L20261212-02", "analytical", "BY02", "Probability one group's share exceeds another's",
     "Gelman, A., Carlin, J. B., Stern, H. S., Dunson, D. B., Vehtari, A., & Rubin, D. B. (2013). Bayesian Data Analysis (3rd ed.). CRC Press, ch. 2–3; Kruschke, J. K. (2013). Bayesian estimation supersedes the t test. JEP: General 142(2), 573–603",
     "BY02:Q7_2; BY02:Q7_3; BY02:Q11_1; BY02:Q11_3; BY02:Q13_3; BY02:Q8_1; BY02:Q8_3",
     "valid_with_condition (valid.csv): R06 — ITDM vs BDM and IT vs business within Director and Manager do not overlap; Vice president IT (12) and C-level business (18) not compared (R05); each row compares one item between two groups, never two questions (R01); threshold P >= 0.975 or <= 0.025 stated in advance", "run",
     "Turned from the door to the meeting: do IT decision-makers, who take meetings for a business problem about as often as for an IT problem (PT32), also want the meeting to be about the business — and do salespeople prepare for them as product people?",
     "Access; Agree; Vision", "Function (ITDM 160, BDM 159); within Director (IT 70, business 81) and Manager (IT 44, business 30)",
     "Q7 'For what reasons do you to take an appointment?' (VERBATIM): Q7_2 'The vendor addressed a business problem that I currently have.', Q7_3 'The vendor addressed an IT problem that I currently have.'; "
     "Q11 'What would you consider a valuable meeting with a vendor sales person?' (VERBATIM): Q11_1 'The meeting helps me think about how to solve a business problem.', Q11_3 'The sales person clearly shows they understand my business issues and can clearly articulate to me how to solve them.'; "
     + Q13 + ": Q13_3 (differentiator); " + Q8 + ": Q8_1, Q8_3 ('Frequently')",
     "The IT decision-maker and the business decision-maker in the same meeting, seen item by item",
     "P(ITDM share > BDM share) from Beta posteriors; posterior median difference with 95% interval",
     "Whether a vendor that routes 'IT' content to IT decision-makers and 'business' content to business decision-makers matches what each wants",
     "rotation", "stakeholder type (IT vs business), rotated from Access (Q7) to Agree (Q8, Q11) and Vision (Q13)",
     "Speak tech to the IT buyer and business to the business buyer (lexicon L01: persona; L02: messaging, personalization)",
     "Seven items compared one at a time; no correction across items beyond the strict threshold; shares reconstructed to counts; function is the study's own breakout, never assigned to a person",
     S + "L02_by02_it_business_rotated.py", outs("L20261212-02", "posteriors.csv", "forest.svg", "summary.csv")],
    ["L20261212-03", "analytical", "LM16 (new)", "Ordinal dominance between groups (Agresti's ordinal superiority / Cliff's delta, Brunner–Munzel test)",
     "Agresti, A. (1980). Generalized odds ratios for ordinal data. Biometrics 36(1), 59–67; Cliff, N. (1993). Dominance statistics: ordinal analyses to answer ordinal questions. Psychological Bulletin 114(3), 494–509; Brunner, E., & Munzel, U. (2000). The nonparametric Behrens–Fisher problem. Biometrical Journal 42(1), 17–25; Benjamini & Hochberg (1995)",
     "LM16 on Q5, Q6, Q9, Q10, Q16 (no engine entry; proxy IS04:Q5, IS04:Q6, IS04:Q9, IS04:Q10, IS04:Q16 valid)",
     "new method: same rule check applied in the script — one-answer, ordered fields (data register); IS04 combinations valid; non-overlapping groups (R06); n >= 25 (R05: IT Vice president 12 and business C-level 18 excluded); BH over 60 tests", "run",
     "Walking up the org chart and along the gates, does one level of decision-maker answer higher than another — screened (Q5), appointments accepted (Q6), meetings worth it (Q9), follow-on meetings (Q10), the vision-to-value vendor chosen (Q16)?",
     "Access; Agree; Vision", "Level — combined (C-level 52, Vice president 42, Director 151, Manager 74); within IT (C-level 34, Director 70, Manager 44) and business (Vice president 30, Director 81, Manager 30)",
     "Q5 'In your best estimate, what percentage of the requests to meet with you are screened out by a staff member or administrative staff member?'; Q6 'In a typical week, how many vendor sales person appointments do you accept?'; "
     "Q9 'How often would you say that your meetings with sales people are valuable and live up to your expectations of the meeting?'; Q10 'Only thinking about your initial meeting with a vendor sales person, in general how often do you accept follow-on meetings?'; "
     "Q16 'How often do you choose a vendor who has worked with you to turn a vision into a clear path to value?' (VERBATIM)",
     "Each level of decision-maker, compared with each other level on the whole of an ordered answer",
     "δ = P(first answers higher) − P(second answers higher), −1 to +1; Brunner–Munzel p, BH-adjusted",
     "Whether 'go high' (call on the most senior) meets the decision-makers who see salespeople most and value it most",
     "translation", "role level, along the gates Access → Agree → Vision (ordinal dominance)",
     "Go high: call on the C-suite and the VP; seniority opens the deal (lexicon L01: target account; persona)",
     "Counts reconstructed from shares; levels are the study's breakouts, not people; Q6 is a count read only for order; a method candidate, not yet in the register; differences of answer style between levels cannot be ruled out",
     S + "L03_lm16_level_dominance.py", outs("L20261212-03", "pairs.csv", "dominance.svg", "summary.csv")],
    ["L20261212-04", "analytical", "DC01", "Reasons for not deciding",
     "Dixon, M., & McKenna, T. (2022). The JOLT Effect. Portfolio (no-decision as an outcome); Fréchet, M. (1951). Sur les tableaux de corrélation dont les marges sont données. Annales de l'Université de Lyon A 14, 53–77; Manski, C. F. (2003). Partial Identification of Probability Distributions. Springer",
     "DC01:Q15_1; DC01:Q15_2; DC01:Q15_3; DC01:Q15_4; DC01:Q15_5; DC01:Q15_6; DC01:Q15_7",
     "valid (valid.csv); several-answer shares never summed (R03) — only bounded; within Q15 two reasons compared only beyond the worst-case SE; groups side by side, not tested (R05, R06); Q15_Other written answers as colour, never counted or joined by respondent (R08)", "run",
     "A vendor files an interested decision-maker who walked away as 'lost to competitor'. How much of that can be the whole story — and how often does a reason about the vendor's value come with it?",
     "Vision", G39,
     Q15 + ": Q15_1 'I pursued the opportunity with a different vendor.' against Q15_2 'I could not envision how the value would be delivered.', Q15_3 'It became too risky of a purchase.', Q15_4 'Others internally got involved and the effort to keep the momentum became too great.', Q15_5 'I struggled to get others on board internally.', Q15_6, Q15_7 'Other (Please specify)'",
     "The decision-maker who walked away, read against the vendor's loss report",
     "Shares; Fréchet upper bound on 'only a different vendor' and lower bound on 'another reason'; worst-case band for Q15_1 vs Q15_2",
     "Whether the vendor learns the reason it lost, or files the decision-maker's reason under a competitor",
     "inversion", "the vendor's win/loss category (lost to competitor) vs the decision-maker's reasons (Q15), every group",
     "We lost to a competitor — on price or features (lexicon L24: lost to competitor; L23: closed-lost)",
     "Bounds, not estimates: the shares cannot say how many gave the competitor reason alone, only the most and the least; self-report about one remembered situation; written 'other' answers are few (colour only)",
     S + "L04_dc01_lost_to_competitor.py", outs("L20261212-04", "bounds.csv", "written.csv", "bounds.svg", "summary.csv")],
    ["L20261212-05", "analytical", "IS04", "Chi-square test of homogeneity",
     "Agresti, A. (2013). Categorical Data Analysis (3rd ed.). Wiley, §3.2; Cohen, J. (1988). Statistical Power Analysis for the Behavioral Sciences (2nd ed.). Erlbaum; Benjamini & Hochberg (1995)",
     "IS04:Q20_PurchaseLimit",
     "valid_with_condition (valid.csv): R06 non-overlapping groups; R05 n >= 25; R15 every expected count >= 5 (tests below it listed as not testable); BH across reported tests; amounts (Q20_2) not used (R09)", "run",
     "The vendor's qualification taken at its word: does having a purchase limit — and keeping it back — follow the persona map (level, function, company size, revenue, geography, industry)?",
     "Case", "39 groups (n >= 25) of 11 non-overlapping dimensions; all 319 for reference",
     "Q20 'Do you have a purchase limit? If so, what is it?' (VERBATIM): 'No purchase limit'; 'Yes, purchase limit and Im willing to share'; 'Yes, purchase limit and Im not willing to share'; 'Dont know/Not applicable'",
     "The salesperson qualifying on authority, segment by segment",
     "Shares per group; chi-square with Cramér's V and the smallest effect detectable at 80% power",
     "Whether the authority a vendor qualifies on is visible from who the decision-maker is — and whether they will say",
     "identity; rotation", "the vendor's qualification on authority taken at its word: purchase limits by every non-overlapping dimension",
     "Qualify the economic buyer: seniority signals signing authority (lexicon L22: economic buyer; signing authority)",
     "A null is 'no difference of at least the detectable size', not 'no difference'; test B mostly not testable in small groups (R15); self-report",
     S + "L05_is04_purchase_limit_by_segment.py", outs("L20261212-05", "shares.csv", "tests.csv", "limits.svg", "summary.csv")],
    ["L20261212-06", "analytical", "LM15 (new)", "Hill-number diversity with rarefaction",
     "Hill, M. O. (1973). Diversity and evenness: a unifying notation and its consequences. Ecology 54(2), 427–432; Chao, A., Gotelli, N. J., Hsieh, T. C., et al. (2014). Rarefaction and extrapolation with Hill numbers. Ecological Monographs 84(1), 45–67; Hurlbert, S. H. (1971). Ecology 52(4), 577–586; Chao, A., & Jost, L. (2012). Coverage-based rarefaction and extrapolation. Ecology 93(12), 2533–2547; Efron, B., & Tibshirani, R. J. (1993). An Introduction to the Bootstrap. Chapman & Hall",
     "LM15 on QL02:CODE:behaviour and MK02:CODE:behaviour (valid)",
     "new method: written-code combinations valid (valid.csv); written answers only (R08); every frame rarefied to the same number of mentions; codes INFERRED", "run",
     "Is what decision-makers praise more varied than what they blame, once the number of things said is held equal — the question left open when 'praise is plural, blame is singular' was withdrawn?",
     "Relationship (cross-gate)", "Codable written answers: differentiator (Q21), best (Q22, Q24), worst (Q23, Q25)",
     WRITTEN + "; Phase 5 behaviour codes",
     "The decision-maker recalling their best and worst vendors, and saying in the abstract what differentiates",
     "Effective number of distinct behaviours (Hill q = 0, 1, 2) at equal mentions; bootstrap interval over answers",
     "Whether a vendor fails in fewer, more predictable ways than it succeeds",
     "mirror", "best vs worst vs abstract (written), at equal amounts said",
     "Win/loss reviews: there are many ways to win and a few reasons we lose (lexicon L26: win/loss analysis)",
     "Codes are INFERRED; diversity depends on the coding frame's grain; best and worst are written by partly the same people; intervals are bias-shifted percentile intervals",
     S + "L06_lm15_hill_diversity.py", outs("L20261212-06", "diversity.csv", "codes.csv", "hill.svg", "summary.csv")],
    ["L20261212-07", "holistic", "CM03", "Principal components of cohort profiles",
     "Jolliffe, I. T. (2002). Principal Component Analysis (2nd ed.). Springer; Escofier, B., & Pagès, J. (1994). Multiple factor analysis (AFMULT package). Computational Statistics & Data Analysis 18(1), 121–140 (block weighting); Gower (1971) for the Procrustes comparison",
     "CM03 combinations for Q1, Q2, Q3, Q4, Q7, Q8, Q9, Q10, Q11, Q12, Q13, Q14, Q15, Q16, Q17, Q18, Q19 (full item sets)",
     "valid (valid.csv); arrangements of groups only — no value of one question subtracted from another's (R01); groups not people (R07); n >= 25 (R05); block weighting stated as a choice", "run",
     "If the groups keep their places from gate to gate (PT30), what is the one arrangement — which line of demarcation sets it, which gates carry it, and does it survive without geography?",
     "Baseline → Case", "39 groups (n >= 25) of 11 non-overlapping dimensions; 17 questions",
     "Every question with group results from Q1 'What qualities make a vendor a strategic, value-added provider?' to Q19 'How important are the following attributes for shaping a vision into a clear program plan?' (VERBATIM stems in question_map.csv)",
     "Every published segment at once, across the whole journey",
     "Share of variation on the joint axes against a within-dimension null; each dimension's and each question's share of axis 1",
     "Whether one segmentation describes decision-makers at every gate — and which one",
     "translation; rotation", "one joint map of the groups across all gates (Baseline → Case); which line sets it",
     "One segment model (persona × vertical × tier) drives everything from targeting to the business case (lexicon L01)",
     "Groups overlap in people (region and country hold the same respondents); the axis cannot separate segment from composition or response style; the block weighting is a choice; groups, not people",
     S + "L07_cm03_joint_axis.py", outs("L20261212-07", "coordinates.csv", "contributions.csv", "joint_map.svg", "summary.csv")],
    ["L20261212-08", "holistic", "NS03", "Code co-occurrence network",
     "Borgatti, S. P., & Everett, M. G. (1997). Network analysis of 2-mode data. Social Networks 19(3), 243–269; Good, P. (2005). Permutation, Parametric and Bootstrap Tests of Hypotheses (3rd ed.). Springer; Benjamini & Hochberg (1995)",
     "NS03:CODE:behaviour",
     "valid (valid.csv); written to written within the same respondent — never joined to a survey share (R08); null keeps each person's own accounts and how much they wrote; codes INFERRED", "run",
     "When a decision-maker says in the abstract what differentiates a vendor, is that what they credit in their best relationships and find missing in their worst? A win/loss interview asks the first and assumes it predicts the others.",
     "Relationship (cross-gate)", "Respondents with behaviour codes in Q21 and in the best (158) or worst (137) accounts",
     WRITTEN + "; Phase 5 behaviour codes (best +, worst −)",
     "One decision-maker, asked what matters and asked what happened",
     "Share of people whose abstract code reappears; lift of abstract → remembered pairs; stratified permutation null",
     "Whether asking customers what matters tells a vendor what they will remember",
     "mirror", "said (Q21, abstract) vs remembered (Q22–Q25), person by person (written)",
     "Ask the customer what they value — the voice of the customer tells us what wins (lexicon L26: win/loss analysis)",
     "Small counts per pair (none survives BH); codes INFERRED; a reappearing code may reflect a person's habits of speech as well as their experience",
     S + "L08_ns03_said_vs_remembered.py", outs("L20261212-08", "edges.csv", "match.csv", "network.svg", "summary.csv")],
    ["L20261212-09", "holistic", "CY01", "Requisite variety",
     "Ashby, W. R. (1956). An Introduction to Cybernetics. Chapman & Hall; Shannon, C. E. (1948). Bell System Technical Journal 27, 379–423; Theil, H. (1972). Statistical Decomposition Analysis. North-Holland; Johnson, N. L., Kotz, S., & Balakrishnan, N. (1997). Discrete Multivariate Distributions. Wiley (multivariate hypergeometric)",
     "CY01:Q8_1 … Q8_7, Q9, Q10, Q12_1 … Q12_9, Q13_1 … Q13_9, Q14, Q16, Q17",
     "valid_with_condition (valid.csv): R12 — the lens states no quantity of its own; the quantity is the IN01/IN02 entropy decomposition; R13 Agree and Vision; R05; R06; R07", "run",
     "How much of what decision-makers answer could a segment map hold — and does that change when chance is modelled as groups cut from one sample (the null proposed on 2026-12-11) rather than groups drawn independently?",
     "Agree; Vision", "30 items × 11 non-overlapping dimensions (usable groups only): 330 cells",
     "Every Agree and Vision item in the CY01 combinations (Q8, Q9, Q10, Q12, Q13, Q14, Q16, Q17; VERBATIM stems in question_map.csv)",
     "The vendor trying to match the variety of customers with segment-level plays",
     "Share of answer entropy between groups; two nulls (subsample and independent), 999 draws per cell",
     "Whether tailoring by segment can meet what decision-makers need, or only the salesperson can",
     "inversion; translation", "the vendor's segment map vs the variety of answers within segments, Agree → Vision, against two nulls",
     "Personas and segment plays tell our salespeople what each customer needs (lexicon L01: persona; L02: personalization)",
     "Entropy from reconstructed counts; 'Don't know' counted as an answer; the lens interprets, it does not measure (R12); groups, not people",
     S + "L09_cy01_variety_subsample_null.py", outs("L20261212-09", "cells.csv", "variety.svg", "summary.csv")],
    ["L20261212-10", "holistic", "LM04 (candidate)", "Conceptually ordered meta-matrix across outputs (cross-case display)",
     "Miles, M. B., Huberman, A. M., & Saldaña, J. (2014). Qualitative Data Analysis: A Methods Sourcebook (3rd ed.). Sage, ch. 7–8",
     "cross-run (all earlier outputs via inputs/from_2026-12-11/L20261211-10_meta_matrix.csv)",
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
     S + "L10_lm04_pattern_update.py", outs("L20261212-10", "meta_matrix.csv", "meta_matrix.svg", "summary.csv")],
    ["P20261212-01", "proposal_only", "CM01", "Correspondence analysis of written codes (carried from P20261208-02)",
     "Greenacre, M. (2017). Correspondence Analysis in Practice (3rd ed.). CRC Press",
     "CM01 on written codes (abstract × best × worst)",
     "not expressible: valid.csv holds CM01 combinations for structured fields only; the engine has no CM01 text combination", "proposal_only",
     "On one map, which behaviours sit with the abstract, which with the best and which with the worst?",
     "Relationship (cross-gate)", "", "", "", "", "", "rotation", "abstract vs best vs worst (written)", "",
     "Gap: an engine entry for CM01 on written codes; today's L20261212-08 reads the same three frames person by person instead", "", ""],
    ["P20261212-02", "proposal_only", "SM05", "Response-style check (carried from P20261211-02)",
     "Baumgartner, H., & Steenkamp, J.-B. E. M. (2001). Response styles in marketing research. JMR 38(2), 143–156",
     "SM05 on grids, by respondent", "rejected (R04): needs each person's answers; the structured source holds group tables only", "proposal_only",
     "Is the concordance of group maps (PT30) and the vice presidents' lower answers (L20261212-03) a response style rather than experience?",
     "Agree → Case", "", "", "", "", "", "rotation", "groups × scales, person by person", "",
     "Without respondent-level structured data the question stays open; L20261212-03 and -07 state it as unknown", "", ""],
    ["P20261212-03", "proposal_only", "IS05", "McNemar test of two items (carried from P20261211-03)",
     "McNemar, Q. (1947). Psychometrika 12, 153–157",
     "IS05 on Q24 × Q25 contact role, paired by respondent",
     "not expressible: valid.csv holds IS05 combinations for structured fields only, all rejected (R04); the engine has no IS05 text combination", "proposal_only",
     "Do the same decision-makers name a different kind of contact for their best and their worst relationship?",
     "Relationship (cross-gate)", "", "", "", "", "", "mirror", "best ↔ worst (written, paired by respondent)", "",
     "Gap: an engine entry for paired tests on written codes; L20261212-08 uses the within-respondent pairing idea on behaviour codes", "", ""],
    ["P20261212-04", "proposal_only", "MK01", "Importance–performance analysis (carried from P20261211-04)",
     "Martilla, J. A., & James, J. C. (1977). Journal of Marketing 41(1), 77–79",
     "MK01:Q13 (valued) × Q8 (received)", "not expressible: valid.csv holds no MK01 combination (R01, R11); the 2026-12-03 review standard on valued vs received", "proposal_only",
     "Would a quadrant of what sets a meeting apart (Q13) against how often salespeople come prepared (Q8) show where vendors over- and under-deliver?",
     "Agree → Vision", "", "", "", "", "", "mirror", "valued vs received", "",
     "Today L20261212-01 takes the route the rules allow (CM04 across groups, each question on its own axis); its result (PT35) is why a quadrant would mislead", "", ""],
    ["P20261212-05", "proposal_only", "EC05", "Monetary cost of lost or stalled decisions (carried from P20261211-05)",
     "Dixon, M., & McKenna, T. (2022). The JOLT Effect. Portfolio",
     "EC05:Q15_1 … Q15_8; EC05:Q18__self_built", "needs_data (valid.csv): R09 — money figures need money data", "proposal_only",
     "What does a stalled decision cost the decision-maker and the vendor?",
     "Vision → Case", "", "", "", "", "", "translation", "Vision → Case", "",
     "Would need deal value or cost-of-delay data that this study never collected; L20261212-04 bounds the reasons instead", "", ""],
]

LM15 = {"method_id": "LM15", "discipline": "Content analysis (diversity of coded categories); ecology (diversity measurement)",
        "method": "Hill-number diversity with rarefaction",
        "question": "At equal amounts said, how many distinct behaviours (effective number) does a set of written answers name — and is one frame more varied than another?",
        "arity": "text", "formats": "derived (written codes)", "min_level": "nominal", "needs_partition": "no",
        "operation": "mirror; rotate", "needs_respondent_level": "yes (written answers only)",
        "output": "Hill numbers q = 0, 1, 2 per frame, observed and rarefied to the smallest frame's number of code mentions (999 seeded draws); Good–Turing coverage; bootstrap interval over answers (bias-shifted); codes per answer and words per answer beside them",
        "caveat": "Diversity depends on the coding frame's grain; frames written by partly the same people; written answers only, never joined to a survey share (R08); codes INFERRED",
        "citation": "Hill, M. O. (1973). Ecology 54(2), 427–432; Chao, A., Gotelli, N. J., Hsieh, T. C., et al. (2014). Ecological Monographs 84(1), 45–67; Hurlbert, S. H. (1971). Ecology 52(4), 577–586; Chao, A., & Jost, L. (2012). Ecology 93(12), 2533–2547",
        "prerequisites_testable": "(1) the code layer has a written-code combination in 06_visualization/inventory/valid.csv (QL02/MK02:CODE:<layer>); (2) unit = code mentions on codable answers (valence layer present); (3) frames compared at the same number of mentions (rarefaction); (4) resampling by answer so an answer's codes stay together; seeded; (5) no survey share used (R08); (6) no role level or stakeholder type on any respondent",
        "origin": "new (analysis lab)", "proposed_on": DATE, "first_used_by": "L20261212-06", "status": "candidate — not in method_register.csv; for Scott"}
LM16 = {"method_id": "LM16", "discipline": "Categorical data analysis (ordinal; nonparametric)",
        "method": "Ordinal dominance between groups (Agresti's ordinal superiority / Cliff's delta, Brunner–Munzel test)",
        "question": "On one ordered answer, how much more likely is a member of one group to answer higher than a member of another — using the whole order, not one cut-point or a mean?",
        "arity": "cohort", "formats": "one (ordered)", "min_level": "ordinal", "needs_partition": "yes",
        "operation": "translate; rotate", "needs_respondent_level": "no",
        "output": "δ = P(X > Y) − P(Y > X) and its parts (P greater, P less, P tie) per pair of groups; Brunner–Munzel statistic and p; BH across pairs",
        "caveat": "Counts reconstructed as round(share × n) from group tables; groups, not people; answer-style differences between groups are not separable; a count field (Q6) is read for order only",
        "citation": "Agresti, A. (1980). Biometrics 36(1), 59–67; Cliff, N. (1993). Psychological Bulletin 114(3), 494–509; Brunner, E., & Munzel, U. (2000). Biometrical Journal 42(1), 17–25",
        "prerequisites_testable": "(1) the field is one-answer with level ordinal, binned_numeric or numeric in 06_visualization/inventory/data_register.csv; (2) IS04:<field> is in valid.csv; (3) the two groups belong to one exclusive, tabulated dimension (R06); (4) both groups n >= 25 (R05); (5) non-substantive options excluded from the order; (6) BH across all pairs and fields run together",
        "origin": "new (analysis lab)", "proposed_on": DATE, "first_used_by": "L20261212-03", "status": "candidate — not in method_register.csv; for Scott"}

REUSE = {"LM04": "L20261212-10"}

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
    for new in (LM15, LM16):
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
