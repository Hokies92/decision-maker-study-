#!/usr/bin/env python3
"""write_analyses.py — the authored catalogue of the 2026-12-27 run: one row per analysis (and per proposal_only item), with Scott's
five-part frame (scope, items compared, vantage point, scale, stakes for the customer), the operation and the line of demarcation.
Text here is authored, not computed: it holds no result numbers (those live in each output's data file and are read by
build_report.py). Question wording quoted VERBATIM from 01_instrument_reconstruction/question_map.csv (abridged where marked).
Two new method candidates today (LM35 proportional-odds model for grouped ordinal counts; LM36 incidence-based accumulation and Chao2
richness), appended to exploration/lab/method_candidates.csv with citations and testable prerequisites; notes the unchanged re-use of LM04,
LM30 and LM34.
Structure carried from the 2026-12-26 run (commit 54854e8).
Usage: python3 -I exploration/lab/runs/2026-12-27/scripts/write_analyses.py
"""
import csv
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
ROOT = Path(__file__).resolve().parents[5]
DATE = "2026-12-27"
S = f"exploration/lab/runs/{DATE}/scripts/"
O = f"exploration/lab/runs/{DATE}/outputs/"
F = ["output_id", "lane", "method_id", "method", "citation", "combo_id", "rule_check", "status", "question", "gate", "scope", "items_compared",
     "vantage_point", "scale", "stakes_for_customer", "operation", "line_of_demarcation", "vendor_view_INFERRED", "limits", "script", "outputs"]
RANKED = ("Q1 'What qualities make a vendor a strategic, value-added provider?' Q1_1 'Sales goals are aligned with our success factors' … Q1_3 'Understand our business, "
          "culture, and how to help us execute' … Q1_10 'Accountable'; Q7 'For what reasons do you to take an appointment?' Q7_1 'I was already actively looking for the product "
          "that the vendor provides.' … Q7_7 'I had a compelling conversation with the sales person who scheduled the meeting.'; Q19 'How important are the following attributes for "
          "shaping a vision into a clear program plan?' Q19_1 'A conceptual model or framework…' … Q19_6 'A clear way to make sure the initiative continuously adds value, with "
          "reporting and measurement programs factored in' (VERBATIM, abridged); vendor terms from asymmetry_lexicon.csv (L03, L07, L08, L19)")
ORDINAL = ("Q9 'How often would you say that your meetings with sales people are valuable and live up to your expectations of the meeting?'; Q10 'Only thinking about your "
           "initial meeting with a vendor sales person, in general how often do you accept follow-on meetings?'; Q16 'How often do you choose a vendor who has worked with you to "
           "turn a vision into a clear path to value?' — Never / Rarely / Occasionally / Frequently (VERBATIM)")
RECEIVE = ("Agree: Q8_1 … Q8_7 (how often salespeople are prepared), Q9, Q10; Vision: Q12_1 … Q12_9 (vendor material), Q14 (agenda), Q16; Case: Q18 — the 42 readings of "
           "L20261226-01 (VERBATIM wording in question_map.csv)")
COMPOSE = ("Q14 'Thinking of a typical meeting with a vendor sales team (or person), how would you characterize their agenda…' 1 'They only want to tell me about their products and "
           "services and present what they do.' … 5 'They are genuinely interested in partnering with us to make sure our initiative is successful.'; Q18 'Considering the materials that "
           "vendors typically provide you with, which of the following best describe how well those materials helps you develop convincing reasons to invest?' 1 'It would be a simple "
           "task…' … 5 'Limited materials were provided. We had to do all of the business justification ourselves.' (VERBATIM, abridged)")
WRITTEN = ("Q22 / Q23 (the sales team decision-makers find most / least effective, and why) and Q24 / Q25 (their best / worst relationship with a primary contact, and why) — "
           "behaviour codes (Phase 5, 30 codes, INFERRED)")
