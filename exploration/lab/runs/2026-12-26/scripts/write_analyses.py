#!/usr/bin/env python3
"""write_analyses.py — the authored catalogue of the 2026-12-26 run: one row per analysis (and per proposal_only item), with Scott's
five-part frame (scope, items compared, vantage point, scale, stakes for the customer), the operation and the line of demarcation.
Text here is authored, not computed: it holds no result numbers (those live in each output's data file and are read by
build_report.py). Question wording quoted VERBATIM from 01_instrument_reconstruction/question_map.csv (abridged where marked).
Two new method candidates today (LM33 social-choice aggregation — Kemeny–Young consensus with a Condorcet check; LM34 compositional data
analysis of a three-part answer), appended to exploration/lab/method_candidates.csv with citations and testable prerequisites; notes the
unchanged re-use of LM04, LM06, LM30, LM31 and LM32.
Structure carried from the 2026-12-25 run (commit caab02c).
Usage: python3 -I exploration/lab/runs/2026-12-26/scripts/write_analyses.py
"""
import csv
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
ROOT = Path(__file__).resolve().parents[5]
DATE = "2026-12-26"
S = f"exploration/lab/runs/{DATE}/scripts/"
O = f"exploration/lab/runs/{DATE}/outputs/"
F = ["output_id", "lane", "method_id", "method", "citation", "combo_id", "rule_check", "status", "question", "gate", "scope", "items_compared",
     "vantage_point", "scale", "stakes_for_customer", "operation", "line_of_demarcation", "vendor_view_INFERRED", "limits", "script", "outputs"]
RECEIVE = ("Agree: Q8 'When you meet with a vendor sales person, in general how often are they prepared for the m[eeting]…' Q8_1 … Q8_7; Q9 '…meetings with sales people are "
           "valuable…'; Q10 '…how often do you accept follow-on meetings?'; Vision: Q12_1 … Q12_9 (vendor material); Q14 '…how would you characterize their agenda…'; Q16 '…choose a "
           "vendor who has worked with you to turn a vision into a clear path to value?'; Case: Q18 '…which of the following best describe how well [the materials]…' (VERBATIM, abridged)")
Q13 = ("Q13 'How important and differentiating are the following for a meeting with a vendor sales person?' Q13_1 'Is structured as a conversation, not a PowerPoint presentation.'; "
       "Q13_2 'Is well structured and to the point.'; Q13_3 'Addresses not only their product, but my business problems.'; Q13_4 'Leaves me with new knowledge about my industry or "
       "business.'; Q13_5 'Teaches me a new way of approaching my problems.'; Q13_6 'Provides insights outside the scope of their products and services that help me solve my problem.'; "
       "Q13_7 'The information is what I was looking for at that point in time.'; Q13_8 'Changes my mind or teaches me.'; Q13_9 'Provides me with a new or better way to approach my "
       "problem.' — 'Not important' / 'Important, but not a differentiator' / 'Important, and a differentiator' (VERBATIM)")
SIGNALS = ("Q8_1 'Knowledgeable about their company and products' … Q8_3 'Knowledgeable about my specific business'; Q8_5 'Understands my issues and where they can help'; Q11 'What "
           "would you consider a valuable meeting with a vendor sales person?' Q11_1 'The meeting helps me think about how to solve a business problem.'; Q11_3 'The sales person clearly "
           "shows they understand my business issues…'; Q11_4 'The sales person shares insights with me that I did not consider before.'; Q11_6 'The presentation or demo was compelling.'; "
           "Q13_1 … Q13_9 (as above); Q14 options 1 'They only want to tell me about their products and services…' … 5 'They are genuinely interested in partnering with us…' (VERBATIM, "
           "abridged); vendor terms from asymmetry_lexicon.csv (L02, L11, L12, L13, L14, L15)")
SPECIFY = ("'Other (Please specify)' answers to Q1 'What qualities make a vendor a strategic, value-added provider?', Q7 'For what reasons do you to take an appointment?', Q8, Q12, Q13, "
           "Q15 'Think of a situation where you were initially interested in what a vendor was talking to you about, but you ch[ose not to proceed]…', Q18 and Q19 'How important are the "
           "following attributes for shaping a vision into a clear program plan?' (VERBATIM, abridged)")
