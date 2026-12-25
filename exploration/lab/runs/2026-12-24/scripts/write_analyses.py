#!/usr/bin/env python3
"""write_analyses.py — the authored catalogue of the 2026-12-24 run: one row per analysis (and per proposal_only item), with Scott's
five-part frame (scope, items compared, vantage point, scale, stakes for the customer), the operation and the line of demarcation.
Text here is authored, not computed: it holds no result numbers (those live in each output's data file and are read by
build_report.py). Question wording quoted VERBATIM from 01_instrument_reconstruction/question_map.csv (abridged where marked).
Two new method candidates today (LM29 two one-sided tests for equivalence; LM30 Hasse diagram technique / product order), appended to
exploration/lab/method_candidates.csv with citations and testable prerequisites; notes the unchanged re-use of LM04, LM16 and LM28.
Structure carried from the 2026-12-23 run (commit 8d21293).
Usage: python3 -I exploration/lab/runs/2026-12-24/scripts/write_analyses.py
"""
import csv
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
ROOT = Path(__file__).resolve().parents[5]
DATE = "2026-12-24"
S = f"exploration/lab/runs/{DATE}/scripts/"
O = f"exploration/lab/runs/{DATE}/outputs/"
F = ["output_id", "lane", "method_id", "method", "citation", "combo_id", "rule_check", "status", "question", "gate", "scope", "items_compared",
     "vantage_point", "scale", "stakes_for_customer", "operation", "line_of_demarcation", "vendor_view_INFERRED", "limits", "script", "outputs"]
G39 = "39 groups (n >= 25) of 11 non-overlapping dimensions"
Q11Q13 = ("Q11 'What would you consider a valuable meeting with a vendor sales person?' (several answers: Q11_1 … Q11_6, e.g. 'The meeting helps me think about how to "
          "solve a business problem.', 'The meeting paints a clear picture for a future vision I'd like to ach[ieve]…', 'The sales person clearly shows they understand my business "
          "issues and…'); Q13 'How important and differentiating are the following for a meeting with a vendor sales person?' (Q13_1 … Q13_9; 'Not important' / 'Important, but not a "
          "differentiator' / 'Important, and a differentiator') (VERBATIM, abridged; full wording in the data file)")
Q17Q18 = ("Q17 'Which of the following best describes the process of developing a business case to justify investment for you/your organization?' (1 'Very easy, we do it all the "
          "time' … 5 'We don't have the capability to do this work, we would need external help for this'); Q18 'Considering the materials that vendors typically provide you with, which "
          "of the following best describe how well those materials helps you develop convincing reasons to invest?' (1 'It would be a simple task…' … 5 'Limited materials were provided. "
          "We had to do all of the business justification ourselves.') (VERBATIM, abridged; source spelling)")
Q19 = ("Q19 'How important are the following attributes for shaping a vision into a clear program plan?' Q19_1 'A conceptual model or framework to see how the pieces all fit "
       "together'; Q19_2 'A process map outlining all the things your people must accomplish'; Q19_3 'A set of recommendations for the required skills needed to successfull[y]…'; "
       "Q19_5 'A technical schematic or framework that shows how the pieces all fit t[ogether]…'; Q19_6 'A clear way to make sure the initiative continuously adds value…' (VERBATIM, abridged)")
S5S6 = ("S5 'In which of the following stages of … decision-making are you currently involved?' (S5_1 'Setting or managing budgets'; S5_2 'Requirements definition'; S5_3 "
        "'Choosing/recommending vendors'; S5_4 'Authorizing purchases'; S5_5 'RFP management'); S6 'We are also interested in your involvement in IT decision-making. In what stages of "
        "the IT decision-making process are you involved?' (business decision-makers: S6_1 'Setting budgets' … S6_5 'Project management'; S6_6 'I am not involved in IT decision-making') (VERBATIM)")
LM16C = ("Agresti, A. (1980). Generalized odds ratios for ordinal data. Biometrics 36(1), 59–67; Cliff, N. (1993). Dominance statistics. Psychological Bulletin 114(3), 494–509; "
         "Brunner, E., & Munzel, U. (2000). Biometrical Journal 42(1), 17–25 (LM16); Agresti, A. (2013). Categorical Data Analysis (3rd ed.). Wiley (IS03); Benjamini, Y., & Hochberg, Y. (1995). JRSS B 57(1), 289–300")
