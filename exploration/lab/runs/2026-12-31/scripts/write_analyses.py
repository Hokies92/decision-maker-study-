#!/usr/bin/env python3
"""write_analyses.py — the authored catalogue of the 2026-12-31 run: one row per analysis (and per proposal_only item), with Scott's
five-part frame (scope, items compared, vantage point, scale, stakes for the customer), the operation and the line of demarcation.
Text here is authored, not computed: it holds no result numbers (those live in each output's data file and are read by
build_report.py). Question wording quoted VERBATIM from 01_instrument_reconstruction/question_map.csv (abridged where marked).
Two new method candidates today (LM41 paired label-swap permutation test of frame-profile distance; LM42 Kaplan–Meier with the log-rank
test), appended to exploration/lab/method_candidates.csv; notes the unchanged re-use of LM01, LM04, LM06, LM18 and LM29.
Four analyses carry readings named in advance on 2026-12-30 (L20261231-01 the PT107 pooled test; L20261231-02 PT113 rotated to five layers;
L20261231-03 PT115 along level; L20261231-04 PT116 translated to Q8 and Q12) and one follows the lead named for Q5 (L20261231-05) — the
replication quota proposed on 2026-12-27 (PT105), applied as the lab's own practice; the rule waits for Scott.
Structure carried from the 2026-12-30 run (commit 7985067).
Usage: python3 -I exploration/lab/runs/2026-12-31/scripts/write_analyses.py
"""
import csv
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
ROOT = Path(__file__).resolve().parents[5]
DATE = "2026-12-31"
S = f"exploration/lab/runs/{DATE}/scripts/"
O = f"exploration/lab/runs/{DATE}/outputs/"
F = ["output_id", "lane", "method_id", "method", "citation", "combo_id", "rule_check", "status", "question", "gate", "scope", "items_compared",
     "vantage_point", "scale", "stakes_for_customer", "operation", "line_of_demarcation", "vendor_view_INFERRED", "limits", "script", "outputs"]
VW = "Vovk, V., & Wang, R. (2020). Combining p-values via averaging. Biometrika 107(4), 791–808; Liu, Y., & Xie, J. (2020). Cauchy combination test. JASA 115(529), 393–402 (register: method candidate LM18); Fisher, R. A. (1932). Statistical Methods for Research Workers (4th ed.). Oliver & Boyd (sensitivity only)"
PERM = ("Good, P. I. (2005). Permutation, Parametric, and Bootstrap Tests of Hypotheses (3rd ed.). Springer; Pesarin, F., & Salmaso, L. (2010). Permutation Tests for Complex "
        "Data: Theory, Applications and Software. Wiley; McNemar, Q. (1947). Psychometrika 12, 153–157 (companion)")
CA = "Cochran, W. G. (1954). Some methods for strengthening the common χ² tests. Biometrics 10(4), 417–451; Armitage, P. (1955). Tests for linear trends in proportions and frequencies. Biometrics 11(3), 375–386"
DS03 = ("Register DS03 (top-box and top-two-box share; Dillman, Smyth & Christian 2014); " + CA + "; Agresti, A. (2013). Categorical Data Analysis (3rd ed.). Wiley, "
        "exact conditional trend test (where R15 applies)")
IN = ("Register IN01 and IN02 (Shannon, C. E. 1948. Bell System Technical Journal 27, 379–423; Kullback, S., & Leibler, R. A. 1951. Annals of Mathematical Statistics "
      "22, 79–86); Theil, H. (1967). Economics and Information Theory. North-Holland (within/between decomposition); van der Eijk, C. (2001). Quality & Quantity 35(3), 325–341 (companion)")
QL02 = ("Register QL02 (critical incident technique; Flanagan, J. C. 1954. Psychological Bulletin 51(4), 327–358); Hong, Y. (2013). On computing the distribution function for "
        "the Poisson binomial distribution. Computational Statistics & Data Analysis 59, 41–51 (exact null)")
KM = ("Kaplan, E. L., & Meier, P. (1958). Nonparametric estimation from incomplete observations. Journal of the American Statistical Association 53(282), 457–481; "
      "Mantel, N. (1966). Evaluation of survival data and two new rank order statistics arising in its consideration. Cancer Chemotherapy Reports 50(3), 163–170; "
      "Peto, R., & Peto, J. (1972). Asymptotically efficient rank invariant test procedures. Journal of the Royal Statistical Society A 135(2), 185–207")
