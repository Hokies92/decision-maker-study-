#!/usr/bin/env python3
"""write_analyses.py — the authored catalogue of the 2026-12-15 run: one row per analysis (and per proposal_only item), with Scott's
five-part frame (scope, items compared, vantage point, scale, stakes for the customer), the operation and the line of demarcation.
Text here is authored, not computed: it holds no result numbers (those live in each output's data file and are read by
build_report.py). Question wording quoted VERBATIM from 01_instrument_reconstruction/question_map.csv.
Also appends today's new method candidate (LM20) to exploration/lab/method_candidates.csv if it is not there yet, and notes the unchanged
re-use of LM04, LM18 and LM19. Structure carried from the 2026-12-14 run (commit 83960a2).
Usage: python3 -I exploration/lab/runs/2026-12-15/scripts/write_analyses.py
"""
import csv
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
ROOT = Path(__file__).resolve().parents[5]
DATE = "2026-12-15"
S = f"exploration/lab/runs/{DATE}/scripts/"
O = f"exploration/lab/runs/{DATE}/outputs/"
F = ["output_id", "lane", "method_id", "method", "citation", "combo_id", "rule_check", "status", "question", "gate", "scope", "items_compared",
     "vantage_point", "scale", "stakes_for_customer", "operation", "line_of_demarcation", "vendor_view_INFERRED", "limits", "script", "outputs"]
G39 = "39 groups (n >= 25) of 11 non-overlapping dimensions"
LEVELS = "Level — combined (C-level 52, Vice president 42, Director 151, Manager 74); within IT (C-level 34, Director 70, Manager 44; Vice president 12 shown only) and business (Vice president 30, Director 81, Manager 30; C-level 18 shown only)"
S5 = "S5 'In which of the following stages of 'hS5Piping' decision-making are you currently involved?' (VERBATIM; piped word MISSING, routing R10)"
S6 = "S6 'We are also interested in your involvement in IT decision-making. In what stages of the IT decision-making process are you involved?' (VERBATIM; business decision-makers, 159)"
Q13 = "Q13 'How important and differentiating are the following for a meeting with a vendor sales person?' (VERBATIM): nine qualities, answers 'Not important' / 'Important, but not a differentiator' / 'Important, and a differentiator'"
Q20 = "Q20 'Do you have a purchase limit? If so, what is it?' (VERBATIM): 'No purchase limit' / 'Yes, purchase limit and I'm willing to share' / 'Yes, purchase limit and I'm not willing to share' (source spelling 'Im'; 'Don't know/Not applicable' excluded)"
WRITTEN = ("Q21 'What most differentiates a vendor/supplier from their competition?'; Q22/Q23 'Thinking about all of your vendors/suppliers, which 3 companies have sales teams you find MOST / LEAST effective and please share your thoughts on why'; "
           "Q24/Q25 'Thinking about your BEST / WORST vendor/supplier relationships, who is your primary point of contact…and why?' (VERBATIM, abridged)")
BH = "Benjamini, Y., & Hochberg, Y. (1995). Controlling the false discovery rate. JRSS B 57(1), 289–300"
GELMAN = "Gelman, A., Carlin, J. B., Stern, H. S., Dunson, D. B., Vehtari, A., & Rubin, D. B. (2013). Bayesian Data Analysis (3rd ed.). CRC Press"


def outs(oid, *names):
    return "; ".join(O + f"{oid}_{n}" for n in names)


