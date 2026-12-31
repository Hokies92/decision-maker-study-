#!/usr/bin/env python3
"""write_analyses.py — the authored catalogue of the 2026-12-30 run: one row per analysis (and per proposal_only item), with Scott's
five-part frame (scope, items compared, vantage point, scale, stakes for the customer), the operation and the line of demarcation.
Text here is authored, not computed: it holds no result numbers (those live in each output's data file and are read by
build_report.py). Question wording quoted VERBATIM from 01_instrument_reconstruction/question_map.csv (abridged where marked).
Two new method candidates today (LM39 van der Eijk's agreement A; LM40 association rules with lift between two frames of one person), appended to
exploration/lab/method_candidates.csv; notes the unchanged re-use of LM04, LM34 and LM37.
Three analyses carry readings named in advance on 2026-12-29 (L20261230-01 PT107 at Baseline; L20261230-02 PT111 rotated to behaviours;
L20261230-03 the business-case lead translated to Q18) and one is the expressible form of the PT112 lead (L20261230-06), following the
replication quota proposed on 2026-12-27 (PT105) — applied as the lab's own practice; the rule waits for Scott.
Structure carried from the 2026-12-29 run (commit a711d62).
Usage: python3 -I exploration/lab/runs/2026-12-30/scripts/write_analyses.py
"""
import csv
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
ROOT = Path(__file__).resolve().parents[5]
DATE = "2026-12-30"
S = f"exploration/lab/runs/{DATE}/scripts/"
O = f"exploration/lab/runs/{DATE}/outputs/"
F = ["output_id", "lane", "method_id", "method", "citation", "combo_id", "rule_check", "status", "question", "gate", "scope", "items_compared",
     "vantage_point", "scale", "stakes_for_customer", "operation", "line_of_demarcation", "vendor_view_INFERRED", "limits", "script", "outputs"]
BASE = ("Q1 'What qualities make a vendor a strategic, value-added provider?' Q1_1 'Sales goals are aligned with our success factors' … Q1_10 (several answers; "
        "'Other' left out); Q2 'Does your firm generally spend more money with strategic providers than with other vendors?' — 'Yes, significantly more' / any "
        "'Yes … more' (VERBATIM, abridged)")
WRITTEN = ("Q21 (what most differentiates a vendor, asked in the abstract), Q22 / Q24 (the most effective sales team; the best relationship with a primary contact) and Q23 / "
           "Q25 (the least effective; the worst) — behaviour codes (Phase 5 layer, INFERRED)")
MAT = ("Q18 'Considering the materials that vendors typically provide you with, which of the following best describe how well those materials helps you develop convincing "
       "reasons to invest…' — five options from 'It would be a simple task for me to develop convincing business justification for the purchase.' to 'Limited materials were "
       "provided. We had to do all of the business justification ourselves.' (VERBATIM, abridged)")
ORD = ("48 ordered one-answer and grid items: Q2; Q3_1 … Q3_6; Q4_1 … Q4_4; Q5; Q8_1 … Q8_7; Q9; Q10; Q12_1 … Q12_9; Q13_1 … Q13_9; Q14; Q16; Q17; Q18; Q19_1, 2, 3, 5, 6 "
       "(VERBATIM wording in question_map.csv)")
DOORS = ("Q4 'How often do you initiate a meeting after the following types of referrals?' Q4_1 'Referral from a colleague in the company' … Q4_4 'Referral from a superior' "
         "('Frequently'); Q3 'How likely are you to respond to each method of being contacted by a vendor sales person?' Q3_1 'Phone' … Q3_6 'Letter/mail' ('Frequently') (VERBATIM, abridged)")
PLAN = ("Q19 'How important are the following attributes for shaping a vision into a clear program plan?' Q19_1 'A conceptual model or framework…', Q19_2 'A process map…', "
        "Q19_3 'A set of recommendations for the required skills…', Q19_5 'A technical schematic…', Q19_6 'A clear way to make sure the initiative continuously adds value, with "
        "reporting and measurement programs factored in' (VERBATIM, abridged)")