TOST = ("Schuirmann, D. J. (1987). A comparison of the two one-sided tests procedure and the power approach for assessing the equivalence of average bioavailability. Journal of "
        "Pharmacokinetics and Biopharmaceutics 15(6), 657–680; Lakens, D. (2017). Equivalence tests: a practical primer for t tests, correlations, and meta-analyses. Social "
        "Psychological and Personality Science 8(4), 355–362; Altman, D. G., & Bland, J. M. (1995). Absence of evidence is not evidence of absence. BMJ 311, 485")
HASSE = ("Brüggemann, R., & Patil, G. P. (2011). Ranking and Prioritization for Multi-indicator Systems: Introduction to Partial Order Applications. Springer; Brüggemann, R., "
         "Halfon, E., Welzl, G., Voigt, K., & Steinberg, C. E. W. (2001). Applying the concept of partially ordered sets on the ranking of near-shore sediments by a battery of "
         "tests. Journal of Chemical Information and Computer Sciences 41(4), 918–925; Davey, B. A., & Priestley, H. A. (2002). Introduction to Lattices and Order (2nd ed.). Cambridge University Press")
MANTEL = ("Mantel, N. (1967). The detection of disease clustering and a generalized regression approach. Cancer Research 27(2), 209–220; Legendre, P., & Legendre, L. (2012). "
          "Numerical Ecology (3rd ed.). Elsevier, §10.5; Anderson, M. J., & ter Braak, C. J. F. (2003). J. Statist. Comput. Simul. 73(2), 85–113")
MILES = "Miles, M. B., Huberman, A. M., & Saldaña, J. (2014). Qualitative Data Analysis: A Methods Sourcebook (3rd ed.). SAGE, ch. 7–8"


def outs(oid, *names):
    return "; ".join(O + f"{oid}_{n}" for n in names)


