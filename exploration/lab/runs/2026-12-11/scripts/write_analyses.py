#!/usr/bin/env python3
"""write_analyses.py — the authored catalogue of the 2026-12-11 run: one row per analysis (and per proposal_only item), with
Scott's five-part frame (scope, items compared, vantage point, scale, stakes for the customer), the operation and the line of
demarcation. Text here is authored, not computed: it holds no result numbers (those live in each output's data file and are
read by build_report.py). Question wording quoted VERBATIM from 01_instrument_reconstruction/question_map.csv.
Also appends today's two new method candidates (LM13, LM14) to exploration/lab/method_candidates.csv if they are not there yet,
and notes the unchanged re-use of LM04. Structure carried from the 2026-12-10 run (commit 5991ef0).
Usage: python3 -I exploration/lab/runs/2026-12-11/scripts/write_analyses.py
"""
import csv
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
ROOT = Path(__file__).resolve().parents[5]
DATE = "2026-12-11"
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


def outs(oid, *names):
    return "; ".join(O + f"{oid}_{n}" for n in names)


ROWS = [
    ["L20261211-01", "analytical", "IS01", "Confidence interval for a share",
     "Wilson, E. B. (1927). Probable inference, the law of succession, and statistical inference. JASA 22(158), 209–212; Agresti, A., & Coull, B. A. (1998). Approximate is better than 'exact' for interval estimation of binomial proportions. The American Statistician 52(2), 119–126",
     "IS01:Q13_3__differentiator; IS01:Q13_2__differentiator; IS01:Q8_1__topbox; IS01:Q8_3__topbox; IS01:Q8_5__topbox",
     "valid (valid.csv); Q13 and Q8 have different stems, scales and bases — two panels, never subtracted or put on one axis (R01, R11); within Q8 and within Q13, items compared only beyond the worst-case SE; groups side by side, not tested (R05, R06); concept link authored, INFERRED", "run",
     "The customer's business: how often do decision-makers call a meeting that 'addresses not only their product, but my business problems' a differentiator — and how often do salespeople arrive knowing that business? Seen with its uncertainty, in every group.",
     "Agree; Vision", G39,
     Q13 + ": Q13_3 'Addresses not only their product, but my business problems.' (with Q13_2 'Is well structured and to the point.', the item above it); beside " + Q8
     + ": Q8_3 'Knowledgeable about my specific business', Q8_5 'Understands my issues and where they can help', against Q8_1 'Knowledgeable about their company and products'",
     "The decision-maker who wants the meeting to be about their business, meeting the salesperson who arrives knowing the products",
     "Share 'Important, and a differentiator' (Q13) and share 'Frequently' (Q8), each with a Wilson 95% interval",
     "Whether what the decision-maker most wants from a meeting is what the salesperson prepares for",
     "mirror; translation", "wanted (Vision, Q13 valued) vs brought (Agree, Q8 received), in every group",
     "We know our products cold — that is what preparation means (lexicon L11: account research; call prep)",
     "Valued (what would set a meeting apart) and received (how often salespeople arrive prepared) are different questions: shown side by side only; the concept link is a judgement; group intervals are not tests between groups; groups share people across dimensions",
     S + "L01_is01_business_wanted_vs_brought.py", outs("L20261211-01", "intervals.csv", "wanted_brought.svg", "summary.csv")],
    ["L20261211-02", "analytical", "DS07", "Difference between two items of the same question",
     "Agresti, A. (2013). Categorical Data Analysis (3rd ed.). Wiley, §10.1 (dependent proportions); worst-case bound from the Cauchy–Schwarz inequality, as adopted at the 2026-12-03 review",
     "DS07:Q13_8__differentiator+Q13_9__differentiator; DS07:Q13_8+Q13_9; DS07:Q13_5__differentiator+Q13_9__differentiator; DS07:Q13_5+Q13_9; DS07:Q11_1+Q11_4; DS07:Q11_3+Q11_4",
     "valid (valid.csv); each pair within one question (same stem, scale, base — R11); Q13 and Q11 never compared (R01); separated only beyond the worst-case SE; groups side by side, not tested (R05, R06); wording classes authored, INFERRED", "run",
     "The same idea, worded two ways: does teaching count for less when it is phrased as what the salesperson does to the decision-maker ('changes my mind or teaches me') than as what the decision-maker gets ('a new or better way to approach my problem')?",
     "Agree; Vision", G39,
     Q13 + ": Q13_8 'Changes my mind or teaches me.' and Q13_5 'Teaches me a new way of approaching my problems.' against Q13_9 'Provides me with a new or better way to approach my problem.'; "
     "Q11 'What would you consider a valuable meeting with a vendor sales person?' (VERBATIM, several answers): Q11_4 'The sales person shares insights with me that I did not consider before.' against Q11_1 'The meeting helps me think about how to solve a business problem.' and Q11_3 'The sales person clearly shows they understand my business issues and can clearly articulate to me how to solve them.'",
     "The decision-maker hearing a salesperson's agenda described in the vendor's words or in their own",
     "Gap in points between the two wordings (differentiator and important-at-all cut-points for Q13; share chosen for Q11) with the worst-case band",
     "Whether 'teach and challenge the customer' is how decision-makers want to be helped, or a vendor's description of it",
     "inversion; rotation", "the vendor's wording (teaches, changes my mind, insights) vs the decision-maker's wording (my problem, a new way), within Q13 and within Q11",
     "Challenge the customer's thinking and teach them something new (lexicon L13: insight selling; thought leadership; L28: educating the customer; challenging the customer)",
     "Items differ in more than wording (Q13_8 also says 'changes my mind'); the classes are a judgement; the worst-case SE is conservative, so most gaps read as direction only",
     S + "L02_ds07_teaching_two_wordings.py", outs("L20261211-02", "pairs_by_group.csv", "wordings.svg", "summary.csv")],
    ["L20261211-03", "analytical", "DS04", "Median category",
     "Stevens, S. S. (1946). On the theory of scales of measurement. Science 103(2684), 677–680; Agresti, A. (2010). Analysis of Ordinal Categorical Data (2nd ed.). Wiley",
     "DS04:Q18", "valid (valid.csv); ordinal one-answer field, median on the substantive rungs only (Other and Don't know counted, not ranked); groups side by side, not tested (R05, R06)", "run",
     "Holding the vendor's material at the Case gate, where does the typical decision-maker stand on the ladder from 'a simple task' to 'we had to do all of the business justification ourselves' — and is that rung the same for every kind of decision-maker?",
     "Case", G39,
     "Q18 'Considering the materials that vendors typically provide you with, which of the following best describe how well those materials helps you develop convincing reasons to invest?' (VERBATIM; five substantive rungs, best to worst)",
     "The decision-maker with the vendor's material in hand, building the case to invest", "Median rung; share at each rung and cumulative; fragility of the median by Wilson interval at the neighbouring boundary",
     "How much of the business case the vendor's material leaves to the decision-maker",
     "translation; rotation", "the ladder of the business case at Case (median rung), every non-overlapping dimension",
     "Our ROI calculator and business-case kit equip the customer to justify the purchase (lexicon L20: business case; ROI calculator; value engineering)",
     "A median hides the spread (the ladder is shown in full); the fragility flag is a standard stated today, not a test; small groups make most medians fragile; self-reported, about vendors in general",
     S + "L03_ds04_q18_case_ladder.py", outs("L20261211-03", "q18_ladder.csv", "q18_ladder.svg", "summary.csv")],
    ["L20261211-04", "analytical", "IS03", "Two-proportion test between groups",
     "Agresti, A. (2013). Categorical Data Analysis (3rd ed.). Wiley, §2.2; Benjamini, Y., & Hochberg, Y. (1995). Controlling the false discovery rate. JRSS B 57(1), 289–300",
     "; ".join(f"IS03:Q7_{i}" for i in range(1, 8)),
     "valid_with_condition (valid.csv): non-overlapping groups only (R06: ITDM vs BDM; within a level IT vs business); n >= 25 (R05: Vice president IT 12 and C-level business 18 shown, never tested); every expected count >= 5 (R15); 11 tests, BH", "run",
     "The study's stakeholder line, mirrored: does the IT decision-maker take a meeting for the IT problem and the business decision-maker for the business problem, as a persona would assign them?",
     "Access", "Function (ITDM 160, BDM 159); within Director (70 vs 81) and Manager (44 vs 30); Vice president and C-level shown only",
     "Q7 'For what reasons do you to take an appointment?' (VERBATIM, several answers): Q7_2 'The vendor addressed a business problem that I currently have.' and Q7_3 'The vendor addressed an IT problem that I currently have.'; Q7_1, Q7_4–Q7_7 for context",
     "The IT and the business decision-maker deciding whether to give a vendor an hour", "Share choosing each reason (Wilson 95%); two-proportion z; BH-adjusted p; business minus IT within each group (worst-case SE)",
     "Whether a vendor that brings an IT problem to an IT decision-maker has chosen the door that opens",
     "mirror; inversion", "stakeholder type: IT vs business decision-makers on the IT problem vs the business problem (Access)",
     "Message the persona: IT problems to IT buyers, business problems to business buyers (lexicon L01: ideal customer profile; persona; L02: messaging; personalization)",
     "Self-reported reasons in general, several answers (shares do not add to 100%); counts reconstructed from group shares; function and level are the published groups', not given to any respondent",
     S + "L04_is03_it_vs_business_problem.py", outs("L20261211-04", "tests.csv", "q7_by_function.csv", "mirror.svg", "summary.csv")],
    ["L20261211-05", "analytical", "QL04", "Joint display of survey and written results",
     "Fetters, M. D., Curry, L. A., & Creswell, J. W. (2013). Achieving integration in mixed methods designs. Health Services Research 48(6pt2), 2134–2156; Guetterman, T. C., Fetters, M. D., & Creswell, J. W. (2015). Integrating quantitative and qualitative results in health science mixed methods research through joint displays. Annals of Family Medicine 13(6), 554–561",
     "; ".join(f"QL04:CODE:behaviour+Q8_{i}__topbox" for i in range(1, 8)),
     "valid_with_condition (valid.csv): R12 interpretation only; survey and written shares in separate panels, never on one axis or differenced (R01, R08); joined by concept only, never by respondent; concept links authored, INFERRED", "run",
     "Preparation, seen twice: what salespeople arrive with (the survey) beside what decision-makers credit in the relationships they remember as best and blame in those they remember as worst (the written accounts).",
     "Agree (survey); remembered relationships (written)", "All 319 (survey); respondents with a codable answer: Q21, best (Q22/Q24), worst (Q23/Q25)",
     Q8 + ", Q8_1–Q8_7 'Frequently'; beside Phase 5 behaviour codes B-PRODUCT-EXPERTISE, B-KNOWS-BUSINESS, B-SOLVES-PROBLEMS, B-LISTENS, B-PREPARED, B-PROVEN in " + WRITTEN,
     "The decision-maker remembering what made a relationship their best or their worst", "Survey: share 'Frequently'; written: share of respondents in the frame whose answers carry the code (+ in best, − in worst); one quote each",
     "Whether what salespeople prepare most is what decision-makers miss when a relationship goes wrong",
     "mirror", "structured vs written: preparation received (Q8) beside credited in the best and blamed in the worst (Q22–Q25)",
     "Product knowledge is the foundation of a good sales conversation (lexicon L11: account research; call prep)",
     "Different units and questions: never compared numerically; codes and concept links INFERRED; the written frames are partly the same people (worst-case bound used); shortest-answer quotes are illustrations, not a sample",
     S + "L05_ql04_preparation_joint_display.py", outs("L20261211-05", "joint.csv", "quotes.csv", "joint.svg", "summary.csv")],
    ["L20261211-06", "analytical", "LM13 (new)", "Goodman–Kruskal tau on answer-level codes with a within-respondent permutation null",
     "Goodman, L. A., & Kruskal, W. H. (1954). Measures of association for cross classifications. JASA 49(268), 732–764; Good, P. (2005). Permutation, Parametric and Bootstrap Tests of Hypotheses (3rd ed.). Springer (restricted permutation within clusters); Benjamini, Y., & Hochberg, Y. (1995). JRSS B 57(1), 289–300",
     "MK02:CODE:valence; MK03:CODE:servqual; QL01:CODE:attribution; QL02:CODE:gate; QL01:CODE:meansend; QL02:CODE:behaviour",
     "LM13 is a method candidate (no engine entry); every code layer it reads passes a written-code combination in valid.csv (its prerequisite 1); written answers only (R08); within-respondent null for clustered answers; 18 cells, BH", "run",
     "A vendor learns by asking customers why they chose or left it. Does the question asked — in the abstract, about the best or worst sales team, about the best or worst contact — shape what the answer is about?",
     "Relationship (written, cross-gate)", "709 codable answers to Q21–Q25 from the respondents who wrote them",
     WRITTEN + "; the primary code of each layer (valence, SERVQUAL dimension, attribution, gate, behaviour) and the highest means-end rung, by question, by best vs worst, by sales team vs person",
     "The decision-maker answering a vendor's 'why' question", "Goodman–Kruskal τ (share of the guessing error removed), null 95th percentile, BH-adjusted p",
     "Whether what a vendor hears from customers is about the customer's experience or about the question the vendor asked",
     "rotation", "the question asked: abstract vs remembered; best vs worst; sales team vs person (written)",
     "Win/loss interviews tell us why we win and lose (lexicon L26: win/loss analysis; sales effectiveness)",
     "Codes INFERRED (Phase 5); the question also fixes the object (team vs person), so part of the attribution link is built into the questions; answers per person vary (1–5); τ is not a test of any survey share",
     S + "L06_lm13_question_shapes_answer.py", outs("L20261211-06", "tau.csv", "tables.csv", "tau.svg", "summary.csv")],
    ["L20261211-07", "holistic", "CM01", "Correspondence analysis",
     "Greenacre, M. (2007). Correspondence Analysis in Practice (2nd ed.). Chapman & Hall/CRC; Benzécri, J.-P. (1973). L'Analyse des Données. Dunod",
     "CM01:Q14",
     "valid_with_condition (valid.csv): R07 describes groups, not individuals; R05 groups below 25 not used; no chi-square test (groups overlap across dimensions); null bands by parametric redraw and by subsampling the 319", "run",
     "A map of the published groups by the salesperson's agenda they meet — from 'they only want to tell me about their products' to 'genuinely interested in partnering': which groups sit toward which end, and is there more spread than chance?",
     "Vision", "39 groups (n >= 25) of 11 non-overlapping dimensions",
     "Q14 'Thinking of a typical meeting with a vendor sales team (or person), how would you characterize their agenda in your interactions? …' (VERBATIM, five options)",
     "Every kind of decision-maker, describing the majority of their sales calls", "Symmetric map (principal coordinates), contributions, total inertia against two null bands; share at options 1–2 and 4–5 per group",
     "Whether any kind of decision-maker escapes the pitch",
     "rotation", "every non-overlapping dimension mapped on the salesperson's agenda (Q14), against a subsample null",
     "Our salespeople are consultative partners (lexicon L14: consultative selling; partnership)",
     "Groups share people across dimensions (ecological, R07); the redraw null overstates sampling spread for groups that are large parts of the 319, hence the subsample null added today; a map is a description, not a test",
     S + "L07_cm01_q14_agenda_map.py", outs("L20261211-07", "rows.csv", "columns.csv", "inertia.csv", "agenda_map.svg", "summary.csv")],
    ["L20261211-08", "holistic", "LM14 (new)", "Procrustes concordance of group maps between questions (PROTEST) with a restricted permutation null",
     "Gower, J. C. (1971). Statistical methods of comparing different multivariate analyses of the same data. In Mathematics in the Archaeological and Historical Sciences, 138–149; Jackson, D. A. (1995). PROTEST: a PROcrustean Randomization TEST of community environment concordance. Écoscience 2(3), 297–303; Anderson, M. J., & ter Braak, C. J. F. (2003). Permutation tests for multi-factorial analysis of variance. J. Statist. Comput. Simul. 73(2), 85–113",
     "CM03 combinations of 17 questions (full item sets: CM03:Q1_1+…+Q1_11; CM03:Q2; CM03:Q3_1+…+Q3_6; CM03:Q4_1+…+Q4_4; CM03:Q7_1+…+Q7_8; CM03:Q8_1+…+Q8_7; CM03:Q9; CM03:Q10; CM03:Q11_1+…+Q11_7; CM03:Q12_1+…+Q12_9; CM03:Q13_1+…+Q13_9; CM03:Q14; CM03:Q15_1+…+Q15_8; CM03:Q16; CM03:Q17; CM03:Q18; CM03:Q19_1+…+Q19_6 as in valid.csv)",
     "LM14 is a method candidate (no engine entry); each map is a CM03 combination in valid.csv (prerequisite 1); only arrangements compared, no arithmetic between questions' values (R01); restricted permutations keep each dimension's partition; describes groups (R07); 136 pairs, BH", "run",
     "A vendor uses one segment map from first contact to the business case. Does each kind of decision-maker keep its place on the map from gate to gate, or does every gate redraw the map?",
     "Baseline → Case", "39 groups (n >= 25) of 11 non-overlapping dimensions; 17 questions asked of all 319",
     "Each question's answer profile per group (substantive options or items), deviation from all 319 scaled by √n, first two principal axes (three as robustness); every pair of questions",
     "The vendor's segmentation, tested against what each segment reports at every gate", "Procrustes r (0–1), null median and 95th percentile under within-dimension relabelling, BH-adjusted p; excess of r over the null",
     "Whether a segment's difference at first contact tells a vendor anything about that segment at the business case",
     "translation; rotation", "the same groups' map, gate to gate (Baseline → Case), 17 questions",
     "Segment once, target and message by segment throughout (lexicon L01: ideal customer profile; persona; target account)",
     "Groups share respondents and the same people answer every question: a concordant pair says groups keep their places, not why — segment, composition or response style (SM05 is not possible here, R04); maps keep only part of the variation; pairs share questions, so the BH count is not of independent findings",
     S + "L08_lm14_protest_gate_maps.py", outs("L20261211-08", "pairs.csv", "maps.csv", "protest.svg", "summary.csv")],
    ["L20261211-09", "holistic", "NS02", "Community detection on threads",
     "Newman, M. E. J. (2006). Modularity and community structure in networks. PNAS 103(23), 8577–8582; Clauset, A., Newman, M. E. J., & Moore, C. (2004). Finding community structure in very large networks. Physical Review E 70, 066111; Vinh, N. X., Epps, J., & Bailey, J. (2010). Information theoretic measures for clusterings comparison. JMLR 11, 2837–2854",
     "NS02:THREAD-GRAPH",
     "valid (valid.csv) for the instrument graph; the ANSWERS graph comes from L20261211-08 (group level, R07); the READINGS graph from the lab's INFERRED pattern evidence; no survey value is used", "run",
     "Which questions belong together? Three answers: the links the questionnaire builds in, the links the groups' answers make (they keep their places), and the links the lab's own readings make. Do they join the same questions — and which follows the gates?",
     "Baseline → Case; written", "Question threads Q1–Q25 (17 structured in ANSWERS)",
     "DESIGN: 04_analytics_library/outputs/T06/thread_network_questions.graphml; ANSWERS: outputs/L20261211-08_pairs.csv; READINGS: every SUPPORTS or ROBUSTNESS cell up to 2026-12-10 (inputs/from_2026-12-10/L20261210-10_meta_matrix.csv)",
     "Three vantages on the instrument: the designer's, the decision-makers', the lab's", "Communities (greedy modularity), NMI and ARI between partitions and with the gates, Jaccard of edges",
     "Whether the frame used to read decision-makers (gates, the questionnaire's links) is the frame their answers follow",
     "inversion", "the designer's links vs the answers' links vs the lab's links (thread networks)",
     "The buyer's journey runs stage by stage; each stage has its own problem (lexicon L03: value proposition; and the stage vocabulary of L05–L22)",
     "READINGS edges inherit the lab's choices of what to analyse (and INFERRED statements); ANSWERS edges are ecological and cover structured questions only; modularity communities are not unique; NMI on 17–25 nodes is coarse",
     S + "L09_ns02_three_networks.py", outs("L20261211-09", "edges.csv", "communities.csv", "comparison.csv", "networks.svg", "summary.csv")],
    ["L20261211-10", "holistic", "LM04 (candidate)", "Conceptually ordered meta-matrix across outputs (cross-case display)",
     "Miles, M. B., Huberman, A. M., & Saldaña, J. (2014). Qualitative Data Analysis: A Methods Sourcebook (3rd ed.). SAGE, ch. 7–8",
     "— (cross-run; reads committed outputs only)",
     "LM04 is a method candidate; unchanged since 2026-12-04 so status stays comparable; reads only committed outputs and the snapshot of earlier cells; status rule written before cells are filled", "run",
     "After today's nine analyses, which readings now recur from another vantage on other questions, which met a contrast, and what is new?",
     "Baseline → Case; written", "Every pattern × every output that bears on it, 2026-12-03 to today",
     "Pattern statements (INFERRED) × evidence cells read from each output's committed data file",
     "The lab itself: what recurs when the data are seen from many sides", "Roles per cell (supports / robustness / mirror / colour / contrasts); status by rule; 'tested' reported beside it",
     "Which readings a vendor could rely on because they hold from more than one side",
     "translation; rotation; inversion; mirror", "every operation and line used so far (cross-run)",
     "— (the lab's own vantage)",
     "Roles and statements are judgements (INFERRED); the status rule counts questions and vantages, not effect sizes; candidate and emerging are not findings until Scott accepts them",
     S + "L10_lm04_pattern_update.py", outs("L20261211-10", "meta_matrix.csv", "meta_matrix.svg", "summary.csv")],
    # ---------------------------------------------------------------- proposal_only
    ["P20261211-01", "proposal_only", "QL04", "Joint display of survey and written results",
     "Fetters, M. D., Curry, L. A., & Creswell, J. W. (2013). Health Services Research 48(6pt2), 2134–2156",
     "QL04 on Q14 × behaviour codes (B-CUSTOMER-FIRST, B-LISTENS, lexicon L12 'being presented to')",
     "not expressible: valid.csv holds QL04 combinations for Q3, Q4, Q8, Q11, Q12, Q13, Q18 and Q19, none for Q14", "proposal_only",
     "Is the most common agenda in the survey (a prepared pitch, Q14) what decision-makers blame in their worst written accounts, and the rarest (partnering) what the best are made of?",
     "Vision; remembered relationships", "", "", "", "", "", "mirror", "structured vs written: the agenda ladder beside the accounts", "",
     "Gap: a QL04 entry for Q14 (fix/ branch to scripts/p6_build_inventory.py); today L20261211-05 runs the same joint display on Q8, where the engine allows it", "", ""],
    ["P20261211-02", "proposal_only", "SM05", "Response-style check",
     "Baumgartner, H., & Steenkamp, J.-B. E. M. (2001). Response styles in marketing research. Journal of Marketing Research 38(2), 143–156",
     "SM05:Q3_1+…+Q3_6; SM05:Q8_1+…+Q8_7; SM05:Q13_1+…+Q13_9",
     "rejected by R04 (rejected.csv): a response-style index needs each person's answers to many items; the structured source holds group tables only", "proposal_only",
     "Is the concordance of group maps across gates (L20261211-08, PT30) a response style — some groups answering every scale higher — rather than the segment?",
     "Baseline → Case", "", "", "", "", "", "rotation", "groups × scales, person by person", "",
     "Without respondent-level structured data PT30 cannot separate segment from response style; L20261211-08 states it as unknown", "", ""],
    ["P20261211-03", "proposal_only", "IS05", "McNemar test of two items (carried from P20261210-03)",
     "McNemar, Q. (1947). Psychometrika 12, 153–157",
     "IS05 on Q24 × Q25 contact role, paired by respondent",
     "not expressible: valid.csv holds IS05 combinations for structured fields only, all rejected (R04); the engine has no IS05 text combination", "proposal_only",
     "Do the same decision-makers name a different kind of contact for their best and their worst relationship?",
     "Relationship (cross-gate)", "", "", "", "", "", "mirror", "best ↔ worst (written, paired by respondent)", "",
     "Gap: an engine entry for paired tests on written codes; L20261211-06 now uses a within-respondent null for written answers — the same pairing idea, as a method candidate (LM13)", "", ""],
    ["P20261211-04", "proposal_only", "MK01", "Importance–performance analysis (carried from P20261210-04)",
     "Martilla, J. A., & James, J. C. (1977). Journal of Marketing 41(1), 77–79",
     "MK01:Q13 (valued) × Q8 (received)", "not expressible: valid.csv holds no MK01 combination (R01, R11); the 2026-12-03 review standard on valued vs received", "proposal_only",
     "Would a quadrant of what sets a meeting apart (Q13) against how often salespeople come prepared (Q8) show where vendors over- and under-deliver?",
     "Agree → Vision", "", "", "", "", "", "mirror", "valued vs received", "",
     "Today L20261211-01 sets Q13_3 beside Q8_3 and Q8_5 with intervals, without arithmetic — the route the rules allow; CM04:Q8_3__topbox+Q13_3__differentiator (valid) is the next step", "", ""],
    ["P20261211-05", "proposal_only", "EC05", "Monetary cost of lost or stalled decisions (carried from P20261210-05)",
     "Dixon, M., & McKenna, T. (2022). The JOLT Effect. Portfolio",
     "EC05:Q15_1 … Q15_8; EC05:Q18__self_built", "needs_data (valid.csv): R09 — money figures need money data", "proposal_only",
     "What does a stalled decision cost the decision-maker and the vendor?",
     "Vision → Case", "", "", "", "", "", "translation", "Vision → Case", "",
     "Would need deal value or cost-of-delay data that this study never collected", "", ""],
]

