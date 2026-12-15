#!/usr/bin/env python3
"""write_analyses.py — the authored catalogue of the 2026-12-14 run: one row per analysis (and per proposal_only item), with Scott's
five-part frame (scope, items compared, vantage point, scale, stakes for the customer), the operation and the line of demarcation.
Text here is authored, not computed: it holds no result numbers (those live in each output's data file and are read by
build_report.py). Question wording quoted VERBATIM from 01_instrument_reconstruction/question_map.csv.
Also appends today's two new method candidates (LM18, LM19) to exploration/lab/method_candidates.csv if they are not there yet, and
notes the unchanged re-use of LM04, LM08 and LM09. Structure carried from the 2026-12-13 run (commit d3171f1).
Usage: python3 -I exploration/lab/runs/2026-12-14/scripts/write_analyses.py
"""
import csv
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
ROOT = Path(__file__).resolve().parents[5]
DATE = "2026-12-14"
S = f"exploration/lab/runs/{DATE}/scripts/"
O = f"exploration/lab/runs/{DATE}/outputs/"
F = ["output_id", "lane", "method_id", "method", "citation", "combo_id", "rule_check", "status", "question", "gate", "scope", "items_compared",
     "vantage_point", "scale", "stakes_for_customer", "operation", "line_of_demarcation", "vendor_view_INFERRED", "limits", "script", "outputs"]
G39 = "39 groups (n >= 25) of 11 non-overlapping dimensions"
LEVELS = "Level — combined (C-level 52, Vice president 42, Director 151, Manager 74); within IT (C-level 34, Director 70, Manager 44; Vice president 12 shown only) and business (Vice president 30, Director 81, Manager 30; C-level 18 shown only)"
S5 = "S5 'In which of the following stages of 'hS5Piping' decision-making are you currently involved?' (VERBATIM; piped word MISSING, routing R10): S5_1 'Setting or managing budgets', S5_2 'Requirements definition', S5_3 'Choosing/recommending vendors', S5_4 'Authorizing purchases', S5_5 'RFP management'"
Q8 = "Q8 'When you meet with a vendor sales person, in general how often are they prepared for the meeting with you in the following ways?' (VERBATIM)"
Q11 = "Q11 'What would you consider a valuable meeting with a vendor sales person?' (VERBATIM, abridged stem)"
Q12 = "Q12 'During a long and complex sales cycle, vendors often provide you with a variety of materials, such as collateral…' (VERBATIM, abridged; nine statements)"
WRITTEN_TP = ("Q22/Q23 'Thinking about all of your vendors/suppliers, which 3 companies have sales teams you find MOST / LEAST effective and please share your thoughts on why' "
              "and Q24/Q25 'Thinking about your BEST / WORST vendor/supplier relationships, who is your primary point of contact…and why?' (VERBATIM, abridged)")
BH = "Benjamini, Y., & Hochberg, Y. (1995). Controlling the false discovery rate. JRSS B 57(1), 289–300"


def outs(oid, *names):
    return "; ".join(O + f"{oid}_{n}" for n in names)