DOOR = ("Q3 'How likely are you to respond to each method of being contacted by a vendor sales person?' — Phone, Voicemail, Email, LinkedIn, Twitter, Letter/mail; Q4 'How often do you "
        "initiate a meeting after the following types of referrals?' — from a colleague in the company, outside of the company, a subordinate, a superior; Q5 '…what percentage of the "
        "requests to meet with you are screened out by a staff member…'; later: Q8_3, Q9, Q12_5, Q14, Q18 as on 2026-12-24 (VERBATIM, abridged)")
RANKS = ("Q1 'What qualities make a vendor a strategic, value-added provider?' (10 qualities); Q7 'For what reasons do you to take an appointment?' (7); Q8 (7, 'Frequently'); Q11 'What "
         "would you consider a valuable meeting…' (6); Q13 (9, 'Important, and a differentiator'); Q15 (6 reasons a purchase stalled); Q19 'How important are the following attributes "
         "for shaping a vision into a clear program plan?' (5, 'Very important') (VERBATIM, abridged)")
SCA = ("Simonsohn, U., Simmons, J. P., & Nelson, L. D. (2020). Specification curve analysis. Nature Human Behaviour 4, 1208–1214; Steegen, S., Tuerlinckx, F., Gelman, A., & "
       "Vanpaemel, W. (2016). Increasing transparency through a multiverse analysis. Perspectives on Psychological Science 11(5), 702–712; Benjamini, Y., & Hochberg, Y. (1995). JRSS B 57(1), 289–300")
CA_TREND = ("Cochran, W. G. (1954). Some methods for strengthening the common χ² tests. Biometrics 10(4), 417–451; Armitage, P. (1955). Tests for linear trends in proportions and "
            "frequencies. Biometrics 11(3), 375–386; Kass, R. E., & Raftery, A. E. (1995). Bayes factors. JASA 90(430), 773–795 (LM31 beside it)")
CODA = ("Aitchison, J. (1986). The Statistical Analysis of Compositional Data. Chapman & Hall; Egozcue, J. J., Pawlowsky-Glahn, V., Mateu-Figueras, G., & Barceló-Vidal, C. (2003). "
        "Isometric logratio transformations for compositional data analysis. Mathematical Geology 35(3), 279–300; Martín-Fernández, J. A., Barceló-Vidal, C., & Pawlowsky-Glahn, V. "
        "(2003). Dealing with zeros and missing values in compositional data sets using nonparametric imputation. Mathematical Geology 35(3), 253–278")
SOCIAL = ("Kemeny, J. G. (1959). Mathematics without numbers. Daedalus 88(4), 577–591; Young, H. P., & Levenglick, A. (1978). A consistent extension of Condorcet's election principle. "
          "SIAM Journal on Applied Mathematics 35(2), 285–300; Condorcet, M. de (1785). Essai sur l'application de l'analyse à la probabilité des décisions rendues à la pluralité des "
          "voix. Paris; Arrow, K. J. (1951). Social Choice and Individual Values. Wiley; Efron, B., & Tibshirani, R. J. (1993). An Introduction to the Bootstrap. Chapman & Hall")
HASSE = ("Brüggemann, R., & Patil, G. P. (2011). Ranking and Prioritization for Multi-indicator Systems: Introduction to Partial Order Applications. Springer; Brüggemann, R., "
         "Halfon, E., Welzl, G., Voigt, K., & Steinberg, C. E. W. (2001). Journal of Chemical Information and Computer Sciences 41(4), 918–925")
NS01C = ("Freeman, L. C. (1977). A set of measures of centrality based on betweenness. Sociometry 40(1), 35–41; Brandes, U. (2001). A faster algorithm for betweenness centrality. "
         "Journal of Mathematical Sociology 25(2), 163–177 (register NS01); Strona, G., Nappo, D., Boccacci, F., Fattorini, S., & San-Miguel-Ayanz, J. (2014). Nature Communications 5, 4114")
MILES = "Miles, M. B., Huberman, A. M., & Saldaña, J. (2014). Qualitative Data Analysis: A Methods Sourcebook (3rd ed.). SAGE, ch. 7–8"