LM13 = {"method_id": "LM13", "discipline": "Categorical data analysis (association) on qualitative codes",
        "method": "Goodman–Kruskal tau on answer-level codes with a within-respondent permutation null",
        "question": "Knowing which question an answer was written to (or which side of a line it sits on), what share of the error in guessing its code does that knowledge remove — within the same people?",
        "arity": "text", "formats": "derived (written codes)", "min_level": "nominal", "needs_partition": "no",
        "operation": "associate; rotate", "needs_respondent_level": "yes (written answers only)",
        "output": "τ(code | question or frame) 0–1 per code layer; null median and 95th percentile from question labels shuffled among each respondent's own answers (seeded); a free shuffle beside it; Benjamini–Hochberg across cells; the answers × codes tables",
        "caveat": "Written answers only — never joined to a survey share (R08); codes are INFERRED; when the question fixes the object (team vs person) part of the link is by design; respondents with one answer add nothing to the within-respondent null",
        "citation": "Goodman, L. A., & Kruskal, W. H. (1954). Measures of association for cross classifications. JASA 49(268), 732–764; Good, P. (2005). Permutation, Parametric and Bootstrap Tests of Hypotheses (3rd ed.). Springer",
        "prerequisites_testable": "(1) every code layer read has a written-code combination in 06_visualization/inventory/valid.csv (QL01/QL02/MK02/MK03:CODE:<layer>); (2) unit = codable answers (05_open_ended/codes.csv valence layer), one primary code per layer per answer (or a stated derived code); (3) predictors are properties of the question asked (item, frame), never of the respondent's role level or stakeholder type; (4) null shuffles labels within respondent, seeded; BH across all cells; (5) no survey share used (R08)",
        "origin": "new (analysis lab)", "proposed_on": DATE, "first_used_by": "L20261211-06", "status": "candidate — not in method_register.csv; for Scott"}