KW = "Kendall, M. G., & Babington Smith, B. (1939). The problem of m rankings. Annals of Mathematical Statistics 10(3), 275–287; Siegel, S., & Castellan, N. J. (1988). Nonparametric Statistics for the Behavioral Sciences (2nd ed.). McGraw-Hill (register: method candidate LM01)"
TOST = ("Schuirmann, D. J. (1987). A comparison of the two one-sided tests procedure and the power approach for assessing the equivalence of average bioavailability. "
        "Journal of Pharmacokinetics and Biopharmaceutics 15(6), 657–680; Lakens, D. (2017). Equivalence tests: a practical primer. Social Psychological and Personality Science 8(4), 355–362")
MILES = "Miles, M. B., Huberman, A. M., & Saldaña, J. (2014). Qualitative Data Analysis: A Methods Sourcebook (3rd ed.). SAGE, ch. 7–8"
ROB = "Robinson, W. S. (1950). Ecological correlations and the behavior of individuals. American Sociological Review 15(3), 351–357 (register CM04); Spearman, C. (1904). American Journal of Psychology 15(1), 72–101"

WRITTEN = ("Q21 'What most differentiates a vendor/supplier from their competition?' (asked in the abstract), Q22 / Q24 (the most effective sales team; the best relationship "
           "with a primary contact) and Q23 / Q25 (the least effective; the worst) — Phase 5 codes on five layers (INFERRED)")
REF = ("Q4 'How often do you initiate a meeting after the following types of referrals?' Q4_1 'Referral from a colleague in the company', Q4_2 'Referral from a colleague "
       "outside the company', Q4_3 'Referral from a subordinate', Q4_4 'Referral from a superior' — 'Frequently' (VERBATIM, abridged)")
Q8Q12 = ("Q8 (how often salespeople arrive with each of seven kinds of preparation; Never → Frequently) and Q12 (nine statements about vendor material; Strongly disagree → "
         "Strongly agree) — top box, top two; Q12 also bottom box (VERBATIM wording in question_map.csv)")
LOWA = ("Q5 (share of requests screened out by staff), Q3_4 'LinkedIn' and Q3_6 'Letter/mail' (how likely to respond), Q18 (what vendor material does for the business case), "
        "Q13_4 and Q13_5 (important / differentiator) — the six least-agreed answers of L20261230-04 (VERBATIM wording in question_map.csv)")
SEV = ("Q1 'What qualities make a vendor a strategic, value-added provider?' (Baseline), Q7 (why a meeting was accepted; Access), Q11 (what makes a meeting valuable; Agree), "
       "Q15 'What were some of the reasons why you pulled back…' (Case) — every option but 'Other' and 'Don't know' (VERBATIM, abridged)")
DOOR = ("Q3 'How likely are you to respond to each method of being contacted by a vendor sales person?' Q3_1 'Phone' … Q3_6 'Letter/mail' (top box, top two); Q4_1 … Q4_4 "
        "(top box); Q5 staff screen out 40% or fewer of requests (VERBATIM, abridged)")


def outs(oid, *names):
    return "; ".join(O + f"{oid}_{n}" for n in names)