ROWS = [
    ["L20261215-01", "analytical", "IS02", "Source significance flags",
     "Source: the publisher's significance comments in the survey tables (02_data_inventory/significance.csv); re-test: Agresti, A. (2013). Categorical Data Analysis (3rd ed.). Wiley, §3.2; " + BH + "; Theil, H. (1970). On the estimation of relationships involving qualitative variables. American Journal of Sociology 76(1), 103–154 (uncertainty coefficient)",
     "IS02:S2; IS02:S3; IS02:S2_S3_combined; IS02:S5_1 … S5_5; IS02:S6_1 … S6_5; IS02:S7_Revenue; IS02:S8_Bucketed; IS02:S10; IS02:S11",
     "valid_with_condition (valid.csv): R06 — non-overlapping groups of one dimension only; R05 — groups below n = 25 on the item's base dropped; R15 — a re-test is reported only when every expected count >= 5; definitional cells (an item crossed with the dimension it defines or is asked within) excluded before results; BH across all re-tests", "run",
     "Identity: the study's publisher read the Target tables and flagged where kinds of decision-maker differ in who they are — their decision stages, level, company and contact with salespeople. Which of those flags survive the lab's rules, and does the lab find any difference the publisher missed?",
     "Target", "Every non-overlapping dimension × every Target item with an IS02 combination; groups with n >= 25 on the item's base",
     S5 + " (S5_1–S5_5); " + S6 + " (S6_1–S6_5); S2 'Which of the following most closely describes your position?', S3 'Which title best describes your position at your organization?' (and the combined level); S7 revenue, S8 employees, S10 'How frequently do you engage with a vendor sales person?', S11 'To whom does your company sell primarily?' (VERBATIM stems)",
     "The study's author, reading its own segment tables at the Target gate",
     "Source flag (significant / not) beside a chi-square re-test on reconstructed counts; BH; Cramér's V and uncertainty coefficient as effect sizes",
     "Whether a vendor's targeting keys (title, size, contact) tell it which decisions a person takes part in",
     "identity; mirror", "the publisher's vantage vs the lab's corrected vantage, at the Target gate (every non-overlapping dimension)",
     "The segment map tells you who decides what (lexicon L01: ideal customer profile; persona; L22: economic buyer)",
     "Counts reconstructed from shares; the source's test, threshold and correction are unknown (MISSING), so 'source only' means 'does not survive the lab's rules', not 'wrong'; 34 cells fail R15 and are not tested; groups, not people (R07)",
     S + "L01_is02_target_flags.py", outs("L20261215-01", "flags.csv", "flags.svg", "summary.csv")],
    ["L20261215-02", "analytical", "LM18", "Merging p-values under arbitrary dependence (Vovk–Wang averaging), over per-item ordinal comparisons — translated to the gates before the meeting",
     "Vovk, V., & Wang, R. (2020). Combining p-values via averaging. Biometrika 107(4), 791–808; Liu, Y., & Xie, J. (2020). Cauchy combination test. JASA 115(529), 393–402 (sensitivity only); Brunner, E., & Munzel, U. (2000). Biometrical Journal 42(1), 17–25",
     "LM18 over IS04:Q2, IS04:Q3_1 … Q3_6, IS04:Q4_1 … Q4_4, IS04:Q5, IS04:Q6, IS04:Q10 (each IS04 combination valid; checked)",
     "method candidate (LM18), used again unchanged: per-item comparisons on ordered one-answer or grid items between non-overlapping groups (R06), n >= 25 (R05); merger valid under any dependence (R04 respected); orientation 'less open to vendors' authored before results; every level as focal (control adopted 2026-12-14); merger toward 'more open' added after the first run (stated)", "run",
     "PT43 reads that the C-level reports the better experience from the meeting to the case. Translated along the gates: before the meeting — spending with strategic providers, responding to contact, acting on referrals, screening, appointments, follow-on meetings — does the top again answer most favourably to vendors?",
     "Baseline → Access → Agree", LEVELS.replace("Vice president 12 shown only", "Vice president 12 not compared").replace("C-level 18 shown only", "C-level 18 not compared"),
     "Q2 'Does your firm generally spend more money with strategic providers than with other vendors?'; Q3 'How likely are you to respond to each method of being contacted by a vendor sales person?' (six methods); Q4 'How often do you initiate a meeting after the following types of referrals?' (four); Q5 'In your best estimate, what percentage of the requests to meet with you are screened out by a staff member or administrative staff member?'; Q6 'In a typical week, how many vendor sales person appointments do you accept?'; Q10 'Only thinking about your initial meeting with a vendor sales person, in general how often do you accept follow-on meetings?' (VERBATIM)",
     "Each level of decision-maker against every other level, before and at the first meeting",
     "One-sided Brunner–Munzel p per item; merged p (2 × mean, e × geometric mean, Bonferroni), valid under any dependence, in both directions",
     "Whether the top's favourable answers are about the meeting onward or about everything a vendor asks of them",
     "translation; rotation", "role level, each level as the focal group, translated from Agree → Case to Baseline → Access",
     "Executives are hard to reach; go through the gatekeeper (lexicon L06: gatekeeper; L22: economic buyer)",
     "Mergers valid under any dependence are conservative; the smallest of three mergers in two directions is reported (a factor of up to 6 is stated); Q3, Q4, Q6 are the answers behind PT10; counts reconstructed; answer style not separable from experience (R04)",
     S + "L02_lm18_top_before_meeting.py", outs("L20261215-02", "items.csv", "merged.csv", "merged.svg", "summary.csv")],
    ["L20261215-03", "analytical", "IS04", "Chi-square test of homogeneity (with IS03 two-proportion tests)",
     "Agresti, A. (2013). Categorical Data Analysis (3rd ed.). Wiley, §3.2 and §2.4; Wilson, E. B. (1927). JASA 22(158), 209–212; " + BH,
     "IS04:Q20_PurchaseLimit; IS03:S6_1 … S6_5",
     "valid (valid.csv); tests within one level dimension at a time (R06); n >= 25 (R05); R15 with a fallback stated before results ('no limit' vs 'a limit'); the share unwilling to say is a ratio of two answers of one question on one base (R01 not engaged); decision-stage groups overlap (R06) and are shown, never tested", "run",
     "PT42 says signing authority is not at the top. Rotated from the Target gate to the Case gate: by level, who has no purchase limit — and among business decision-makers, who takes part in choosing vendors and authorizing IT purchases?",
     "Target → Case", LEVELS + "; decision-stage groups (overlapping) shown",
     Q20 + "; " + S6 + ": S6_1 'Setting budgets', S6_2 'Setting strategy', S6_3 'Choosing vendors', S6_4 'Authorizing purchases', S6_5 'Project management' (prefix 'Business Decision Maker - ')",
     "The decision-maker's own purchase limit, and the business decision-maker's part in IT decisions, level by level",
     "Share of substantive answers with Wilson intervals; chi-square of homogeneity; two-proportion z with BH",
     "Whether 'go to the top' finds the person who can sign without asking anyone",
     "rotation; translation", "role level: purchase limit (Case) and IT decision stages of business decision-makers (Target), beside S5 (2026-12-14)",
     "Find the economic buyer — the one with signing authority and no limit (lexicon L22: economic buyer, signing authority)",
     "Q20 three-answer table fails R15 in every dimension (fallback used); 'no limit' is self-reported; business C-level (18) and IT vice presidents (12) shown only; counts reconstructed",
     S + "L03_is04_purchase_limit_by_level.py", outs("L20261215-03", "q20.csv", "s6.csv", "tests.csv", "limit.svg", "summary.csv")],
    ["L20261215-04", "analytical", "QL01", "Qualitative content analysis (gate layer)",
     "Mayring, P. (2014). Qualitative Content Analysis: Theoretical Foundation, Basic Procedures and Software Solution. Klagenfurt; Krippendorff, K. (2019). Content Analysis (4th ed.). SAGE",
     "QL01:CODE:gate",
     "valid (valid.csv); written answers only (R08); respondents with a codable answer in each frame; separation only beyond 1.96 × the worst-case SE (frames partly written by the same people); three sales-team comparisons added after the first run (stated)", "run",
     "Where along the gates do decision-makers place what they write — when asked in the abstract what sets a vendor apart, and when remembering their best and worst sales teams and relationships?",
     "Written (cross-gate)", "Respondents with a codable answer: Q21 289, Q22 115, Q23 87, Q24 112, Q25 106", WRITTEN + "; Phase 5 gate codes",
     "The decision-maker answering in the abstract, then remembering",
     "Share of respondents whose answer is placed at each gate; worst-case SE separation",
     "Whether what decision-makers say sets a vendor apart is where they remember vendors winning or losing them",
     "translation; mirror; rotation", "abstract (Q21) vs remembered (Q22–Q25) along the gates; best vs worst; sales team vs primary contact",
     "What customers tell us matters is what they experience from us (lexicon L03: value proposition; L26: win/loss analysis)",
     "One coder (INFERRED); the contact questions (Q24, Q25) ask about the relationship and their answers sit at Relationship by the question's frame; L20261206-05 read the same layer per answer — today per respondent, with the team/contact rotation",
     S + "L04_ql01_gates_abstract_remembered.py", outs("L20261215-04", "gates.csv", "pairs.csv", "gates.svg", "summary.csv")],
    ["L20261215-05", "analytical", "QL02", "Critical incident technique (who × where × effective/ineffective)",
     "Flanagan, J. C. (1954). The critical incident technique. Psychological Bulletin 51(4), 327–358; Weiner, B. (1985). Psychological Review 92(4), 548–573; Agresti, A. (2013). Categorical Data Analysis (3rd ed.). Wiley, §3.5 (Fisher's exact test)",
     "QL02:CODE:attribution; QL02:CODE:gate",
     "valid (valid.csv); written answers only (R08); answers attributed to exactly one of salesperson / organisation tested, answers attributed to both shown; R15 with a Fisher fallback stated before results; separation beyond the worst-case SE", "run",
     "PT46 says credit and blame land on different shoulders. Located along the gates: when a sales team is remembered as most or least effective, is the salesperson blamed at the meeting and the vendor organisation credited after the sale?",
     "Agree → Relationship", "Codable answers: Q22 115, Q23 87 (tested); Q24 112, Q25 106 (attribution mix shown)", WRITTEN + "; Phase 5 attribution and gate codes of the same answer",
     "The decision-maker remembering an incident: who acted, and where in the sale it happened",
     "Answers by attribution × primary gate; Fisher's exact test (Agree vs other gates); worst-case SE separation best vs worst",
     "Whether a vendor that loses fixes the person in the meeting or the organisation behind the relationship",
     "mirror; rotation", "best ↔ worst sales team, salesperson vs vendor organisation, located along the gates",
     "Deals are won and lost by the rep (lexicon L26: win/loss analysis; L25: account manager)",
     "Few salesperson-attributed answers in the team questions (17 per frame); one coder (INFERRED); two tests, unadjusted p reported beside each other; the contact questions cannot locate incidents (their gate is set by the question)",
     S + "L05_ql02_who_where_incidents.py", outs("L20261215-05", "incidents.csv", "tests.csv", "who_where.svg", "summary.csv")],
    ["L20261215-06", "analytical", "DS07", "Difference between two items of the same question (with Fréchet bounds within the question)",
     "Agresti, A. (2013). Categorical Data Analysis (3rd ed.). Wiley; Fréchet, M. (1951). Sur les tableaux de corrélation dont les marges sont données. Annales de l'Université de Lyon 3(14), 53–77",
     "DS07:S5_3+S5_4; DS07:S5_1+S5_4; DS07:S5_2+S5_3; DS07:S6_3+S6_4",
     "valid (valid.csv); two items of one question, same people, same base (R01, R11 not engaged); robust only beyond 1.96 × worst-case SE; Fréchet bounds on people inside one question; every group read alone, never compared (R06 not engaged)", "run",
     "Mirror at the Target gate: the vendor separates the person who chooses from the 'economic buyer' who signs. Inside one question, are decision-makers who choose vendors the same people as those who authorize purchases — and how many choose without signing?",
     "Target", "All 319 and " + G39 + "; S6: business decision-makers (159) and their groups with n >= 25",
     S5 + ": S5_1 'Setting or managing budgets', S5_2 'Requirements definition', S5_3 'Choosing/recommending vendors', S5_4 'Authorizing purchases'; " + S6 + ": S6_3 'Choosing vendors', S6_4 'Authorizing purchases'",
     "Each kind of decision-maker, reading its own answer to one question",
     "Difference of two shares from the same people (worst-case SE); Fréchet bounds on the share in one stage but not the other",
     "Whether a vendor that finds the signer has found the people who choose",
     "mirror; inversion", "chooser ↔ signer inside one question (Target), every group",
     "Find the economic buyer; the rest are influencers (lexicon L22: economic buyer, signing authority)",
     "Bounds, not point values: the overlap between stages is unknown inside the bounds; S5 piping unknown (R10, MISSING); groups read alone; S6 rows for level groups repeat the business level groups",
     S + "L06_ds07_choose_vs_sign.py", outs("L20261215-06", "pairs.csv", "mirror.svg", "summary.csv")],
    ["L20261215-07", "holistic", "LM19", "Adjusted Rand index between partitions (on CM02 clusterings of the groups), restricted permutation null — the rest of the Target gate",
     "Hubert, L., & Arabie, P. (1985). Comparing partitions. Journal of Classification 2(1), 193–218; Ward, J. H. (1963). JASA 58(301), 236–244; Anderson, M. J., & ter Braak, C. J. F. (2003). J. Statist. Comput. Simul. 73(2), 85–113; " + BH,
     "LM19 over CM02:S2, CM02:S3, CM02:S5_1+…+S5_6, CM02:S6_1+…+S6_7, CM02:S7_Revenue, CM02:S10, CM02:S11 against CM02 for Q1–Q19 (listed in the data file)",
     "method candidate (LM19), used again: each partition from a valid CM02 combination; groups of a question's own dimension and groups with n < 25 on its base removed before results; only partitions compared (R01); groups, not people (R07); k = 3, k = 4 robustness; BH over 154 pairs", "run",
     "PT45 says who decision-makers are does not sort them the way their experience does — read on one Target question. Does ANY 'who they are' question (level, IT stages, revenue, contact with salespeople, own customers) sort the kinds of decision-maker into the same types as later questions?",
     "Target → Case", "Up to 39 groups per pair (kept groups listed in the data file)",
     "S2, S3, S5, S6, S7, S10, S11 (Target) and Q1–Q19, each question's full answer profile (VERBATIM stems in question_map.csv)",
     "Every kind of decision-maker, typed afresh by who they are and then by what they experience",
     "Adjusted Rand index against a restricted-permutation null; BH",
     "Whether a vendor's targeting segments predict the experience its customers will report",
     "translation; rotation", "Target questions' types against every later question's types (Target → Case)",
     "Segment by who they are and the experience follows (lexicon L01: ideal customer profile; persona)",
     "Fewer groups for S2, S3 and S6 (19–25); ARI depends on k; same people answer every question (R07); 999 draws per pair",
     S + "L07_lm19_target_types.py", outs("L20261215-07", "pairs.csv", "types.svg", "summary.csv")],
    ["L20261215-08", "holistic", "CM01", "Correspondence analysis (concatenated table)",
     "Greenacre, M. (2017). Correspondence Analysis in Practice (3rd ed.). CRC Press, ch. 18; Benzécri, J.-P. (1973). L'Analyse des Données. Dunod",
     "CM01:Q13_1+Q13_2+Q13_3+Q13_4+Q13_5+Q13_6+Q13_7+Q13_8+Q13_9",
     "valid (valid.csv); one question, one scale, one base (R01, R11); groups, not people (R07); null of independent multinomial draws stated before results; subsample (without replacement) null added after the first run (stated)", "run",
     "Seen as one map rather than item by item: along which axis do the kinds of decision-maker separate in what sets a meeting apart — and is there more spread than drawing groups from the same 319 gives?",
     "Vision", G39 + " × 27 columns (nine qualities × three answers)", Q13,
     "All kinds of decision-maker at once, on what sets a meeting apart",
     "Principal inertias and contributions; total inertia against two sampling nulls",
     "Whether a vendor needs a different meeting for each segment, or one meeting done well",
     "rotation; identity", "the published groups on one map of Q13 (every non-overlapping dimension)",
     "Personalise the pitch by persona (lexicon L02: messaging; personalization)",
     "Counts reconstructed; groups share people and one person answers all nine items, so both nulls are descriptive; axes beyond the first carry little inertia",
     S + "L08_cm01_differentiator_map.py", outs("L20261215-08", "coords.csv", "inertia.csv", "map.svg", "summary.csv")],
    ["L20261215-09", "holistic", "LM20 (new)", "Bayesian surprise map (Correll & Heer), every gate × every group",
     "Correll, M., & Heer, J. (2017). Surprise! Bayesian weighting for de-biasing thematic maps. IEEE Transactions on Visualization and Computer Graphics 23(1), 651–660; Itti, L., & Baldi, P. (2009). Bayesian surprise attracts human attention. Vision Research 49(10), 1295–1306; Spiegelhalter, D. J. (2005). Funnel plots for comparing institutional performance. Statistics in Medicine 24(8), 1185–1202",
     "LM20 over DS02:<several-answer options> and DS03:<grid and frequency items> (77 fields, listed in the data file; each combination valid, checked)",
     "new method: each cell is one group against all 319 on one field; no arithmetic across fields of different questions (R01); finite-population funnel because groups are part of the same 319; models and prior fixed before results; tallies by gate and dimension count separate cells; groups, not people (R07)", "run",
     "Inversion of how a vendor reads a segment table: the biggest gap catches the eye. Across every gate and every published group, where do kinds of decision-maker depart from the whole by more than their size makes expected — and are those the biggest gaps?",
     "Target → Case", G39 + " × 77 fields",
     "S5_1–S5_5; Q1_1–Q1_10; Q3, Q4 (Frequently); Q7_1–Q7_7; Q8 (Frequently), Q9, Q10; Q11_1–Q11_6; Q12 (Agree + Strongly agree); Q13 (Important, and a differentiator); Q15_1–Q15_6; Q16 (Frequently); Q19 (Very important; Q19_4 quality-control item excluded) — VERBATIM item texts in the data file",
     "Every kind of decision-maker against the whole, at every gate",
     "Surprise in bits (KL divergence of posterior from prior over two models), signed by direction",
     "Whether the segment differences a vendor acts on are real departures or small-group noise",
     "inversion; translation", "the vendor's eye (biggest gap) vs surprise (departure beyond sampling), every gate × every dimension",
     "The biggest gap in the crosstab is the insight (lexicon L01: persona; segment)",
     "Two models only (surprise saturates at 1 bit); the funnel ignores within-person correlation and the overlap of groups across dimensions beyond the finite-population factor; top 5% is a reading threshold, not a test",
     S + "L09_lm20_surprise_map.py", outs("L20261215-09", "cells.csv", "surprise.svg", "summary.csv")],
    ["L20261215-10", "holistic", "LM04", "Conceptually ordered meta-matrix across outputs (cross-case display)",
     "Miles, M. B., Huberman, A. M., & Saldaña, J. (2014). Qualitative Data Analysis: A Methods Sourcebook (3rd ed.). SAGE, ch. 7–8",
     "(cross-run; no inventory combination)",
     "method candidate (LM04), unchanged status rule since 2026-12-04; earlier cells read unchanged from inputs/; one earlier output (L20261205-04) re-read for a new pattern (assembled across runs, flagged)", "run",
     "Which readings now recur from another vantage point, on other questions, after today's analyses — and which met a contrast?",
     "Target → Case; written", "Every pattern and every output since 2026-12-03 (P6.S10 and Phase 5 included)", "Patterns PT01–PT52 × outputs (meta-matrix)",
     "The lab reading its own evidence across runs",
     "Cells by role (supports, robustness, mirror, colour, contrasts, withdrawn); status by the fixed rule",
     "Which readings about decision-makers are steady enough to show a vendor",
     "translation; rotation; inversion; mirror", "every operation and line used so far (cross-run)",
     "(none — a reading about the lab's evidence)",
     "Pattern statements INFERRED; roles authored; 'tested' reported, not used for status",
     S + "L10_lm04_pattern_update.py", outs("L20261215-10", "meta_matrix.csv", "meta_matrix.svg", "summary.csv")],
    # ---------------------------------------------------------------- proposal_only
    ["P20261215-01", "proposal_only", "(new) Bivariate respondent cross", "Purchase limit among those who authorize purchases, person by person",
     "Agresti, A. (2013). Categorical Data Analysis (3rd ed.). Wiley, ch. 2",
     "S5_4 × Q20_PurchaseLimit by respondent", "rejected (R04): needs each person's answers to both questions; the structured source holds group tables only", "proposal_only",
     "PT42 and PT49 meet here: of the people who authorize purchases, how many have no limit — and are they the C-level? Today's reading is the stage group's own Q20 table (shown, not tested).",
     "Target → Case", "", "", "", "", "", "mirror", "participation vs authority, person by person", "",
     "The group table 'Authorizing purchases' gives the Q20 distribution of authorizers but not their levels; respondent-level structured data would answer it", "", ""],
    ["P20261215-02", "proposal_only", "NS01", "Centrality on three graphs over the same questions: the designer's links, the vendor vocabulary's co-citations, the groups' shared types",
     "Freeman, L. C. (1978). Centrality in social networks: conceptual clarification. Social Networks 1(3), 215–239; Bonacich, P. (1987). American Journal of Sociology 92(5), 1170–1182",
     "NS01:THREAD-GRAPH (only the designer's graph is in the engine)", "not expressible: valid.csv holds NS01 for the instrument's thread graph only", "proposal_only",
     "Which questions are central to the vendor's vocabulary but peripheral in how decision-makers sort themselves, and the reverse?",
     "Target → Case", "", "", "", "", "", "inversion", "designer vs vendor vocabulary vs decision-makers' types", "",
     "Gap: engine entries for NS01 on the lexicon co-citation graph and on the LM19 concordance graph (fix/ branch); L20261211-09 (NS02) read three graphs as communities, not centrality", "", ""],
    ["P20261215-03", "proposal_only", "CM01", "Correspondence analysis of written codes (carried from P20261214-04)",
     "Greenacre, M. (2017). Correspondence Analysis in Practice (3rd ed.). CRC Press",
     "CM01 on written codes (abstract × best × worst)", "not expressible: valid.csv holds CM01 combinations for structured fields only", "proposal_only",
     "On one map, which behaviours and gates sit with the abstract, which with the best and which with the worst?",
     "Written (cross-gate)", "", "", "", "", "", "rotation", "abstract vs best vs worst (written)", "",
     "Gap: an engine entry for CM01 on written codes; today's L20261215-04 reads the gate layer without a map", "", ""],
    ["P20261215-04", "proposal_only", "CM04", "Q15 reasons for walking away across groups (carried from P20261214-01)",
     "Spearman, C. (1904). American Journal of Psychology 15(1), 72–101; Robinson, W. S. (1950). American Sociological Review 15(3), 351–357",
     "CM04:Q15_2+Q18__self_built", "not expressible: valid.csv holds no CM04 combination with any Q15 item", "proposal_only",
     "Does 'I could not envision how the value would be delivered' travel with groups that are left to build the case themselves?",
     "Vision → Case", "", "", "", "", "", "rotation", "Q15 reasons × Q18 rungs across groups", "",
     "Gap: CM04 entries for Q15 items (fix/ branch to scripts/p6_build_inventory.py)", "", ""],
    ["P20261215-05", "proposal_only", "(new) Fréchet–Hoeffding bounds across two questions", "Bounds on the share who both receive and value a thing (carried from P20261214-02)",
     "Fréchet, M. (1951). Annales de l'Université de Lyon 3(14), 53–77; Duncan, O. D., & Davis, B. (1953). American Sociological Review 18(6), 665–666",
     "(none)", "rejected (R01): the lower bound max(0, a + b − 1) adds shares of two different questions", "proposal_only",
     "PT35 is ecological. Within one group, could the people who meet a prepared salesperson (Q8) and those who call a business-problem meeting a differentiator (Q13) be the same, or must they differ? (Today's L20261215-06 uses the same bounds inside one question, where R01 is not engaged.)",
     "Agree → Vision", "", "", "", "", "", "inversion", "groups vs people", "",
     "Needs a rule decision: bounds (not point values) across two questions answered by the same group", "", ""],
    ["P20261215-06", "proposal_only", "SM05", "Response-style check (carried from P20261214-05)",
     "Baumgartner, H., & Steenkamp, J.-B. E. M. (2001). Response styles in marketing research. JMR 38(2), 143–156",
     "SM05 on grids, by respondent", "rejected (R04): needs each person's answers; the structured source holds group tables only", "proposal_only",
     "Is the C-level's favourable answering — at Access today (L20261215-02) as from the meeting onward (L20261214-03) — a response style rather than experience?",
     "Access → Case", "", "", "", "", "", "rotation", "groups × scales, person by person", "",
     "Without respondent-level structured data the question stays open", "", ""],
    ["P20261215-07", "proposal_only", "EC05", "Monetary cost of lost or stalled decisions (carried from P20261214-07)",
     "Dixon, M., & McKenna, T. (2022). The JOLT Effect. Portfolio",
     "EC05:Q15_1 … Q15_8; EC05:Q18__self_built", "needs_data (valid.csv): R09 — money figures need money data", "proposal_only",
     "What does a stalled decision cost the decision-maker and the vendor? (Q20's disclosed limits, 23 answers, are below n = 25 and not money at stake.)",
     "Vision → Case", "", "", "", "", "", "translation", "Vision → Case", "",
     "Would need deal value or cost-of-delay data that this study never collected", "", ""],
]