LM14 = {"method_id": "LM14", "discipline": "Multivariate analysis (configuration comparison)",
        "method": "Procrustes concordance of group maps between questions (PROTEST) with a restricted permutation null",
        "question": "Do the published groups keep the same arrangement on the map of one question as on the map of another?",
        "arity": "cohort_matrix × cohort_matrix", "formats": "one; grid; several (each question within itself)", "min_level": "nominal", "needs_partition": "no",
        "operation": "translate; rotate", "needs_respondent_level": "no",
        "output": "Procrustes r (symmetric, rotation and reflection free) between two k-axis group maps; null median and 95th percentile from relabelling groups within their own dimension (seeded); p; Benjamini–Hochberg across pairs; the maps",
        "caveat": "Describes groups (R07); groups share respondents and the same people answer both questions, so concordance cannot separate segment from composition or response style; only the arrangement is compared, never values (R01); maps keep part of the variation (stated)",
        "citation": "Gower, J. C. (1971). Statistical methods of comparing different multivariate analyses of the same data. Mathematics in the Archaeological and Historical Sciences, 138–149; Jackson, D. A. (1995). PROTEST. Écoscience 2(3), 297–303; Anderson, M. J., & ter Braak, C. J. F. (2003). J. Statist. Comput. Simul. 73(2), 85–113",
        "prerequisites_testable": "(1) each question's group profile is a CM03 combination in 06_visualization/inventory/valid.csv; (2) groups are the n >= 25 groups of the exclusive, tabulated dimensions (R05), the same set for both maps; (3) deviations from all respondents scaled by sqrt(n) before the principal axes; k stated (2, with 3 as robustness); (4) permutations restricted to within each dimension, seeded; BH across pairs; (5) no arithmetic between the two questions' values (R01); (6) no respondent-level data",
        "origin": "new (analysis lab)", "proposed_on": DATE, "first_used_by": "L20261211-08", "status": "candidate — not in method_register.csv; for Scott"}

REUSE = {"LM04": "L20261211-10"}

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
    for new in (LM13, LM14):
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
