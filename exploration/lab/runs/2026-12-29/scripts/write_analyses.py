#!/usr/bin/env python3
"""write_analyses.py — the authored catalogue of the 2026-12-29 run: one row per analysis (and per proposal_only item), with Scott's
five-part frame (scope, items compared, vantage point, scale, stakes for the customer), the operation and the line of demarcation.
Text here is authored, not computed: it holds no result numbers (those live in each output's data file and are read by
build_report.py). Question wording quoted VERBATIM from 01_instrument_reconstruction/question_map.csv (abridged where marked).
Two new method candidates today (LM37 configural frequency analysis; LM38 joint confidence sets for ranks), appended to
exploration/lab/method_candidates.csv; notes the unchanged re-use of LM04, LM07, LM30 and LM34.
Two analyses carry readings named in advance on 2026-12-28 (L20261229-01 for PT107 on answers not yet behind it; L20261229-07, the split of
PT99's doors), following the replication quota proposed on 2026-12-27 (PT105) — applied as the lab's own practice; the rule waits for Scott.
Structure carried from the 2026-12-28 run (commit 74d4277).
Usage: python3 -I exploration/lab/runs/2026-12-29/scripts/write_analyses.py
"""
import csv
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
ROOT = Path(__file__).resolve().parents[5]
DATE = "2026-12-29"
S = f"exploration/lab/runs/{DATE}/scripts/"
O = f"exploration/lab/runs/{DATE}/outputs/"
F = ["output_id", "lane", "method_id", "method", "citation", "combo_id", "rule_check", "status", "question", "gate", "scope", "items_compared",
     "vantage_point", "scale", "stakes_for_customer", "operation", "line_of_demarcation", "vendor_view_INFERRED", "limits", "script", "outputs"]
ACCESS = ("Q3 'How likely are you to respond to each method of being contacted by a vendor sales person?' Q3_1 'Phone' … Q3_6 'Letter/mail'; Q4 'How often do you "
          "initiate a meeting after the following types of referrals?' Q4_1 'Referral from a colleague in the company' … Q4_4 'Referral from a superior'; Q5 'In your best "
          "estimate, what percentage of the requests to meet with you are screened out by a staff member or administrative staff member?' (VERBATIM, abridged)")
RANKED = ("Q1 'What qualities make a vendor a strategic, value-added provider?' Q1_1 … Q1_10; Q7 'For what reasons do you to take an appointment?' Q7_1 … Q7_7; Q8 "
          "'When you meet with a vendor sales person, in general how often are they prepared for the meeting with you in the following ways?' Q8_1 … Q8_7 ('Frequently'); "
          "Q11 'What would you consider a valuable meeting with a vendor sales person?' Q11_1 … Q11_6; Q13 'How important and differentiating are the following for a meeting "
          "with a vendor sales person?' Q13_1 … Q13_9 ('Important, and a differentiator'); Q19 'How important are the following attributes for shaping a vision into a clear "
          "program plan?' Q19_1, Q19_2, Q19_3, Q19_5, Q19_6 ('Very' or 'Somewhat important'); Q15 'Think of a situation where you were initially interested … What were some of "
          "the reasons why you pulled back…' Q15_1 … Q15_6 (VERBATIM, abridged)")
CALENDAR = ("Q6 'In a typical week, how many vendor sales person appointments do you accept?' (weights); 77 binary readings Baseline → Case: Q1_1 … Q1_10; Q3_1 … Q3_6; "
            "Q4_1 … Q4_4; Q5; Q7_1 … Q7_7; Q8_1 … Q8_7; Q9; Q10; Q11_1 … Q11_6; Q12_1 … Q12_9; Q13_1 … Q13_9; Q14; Q15_1 … Q15_6; Q16; Q17; Q18; Q19_1, 2, 3, 5, 6; "
            "Q20 (cuts listed in the data file; VERBATIM wording in question_map.csv)")