ROWS = [
    ["L20261214-01", "analytical", "BY02", "Probability one group's share exceeds another's",
     "Gelman, A., Carlin, J. B., Stern, H. S., Dunson, D. B., Vehtari, A., & Rubin, D. B. (2013). Bayesian Data Analysis (3rd ed.). CRC Press, ch. 2–3",
     "BY02:S5_1; BY02:S5_2; BY02:S5_3; BY02:S5_4; BY02:S5_5",
     "valid (valid.csv); pairs within one exclusive level dimension (R06); IT vice presidents (12) and business C-level (18) shown, never compared (R05); threshold P >= 0.975 / <= 0.025 stated before results; composition of the 207 authorizers is arithmetic within one item and one base (R01 not engaged); S5 screen-out (routing R03) and piped wording (R10, MISSING) stated", "run",
     "The vendor goes high to find the economic buyer with signing authority. Up the org chart, who takes part in which decision — budgets, requirements, choosing vendors, authorizing purchases, the RFP — and of those who authorize purchases, how many sit at the top?",
     "Target", LEVELS, S5,
     "The decision-maker's own account of the decisions they take part in, level by level",
     "Beta(1,1) posteriors per group; P(higher level's share > lower level's share); composition share with a Beta(1,1) interval",
     "Whether a vendor that goes only to the top reaches the people who choose vendors and authorize purchases",
     "inversion; translation", "role level, up the org chart (Target): involvement in each decision stage",
     "Go high: the economic buyer at the top signs (lexicon L22: economic buyer, signing authority; L01: target account)",
     "Counts reconstructed from shares; the sample's level mix (151 directors of 319) is the study's, not the market's, so the composition describes these 319; S5 piping unknown; screen-out kept only those involved in IT decision-making (R03); 15 of 60 pairs cross the threshold where about 3 would by chance if nothing differed",
     S + "L01_by02_authority_by_level.py", outs("L20261214-01", "shares.csv", "pairs.csv", "authority.svg", "summary.csv")],
    ["L20261214-02", "analytical", "CM04", "Correlation of two measures across groups",
     "Spearman, C. (1904). American Journal of Psychology 15(1), 72–101; Robinson, W. S. (1950). Ecological correlations and the behavior of individuals. American Sociological Review 15(3), 351–357; Anderson, M. J., & ter Braak, C. J. F. (2003). J. Statist. Comput. Simul. 73(2), 85–113",
     "CM04:Q11_3+Q8_5__topbox; CM04:Q11_5+Q8_4__topbox",
     "valid_with_condition (valid.csv): R07 — groups, not people (ecological); Q11 and Q8 each on its own axis, never subtracted (R01, R11); restricted permutation within dimension as on 2026-12-12 and -13; one-sided prediction (negative) stated before results", "run",
     "PT35 says that what is common stops setting a vendor apart. Rotated from 'sets apart' to 'makes a meeting valuable': where salespeople more often arrive understanding the decision-maker's issues or role, do fewer decision-makers name that as what makes a meeting valuable?",
     "Agree", G39,
     Q8 + ": Q8_5 'Understands my issues and where they can help', Q8_4 'Can relate to my role and responsibilities in the organization', share 'Frequently'; " + Q11 + ": Q11_3 'The sales person clearly shows they understand my business issues and can clearly articulate to me how to solve them.', Q11_5 'It's clear that the sales person understands my role and my problems.', share selected",
     "The kind of decision-maker (segment): what salespeople bring them beside what they say makes a meeting worth it",
     "Spearman rank correlation across 39 groups; one- and two-sided restricted-permutation p",
     "Whether understanding the customer stops counting once it is common — or only stops setting a vendor apart",
     "rotation", "valued (Q11, what makes a meeting valuable) vs received (Q8) across the 39 groups — PT35 rotated from differentiator to valued",
     "Preparation on the customer is what makes our meetings valuable (lexicon L11: account research; call prep)",
     "Ecological (R07); 39 points from overlapping people; only the two combinations the engine holds; a null is 'no tilt of the detectable size'",
     S + "L02_cm04_scarcity_valued.py", outs("L20261214-02", "groups.csv", "pairs.csv", "scatter.svg", "summary.csv")],
    ["L20261214-03", "analytical", "LM18 (new)", "Merging p-values under arbitrary dependence (Vovk–Wang averaging), over per-item ordinal comparisons",
     "Vovk, V., & Wang, R. (2020). Combining p-values via averaging. Biometrika 107(4), 791–808; Liu, Y., & Xie, J. (2020). Cauchy combination test. JASA 115(529), 393–402 (sensitivity only); Brunner, E., & Munzel, U. (2000). Biometrical Journal 42(1), 17–25",
     "LM18 over IS04:Q8_1 … Q8_7, IS04:Q9, IS04:Q12_1 … Q12_9, IS04:Q14, IS04:Q17, IS04:Q18 (each IS04 combination valid; checked)",
     "new method: per-item comparisons on ordered one-answer or grid items between non-overlapping groups (R06), n >= 25 (R05); the merger assumes nothing about the correlation between items within respondents, which group tables cannot give (R04); orientation of 'worse experience' authored before results; control (every level as focal) stated before results", "run",
     "PT39 reads that vice presidents lean to the worse experience past the meeting, on a count of signs. Once nothing is assumed about how a person's answers hang together, do those leans add up to evidence — and are vice presidents the only level that leans?",
     "Agree → Case", "Level — combined (C-level 52, Vice president 42, Director 151, Manager 74); within business (Vice president 30, Director 81, Manager 30); within IT (C-level 34, Director 70, Manager 44)",
     Q8 + " (Q8_1–Q8_7); Q9 'How often would you say that your meetings with sales people are valuable and live up to your expectations…' (VERBATIM, abridged); " + Q12 + "; Q14 'Thinking of a typical meeting with a vendor sales team (or person), how would you characterize their agenda in general?' (VERBATIM, abridged); Q17 'Which of the following best describes the process of developing a business case to justify investment…' (VERBATIM, abridged); Q18 'Considering the materials that vendors typically provide you with, which of the following best describe how well…' (VERBATIM, abridged)",
     "Each level of decision-maker against every other level, from the meeting to the case",
     "One-sided Brunner–Munzel p per item toward the worse experience; merged p (2 × mean, e × geometric mean, Bonferroni), valid under any dependence",
     "Whether the level just below the top is a distinct audience the vendor serves worse, or one point on a slope from the top",
     "translation; rotation", "role level, each level as the focal group (Agree → Case), merged across items without a dependence assumption",
     "One message up the org chart serves every level (lexicon L01: persona; L22: economic buyer)",
     "Mergers valid under any dependence are conservative; the smallest of three mergers is reported (a factor of up to 3 for that choice is stated); counts reconstructed; answer style not separable from experience (R04)",
     S + "L03_lm18_vp_merged_evidence.py", outs("L20261214-03", "items.csv", "merged.csv", "merged.svg", "summary.csv")],
    ["L20261214-04", "analytical", "BY01", "Posterior for a share (beta-binomial), in its multinomial (Dirichlet) form",
     "Gelman, A., Carlin, J. B., Stern, H. S., Dunson, D. B., Vehtari, A., & Rubin, D. B. (2013). Bayesian Data Analysis (3rd ed.). CRC Press, ch. 2 and §3.4",
     "BY01:Q8_1 … Q8_7; BY01:Q9; BY01:Q3_1 … Q3_6; BY01:Q4_1 … Q4_4; BY01:Q10; BY01:Q16",
     "valid (valid.csv); each group read on its own, never compared (R05, R06 not engaged); threshold P >= 0.975 / <= 0.025 stated before results; 'received' vs 'done' authored before results (INFERRED)", "run",
     "Is 'Occasionally' credibly the decision-maker's typical experience of salespeople (PT12) — item by item, group by group — and is it the same for what they themselves do?",
     "Access → Vision", "All 319 and " + G39,
     Q8 + "; Q9 (meetings valuable); Q3 'How likely are you to respond to each method of being contacted by a vendor sales person?' (Phone, Voicemail, Email, LinkedIn, Twitter, Letter/mail); Q4 'How often do you initiate a meeting after the following types of referrals?'; Q10 'Only thinking about your initial meeting with a vendor sales person, in general how often do you accept follow…' (VERBATIM, abridged); Q16 'How often do you choose a vendor who has worked with you to turn a vision into a clear path to value?' — answers Never / Rarely / Occasionally / Frequently",
     "The decision-maker's frequency scale, read as a whole answer rather than a top box",
     "Dirichlet(1 + counts) posterior; P('Occasionally' is the largest answer), 20,000 seeded draws per cell",
     "Whether 'we do that' (at least occasionally) is the customer's experience of 'they do that' (something to count on)",
     "mirror; rotation", "received from salespeople vs done by the decision-maker, across all 319 and 39 groups (scale cut-point read as a whole)",
     "We do that — our salespeople prepare on the customer (lexicon L11: account research; L05: cadence, touches)",
     "Counts reconstructed; frequency words are not intervals; each group read alone; 'received' vs 'done' is an authored split",
     S + "L04_by01_occasionally_modal.py", outs("L20261214-04", "posteriors.csv", "modal.svg", "summary.csv")],
    ["L20261214-05", "analytical", "MK02", "Satisfiers and dissatisfiers from accounts",
     "Johnston, R. (1995). The determinants of service quality: satisfiers and dissatisfiers. International Journal of Service Industry Management 6(5), 53–71; Kano, N., Seraku, N., Takahashi, F., & Tsuji, S. (1984). Attractive quality and must-be quality. Hinshitsu 14(2), 39–48",
     "MK02:CODE:behaviour (run within Q22 vs Q23 and within Q24 vs Q25)",
     "valid (valid.csv); written answers only (R08); classification rules unchanged from L20261207-04, fixed before counts; separation beyond the worst-case standard error; no respondent given a level", "run",
     "Does the same behaviour win or lose a vendor's sales TEAM as it wins or loses the PERSON who carries the relationship?",
     "Relationship (cross-gate)", "Respondents with a codable answer: Q22 115, Q23 87, Q24 112, Q25 106", WRITTEN_TP + "; Phase 5 behaviour codes",
     "The decision-maker judging the team, then the person",
     "Share of respondents naming each behaviour in best vs worst; class by separation beyond the worst-case SE",
     "Whether a vendor fixes the team or the person when it loses",
     "rotation; mirror", "sales team (Q22/Q23) vs primary contact (Q24/Q25), each mirrored best ↔ worst",
     "Sales effectiveness is one thing — the team and the rep are judged alike (lexicon L26: win/loss analysis; L25: account manager)",
     "One coder (INFERRED); about 100 respondents per question, so class changes near the 3% and 5% floors are fragile; 'rare' is not 'absent'",
     S + "L05_mk02_team_vs_person.py", outs("L20261214-05", "classes.csv", "rotation.svg", "summary.csv")],
    ["L20261214-06", "holistic", "LM19 (new)", "Adjusted Rand index between partitions (on CM02 clusterings of the groups), restricted permutation null",
     "Hubert, L., & Arabie, P. (1985). Comparing partitions. Journal of Classification 2(1), 193–218; Ward, J. H. (1963). Hierarchical grouping to optimize an objective function. JASA 58(301), 236–244; Anderson, M. J., & ter Braak, C. J. F. (2003). J. Statist. Comput. Simul. 73(2), 85–113; " + BH,
     "LM19 over CM02:<question items> for S5, Q1–Q19 (20 CM02 combinations, listed in the data file)",
     "new method: each partition from a valid CM02 combination; only partitions compared, no value of one question on an axis with another's (R01); groups, not people (R07); n >= 25 (R05); k = 3 stated before results, k = 4 robustness; BH over 190 pairs", "run",
     "If each question sorts the kinds of decision-maker into types, does every question sort them into the same types — from who they are (Target) to the case?",
     "Target → Case", G39 + " × 20 questions",
     "S5 (decision stages) and Q1–Q19, each question's full answer profile (VERBATIM stems in question_map.csv)",
     "Every kind of decision-maker, typed afresh at each question",
     "Adjusted Rand index (0 = chance, 1 = identical types) against a restricted-permutation null; BH",
     "Whether one segmentation serves a vendor from targeting to the case, or each stage needs its own",
     "translation; rotation", "the published groups' types, question by question along the gates (Target → Case)",
     "One segmentation, set at targeting, holds all the way to the business case (lexicon L01: ideal customer profile; persona)",
     "Ward clusters of 39 overlapping groups; ARI depends on k; same people answer every question, so concordance may come from who is in a group (R07); 999 draws per pair",
     S + "L06_lm19_cluster_concordance.py", outs("L20261214-06", "clusters.csv", "pairs.csv", "ari.svg", "summary.csv")],
    ["L20261214-07", "holistic", "NS03", "Code co-occurrence network (attribution × behaviour layers)",
     "Carley, K. (1993). Coding choices for textual analysis: a comparison of content analysis and map analysis. Sociological Methodology 23, 75–126; Weiner, B. (1985). An attributional theory of achievement motivation and emotion. Psychological Review 92(4), 548–573; " + BH,
     "NS03:CODE:attribution; NS03:CODE:behaviour",
     "valid (valid.csv); written answers only (R08); answer-level permutation null within frame stated before results; BH within frame; no respondent given a level", "run",
     "When decision-makers credit or blame the salesperson, the vendor organisation or the product, which behaviours travel with each — and is the worst the mirror of the best?",
     "Relationship (cross-gate)", "Codable answers to Q22–Q25: best (Q22, Q24) and worst (Q23, Q25)", WRITTEN_TP + "; Phase 5 attribution and behaviour codes",
     "The decision-maker deciding whom to credit and whom to blame",
     "Co-occurrence counts; lift over independence; permutation p; share of a behaviour pinned on the salesperson vs the vendor organisation",
     "Whether a vendor should fix the person or the organisation behind the behaviour customers reward or punish",
     "mirror; inversion", "credit vs blame (best ↔ worst) across whom it is pinned on (salesperson vs vendor organisation vs product)",
     "Sales owns the relationship; the rest of the company is back office (lexicon L25: account manager; L27: account orchestration)",
     "Answers by one respondent are not independent (null optimistic); one coder; shares on small counts for some behaviours",
     S + "L07_ns03_credit_behaviour_network.py", outs("L20261214-07", "ties.csv", "sides.csv", "network.svg", "summary.csv")],
    ["L20261214-08", "holistic", "LM09 (candidate)", "Two-mode (affiliation) network, vendor concepts × lab outputs, beside decision-makers' written attention",
     "Borgatti, S. P., & Everett, M. G. (1997). Network analysis of 2-mode data. Social Networks 19(3), 243–269; Breiger, R. L. (1974). The duality of persons and groups. Social Forces 53(2), 181–190; Spearman (1904)",
     "cross-run (every lab output's vendor view, inputs/from_2026-12-03 … -13 and today's analyses.csv) × asymmetry_lexicon.csv × Phase 5 lexicon codes",
     "method candidate used again unchanged (two-mode network); written codes beside the lab's choices are colour (R08); a reading about the lab, not a test of any pattern", "run",
     "Does the lab look where decision-makers look — or, like a vendor, at its own vocabulary? Which vendor concepts has it put to decision-makers, and which do decision-makers write about that it has not examined?",
     "all", "28 vendor concepts (asymmetry lexicon) × every lab output 2026-12-03 to today; written answers coded to the concepts (Phase 5)",
     "Each concept's vendor term (INFERRED in source) against the lab outputs that examined it and the written answers coded to it",
     "The lab's attention seen from the decision-makers' side (inverted vantage)",
     "Degree (outputs per concept), written answers per concept, Spearman rank correlation (descriptive)",
     "Whether the evidence a vendor would read from this study is chosen by the vendor's vocabulary or by the customer's",
     "inversion", "the lab's attention (vendor vocabulary) vs decision-makers' written attention, concept by concept",
     "We know which concepts matter — the ones we have words for",
     "Lexicon citations in vendor views are authored and incomplete (many outputs cite none); lexicon codes are one coder's; counts, not meaning",
     S + "L08_lm09_lexicon_attention.py", outs("L20261214-08", "concepts.csv", "ties.csv", "attention.svg", "summary.csv")],
    ["L20261214-09", "holistic", "LM04 (candidate)", "Conceptually ordered meta-matrix across outputs (cross-case display)",
     "Miles, M. B., Huberman, A. M., & Saldaña, J. (2014). Qualitative Data Analysis: A Methods Sourcebook (3rd ed.). Sage, ch. 7–8",
     "cross-run (all earlier outputs via inputs/from_2026-12-13/L20261213-10_meta_matrix.csv)",
     "method candidate (exploration/lab/method_candidates.csv); status rule unchanged since 2026-12-04; same-answers rule strict since 2026-12-05", "run",
     "After today's analyses, which readings now recur from another vantage on other questions, which met a contrast, and which are new?",
     "all", "All lab outputs 2026-12-03 to today, P6.S10 runs and Phase 5 views",
     "Every pattern statement (INFERRED) against every output's committed data file",
     "The lab's own vantage: what holds across the views taken so far",
     "Cell roles (supports, robustness, mirror, colour, contrasts); status by a rule fixed in advance",
     "Which readings a vendor could rely on as the decision-maker's view rather than one angle on it",
     "translation; rotation; inversion; mirror", "every operation and line used so far (cross-run)",
     "We know our customers — one view is enough",
     "Roles are judgements (INFERRED); 'emerging' is a lab status, not a finding; written-only patterns rest on the same answers",
     S + "L09_lm04_pattern_update.py", outs("L20261214-09", "meta_matrix.csv", "meta_matrix.svg", "summary.csv")],
    ["L20261214-10", "holistic", "LM08 (candidate)", "Formal concept analysis of the lab's patterns × vantages",
     "Wille, R. (1982). Restructuring lattice theory: an approach based on hierarchies of concepts. In I. Rival (Ed.), Ordered Sets (pp. 445–470). Reidel; Ganter, B., & Wille, R. (1999). Formal Concept Analysis: Mathematical Foundations. Springer",
     "cross-run (today's meta-matrix, outputs/L20261214-09_meta_matrix.csv)",
     "method candidate used again unchanged since L20261207-10 (attribute rules unchanged; 'gate:Target' added because S5 now enters the evidence); a reading about the lab's evidence, not about decision-makers", "run",
     "Seven runs after the first lattice: which readings are seen from the same set of vantage points, and which combinations of vantage has no reading come from yet?",
     "all", "Every pattern not withdrawn × the vantages of its supporting and robustness cells",
     "Operations, answer form (structured / written), gates and kinds of line held by each pattern's evidence",
     "The lab's own vantage, as a lattice",
     "Formal concepts (extent, intent); attribute pairs no pattern holds",
     "Where the evidence a vendor would read is thick and where it is blind",
     "translation; rotation; inversion; mirror", "patterns × vantages (cross-run lattice)",
     "One vantage is enough to know the customer",
     "Attributes classified by keyword rules (INFERRED); concepts describe the lab's evidence, not decision-makers",
     S + "L10_lm08_formal_concepts.py", outs("L20261214-10", "context.csv", "concepts.csv", "unseen_pairs.csv", "concepts.svg", "summary.csv")],
    ["P20261214-01", "proposal_only", "CM04", "PT37 lead: the value reason for walking away (Q15_2) across groups whose material is found wanting (Q18)",
     "Spearman (1904); Robinson (1950)",
     "CM04:Q15_2+Q18__self_built", "not expressible: valid.csv holds no CM04 combination with any Q15 item", "proposal_only",
     "Does 'I could not envision how the value would be delivered' travel with groups that are left to build the case themselves?",
     "Vision → Case", "", "", "", "", "", "rotation", "Q15 reasons × Q18 rungs across groups", "",
     "Gap: CM04 entries for Q15 items (fix/ branch to scripts/p6_build_inventory.py)", "", ""],
    ["P20261214-02", "proposal_only", "(new) Fréchet–Hoeffding bounds", "Bounds on the share of decision-makers who both receive and value a thing (ecological inference by bounds)",
     "Fréchet, M. (1951). Sur les tableaux de corrélation dont les marges sont données. Annales de l'Université de Lyon 3(14), 53–77; Duncan, O. D., & Davis, B. (1953). An alternative to ecological correlation. American Sociological Review 18(6), 665–666",
     "(none)", "rejected (R01): the lower bound max(0, a + b − 1) adds shares of two different questions", "proposal_only",
     "PT35 is ecological. Within one group, how wide is the range of people who both meet a prepared salesperson (Q8) and call a business-problem meeting a differentiator (Q13) — could the people be the same or must they differ?",
     "Agree → Vision", "", "", "", "", "", "inversion", "groups vs people", "",
     "Would show how little a group-level correlation says about people; needs a rule decision because the bound combines two questions' shares", "", ""],
    ["P20261214-03", "proposal_only", "QL04", "Joint display: reasons for walking away (Q15) beside the worst accounts",
     "Fetters, M. D., Curry, L. A., & Creswell, J. W. (2013). Health Services Research 48(6 Pt 2), 2134–2156",
     "QL04:CODE:behaviour+Q15_*", "not expressible: valid.csv holds no QL04 combination with Q15", "proposal_only",
     "Do the reasons decision-makers give for walking away (Q15) appear in what they write about their worst vendors?",
     "Vision → Case", "", "", "", "", "", "mirror", "structured vs written", "",
     "Gap: QL04 entries for Q15 (with Q14, carried)", "", ""],
    ["P20261214-04", "proposal_only", "CM01", "Correspondence analysis of written codes (carried from P20261213-01)",
     "Greenacre, M. (2017). Correspondence Analysis in Practice (3rd ed.). CRC Press",
     "CM01 on written codes (abstract × best × worst)",
     "not expressible: valid.csv holds CM01 combinations for structured fields only", "proposal_only",
     "On one map, which behaviours sit with the abstract, which with the best and which with the worst?",
     "Relationship (cross-gate)", "", "", "", "", "", "rotation", "abstract vs best vs worst (written)", "",
     "Gap: an engine entry for CM01 on written codes", "", ""],
    ["P20261214-05", "proposal_only", "SM05", "Response-style check (carried from P20261213-02)",
     "Baumgartner, H., & Steenkamp, J.-B. E. M. (2001). Response styles in marketing research. JMR 38(2), 143–156",
     "SM05 on grids, by respondent", "rejected (R04): needs each person's answers; the structured source holds group tables only", "proposal_only",
     "Are the lower answers of vice presidents (and IT directors, L20261214-03) a response style rather than experience?",
     "Agree → Case", "", "", "", "", "", "rotation", "groups × scales, person by person", "",
     "Without respondent-level structured data the question stays open", "", ""],
    ["P20261214-06", "proposal_only", "MK01", "Importance–performance analysis (carried from P20261213-04)",
     "Martilla, J. A., & James, J. C. (1977). Journal of Marketing 41(1), 77–79",
     "MK01:Q13 (valued) × Q8 (received)", "not expressible: valid.csv holds no MK01 combination (R01, R11)", "proposal_only",
     "Would a quadrant of what sets a meeting apart (Q13) against how often salespeople come prepared (Q8) show where vendors over- and under-deliver?",
     "Agree → Vision", "", "", "", "", "", "mirror", "valued vs received", "",
     "The rules allow only CM04 across groups (L20261213-01, L20261214-02)", "", ""],
    ["P20261214-07", "proposal_only", "EC05", "Monetary cost of lost or stalled decisions (carried from P20261213-05)",
     "Dixon, M., & McKenna, T. (2022). The JOLT Effect. Portfolio",
     "EC05:Q15_1 … Q15_8; EC05:Q18__self_built", "needs_data (valid.csv): R09 — money figures need money data", "proposal_only",
     "What does a stalled decision cost the decision-maker and the vendor?",
     "Vision → Case", "", "", "", "", "", "translation", "Vision → Case", "",
     "Would need deal value or cost-of-delay data that this study never collected", "", ""],
]

