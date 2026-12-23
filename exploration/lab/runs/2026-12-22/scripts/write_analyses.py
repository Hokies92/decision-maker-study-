#!/usr/bin/env python3
"""write_analyses.py — the authored catalogue of the 2026-12-22 run: one row per analysis (and per proposal_only item), with Scott's
five-part frame (scope, items compared, vantage point, scale, stakes for the customer), the operation and the line of demarcation.
Text here is authored, not computed: it holds no result numbers (those live in each output's data file and are read by
build_report.py). Question wording quoted VERBATIM from 01_instrument_reconstruction/question_map.csv (abridged where marked).
No new method candidate today; notes the unchanged re-use of LM04, LM08, LM11, LM19 and LM20 in exploration/lab/method_candidates.csv.
Structure carried from the 2026-12-21 run (commit bc95812).
Usage: python3 -I exploration/lab/runs/2026-12-22/scripts/write_analyses.py
"""
import csv
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
ROOT = Path(__file__).resolve().parents[5]
DATE = "2026-12-22"
S = f"exploration/lab/runs/{DATE}/scripts/"
O = f"exploration/lab/runs/{DATE}/outputs/"
F = ["output_id", "lane", "method_id", "method", "citation", "combo_id", "rule_check", "status", "question", "gate", "scope", "items_compared",
     "vantage_point", "scale", "stakes_for_customer", "operation", "line_of_demarcation", "vendor_view_INFERRED", "limits", "script", "outputs"]
G39 = "39 groups (n >= 25) of 11 non-overlapping dimensions"
Q14 = ("Q14 'Thinking of a typical meeting with a vendor sales team (or person), how would you characterize their agenda in your interactions?…' (VERBATIM, abridged): "
       "1 'They only want to tell me about their products and services and present what they do.'; 2 'They listen for a key word or two so they can launch into a prepared pitch…'; "
       "3 'They are legitimately interested in trying to help us understand how their products or services would work...'; 4 'They try to understand our challenges and offer "
       "suggestions…'; 5 'They are genuinely interested in partnering with us to make sure our initiative is successful.' — classes: presented to (1–2, L12), shown the product (3), helped (4–5, L14)")
Q11 = ("Q11 'What would you consider a valuable meeting with a vendor sales person?' (VERBATIM): Q11_1 'The meeting helps me think about how to solve a business problem.'; Q11_2 "
       "'The meeting paints a clear picture for a future vision I'd like to achieve.'; Q11_3 'The sales person clearly shows they understand my business issues and can clearly "
       "articulate to me how to solve them.'; Q11_4 'The sales person shares insights with me that I did not consider before.'; Q11_5 'It's clear that the sales person understands my "
       "role and my problems.'; Q11_6 'The presentation or demo was compelling.'")
Q5Q7 = ("Q5 'In your best estimate, what percentage of the requests to meet with you are screened out by a staff member or administrative staff member?'; Q6 'In a typical week, "
        "how many vendor sales person appointments do you accept?'; Q7 'For what reasons do you to take an appointment?' (VERBATIM, source spelling): Q7_1 'I was already actively "
        "looking for the product that the vendor provides.'; Q7_2 'The vendor addressed a business problem that I currently have.'; Q7_3 'The vendor addressed an IT problem that I "
        "currently have.'; Q7_7 'I had a compelling conversation with the sales person who scheduled the meeting.'")
Q4 = ("Q4 'How often do you initiate a meeting after the following types of referrals?' (VERBATIM): Q4_1 'Referral from a colleague in the company'; Q4_2 'Referral from a colleague "
      "outside of the company'; Q4_3 'Referral from a subordinate'; Q4_4 'Referral from a superior' × Never / Rarely / Occasionally / Frequently")
DK = ("'Don't know/Not applicable' on S5 (decision stages; a screen-out), Q15 (reasons a purchase stalled), Q17 'Which of the following best describes the process of developing a "
      "business case…', Q18 'Considering the materials that vendors typically provide you with… convincing reasons to invest?', Q20 'Do you have a purchase limit? If so, what is it?' "
      "(VERBATIM, abridged); 'Other (Please specify)' on Q1, Q7, Q11, Q15, Q18")