LOSS = ("Q15 'Think of a situation where you were initially interested in what a vendor was talking to you about, but you changed your mind and did not make a purchase. "
        "What were some of the reasons why you pulled back…' Q15_1 'I pursued the opportunity with a different vendor.' … Q15_6 'I didn't have a clear path in my mind on who "
        "I'd delegate this assignment to for successful execution.' (VERBATIM, abridged)")
CASE = ("Q17 'Which of the following best describes the process of developing a business case to justify investment for you/your organization?' — 'Very easy, we do it all "
        "the time' / 'Sometimes challenging' / 'Always challenging' / 'Extremely challenging, but we have done it before' / 'We don't have the capability to do this work, we "
        "would need external help for this' (VERBATIM)")
WRITTEN = ("Q21 (what most differentiates a vendor, asked in the abstract), Q22 / Q24 (the most effective sales team; the best relationship with a primary contact) and Q23 / "
           "Q25 (the least effective; the worst) — SERVQUAL codes (Phase 5 layer, INFERRED)")
DOORS = ("Decision-maker's doors: Q3_1 … Q3_6 ('Frequently' likely to respond) and Q6 (two or more appointments a week); others' doors: Q4_1 … Q4_4 ('Frequently' initiates "
         "a meeting after a referral) and Q5 (40% or fewer screened out); later: Q8_3 'Knowledgeable about my specific business', Q9, Q12_5 'The materials provided are "
         "relevant and useful to me.', Q14 options 4–5, Q18 options 1–3 (VERBATIM, abridged)")
AGENDA = ("Q14 'Thinking of a typical meeting with a vendor sales team (or person), how would you characterize their agenda in your interactions?…' — five options from "
          "'They only want to tell me about their products and services and present what they do.' to 'They are genuinely interested in partnering with us to make sure our "
          "initiative is successful.' (VERBATIM, abridged)")
SCREEN = "Q5 'In your best estimate, what percentage of the requests to meet with you are screened out by a staff member or administrative staff member?' — '0%-20%' … '81%-100%' (VERBATIM)"
GELMAN = "Gelman, A., Carlin, J. B., Stern, H. S., Dunson, D. B., Vehtari, A., & Rubin, D. B. (2013). Bayesian Data Analysis (3rd ed.). CRC"
DL = ("DerSimonian, R., & Laird, N. (1986). Meta-analysis in clinical trials. Controlled Clinical Trials 7(3), 177–188; " + GELMAN + ", ch. 5 (register BY03)")
RANKS = ("Klein, M., Wright, T., & Wieczorek, J. (2020). A joint confidence region for an overall ranking of populations. Journal of the Royal Statistical Society C 69(3), "
         "589–606; Mogstad, M., Romano, J. P., Shaikh, A. M., & Wilhelm, D. (2024). Inference for ranks with applications to mobility across neighbourhoods and academic "
         "achievement across countries. Review of Economic Studies 91(1), 476–518; Holm, S. (1979). A simple sequentially rejective multiple test procedure. Scandinavian "
         "Journal of Statistics 6(2), 65–70")
SIZE = ("Patil, G. P., & Rao, C. R. (1978). Weighted distributions and size-biased sampling with applications to wildlife populations and human families. Biometrics 34(2), "
        "179–189; Cox, D. R. (1969). Some sampling problems in technology. In N. L. Johnson & H. Smith (Eds.), New Developments in Survey Sampling (pp. 506–527). Wiley; "
        "Feld, S. L. (1991). Why your friends have more friends than you do. American Journal of Sociology 96(6), 1464–1477")
BY02 = GELMAN + ", ch. 2 (register BY02)"
AITCH = ("Aitchison, J. (1986). The Statistical Analysis of Compositional Data. Chapman & Hall; Egozcue, J. J., Pawlowsky-Glahn, V., Mateu-Figueras, G., & Barceló-Vidal, C. "
         "(2003). Mathematical Geology 35(3), 279–300; Martín-Fernández, J. A., Barceló-Vidal, C., & Pawlowsky-Glahn, V. (2003). Mathematical Geology 35(3), 253–278")