def outs(oid, *names):
    return "; ".join(O + f"{oid}_{n}" for n in names)


ROWS = [
    ["L20261226-01", "analytical", "LM32", "Specification curve (multiverse analysis), rotated into each function: does 'the worse experience sits in the middle of the hierarchy' hold among business and among IT decision-makers separately?",
     SCA, "IS03:<item> for the 21 receiving items (listed in the data file)",
     "method candidate LM32 (E7), used again unchanged: every specification an engine-valid IS03 combination (one binary share of one item, R01); levels of one non-overlapping dimension inside each function (D-LEVEL-BUS, D-LEVEL-IT; R06); compared groups n >= 30 (R05) — business C-level (18) and IT vice presidents (12) shown in the bases only; levels summed within one item only (R01)",
     "run", "PT95 reads the worse experience in the middle of the hierarchy on the combined level line, where IT and business decision-makers are mixed. Rotated into each function: does the middle still receive the worse experience, and is it the same level?",
     "Agree; Vision; Case", "Business: Manager 30, Director 81, Vice president 30; IT: Manager 44, Director 70, C-level 34 (the two smaller levels shown only)", RECEIVE,
     "Each level inside its own function, against the other usable levels of that function", "Difference of shares focal − comparator per reading, 95% Wald CI; share of readings on the worse side; BH within focal level",
     "Whether the decision-maker in the middle of the hierarchy is the one a vendor's process serves least — and whether that is a title or a position",
     "rotation", "role level inside stakeholder type (business | IT), from the meeting to the case",
     "Seniority sorts the experience: executives get the polished treatment, and the further down the org chart, the less tailored the engagement (lexicon L01: persona; L02: message fit)",
     "No joint test (specifications share respondents; R04); the 42 readings and their orientation carried from 2026-12-25 (INFERRED); n 30 makes single readings noisy; groups, not people (R07)",
     S + "L01_lm32_specification_curve_inside_each_function.py", outs("L20261226-01", "specs.csv", "curves.csv", "curve.svg", "summary.csv")],
    ["L20261226-02", "analytical", "LM06; LM31", "Cochran–Armitage trend with the reading fixed in advance: as the customer's company grows, is the business problem in the room more often what sets a vendor apart — and do the teaching items stay flat?",
     CA_TREND, "IS03:Q13_k for k = 1 … 9 (listed in the data file)",
     "method candidate LM06 (E7), used again unchanged, on engine-valid IS03 combinations: one binary share of one item (option 3 of Q13), one ordered non-overlapping dimension per test (R06), tested bands n >= 31 (R05; four revenue bands below 25 shown only); R15 checked per test; BH across 18; LM31 beside it on the largest vs smallest band",
     "run", "PT94 rests on a reading added after the first run of L20261225-03. With the binary reading (differentiator or not) fixed before results and Q13_3 named the primary test, does the business problem in the room rise with company size — and the teaching items not?",
     "Vision (Q13 asked of the meeting)", "Employees 1–4,999 (96) < 5,000–19,999 (94) < 20,000+ (129); revenue $750–999.9M (31) < $1–4.9B (79) < $5–9.9B (37) < $10B+ (117)", Q13,
     "The vendor's tier key (company size, revenue) as an ordered line", "Share 'Important, and a differentiator' per band, Wilson 95%; Cochran–Armitage z with departure from trend; BH across 18; Bayes factors under two priors",
     "Whether larger customers want more of their own business in the meeting — and not more teaching",
     "rotation", "company size: employees ↔ revenue (the same item along two ordered lines)",
     "Enterprise accounts want thought leadership: the insight-led, teaching pitch is for the big logos (lexicon L13: insight selling; thought leadership)",
     "Counts reconstructed from rounded shares; the primary test is p 0.011 before correction (named in advance), BH across 18 is reported beside it; revenue and employees are two readings of size, not two independent replications; groups, not people (R07)",
     S + "L02_lm06_size_and_the_business_in_the_room_fixed_reading.py", outs("L20261226-02", "bands.csv", "trends.csv", "trend.svg", "summary.csv")],
    ["L20261226-03", "analytical", "LM34", "Compositional data analysis of a three-part answer (new): which qualities of a meeting are table stakes and which set a vendor apart — and which kinds of decision-maker split differently?",
     CODA, "DS01:Q13_k and IS04:Q13_k for k = 1 … 9",
     "method candidate LM34, new today (E7), on engine-valid DS01 (distribution) and IS04 (homogeneity) combinations: one item's own three options, which add to 100% (R03); one question, one scale, one base (R01, R11); 39 groups n >= 25 (R05); groups overlap across dimensions, so only BH across the whole set of 351 cells is reported",
     "run", "Q13 asks importance and differentiation in one answer. Mirrored inside that answer: for each quality, how do decision-makers split between not important, important but expected, and important and setting a vendor apart — read as one composition, not three shares?",
     "Vision (Q13 asked of the meeting)", "All 319 (nine items); then each of the 39 groups against all 319", Q13,
     "The decision-maker's own split between 'expected' and 'sets a vendor apart'", "Isometric log-ratio balances ln(D/I) and ln(√(I·D)/N) with bootstrap 95% intervals; Aitchison distance against multinomial draws; BH across 351",
     "Whether what a vendor leads with is what the customer already takes for granted",
     "mirror", "important ↔ differentiator (within one answer of one question)",
     "Lead with what customers say is important — a conversational, insight-led meeting is our differentiator (lexicon L12: pitch; L13: insight selling)",
     "Classes fixed before results (INFERRED); counts reconstructed from rounded shares; zero replacement matters only for small groups; the multinomial null ignores that each group is part of the 319 (conservative); groups, not people (R07)",
     S + "L03_lm34_table_stakes_or_differentiator_compositions.py", outs("L20261226-03", "items.csv", "groups.csv", "compositions.svg", "summary.csv")],
    ["L20261226-04", "analytical", "EC04; DS07", "Signalling (interpretive lens) with the vendor's own vocabulary as the classes: do decision-makers value and receive what the vendor names as its performance, as work on the customer — or what the vendor has no word for?",
     "Spence, M. (1973). Job market signaling. Quarterly Journal of Economics 87(3), 355–374; Connelly, B. L., Certo, S. T., Ireland, R. D., & Reutzel, C. R. (2011). Signaling theory: a review and assessment. Journal of Management 37(1), 39–67 (register EC04); Agresti, A. (2013). Categorical Data Analysis (3rd ed.). Wiley (register DS07)",
     "EC04:Q8_k; EC04:Q11_k; DS01:Q13_k; DS01:Q14; DS07 pairs (listed in the data files)",
     "valid_with_condition (valid.csv): EC04 lens on Q8 and Q11 only (R13: the lens speaks to Baseline and Agree; Q13 and Q14 are Vision in the data register, so they are classed and shown beside with DS01 / DS07, without the lens); items of one question at a time (R01); the lens states no quantity of its own (R12); classes from asymmetry_lexicon.csv citations, fixed before results (INFERRED); pairs within one question with the worst-case standard error (DS07); all 319 (no groups compared)",
     "run", "L20261225-04 read the meeting as signals with classes authored by the lab. Inverted with the vendor's own words as the classes: which of its named moves do decision-makers value and receive — and where does the vendor's vocabulary fall silent?",
     "Agree; Vision", "All 319", SIGNALS,
     "The vendor's names for its own moves, against the decision-makers' answers to the same items", "Share per item (Q8 'Frequently'; Q11 selected; Q13 'a differentiator'; Q14 option share); class means within one question; worst-case bound on cross-class pairs",
     "Whether the vendor has words for what decision-makers want from it",
     "inversion", "vendor vocabulary ↔ decision-maker answers (valued and received), at the meeting",
     "Our playbook names what matters: account research before the call, a compelling pitch and demo, insight that challenges the customer (lexicon L11, L12, L13)",
     "The classes depend on which items the lexicon cites (authored in P1.S10a, INFERRED); 'unnamed' is a coverage class, not a kind of signal; counts reconstructed from rounded shares; nothing joined within a person (R04)",
     S + "L04_ec04_signals_in_the_vendors_own_words.py", outs("L20261226-04", "items.csv", "pairs.csv", "signals.svg", "summary.csv")],
    ["L20261226-05", "analytical", "QL01", "Qualitative content analysis of the 'please specify' answers: where the questionnaire's option list ran out, what did decision-makers add — and at which gate?",
     "Mayring, P. (2000). Qualitative content analysis. Forum: Qualitative Social Research 1(2); Mayring, P. (2014). Qualitative Content Analysis. Klagenfurt; Krippendorff, K. (2004). Content Analysis (2nd ed.). SAGE (register QL01)",
     "QL01:CODE:lexicon; QL01:CODE:behaviour; QL01:CODE:gate",
     "valid (valid.csv): QL01 on Phase 5 code layers; unit answers; written answers beside the structured options are colour for any structured pattern (R08: never on one axis with survey shares); classes by a rule fixed before results, with stem citations added after the first run (stated)",
     "run", "Every closed list is a vantage point. Inverted: in the one place decision-makers wrote past the questionnaire's options, did they restate what they were offered, reach for another question's concept, or name something no question asks?",
     "Baseline; Access; Agree; Vision; Case", "76 'please specify' answers from 46 decision-makers (39 codable, 29 decision-makers)", SPECIFY,
     "The decision-maker's own words where the instrument's list stopped", "Answers per class (restates / extends / moves / unnamed / not codable); gate of the question vs gate of the answer",
     "Whether the questions a vendor asks leave room for what decides the customer",
     "inversion", "structured ↔ written ('please specify' beside the closed options), across the gates",
     "If we ask the right questions we will hear the real reasons — the options cover it (lexicon L23: closed-lost; L24: lost to competitor)",
     "Few codable answers; codes INFERRED (Phase 5, reliability in consistency_report.md); the classes rest on the lexicon's citations; no test; respondents counted by respid only",
     S + "L05_ql01_where_the_option_list_runs_out.py", outs("L20261226-05", "answers.csv", "by_question.csv", "escape.svg", "summary.csv")],
    ["L20261226-06", "holistic", "LM30", "Partial order (Hasse diagram technique), unchanged, with every door indicator: is there any order of who is easier to reach at the door — and does it line up with the meeting to the case?",
     HASSE, "IS03:<item> for the 16 indicators (listed in the data file)",
     "method candidate LM30 (E7), used again unchanged: every indicator an engine-valid IS03 combination (one share of one item; never added across, R01, R03); 39 groups n >= 25 (R05); restricted permutation null within dimension (groups of different dimensions share respondents); the channels × later agreement was added after the first run (stated)",
     "run", "PT92's order of who is better served stopped at the door when three door indicators were added. With every Access indicator — six channels, four referral sources, the screen — is there an order at the door at all, and is it the order from the meeting to the case?",
     "Access → Agree → Vision → Case", "The 39 groups of the 11 exclusive tabulated dimensions", DOOR,
     "Every kind of decision-maker at once, ordered by how open the door is and by how well they are served later", "Comparable pairs against a within-dimension permutation null (9,999); concordant and discordant pairs between orders",
     "Whether the decision-makers a vendor can reach are the ones its process then serves",
     "translation", "along the gates Access → Case, across all 39 groups (order topology)",
     "Some segments are just hard to reach — that is a channel problem: find the right channel for each persona (lexicon L05: prospecting; outbound; cadence)",
     "Orientation of indicators INFERRED; with more indicators fewer pairs are comparable by construction (the null carries the same number); the channels agreement was read after seeing the fixed result; groups, not people (R07)",
     S + "L06_lm30_hasse_every_door.py", outs("L20261226-06", "groups.csv", "orders.csv", "door.svg", "summary.csv")],
    ["L20261226-07", "holistic", "LM33", "Social-choice aggregation of group rankings (new): when every kind of decision-maker ranks a question's options its own way, does the average customer's ranking stand for them?",
     SOCIAL, "DS06:<question set> for Q1, Q7, Q8, Q11, Q13, Q15, Q19 (listed in the data file)",
     "method candidate LM33, new today (E7), on engine-valid DS06 combinations (ranks inside one question only, R01); voters = the 39 groups n >= 25 (R05), every respondent once per dimension; parametric bootstrap null with items drawn independently (R04: no joint draw possible)",
     "run", "A vendor plans for the average customer. Rotating every segment into the place of the average: do the segments' orders of priorities aggregate to the all-319 order, without cycles — and do they sit farther from it than sampling alone would put them?",
     "Baseline; Access; Agree; Vision; Case", "The 39 groups as voters, on seven questions", RANKS,
     "Every segment's priority order, against the average customer's", "Pairwise majority, Condorcet winner, 3-cycles; exact Kemeny–Young consensus; Kendall distance to the all-319 order against 999 binomial redraws",
     "Whether 'the customer' a vendor builds for exists for the customers' own priorities",
     "rotation", "every segment line at once: segment orders ↔ the average order",
     "One size does not fit all: every persona has its own priorities, so build a playbook per persona (lexicon L01: persona; L02: personalization)",
     "Items drawn independently in the null although answers within a person go together; groups overlap across dimensions and are parts of the 319; a shared order says nothing about shares; groups, not people (R07)",
     S + "L07_lm33_is_there_an_average_customer.py", outs("L20261226-07", "questions.csv", "groups.csv", "majority.csv", "consensus.svg", "summary.csv")],
    ["L20261226-08", "holistic", "NS01", "Thread network centrality on the lab's own readings: which questions broker the lab's picture of the customer — the ones the designer made central, and beyond their number of readings?",
     NS01C, "NS01:THREAD-GRAPH",
     "valid (valid.csv): NS01 on the designer's thread graph and on the lab's readings (patterns' evidence cells, INFERRED); curveball null with fixed margins; cells spanning 8+ questions left out (as on 2026-12-11, -17, -25); no survey value used",
     "run", "Nine runs after NS01 last read the lab's readings (2026-12-17): which questions hold the readings together, are they the designer's central questions, and is any a broker beyond what its number of readings gives?",
     "all (cross-run)", "Questions Q1–Q25 in three networks: the designer's links, the lab's readings to 2026-12-17, the lab's readings to 2026-12-25", "Every SUPPORTS or ROBUSTNESS cell of the meta-matrix through 2026-12-25; the instrument's structural links (T06)",
     "The lab's own picture of the customer, against the designer's", "Weighted degree and betweenness; Spearman between networks; betweenness against 999 curveball draws, BH",
     "Which part of the customer's experience the lab's evidence keeps returning to",
     "rotation", "the designer's links ↔ the lab's readings, then ↔ now (cross-run topology)",
     "(not applicable — the lab's own evidence)",
     "Built from INFERRED pattern statements and cells; the written block links itself by construction; betweenness on a small dense graph is unstable; a reading about the lab, not about decision-makers",
     S + "L08_ns01_which_questions_broker_the_readings.py", outs("L20261226-08", "centrality.csv", "nodes_null.csv", "brokers.svg", "summary.csv")],
    ["L20261226-09", "holistic", "DS04", "Median category from the vendor's own vantage (identity): does each segment's typical decision-maker differ from the typical decision-maker of all 319 more often than sampling would make it?",
     "Stevens, S. S. (1946). On the theory of scales of measurement. Science 103(2684), 677–680; Agresti, A. (2013). Categorical Data Analysis (3rd ed.). Wiley (register DS04); Benjamini, Y., & Hochberg, Y. (1995). JRSS B 57(1), 289–300",
     "DS04:<item> for the 49 ordinal items Q2–Q19 (listed in the data file)",
     "valid (valid.csv): DS04 on fields whose level is ordinal in the data register (R02); one item at a time (R01); 39 groups n >= 25 (R05); multinomial null per cell, conservative (no finite-population correction); the total compared with its expectation, not tested (cells overlap)",
     "run", "Taken from the vendor's side, every segment has a persona — its typical answer. Read across every ordinal item and every segment at once: where does a segment's typical answer differ from everyone's, and is that more often than chance?",
     "Baseline; Access; Agree; Vision; Case", "The 39 groups × 49 ordinal items (1,911 cells)", "Every DS04 item from Q2 to Q19 (wording VERBATIM in question_map.csv)",
     "The vendor's persona: the middle answer of each segment", "Median category per cell; departures observed vs expected under multinomial draws (4,999); BH across departing cells",
     "Whether a segment persona tells a vendor anything the average does not",
     "identity", "every segment line (the vendor's personas), Baseline → Case",
     "Every persona is different: the typical IT director in a large company behaves unlike the typical business manager in a small one (lexicon L01: persona; ideal customer profile)",
     "Medians on 3–7 point scales flip easily when the all-319 cumulative share sits near 0.5 (fragility reported); groups overlap and are parts of the 319; counts reconstructed; groups, not people (R07)",
     S + "L09_ds04_the_typical_decision_maker_by_segment.py", outs("L20261226-09", "cells.csv", "items.csv", "typical.svg", "summary.csv")],
    ["L20261226-10", "holistic", "LM04", "Conceptually ordered meta-matrix across outputs (cross-case display), updated with today's cells", MILES,
     "(method candidate LM04, unchanged since 2026-12-04; cross-run)",
     "method candidate LM04 (E7): status rule fixed 2026-12-04 and unchanged; earlier cells read unchanged from the 2026-12-25 meta-matrix (checksum in inputs/inputs_manifest.csv); roles of today's cells authored before status is computed",
     "run", "After today's cells, which readings recur from another vantage point on other questions, which met a contrast, and which are new?",
     "all (cross-run)", "Every pattern and every evidence cell 2026-12-03 to today", "Patterns × outputs (roles: supports, robustness, mirror, colour, contrasts)",
     "The lab's readings across twenty-four runs", "Status per pattern by the fixed rule; tested flag reported beside status",
     "Which readings about the customer survive a change of vantage",
     "translation; rotation; inversion; mirror; identity", "every operation and line used so far (cross-run)", "(not applicable — the lab's own synthesis)",
     "Roles are authored (INFERRED); recurrence counts vantages, not people; a pattern stays INFERRED until Scott accepts it",
     S + "L10_lm04_pattern_update.py", outs("L20261226-10", "meta_matrix.csv", "meta_matrix.svg", "summary.csv")],
    # ---- proposal only
    ["P20261226-01", "proposal_only", "IS05", "McNemar test of the primary-contact role, paired by respondent: is the account manager named for the best relationship and a salesperson for the worst?",
     "McNemar, Q. (1947). Psychometrika 12, 153–157 (register)",
     "—", "not expressible (engine gap, carried from P20261208-01): the contact-role extraction (05_open_ended/index/contact_roles.csv, Phase 5 M12) is not a field of 06_visualization/inventory/data_register.csv",
     "proposal_only", "PT86 and PT90 read the person who carries the relationship as what decision-makers remember; which role that person holds, best against worst, is extracted but not registered.",
     "Relationship (written)", "—", "—", "—", "—", "—", "mirror", "—", "—", "Adding the contact-role field to the data register would let the engine pass it", "", ""],
    ["P20261226-02", "proposal_only", "LM33", "Kemeny consensus of respondents' own rankings: does any decision-maker hold the average customer's order of priorities?",
     "Kemeny (1959); Young & Levenglick (1978) (method candidate LM33, new today)",
     "—", "not expressible: each respondent's full ranking of a question's options needs respondent-level structured answers (R04); the source holds group tables only",
     "proposal_only", "L20261226-07 shows the segments' orders aggregate cleanly to the average; whether individual decision-makers hold that order — or the average is an order no one holds — needs each person's answers.",
     "Baseline → Case", "—", "—", "—", "—", "—", "identity", "—", "—", "Needs respondent-level structured answers (reserved slots in the schema, ADR-009)", "", ""],
    ["P20261226-03", "proposal_only", "CM04", "Correlation across groups between accepting follow-on meetings (Q10) and choosing the vendor who turned a vision into a path (Q16): translation from Agree to Vision",
     "Robinson, W. S. (1950). American Sociological Review 15(3), 351–357; Agresti (2013) (register CM04)",
     "—", "not expressible: Q10 and Q16 have no top-box field in the data register, so valid.csv holds no CM04 combination pairing them (engine gap carried since 2026-12-10)",
     "proposal_only", "Do the kinds of decision-maker who more often accept a second meeting more often choose the vendor who shaped the vision with them? (ecological, R07)",
     "Agree → Vision", "—", "—", "—", "—", "—", "translation", "—", "—", "Top-box fields for Q9, Q10, Q16, Q19 would let the engine pass it; would describe groups only", "", ""],
]