ROWS = [
    ["L20261231-01", "analytical", "LM18", "Merging p-values under arbitrary dependence, used again unchanged: one pooled test of PT107 across every reading in which industries spread beyond sampling, at three gates",
     VW, "BY03 combinations of L20261228-05, L20261229-01, L20261230-01 (listed in the data file)",
     "valid (valid.csv): the three source runs' BY03 combinations, read unchanged; one item and cut per reading (R01); public sector (26) against the other five industries n >= 25 pooled within one item (R06, R05); decision fixed on 2026-12-30 before results; dependence between readings respected (Vovk–Wang)",
     "run", "Fixed on 2026-12-30: across every reading with spread beyond sampling at the room, the door and Baseline (29), is the public sector on the worse side more often than chance — once we allow that the readings share the same 26 public-sector decision-makers?",
     "Baseline; Access; Agree; Vision; Case", "29 readings with tau > 0 from three earlier runs (snapshotted in inputs/); every reading of the three files (76) as robustness",
     "The readings of L20261228-05 (Q8, Q12, Q14, Q16, Q18), L20261229-01 (Q3, Q4, Q5) and L20261230-01 (Q1, Q2), each oriented so that higher = the better or easier side (VERBATIM wording in the source runs)",
     "The vendor's vertical key (identity), read once across the whole path instead of reading by reading", "One-sided Fisher exact p per reading; Vovk–Wang twice the mean (decision); Bonferroni, Fisher's combination, sign test (sensitivities)",
     "Whether an industry play should treat the public sector as a customer that is served worse — or whether that is a story assembled from small, overlapping readings",
     "identity; translation", "industry (the vendor's vertical key), pooled along the gates Baseline → Access → Agree → Case (test named in advance)",
     "Verticals differ; the public sector is a different (harder) customer (lexicon L01 target account)",
     "Readings share respondents and items (cuts nest), so only the dependence-valid merge decides; readings were chosen by spread, not direction; public sector n 26; groups, not people (R07)",
     S + "L01_lm18_pt107_pooled_across_gates.py", outs("L20261231-01", "readings.csv", "merged.csv", "pooled.svg", "summary.csv")],
    ["L20261231-02", "holistic", "LM41", "Paired label-swap permutation test of the distance between frame profiles (new): is the abstract answer nearer the best than the worst, in five coding layers?",
     PERM, "QL02:CODE:behaviour; QL02:CODE:servqual; MK03:CODE:servqual; QL02:CODE:lexicon; QL02:CODE:attribution; QL02:CODE:meansend",
     "method candidate LM41 (E7, new today) on engine-valid written-code combinations: each person compared only with themself; frames and layers fixed before results; BH across five layers; written answers never joined to survey shares (R08)",
     "run", "PT113 says that asked what sets a vendor apart, decision-makers describe their best vendor. Named on 2026-12-30: does that hold in every layer of the same answers — the service dimension, the vendor's own concept, who is credited, how far the answer climbs — or only in the behaviours?",
     "Relationship (written: abstract, best, worst)", "The 119 respondents with a codable abstract answer, a codable best and a codable worst", WRITTEN,
     "The win/loss interview's question (identity), rotated across five lenses on one person's three answers", "L1 distance between frame margins; label-swap null inside each person (9,999); BH across five; McNemar companion on overlap",
     "Whether asking customers what matters tells a vendor what wins, what loses, or neither",
     "rotation; mirror", "coding layer (behaviour → SERVQUAL → lexicon → attribution → means-end); abstract ↔ best ↔ worst inside one person (rotation named in advance)",
     "Ask customers what matters and you learn what wins (lexicon L26 win/loss; L03 value proposition)",
     "Codes INFERRED; polarity ignored (a code in the worst is a topic, not a verdict); lexicon codes are sparse; means-end has three codes only; written answers only (R08)",
     S + "L02_lm41_abstract_answer_nearer_best.py", outs("L20261231-02", "layers.csv", "margins.csv", "distance.svg", "summary.csv")],
    ["L20261231-03", "analytical", "LM06", "Cochran–Armitage test for trend, used again unchanged: the four referral doors along level — is a superior's referral the lower levels' door?",
     CA + " (register: method candidate LM06)", "IS03:Q4_1; IS03:Q4_2; IS03:Q4_3; IS03:Q4_4",
     "method candidate LM06 on engine-valid IS03 combinations: one item at a time (R01); level groups do not overlap (R06); IT vice president (12) and business C-level (18) shown, never compared (R05); R15 checked; BH within each family",
     "run", "Named on 2026-12-30 (PT115 lead): is the door a superior's referral opens the door of managers and directors — and how do the other three referral doors run from manager to C-level?",
     "Access", "Combined levels (manager 74, director 151, vice president 42, C-level 52); inside each function, levels n >= 25", REF,
     "The vendor's persona key (title) read on the door others hold", "'Frequently' share per level; Cochran–Armitage z (manager 1 → C-level 4); BH across four (primary) and eight (rotation)",
     "Whether 'get a referral from their boss' is the way in for the people a vendor most often reaches — or a door that belongs to the middle of the hierarchy",
     "rotation", "role level (manager → director → vice president → C-level), at the door others hold (lead named in advance)",
     "Go through the boss: a superior's referral opens doors below (lexicon L07 warm intro; referral)",
     "Four ordered groups only; the curvature of Q4_4 is read from shares; counts reconstructed as share × base; groups, not people (R07)",
     S + "L03_lm06_referral_doors_along_level.py", outs("L20261231-03", "trends.csv", "cells.csv", "level.svg", "summary.csv")],
    ["L20261231-04", "analytical", "DS03", "Top-box and top-two share along contact frequency, translated from the plan (Q19) to the meeting (Q8) and the material (Q12)",
     DS03, "DS03:Q8_1 … DS03:Q8_7; DS03:Q12_1 … DS03:Q12_9 (listed in the data file)",
     "valid (valid.csv): one item and cut at a time (R01); contact groups do not overlap (R06), all n >= 25 (R05); both cuts reported; BH across 32; exact conditional trend test where an expected count is below 5 (R15)",
     "run", "Named on 2026-12-30 (PT116 translated): at the meeting and the material, does the weekly-contact group use the top of the scale more without holding a different view — top box rising on more items than top two?",
     "Agree; Vision", "Contact-frequency groups: quarterly to monthly 148, monthly to weekly 115, weekly or more 56", Q8Q12,
     "The customer a vendor hears most (identity), along the vendor's relationship line", "Share per group and cut; weekly-highest count per grid; Cochran–Armitage per item and cut, BH across 32",
     "Whether the voice of the customer a vendor hears most is louder than other customers, or different from them",
     "translation", "contact frequency (the vendor's relationship line), the plan (Q19) → the meeting (Q8) and the material (Q12) (named in advance)",
     "Our most engaged customers tell us what all customers think, only more clearly (lexicon L14 partnership; L26 win/loss)",
     "Top-box shares in Q12 are small (exact test used where R15 applies); three groups only; groups, not people (R07)",
     S + "L04_ds03_stronger_terms_along_contact.py", outs("L20261231-04", "items.csv", "grids.csv", "contact.svg", "summary.csv")],
    ["L20261231-05", "analytical", "IN02", "Divergence of groups from all respondents, read as an entropy decomposition: where decision-makers agree least, is the spread inside every kind of decision-maker or between kinds?",
     IN, "IN01:Q5; IN02:Q5; IN01:Q3_4; IN02:Q3_4; IN01:Q3_6; IN02:Q3_6; IN01:Q18; IN02:Q18; IN01:Q13_4; IN02:Q13_4; IN01:Q13_5; IN02:Q13_5",
     "valid (valid.csv): one item at a time (R01); groups inside each exclusive dimension do not overlap (R06); groups below n = 25 left out of each decomposition (R05); multinomial null with the same group sizes; BH across 66",
     "run", "The least agreement sits at the door and at the case (L20261230-04). Is that spread inside every segment — a variety no segment key removes — or a mix of segments that each agree among themselves?",
     "Access; Agree; Case", "Six items × eleven exclusive dimensions (function, level ×3, revenue, employees, country, region, contact, sells-to, industry), groups n >= 25", LOWA,
     "The vendor's segment key (identity) against the customer's own variety (inversion)", "Entropy (bits) = within + between; between share = I/H; multinomial null (9,999); BH across 66; van der Eijk A pooled and within",
     "Whether a vendor can turn a spread-out answer into a typical customer by choosing the right segment",
     "identity; inversion", "every segment key at once, on the six least-agreed answers (lead named on 2026-12-30)",
     "Segment the market and the spread disappears: each segment has its typical customer (lexicon L01 target account; L02 messaging)",
     "Reconstructed counts; groups overlap across dimensions (each decomposition is within one dimension); small between shares can still exceed sampling; groups, not people (R07)",
     S + "L05_in02_spread_inside_or_between.py", outs("L20261231-05", "cells.csv", "items.csv", "decomposition.svg", "summary.csv")],
    ["L20261231-06", "analytical", "QL02", "Critical incidents read by centrality: which behaviour an account of the best or worst turns on, against chance among the behaviours it names",
     QL02, "QL02:CODE:behaviour",
     "valid (valid.csv): written codes only; each answer compared only with itself (exact Poisson-binomial null of a random centre among its k codes); codes with >= 10 multi-code answers; BH across 29; never joined to survey shares (R08)",
     "run", "A win/loss summary counts how often a reason is named. When a decision-maker names several behaviours, which one is the account about — and is it the one a vendor would count?",
     "Relationship (written: best, worst)", "Codable best (154) and worst (103) answers with two or more behaviour codes",
     "Q22 / Q24 (best sales team; best primary contact) and Q23 / Q25 (least effective; worst) — behaviour codes and the primary code (Phase 5, INFERRED)",
     "The decision-maker's own emphasis (inversion of the vendor's mention count)", "Observed vs expected centres (exact Poisson-binomial); ratio; BH across 29",
     "Whether what customers mention is what they mean",
     "inversion", "mention ↔ centre of the account, best and worst",
     "The reasons named most often are the reasons that matter most (lexicon L26 win/loss analysis)",
     "The centre is a coder's judgement (Phase 5 rule 3, INFERRED); coders may order outcomes after behaviours; written answers only (R08)",
     S + "L06_ql02_central_or_mentioned.py", outs("L20261231-06", "codes.csv", "centrality.svg", "summary.csv")],
    ["L20261231-07", "holistic", "LM42", "Kaplan–Meier product-limit estimate with the log-rank test (new), on the lab's own patterns: how many looks before a reading meets a limit?",
     KM, "(method candidate LM42 on the lab's own evidence; no inventory combination)",
     "method candidate LM42 (E7, new today): reads only the committed meta-matrix (inputs/, checksummed); groups and clocks fixed before results; the log-rank p is approximate (patterns share cells) and changes no status",
     "run", "A pattern never contradicted may be true, or may never have been looked at from a vantage that could contradict it. How many further looks does a reading survive before its first contrast — and do readings of what decision-makers wrote survive longer than readings of what they ticked?",
     "all (cross-run)", "116 patterns (withdrawn PT06 left out) and their 703 cells through 2026-12-30", "Patterns × cells (roles; run; questions) of the 2026-12-30 meta-matrix",
     "The lab's own vantage, turned on itself (cross-run)", "Kaplan–Meier by group on two clocks (looks, days); Mantel–Cox log-rank",
     "Which readings about the customer have been tested from another side, and which only re-read",
     "translation", "the lab's runs, first look → first contrast (cross-run), written-only ↔ structured patterns",
     "(not applicable — the lab's own synthesis)",
     "Patterns share cells and questions (not independent units); roles are authored (INFERRED); a look is a cell, not an independent test; about the lab's evidence, not about decision-makers",
     S + "L07_lm42_how_long_a_reading_survives.py", outs("L20261231-07", "patterns.csv", "km.csv", "survival.svg", "summary.csv")],
    ["L20261231-08", "analytical", "LM01", "Kendall's W, used again unchanged, rotated to the several-answer questions at four gates: do the most-met decision-makers reorder the list, or only choose more?",
     KW, "DS06:Q1_1+…+Q1_10; DS06:Q7_1+…+Q7_7; DS06:Q11_1+…+Q11_6; DS06:Q15_1+…+Q15_6 (listed in the data files); DS07 item pairs",
     "method candidate LM01 on engine-valid DS06 / DS07 combinations: orders, pairs and sums of one question's own options only (R01); contact groups do not overlap (R06), all n >= 25 (R05); worst-case bound for same-people shares",
     "run", "PT116 reads the most-met customers as louder, not different, on rating scales. Where there is no top box — choose all that apply — do they keep the order of all decision-makers, and do they choose more?",
     "Baseline; Access; Agree; Case", "Contact-frequency groups (148, 115, 56)", SEV,
     "The customer a vendor hears most (identity), on questions without intensity", "Kendall's W; settled pairs at the worst-case bound and their reversals; breadth (options chosen) at a worst-case SE",
     "Whether a vendor's priorities, learned from the customers it meets most, are the priorities of the customers it meets least",
     "rotation; translation", "contact frequency, rotated from rating scales to several-answer questions, along the gates Baseline → Access → Agree → Case",
     "Our most engaged customers set our priorities (lexicon L03 value proposition; L14 partnership)",
     "Breadth bound is conservative (worst case); ties in small shares; three groups; groups, not people (R07)",
     S + "L08_lm01_louder_or_reordered.py", outs("L20261231-08", "questions.csv", "reversals.csv", "orders.svg", "summary.csv")],
    ["L20261231-09", "analytical", "LM29", "Two one-sided tests for equivalence, used again unchanged, with the roles inverted: at the door, do decision-makers whose companies sell to businesses answer a salesperson as everyone else does?",
     TOST + " (register: method candidate LM29)", "IS03:Q3_1 … IS03:Q3_6; IS03:Q4_1 … IS03:Q4_4; IS03:Q5 (listed in the data file)",
     "method candidate LM29 on engine-valid IS03 combinations: one item and cut at a time (R01); insiders and others do not overlap (R06), both n >= 25 (R05); sells-to groups summed within one item; margin ±0.10 stated before results; BH across 17 on the difference tests",
     "run", "A salesperson's employer is, elsewhere, the customer of other salespeople. Do decision-makers whose own companies sell to businesses — who know the playbook from the inside — open the door as everyone else does, and can sameness be shown?",
     "Access", "Insiders (sells mostly or exclusively to businesses, 108) vs others (211)", DOOR,
     "The vendor as customer (inversion)", "TOST at ±0.10 (90% CI); two-sided z test, BH across 17; class per reading",
     "Whether customers who sell for a living respond to salespeople differently — and whether the data can say they do not",
     "inversion", "the decision-maker's company as a vendor (sells to businesses) ↔ as a customer, at the door",
     "Business buyers who sell themselves see through the approach (lexicon L05 prospecting; L06 gatekeeper)",
     "The margin is a choice; equivalence is easiest to show where shares sit near zero; insiders are pooled from two groups; groups, not people (R07)",
     S + "L09_lm29_the_vendor_as_customer_at_the_door.py", outs("L20261231-09", "readings.csv", "equivalence.svg", "summary.csv")],
    ["L20261231-10", "holistic", "LM04", "Conceptually ordered meta-matrix across outputs (cross-case display), updated with today's cells",
     MILES, "(method candidate LM04, unchanged since 2026-12-04; cross-run)",
     "method candidate LM04 (E7): status rule fixed 2026-12-04 and unchanged; earlier cells read unchanged from the 2026-12-30 meta-matrix (checksum in inputs/inputs_manifest.csv); roles of today's cells authored before status is computed",
     "run", "After today's cells, which readings recur from another vantage point on other questions, which met a contrast — above all in the readings named in advance — and which are new?",
     "all (cross-run)", "Every pattern and every evidence cell 2026-12-03 to today", "Patterns × outputs (roles: supports, robustness, mirror, colour, contrasts)",
     "The lab's readings across twenty-nine runs", "Status per pattern by the fixed rule; tested flag reported beside status",
     "Which readings about the customer survive a change of vantage",
     "translation; rotation; inversion; mirror; identity", "every operation and line used so far (cross-run)",
     "(not applicable — the lab's own synthesis)",
     "Roles are authored (INFERRED); recurrence counts vantages, not people; a pattern stays INFERRED until Scott accepts it",
     S + "L10_lm04_pattern_update.py", outs("L20261231-10", "meta_matrix.csv", "meta_matrix.svg", "summary.csv")],
    ["P20261231-01", "proposal_only", "CM04", "Correlation across groups between why a meeting was accepted (Q7) and why a purchase was pulled back (Q15): the door-opener against the closer, as a bipartite network",
     ROB, "—", "not expressible (engine gap): valid.csv pairs CM04 only among Q3, Q4, Q8, Q11, Q12, Q13, Q14, Q18 and Q19 — no several-answer Q7 or Q15 option is paired with another question",
     "proposal_only", "Do the kinds of decision-maker who take meetings for their own need (already looking) walk away for internal reasons (others not on board), and those moved by the salesperson's conversation walk away to a competitor? A translation Access → Case across the 39 groups.",
     "Access → Case", "—", "—", "—", "—", "—", "translation", "—", "—", "Pairing the Q7 and Q15 options under CM04 in the engine would let it run; it would describe groups only (R07)", "", ""],
    ["P20261231-02", "proposal_only", "IS05", "McNemar test of the primary-contact role, paired by respondent (carried from P20261230-03)",
     "McNemar, Q. (1947). Psychometrika 12, 153–157 (register IS05)", "—", "not expressible (engine gap, carried from P20261208-01): the contact-role extraction (05_open_ended/index/contact_roles.csv, Phase 5 M12) is not a field of 06_visualization/inventory/data_register.csv",
     "proposal_only", "L20261231-06 reads what an account turns on; whether the best contact is an account manager and the worst a salesperson is extracted but not registered.",
     "Relationship (written)", "—", "—", "—", "—", "—", "mirror", "—", "—", "Adding the contact-role field to the data register would let the engine pass it", "", ""],
    ["P20261231-03", "proposal_only", "LM40", "Overlap of the vendors named in best and in worst accounts, with a hypergeometric null (carried from P20261230-01)",
     "Jaccard, P. (1912). New Phytologist 11(2), 37–50; Agrawal, R., Imieliński, T., & Swami, A. (1993). Proceedings of the 1993 ACM SIGMOD Conference, 207–216", "—",
     "not expressible (engine gap): the vendor names extracted in Phase 5 (05_open_ended/index/vendor_mentions.csv, M12) are not a field of 06_visualization/inventory/data_register.csv",
     "proposal_only", "Are a person's best and worst written about different vendors — or do the same vendor names appear among the best and the worst?",
     "Relationship (written)", "—", "—", "—", "—", "—", "mirror; inversion", "—", "—", "Adding the vendor-mention field to the data register would let the engine pass it; names are kept unmasked by Scott's decision (D5-4)", "", ""],
]