REACH = ("Q3 'How likely are you to respond to each method of being contacted by a vendor sales person?' — Phone … Letter/mail ('Frequently'); Q6 'In a typical week, how many vendor "
         "sales person appointments do you accept?' (two or more); later: Q8_3 'Knowledgeable about my specific business', Q9, Q12_5, Q14 options 4–5, Q18 options 1–3 (VERBATIM, abridged)")
ATTN = ("Every engine-valid ranked question: Q1, Q3, Q4, Q7, Q8, Q11 'What would you consider a valuable meeting with a vendor sales person?', Q13 'How important and "
        "differentiating are the following for a meeting…', Q15 'Think of a situation where you were initially interested… but you ch[ose not to proceed]…', Q19 (VERBATIM, abridged); "
        "attention = number of asymmetry-lexicon entries citing the item")
COMOVE = ("45 binary measures: Q3_1–Q3_6 and Q4_1–Q4_4 'Frequently'; Q8_1–Q8_7 'Frequently'; Q11_1, Q11_3, Q11_5, Q11_6 selected; Q12_1–Q12_9 agree; Q13_1–Q13_9 'Important, and a "
          "differentiator'; Q18 options 4–5; Q19_1–Q19_6 very or somewhat important (VERBATIM wording in question_map.csv)")
PO = "McCullagh, P. (1980). Regression models for ordinal data. Journal of the Royal Statistical Society B 42(2), 109–142; Agresti, A. (2010). Analysis of Ordinal Categorical Data (2nd ed.). Wiley, ch. 3; Benjamini, Y., & Hochberg, Y. (1995). JRSS B 57(1), 289–300"
CHAO = ("Chao, A. (1987). Estimating the population size for capture-recapture data with unequal catchability. Biometrics 43(4), 783–791; Colwell, R. K., & Coddington, J. A. (1994). "
        "Estimating terrestrial biodiversity through extrapolation. Philosophical Transactions of the Royal Society B 345, 101–118; Chao, A., & Jost, L. (2012). Coverage-based rarefaction "
        "and extrapolation. Ecology 93(12), 2533–2547; Guest, G., Bunce, A., & Johnson, L. (2006). How many interviews are enough? Field Methods 18(1), 59–82")
CODA = ("Aitchison, J. (1986). The Statistical Analysis of Compositional Data. Chapman & Hall; Egozcue, J. J., Pawlowsky-Glahn, V., Mateu-Figueras, G., & Barceló-Vidal, C. (2003). "
        "Mathematical Geology 35(3), 279–300; Martín-Fernández, J. A., Barceló-Vidal, C., & Pawlowsky-Glahn, V. (2003). Mathematical Geology 35(3), 253–278")
HASSE = ("Brüggemann, R., & Patil, G. P. (2011). Ranking and Prioritization for Multi-indicator Systems: Introduction to Partial Order Applications. Springer; Brüggemann, R., "
         "Halfon, E., Welzl, G., Voigt, K., & Steinberg, C. E. W. (2001). Journal of Chemical Information and Computer Sciences 41(4), 918–925")
MILES = "Miles, M. B., Huberman, A. M., & Saldaña, J. (2014). Qualitative Data Analysis: A Methods Sourcebook (3rd ed.). SAGE, ch. 7–8"


def outs(oid, *names):
    return "; ".join(O + f"{oid}_{n}" for n in names)