LM18 = {"method_id": "LM18", "discipline": "Statistics (multiple testing; combining evidence)",
        "method": "Merging p-values under arbitrary dependence (Vovk–Wang averaging)",
        "question": "Do several tests on the same people, whose correlation is unknown, add up to evidence in one direction?",
        "arity": "set of tests", "formats": "any test producing a valid one-sided p per item", "min_level": "ordinal (per item test)", "needs_partition": "yes",
        "operation": "merge", "needs_respondent_level": "no",
        "output": "Merged p = min(1, 2 × mean p) and min(1, e × geometric mean p) (Vovk & Wang 2020), Bonferroni m × min p for reference; Cauchy combination (Liu & Xie 2020) as a sensitivity only",
        "caveat": "Valid whatever the dependence, hence conservative; reporting the smallest of several mergers costs up to a factor equal to their number (state it); the direction of each one-sided test must be fixed before results",
        "citation": "Vovk, V., & Wang, R. (2020). Combining p-values via averaging. Biometrika 107(4), 791–808; Liu, Y., & Xie, J. (2020). Cauchy combination test. JASA 115(529), 393–402",
        "prerequisites_testable": "(1) each component test is a valid combination in 06_visualization/inventory/valid.csv (e.g. IS04:<item>); (2) each p is one-sided with its direction authored before results; (3) groups compared do not overlap (R06) and have n >= 25 (R05); (4) no assumption about the correlation between components is used for the decision (independence-based mergers such as Fisher or Stouffer are not used); (5) the number of mergers reported is stated",
        "origin": "new (analysis lab)", "proposed_on": DATE, "first_used_by": "L20261214-03", "status": "candidate — not in method_register.csv; for Scott"}