ROWS = [
    ["L20261224-01", "analytical", "IS03; LM16", "Two-proportion tests and ordinal dominance fixed in advance: do vice presidents value a different meeting from the other levels?",
     LM16C, "IS03:Q11_k for k = 1 … 6; IS04:Q13_k for k = 1 … 9 (LM16 proxy, listed in the data file)",
     "valid (valid.csv): IS03 on each Q11 option; LM16 (method candidate, unchanged since 2026-12-12) on each Q13 item through its engine-valid IS04 combination; one non-overlapping dimension (R06); vice president n 42 (R05); counts of the other three levels summed within one item only (R01); BH across 15; Q11 and Q13 on separate panels",
     "run", "PT13 and PT39 read that vice presidents receive the least and the worse past the meeting. Mirrored to the valued side: do vice presidents say a different meeting is valuable, or call different qualities differentiators? A worse experience could come from wanting something else or from getting less of the same.",
     "Agree; Vision", "Vice president (42) against Manager + Director + C-level (277), combined level", Q11Q13,
     "Vice presidents, beside the other levels, saying what they value in a meeting", "Share selecting (Q11) and share 'Important, and a differentiator' (Q13); Cohen's h; Cliff's delta; two-sided p; BH across 15",
     "Whether the vice president's worse experience is a different want or a shortfall on the same want",
     "mirror", "valued ↔ received (what vice presidents value beside what PT39 reads they receive), across levels",
     "The vice president is a different persona with a different message: tailor the pitch by title (lexicon L02: message fit; persona)",
     "Counts reconstructed from rounded shares; Q11 and Q13 are valued, not received — set beside PT39, never subtracted (R01); a null reads as 'no difference shown', not equivalence (L20261224-04); groups, not people (R07)",
     S + "L01_is03_lm16_what_vice_presidents_value.py", outs("L20261224-01", "tests.csv", "valued.svg", "summary.csv")],
    ["L20261224-02", "analytical", "IS04", "Chi-square test of homogeneity: does headquarters geography separate how decision-makers build the business case (Q17) and what vendor material lets them do (Q18)?",
     "Agresti, A. (2013). Categorical Data Analysis (3rd ed.). Wiley, ch. 3 (register); Cohen, J. (1988). Statistical Power Analysis for the Behavioral Sciences (2nd ed.). Erlbaum; Benjamini, Y., & Hochberg, Y. (1995). JRSS B 57(1), 289–300",
     "IS04:Q17; IS04:Q18", "valid (valid.csv): one question per test (R01); non-overlapping groups of one dimension (R06); every expected count >= 5 or not reported (R15); Canada n 7 shown only (R05); three readings per question fixed in advance; BH across reported tests",
     "run", "PT07 reads geography as the line along which kinds of decision-maker differ most, chiefly at the door; on 2026-12-23 the stall did not differ by region. Rotated through the case: do Europe and North America, and the four large countries, build the business case differently and find vendor material differently useful for it?",
     "Vision; Case", "Region (Europe 162 / North America 157); country (France 54, Germany 54, United Kingdom 54, United States 150; Canada 7 shown only)", Q17Q18,
     "Decision-makers by where their company is headquartered", "Option shares; chi-square, Cramér's V, detectable w (80% power); BH",
     "Whether the vendor's regional playbooks for the business case answer a real regional difference",
     "rotation", "headquarters geography (region, country), at the business case (Vision → Case)",
     "Regions buy differently: North America wants the ROI case, Europe the relationship — localise the business-case kit (lexicon L20: business case; L16: content)",
     "Counts reconstructed from rounded shares; 'Don't know' and 'Other' left out; a null reads as 'no difference of at least w'; groups, not people (R07)",
     S + "L02_is04_case_by_headquarters.py", outs("L20261224-02", "shares.csv", "tests.csv", "case_by_hq.svg", "summary.csv")],
    ["L20261224-03", "analytical", "IS03", "Two-proportion test from the vendor's own vantage (identity): does the persona key — IT against business — predict which help decision-makers call important for shaping a vision into a program plan?",
     "Agresti, A. (2013). Categorical Data Analysis (3rd ed.). Wiley (register); Benjamini, Y., & Hochberg, Y. (1995). JRSS B 57(1), 289–300",
     "IS03:Q19_1; IS03:Q19_2; IS03:Q19_3; IS03:Q19_5; IS03:Q19_6", "valid (valid.csv): one item per test (R01); ITDM vs BDM, non-overlapping (R06); predictions (INFERRED) fixed before reading; BH across 10; inside-level splits shown only, compared nowhere",
     "run", "Taken from the vendor's side (identity): the persona playbook expects IT decision-makers to want the technical schematic and the skills plan, business decision-makers the conceptual model, the process map and a way to keep adding value. If the persona key is the right lens at the plan, the differences run as predicted. PT59 reads that the identity vantage has never found a limit.",
     "Case", "ITDM (160) and BDM (159); inside level shown (Manager 44 / 30; Director 70 / 81)", Q19,
     "The vendor's own persona map, held up to what each function calls important", "Share 'Very important' and 'Very or somewhat important'; two-sided z; BH across 10; verdict per prediction",
     "Whether the help a vendor brings to the plan should follow the persona or the customer's initiative",
     "identity", "the vendor's persona key (IT ↔ business), at the plan (Case)",
     "IT wants the architecture, business wants the value story: build two plan kits, one per persona (lexicon L02: message fit; L19: implementation handoff)",
     "Predictions are the lab's reading of the vendor's frame (INFERRED); counts reconstructed; a null reads as 'not shown', not 'the same' (L20261224-04); groups, not people (R07)",
     S + "L03_is03_persona_key_at_the_plan.py", outs("L20261224-03", "tests.csv", "persona_key.svg", "summary.csv")],
    ["L20261224-04", "analytical", "LM29", "Two one-sided tests (TOST) for equivalence (new): when the lab says kinds of decision-maker answer 'the same', is that shown — or only not disproved?",
     TOST, "IS03:<item> for 65 items Q3–Q19 (listed in the data file)",
     "method candidate LM29, new today (E7): each comparison is an engine-valid IS03 combination (one binary share of one item, two non-overlapping groups of one dimension, R06), both n >= 25 (R05); margin ±0.10 fixed in advance (±0.15 robustness); BH across all 3,705 comparisons, separately for equivalence and difference",
     "run", "Several of the lab's readings are readings of sameness (PT02, PT57, PT76, PT28), each resting on tests that found no difference. Absence of evidence is not evidence of absence. Rotated across all eleven lines at once: for every pair of groups inside a line, is the gap on each answer shown to be smaller than a margin a vendor would treat as a segment difference?",
     "Access; Agree; Vision; Case", "57 pairs of groups inside 11 lines (both n >= 25) × 65 items from Access to Case = 3,705 comparisons",
     "Q3, Q4, Q7 (Access); Q8, Q9, Q10, Q11 (Agree); Q12, Q13, Q14, Q15, Q16, Q17 (Vision); Q18, Q19 (Case) — one binary reading per item fixed in advance (listed in the script and data file; wording VERBATIM in question_map.csv)",
     "Every segment line the vendor uses, each pair of segments held side by side", "Difference of shares with 90% CI; TOST p and difference p, BH; class equivalent / inconclusive / different",
     "Whether 'all customers are alike past the meeting' is something the study shows, or something it cannot see",
     "rotation", "every line of demarcation at once (function, level, size, revenue, geography, contact, own customers, industry), Access → Case",
     "Our segments are real: tier, vertical and persona each need their own motion (lexicon L01: who the right people are; L02: message fit)",
     "Counts reconstructed from rounded shares; the margin is a judgement fixed in advance; BH across 3,705 is strict (unadjusted count reported beside); groups, not people (R07)",
     S + "L04_lm29_tost_is_the_same_the_same.py", outs("L20261224-04", "pairs.csv", "by_gate_line.csv", "equivalence.svg", "summary.csv")],
    ["L20261224-05", "analytical", "MK02", "Satisfiers and dissatisfiers on the means–end layer: do decision-makers say why it mattered when they remember their best and worst vendor — and does it differ for the sales team and the person?",
     "Johnston, R. (1995). International Journal of Service Industry Management 6(5), 53–71; Kano, N., et al. (1984). Journal of the Japanese Society for Quality Control 14(2), 39–48 (register); Gutman, J. (1982). A means-end chain model based on consumer categorization processes. Journal of Marketing 46(2), 60–72",
     "MK02:CODE:meansend", "valid (valid.csv): written answers only, no survey share on an axis (R08); unit respondents per frame and answers per question; best vs worst separated only beyond the worst-case bound (frames share respondents); codes INFERRED (Phase 5)",
     "run", "A value proposition is meant to climb from what the vendor is (attribute) to what it does for the customer (consequence) and the end they care about (value). In their own words, do decision-makers climb when they remember their best and worst vendor — and is it the sales team or the person they climb for?",
     "Agree → Relationship (written)", "Respondents with codable answers: best (Q22 + Q24) 160, worst (Q23 + Q25) 138, what differentiates (Q21) 289; answers per question",
     "Phase 5 means–end codes (M-ATTRIBUTE, M-CONSEQUENCE, M-VALUE; INFERRED) on Q21–Q25 answers",
     "Decision-makers remembering their best and worst sales team and contact, in their own words", "Share climbing to consequence or value; best vs worst against 1.96 × worst-case SE; Kano-style class",
     "Whether the customer ever tells the vendor what its work did for them — and when",
     "mirror; rotation", "best ↔ worst (mirror), sales team ↔ person (rotation), written",
     "Our value proposition climbs the ladder for the customer: features, then benefits, then business value (lexicon L03: differentiation; L15: path to value)",
     "Codes INFERRED; every codable answer carries an attribute, so 'climbs' is the only contrast; frames share respondents, hence the worst-case bound; answers, not group tables (no level or stakeholder on any respondent)",
     S + "L05_mk02_how_far_up_the_ladder.py", outs("L20261224-05", "ladder.csv", "ladder.svg", "summary.csv")],
    ["L20261224-06", "analytical", "BY02", "Probability one group's share exceeds another's: where do vice presidents sit in the decision — the stages they take part in (S5) and, for business decision-makers, the stages of IT decisions (S6)?",
     "Gelman, A., Carlin, J. B., Stern, H. S., Dunson, D. B., Vehtari, A., & Rubin, D. B. (2013). Bayesian Data Analysis (3rd ed.). CRC, ch. 2–3 (register)",
     "BY02:S5_1 … BY02:S5_5; BY02:S6_1 … BY02:S6_6 (listed in the data file)", "valid (valid.csv): one option per comparison, never added (R01, R03); levels of one non-overlapping dimension (R06); business C-level n 18 shown only (R05); 'clear' at P >= 0.95 or <= 0.05 fixed in advance",
     "run", "The vendor's map puts a senior economic buyer at the top of the buying committee. PT87 read that the internal sale is not the vice president's obstacle; the lead asked whether vice presidents are the level that decides. Inverted: the decision-makers' own account of the stages they take part in, vice presidents against every other level.",
     "Target (decision role)", "Combined level for S5 (Manager 74, Director 151, Vice president 42, C-level 52); business level for S6 (Manager 30, Director 81, Vice president 30; C-level 18 shown only)", S5S6,
     "Vice presidents' own account of where they sit in the decision", "Share involved with 95% posterior interval; P(vice president higher)",
     "Whom the vendor should expect to hold the budget, the choice and the signature",
     "inversion", "the vendor's economic buyer ↔ the decision-maker's own stages, along the level line (Target)",
     "Find the economic buyer: the more senior, the more they sign (lexicon L22: economic buyer; signing authority; L18: buying committee)",
     "S6_6 is zero in every level (no business decision-maker said they were not involved in IT decisions), so its comparisons carry no information; no correction across 27 comparisons; groups, not people (R07)",
     S + "L06_by02_where_vice_presidents_sit_in_the_decision.py", outs("L20261224-06", "stages.csv", "stages.svg", "summary.csv")],
    ["L20261224-07", "holistic", "LM28", "Mantel test, unchanged, with the built-in structure taken out: once complements and nested groups are removed, do the questions still place the kinds of decision-maker near and far alike?",
     MANTEL, "CM02:<items of the question> for each of Q1–Q19 (profiles; listed in the data file)",
     "method candidate LM28, used again with its prerequisites unchanged (E7): distances within one question (R01); profiles are engine-valid CM02 combinations; restricted permutation within dimension; reduced sets fixed in advance; BH across 171 per set",
     "run", "On 2026-12-23 the distances between the 39 groups were alike across most question pairs — a contrast to PT84 (no segment stays a segment). Part of that may be built in: complements mirror each other and nested groups repeat each other. Remove them: how much shared distance survives?",
     "Baseline → Case (topology)", "Set A: 37 groups (39 without BDM and North America); set B: 30 groups (A without the region dimension and the IT and business level dimensions); 171 question pairs each",
     "Group profiles of Q1–Q19 (as L20261222-07 and L20261223-08)", "The lab's own topology of segments, with the overlap taken out",
     "Mantel r per pair; median r; pairs beyond BH; retained share of yesterday's pairs; unweighted robustness",
     "Whether 'segments differ the same way on every question' is in the customers' answers or in how the groups are drawn",
     "rotation", "group set: all 39 ↔ one per complement ↔ no nesting or crossing (topology across questions)",
     "(not applicable — a check on the lab's own topology; the vendor's view is that its segments are distinct and stable)",
     "Fewer groups mean fewer pairs of distances and less power, so counts beyond BH fall with set size by construction — read the median r; groups, not people (R07)",
     S + "L07_lm28_mantel_without_built_in_structure.py", outs("L20261224-07", "pairs.csv", "sets.svg", "summary.csv")],
    ["L20261224-08", "holistic", "LM30", "Partial order of the kinds of decision-maker across the gates (Hasse diagram technique, new): is any kind better served than another at every gate from the meeting to the case — or does 'better served' depend on the gate?",
     HASSE, "IS03:Q8_3; IS03:Q9; IS03:Q12_5; IS03:Q14; IS03:Q18 (one binary share per indicator)",
     "method candidate LM30, new today (E7): one binary share per indicator from an engine-valid combination; the order uses only comparisons within each indicator, never a sum or difference across indicators (R01, R03); groups n >= 25 (R05); restricted permutation null within dimension (groups of different dimensions share respondents); indicator orientation INFERRED, fixed in advance",
     "run", "A vendor ranks segments on one axis. A partial order ranks without collapsing gates into one score: one kind of decision-maker is above another only if at least as well served on every indicator. How many pairs can be ranked at all — and is that more than chance?",
     "Agree → Vision → Case", f"{G39}; 741 pairs; sensitivity on 37 groups without complements",
     "Q8_3 'Knowledgeable about my specific business' ('Frequently'); Q9 meetings valuable ('Frequently'); Q12_5 'The materials provided are relevant and useful to me' (agree); Q14 the two most customer-centred agendas; Q18 the materials let them quantify impacts (options 1–3) (VERBATIM in question_map.csv)",
     "Every kind of decision-maker, held against every other at once along the gates", "Comparable pairs against a restricted permutation null (9,999 draws); maximal / minimal groups; height",
     "Whether a vendor's single ranking of segments describes anyone's experience across the whole path",
     "translation", "along the gates Agree → Vision → Case, across all 39 groups (order topology)",
     "Tier the accounts: our best-served segments are best served everywhere (lexicon L01: who the right people are; L04: strategic vendors)",
     "The orientation of each indicator is the lab's reading (INFERRED); a share is a group's, not a person's (R07); sampling noise makes groups look incomparable, which the null shares",
     S + "L08_lm30_hasse_who_has_it_better_at_every_gate.py", outs("L20261224-08", "groups.csv", "covers.csv", "hasse.svg", "summary.csv")],
    ["L20261224-09", "holistic", "NS03", "Code co-occurrence network on the gate layer, across a respondent's own answers: does the gate a decision-maker writes about travel with them from what differentiates to their best and worst vendors?",
     "Carley, K. (1993). Coding choices for textual analysis: a comparison of content analysis and map analysis. Sociological Methodology 23, 75–126 (register); Good, P. (2005). Permutation, Parametric and Bootstrap Tests of Hypotheses (3rd ed.). Springer",
     "NS03:CODE:gate", "valid (valid.csv): written answers only, no survey share on an axis (R08); unit respondents (one answer per question); within-question permutation null; BH across pairs and across edges with expected >= 5; codes INFERRED",
     "run", "The vendor's funnel gives each customer one stage; the questionnaire asks the written questions one at a time. Read across one person's five answers: does the gate they write about travel with them — or does each question pull its own gate?",
     "Agree → Relationship (written)", "Respondents with codable answers: Q21 289, Q22 115, Q23 87, Q24 112, Q25 106; 10 question pairs",
     "Phase 5 gate codes (INFERRED) on Q21 (what differentiates), Q22 / Q23 (best / worst sales team), Q24 / Q25 (best / worst contact)",
     "One decision-maker's own answers, linked to each other", "Share of respondents whose two answers share a gate, against a permutation null; edges beyond BH",
     "Whether a customer judges vendors from one place in the path, or from wherever the question puts them",
     "translation", "along the gates and across the questions asked (abstract → best → worst; team → person), written",
     "Each customer sits at one stage of our funnel; meet them where they are (lexicon L08: the moment of need; L23: stalled)",
     "Codes INFERRED; most answers carry one gate; the person questions are almost all 'after the case' by design; answers, not group tables (no level or stakeholder on any respondent)",
     S + "L09_ns03_does_the_gate_travel_with_the_person.py", outs("L20261224-09", "pairs.csv", "edges.csv", "gate_travel.svg", "summary.csv")],
    ["L20261224-10", "holistic", "LM04", "Conceptually ordered meta-matrix across outputs (cross-case display), updated with today's cells",
     MILES, "(method candidate LM04, unchanged since 2026-12-04; cross-run)",
     "method candidate LM04 (E7): status rule fixed 2026-12-04 and unchanged; earlier cells read unchanged from the 2026-12-23 meta-matrix (checksum in inputs/inputs_manifest.csv); roles of today's cells authored before status is computed",
     "run", "After today's cells, which readings recur from another vantage point on other questions, which met a contrast, and which are new?",
     "all (cross-run)", "Every pattern and every evidence cell 2026-12-03 to today", "Patterns × outputs (roles: supports, robustness, mirror, colour, contrasts)",
     "The lab's readings across twenty-two runs", "Status per pattern by the fixed rule; tested flag reported beside status",
     "Which readings about the customer survive a change of vantage",
     "translation; rotation; inversion; mirror; identity", "every operation and line used so far (cross-run)", "(not applicable — the lab's own synthesis)",
     "Roles are authored (INFERRED); recurrence counts vantages, not people; a pattern stays INFERRED until Scott accepts it",
     S + "L10_lm04_pattern_update.py", outs("L20261224-10", "meta_matrix.csv", "meta_matrix.svg", "summary.csv")],
    # ---- proposal only
    ["P20261224-01", "proposal_only", "IS05", "McNemar test of the primary-contact role, paired by respondent: is the account manager named for the best relationship and a salesperson for the worst?",
     "McNemar, Q. (1947). Psychometrika 12, 153–157 (register)",
     "—", "not expressible (engine gap, carried from P20261208-01): the contact-role extraction (05_open_ended/index/contact_roles.csv, Phase 5 M12) is not a field of 06_visualization/inventory/data_register.csv; today L20261224-05 reads the contact through the means–end layer instead",
     "proposal_only", "PT86 and PT90 read the person who carries the relationship as what decision-makers remember; which role that person holds, best against worst, is extracted but not registered.",
     "Relationship (written)", "—", "—", "—", "—", "—", "mirror", "—", "—", "Adding the contact-role field to the data register would let the engine pass it", "", ""],
    ["P20261224-02", "proposal_only", "CM04", "Correlation across groups between accepting follow-on meetings (Q10) and choosing the vendor who turned a vision into a path (Q16): translation from Agree to Vision",
     "Robinson, W. S. (1950). American Sociological Review 15(3), 351–357; Agresti (2013) (register CM04)",
     "—", "not expressible: Q10 and Q16 have no top-box field in the data register, so valid.csv holds no CM04 combination pairing them (engine gap carried since 2026-12-10)",
     "proposal_only", "Do the kinds of decision-maker who more often accept a second meeting more often choose the vendor who shaped the vision with them? (ecological, R07)",
     "Agree → Vision", "—", "—", "—", "—", "—", "translation", "—", "—", "Top-box fields for Q9, Q10, Q16, Q19 would let the engine pass it; would describe groups only", "", ""],
    ["P20261224-03", "proposal_only", "LM16", "Ordinal dominance for vice presidents inside each function: is PT39 carried by business or IT vice presidents?",
     "Agresti (1980); Cliff (1993); Brunner & Munzel (2000) (method candidate LM16)",
     "—", "not expressible as a comparison: IT vice presidents number 12 (R05: shown, never compared), so only the business side could be tested and no inside-function contrast exists",
     "proposal_only", "PT39 and PT88 read vice presidents as one level; the function × level crosses could say whether the worse experience sits on one side.",
     "Agree → Case", "—", "—", "—", "—", "—", "rotation", "—", "—", "Needs IT vice presidents n >= 25 (respondent-level data or a larger sample)", "", ""],
]