ROWS = [
    ["L20261227-01", "analytical", "DS07", "Difference between two items of one question, with the vendor's vocabulary as the classes, translated along the gates: from what makes a vendor strategic to the case, does the vendor have words for what decision-makers choose most?",
     "Agresti, A. (2013). Categorical Data Analysis (3rd ed.). Wiley (register DS07); worst-case standard error for two shares of the same people (Cauchy–Schwarz bound; standard adopted at Scott's review of 2026-12-03)",
     "DS07:<named>+<unnamed> for every cross-class pair inside Q1, Q7, Q19 (listed in the data file)",
     "valid (valid.csv): DS07 pairs inside one question (R01), one base (R11); robust only beyond 1.96 × the worst-case SE; classes by a rule fixed before results (an item cited by an asymmetry-lexicon entry = NAMED; INFERRED); Q15 left out (every reason cited); groups shown descriptively",
     "run", "PT97 was read at the meeting by inversion. Translated to the three ranked questions it has not read — what makes a vendor strategic (Baseline), why a meeting is taken (Access), what turns a vision into a plan (Case) — are the items decision-makers choose most the ones the vendor has words for?",
     "Baseline; Access; Case", "All 319 (Q1, Q7: share selecting; Q19: 'Very important'); the 39 groups descriptively", RANKED,
     "The vendor's names for the concepts, against what decision-makers choose", "Share per item; every named × unnamed pair inside one question against the worst-case bound; top item per question and group",
     "Whether the vendor can name what the customer chooses at each gate — or only at some",
     "translation", "vendor vocabulary ↔ decision-maker choices, Baseline → Access → Case (the gates)",
     "We know what customers buy on: our value proposition, intent signals and referrals get us in; implementation planning closes it (lexicon L03, L07, L08, L19)",
     "Classes depend on which items the lexicon cites (authored in P1.S10a, INFERRED); several-answer and 'very important' shares are each question's own reading, never compared across questions (R01); groups overlap and are parts of the 319",
     S + "L01_ds07_vocabulary_silence_from_baseline_to_case.py", outs("L20261227-01", "items.csv", "pairs.csv", "groups.csv", "silence.svg", "summary.csv")],
    ["L20261227-02", "analytical", "LM35", "Proportional-odds trend on the whole four-point answer (new): along the vendor's ordered segment lines, do meetings live up to expectations more often, are follow-on meetings accepted more often, and is the vision-led vendor chosen more often?",
     PO, "IS04:Q9; IS04:Q10; IS04:Q16",
     "method candidate LM35, new today (E7), on engine-valid IS04 combinations (valid_with_condition: non-overlapping groups, n >= 25): one item per model (R01); one exclusive ordered dimension per model (R06); counts reconstructed round(share × base); BH across 15; goodness of fit reported",
     "run", "Q9, Q10 and Q16 have no top-box field, so no engine combination reads a trend on them and every earlier reading cut the scale at one box. Read whole, does the answer shift along level, company size, revenue, contact frequency or what the company sells to — at Agree and at Vision?",
     "Agree; Vision", "Five ordered lines, every group n >= 25: level (4), employees (3), revenue (4 bands >= 25), contact frequency (3), sells to (5)", ORDINAL,
     "The vendor's ordered segment keys (tier, seniority, engagement)", "Odds ratio per step (proportional odds, 95% CI); likelihood-ratio test; BH across 15; deviance against the saturated table",
     "Whether the vendor's tiering predicts whether a meeting is worth it and whether the vendor who shapes the vision is chosen",
     "translation", "the vendor's ordered segment lines (level, size, revenue, contact, sells to), Agree → Vision, on the whole scale",
     "Seniority and size sort the experience: bigger, more senior and more engaged accounts get more value and convert more (lexicon L01: persona; target account)",
     "'Never' is rare (about 1%); proportional odds is a model — two of 15 fits rejected (level: Q9, Q16), where the shift is not linear; counts reconstructed from rounded shares; groups, not people (R07)",
     S + "L02_lm35_proportional_odds_along_the_ordered_lines.py", outs("L20261227-02", "models.csv", "groups.csv", "shift.svg", "summary.csv")],
    ["L20261227-03", "analytical", "BY01", "Posterior for a share, from the vendor's own vantage (identity): are the decision-makers who authorize purchases — or those in any decision stage — better served from the meeting to the case than those outside it?",
     "Gelman, A., Carlin, J. B., Stern, H. S., Dunson, D. B., Vehtari, A., & Rubin, D. B. (2013). Bayesian Data Analysis (3rd ed.). CRC, ch. 2 (register BY01)",
     "BY01:<item> for the 21 receiving items (listed in the data file)",
     "valid (valid.csv): BY01 posteriors per item; stage groups overlap (D-STAGE, D-STAGE-BUS), so no test and no stage compared with another (R06); 'outside' counts derived within one item (table total − stage; R01); 42 readings and orientation carried from L20261226-01 (INFERRED)",
     "run", "The vendor maps the buying committee and aims at the economic buyer. Taken from that vantage: does each decision stage — above all those who sign — receive the better experience, against the decision-makers outside the stage?",
     "Agree; Vision; Case", "S5 stages (setting budgets 255, requirements 226, choosing vendors 256, authorizing 207, RFP 148) against the rest of all 319; S6 IT stages of business decision-makers (74–96) against the rest of the 159", RECEIVE,
     "The vendor's buying-committee map", "Posterior mean shares (uniform prior) of stage group and outside group; share of 42 readings on the better side; 95% intervals apart",
     "Whether the person the vendor courts is the person the vendor serves — and what happens to the one who chooses",
     "identity", "decision stage (the vendor's buying-committee map): each stage against those outside it, meeting → case",
     "Find the economic buyer and the committee; the signer is who we sell to (lexicon L18: buying committee; L22: economic buyer)",
     "Descriptive only (overlapping groups, R06); 'outside' groups are small for the largest stages (63–171); medians of about two points; decision-makers in more stages may differ in other ways; groups, not people (R07)",
     S + "L03_by01_the_buying_committee_key.py", outs("L20261227-03", "readings.csv", "stages.csv", "committee.svg", "summary.csv")],
    ["L20261227-04", "analytical", "LM34", "Log-ratio analysis of a several-part answer, used again unchanged: read as compositions, which kinds of decision-maker meet an agenda that leans toward their challenges, and which get material that carries the business case?",
     CODA, "DS01:Q14; IS04:Q14; DS01:Q18; IS04:Q18",
     "method candidate LM34 (E7), used again unchanged on engine-valid DS01 and IS04 combinations: one item's own five substantive options, which add to 100% (R03); one question, one scale, one base at a time (R01, R11); 39 groups n >= 25 (R05); balances fixed before results; BH across 78",
     "run", "Every earlier run cut the agenda (Q14) and the case (Q18) at one box. Read whole: where does the weight of each kind of decision-maker's agenda sit between the vendor and their challenges, and how far does material carry the case?",
     "Vision; Case", "All 319; then each of the 39 groups against all 319", COMPOSE,
     "The decision-maker's whole answer, each part against the others", "Isometric log-ratio balances (toward the customer; pitch over product; material carries the case) with multinomial null bands; Aitchison distance, BH across 78",
     "Whether any kind of customer meets an agenda about their challenges — and who gets material that does the case work",
     "rotation", "every segment line, the agenda (Vision) and the case (Case) read as whole compositions",
     "Our meetings are consultative and our business-case tools do the work for the buyer; enterprise and executive accounts get the most (lexicon L14: consultative selling; L20: business case, ROI calculator)",
     "Balances are defined by the partition fixed before results (INFERRED); 'Other' and 'Don't know' left out of Q18; zero replacement matters for small groups; the null ignores that each group is part of the 319; groups, not people (R07)",
     S + "L04_lm34_agenda_and_case_as_compositions.py", outs("L20261227-04", "groups.csv", "all319.csv", "compositions.svg", "summary.csv")],
    ["L20261227-05", "analytical", "QL02", "Critical incident technique read for concentration: how few behaviours separate the best from the worst sales team and the best from the worst contact — and is that more concentrated than chance?",
     "Flanagan, J. C. (1954). The critical incident technique. Psychological Bulletin 51(4), 327–358 (register QL02); Gini, C. (1912). Variabilità e mutabilità. Bologna; Good, P. (2005). Permutation, Parametric and Bootstrap Tests of Hypotheses (3rd ed.). Springer",
     "QL02:CODE:behaviour",
     "valid (valid.csv): written codes only, no survey share (R08); each respondent compared only with themself (best against worst); null swaps best and worst within each respondent; BH within each pair; codes INFERRED (Phase 5)",
     "run", "Scott: 'we don't have to do a lot to be very different'. Mirrored inside each person: of everything decision-makers name about their best and worst sales team and contact, how few behaviours carry what separates them?",
     "Agree → Relationship (written)", "Respondents with a codable best and a codable worst answer: sales team (Q22 / Q23) and contact (Q24 / Q25)", WRITTEN,
     "The decision-maker comparing their own best with their own worst", "Separation per behaviour (share named in best − in worst); number of behaviours carrying half and four-fifths of the total; Gini; within-person swap null (4,999)",
     "Whether a vendor would need to change many things or a few to move from a decision-maker's worst to their best",
     "mirror", "best ↔ worst within each respondent (sales team | contact)",
     "Win on many fronts: product, price, expertise, responsiveness, relationships — the full playbook (lexicon L26: sales effectiveness)",
     "Codes INFERRED; respondents with both answers codable only (a minority of the 319); polarity ignored (the behaviour named, praised or missed); no level or stakeholder on any respondent",
     S + "L05_ql02_the_vital_few.py", outs("L20261227-05", "codes.csv", "concentration.csv", "vital_few.svg", "summary.csv")],
    ["L20261227-06", "holistic", "LM30", "Partial order (Hasse diagram technique), used again unchanged, with the reading fixed in advance: are the kinds of decision-maker easier to reach at the door — by channel, or by appointments accepted — the ones better served afterwards?",
     HASSE, "IS03:<indicator> for Q3_1 … Q3_6, Q6 and the five later indicators (listed in the data file)",
     "method candidate LM30 (E7), used again unchanged: one share per indicator from engine-valid IS03 combinations, never combined across indicators (R01); 39 groups n >= 25 (R05); 12 readings and the primary reading named before results; restricted permutation null; BH across 12",
     "run", "PT99 rests on an agreement read after the first run of L20261226-06. Named in advance: does the channels order agree with the meeting-to-case order and with each later indicator — and does a second door indicator, appointments accepted, agree too?",
     "Access → Agree; Vision; Case", "The 39 groups (n >= 25)", REACH,
     "The door as the vendor's outreach meets it, then the meeting to the case", "Concordant − discordant group pairs between the door order and the later order or indicator; restricted permutation null (9,999); BH across 12",
     "Whether the customers who are easier to reach are the ones the vendor's process serves best — so that outreach selects its own success",
     "translation", "Access read two ways (channels | appointments accepted) → each later indicator, reading fixed in advance",
     "Reach is a numbers game: more touches and more meetings, and the pipeline follows; who answers is who buys (lexicon L05: cadence, touches; L09: meeting set)",
     "Orientation of the indicators INFERRED (carried); Q6 has 14 options cut at two a week; the later answers are those read on 2026-12-24 to -26; groups overlap; groups, not people (R07)",
     S + "L06_lm30_reachability_fixed_in_advance.py", outs("L20261227-06", "groups.csv", "readings.csv", "reach.svg", "summary.csv")],
    ["L20261227-07", "holistic", "LM36", "Incidence-based accumulation and Chao2 richness (new), on the lab's own evidence: after twenty-four runs, is the lab still finding new readings — or re-finding the ones it holds?",
     CHAO, "(method candidate LM36, new today; cross-run, the lab's own evidence)",
     "method candidate LM36, new today (E7): runs as sampling units, patterns as species, cells read unchanged from the 2026-12-26 meta-matrix (checksum in inputs/inputs_manifest.csv); species sets fixed before results; no survey share or written count combined (R01, R08)",
     "run", "A pattern counts only when it recurs from another vantage. Over the runs so far, how many readings were supported once and never again, how many were found again — and how many would the same vantages still find?",
     "all (cross-run)", "Every evidence cell 2026-12-03 to 2026-12-26 (577 cells, 24 runs)", "Patterns × runs: supported, touched (supports, robustness, contrasts), contrasted",
     "The lab's own process, run by run", "Observed richness, Q1 and Q2, Chao2 with 95% interval, incidence coverage; accumulation in run order and over 999 random orders",
     "Whether the lab's view of the customer is converging or still opening",
     "translation", "the lab's runs, then ↔ now (cross-run accumulation)",
     "(not applicable — the lab's own evidence)",
     "Patterns and roles are authored by the lab (INFERRED); runs are not independent samples (each reads the last); 'touched' patterns are created at their first cell, so their curve is partly built in; a reading about the lab, not about decision-makers",
     S + "L07_lm36_has_the_lab_saturated.py", outs("L20261227-07", "runs.csv", "richness.csv", "saturation.svg", "summary.csv")],
    ["L20261227-08", "holistic", "DS06", "Rank items within one question, against the vendor's attention across every ranked question: do the items the vendor has words for rank higher or lower with decision-makers — and does any kind of decision-maker rank them the vendor's way?",
     "Kendall, M. G. (1938). A new measure of rank correlation. Biometrika 30(1–2), 81–93; Agresti, A. (2013). Categorical Data Analysis (3rd ed.). Wiley (register DS06); Good, P. (2005). Permutation, Parametric and Bootstrap Tests of Hypotheses (3rd ed.). Springer",
     "DS06:<question set> for Q1, Q3, Q4, Q7, Q8, Q11, Q13, Q15, Q19 (listed in the data file)",
     "valid (valid.csv): ranks inside one question only (R01), one base per question (R11); attention = lexicon citations (INFERRED); stratified permutation null keeps how many items of each question are attended; groups described, not compared",
     "run", "Question by question, the vendor's vocabulary names some items and not others. Over every ranked question at once: does the vendor's attention run with the decision-makers' priorities, against them — or does it depend on the gate?",
     "Baseline → Case", "All 319, nine ranked questions; the 39 groups descriptively", ATTN,
     "The vendor's attention (what its vocabulary names), against the decision-makers' order of priority", "Kendall S between attention and share inside each question, summed; permutation null (19,999); per gate; sign in each group",
     "Whether the vendor attends to what the customer puts first — and where it stops",
     "inversion", "vendor attention ↔ decision-maker priority, every ranked question Baseline → Case",
     "Our methodology covers the whole journey: every stage has its play (lexicon L01–L26)",
     "Attention counts lexicon citations (INFERRED), not the vendor's spending or behaviour; Q3, Q4 and Q15 carry no information (uniform attention); the 39-of-39 split is descriptive (groups overlap and are parts of the 319)",
     S + "L08_ds06_vendor_attention_against_customer_priority.py", outs("L20261227-08", "items.csv", "questions.csv", "groups.csv", "attention.svg", "summary.csv")],
    ["L20261227-09", "holistic", "CM04", "Correlation of two measures across groups, read as a network: across the 39 kinds of decision-maker, which answers from the door to the case rise and fall together — by gate, or by side?",
     "Robinson, W. S. (1950). Ecological correlations and the behavior of individuals. American Sociological Review 15(3), 351–357; Agresti (2013) (register CM04); Clauset, A., Newman, M. E. J., & Moore, C. (2004). Finding community structure in very large networks. Physical Review E 70, 066111; Hubert, L., & Arabie, P. (1985). Comparing partitions. Journal of Classification 2(1), 193–218",
     "CM04:<a>+<b> for the 701 engine-valid pairs (listed in the data file)",
     "valid_with_condition (valid.csv): CM04 across groups describes groups, not people (R07); one share per measure, never combined (R01); 39 groups n >= 25 (R05); restricted permutation null within dimension; BH across 701; labels (gate, side) fixed before results",
     "run", "The lab has mapped groups, types and question pairs, never the answers as one network of co-movement. Across kinds of decision-maker, do the answers that rise together share a gate, or a side — what reaches them, what they receive, what they value?",
     "Access; Agree; Vision; Case", "The 39 groups (n >= 25); 45 measures", COMOVE,
     "The answers themselves, linked by how they move across kinds of decision-maker", "Pearson r across groups per pair; restricted permutation null (999); BH; greedy-modularity communities; ARI with gate and with side",
     "Whether the customer's experience is organised by the vendor's funnel — or along another axis",
     "translation", "co-movement across groups, door ↔ received ↔ valued, Access → Case (topology)",
     "The funnel organises the customer: each stage is its own conversation, handled by its own team (lexicon L05, L10, L16, L20)",
     "Ecological: links describe groups, not people (R07); groups overlap across dimensions; modularity communities are one partition among several; 20 measures have no link beyond BH and two only negative ones, so the ARI rests on the 23 with a positive link",
     S + "L09_cm04_what_moves_together_across_the_gates.py", outs("L20261227-09", "pairs.csv", "nodes.csv", "network.svg", "summary.csv")],
    ["L20261227-10", "holistic", "LM04", "Conceptually ordered meta-matrix across outputs (cross-case display), updated with today's cells", MILES,
     "(method candidate LM04, unchanged since 2026-12-04; cross-run)",
     "method candidate LM04 (E7): status rule fixed 2026-12-04 and unchanged; earlier cells read unchanged from the 2026-12-26 meta-matrix (checksum in inputs/inputs_manifest.csv); roles of today's cells authored before status is computed",
     "run", "After today's cells, which readings recur from another vantage point on other questions, which met a contrast, and which are new?",
     "all (cross-run)", "Every pattern and every evidence cell 2026-12-03 to today", "Patterns × outputs (roles: supports, robustness, mirror, colour, contrasts)",
     "The lab's readings across twenty-five runs", "Status per pattern by the fixed rule; tested flag reported beside status",
     "Which readings about the customer survive a change of vantage",
     "translation; rotation; inversion; mirror; identity", "every operation and line used so far (cross-run)", "(not applicable — the lab's own synthesis)",
     "Roles are authored (INFERRED); recurrence counts vantages, not people; a pattern stays INFERRED until Scott accepts it",
     S + "L10_lm04_pattern_update.py", outs("L20261227-10", "meta_matrix.csv", "meta_matrix.svg", "summary.csv")],
    # ---- proposal only
    ["P20261227-01", "proposal_only", "IS05", "McNemar test of the primary-contact role, paired by respondent: is the account manager named for the best relationship and a salesperson for the worst?",
     "McNemar, Q. (1947). Psychometrika 12, 153–157 (register)",
     "—", "not expressible (engine gap, carried from P20261208-01): the contact-role extraction (05_open_ended/index/contact_roles.csv, Phase 5 M12) is not a field of 06_visualization/inventory/data_register.csv",
     "proposal_only", "L20261227-05 finds continuity the behaviour that most separates the best contact from the worst; whether that person is an account manager or a salesperson is extracted but not registered.",
     "Relationship (written)", "—", "—", "—", "—", "—", "mirror", "—", "—", "Adding the contact-role field to the data register would let the engine pass it", "", ""],
    ["P20261227-02", "proposal_only", "LM32", "Specification curve inside function × company size: does the level that carries the worse experience (PT96) move again with the size of the company?",
     "Simonsohn, Simmons & Nelson (2020) (method candidate LM32)",
     "—", "not expressible: the published cross tables give level inside function (D-LEVEL-IT, D-LEVEL-BUS) but no level × size or function × size table; respondent-level structured answers do not exist (R04)",
     "proposal_only", "PT96 lead (2026-12-26): rotate once more along company size inside each function.", "Agree → Case", "—", "—", "—", "—", "—", "rotation", "—", "—",
     "Needs a level × size cross table from the source or respondent-level structured answers (reserved slots in the schema, ADR-009)", "", ""],
    ["P20261227-03", "proposal_only", "CM04", "Correlation across groups between accepting follow-on meetings (Q10) and choosing the vendor who turned a vision into a path (Q16): translation from Agree to Vision",
     "Robinson, W. S. (1950). American Sociological Review 15(3), 351–357 (register CM04)",
     "—", "not expressible: Q10 and Q16 have no top-box field in the data register, so valid.csv holds no CM04 combination pairing them (engine gap carried since 2026-12-10); L20261227-02 reads each on its whole scale instead, one at a time",
     "proposal_only", "L20261227-02 finds both shift up with contact frequency before correction; whether the kinds of decision-maker who accept more follow-ons also more often choose the vision-led vendor needs a pairing the engine does not hold.",
     "Agree → Vision", "—", "—", "—", "—", "—", "translation", "—", "—", "Top-box fields for Q9, Q10, Q16, Q19 would let the engine pass it; would describe groups only", "", ""],
]