SURPRISE_FIELDS = ("the 92 fields of L20261215-09 (S5_1–5, Q1_1–10, Q3_1–6, Q4_1–4, Q7_1–7, Q8_1–7, Q9, Q10, Q11_1–6, Q12_1–9, Q13_1–9, Q15_1–6, Q16, Q19_1–3, 5, 6), "
                   "one counted share each, wording VERBATIM in the data file")
CORRELL = ("Correll, M., & Heer, J. (2017). Surprise! Bayesian weighting for de-biasing thematic maps. IEEE TVCG 23(1), 651–660; Itti, L., & Baldi, P. (2009). Vision Research "
           "49(10), 1295–1306; Spiegelhalter, D. J. (2005). Statistics in Medicine 24(8), 1185–1202")
TASTLE = ("Tastle, W. J., & Wierman, M. J. (2007). Consensus and dissention: A measure of ordinal dispersion. International Journal of Approximate Reasoning 45(3), 531–545; "
          "Efron, B., & Tibshirani, R. J. (1993). An Introduction to the Bootstrap. Chapman & Hall; Benjamini, Y., & Hochberg, Y. (1995). JRSS B 57(1), 289–300")
HUBERT = ("Hubert, L., & Arabie, P. (1985). Comparing partitions. Journal of Classification 2(1), 193–218; Ward, J. H. (1963). JASA 58(301), 236–244; Everitt, B. S., Landau, S., "
          "Leese, M., & Stahl, D. (2011). Cluster Analysis (5th ed.). Wiley (CM02, register); Good, P. (2005). Permutation, Parametric and Bootstrap Tests of Hypotheses (3rd ed.). Springer")
WILLE = ("Wille, R. (1982). Restructuring lattice theory: an approach based on hierarchies of concepts. In I. Rival (Ed.), Ordered Sets (pp. 445–470). Reidel; Ganter, B., & Wille, R. "
         "(1999). Formal Concept Analysis: Mathematical Foundations. Springer")
MILES = "Miles, M. B., Huberman, A. M., & Saldaña, J. (2014). Qualitative Data Analysis: A Methods Sourcebook (3rd ed.). SAGE, ch. 7–8"


def outs(oid, *names):
    return "; ".join(O + f"{oid}_{n}" for n in names)


