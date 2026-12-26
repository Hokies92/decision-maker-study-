#!/usr/bin/env python3
"""write_analyses.py — the authored catalogue of the 2026-12-25 run: one row per analysis (and per proposal_only item), with Scott's
five-part frame (scope, items compared, vantage point, scale, stakes for the customer), the operation and the line of demarcation.
Text here is authored, not computed: it holds no result numbers (those live in each output's data file and are read by
build_report.py). Question wording quoted VERBATIM from 01_instrument_reconstruction/question_map.csv (abridged where marked).
Two new method candidates today (LM31 Bayes factor for equality of two shares; LM32 specification curve / multiverse analysis), appended
to exploration/lab/method_candidates.csv with citations and testable prerequisites; notes the unchanged re-use of LM04, LM22 and LM30.
Structure carried from the 2026-12-24 run (commit 342eed4).
Usage: python3 -I exploration/lab/runs/2026-12-25/scripts/write_analyses.py
"""
import csv
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
ROOT = Path(__file__).resolve().parents[5]
DATE = "2026-12-25"
S = f"exploration/lab/runs/{DATE}/scripts/"
O = f"exploration/lab/runs/{DATE}/outputs/"
F = ["output_id", "lane", "method_id", "method", "citation", "combo_id", "rule_check", "status", "question", "gate", "scope", "items_compared",
     "vantage_point", "scale", "stakes_for_customer", "operation", "line_of_demarcation", "vendor_view_INFERRED", "limits", "script", "outputs"]
Q8 = ("Q8 'When you meet with a vendor sales person, in general how often are they prepared for the m[eeting]…' Q8_1 'Knowledgeable about their company and products' … "
      "Q8_3 'Knowledgeable about my specific business'; Q8_4 'Can relate to my role and responsibilities in the organization'; Q8_5 'Understands my issues and where they can help'; "
      "Q8_6 'Prepared for the questions that I ask'; Q8_7 'Has relevant examples or case studies to share with me' (VERBATIM, abridged)")
Q11 = ("Q11 'What would you consider a valuable meeting with a vendor sales person?' Q11_1 'The meeting helps me think about how to solve a business problem.' … Q11_3 'The sales "
       "person clearly shows they understand my business issues and can clearly articula[te]…'; Q11_6 'The presentation or demo was compelling.' (VERBATIM, abridged)")
Q13 = ("Q13 'How important and differentiating are the following for a meeting with a vendor sales person?' Q13_1 'Is structured as a conversation, not a PowerPoint presentation.' … "
       "Q13_3 'Addresses not only their product, but my business problems.'; Q13_5 'Teaches me a new way of approaching my problems.'; Q13_8 'Changes my mind or teaches me.' "
       "('Not important' / 'Important, but not a differentiator' / 'Important, and a differentiator') (VERBATIM, abridged)")
DOOR = ("Door (Access): Q3_3 'How likely are you to respond to each method of being contacted…' — 'Email'; Q4_1 'How often do you initiate a meeting after the following types of "
        "referrals?' — 'Referral from a colleague in the company'; Q5 'what percentage of the requests to meet with you are screened out by a staff member…' Later: Q8_3, Q9, Q12_5, Q14, Q18 "
        "as on 2026-12-24 (VERBATIM, abridged)")
BF = ("Kass, R. E., & Raftery, A. E. (1995). Bayes factors. Journal of the American Statistical Association 90(430), 773–795; Gunel, E., & Dickey, J. (1974). Bayes factors for "
      "independence in contingency tables. Biometrika 61(3), 545–557; Jamil, T., Ly, A., Morey, R. D., Love, J., Marsman, M., & Wagenmakers, E.-J. (2017). Default 'Gunel and Dickey' "
      "Bayes factors for contingency tables. Behavior Research Methods 49, 638–652; Lindley, D. V. (1957). A statistical paradox. Biometrika 44(1–2), 187–192")