REUSE = {"LM04": ("L20261227-10", "used again unchanged by"), "LM30": ("L20261227-06", "used again unchanged, with the reading fixed in advance and Q6 as a second door, by"),
         "LM34": ("L20261227-04", "used again unchanged, on the five-option agenda (Q14) and case (Q18), by")}
NEW = [
    {"method_id": "LM35", "discipline": "Categorical data analysis (statistics)", "method": "Proportional-odds (cumulative logit) model for grouped ordinal counts along an ordered line of published groups",
     "question": "Along an ordered line of published groups (level, size, contact frequency), does the whole distribution of an ordinal answer shift — and by how much per step — rather than one box of it?",
     "arity": "one × cohorts", "formats": "one;grid", "min_level": "ordinal", "needs_partition": "yes", "operation": "compare", "needs_respondent_level": "no",
     "output": "Per item × line: cumulative-logit slope with 95% CI and odds ratio per step; likelihood-ratio test of no trend; deviance against the saturated groups × categories table (tests linearity and proportional odds together); BH across models",
     "caveat": "A model: the proportional-odds and linear-score assumptions are tested by the deviance and reported; group scores 1..k are an assumption about spacing; counts reconstructed from rounded shares; describes how group distributions shift, not how any person answers (R07)",
     "citation": PO,
     "prerequisites_testable": "(1) one ordinal item per model (level ordinal or above in the data register, R02) with an engine-valid IS04 combination; (2) one exclusive, tabulated dimension with a natural order (R06); (3) every group n >= 25 (R05); (4) categories ordered and fixed before results, non-substantive answers left out; (5) multiplicity correction across the models stated before results",
     "origin": "new (analysis lab)", "proposed_on": DATE, "first_used_by": "L20261227-02", "status": "candidate — not in method_register.csv; for Scott"},
    {"method_id": "LM36", "discipline": "Ecology (biodiversity estimation) applied to qualitative saturation",
     "method": "Incidence-based accumulation curve and Chao2 richness estimate, with incidence sample coverage, on runs × readings",
     "question": "With runs as sampling units and readings (patterns) as species, how many readings has the lab found once only, how many again — and how many would the same vantages eventually find (saturation)?",
     "arity": "set × runs", "formats": "derived", "min_level": "binary", "needs_partition": "no", "operation": "describe; estimate", "needs_respondent_level": "no",
     "output": "Observed richness, singletons (Q1) and doubletons (Q2), bias-corrected Chao2 with log-normal 95% interval, incidence coverage; accumulation curve in run order and averaged over random orders",
     "caveat": "Runs are not independent samples (each run reads the last); species are authored by the lab (INFERRED); Chao2 is a lower-bound estimator; a reading about the lab's process, not about decision-makers",
     "citation": CHAO,
     "prerequisites_testable": "(1) at least 10 sampling units (runs) with committed evidence cells; (2) species sets and roles fixed before results; (3) incidence = presence of a cell of the stated role(s) in a run; (4) no survey share or written count combined (R01, R08); (5) seed and number of random orders stated",
     "origin": "new (analysis lab)", "proposed_on": DATE, "first_used_by": "L20261227-07", "status": "candidate — not in method_register.csv; for Scott"},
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