REUSE = {"LM04": ("L20261226-10", "used again unchanged by"), "LM06": ("L20261226-02", "used again unchanged by"), "LM30": ("L20261226-06", "used again unchanged, with every door indicator, by"),
         "LM31": ("L20261226-02", "used again unchanged by"), "LM32": ("L20261226-01", "used again unchanged, rotated into each function, by")}
NEW = [
    {"method_id": "LM33", "discipline": "Social choice theory (preference aggregation)", "method": "Kemeny–Young consensus of group rankings with a Condorcet check and a parametric bootstrap null",
     "question": "When each group ranks a question's options in its own order, does the all-respondent order stand for them — is there a Condorcet winner, are there majority cycles, and do the groups' orders sit farther from the average than sampling would put them?",
     "arity": "set × cohorts", "formats": "several;grid", "min_level": "binary", "needs_partition": "no", "operation": "aggregate", "needs_respondent_level": "no",
     "output": "Pairwise majority matrix; Condorcet winner and loser; number of 3-cycles; exact Kemeny–Young consensus order and its Kendall distance from the all-respondent order; each group's Kendall distance from the all-respondent order against a binomial redraw null",
     "caveat": "Groups are voters, not people: a shared group order says nothing about whether any respondent holds it (R04); groups overlap across dimensions and are parts of the whole; the null draws items independently although answers within a person go together; describes groups, not people (R07)",
     "citation": SOCIAL,
     "prerequisites_testable": "(1) all items belong to one question with one stem, scale and base (R01, R11), from an engine-valid DS06 combination; (2) at least 4 items; (3) voters are published groups with n >= 25 (R05); (4) one share per item per group (several-answer share or one fixed category of a grid); (5) the null, its seed and number of draws stated before results",
     "origin": "new (analysis lab)", "proposed_on": DATE, "first_used_by": "L20261226-07", "status": "candidate — not in method_register.csv; for Scott"},
    {"method_id": "LM34", "discipline": "Compositional data analysis (statistics)", "method": "Log-ratio (Aitchison) analysis of a three-part answer: isometric log-ratio balances, ternary display and Aitchison distance against a multinomial null",
     "question": "When one answer splits into parts that add to one (e.g. not important / important / important and a differentiator), where does each item sit as a composition, and which groups split differently from all respondents?",
     "arity": "one × cohorts", "formats": "grid;one", "min_level": "ordinal", "needs_partition": "yes", "operation": "describe; compare", "needs_respondent_level": "no",
     "output": "Per item: the composition, ilr balances with bootstrap 95% intervals and a class fixed before results; per group × item: Aitchison distance from the all-respondent composition, multinomial null p, BH",
     "caveat": "Zeros must be replaced before log-ratios (multiplicative replacement, stated); balances are defined by the analyst's partition of the parts (stated before results); the multinomial null ignores that each group is part of the whole (conservative); groups overlap across dimensions; describes groups, not people (R07)",
     "citation": CODA,
     "prerequisites_testable": "(1) the parts are the options of one rating row or one-answer item that add to 100% (R03), from an engine-valid DS01 or IS04 combination; (2) three or more parts; (3) one question, one scale, one base (R01, R11); (4) groups n >= 25 (R05); (5) zero replacement, balance partition, classes and null stated before results",
     "origin": "new (analysis lab)", "proposed_on": DATE, "first_used_by": "L20261226-03", "status": "candidate — not in method_register.csv; for Scott"},
]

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
    ids = {n["method_id"] for n in NEW}
    rows = [r for r in rows if r["method_id"] not in ids] + NEW
    for r in rows:
        if r["method_id"] in REUSE:
            oid, phrase = REUSE[r["method_id"]]
            base = r["status"].split(f"; {phrase} {oid}")[0]
            r["status"] = base + f"; {phrase} {oid} ({DATE})"
    with open(mc, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
