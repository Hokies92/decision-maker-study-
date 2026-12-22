#!/usr/bin/env python3
"""write_analyses.py — the authored catalogue of the 2026-12-21 run: one row per analysis (and per proposal_only item), with Scott's
five-part frame (scope, items compared, vantage point, scale, stakes for the customer), the operation and the line of demarcation.
Text here is authored, not computed: it holds no result numbers (those live in each output's data file and are read by
build_report.py). Question wording quoted VERBATIM from 01_instrument_reconstruction/question_map.csv (abridged where marked).
One new method candidate today (LM27 Q-analysis), appended to exploration/lab/method_candidates.csv if absent; notes the unchanged
re-use of LM04, LM06, LM22 and LM26. Structure carried from the 2026-12-20 run (commit 02447d3).
Usage: python3 -I exploration/lab/runs/2026-12-21/scripts/write_analyses.py
"""
import csv
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
ROOT = Path(__file__).resolve().parents[5]
DATE = "2026-12-21"
S = f"exploration/lab/runs/{DATE}/scripts/"
O = f"exploration/lab/runs/{DATE}/outputs/"
F = ["output_id", "lane", "method_id", "method", "citation", "combo_id", "rule_check", "status", "question", "gate", "scope", "items_compared",
     "vantage_point", "scale", "stakes_for_customer", "operation", "line_of_demarcation", "vendor_view_INFERRED", "limits", "script", "outputs"]
G39 = "39 groups (n >= 25) of 11 non-overlapping dimensions"
Q8STEM = "Q8 'When you meet with a vendor sales person, in general how often are they prepared for the meeting with you in the following ways?' (VERBATIM)"
Q14 = ("Q14 'Thinking of a typical meeting with a vendor sales team (or person), how would you characterize their agenda in your interactions? Please pick the one that best "
       "matches your opinion of the majority of sales calls you participate in.' (VERBATIM): 1 'They only want to tell me about their products and services and present what they do.'; "
       "2 'They listen for a key word or two so they can launch into a prepared pitch about how they relate to that topic.'; 3 'They are legitimately interested in trying to help us "
       "understand how their products or services would work...'; 4 'They try to understand our challenges and offer suggestions (even if they don't sell those products and services)...'; "
       "5 'They are genuinely interested in partnering with us to make sure our initiative is successful.' — classes: presented to (1–2, lexicon L12), shown the product (3), helped (4–5, lexicon L14)")
Q8Q12 = (Q8STEM + ": Q8_3 'Knowledgeable about my specific business', Q8_1 'Knowledgeable about their company and products', Q8_5 'Understands my issues and where they can help' "
         "('Frequently'); Q12 'Considering the material…' (VERBATIM, abridged): Q12_5 'The materials provided are relevant and useful to me.', Q12_6 'The content feels like it's written "
         "for people like me.', Q12_4 'The material is more focused on style than substance.', Q12_1 'Much of the material is useless.' (agree or strongly agree)")
Q4 = ("Q4 'How often do you initiate a meeting after the following types of referrals?' (VERBATIM): Q4_1 'Referral from a colleague in the company'; Q4_2 'Referral from a colleague "
      "outside of the company'; Q4_3 'Referral from a subordinate'; Q4_4 'Referral from a superior' ('Frequently'; 'Occasionally' or 'Frequently'); Q7_4 'The appointment was made "
      "through a referral from a trusted colleague.'; beside Phase 5 codes on Q21–Q25: lexicon L07 'Introductions' (warm intro; referral); B-PROVEN, B-HONEST, B-RELATIONSHIP, B-PERSONAL")
Q91016 = ("Q9 'How often would you say that your meetings with sales people are valuable and live up to your expectations of the meeting?'; Q10 'Only thinking about your initial meeting "
          "with a vendor sales person, in general how often do you accept follow-on meetings?'; Q16 'How often do you choose a vendor who has worked with you to turn a vision into a clear "
          "path to value?' (VERBATIM) — 'Frequently'; 'Occasionally' or 'Frequently'")