SCA = ("Simonsohn, U., Simmons, J. P., & Nelson, L. D. (2020). Specification curve analysis. Nature Human Behaviour 4, 1208–1214; Steegen, S., Tuerlinckx, F., Gelman, A., & "
       "Vanpaemel, W. (2016). Increasing transparency through a multiverse analysis. Perspectives on Psychological Science 11(5), 702–712; Benjamini, Y., & Hochberg, Y. (1995). JRSS B 57(1), 289–300")
HASSE = ("Brüggemann, R., & Patil, G. P. (2011). Ranking and Prioritization for Multi-indicator Systems: Introduction to Partial Order Applications. Springer; Brüggemann, R., "
         "Halfon, E., Welzl, G., Voigt, K., & Steinberg, C. E. W. (2001). Journal of Chemical Information and Computer Sciences 41(4), 918–925")
LM22C = ("Gail, M. H., Mark, S. D., Carroll, R. J., Green, S. B., & Pee, D. (1996). Statistics in Medicine 15(11), 1069–1092; Anderson, M. J., & ter Braak, C. J. F. (2003). "
         "J. Statist. Comput. Simul. 73(2), 85–113; Good, P. (2005). Permutation, Parametric and Bootstrap Tests of Hypotheses (3rd ed.). Springer")
MILES = "Miles, M. B., Huberman, A. M., & Saldaña, J. (2014). Qualitative Data Analysis: A Methods Sourcebook (3rd ed.). SAGE, ch. 7–8"


def outs(oid, *names):
    return "; ".join(O + f"{oid}_{n}" for n in names)