CFA = ("Lienert, G. A. (1969). Die Konfigurationsfrequenzanalyse als Klassifikationsmittel in der klinischen Psychologie. In M. Irle (Ed.), Bericht über den 26. Kongress der "
       "Deutschen Gesellschaft für Psychologie (pp. 244–253). Hogrefe; von Eye, A. (1990). Introduction to Configural Frequency Analysis. Cambridge University Press; von Eye, "
       "A. (2002). Configural Frequency Analysis: Methods, Models, and Applications. Erlbaum; Parasuraman, A., Zeithaml, V. A., & Berry, L. L. (1988). Journal of Retailing "
       "64(1), 12–40 (codes)")
HASSE = ("Brüggemann, R., & Patil, G. P. (2011). Ranking and Prioritization for Multi-indicator Systems: Introduction to Partial Order Applications. Springer; Brüggemann, R., "
         "Halfon, E., Welzl, G., Voigt, K., & Steinberg, C. E. W. (2001). Journal of Chemical Information and Computer Sciences 41(4), 918–925")
KR = "Kaufman, L., & Rousseeuw, P. J. (1990). Finding Groups in Data. Wiley (register CM02); Rousseeuw, P. J. (1987). Journal of Computational and Applied Mathematics 20, 53–65"
GREEN = "Greenacre, M. (2017). Correspondence Analysis in Practice (3rd ed.). CRC (register CM01)"
MILES = "Miles, M. B., Huberman, A. M., & Saldaña, J. (2014). Qualitative Data Analysis: A Methods Sourcebook (3rd ed.). SAGE, ch. 7–8"
ROB = "Robinson, W. S. (1950). Ecological correlations and the behavior of individuals. American Sociological Review 15(3), 351–357 (register CM04)"


def outs(oid, *names):
    return "; ".join(O + f"{oid}_{n}" for n in names)