Q8Q20 = (Q8STEM + ": Q8_1 'Knowledgeable about their company and products', Q8_3 'Knowledgeable about my specific business' ('Frequently'); Q20 'Do you have a purchase limit? If so, "
         "what is it?' (VERBATIM): 'No purchase limit'; 'Yes, purchase limit and I'm willing to share'; 'Yes, purchase limit and I'm not willing to share'; 'Don't know/Not applicable' "
         "(source spelling kept in the data file)")
Q12MAP = ("Q12 'During a long and complex sales cycle, vendors often provide you with a variety of materials… Considering the material…' (VERBATIM, abridged): Q12_1 … Q12_9 "
          "× Strongly disagree / Disagree / Agree / Strongly agree")
ATKIN = ("Atkin, R. H. (1974). Mathematical Structure in Human Affairs. Heinemann; Atkin, R. H. (1977). Combinatorial Connectivities in Social Systems. Birkhäuser; Freeman, L. C. "
         "(1980). Q-analysis and the structure of friendship networks. International Journal of Man-Machine Studies 12(4), 367–378; Johnson, J. H. (1983). Q-analysis: a theory of "
         "stars. Environment and Planning B 10(4), 457–469; Strona, G., et al. (2014). Nature Communications 5, 4114")
NODF_CIT = ("Almeida-Neto, M., Guimarães, P., Guimarães, P. R., Loyola, R. D., & Ulrich, W. (2008). Oikos 117(8), 1227–1239; Strona, G., Nappo, D., Boccacci, F., Fattorini, S., & "
            "San-Miguel-Ayanz, J. (2014). Nature Communications 5, 4114; Ulrich, W., & Gotelli, N. J. (2007). Ecology 88(7), 1824–1831")
GAIL = ("Gail, M. H., Mark, S. D., Carroll, R. J., Green, S. B., & Pee, D. (1996). Statistics in Medicine 15(11), 1069–1092; Anderson, M. J., & ter Braak, C. J. F. (2003). "
        "J. Statist. Comput. Simul. 73(2), 85–113; Good, P. (2005). Permutation, Parametric and Bootstrap Tests of Hypotheses (3rd ed.). Springer")


def outs(oid, *names):
    return "; ".join(O + f"{oid}_{n}" for n in names)