ROWS = [
    ["L20261225-01", "analytical", "DS06; IS01", "Rank items within one question, with intervals: what vice presidents receive in a meeting (Q8), set beside what they say makes a meeting valuable (Q11)",
     "Agresti, A. (2013). Categorical Data Analysis (3rd ed.). Wiley (register DS06); Wilson, E. B. (1927). Probable inference, the law of succession, and statistical inference. JASA 22, 209–212 (register IS01); Newcombe, R. G. (1998). Statistics in Medicine 17, 873–890 (register IS03); Benjamini, Y., & Hochberg, Y. (1995). JRSS B 57(1), 289–300",
     "IS03:Q8_k for k = 1 … 7; IS01:Q11_k for k = 1 … 6 (listed in the data file)",
     "valid (valid.csv): DS06 ranks inside one question only; IS01 Wilson intervals; IS03 on each Q8 item (BH across 7); one non-overlapping dimension (R06); vice president n 42 (R05); other three levels summed within one item only (R01); Q8 and Q11 on separate panels, joined by concept letters authored before reading, never subtracted (R01, R11)",
     "run", "PT88 reads that vice presidents want the meeting every level wants; PT39 that they receive less past the meeting. Mirrored across valued ↔ received: what do vice presidents receive item by item, set beside what they value most — each ranked inside its own question?",
     "Agree", "Vice president (42) against Manager + Director + C-level (277), combined level", Q8 + "; " + Q11,
     "Vice presidents, beside the other levels, on what they want from a meeting and what they get", "Share 'Frequently' (Q8) and share selecting (Q11); Wilson 95%; rank inside each question; worst-case bound for robust steps; IS03 two-sided p, BH across 7",
     "Whether the vice president's gap is a different meeting or less of the same meeting",
     "mirror", "valued ↔ received (Q11 beside Q8), vice presidents against the other levels",
     "Senior buyers need a more polished, executive pitch: lead with the company story and proof (lexicon L02: message fit; L16: content)",
     "Counts reconstructed from rounded shares; ranks compared across questions by concept only (INFERRED links); n 42 makes robust steps rare; groups, not people (R07)",
     S + "L01_ds06_is01_what_vice_presidents_get_beside_what_they_want.py", outs("L20261225-01", "items.csv", "mirror.svg", "summary.csv")],
    ["L20261225-02", "analytical", "LM31", "Bayes factor for equality of two shares (new): read without a margin, do the published group sizes give evidence that kinds of decision-maker answer alike?",
     BF, "IS03:<item> for the 65 items of L20261224-04 (listed in the data file)",
     "method candidate LM31, new today (E7): each comparison is the engine-valid IS03 combination of L20261224-04 (one binary share of one item, two non-overlapping groups of one dimension, R06), both n >= 25 (R05); comparisons read unchanged from yesterday's data file (checksum in inputs/inputs_manifest.csv); priors and classes fixed in advance",
     "run", "PT89 reads the lab's sameness readings as silence, at a ±0.10 margin the lab chose. Rotated through another inferential vantage that needs no margin: does each comparison give evidence for one common share, for two, or for neither?",
     "Access; Agree; Vision; Case", "The 3,705 comparisons of L20261224-04: 57 pairs of groups inside 11 lines × 65 items",
     "Q3, Q4, Q7 (Access); Q8, Q9, Q10, Q11 (Agree); Q12, Q13, Q14, Q15, Q16, Q17 (Vision); Q18, Q19 (Case) — one binary reading per item, fixed on 2026-12-24 (wording VERBATIM in question_map.csv)",
     "Every segment line the vendor uses, read as evidence for sameness rather than as a test of difference", "BF01 (one common share vs two) under Beta(1, 1) and Beta(½, ½); classes ≥ 3 / ≤ 1/3 / between; strong ≥ 10 / ≤ 1/10",
     "Whether 'all customers are alike past the meeting' is supported, contradicted or unknowable from these tables",
     "rotation", "frequentist margin ↔ Bayesian evidence, on every line of demarcation at once (Access → Case)",
     "Our segments are real: tier, vertical and persona each need their own motion (lexicon L01: who the right people are; L02: message fit)",
     "Diffuse priors lean toward 'the same' as n grows (Lindley 1957), so classes depend on the prior; no correction (Bayes factors are not p-values); counts reconstructed; groups, not people (R07)",
     S + "L02_lm31_bayes_factor_is_the_same_the_same.py", outs("L20261225-02", "pairs.csv", "by_gate_line.csv", "bayes.svg", "summary.csv")],
    ["L20261225-03", "analytical", "DC02", "Stated importance of attributes from the vendor's own vantage (identity): does the tier key — company size — predict what decision-makers call a differentiator in a meeting?",
     "Keeney, R. L., & Raiffa, H. (1976). Decisions with Multiple Objectives. Wiley (register DC02); Agresti, A. (2013). Categorical Data Analysis (3rd ed.). Wiley, ch. 3 (register IS04); Cohen, J. (1988). Statistical Power Analysis for the Behavioral Sciences (2nd ed.). Erlbaum; Benjamini, Y., & Hochberg, Y. (1995). JRSS B 57(1), 289–300",
     "DC02:Q13_1+Q13_2+Q13_3+Q13_4+Q13_5+Q13_6+Q13_7+Q13_8+Q13_9",
     "valid (valid.csv): DC02 on the Q13 importance scale (R14); one item per IS04 test (R01); non-overlapping bands of one dimension (R06); revenue bands below 25 shown only (R05); every expected count >= 5 or not reported (R15); predictions (INFERRED) fixed before reading; BH across reported tests",
     "run", "Taken from the vendor's side (identity): tier playbooks reserve the insight-led, teaching motion for the enterprise and give smaller accounts the efficient, structured pitch. If the tier key is the right lens at the meeting, teaching items become differentiators more often with company size, structure and timing less often.",
     "Agree", "Company employees (96 / 94 / 129); robustness: revenue bands n >= 25 (31 / 79 / 37 / 117)", Q13,
     "The vendor's tier map, held up to what decision-makers call a differentiator", "Shares of the three answers; IS04 chi-square, Cramér's V, detectable w; BH; verdict per prediction",
     "Whether the meeting a vendor brings should follow the account tier or the customer's problem",
     "identity", "the vendor's tier key (company size), at the meeting (Agree)",
     "Enterprise accounts get the insight-led motion; mid-market gets the efficient pitch (lexicon L01: target account; L03: differentiation)",
     "Predictions are the lab's reading of the vendor's frame (INFERRED); R15 leaves most three-answer tables unreported (few say 'Not important'); the binary reading was added after the first run (exploratory); counts reconstructed; groups, not people (R07)",
     S + "L03_dc02_tiers_and_the_meeting.py", outs("L20261225-03", "tests.csv", "shares.csv", "tiers.svg", "summary.csv")],
    ["L20261225-04", "analytical", "EC04", "Signalling (interpretive lens): in the meeting, do decision-makers value the signals that cost a salesperson work on this customer — and are those the signals salespeople bring?",
     "Spence, M. (1973). Job market signaling. Quarterly Journal of Economics 87(3), 355–374 (register EC04); Newcombe, R. G. (1998). Statistics in Medicine 17, 873–890 (register IS03); Connelly, B. L., Certo, S. T., Ireland, R. D., & Reutzel, C. R. (2011). Signaling theory: a review and assessment. Journal of Management 37(1), 39–67",
     "EC04:Q11_1 … EC04:Q11_6; EC04:Q8_1 … EC04:Q8_7 (lens); DS07 and IS03 combinations listed in the data files",
     "valid_with_condition (valid.csv): the lens states no quantity of its own (R12) — every number is a measured share (DS02, DS03) or a test (IS03); Agree only (R13); costly vs cheap compared item by item inside one question against the worst-case bound, never across Q8 and Q11 (R01), never summed (R03); classes authored before reading (INFERRED); IS03 IT vs business, BH across 13",
     "run", "From the vendor's side the meeting is where it signals quality: the demo, the product story, the case study. Inverted with signalling theory: a signal is believed when it is costly to fake. Which meeting qualities could any salesperson produce, which require work on this customer — and which do decision-makers value (Q11) and receive (Q8)?",
     "Agree", "All 319 (IT 160, business 159)", Q11 + "; " + Q8,
     "Decision-makers reading the salesperson's signals for what they cost to send", "Share selecting / share 'Frequently'; costly − cheap inside one question against 1.96 × worst-case SE; IS03 by function, BH",
     "Whether what the vendor shows to prove itself is what convinces the customer",
     "inversion", "the vendor's signal ↔ the decision-maker's reading of what it cost to send (Agree)",
     "The demo and the case study prove us: lead with the product and proof points (lexicon L03: differentiation; L16: content)",
     "Classes are INFERRED; Q8_2 and Q11_2 left unclassed; the lens explains, it does not measure (R12); counts reconstructed; groups, not people (R07)",
     S + "L04_ec04_which_signals_cost_the_salesperson.py", outs("L20261225-04", "items.csv", "pairs.csv", "signals.svg", "summary.csv")],
    ["L20261225-05", "analytical", "QL01", "Qualitative content analysis on the gate layer, with a respondent-level permutation null: decision-makers who name no single gate for what differentiates a vendor — where do they place their best and worst vendors?",
     "Mayring, P. (2014). Qualitative Content Analysis: Theoretical Foundation, Basic Procedures and Software Solution. Klagenfurt: SSOAR (register QL01); Good, P. (2005). Permutation, Parametric and Bootstrap Tests of Hypotheses (3rd ed.). Springer; Benjamini, Y., & Hochberg, Y. (1995). JRSS B 57(1), 289–300",
     "QL01:CODE:gate", "valid (valid.csv): written answers only, no survey share on an axis (R08); unit respondents (labels permuted, each respondent's answers kept together); classes of the Q21 answer fixed in advance; codes INFERRED (Phase 5); BH across 6 gates",
     "run", "PT93 reads the meeting as the one gate that travels from the abstract answer to the remembered ones. About one in four Q21 answers names no single gate. Translated from the abstract answer to the remembered ones: do those decision-makers remember their vendors at a gate of their own, at no gate either, or like everyone else?",
     "Written (Q21 → Q22–Q25)", "Q21 respondents with a codable, gate-coded answer (289), of whom 177 answered at least one of Q22–Q25", "Phase 5 gate codes (G-ACCESS … G-RELATIONSHIP, G-NONE; INFERRED) on Q21–Q25 answers",
     "Decision-makers who could not place what differentiates a vendor at one gate, remembering their own vendors", "Share of remembered answers per gate by class; total variation distance; label-permutation p, BH",
     "Whether a customer who sees no single stage in what matters remembers vendors differently",
     "translation", "abstract (Q21, no single gate) → remembered best and worst (Q22–Q25), written",
     "Map every buyer to a funnel stage and serve the stage (lexicon L14: buyer journey; stage)",
     "Codes INFERRED; small classes (37 respondents in the no-gate class with remembered answers); answers, not group tables (no level or stakeholder on any respondent)",
     S + "L05_ql01_no_single_gate_where_they_remember.py", outs("L20261225-05", "profile.csv", "gates.svg", "summary.csv")],
    ["L20261225-06", "holistic", "LM30", "Partial order (Hasse diagram technique), unchanged, with the door added: does the order of who is better served from the meeting to the case already hold at the door?",
     HASSE, "IS03:Q3_3; IS03:Q4_1; IS03:Q5; IS03:Q8_3; IS03:Q9; IS03:Q12_5; IS03:Q14; IS03:Q18",
     "method candidate LM30, unchanged since 2026-12-24 (E7): each indicator one share of one engine-valid combination; no value combined across indicators (R01); orientation of the door indicators fixed before reading (INFERRED); groups n >= 25 (R05); restricted permutation null within dimension",
     "run", "PT92 reads 'better served' as a ranking for a few kinds of decision-maker from the meeting to the case; PT77 that who differs at the door is not who differs later. Translated to the door: is there an order at Access, does it agree with the later order, and does any order survive when the door is part of it?",
     "Access → Agree → Vision → Case", "39 groups (n >= 25) of 11 non-overlapping dimensions; 3 door + 5 later indicators", DOOR,
     "Every kind of decision-maker, from the door to the case", "Comparable pairs, maximal and minimal groups, restricted permutation null (9,999); concordant vs discordant pairs between the door and later orders",
     "Whether the customers a vendor reaches most easily are the ones it serves best later",
     "translation", "along the gates Access → Case, across all 39 groups (order topology)",
     "Tier the accounts once: the reachable, responsive ones are the best-fit accounts all the way through (lexicon L01: ideal customer profile; target account)",
     "Orientation INFERRED (an open door is not 'better' for every customer); door indicators are one channel, one referral source and the screen; groups, not people (R07)",
     S + "L06_lm30_hasse_from_the_door.py", outs("L20261225-06", "groups.csv", "orders.csv", "door.svg", "summary.csv")],
    ["L20261225-07", "holistic", "LM32", "Specification curve (multiverse analysis, new): does 'vice presidents receive the worse experience past the meeting' hold across every reasonable way of reading it — and does any other level show the same curve?",
     SCA, "IS03:<item> for Q8_1 … Q8_7, Q9, Q10, Q12_1 … Q12_9, Q14, Q16, Q18 (listed in the data file)",
     "method candidate LM32, new today (E7): each specification is an engine-valid IS03 combination (one binary share of one item, levels of one non-overlapping dimension, R06); comparator levels summed within one item only (R01); 42 readings and their orientation fixed before results (INFERRED); BH within each focal level; no joint test (R04)",
     "run", "PT39 rests on many weak comparisons that lean one way. Laid out at once — every receiving item, two cut-points, four comparators — and rotated so every level takes the focal place: how often is the vice president on the worse side, and is that a vice-president curve or the shape of the hierarchy?",
     "Agree; Vision; Case", "Four levels (Manager 74, Director 151, Vice president 42, C-level 52); 42 readings × 4 comparators × 4 focal levels = 672 specifications",
     "Q8_1 … Q8_7, Q9, Q10 (Agree); Q12_1 … Q12_9, Q14, Q16 (Vision); Q18 (Case) — wording VERBATIM in question_map.csv; two cut-points each, listed in the data file",
     "Every level in turn, against every other, on everything they receive", "Difference of shares with 95% CI per specification; share of specifications on the worse side; BH within focal level",
     "Whether the vendor's 'VP problem' is a level or a place in the hierarchy",
     "rotation", "every reading at once (items × cut-points × comparators), each level as the focal group",
     "The vice president is the hard persona: build a VP-specific play (lexicon L02: persona; L22: economic buyer)",
     "Specifications share respondents, so their count is not a test; orientation INFERRED; counts reconstructed; groups, not people (R07)",
     S + "L07_lm32_specification_curve_vice_presidents.py", outs("L20261225-07", "specs.csv", "curves.csv", "curve.svg", "summary.csv")],
    ["L20261225-08", "holistic", "LM22", "Cluster permutation test, unchanged, re-read four runs on: does turning the view find the limits of a reading more often than the vendor's own view does?",
     LM22C, "(method candidate LM22, unchanged since 2026-12-16; cross-run, reads the LM04 meta-matrix through 2026-12-24)",
     "method candidate LM22 (E7): unchanged from L20261216-09 / L20261221-09; cells read unchanged from the 2026-12-24 meta-matrix (checksum in inputs/inputs_manifest.csv); out-of-sample window (2026-12-21 to -24) fixed before results; today's cells not read",
     "run", "PT59 (re-read on 2026-12-21: 'never' became 'rarely'). Four runs on, on all the evidence and on the evidence produced since the last re-read: does the identity vantage still confirm, and does turning the view still find the limits?",
     "all (cross-run)", "Every SUPPORTS, ROBUSTNESS and CONTRASTS cell through 2026-12-24; out of sample, cells first produced 2026-12-21 to -24", "Evidence cells × the five operations",
     "The lab's own evidence, read for the vantage that produced it", "Share of CONTRASTS per operation vs the rest; cluster permutation across outputs (9,999); BH over five operations",
     "Whether a single vantage — the vendor's — can see the limits of what it believes",
     "rotation", "the lab's evidence: identity ↔ the turned operations (cross-run)", "(not applicable — the lab's own evidence)",
     "Roles authored by the lab (INFERRED); one output with several operations counts under each; a reading about the lab, not decision-makers",
     S + "L08_lm22_vantage_reread_through_dec24.py", outs("L20261225-08", "operations.csv", "vantage.svg", "summary.csv")],
    ["L20261225-09", "holistic", "NS02", "Community detection on threads: the questions the lab's readings join, two weeks apart — the designer's links, the gates, or neither?",
     "Newman, M. E. J. (2018). Networks (2nd ed.). Oxford University Press (register NS02); Newman, M. E. J. (2006). PNAS 103(23), 8577–8582; Clauset, A., Newman, M. E. J., & Moore, C. (2004). Physical Review E 70, 066111; Vinh, N. X., Epps, J., & Bailey, J. (2010). JMLR 11, 2837–2854; Hubert, L., & Arabie, P. (1985). Journal of Classification 2(1), 193–218",
     "NS02:THREAD-GRAPH", "valid (valid.csv): the designer's thread graph (Phase 4 T06) and the lab's readings networks (meta-matrix through 2026-12-24, read unchanged); no survey value used; gate-label permutation null (9,999); structured-only within-gate share added after the first run (stated)",
     "run", "On 2026-12-11 the lab's readings joined questions along neither the designer's links nor the gates closely (PT41). Fourteen runs later, with 93 readings: which questions do the readings join, where are the hubs, and do the joins follow the gates?",
     "all (Baseline → Case; written)", "Question threads Q1–Q25 in three networks: DESIGN, READINGS through 2026-12-10, READINGS through 2026-12-24", "Links between questions: designed (T06) and made by patterns resting on both",
     "The lab's own map of the study, set beside the designer's and the gates", "Greedy-modularity communities; NMI and ARI between partitions; within-gate share of link weight against a gate-label null",
     "Whether the evidence about customers is organised by the customer's journey or by the questionnaire",
     "translation", "along the gates, the designer's links ↔ the lab's readings, then ↔ now (cross-run topology)", "(not applicable — the lab's own synthesis)",
     "Readings networks are built from INFERRED patterns; cells spanning eight or more questions left out; written questions enter as one block, so they join each other by construction",
     S + "L09_ns02_readings_network_then_and_now.py", outs("L20261225-09", "edges.csv", "communities.csv", "comparison.csv", "networks.svg", "summary.csv")],
    ["L20261225-10", "holistic", "LM04", "Conceptually ordered meta-matrix across outputs (cross-case display), updated with today's cells", MILES,
     "(method candidate LM04, unchanged since 2026-12-04; cross-run)",
     "method candidate LM04 (E7): status rule fixed 2026-12-04 and unchanged; earlier cells read unchanged from the 2026-12-24 meta-matrix (checksum in inputs/inputs_manifest.csv); roles of today's cells authored before status is computed",
     "run", "After today's cells, which readings recur from another vantage point on other questions, which met a contrast, and which are new?",
     "all (cross-run)", "Every pattern and every evidence cell 2026-12-03 to today", "Patterns × outputs (roles: supports, robustness, mirror, colour, contrasts)",
     "The lab's readings across twenty-three runs", "Status per pattern by the fixed rule; tested flag reported beside status",
     "Which readings about the customer survive a change of vantage",
     "translation; rotation; inversion; mirror; identity", "every operation and line used so far (cross-run)", "(not applicable — the lab's own synthesis)",
     "Roles are authored (INFERRED); recurrence counts vantages, not people; a pattern stays INFERRED until Scott accepts it",
     S + "L10_lm04_pattern_update.py", outs("L20261225-10", "meta_matrix.csv", "meta_matrix.svg", "summary.csv")],
    # ---- proposal only
    ["P20261225-01", "proposal_only", "IS05", "McNemar test of the primary-contact role, paired by respondent: is the account manager named for the best relationship and a salesperson for the worst?",
     "McNemar, Q. (1947). Psychometrika 12, 153–157 (register)",
     "—", "not expressible (engine gap, carried from P20261208-01): the contact-role extraction (05_open_ended/index/contact_roles.csv, Phase 5 M12) is not a field of 06_visualization/inventory/data_register.csv",
     "proposal_only", "PT86 and PT90 read the person who carries the relationship as what decision-makers remember; which role that person holds, best against worst, is extracted but not registered.",
     "Relationship (written)", "—", "—", "—", "—", "—", "mirror", "—", "—", "Adding the contact-role field to the data register would let the engine pass it", "", ""],
    ["P20261225-02", "proposal_only", "LM32", "Specification curve with a joint test: is the vice president's 37-of-42 curve more one-sided than the curves of random groups of 42 drawn from the same 319?",
     "Simonsohn, Simmons & Nelson (2020) (method candidate LM32, new today)",
     "—", "not expressible: the joint null of a specification curve resamples respondents under the null (Simonsohn et al. 2020); the structured source holds group tables only (R04), so no respondent-level resampling is possible",
     "proposal_only", "L20261225-07 lays out every reading but cannot say whether 88% on the worse side is more than chance gives when the readings share respondents.",
     "Agree → Case", "—", "—", "—", "—", "—", "rotation", "—", "—", "Needs respondent-level structured answers (reserved slots in the schema, ADR-009)", "", ""],
    ["P20261225-03", "proposal_only", "CM04", "Correlation across groups between accepting follow-on meetings (Q10) and choosing the vendor who turned a vision into a path (Q16): translation from Agree to Vision",
     "Robinson, W. S. (1950). American Sociological Review 15(3), 351–357; Agresti (2013) (register CM04)",
     "—", "not expressible: Q10 and Q16 have no top-box field in the data register, so valid.csv holds no CM04 combination pairing them (engine gap carried since 2026-12-10)",
     "proposal_only", "Do the kinds of decision-maker who more often accept a second meeting more often choose the vendor who shaped the vision with them? (ecological, R07)",
     "Agree → Vision", "—", "—", "—", "—", "—", "translation", "—", "—", "Top-box fields for Q9, Q10, Q16, Q19 would let the engine pass it; would describe groups only", "", ""],
]