ROWS = [
    ["L20261229-01", "analytical", "BY03", "Partial pooling across groups, translated to the door as a replication named in advance: do industries differ in how they are reached, and is the public sector on the harder side?",
     DL, "BY03 combinations for Q3 (top box, top two), Q4 (top box, top two) and Q5 (listed in the data file)",
     "valid (valid.csv, valid_with_condition R07 / R05): one item and cut per reading (R01); industries do not overlap (R06); media (14) shown raw, never pooled or compared (R05); P1 and P2 fixed before results; heterogeneity BH across 22",
     "run", "PT107 (2026-12-28): where industries differ from the meeting to the case, the public sector is served worse. Named in advance on answers not yet behind it: at the door — answering, referrals, screening — do industries differ, and is the public sector harder to reach?",
     "Access", "Six industries n >= 25 (finance 60, manufacturing and high tech 97, public sector 26, retail 33, services 60, utilities and telecoms 29); media 14 shown raw", ACCESS,
     "The vendor's vertical (industry) key, moved from the room to the door", "Between-industry tau (DerSimonian–Laird), shrinkage, pooled shares; heterogeneity Q, BH across 22; public sector's side where tau > 0",
     "Whether an industry play changes how a customer can be reached — and whether the public sector is harder to reach as well as served worse",
     "translation", "industry (the vendor's vertical key), Agree → Case translated to Access (replication named in advance)",
     "Industry specialists open doors: each vertical has its own way in (lexicon L01 target account; L05 prospecting; L06 gatekeeper)",
     "Orientation (higher = easier to reach) INFERRED; public sector n 26, at the minimum; P1 and P2 held by narrow margins and nothing is beyond BH; groups, not people (R07)",
     S + "L01_by03_the_vertical_key_at_the_door.py", outs("L20261229-01", "pooling.csv", "cells.csv", "industries.csv", "door.svg", "summary.csv")],
    ["L20261229-02", "analytical", "LM38", "Joint confidence sets for ranks (new): the vendor's ranked lists, one per gate — which places do the answers settle?",
     RANKS, "DS06 combinations for Q1, Q7, Q8 (top box), Q11, Q13 (differentiator), Q19 (top two) and Q15 (listed in the data file)",
     "method candidate LM38 (E7, new today) on engine-valid DS06 combinations: one question at a time, never a rank across questions (R01); items of one question share stem, scale and base (R11); worst-case bound for same-people pairs (R04); Holm across pairs within each question × group",
     "run", "A vendor reads a survey as a ranked list — the top three things customers want, the number-one reason for a meeting, the main reason deals are lost. Which of those places do the decision-makers' answers settle when every statement about the order must hold at once — and which hide a tie?",
     "Baseline; Access; Agree; Vision; Case", "All 319; IT (160) and business (159) decision-makers, each read on its own", RANKED,
     "The vendor's ranked list (identity), inverted to what the answers can rank", "Rank set [1 + surely above, K − surely below] per item; top-three places settled; first and last settled; pairs ordered (Holm, 5%)",
     "Whether a vendor building its message on 'the customer's number one' is building on a tie",
     "identity; inversion; translation", "the vendor's ranked list ↔ what the answers settle, one ranked question per gate (Baseline → Case)",
     "Lead with the customer's top priority; the survey tells us what it is (lexicon L03 value proposition; L02 messaging)",
     "The worst-case bound is conservative (it ignores how two answers go together within a person, which the tables do not give); several-answer items are not a partition; 'Other' and 'Don't know' left out; groups, not people (R07)",
     S + "L02_lm38_what_the_ranked_list_can_tell.py", outs("L20261229-02", "ranks.csv", "questions.csv", "ranks.svg", "summary.csv")],
    ["L20261229-03", "analytical", "LM07", "Size-biased distribution, carried from appointments to answers: the customer a vendor's calendar shows, gate by gate",
     SIZE, "DS05:Q6 (weights) with DS02 / DS03 combinations for the 77 readings (listed in the data file)",
     "method candidate LM07 (E7), used again: weights from Q6 only, applied inside one item at a time (R01); partitions with every group n >= 25 (R05); groups of one partition do not overlap (R06); P1 and P2 fixed before results; with and without the answer of 80",
     "run", "PT19 and PT108: a vendor meets decision-makers in proportion to the appointments they accept. If its picture of customers came from its meetings, how far would each answer move from the decision-makers' own picture — and along which segment key?",
     "Baseline; Access; Agree; Vision; Case", "Six partitions of all 319 with every group n >= 25: function, level, employees, contact frequency, region, sells to", CALENDAR,
     "The calendar's view of the customer (identity), inverted to all 319", "Meeting-weighted minus unweighted share per reading and partition (points); median and max absolute shift; share under 2 points",
     "Whether what salespeople learn in meetings is a picture of their customers — or of the customers who take the most meetings",
     "identity; inversion", "meeting-weighted ↔ unweighted, along six segment keys, Baseline → Case",
     "We know our customers: our salespeople meet them every week (lexicon L09 meeting set; L26 win/loss analysis)",
     "Between-group part of the size bias only — how appointments go with answers inside a group is not in the tables (R04); Q6 values as tabulated; groups, not people (R07)",
     S + "L03_lm07_the_customer_the_calendar_shows.py", outs("L20261229-03", "shifts.csv", "weights.csv", "calendar.svg", "summary.csv")],
    ["L20261229-04", "analytical", "BY02", "Probability one group's share exceeds another's, read by inversion of the vendor's loss codes: does the persona key change where the purchase was lost?",
     BY02, "BY02:Q15_1; BY02:Q15_2; BY02:Q15_3; BY02:Q15_4; BY02:Q15_5; BY02:Q15_6",
     "valid (valid.csv, valid_with_condition: non-overlapping groups, n >= 25): one item per reading (R01); pairs do not overlap (R06); 'clear' rule and PT04 prediction fixed before results; classes INFERRED, never summed",
     "run", "A vendor files lost purchases under its own codes (lost to competitor, no decision, risk, no champion). In the decision-makers' words (Q15), does IT vs business or North America vs Europe change where the purchase was lost — on the vendor's side or inside the customer's company?",
     "Case", "ITDM 160 vs BDM 159; North America 157 vs Europe 162", LOSS,
     "The vendor's loss codes, inverted to the customer's reasons, rotated across two persona keys", "Posterior P(A > B) (uniform priors); posterior difference with 95% interval; 'clear' at P > 0.975 or < 0.025",
     "Whether the reasons a purchase is lost depend on who the customer is — or are the same everywhere",
     "inversion; rotation", "vendor loss codes ↔ decision-maker reasons; IT ↔ business; North America ↔ Europe",
     "We lose to competitors; when deals stall it is the customer's indecision (lexicon L23 stalled / no decision; L24 lost to competitor)",
     "Twelve descriptive readings with no correction (about 0.6 clear by chance); vendor codes attached by the lab (INFERRED); counts round(share × base); groups, not people (R07)",
     S + "L04_by02_where_the_deal_was_lost.py", outs("L20261229-04", "pairs.csv", "losses.svg", "summary.csv")],
    ["L20261229-05", "analytical", "LM34", "Log-ratio analysis of a several-part answer, used again unchanged on the business case (Q17): where does the weight sit across every kind of decision-maker?",
     AITCH, "DS01:Q17; IS04:Q17",
     "method candidate LM34 (E7), used again unchanged (functions carried from L20261227-04) on engine-valid DS01 and IS04 combinations: one item's own five options (R03); one question, scale and base (R01, R11); 39 groups n >= 25 (R05); balances and predictions fixed before results; BH across 39",
     "run", "The vendor's business-case play assumes the customer cannot build the case alone. Read whole, across every kind of decision-maker: where does the weight of Q17 sit, and does any group depart from all 319?",
     "Case", "The 39 groups n >= 25 (exclusive lines)", CASE,
     "The decision-maker's own capability, against the vendor's business-case play", "Composition; CAN BUILD IT and ROUTINE balances (ilr); Aitchison distance from all 319; multinomial null (4,999); BH across 39",
     "Whether a vendor's ROI calculator meets a need or arrives where the customer already does the work",
     "rotation; inversion", "every segment line at the Case gate; the vendor's play ↔ the customer's capability",
     "Customers cannot build the business case; our ROI calculator and value engineering do it for them (lexicon L20 business case; ROI calculator)",
     "Zero replacement for rare options (option 5 under 2%); balances INFERRED; the null ignores that each group is part of the 319 (conservative); groups, not people (R07)",
     S + "L05_lm34_the_business_case_as_a_composition.py", outs("L20261229-05", "groups.csv", "all319.csv", "case.svg", "summary.csv")],
    ["L20261229-06", "holistic", "LM37", "Configural frequency analysis (new) of one person's three written answers: said, credited in the best, found in the worst",
     CFA, "MK03:CODE:servqual",
     "method candidate LM37 (E7, new today) on the engine-valid MK03 written-code combination: written answers only (R08); each respondent compared only with themself; configurations and predictions fixed before results; BH across 40",
     "run", "A win/loss interview assumes the customer names what matters, credits it when it is there and misses it when it is not. Read across one person's three answers — the abstract (Q21), the best, the worst — which patterns occur more or less often than independence gives?",
     "All gates (written)", "Respondents with a codable Q21, a codable best (Q22 or Q24) and a codable worst (Q23 or Q25)", WRITTEN,
     "One decision-maker's three answers together (abstract, best, worst)", "Observed and expected frequency of each of 8 configurations per dimension; exact binomial; type / antitype beyond BH across 40",
     "Whether what a customer says matters is what they credit and miss — or a lens they bring to everything",
     "mirror; rotation", "said ↔ credited ↔ found, within each person (abstract ↔ best ↔ worst)",
     "Ask customers what matters and they will tell you; win/loss interviews tell us why we won and lost (lexicon L26 win/loss analysis; sales effectiveness)",
     "SERVQUAL codes INFERRED (Phase 5); tangibles and reliability rare (expected counts below 1 in several cells); best and worst pooled across team and contact; written answers only",
     S + "L06_lm37_cfa_said_credited_missed.py", outs("L20261229-06", "cells.csv", "margins.csv", "cfa.svg", "summary.csv")],
    ["L20261229-07", "holistic", "LM30", "Partial order (Hasse diagram technique), used again unchanged on the split fixed in advance: doors the decision-maker holds, doors others hold",
     HASSE, "IS03 combinations for Q3_1 … Q3_6, Q6, Q4_1 … Q4_4, Q5 and the five later indicators (listed in the data file)",
     "method candidate LM30 (E7), used again unchanged (code carried from L20261228-03); every indicator an engine-valid IS03 field; readings S1–S3 named on 2026-12-28; restricted permutation null; BH across 13",
     "run", "After PT99's failed replication (2026-12-28) a split was named for a later run: do the doors the decision-maker holds (answering, accepting) order the kinds of decision-maker as the meeting-to-case answers do, and the doors others hold (a referrer, staff) not?",
     "Access → Agree → Vision → Case", "The 39 groups n >= 25 (exclusive lines)", DOORS,
     "The decision-maker's own doors against the doors others keep", "Concordant − discordant pairs between orders; restricted permutation null (9,999); one-sided p; BH across 13",
     "Whether the way in that a vendor can earn (being answered, being accepted) is the one that leads somewhere — and the bought or borrowed ways in (referrals, getting past staff) are not",
     "translation; inversion", "who holds the door (the decision-maker ↔ others) → later indicators",
     "A warm introduction and getting past the gatekeeper are the way in (lexicon L06 gatekeeper; L07 warm intro; referral)",
     "Orientation INFERRED; the answers are those behind PT99 and its failed replication, so a result is robustness for PT99; the others' order compares few pairs (61 of 741); groups, not people (R07)",
     S + "L07_lm30_doors_the_decision_maker_holds.py", outs("L20261229-07", "readings.csv", "groups.csv", "doors.svg", "summary.csv")],
    ["L20261229-08", "holistic", "CM02", "Cohort profile clustering on the agenda decision-makers meet: does any kind of decision-maker meet a different agenda?",
     KR, "CM02:Q14",
     "valid (valid.csv, valid_with_condition R07 / R05): one question's own five options; 39 groups n >= 25; subsample null and prediction fixed before results",
     "run", "The vendor tailors its pitch by segment. From the decision-makers' side: do the published groups fall into types by the agenda salespeople actually bring (Q14) — or is it one agenda for everyone?",
     "Vision", "The 39 groups n >= 25 (exclusive lines)", AGENDA,
     "The segmented playbook (identity), read as the agenda each segment receives", "Average-linkage clusters of five-option profiles; mean silhouette, k = 2 … 6; subsample null (300); options 4–5 per group",
     "Whether segment playbooks reach the customer as different agendas",
     "rotation", "every segment line at Vision (types of agenda)",
     "Each segment gets its own narrative: C-suite, IT, industry (lexicon L12 pitch; L14 consultative selling)",
     "Clusters describe groups, which share respondents across dimensions (R07); silhouette in a five-part space is coarse; groups, not people",
     S + "L08_cm02_agenda_types.py", outs("L20261229-08", "clusters.csv", "silhouettes.csv", "profiles.csv", "agenda.svg", "summary.csv")],
    ["L20261229-09", "holistic", "CM01", "Correspondence analysis of screening (Q5): the gatekeeper map of 39 kinds of decision-maker",
     GREEN, "CM01:Q5",
     "valid (valid.csv, valid_with_condition R07 / R05): one question's own five bands (a partition, R03); 39 groups n >= 25; subsample null and readings fixed before results (axis 2 readings added after results, stated)",
     "run", "The vendor calls it getting past the gatekeeper. Inverted: screening is part of how decision-makers hold access back. Where does each kind of decision-maker sit on the map of how many requests staff screen out — and is the map more than sampling?",
     "Access", "The 39 groups n >= 25 (exclusive lines)", SCREEN,
     "The gatekeeper (vendor term), read as the decision-maker's own door", "Row and column coordinates; inertia and share by axis; subsample null of total inertia (300)",
     "Whether the 'gatekeeper' a vendor tries to get past is a property of the person it wants to reach",
     "inversion; rotation", "gatekeeper (obstacle) ↔ the decision-maker's held-back access, every segment line",
     "Gatekeepers block access to the decision-maker; get past them (lexicon L06 getting past the gatekeeper)",
     "Axis 1 did not order the bands as the fixed orientation assumed — the gradient lies on axis 2 (read after results, stated); groups share respondents across dimensions: the map describes groups, not people (R07)",
     S + "L09_cm01_the_gatekeeper_map.py", outs("L20261229-09", "rows.csv", "columns.csv", "map.svg", "summary.csv")],
    ["L20261229-10", "holistic", "LM04", "Conceptually ordered meta-matrix across outputs (cross-case display), updated with today's cells",
     MILES, "(method candidate LM04, unchanged since 2026-12-04; cross-run)",
     "method candidate LM04 (E7): status rule fixed 2026-12-04 and unchanged; earlier cells read unchanged from the 2026-12-28 meta-matrix (checksum in inputs/inputs_manifest.csv); roles of today's cells authored before status is computed",
     "run", "After today's cells, which readings recur from another vantage point on other questions, which met a contrast — above all in the two readings named in advance — and which are new?",
     "all (cross-run)", "Every pattern and every evidence cell 2026-12-03 to today", "Patterns × outputs (roles: supports, robustness, mirror, colour, contrasts)",
     "The lab's readings across twenty-seven runs", "Status per pattern by the fixed rule; tested flag reported beside status",
     "Which readings about the customer survive a change of vantage",
     "translation; rotation; inversion; mirror; identity", "every operation and line used so far (cross-run)",
     "(not applicable — the lab's own synthesis)",
     "Roles are authored (INFERRED); recurrence counts vantages, not people; a pattern stays INFERRED until Scott accepts it",
     S + "L10_lm04_pattern_update.py", outs("L20261229-10", "meta_matrix.csv", "meta_matrix.svg", "summary.csv")],
    ["P20261229-01", "proposal_only", "CM04", "Correlation across groups between the agenda (Q14) and building the case alone (Q18): a replication of PT15 named in advance on answers not yet behind it",
     ROB, "—", "not expressible: valid.csv pairs Q18__self_built with Q8 and Q12 items only; Q14 has no binary field the engine pairs with it (CM04 holds Q14 only with Q11_1 and Q11_6)",
     "proposal_only", "PT15 (emerging on direction only) reads that where what the vendor brings is about the customer, fewer decision-makers build the case alone (Q8, Q12 × Q18). The one received answer not yet behind it is the agenda (Q14): where more meet an agenda about their challenges, do fewer build the case alone?",
     "Vision → Case", "—", "—", "—", "—", "—", "translation", "—", "—", "A binary Q14 field (options 4–5) paired with Q18__self_built in the engine would let it run; it would give PT15 its first corrected cell; would describe groups only", "", ""],
    ["P20261229-02", "proposal_only", "IS05", "McNemar test of the primary-contact role, paired by respondent (carried from P20261228-01)",
     "McNemar, Q. (1947). Psychometrika 12, 153–157 (register IS05)", "—", "not expressible (engine gap, carried from P20261208-01): the contact-role extraction (05_open_ended/index/contact_roles.csv, Phase 5 M12) is not a field of 06_visualization/inventory/data_register.csv",
     "proposal_only", "L20261229-06 finds that a person writes through one lens across their three answers; whether the best contact is an account manager and the worst a salesperson is extracted but not registered.",
     "Relationship (written)", "—", "—", "—", "—", "—", "mirror", "—", "—", "Adding the contact-role field to the data register would let the engine pass it", "", ""],
    ["P20261229-03", "proposal_only", "LM07", "Size-biased picture with country, revenue and industry as partitions",
     SIZE, "—", "not expressible under R05: country (Canada 7), revenue (three bands below 25) and industry (media 14) each have a group below n = 25, which would enter the weighted totals",
     "proposal_only", "L20261229-03 finds the calendar's picture moves most along region. Whether it moves further along country (the line along which groups differ most, PT07) needs a partition with a group below the minimum size.",
     "Baseline → Case", "—", "—", "—", "—", "—", "identity; inversion", "—", "—", "A ruling from Scott on whether a weighting may include a group below 25 in a total (never compared) would decide it", "", ""],
]