LOSS = ("Q15 'Think of a situation where you were initially interested in what a vendor was talking to you about, but you changed your mind and did not make a purchase. "
        "What were some of the reasons why you pulled back…' Q15_1 'I pursued the opportunity with a different vendor.' … Q15_6 'I didn't have a clear path in my mind on who "
        "I'd delegate this assignment to for successful execution.' (VERBATIM, abridged)")
GRIDS = ("Q3_1 … Q3_6; Q4_1 … Q4_4; Q8_1 … Q8_7; Q12_1 … Q12_9; Q13_1 … Q13_9; Q19_1, 2, 3, 5, 6 — each at its top box ('Frequently'; 'Strongly agree'; 'Important, and a "
         "differentiator'; 'Very important') and top two (VERBATIM labels)")
GELMAN = "Gelman, A., Carlin, J. B., Stern, H. S., Dunson, D. B., Vehtari, A., & Rubin, D. B. (2013). Bayesian Data Analysis (3rd ed.). CRC"
DL = ("DerSimonian, R., & Laird, N. (1986). Meta-analysis in clinical trials. Controlled Clinical Trials 7(3), 177–188; " + GELMAN + ", ch. 5 (register BY03)")
CFA = ("Lienert, G. A. (1969). Die Konfigurationsfrequenzanalyse als Klassifikationsmittel in der klinischen Psychologie. In M. Irle (Ed.), Bericht über den 26. Kongress der "
       "Deutschen Gesellschaft für Psychologie (pp. 244–253). Hogrefe; von Eye, A. (1990). Introduction to Configural Frequency Analysis. Cambridge University Press; von Eye, "
       "A. (2002). Configural Frequency Analysis: Methods, Models, and Applications. Erlbaum")
AITCH = ("Aitchison, J. (1986). The Statistical Analysis of Compositional Data. Chapman & Hall; Egozcue, J. J., Pawlowsky-Glahn, V., Mateu-Figueras, G., & Barceló-Vidal, C. "
         "(2003). Mathematical Geology 35(3), 279–300; Martín-Fernández, J. A., Barceló-Vidal, C., & Pawlowsky-Glahn, V. (2003). Mathematical Geology 35(3), 253–278")
VDE = ("van der Eijk, C. (2001). Measuring agreement in ordered rating scales. Quality & Quantity 35(3), 325–341; Efron, B., & Tibshirani, R. J. (1993). An Introduction to "
       "the Bootstrap. Chapman & Hall (intervals)")
ARULES = ("Agrawal, R., Imieliński, T., & Swami, A. (1993). Mining association rules between sets of items in large databases. Proceedings of the 1993 ACM SIGMOD International "
          "Conference on Management of Data, 207–216; Brin, S., Motwani, R., Ullman, J. D., & Tsur, S. (1997). Dynamic itemset counting and implication rules for market basket "
          "data. Proceedings of the 1997 ACM SIGMOD Conference, 255–264; Hahsler, M., Grün, B., & Hornik, K. (2005). arules — a computational environment for mining "
          "association rules and frequent item sets. Journal of Statistical Software 14(15), 1–25; McNemar, Q. (1947). Psychometrika 12, 153–157 (companion test)")
ROB = "Robinson, W. S. (1950). Ecological correlations and the behavior of individuals. American Sociological Review 15(3), 351–357 (register CM04); Spearman, C. (1904). American Journal of Psychology 15(1), 72–101"
DC02 = "Register DC02 (stated importance of attributes); Cochran, W. G. (1954). Biometrics 10(4), 417–451; Armitage, P. (1955). Biometrics 11(3), 375–386"
PCA = "Jolliffe, I. T. (2002). Principal Component Analysis (2nd ed.). Springer (register CM03)"
DS03 = "Register DS03 (top-box and top-two-box share); Kendall, M. G. (1938). A new measure of rank correlation. Biometrika 30(1–2), 81–93; Kendall, M. G. (1945). Biometrika 33(3), 239–251 (tau-b)"
MILES = "Miles, M. B., Huberman, A. M., & Saldaña, J. (2014). Qualitative Data Analysis: A Methods Sourcebook (3rd ed.). SAGE, ch. 7–8"


def outs(oid, *names):
    return "; ".join(O + f"{oid}_{n}" for n in names)