ROWS = [
    ["L20261221-01", "analytical", "DS01", "Distribution of answer shares: whose agenda is the typical meeting on (Q14, Vision) — presented to, shown the product, or helped — in every kind of decision-maker",
     "Agresti, A. (2013). Categorical Data Analysis (3rd ed.). Wiley (register); worst-case bound standard of Scott's review of 2026-12-03; Wilson, E. B. (1927). JASA 22(158), 209–212",
     "DS01:Q14",
     "valid (valid.csv): one question, one answer, one base (R01, R11 not engaged); classes fixed before results from the asymmetry lexicon (L12, L14); presented to vs helped robust only beyond the worst-case standard error for two shares of the same people; each group read against itself, never tested against another (R06 not engaged); n < 25 shown only (R05)",
     "run", "PT73 rests on Q8 alone: the margins force at least four in ten to meet salespeople who arrive knowing the vendor's side but not theirs. Translated one gate on: when decision-makers characterise the majority of their sales calls, how many are presented to, how many shown how the product would work, and how many helped — in every kind of decision-maker?",
     "Vision", f"All 319; {G39}; IT vice president (12) and business C-level (18) shown only", Q14,
     "Each kind of decision-maker, describing the agenda of the majority of their sales calls", "Three class shares per group with Wilson 95% intervals; presented to minus helped against 1.96 × the worst-case SE; the vendor's products in any form (options 1–3)",
     "Whether the meeting is about the decision-maker at all", "translation; inversion",
     "Agree → Vision: from what the salesperson arrives with to the agenda in the room; the vendor's term (consultative selling, partnership) ↔ the decision-maker's account (being presented to)",
     "Our meetings are consultative: we partner with customers (lexicon L14: consultative selling; partnership)",
     "One answer per person about 'the majority' of calls — a summary judgement, not a count of meetings; option 3 is product-centred help and is kept as its own class; groups of different dimensions share respondents (R07)",
     S + "L01_ds01_q14_whose_agenda.py", outs("L20261221-01", "classes.csv", "agenda.svg", "summary.csv")],
    ["L20261221-02", "analytical", "LM06", "Cochran–Armitage trend along level, company size and revenue for what salespeople arrive with (Q8) and what vendor material is like (Q12): do the person and the paper move together inside one ordered line?",
     "Cochran, W. G. (1954). Biometrics 10(4), 417–451; Armitage, P. (1955). Biometrics 11(3), 375–386; Benjamini, Y., & Hochberg, Y. (1995). JRSS B 57(1), 289–300; Robinson, W. S. (1950). American Sociological Review 15(3), 351–357",
     "IS03:Q8_3; IS03:Q8_1; IS03:Q8_5; IS03:Q12_5; IS03:Q12_6; IS03:Q12_4; IS03:Q12_1 (each along D-LEVEL, D-EMPLOYEES, D-REVENUE; listed in the data file)",
     "method candidate LM06, unchanged (E7): ordered, non-overlapping dimensions (R06), groups below 25 left out (R05); each measure tested on its own, R15, BH across all 21 tests; pairs compared by the sign of their trends only — nothing added, subtracted or divided across Q8 and Q12 (R01); along a line of groups (ecological, R07); measure set and pairs fixed before results",
     "run", "PT74 says the person and the paper speak with one voice — across 39 mixed groups. Rotated onto ordered lines: going up the org chart, company size or revenue, does 'knows my specific business' move with 'relevant' and 'written for me', and 'knows their products' with 'style over substance' and 'useless'?",
     "Agree; Vision", "Level: manager, director, vice president, C-level; employees: three bands; revenue: the four bands with n >= 25", Q8Q12,
     "Decision-makers ordered by level, by company size and by revenue", "Trend z (1 df) per measure and line; BH; sign agreement of the person and paper trends per pair",
     "Whether what the salesperson brings and what the material says change together for the same kinds of customer", "rotation; mirror",
     "ordered lines (level, company size, revenue): the person (Q8, Agree) ↔ the paper (Q12, Vision)", "Enterprise accounts get our best-prepared reps and our best content (lexicon L11: account research)",
     "Trends across three or four groups; signs compared, not sizes; groups of one line share no respondents but lines share respondents with each other (R07)",
     S + "L02_lm06_person_and_paper_ordered.py", outs("L20261221-02", "trends.csv", "pairs.csv", "lines.svg", "summary.csv")],
    ["L20261221-03", "analytical", "QL04", "Joint display: introductions, asked and volunteered — how often a referral moves decision-makers to initiate a meeting (Q4, Access) beside the Phase 5 codes of what they wrote (Q21–Q25)",
     "Fetters, M. D., Curry, L. A., & Creswell, J. W. (2013). Health Services Research 48(6), 2134–2156; Guetterman, T. C., Fetters, M. D., & Creswell, J. W. (2015). Annals of Family Medicine 13(6), 554–561",
     "QL04:CODE:behaviour+Q4_1__topbox; QL04:CODE:behaviour+Q4_2__topbox; QL04:CODE:behaviour+Q4_3__topbox; QL04:CODE:behaviour+Q4_4__topbox; IS01:Q7_4",
     "valid (valid.csv): joined by concept only (lexicon L07), two panels with separate axes, never on one axis or differenced (R08); written counts are answers, not people; codes read unchanged from 05_open_ended/codes.csv; code set fixed before reading; no test",
     "run", "Asked, a referral moves most decision-makers at least occasionally; volunteered, yesterday's concordance found no one writing 'referral'. Read through the coders' frame: how often does the vendor's concept 'introductions' appear in what decision-makers wrote, and what stands where it would?",
     "Access; all gates (written)", "All 319 and the 39 groups (asked); 709 codable written answers to Q21–Q25 (volunteered)", Q4,
     "The decision-maker asked about referrals, beside the decision-maker writing about vendors unprompted", "Asked: shares of people with Wilson intervals and the group range; volunteered: answers coded by frame, per 100 codable answers, with polarity",
     "Whether the vendor's door-opener is part of how decision-makers think about vendors when no one asks", "inversion; mirror",
     "asked (structured, Q4) ↔ volunteered (written, Q21–Q25): the vendor's concept 'introductions'", "Warm introductions and referrals open doors (lexicon L07: warm intro; referral)",
     "Codes are the Phase 5 coders' (INFERRED in their frame); written beside structured is colour; frames written by partly the same people; counts are answers (R08)",
     S + "L03_ql04_introductions_asked_and_volunteered.py", outs("L20261221-03", "asked.csv", "volunteered.csv", "joint.svg", "summary.csv")],
    ["L20261221-04", "analytical", "DS03", "Top-box and top-two-box share of the three one-answer frequency questions — valuable meetings (Q9), follow-on meetings accepted (Q10), the vendor who turned a vision into a path chosen (Q16) — along contact frequency and level",
     "Dillman, D. A., Smyth, J. D., & Christian, L. M. (2014). Internet, Phone, Mail, and Mixed-Mode Surveys (4th ed.). Wiley (register); Wilson, E. B. (1927). JASA 22(158), 209–212",
     "DS03:Q9; DS03:Q10; DS03:Q16",
     "valid (valid.csv): one question at a time (R01); ordered, non-overlapping lines (R06), all groups n >= 25 (R05); the cut is a choice and is reported (register caveat); no trend test (register gap P20261220-02 stands); 'step' only when the Wilson intervals of the lowest and highest group do not overlap — rule fixed before results",
     "run", "Yesterday no yes/no answer moved with contact frequency, but Q9, Q10 and Q16 could not be read. Through the register's own top box: do those who meet salespeople weekly find meetings valuable more often, accept follow-ons more often, choose the vendor who built the path more often?",
     "Agree; Vision", "Contact frequency (148 / 115 / 56) and level (manager → C-level); all 319 as reference", Q91016,
     "Decision-makers ordered by how often they meet salespeople, and by level", "Top box and top two per group with Wilson 95% intervals; step rule as stated",
     "Whether more meetings with salespeople make meetings worth having — and lead to the vendor who builds the path", "rotation; translation",
     "how often decision-makers meet salespeople (exposure) and level, along Agree → Vision", "More touches, better relationship; the vendor who stays close wins (lexicon L05: cadence; touches)",
     "Descriptive; the Wilson non-overlap rule is conservative; 'Frequently' is the top of a four-point frequency scale; groups, not people (R07)",
     S + "L04_ds03_meeting_outcomes_by_contact.py", outs("L20261221-04", "shares.csv", "steps.csv", "outcomes.svg", "summary.csv")],
    ["L20261221-05", "analytical", "EC01", "Information asymmetry (interpretive lens): what the salesperson knows of the vendor's side and of the decision-maker's (Q8, Agree) beside the purchase limit the decision-maker holds and keeps (Q20, Case)",
     "Akerlof, G. A. (1970). The market for 'lemons': quality uncertainty and the market mechanism. QJE 84(3), 488–500 (register); Wilson, E. B. (1927). JASA 22(158), 209–212",
     "EC01:Q8_1__topbox; EC01:Q8_3__topbox; EC01:Q20_PurchaseLimit",
     "valid_with_condition (valid.csv, R12): the lens states no quantity of its own — every number is a measured share; Q8 and Q20 side by side as two panels, never added, subtracted or divided (R01); the share keeping the limit among those with one is computed inside Q20 alone (one question, one base); groups read against themselves, n < 25 shown only (R05)",
     "run", "The vendor's frame of information asymmetry runs one way: the customer arrives researched, so the vendor must close the gap about the customer. Akerlof's lens asks for both sides: does each side hold the half the other needs — in every kind of decision-maker?",
     "Agree; Case", f"All 319; {G39}", Q8Q20, "Both sides of the table at once: what the salesperson brings and what the decision-maker holds back",
     "Shares with Wilson 95% intervals; kept among those with a limit (Q20 option 3 / options 2 + 3); counts of groups where each side holds",
     "Whether the customer's side of the information gap is the one the vendor never closes", "inversion",
     "vendor's side ↔ decision-maker's side of the information gap, Agree ↔ Case", "The customer knows more than ever; we need better account intelligence (lexicon L11: account research; call prep)",
     "An interpretive lens (R12): it frames measured shares and adds none; the two questions are asked of the same people but cannot be joined within a person (R04); groups, not people (R07)",
     S + "L05_ec01_two_sided_asymmetry.py", outs("L20261221-05", "sides.csv", "asymmetry.svg", "summary.csv")],
    ["L20261221-06", "holistic", "LM26", "NODF nestedness of departures from all 319, inside each family of segment keys (person, firm, geography, contact): is 'who differs at the door is not who differs later' a story of the person?",
     NODF_CIT, "(method candidate LM26, unchanged; reads the IN02 cells of L20261213-09)",
     "method candidate LM26, unchanged (E7), checked by the same rules: reads committed IN02 cells unchanged (checksum in inputs_manifest.csv); families fixed before results from cohort_dimensions.csv; fixed-margins null per family; a family under six groups shown, not tested; no survey count recomputed (R04 not engaged); groups, not people (R07)",
     "run", "PT77: where kinds of decision-maker depart from all 319 is not nested along the gates. Rotated inside each family of the vendor's segment keys: do the person keys (function, level) depart past the door, while the firm and geography keys depart at it?",
     "Baseline → Case", "39 groups in four families: person (12), firm (18), geography (6), contact (3, shown only) × 50 questions", "IN02 departure cells (p_subsample < 0.05) of L20261213-09, by family and gate",
     "Each family of the vendor's segment keys, walked along the gates", "NODF per family against 999 curveball draws; departure rate per cell by gate; groups departing only past Access",
     "Whether the segment key that tells a vendor who differs at first contact still tells it who differs at the business case", "rotation; translation",
     "family of segment keys (person / firm / geography / contact), along the gates Baseline → Case", "One segmentation for the whole funnel: persona, firmographics, territory (lexicon L01: ideal customer profile; persona)",
     "Inherits the limits of the IN02 cells; families mix dimensions that share respondents (R07); geography has six groups; a departure is a group's, not a person's",
     S + "L06_lm26_departures_by_family.py", outs("L20261221-06", "families.csv", "gates.csv", "nodf_families.svg", "summary.csv")],
    ["L20261221-07", "holistic", "CM01", "Correspondence analysis of Q12 (Vision): one map of 39 kinds of decision-maker and what they make of vendor material",
     "Greenacre, M. (2007). Correspondence Analysis in Practice (2nd ed.). Chapman & Hall (register); Greenacre, M. (2017). Correspondence Analysis in Practice (3rd ed.). CRC Press, ch. 18",
     "CM01:Q12_1+Q12_2+Q12_3+Q12_4+Q12_5+Q12_6+Q12_7+Q12_8+Q12_9",
     "valid_with_condition (valid.csv): one question, one scale, one base (R01, R11 not engaged); groups, not people (R07); subsample null (the lab's default since 2026-12-15), descriptive because statements are treated as independent within a group (R04); axis orientation fixed before results",
     "run", "Yesterday's map of the person (Q8) ran along the vendor's side against the decision-maker's. Rotated onto the paper: along which axis do the 39 groups separate on vendor material, and which segment keys carry it?",
     "Vision", G39, Q12MAP, "Every segment key of the vendor's map at once, at the Vision gate", "Total inertia against 999 subsamples of the 319; axis shares; contributions of answers and groups; contributions by dimension",
     "Whether vendor material lands differently by kind of decision-maker — and on which side", "rotation",
     "every segment key of the vendor's map, at the Vision gate (correspondence topology of the paper)", "Our content library serves every persona (lexicon L02: messaging; personalization; relevance)",
     "Counts reconstructed from shares; the null treats statements as independent (descriptive p); a map of groups, not people (R07)",
     S + "L07_cm01_material_map.py", outs("L20261221-07", "coords.csv", "inertia.csv", "map.svg", "summary.csv")],
    ["L20261221-08", "holistic", "LM27", "Q-analysis of the lab's readings about decision-makers as a simplicial complex over the survey's questions: depth of connection, backbone questions, eccentric readings",
     ATKIN, "(new method candidate LM27; cross-run, reads the LM04 meta-matrix through 2026-12-20)",
     "new method candidate LM27 (E7), checked by the same rules: states no quantity about decision-makers (R12); reads committed cells unchanged; written answers enter as one block and only through the readings' own cells (no respondent join, R08 not engaged); broad cells (more than three questions) left out by a rule tightened after a first run and stated; fixed-margins null; roles of cells authored by the lab (INFERRED)",
     "run", "A vendor treats each finding as its own fact. Topologically: at what depth do the lab's readings hold together, which questions are the backbone that joins them, and which readings stand apart?",
     "All gates", "63 readings about decision-makers (lab-self readings and the withdrawn one left out) × 23 questions (Q1–Q20, screeners, written block)", "the SUPPORTS and ROBUSTNESS cells of every reading, by the questions they rest on",
     "The lab's evidence about decision-makers, read as one shape", "Q-vector (components per depth q) against 999 curveball draws; eccentricity per reading; questions by the number of readings they hold",
     "Whether what decision-makers report is one structure seen from many sides or separate facts", "translation; rotation",
     "every reading and line used so far (cross-run), the questions in gate order", "Each insight is its own data point for a slide (INFERRED)",
     "Depends on the lab's authored roles; the written block joins all written readings by construction; the question incidence counts evidence, not effect sizes",
     S + "L08_lm27_q_analysis.py", outs("L20261221-08", "incidence.csv", "qvector.csv", "readings.csv", "questions.csv", "qanalysis.svg", "summary.csv")],
    ["L20261221-09", "holistic", "LM22", "Cluster permutation test of association between an output's vantage and the role of its evidence, re-read five runs on (all cells and out of sample)",
     GAIL, "(method candidate LM22, unchanged; cross-run, reads the LM04 meta-matrix through 2026-12-20)",
     "method candidate LM22, unchanged (E7): reads committed cells unchanged; today's cells not included; out-of-sample split (cells first produced 2026-12-16 to -20) fixed before results; cluster permutation keeps each output's cells together; BH over five operations; states no quantity about decision-makers (R12)",
     "run", "PT59 (2026-12-16): the vendor's own vantage never finds a limit. Five runs on, on all the evidence and on the evidence produced since: does the identity vantage still confirm, and does turning the view still find the limits?",
     "All gates", "381 evidence cells (SUPPORTS, ROBUSTNESS, CONTRASTS) of 154 outputs through 2026-12-20; 127 cells of 45 outputs first produced 2026-12-16 to -20",
     "the role of each evidence cell by the operation of its output (identity, inversion, mirror, rotation, translation)", "The lab's own evidence, split by the vantage that produced it",
     "Share of CONTRASTS with vs without each operation; 9,999 cluster permutations; BH; the same for SUPPORTS",
     "Whether looking from the vendor's own side can find where a belief about customers stops being true", "rotation; inversion",
     "vantage of the output (identity ↔ the turned views), across runs; in sample ↔ out of sample", "Our own data confirms what we know (INFERRED)",
     "Roles authored by the lab (INFERRED); outputs with several operations count under each; a reading about the lab's evidence, not decision-makers",
     S + "L09_lm22_vantage_reread.py", outs("L20261221-09", "operations.csv", "vantage.svg", "summary.csv")],
    ["L20261221-10", "holistic", "LM04", "Conceptually ordered meta-matrix across outputs (cross-case display), updated with today's cells",
     "Miles, M. B., Huberman, A. M., & Saldaña, J. (2014). Qualitative Data Analysis: A Methods Sourcebook (3rd ed.). SAGE, ch. 7–8",
     "(cross-run; method candidate LM04)", "states no quantity of its own (R12); status rule fixed 2026-12-04, unchanged; written beside structured is colour and never counts; earlier cells read unchanged from inputs/",
     "run", "Which readings now recur from another vantage point, on other questions, after today's analyses — and which met a limit?",
     "All gates", "every earlier lab output (2026-12-03 to -20), P6.S10 and Phase 5, plus today's nine", "the readings (patterns) and the evidence cells behind them",
     "The lab's own evidence, read across runs", "Status per pattern: emerging (>= 2 supporting outputs, >= 2 vantages, >= 2 source questions), candidate, withdrawn",
     "Whether a reading about decision-makers holds when seen from another side", "translation; rotation; inversion; mirror",
     "every operation and line used so far (cross-run)", "—", "Roles of cells are authored (INFERRED); the status rule counts vantages, not effect sizes",
     S + "L10_lm04_pattern_update.py", outs("L20261221-10", "meta_matrix.csv", "meta_matrix.svg", "summary.csv")],
    # ---------------------------------------------------------------- proposal_only
    ["P20261221-01", "proposal_only", "MK01", "Importance–performance analysis: what decision-makers call a valuable meeting (Q11) or a differentiator (Q13) against what salespeople arrive with (Q8) and the agenda they meet (Q14)",
     "Martilla, J. A., & James, J. C. (1977). Importance-performance analysis. Journal of Marketing 41(1), 77–79 (register)", "MK01:Q11_3+Q8_3__topbox; MK01:Q13_3__differentiator+Q14",
     "not expressible / rejected: MK01 has no combination in valid.csv — the gap between importance and performance is arithmetic between different questions and answer formats (R01, R11); the valued side and the received side are shown beside each other only as ranks across groups (CM04) or as mirrors",
     "proposal_only", "The vendor's favourite lens — the gap between what customers value and what they get — cannot be computed from group tables of different questions. Listed so the gap stays visible.",
     "Agree → Vision", "", "", "", "", "", "mirror", "valued ↔ received, across questions", "", "Blocked by rule (R01); respondent-level data would give each person's own importance and performance", "", ""],
    ["P20261221-02", "proposal_only", "LM14", "Procrustes concordance (PROTEST) between the correspondence maps of the person (Q8) and the paper (Q12)",
     "Gower, J. C. (1971); Jackson, D. A. (1995). Écoscience 2(3), 297–303; Anderson, M. J., & ter Braak, C. J. F. (2003)", "LM14:CM01:Q8_1+…+Q8_7 × CM01:Q12_1+…+Q12_9",
     "not run (duplicate): L20261211-08 already compared the group maps of Q8 and Q12 (CM03 maps, restricted permutations) and found them concordant after BH; a second reading on CM01 maps would re-read the same answers",
     "proposal_only", "Do the person and the paper place the 39 groups the same way? Answered on 2026-12-11 (L20261211-08); left out today to avoid a duplicate.",
     "Agree → Vision", "", "", "", "", "", "rotation", "person ↔ paper, as maps", "", "Duplicate of L20261211-08 (Q8–Q12 concordant); kept for the record", "", ""],
    ["P20261221-03", "proposal_only", "LM06", "Engine gaps carried: trend on Q9, Q10, Q16 (no top-box field, P20261220-02); CM04 with any Q7 item; CM04 Q8 × Q14; Q19 top-box field",
     "Cochran, W. G. (1954); Armitage, P. (1955); Robinson, W. S. (1950); Spearman, C. (1904)", "LM06:Q9__topbox; LM06:Q10__topbox; LM06:Q16__topbox; CM04:Q7_4+Q4_2__topbox; CM04:Q8_k__topbox+Q14; CM04:Q12_k__top2+Q19_k__topbox",
     "not expressible (carried): the data register holds no __topbox field for Q9, Q10, Q16 or Q19; valid.csv holds no CM04 combination with Q7 items or of Q8 with Q14. Today's L20261221-04 read Q9, Q10, Q16 through DS03 (descriptive) instead",
     "proposal_only", "Carried unchanged so the gaps stay visible: whether the Q16 step along contact frequency (L20261221-04) survives a trend test needs the field.",
     "Access → Case", "", "", "", "", "", "rotation; translation", "across groups", "", "Gap: fix/ branch to scripts/p6_build_inventory.py (carried since 2026-12-18)", "", ""],
]