REUSE = {"LM04": ("L20261229-10", "used again unchanged by"), "LM07": ("L20261229-03", "used again, carried from appointments to answers at every gate, by"),
         "LM30": ("L20261229-07", "used again unchanged, on the split of doors fixed in advance on 2026-12-28, by"),
         "LM34": ("L20261229-05", "used again unchanged, on the business case (Q17), by")}
NEW = [
    {"method_id": "LM37", "discipline": "Categorical data analysis (person-oriented); qualitative data analysis",
     "method": "First-order configural frequency analysis (CFA) of one person's answers across frames",
     "question": "Which patterns of presence and absence of a code across one person's answers (here: said in the abstract, credited in the best, found in the worst) occur more often (types) or less often (antitypes) than independence of the answers gives?",
     "arity": "text × frames (within person)", "formats": "written (coded, binary presence per answer)", "min_level": "binary", "needs_partition": "no",
     "operation": "describe; mirror", "needs_respondent_level": "yes (written answers only; respid)",
     "output": "Observed and expected frequency of each of the 2^k configurations per code, ratio, exact binomial p (type / antitype), BH across cells",
     "caveat": "First-order CFA tests against total independence: a type says the answers go together, not why; rare codes give expected counts below 1; codes are INFERRED; written answers only — never joined to survey shares (R08)",
     "citation": CFA.split("; Parasuraman")[0],
     "prerequisites_testable": "(1) a written-code combination in valid.csv (MK02 / MK03 / NS03 family); (2) each person compared only with themself; frames and codes fixed before results; (3) every configuration of the k frames reported, not only the extremes; (4) multiple cells corrected together (BH); (5) no role level or stakeholder type on any respondent",
     "origin": "new (analysis lab)", "proposed_on": "2026-12-29", "first_used_by": "L20261229-06", "status": "candidate — not in method_register.csv; for Scott"},
    {"method_id": "LM38", "discipline": "Inferential statistics (inference for ranks)",
     "method": "Joint confidence sets for the ranks of items answered by the same people, with the worst-case standard error and Holm",
     "question": "Which places in a question's ranked list do the answers settle when every statement about the order must hold at once — and which places are a tie the list hides?",
     "arity": "set (items of one question) × cohort", "formats": "several; grid (one binary share per item)", "min_level": "binary", "needs_partition": "no",
     "operation": "describe; invert",
     "needs_respondent_level": "no (worst-case bound for same-people pairs instead)",
     "output": "Per item: rank by share and rank set [1 + items surely above, K − items surely below]; per question: top-three places settled, first and last settled, pairs ordered",
     "caveat": "Conservative: the worst-case standard error ignores the within-person correlation the group tables do not give (R04), so fewer ranks are settled than respondent-level data could settle; one question at a time (R01)",
     "citation": RANKS,
     "prerequisites_testable": "(1) a DS06 combination in valid.csv; (2) items share stem, scale and base (R11); (3) one question at a time, never a rank across questions (R01); (4) the pairwise test uses the worst-case SE for same-people shares and a familywise correction (Holm) within question × group; (5) groups read on their own, never compared",
     "origin": "new (analysis lab)", "proposed_on": "2026-12-29", "first_used_by": "L20261229-02", "status": "candidate — not in method_register.csv; for Scott"},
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