REUSE = {"LM04": ("L20261224-10", "used again unchanged by"), "LM16": ("L20261224-01", "used again unchanged by"), "LM28": ("L20261224-07", "used again unchanged by")}
NEW = [
    {"method_id": "LM29", "discipline": "Inferential statistics (equivalence testing)", "method": "Two one-sided tests (TOST) for equivalence of two shares between published groups",
     "question": "Is the gap between two groups on one answer shown to be smaller than a margin fixed in advance — or only not shown to be larger than zero?",
     "arity": "item × cohort pair", "formats": "one;grid;several", "min_level": "nominal", "needs_partition": "no", "operation": "compare", "needs_respondent_level": "no",
     "output": "Difference with 90% CI; TOST p (max of two one-sided p) and two-sided difference p; BH across comparisons; class equivalent / inconclusive / different",
     "caveat": "The margin is a judgement and must be fixed before reading; equivalence needs large bases, so most comparisons between published groups are inconclusive; describes groups, not people (R07)",
     "citation": TOST,
     "prerequisites_testable": "(1) one binary share of one item per comparison, from an engine-valid IS03 combination (R01); (2) two non-overlapping groups of one dimension (R06), both n >= 25 (R05); (3) margin stated in the script before results; (4) counts reconstructed as round(share × n); (5) BH across all comparisons run",
     "origin": "new (analysis lab)", "proposed_on": DATE, "first_used_by": "L20261224-04", "status": "candidate — not in method_register.csv; for Scott"},
    {"method_id": "LM30", "discipline": "Order theory (multi-indicator ranking)", "method": "Hasse diagram technique: product order of the published groups on several indicators, with a restricted permutation null",
     "question": "Which groups are at least as well placed as others on every indicator at once, and are such pairs more common than chance?",
     "arity": "indicators × cohorts", "formats": "one;grid;several", "min_level": "ordinal", "needs_partition": "no", "operation": "order", "needs_respondent_level": "no",
     "output": "Comparable / incomparable pairs, maximal and minimal groups, height, cover relations (Hasse diagram); comparable pairs against a permutation null",
     "caveat": "Orientation of each indicator is a judgement; noise makes groups incomparable; groups of different dimensions share respondents (hence the restricted null); describes groups, not people (R07)",
     "citation": HASSE,
     "prerequisites_testable": "(1) each indicator one share of one item from an engine-valid combination; (2) no sum, difference or ratio across indicators (R01) — only within-indicator comparisons; (3) orientation of every indicator stated before results; (4) groups n >= 25 (R05); (5) null permutes each indicator within dimension",
     "origin": "new (analysis lab)", "proposed_on": DATE, "first_used_by": "L20261224-08", "status": "candidate — not in method_register.csv; for Scott"},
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