REUSE = {"LM04": ("L20261225-10", "used again unchanged by"), "LM22": ("L20261225-08", "used again unchanged by"), "LM30": ("L20261225-06", "used again unchanged, with door indicators added, by")}
NEW = [
    {"method_id": "LM31", "discipline": "Bayesian inference (hypothesis comparison)", "method": "Bayes factor for equality of two independent shares between published groups",
     "question": "Do the published counts give evidence that two groups share one share — or that they differ — without fixing a margin?",
     "arity": "item × cohort pair", "formats": "one;grid;several", "min_level": "nominal", "needs_partition": "no", "operation": "compare", "needs_respondent_level": "no",
     "output": "BF01 (one common share vs two independent shares) under stated Beta priors; classes evidence for the same (>= 3) / inconclusive / evidence for a difference (<= 1/3); strong at 10 / 1/10",
     "caveat": "The classes depend on the prior: diffuse priors lean toward 'the same' as n grows (Lindley 1957); report at least two priors; Bayes factors are not p-values and take no multiplicity correction; describes groups, not people (R07)",
     "citation": BF,
     "prerequisites_testable": "(1) one binary share of one item per comparison, from an engine-valid IS03 combination (R01); (2) two non-overlapping groups of one dimension (R06), both n >= 25 (R05); (3) priors and class thresholds stated in the script before results; (4) counts reconstructed as round(share × n); (5) at least two priors reported",
     "origin": "new (analysis lab)", "proposed_on": DATE, "first_used_by": "L20261225-02", "status": "candidate — not in method_register.csv; for Scott"},
    {"method_id": "LM32", "discipline": "Research synthesis (robustness / multiverse)", "method": "Specification curve (multiverse analysis) of one group comparison across every defensible reading",
     "question": "Does a reading hold across every reasonable choice of item, cut-point and comparator — and does the same curve appear when another group takes the focal place?",
     "arity": "items × cut-points × comparators", "formats": "one;grid;several", "min_level": "ordinal", "needs_partition": "no", "operation": "compare", "needs_respondent_level": "no",
     "output": "Difference with 95% CI per specification, sorted; share of specifications on each side; counts below p 0.05 and beyond BH; the same curve for every focal group",
     "caveat": "Specifications share respondents, so their count is not a test; the joint null needs respondent-level resampling (R04) and is not available from group tables; the specification set must be fixed before results; describes groups, not people (R07)",
     "citation": SCA,
     "prerequisites_testable": "(1) every specification an engine-valid IS03 combination (one binary share of one item; R01); (2) non-overlapping groups of one dimension (R06), all n >= 25 (R05); (3) the items, cut-points, orientation and comparators listed in the script before results; (4) comparators summed within one item only; (5) the curve repeated with each group of the dimension as focal",
     "origin": "new (analysis lab)", "proposed_on": DATE, "first_used_by": "L20261225-07", "status": "candidate — not in method_register.csv; for Scott"},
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