NEW_CANDIDATES = [{
    "method_id": "LM27", "discipline": "Algebraic topology; social network analysis",
    "method": "Q-analysis (Atkin) of a readings × questions incidence: Q-vector, eccentricity and the conjugate complex, against a fixed-margins (curveball) null",
    "question": "At what depth do the lab's readings hold together through shared questions, which questions form the backbone, and which readings stand apart?",
    "arity": "readings × questions incidence (from committed evidence cells)", "formats": "binary incidence", "min_level": "nominal (binary)", "needs_partition": "no",
    "operation": "translate; rotate", "needs_respondent_level": "no",
    "output": "Q-vector (q-connected components among simplices of dimension >= q, q = 0 … max); eccentricity (q̂ − q̌)/(q̌ + 1) per reading; questions by the number of readings they hold; observed components at q = 1, 2 and the largest 1-component against curveball draws keeping row and column totals",
    "caveat": "Describes the lab's authored evidence, not decision-makers (R12); broad cells over many questions must be left out or they join everything by construction; components depend on how questions are blocked (written answers as one block)",
    "citation": ("Atkin, R. H. (1974). Mathematical Structure in Human Affairs. Heinemann; Atkin, R. H. (1977). Combinatorial Connectivities in Social Systems. Birkhäuser; "
                 "Freeman, L. C. (1980). Q-analysis and the structure of friendship networks. International Journal of Man-Machine Studies 12(4), 367–378; Johnson, J. H. (1983). "
                 "Q-analysis: a theory of stars. Environment and Planning B 10(4), 457–469"),
    "prerequisites_testable": "(1) the incidence is built only from committed evidence cells read unchanged, with their checksum; (2) the column set and the rule for broad cells are stated, and any change after a first run is reported; (3) readings about the lab's own evidence and withdrawn readings are left out; (4) the null keeps row and column totals and its seed is fixed; (5) no survey count is recomputed and no respondent attribute is used",
    "origin": "new (analysis lab)", "proposed_on": DATE, "first_used_by": "L20261221-08", "status": "candidate — not in method_register.csv; for Scott"}]
REUSE = {"LM04": ("L20261221-10", "used again unchanged by"), "LM06": ("L20261221-02", "used again unchanged by"), "LM22": ("L20261221-09", "used again unchanged by"),
         "LM26": ("L20261221-06", "used again unchanged by")}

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
    for r in rows:
        if r["method_id"] in REUSE:
            oid, phrase = REUSE[r["method_id"]]
            base = r["status"].split(f"; {phrase} {oid}")[0]
            r["status"] = base + f"; {phrase} {oid} ({DATE})"
    have = {r["method_id"] for r in rows}
    for n in NEW_CANDIDATES:
        if n["method_id"] not in have:
            rows.append({c: n.get(c, "") for c in cols})
    with open(mc, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