REUSE = {"LM04": ("L20261231-10", "used again unchanged by"), "LM01": ("L20261231-08", "used again unchanged, on several-answer questions along contact frequency, by"),
         "LM06": ("L20261231-03", "used again unchanged by"), "LM18": ("L20261231-01", "used again unchanged, as the pooled test of PT107, by"),
         "LM29": ("L20261231-09", "used again unchanged, with sells-to as the inverted line, by")}
NEW = [
    {"method_id": "LM41", "discipline": "Nonparametric inference (permutation tests); qualitative data analysis (person-oriented)",
     "method": "Paired label-swap permutation test of the L1 distance between frame profiles of the same people",
     "question": "Inside the same people, is the profile of codes in one frame (here: the abstract answer) nearer to a second frame (the best) than to a third (the worst)?",
     "arity": "text × 3 frames (within person)", "formats": "written (coded, binary presence per person and frame)", "min_level": "binary", "needs_partition": "no",
     "operation": "mirror; rotate", "needs_respondent_level": "yes (written answers only; respid)",
     "output": "Per layer: frame margins; d(A, B), d(A, C) as L1 distances between margins; delta = d(A, C) − d(A, B); one-sided permutation p from swapping B and C inside each person with probability 1/2; BH across layers; McNemar companion on per-person overlap",
     "caveat": "Distances between margins describe the group of people, not each person's match; polarity is ignored (a code in the worst is a topic); sparse layers have noisy margins; codes are INFERRED; written answers only — never joined to survey shares (R08)",
     "citation": PERM,
     "prerequisites_testable": "(1) a written-code combination in valid.csv (QL02 / MK03 family); (2) three frames of the same people, frames and layers fixed before results; (3) the null swaps whole frame sets inside a person (margins of each person kept); (4) every layer of the fixed set reported and corrected together (BH); (5) no role level or stakeholder type on any respondent",
     "origin": "new (analysis lab)", "proposed_on": DATE, "first_used_by": "L20261231-02", "status": "candidate — not in method_register.csv; for Scott"},
    {"method_id": "LM42", "discipline": "Survival analysis (applied to the lab's evidence)",
     "method": "Kaplan–Meier product-limit estimate with the Mantel–Cox log-rank test, on time (looks or days) to a pattern's first contrast",
     "question": "How many further looks (or days) does a reading survive before its first contrast, and does survival differ between kinds of reading?",
     "arity": "patterns × cells (cross-run)", "formats": "the lab's meta-matrix", "min_level": "ordinal time; binary event", "needs_partition": "no",
     "operation": "translate (along the runs)", "needs_respondent_level": "no",
     "output": "Product-limit survival curves by group and clock; median time to first contrast; log-rank O, E, chi-square and p; censoring marks",
     "caveat": "Patterns share cells and questions, so units are not independent and the log-rank p is approximate; a look is an authored cell, not an independent test; contrasts are authored roles (INFERRED); about the lab's evidence, not about decision-makers",
     "citation": KM,
     "prerequisites_testable": "(1) the committed meta-matrix of a previous run, checksummed in inputs/; (2) event (first CONTRASTS cell) and clocks fixed before results; (3) patterns never contrasted are censored at their total looks or the last run; (4) groups defined by a rule fixed before results; (5) no status changed by the result",
     "origin": "new (analysis lab)", "proposed_on": DATE, "first_used_by": "L20261231-07", "status": "candidate — not in method_register.csv; for Scott"},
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