ROWS = [
    ["L20261230-01", "analytical", "BY03", "Partial pooling across groups, translated to Baseline as a replication named in advance: do industries differ in what makes a vendor strategic, and is the public sector below the mean?",
     DL, "BY03:Q1_1+…+Q1_11 and BY03:Q2 (listed in the data file)",
     "valid (valid.csv): one item and cut per reading (R01); industries do not overlap (R06); media (14) shown raw, never pooled or compared (R05); prediction fixed on 2026-12-29 before today's results; heterogeneity BH across 12",
     "run", "PT107 reads that where industries differ, the public sector is served worse (Agree → Case) and, narrowly, harder to reach (Access). Fixed on 2026-12-29 for a third gate: at Baseline — what makes a vendor strategic, and whether the firm spends more with strategic providers — is the public sector below the pooled mean wherever industries spread beyond sampling?",
     "Baseline", "Six industries n >= 25 (finance 60, manufacturing and high tech 97, public sector 26, retail 33, services 60, utilities and telecoms 29); media 14 shown raw", BASE,
     "The vendor's vertical (industry) key, moved from the room and the door to the starting point", "Between-industry tau (DerSimonian–Laird), shrinkage, pooled shares; heterogeneity Q, BH across 12; public sector's side where tau > 0",
     "Whether an industry play starts from a different customer — and whether the public sector already stands apart before the first contact",
     "translation", "industry (the vendor's vertical key), Agree → Case and Access translated to Baseline (replication named in advance)",
     "Each vertical has its own definition of a strategic vendor and its own spending habits (lexicon L01 target account; L03 value proposition)",
     "Public sector n 26, at the minimum; the prediction held by one reading; nothing is beyond BH; whether 'below the mean' at Baseline means 'served worse' is a reading (INFERRED); groups, not people (R07)",
     S + "L01_by03_the_vertical_key_at_baseline.py", outs("L20261230-01", "pooling.csv", "cells.csv", "industries.csv", "baseline.svg", "summary.csv")],
    ["L20261230-02", "holistic", "LM37", "Configural frequency analysis, used again unchanged and rotated to behaviours: said, credited in the best, found in the worst",
     CFA, "QL02:CODE:behaviour",
     "method candidate LM37 (E7) on an engine-valid written-code combination: each person compared only with themself; codes and frames fixed before results; all eight configurations reported; BH across 40; written answers never joined to survey shares (R08)",
     "run", "PT111 (one lens per person) rested on one service-dimension configuration before correction. Rotated to the behaviours salespeople are trained on: does a person who names 'knows my business' name it in all three of their written answers — and is the win/loss interview's coherent case (said and credited, not found in the worst) ever a type?",
     "Relationship (written: abstract, best, worst)", "119 respondents with a codable abstract answer, a codable best and a codable worst; five behaviours named by the most respondents", WRITTEN,
     "The win/loss interview's logic (identity), read as one person's three answers together", "Observed vs expected count per configuration; exact binomial; BH across 40",
     "Whether what a customer says matters is what they credit when it is there and miss when it is gone",
     "rotation; mirror", "behaviour codes (rotated from service dimensions); abstract ↔ best ↔ worst inside one person",
     "Ask customers what matters, then train salespeople on it — the customer will reward it when present and punish its absence (lexicon L26 win/loss analysis)",
     "Codes INFERRED; small expected counts in rare configurations; polarity ignored; written answers only (R08)",
     S + "L02_lm37_cfa_behaviours.py", outs("L20261230-02", "cells.csv", "margins.csv", "cfa.svg", "summary.csv")],
    ["L20261230-03", "analytical", "LM34", "Log-ratio analysis of a several-part answer, used again unchanged on vendor material (Q18), with the sells-to line in front: a reading named in advance",
     AITCH, "DS01:Q18; IS04:Q18",
     "method candidate LM34 (E7) on engine-valid combinations: one item's own options, which add to 100% (R03); one question, scale and base (R01, R11); groups n >= 25 (R05); BH across 39",
     "run", "On 2026-12-29 decision-makers whose companies sell only to businesses found the case harder to build (Q17, before correction). Named then: do they also find vendor material less useful for building it (Q18)? And across every kind of decision-maker, where does the weight of the answer sit — material that carries the case, or a case built alone?",
     "Case", "39 groups n >= 25; the five sells-to groups in front", MAT,
     "The vendor's business-case kit as the decision-maker receives it", "Isometric log-ratio balances (carries; travels); Aitchison distance against a multinomial null; Cochran–Armitage along sells-to",
     "Whether one business-case kit serves every customer, or fails the customers who know the playbook best",
     "translation; rotation", "Vision (Q17) → Case (Q18), along what the decision-maker's own company sells (the vendor's 'B2B' key)",
     "Build one ROI kit and hand it to every customer; business-savvy customers need it least (lexicon L20 business case)",
     "Balances fixed before results; 'Other' and 'Don't know' left out; groups overlap across dimensions; groups, not people (R07)",
     S + "L03_lm34_vendor_material_by_customer_type.py", outs("L20261230-03", "groups.csv", "all319.csv", "sellsto.csv", "material.svg", "summary.csv")],
    ["L20261230-04", "analytical", "LM39", "van der Eijk's agreement A (new): along the gates, is there a typical customer on each answer — or a flat spread, or two camps?",
     VDE, "DS01 combination of each of the 48 items (listed in the data file)",
     "method candidate LM39 (E7, new today) on engine-valid DS01 combinations: one item at a time, never a difference between items (R01); substantive options only; groups n >= 25 (R05); BH across every group × item cell",
     "run", "A vendor reads a rating question by its average and writes one message for the customer the average describes. On which answers does such a customer exist — most decision-makers standing in one place — and on which is the average a place almost no one stands?",
     "Baseline; Access; Agree; Vision; Case", "All 319, then each of the 39 groups n >= 25", ORD,
     "The vendor's average customer (identity), inverted to the shape of the answer", "Agreement A from −1 (two camps) through 0 (uniform) to +1 (one place); bootstrap interval; group null; BH",
     "Whether one message can fit the customer at each gate, or the average hides a spread that no single message reaches",
     "identity; inversion; translation", "the average ↔ the shape of the answer, along the gates Baseline → Case",
     "Know the typical buyer at each stage and message to them (lexicon L02 messaging; L03 value proposition)",
     "A summarises shape, not position; the bootstrap is biased low near small cells; Baseline has one ordered item; groups overlap across dimensions; groups, not people (R07)",
     S + "L04_lm39_is_there_a_typical_customer.py", outs("L20261230-04", "items.csv", "cells.csv", "gates.csv", "agreement.svg", "summary.csv")],
    ["L20261230-05", "holistic", "LM40", "Association rules between two frames of one person (new): credited in the best → found in the worst, with the frame shift tested inside the person",
     ARULES, "QL02:CODE:behaviour; NS03:CODE:behaviour",
     "method candidate LM40 (E7, new today) on engine-valid written-code combinations: each person compared only with themself; codes fixed before results; re-pairing null keeps both frames' margins; BH across 100 rules and across 10 McNemar tests; written answers never joined to survey shares (R08)",
     "run", "When a decision-maker credits a behaviour in their best account, what do they find in their worst? Are a person's best and worst written on the same behaviour (credited where present, missed where absent) or on different ones?",
     "Relationship (written: best ↔ worst)", "119 respondents with a codable best and a codable worst answer; the ten behaviours named most", WRITTEN,
     "The enablement menu (each behaviour trained on its own), mirrored best ↔ worst and read back from the worst", "Support, confidence, lift per rule; re-pairing null; exact McNemar per behaviour",
     "Whether fixing what customers praise prevents what they complain about",
     "mirror; inversion", "best ↔ worst inside one person; credited → missed",
     "Train the behaviours the best salespeople show; the worst are those who lack them (lexicon L26 win/loss analysis; L29 enablement)",
     "Codes INFERRED; few people per rule; polarity ignored; the McNemar companion was added before the rules were read, but after the first run of the script (stated); written answers only (R08)",
     S + "L05_lm40_credited_then_missed.py", outs("L20261230-05", "rules.csv", "codes.csv", "rules.svg", "summary.csv")],
    ["L20261230-06", "analytical", "CM04", "Correlation across groups between the doors others hold (referrals, Q4) and the door the decision-maker holds (answering a salesperson, Q3): PT112 rotated to the door itself",
     ROB, "24 CM04 combinations Q3_j__topbox + Q4_k__topbox (listed in the data file)",
     "valid (valid.csv, valid_with_condition R07): across groups, so the result describes groups (ecological); restricted permutation within dimension; BH across 24; the binned Q6 pairing named on 2026-12-29 is not expressible (P20261230-02)",
     "run", "PT112: the doors others hold carry no information about what follows the door. Named on 2026-12-29: does the referral's source matter at the door itself? Across the 39 kinds of decision-maker, are those more often moved by a referral the ones who more often answer a salesperson directly?",
     "Access", "39 groups n >= 25", DOORS,
     "The vendor's single 'reachability' score, split into the door others hold and the door the decision-maker holds", "Spearman ρ across groups; restricted permutation null; BH across 24",
     "Whether the customer who will not answer a cold approach can still be reached — and by whom",
     "rotation", "the door others hold ↔ the door the decision-maker holds, by referral source and channel",
     "Referral and outreach are substitutes along one reachability score: reach the reachable (lexicon L05 prospecting; L07 referral; L06 gatekeeper)",
     "Ecological (R07: groups, not people); the prediction held at its boundary; channel and referral shares are 'Frequently' only",
     S + "L06_cm04_others_doors_and_own_doors.py", outs("L20261230-06", "pairs.csv", "groups.csv", "doors.svg", "summary.csv")],
    ["L20261230-07", "analytical", "DC02", "Stated importance of the help that shapes a vision into a plan (Q19), along the vendor's relationship line (contact frequency)",
     DC02, "DC02:Q19_1+Q19_2+Q19_3+Q19_5+Q19_6",
     "valid (valid.csv): importance scale (R14); one question, scale and base (R01, R11); contact-frequency groups do not overlap (R06); BH across 10; worst-case bound for the leader inside each group",
     "run", "Do the decision-makers a vendor meets most (weekly) weigh the help they need at the plan as those it meets once a quarter do — and is a way to keep proving value the most often 'very important' in every contact group?",
     "Case", "Three contact-frequency groups (148, 115, 56)", PLAN,
     "The vendor's most-met customer against its least-met", "'Very important' and 'Very or somewhat important' shares; Cochran–Armitage across the order; BH; leader by the worst-case bound",
     "Whether what a vendor hears about the plan from its frequent contacts is what its other customers need",
     "rotation", "contact frequency (the vendor's relationship line), at the plan",
     "Our best relationships tell us what customers need at implementation (lexicon L19 solution design)",
     "Three groups only; the weekly group is 56; counts round(share × base); groups, not people (R07)",
     S + "L07_dc02_the_plan_by_contact.py", outs("L20261230-07", "trends.csv", "shares.csv", "plan.svg", "summary.csv")],
    ["L20261230-08", "holistic", "CM03", "Principal components of the 39 groups' reasons for pulling back from a purchase (Q15): is there a main line, and does it run between the vendor's side and the inside of the company?",
     PCA, "CM03:Q15_1+…+Q15_8",
     "valid (valid.csv): one question's items (R01, R11); not a composition (R03 respected); groups n >= 25 (R05); groups overlap across dimensions — describes groups (R07); parametric sampling null",
     "run", "A vendor codes each lost deal by one reason and reads segments one key at a time. Read across all six reasons and every segment key at once: is there a structure in why kinds of decision-maker walk away — and is it the vendor's side against their own company?",
     "Case", "39 groups n >= 25", LOSS,
     "The vendor's loss code, seen as a map of profiles", "Eigenvalues against a binomial sampling null; loadings; descriptive spread by dimension",
     "Whether a lost deal says something about the kind of customer, or only about the deal",
     "rotation", "every segment key at once, at the point a purchase is pulled back",
     "Deals are lost to competitors; segment the losses to fix the pitch (lexicon L26 win/loss analysis)",
     "Several answers are not a partition; the classes of reasons are INFERRED; PC2 sits at p 0.047 before any correction; groups, not people (R07)",
     S + "L08_cm03_where_purchases_are_pulled_back.py", outs("L20261230-08", "scores.csv", "loadings.csv", "eigen.csv", "map.svg", "summary.csv")],
    ["L20261230-09", "analytical", "DS03", "Top-box and top-two-box share read as two vantage points on one list: the vendor's favourable reading against the decision-maker's emphatic answer",
     DS03, "DS03 combination of each of the 40 items (listed in the data file)",
     "valid (valid.csv): one question at a time, never a rank across questions (R01); items share stem, scale and base (R11); worst-case bound for same-people pairs (R04); groups n >= 25 (R05)",
     "run", "Survey summaries report the favourable share ('eight in ten agree'). Inside each rating grid, do the favourable cut and the decision-maker's strongest answer put the items in the same order — and where not, is the reversal settled?",
     "Access; Agree; Vision; Case", "All 319, then each of the 39 groups (descriptive)", GRIDS,
     "The vendor's favourable summary (identity), inverted to the emphatic answer", "Kendall tau-b between the two orders; flipped pairs; reversals settled at the worst-case bound",
     "Whether the order a vendor reads from a favourable summary is the order in which customers hold their views",
     "identity; inversion", "favourable ↔ emphatic cut of the same answers, in every grid Access → Case",
     "The favourable share tells us what customers value most (lexicon L03 value proposition; L02 messaging)",
     "The worst-case bound is conservative; tau-b on few items is coarse (Q4 four, Q19 five); groups, not people (R07)",
     S + "L09_ds03_the_favourable_and_the_emphatic.py", outs("L20261230-09", "items.csv", "questions.csv", "flips.csv", "groups.csv", "cuts.svg", "summary.csv")],
    ["L20261230-10", "holistic", "LM04", "Conceptually ordered meta-matrix across outputs (cross-case display), updated with today's cells",
     MILES, "(method candidate LM04, unchanged since 2026-12-04; cross-run)",
     "method candidate LM04 (E7): status rule fixed 2026-12-04 and unchanged; earlier cells read unchanged from the 2026-12-29 meta-matrix (checksum in inputs/inputs_manifest.csv); roles of today's cells authored before status is computed",
     "run", "After today's cells, which readings recur from another vantage point on other questions, which met a contrast — above all in the readings named in advance — and which are new?",
     "all (cross-run)", "Every pattern and every evidence cell 2026-12-03 to today", "Patterns × outputs (roles: supports, robustness, mirror, colour, contrasts)",
     "The lab's readings across twenty-eight runs", "Status per pattern by the fixed rule; tested flag reported beside status",
     "Which readings about the customer survive a change of vantage",
     "translation; rotation; inversion; mirror; identity", "every operation and line used so far (cross-run)",
     "(not applicable — the lab's own synthesis)",
     "Roles are authored (INFERRED); recurrence counts vantages, not people; a pattern stays INFERRED until Scott accepts it",
     S + "L10_lm04_pattern_update.py", outs("L20261230-10", "meta_matrix.csv", "meta_matrix.svg", "summary.csv")],
    ["P20261230-01", "proposal_only", "LM40", "Overlap of the vendors named in best and in worst accounts, with a hypergeometric null",
     "Jaccard, P. (1912). The distribution of the flora in the alpine zone. New Phytologist 11(2), 37–50; " + ARULES.split("; McNemar")[0], "—",
     "not expressible (engine gap): the vendor names extracted in Phase 5 (05_open_ended/index/vendor_mentions.csv, M12) are not a field of 06_visualization/inventory/data_register.csv",
     "proposal_only", "L20261230-05 finds that a person's best and worst are written on different behaviours. Are they also written about different vendors — or do the same vendor names appear among the best and among the worst? A vendor that sees itself as 'the best' would see how often it is someone's worst.",
     "Relationship (written)", "—", "—", "—", "—", "—", "mirror; inversion", "—", "—", "Adding the vendor-mention field to the data register would let the engine pass it; names are kept unmasked by Scott's decision (D5-4)", "", ""],
    ["P20261230-02", "proposal_only", "CM04", "Correlation across groups between a superior's referral (Q4_4) and appointments accepted (binned Q6): the PT112 lead as named (carried)",
     ROB, "—", "not expressible (engine gap, carried from 2026-12-29): no binary Q6 field is paired with Q4_4 in valid.csv (CM04 holds Q4_4 only with Q3, Q8 and Q12 fields)",
     "proposal_only", "Named on 2026-12-29: do the groups more moved by a superior's referral accept more appointments? Today L20261230-06 finds a superior's referral runs against the direct channels across groups; appointments accepted would show whether it runs against the decision-maker's open calendar too.",
     "Access", "—", "—", "—", "—", "—", "rotation", "—", "—", "A binary Q6 field (two or more appointments a week) paired with Q4 in the engine would let it run; it would describe groups only", "", ""],
    ["P20261230-03", "proposal_only", "IS05", "McNemar test of the primary-contact role, paired by respondent (carried from P20261229-02)",
     "McNemar, Q. (1947). Psychometrika 12, 153–157 (register IS05)", "—", "not expressible (engine gap, carried from P20261208-01): the contact-role extraction (05_open_ended/index/contact_roles.csv, Phase 5 M12) is not a field of 06_visualization/inventory/data_register.csv",
     "proposal_only", "L20261230-05 shows the same people write their best and worst on different behaviours; whether the best contact is an account manager and the worst a salesperson is extracted but not registered.",
     "Relationship (written)", "—", "—", "—", "—", "—", "mirror", "—", "—", "Adding the contact-role field to the data register would let the engine pass it", "", ""],
]