LM20 = {"method_id": "LM20", "discipline": "Visualization and Bayesian inference (de-biasing displays)",
        "method": "Bayesian surprise map (Correll & Heer), group against the whole, field by field",
        "question": "Where does a group depart from the whole by more than its size makes expected — and is that where the biggest gaps are?",
        "arity": "cohort_matrix (one field at a time)", "formats": "several; grid; one (one share per field: an option or a stated top box)", "min_level": "nominal (a share)", "needs_partition": "no",
        "operation": "invert; translate", "needs_respondent_level": "no",
        "output": "Per cell: base-rate likelihood 1 − |gap|, de Moivre funnel likelihood 2(1 − Φ(|z|)) with a finite-population z, posterior over the two models from a 0.5/0.5 prior, surprise = KL(posterior‖prior) in bits, signed by direction; top-5% cells against top-5% gaps",
        "caveat": "Surprise saturates at 1 bit with two models; the funnel treats a group as a simple random subsample of the 319 (ignores within-person correlation and the overlap of dimensions); top 5% is a reading threshold, not a test; tallies across fields count separate cells and never add values of different questions (R01)",
        "citation": "Correll, M., & Heer, J. (2017). Surprise! Bayesian weighting for de-biasing thematic maps. IEEE TVCG 23(1), 651–660; Itti, L., & Baldi, P. (2009). Vision Research 49(10), 1295–1306; Spiegelhalter, D. J. (2005). Statistics in Medicine 24(8), 1185–1202",
        "prerequisites_testable": "(1) each field has a DS02 or DS03 combination in 06_visualization/inventory/valid.csv; (2) the share counted per field (option or top box) is stated before results; (3) groups are n >= 25 on the field's base (R05) and drawn from the exclusive tabulated dimensions; (4) models and prior fixed before results; (5) no value is combined across fields of different questions (R01)",
        "origin": "new (analysis lab)", "proposed_on": DATE, "first_used_by": "L20261215-09", "status": "candidate — not in method_register.csv; for Scott"}

REUSE = {"LM04": ("L20261215-10", "used again unchanged by"), "LM18": ("L20261215-02", "used again unchanged by"),
         "LM19": ("L20261215-07", "used again, with the groups restricted per question, by")}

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
    if not any(r["method_id"] == LM20["method_id"] for r in rows):
        rows.append({k: LM20.get(k, "") for k in cols})
    for r in rows:
        if r["method_id"] in REUSE:
            oid, phrase = REUSE[r["method_id"]]
            base = r["status"].split(f"; {phrase} {oid}")[0]
            r["status"] = base + f"; {phrase} {oid} ({DATE})"
    with open(mc, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