ROWS = [
    ["L20261222-01", "analytical", "LM11", "Ordinal consensus (Tastle–Wierman) along contact frequency: is the weekly group less of one mind than those who meet salespeople quarterly to monthly, on every ordinal question?",
     TASTLE, "IS04:<item> for each of the 47 items (listed in the data file)",
     "method candidate LM11, used again with its prerequisites unchanged (E7): ordinal items of the data register, base 319, one or grid; non-substantive options dropped; consensus compared within one item only (R01); D-CONTACTFREQ non-overlapping, all n >= 25 (R05, R06); each item's group comparison is an engine-valid IS04 combination; statistic and null fixed before results; BH across 47 items",
     "run", "PT81 rests on one descriptive step (Q16) and one map axis (Q12): those who meet salespeople weekly answer from the ends of the scale. Rotated onto every ordinal question from Baseline to Case: is the weekly group less of one mind than those who meet salespeople quarterly to monthly — item by item?",
     "Baseline → Case", "Contact frequency: quarterly to monthly (148), monthly to weekly (115), weekly or more (56); 47 ordinal items", "Every ordinal item asked of all 319 (Q2, Q3, Q4, Q8, Q9, Q10, Q12, Q13, Q14, Q16, Q17, Q18, Q19; wording VERBATIM in the data file)",
     "Decision-makers ordered by how often they meet salespeople", "Tastle–Wierman consensus per group (0–1); weekly minus quarterly-to-monthly against a pooled-redraw null (2,000 draws); share at the two end categories",
     "Whether more exposure to salespeople sharpens the customer's view of them — or blurs it",
     "rotation", "how often decision-makers meet salespeople (exposure), across every gate Baseline → Case",
     "More touches build a shared, warmer view of us (lexicon L05: cadence; touches)",
     "Consensus is a property of a group's distribution, not of people; weekly n 56; the null treats the two groups as independent samples of the 319 (they do not overlap); p per item descriptive before BH; groups, not people (R07)",
     S + "L01_lm11_consensus_along_contact.py", outs("L20261222-01", "consensus.csv", "consensus.svg", "summary.csv")],
    ["L20261222-02", "analytical", "EC02", "Search costs (interpretive lens): at the Access gate, who does the searching — the vendor prospecting, or the decision-maker who was already looking and screens the rest out?",
     "Stigler, G. J. (1961). The economics of information. Journal of Political Economy 69(3), 213–225 (register); Wilson, E. B. (1927). JASA 22(158), 209–212; worst-case bound standard of Scott's review of 2026-12-03",
     "EC02:Q5; EC02:Q6_bucketed; EC02:Q7_1; EC02:Q7_2; EC02:Q7_3; EC02:Q7_7",
     "valid_with_condition (valid.csv, R12): the lens states no quantity of its own; Q5, Q6 and Q7 in three panels, never added or divided (R01); Q7_1 against Q7_7 within one question only beyond the worst-case bound; groups read against themselves (R06 not engaged); n < 25 shown only (R05)",
     "run", "PT79 says the information gap runs both ways. The decision-maker's other held-back resource is access. Who bears the cost of search at the door: the vendor prospecting, or the decision-maker who was already looking — and screens the rest out?",
     "Access", f"All 319; {G39}; IT vice president (12) and business C-level (18) shown only", Q5Q7,
     "The decision-maker at the door: who screens requests, how many meetings they take, why they take one", "Shares with Wilson 95% intervals; Q5 median band; Q7_1 vs Q7_7 against 1.96 × worst-case SE",
     "Whether the meeting the vendor credits to prospecting was the customer's own search",
     "inversion", "the vendor's search (prospecting, the salesperson's call) ↔ the decision-maker's search (already looking; screening) at Access",
     "Our prospecting earns the meeting: a compelling call gets us in, and we get past the gatekeeper (lexicon L05: prospecting; outbound; L06: getting past the gatekeeper; L09: meeting set)",
     "Q7 is several answers: shares do not sum to one and are not exclusive; Q5 is the decision-maker's estimate; the lens interprets, it does not measure (R12); groups, not people (R07)",
     S + "L02_ec02_who_searches.py", outs("L20261222-02", "sides.csv", "search.svg", "summary.csv")],
    ["L20261222-03", "analytical", "IS04", "Chi-square test of homogeneity: as the decision-maker's company gets bigger, does the agenda of the typical sales meeting (Q14, Vision) change?",
     "Agresti, A. (2013). Categorical Data Analysis (3rd ed.). Wiley, ch. 3 (register); Benjamini, Y., & Hochberg, Y. (1995). JRSS B 57(1), 289–300; Cohen, J. (1988). Statistical Power Analysis for the Behavioral Sciences (2nd ed.). Erlbaum",
     "IS04:Q14",
     "valid_with_condition (valid.csv): groups of one non-overlapping dimension per test (R06); every expected count >= 5 or the test is not reported (R15); classes of one question merged as fixed on 2026-12-21 (lexicon L12, L14), nothing across questions (R01); revenue bands below 25 shown only (R05); BH across tests run",
     "run", "PT78: the bigger the company, the more the salesperson arrives knowing their own company and products, and no more often the decision-maker's business. Translated to the agenda in the room: along company size and revenue, is the larger customer presented to more often — or helped more often?",
     "Vision", "Company size: three bands (96 / 94 / 129); revenue: the four bands with n >= 25 tested, four below shown only", Q14,
     "Decision-makers ordered by the size of their company", "Class shares with Wilson 95%; chi-square on the three classes (and the five options where R15 allows); Cramér's V; detectable w at 80% power",
     "Whether the largest customers get a different meeting from the rest",
     "translation; rotation", "Agree → Vision along company size and revenue: from what the salesperson arrives knowing (PT78) to the agenda the customer meets",
     "Enterprise accounts get our most consultative selling (lexicon L14: consultative selling; L11: account research)",
     "Counts reconstructed from rounded shares; one answer about 'the majority' of calls; a null reads as 'no difference of at least w', not 'no difference'; groups, not people (R07)",
     S + "L03_is04_agenda_by_company_size.py", outs("L20261222-03", "classes.csv", "tests.csv", "agenda_by_size.svg", "summary.csv")],
    ["L20261222-04", "analytical", "DS06", "Rank items within one question: what makes a meeting valuable (Q11, Agree), ranked inside each company-size and revenue band — the mirror of the agenda received",
     "Agresti, A. (2013). Categorical Data Analysis (3rd ed.). Wiley (register); worst-case bound standard of Scott's review of 2026-12-03",
     "DS06:Q11_1+Q11_2+Q11_3+Q11_4+Q11_5+Q11_6+Q11_7",
     "valid (valid.csv): same stem, same several-answer format, same base; adjacent items apart only beyond the worst-case bound; groups read against themselves (R06 not engaged); revenue bands below 25 shown only (R05); valued (Q11) beside received (Q14, L20261222-03) as a mirror, never subtracted (R01)",
     "run", "L20261222-03 reads the agenda decision-makers receive along company size and revenue. Mirrored across the valued / received line on the same line: does the larger customer value something else in a meeting — or does every band put the salesperson who understands the business issues first and the compelling presentation or demo last?",
     "Agree", f"Company size (three bands), revenue (four bands with n >= 25); first and last counted over all {G39}", Q11,
     "Decision-makers ordered by the size of their company, saying what makes a meeting valuable", "Ranks by share selecting; adjacent gaps against 1.96 × worst-case SE; first and last per group",
     "Whether the thing the vendor brings to the meeting (the presentation, the demo) is the thing the customer counts as value",
     "mirror; rotation", "valued (Q11, Agree) ↔ received (Q14, Vision) along company size and revenue",
     "The demo is the heart of a good meeting (lexicon L12: pitch; demo; presentation)",
     "Several answers: shares are not exclusive; ranks only within one group; 'apart' is conservative; groups, not people (R07)",
     S + "L04_ds06_valuable_meeting_by_size.py", outs("L20261222-04", "ranks.csv", "ranks.svg", "summary.csv")],
    ["L20261222-05", "analytical", "LM20", "Bayesian surprise map (Correll & Heer), read along level: past the door, which questions carry the departures of vice presidents and managers from all 319?",
     CORRELL, "DS02 / DS03 combinations of the 92 fields (checked in valid.csv; listed in the data file)",
     "method candidate LM20, unchanged from L20261215-09 (E7): fields and counted shares fixed then; prior 0.5/0.5; top-5% threshold over all 39 groups as then; each cell one group vs all 319 on one field; counts by question are tallies of separate cells, never sums across questions (R01); level groups n >= 25 read, below shown only (R05)",
     "run", "PT80: who the decision-maker is matters past the door. Which questions carry the departures of vice presidents and managers — which part of the room differs for them, and which way?",
     "Target → Case", "Level (combined): manager 74, director 151, vice president 42, C-level 52; IT and business level groups with n >= 25; IT vice president (12) and business C-level (18) shown only",
     SURPRISE_FIELDS, "Each level of decision-maker against all 319, field by field", "Surprise in bits (signed); top-5% threshold from all 39 groups; tallies by question and gate",
     "Where the vendor's level-based playbook meets a real difference — and where it meets only noise",
     "rotation; translation", "level (person key) along the gates Target → Case",
     "Sell high: tailor the message by title (lexicon L01: persona; L22: economic buyer)",
     "Surprise is a weighting, not a test; the top-5% line is relative to all groups' cells; level groups overlap across the combined and split dimensions (R07)",
     S + "L05_lm20_surprise_by_level.py", outs("L20261222-05", "cells.csv", "by_question.csv", "surprise_level.svg", "summary.csv")],
    ["L20261222-06", "analytical", "SM02", "Non-substantive answer share: from Target to Case, how often do decision-makers say they do not know — their stages, why a purchase stalled, how a case gets built, what material does for it, their own limit?",
     "Groves, R. M., Fowler, F. J., Couper, M. P., Lepkowski, J. M., Singer, E., & Tourangeau, R. (2009). Survey Methodology (2nd ed.). Wiley (register); Wilson, E. B. (1927). JASA 22(158), 209–212",
     "SM02:S5_6; SM02:Q15_8; SM02:Q17; SM02:Q18; SM02:Q20_PurchaseLimit; SM02:Q1_11; SM02:Q7_8; SM02:Q11_7; SM02:Q15_7",
     "valid (valid.csv): non-substantive options read from response_scales.csv; each question its own share on base 319, never added across questions (R01); no test — expected counts far below 5 (R15); groups read against themselves (R06 not engaged)",
     "run", "The vendor's frame treats the customer as uncertain — it educates and qualifies because the customer does not yet know what they need, how they buy or what they can spend. The survey offered 'Don't know' on five questions. Along the gates, how many take it, in every kind of decision-maker?",
     "Target → Case", f"All 319; {G39}", DK,
     "The decision-maker as the one who knows (or does not know) their own process", "Shares with Wilson 95%; counts reconstructed; groups with none",
     "Whether the customer's uncertainty the vendor plans around is there at all",
     "inversion; translation", "the vendor's 'the customer does not know' ↔ the decision-maker's own answer, along Target → Case",
     "Customers don't know how to buy; we must educate and qualify them (lexicon L28: educating the customer; L20: business case; L22: signing authority)",
     "S5 'Don't know' terminated the interview (skip_logic.md R03): zero by design; 'don't know' may also hide 'won't say' (Q20 has its own 'not willing to share'); small counts; groups, not people (R07)",
     S + "L06_sm02_what_decision_makers_do_not_know.py", outs("L20261222-06", "shares.csv", "dont_know.svg", "summary.csv")],
    ["L20261222-07", "holistic", "LM19", "Adjusted Rand index between partitions, read along the gates: do questions of the same gate sort the 39 kinds of decision-maker into the same types — and does agreement fade as gates move apart?",
     HUBERT, "CM02:<items of Q1> … CM02:<items of Q19> (19 combinations; listed in the data file)",
     "method candidate LM19 on CM02 partitions (each CM02 combination in valid.csv); clustering method and k fixed before results (Ward, k = 3; k = 4 robustness); only partitions compared, no values across questions (R01); null permutes the questions' gate labels",
     "run", "The vendor's map assumes a segment stays a segment through the journey. Translated along the gates: do the questions of one gate sort the 39 kinds of decision-maker the same way, and does that agreement fade the further apart two gates are?",
     "Baseline → Case", f"19 questions (Q1–Q19) × the {G39}; 171 pairs", "Partitions of the 39 groups from every question Q1–Q19 (item sets of the engine's CM02 combinations)",
     "The kinds of decision-maker as each question sorts them", "ARI per pair; mean ARI same gate vs different gates and by gate distance; gate-label permutation null (9,999)",
     "Whether a segment the vendor targets at one gate is still one segment at the next",
     "translation", "along the gates Baseline → Case: same gate ↔ different gates (cluster topology)",
     "Our segments hold from first contact to the business case (lexicon L01: ideal customer profile; target account)",
     "k fixed, not chosen per question; Ward on rounded shares; groups share people across dimensions so types may echo membership (R07); ARI near zero reads as 'no shared sorting', not 'no structure'",
     S + "L07_lm19_partitions_along_gates.py", outs("L20261222-07", "pairs.csv", "gates.csv", "gates.svg", "summary.csv")],
    ["L20261222-08", "holistic", "LM08", "Formal concept analysis of the vendor's own vocabulary: from which vantage points has the lab held each vendor belief (lexicon L01–L28) up to the data — and which never?",
     WILLE, "(method candidate LM08; cross-run, reads the lab's catalogues 2026-12-03 to today and the 2026-12-21 meta-matrix)",
     "method candidate LM08 (E7), prerequisites as listed: objects and attributes from committed lab files and the lexicon register only; coding rules in the script; withdrawn patterns excluded; no decision-maker data read",
     "run", "Inverted, the lab's record becomes the object: for each vendor belief in the asymmetry lexicon, at which gates and with which operations has it been examined, has an output that examined it supported an emerging pattern — and which beliefs has no analysis touched?",
     "Target → Case (the lab's coverage)", "28 lexicon entries × 14 attributes (6 gates, written, 5 operations, home gate reached, emerging support); every analysis run 2026-12-03 to today",
     "The vendor's terms in the asymmetry lexicon (VERBATIM there, INFERRED as vendor terms) against the lab's catalogue fields",
     "The lab examining its own examination of the vendor's vocabulary", "Formal context; all formal concepts; beliefs never examined; attribute pairs never held together",
     "Whether the vendor beliefs that matter most to customers have been looked at from more than the vendor's side",
     "inversion; rotation", "the vendor's vocabulary ↔ the lab's vantages (cross-run)",
     "Our vocabulary is how the customer thinks about the purchase (lexicon: all entries)",
     "Links only when a vendor view names a lexicon id: beliefs named in words alone (e.g. 'champion' in early runs) are not linked, so L17 can read as never examined; describes the lab, not decision-makers (R12)",
     S + "L08_lm08_vendor_beliefs_lattice.py", outs("L20261222-08", "context.csv", "concepts.csv", "lattice.svg", "summary.csv")],
    ["L20261222-09", "holistic", "CM01", "Correspondence analysis of Q4 (Access): one map of 39 kinds of decision-maker and whose referral moves them to initiate a meeting",
     "Greenacre, M. (2007). Correspondence Analysis in Practice (2nd ed.). Chapman & Hall (register); Greenacre, M. (2017). Correspondence Analysis in Practice (3rd ed.). CRC Press, ch. 18",
     "CM01:Q4_1+Q4_2+Q4_3+Q4_4",
     "valid_with_condition (valid.csv; first use in the lab): one question, one scale, one base (R01, R11 not engaged); groups, not people (R07); subsample null (the lab's default since 2026-12-15), descriptive because sources are treated as independent within a group (R04); axis orientation fixed before results",
     "run", "The vendor's frame is one door-opener: the warm introduction. Asked, decision-makers rank the sources — a superior first, a colleague outside last. As one map: do the kinds of decision-maker separate by WHOSE referral moves them, or only by how much any referral does — and which segment keys carry it?",
     "Access", G39, Q4,
     "Every kind of decision-maker at the door, by the source of the referral", "Correspondence map (symmetric); inertia against 999 subsamples of the 319; contributions by answer and by dimension",
     "Whether the warm introduction works the same way for every kind of customer",
     "rotation", "every segment key of the vendor's map, at the Access gate (correspondence topology of referrals)",
     "A warm introduction opens any door (lexicon L07: warm intro; referral)",
     "Counts from rounded shares; the four sources answered by the same people; p descriptive; groups, not people (R07)",
     S + "L09_cm01_referral_map.py", outs("L20261222-09", "coords.csv", "inertia.csv", "map.svg", "summary.csv")],
    ["L20261222-10", "holistic", "LM04", "Conceptually ordered meta-matrix across outputs (cross-case display), updated with today's cells",
     MILES, "(method candidate LM04, unchanged since 2026-12-04; cross-run)",
     "method candidate LM04 (E7): status rule fixed 2026-12-04 and unchanged; earlier cells read unchanged from the 2026-12-21 meta-matrix (checksum in inputs/inputs_manifest.csv); roles of today's cells authored before status is computed",
     "run", "After today's cells, which readings recur from another vantage point on other questions, which met a contrast, and which are new?",
     "all (cross-run)", "Every pattern and every evidence cell 2026-12-03 to today", "Patterns × outputs (roles: supports, robustness, mirror, colour, contrasts)",
     "The lab's readings across twenty runs", "Status per pattern by the fixed rule; tested flag reported beside status",
     "Which readings about the customer survive a change of vantage",
     "translation; rotation; inversion; mirror", "every operation and line used so far (cross-run)",
     "(not applicable — the lab's own synthesis)",
     "Roles are authored (INFERRED); recurrence counts vantages, not people; a pattern stays INFERRED until Scott accepts it",
     S + "L10_lm04_pattern_update.py", outs("L20261222-10", "meta_matrix.csv", "meta_matrix.svg", "summary.csv")],
    # ---------------------------------------------------------------- proposal_only
    ["P20261222-01", "proposal_only", "(new) coorientation", "Coorientation: agreement, congruency and accuracy between the vendor's view of the customer and the customer's own view, item by item",
     "McLeod, J. M., & Chaffee, S. H. (1973). Interpersonal approaches to communication research. American Behavioral Scientist 16(4), 469–499; Scheff, T. J. (1967). Toward a sociological model of consensus. American Sociological Review 32(1), 32–46",
     "—", "not expressible: coorientation needs both parties measured on the same items (what the vendor believes the customer values, receives and does, beside what the customer reports); this study holds the customer's side only, and the vendor's side exists only as INFERRED vocabulary (asymmetry lexicon). Running it on the lexicon would measure the lab's assumptions, not vendors",
     "proposal_only", "The lab's frame — inverted perspectives — is exactly what coorientation measures: does each side know what the other thinks (accuracy), and does each think the other agrees (congruency)? Listed so the missing half stays visible.",
     "all", "—", "—", "—", "—", "The gap between what vendors believe customers experience and what customers report", "inversion", "vendor ↔ decision-maker (both measured)", "—",
     "Needs a matched vendor-side survey (salespeople and their leaders answering Q7–Q20 as they believe their customers would); not in the source", "", ""],
    ["P20261222-02", "proposal_only", "CY01", "Requisite variety: the share of answer variety that the kinds of decision-maker account for, on what customers receive (Q8, Q12, Q14) and what they value (Q13)",
     "Ashby, W. R. (1956). An Introduction to Cybernetics. Chapman & Hall (register)",
     "CY01:Q8_1 … CY01:Q17 (valid.csv)", "not run (duplicate): L20261212-09 computed the between-group share of answer entropy on the same CY01 fields with two nulls; a second reading today would re-read the same answers. Kept so the Ashby lens is not lost",
     "proposal_only", "Does the salesperson's repertoire match the variety of customer situations — read on received against valued items?",
     "Agree; Vision", "—", "—", "—", "—", "—", "rotation", "—", "—", "Duplicate of L20261212-09; kept for the record", "", ""],
    ["P20261222-03", "proposal_only", "MK01", "Importance–performance analysis: what decision-makers call a valuable meeting (Q11) against the agenda they meet (Q14), by company size",
     "Martilla, J. A., & James, J. C. (1977). Importance-performance analysis. Journal of Marketing 41(1), 77–79 (register)",
     "—", "not expressible / rejected: MK01 has no combination in valid.csv — importance and performance come from different questions and answer formats (R01, R11); today L20261222-03 and -04 show them as a mirror on the same line instead",
     "proposal_only", "The vendor's favourite lens — value expected minus value delivered — cannot be computed from group tables of different questions. Listed so the gap stays visible.",
     "Agree; Vision", "—", "—", "—", "—", "—", "mirror", "—", "—", "Blocked by rule (R01); respondent-level data would give each person's own importance and performance", "", ""],
]

REUSE = {"LM04": ("L20261222-10", "used again unchanged by"), "LM08": ("L20261222-08", "used again unchanged by"), "LM11": ("L20261222-01", "used again unchanged by"),
         "LM19": ("L20261222-07", "used again unchanged by"), "LM20": ("L20261222-05", "used again unchanged by")}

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
    with open(mc, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