REUSE = {"LM04": ("L20261230-10", "used again unchanged by"), "LM34": ("L20261230-03", "used again unchanged, on vendor material (Q18), by"),
         "LM37": ("L20261230-02", "used again unchanged, rotated to behaviour codes, by")}
NEW = [
    {"method_id": "LM39", "discipline": "Descriptive statistics (ordinal agreement)",
     "method": "Van der Eijk's agreement A for an ordered rating distribution, with a bootstrap interval and a group-size null",
     "question": "On an ordered answer, do decision-makers stand in one place (a typical customer), spread evenly, or split into two camps — read from the distribution's shape alone?",
     "arity": "item × cohort", "formats": "one-answer; grid (ordered scale)", "min_level": "ordinal", "needs_partition": "yes (the item's own substantive options)",
     "operation": "describe; invert", "needs_respondent_level": "no",
     "output": "A per item and group (−1 two equal camps at the extremes; 0 uniform; +1 one category); bootstrap 95% interval for all respondents; two-sided p of a group against draws of its n from all respondents; BH across cells",
     "caveat": "A summarises unimodality and spread, not position: two items with equal A can sit at opposite ends; A is computed on the substantive options only; the bootstrap is biased low when cells are small; one item at a time (R01)",
     "citation": VDE,
     "prerequisites_testable": "(1) a DS01 combination of the item in valid.csv; (2) an ordered scale with at least 3 substantive options; (3) one item at a time, never a difference between items (R01); (4) groups n >= 25 (R05) and BH across group × item cells; (5) no role level or stakeholder type on any respondent",
     "origin": "new (analysis lab)", "proposed_on": "2026-12-30", "first_used_by": "L20261230-04", "status": "candidate — not in method_register.csv; for Scott"},
    {"method_id": "LM40", "discipline": "Data mining (association analysis); categorical data analysis (person-oriented)",
     "method": "Association rules with lift between two frames of one person, against a re-pairing null, with an exact McNemar companion per code",
     "question": "When a person names X in one frame (here: credited in the best), how much more or less often than chance do they name Y in another (found in the worst) — and does each code shift between the frames inside the person?",
     "arity": "text × 2 frames (within person)", "formats": "written (coded, binary presence per answer)", "min_level": "binary", "needs_partition": "no",
     "operation": "mirror; invert", "needs_respondent_level": "yes (written answers only; respid)",
     "output": "Per rule X → Y: people with both, expected, support, confidence, lift, two-sided permutation p, BH; per code: best-only vs worst-only counts and exact McNemar p, BH",
     "caveat": "Rules describe co-occurrence in the same person, not cause; few people per rule; the null keeps each person's sets and each code's frequency per frame; codes are INFERRED; written answers only — never joined to survey shares (R08)",
     "citation": ARULES,
     "prerequisites_testable": "(1) a written-code combination in valid.csv (QL02 / NS03 family); (2) two frames of the same people, codes and frames fixed before results; (3) the null re-pairs whole sets between people (margins kept); (4) every rule of the fixed code set reported and corrected together (BH); (5) no role level or stakeholder type on any respondent",
     "origin": "new (analysis lab)", "proposed_on": "2026-12-30", "first_used_by": "L20261230-05", "status": "candidate — not in method_register.csv; for Scott"},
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