LM19 = {"method_id": "LM19", "discipline": "Classification (comparing partitions); multivariate analysis",
        "method": "Adjusted Rand index between partitions of the published groups, with a restricted permutation null",
        "question": "Do two questions sort the same groups into the same types?",
        "arity": "pair of partitions", "formats": "any (each partition from a valid CM02 combination)", "min_level": "nominal (cluster labels)", "needs_partition": "yes",
        "operation": "rotate; translate", "needs_respondent_level": "no",
        "output": "ARI (Hubert & Arabie 1985) per pair of questions; null by relabelling groups within their own dimension (Anderson & ter Braak 2003); p = share of null draws at or above the observed ARI; BH",
        "caveat": "Depends on the number of types k (state it, show another k); groups overlap across dimensions and share respondents, so concordance may come from composition (R07); only partitions are compared, never values of two questions (R01)",
        "citation": "Hubert, L., & Arabie, P. (1985). Comparing partitions. Journal of Classification 2(1), 193–218; Ward, J. H. (1963). JASA 58(301), 236–244; Anderson, M. J., & ter Braak, C. J. F. (2003). J. Statist. Comput. Simul. 73(2), 85–113",
        "prerequisites_testable": "(1) CM02:<item set> is in 06_visualization/inventory/valid.csv for each question; (2) the same groups (n >= 25, exclusive tabulated dimensions) in every partition; (3) clustering method and k stated before results; (4) null preserves each dimension's block structure; (5) BH across all pairs run together",
        "origin": "new (analysis lab)", "proposed_on": DATE, "first_used_by": "L20261214-06", "status": "candidate — not in method_register.csv; for Scott"}

REUSE = {"LM04": "L20261214-09", "LM08": "L20261214-10", "LM09": "L20261214-08"}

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
    for new in (LM18, LM19):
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
