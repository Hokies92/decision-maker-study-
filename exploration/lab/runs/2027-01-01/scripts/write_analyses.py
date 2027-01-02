#!/usr/bin/env python3
"""write_analyses.py — the authored catalogue of the 2027-01-01 run: one row per analysis (and per proposal_only item), with Scott's
five-part frame (scope, items compared, vantage point, scale, stakes for the customer), the operation and the line of demarcation.
Text here is authored, not computed: it holds no result numbers (those live in each output's data file and are read by
build_report.py). Question wording quoted VERBATIM from 01_instrument_reconstruction/question_map.csv (abridged where marked).
Two new method candidates today (LM43 Jonckheere–Terpstra test for an ordered alternative; LM44 audit of predictions fixed before results),
appended to exploration/lab/method_candidates.csv; notes the re-use of LM04, LM06, LM16 and LM29 (companion).
Four analyses carry readings named in advance on 2026-12-31 (L20270101-01 PT116 at the door; L20270101-02 PT118 along size; L20270101-03
PT119 on the SERVQUAL lens; L20270101-04 PT107 on the purchase limit) — the replication quota proposed on 2026-12-27 (PT105), applied as the
lab's own practice; the rule waits for Scott. The fifth lead (PT01 as a joint display) is proposal_only (P20270101-04).
Structure carried from the 2026-12-31 run (commit 58ede7e).
Usage: python3 -I exploration/lab/runs/2027-01-01/scripts/write_analyses.py
"""
import csv
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
ROOT = Path(__file__).resolve().parents[5]
DATE = "2027-01-01"
S = f"exploration/lab/runs/{DATE}/scripts/"
O = f"exploration/lab/runs/{DATE}/outputs/"
F = ["output_id", "lane", "method_id", "method", "citation", "combo_id", "rule_check", "status", "question", "gate", "scope", "items_compared",
     "vantage_point", "scale", "stakes_for_customer", "operation", "line_of_demarcation", "vendor_view_INFERRED", "limits", "script", "outputs"]
CA = "Cochran, W. G. (1954). Some methods for strengthening the common χ² tests. Biometrics 10(4), 417–451; Armitage, P. (1955). Tests for linear trends in proportions and frequencies. Biometrics 11(3), 375–386"
DS03 = ("Register DS03 (top-box and top-two-box share; Dillman, Smyth & Christian 2014); " + CA + "; Agresti, A. (2013). Categorical Data Analysis (3rd ed.). Wiley, "
        "exact conditional trend test (where R15 applies)")
TOST = ("Schuirmann, D. J. (1987). A comparison of the two one-sided tests procedure and the power approach for assessing the equivalence of average bioavailability. "
        "Journal of Pharmacokinetics and Biopharmaceutics 15(6), 657–680; Lakens, D. (2017). Equivalence tests: a practical primer. Social Psychological and Personality Science 8(4), 355–362")
MILES = "Miles, M. B., Huberman, A. M., & Saldaña, J. (2014). Qualitative Data Analysis: A Methods Sourcebook (3rd ed.). SAGE, ch. 7–8"
ROB = "Robinson, W. S. (1950). Ecological correlations and the behavior of individuals. American Sociological Review 15(3), 351–357 (register CM04); Spearman, C. (1904). American Journal of Psychology 15(1), 72–101"

LM16C = "Agresti, A. (1980). Biometrics 36(1), 59–67; Cliff, N. (1993). Psychological Bulletin 114(3), 494–509; Brunner, E., & Munzel, U. (2000). Biometrical Journal 42(1), 17–25 (register: method candidate LM16)"
QL02S = ("Register QL02 (critical incident technique; Flanagan, J. C. 1954. Psychological Bulletin 51(4), 327–358) and MK03 (Parasuraman, A., Zeithaml, V. A., & Berry, L. L. 1988. "
         "Journal of Retailing 64(1), 12–40); Hong, Y. (2013). Computational Statistics & Data Analysis 59, 41–51 (exact Poisson-binomial null)")
IS04C = ("Register IS04 (chi-square test of homogeneity; Pearson, K. 1900. Philosophical Magazine 50(302), 157–175; Agresti 2013); Fisher, R. A. (1935). The logic of inductive "
         "inference. JRSS 98(1), 39–82 (exact test beside it, R15); Wilson, E. B. (1927). JASA 22(158), 209–212")
STYLE = (CA + " (register: method candidate LM06); group-level proxy for the register's SM05 response-style check, which needs each person's answers: Baumgartner, H., & "
         "Steenkamp, J.-B. E. M. (2001). Response styles in marketing research. Journal of Marketing Research 38(2), 143–156; Greenleaf, E. A. (1992). Measuring extreme "
         "response style. Public Opinion Quarterly 56(3), 328–351; Agresti (2013), exact conditional trend test (where R15 applies)")
AUDIT = ("Brown, L. D., Cai, T. T., & DasGupta, A. (2001). Interval estimation for a binomial proportion. Statistical Science 16(2), 101–133 (Jeffreys interval); Fisher, R. A. "
         "(1935). JRSS 98(1), 39–82; Open Science Collaboration (2015). Estimating the reproducibility of psychological science. Science 349(6251), aac4716; Nosek, B. A., "
         "Ebersole, C. R., DeHaven, A. C., & Mellor, D. T. (2018). The preregistration revolution. PNAS 115(11), 2600–2606")
IS03C = ("Register IS03 (two-proportion test between groups; Agresti 2013; Newcombe, R. G. 1998. Statistics in Medicine 17, 873–890); " + TOST + " (method candidate LM29, companion)")
JT = ("Terpstra, T. J. (1952). The asymptotic normality and consistency of Kendall's test against trend, when ties are present in one ranking. Indagationes Mathematicae 14, "
      "327–333; Jonckheere, A. R. (1954). A distribution-free k-sample test against ordered alternatives. Biometrika 41(1/2), 133–145; Lehmann, E. L. (1975). Nonparametrics: "
      "Statistical Methods Based on Ranks. Holden-Day, §5.3 (ties)")
BY03C = ("Register BY03 (partial pooling; Gelman, A., et al. 2013. Bayesian Data Analysis, 3rd ed., ch. 5); DerSimonian, R., & Laird, N. (1986). Meta-analysis in clinical "
         "trials. Controlled Clinical Trials 7(3), 177–188")

DOOR = ("Q3 'How likely are you to respond to each method of being contacted by a vendor sales person?' Q3_1 'Phone' … Q3_6 'Letter/mail'; Q4 'How often do you initiate a "
        "meeting after the following types of referrals?' Q4_1 … Q4_4 — top box 'Frequently', top two, bottom box 'Never' (VERBATIM, abridged)")
REF = ("Q4 'How often do you initiate a meeting after the following types of referrals?' Q4_1 'Referral from a colleague in the company', Q4_2 'Referral from a colleague "
       "outside the company', Q4_3 'Referral from a subordinate', Q4_4 'Referral from a superior' — the whole four-point answer (VERBATIM, abridged)")
WRITTEN = "Q22 / Q24 (the most effective sales team; the best relationship with a primary contact) and Q23 / Q25 (the least effective; the worst) — SERVQUAL codes and the primary code (Phase 5, INFERRED)"
LIMIT = "Q20 'Do you have a purchase limit? If so, what is it?' — has a limit (options 2–3 of 1–3); keeps it back (option 3 of 2–3) (VERBATIM)"
GRIDS = ("Every item with a DS03 combination and three or more substantive options: Q3_1–6, Q4_1–4, Q8_1–7, Q9, Q10, Q12_1–9, Q13_1–9, Q16, Q19_1, _2, _3, _5, _6 — "
         "top box among top two (VERBATIM wording in question_map.csv)")
Q13 = ("Q13 'Which of the following are important to you in a vendor, and which differentiate one vendor from another?' Q13_1 … Q13_9 — 'Important, and a differentiator'; "
       "'important at all' (VERBATIM wording in question_map.csv)")
ALLORD = ("Every ordinal or binned one-answer and grid item with an IS04 combination, Baseline → Case: Q2; Q3_1–6, Q4_1–4, Q5; Q8_1–7, Q9, Q10; Q12_1–9, Q13_1–9, Q14, Q16, "
          "Q17; Q18, Q19_1, _2, _3, _5, _6 — the whole answer (VERBATIM wording in question_map.csv)")
Q7Q15 = ("Q7 'For what reasons do you to take an appointment?' Q7_1 … Q7_7 and Q15 (reasons a purchase of interest was pulled back) Q15_1 … Q15_6; 'Other' and "
         "'Don't know' left out (VERBATIM, abridged)")


def outs(oid, *names):
    return "; ".join(O + f"{oid}_{n}" for n in names)


D = "L20270101-"
ROWS = [
    [D + "01", "analytical", "DS03", "Top-box and top-two share along contact frequency, translated from the meeting and the material to the door (Q3 channels, Q4 referrals)",
     DS03, "DS03:Q3_1 … DS03:Q3_6; DS03:Q4_1 … DS03:Q4_4 (listed in the data file)",
     "valid (valid.csv): one item and cut at a time (R01); contact groups do not overlap (R06), all n >= 25 (R05); both cuts reported; BH across 20; exact conditional trend test where an expected count is below 5 (R15)",
     "run", "Named on 2026-12-31 (PT116 translated to the door): do the decision-makers a vendor meets weekly use the top of the scale more about how they let salespeople in, without a different view — top box rising on more items than top two?",
     "Access", "Contact-frequency groups: quarterly to monthly 148, monthly to weekly 115, weekly or more 56", DOOR,
     "The customer a vendor hears most (identity), along the vendor's relationship line, at the door the vendor chooses", "Share per group and cut; weekly-highest count per grid; Cochran–Armitage per item and cut, BH across 20",
     "Whether the customers a vendor meets most answer the door the way the others do, only louder — or are simply easier to reach",
     "translation", "contact frequency (the vendor's relationship line), the room (Q8, Q12) → the door (Q3, Q4) (named in advance)",
     "Our most engaged customers tell us what all customers think, only more clearly (lexicon L14 partnership; L05 prospecting)",
     "Three groups only; small top-box counts on some channels (exact test used where R15 applies); those met weekly may be those who answer — direction not identified; groups, not people (R07)",
     S + "L01_ds03_louder_at_the_door.py", outs(D + "01", "items.csv", "grids.csv", "contact.svg", "summary.csv")],
    [D + "02", "analytical", "LM16", "Ordinal dominance (Cliff's delta, Brunner–Munzel), used again unchanged, middle against the ends: is a superior's referral the middle's door along level — and along company size?",
     LM16C, "IS03:Q4_1; IS03:Q4_2; IS03:Q4_3; IS03:Q4_4",
     "method candidate LM16 on engine-valid IS03 combinations: non-overlapping groups pooled within one item (R01, R06), all n >= 25 (R05); BH across 8; Cochran–Armitage departure from linear trend as companion (R15 checked)",
     "run", "Named on 2026-12-31 (PT118 rotated): the inverted U of the superior's referral along level was read from shares. On the whole answer, is the middle above the ends — and does the same peak appear in mid-sized companies?",
     "Access", "Level: middle director + vice president 193 against manager + C-level 126; size: 5,000–19,999 employees 94 against 1,000–4,999 + 20,000+ 225", REF,
     "The vendor's persona key (title) and account size, read on the door others hold", "Cliff's delta (middle vs ends), Brunner–Munzel p, BH across 8; departure from a linear trend in 'Frequently'",
     "Whether 'get the boss to refer you' is a door that belongs to one layer of the hierarchy or to every company",
     "rotation", "role level (middle ↔ ends) and company size (named in advance), at the door others hold",
     "Go through the boss: a superior's referral opens doors below (lexicon L07 warm intro; referral)",
     "Middle and ends are pooled groups; delta uses reconstructed counts; the size rotation is a null reading (it cannot show sameness); groups, not people (R07)",
     S + "L02_lm16_the_middle_door_along_size.py", outs(D + "02", "tests.csv", "shares.csv", "middle.svg", "summary.csv")],
    [D + "03", "analytical", "QL02", "Critical incidents read by centrality, used again unchanged, rotated to the SERVQUAL lens: which service dimension an account of the best or worst turns on",
     QL02S, "QL02:CODE:servqual",
     "valid (valid.csv): written codes only; each answer compared only with itself (exact Poisson-binomial null of a random centre among its k codes); codes with >= 5 multi-code answers; BH across 8; never joined to survey shares (R08)",
     "run", "Named on 2026-12-31 (PT119 rotated): is reliability — keeping promises, solving — named in accounts of the best vendor but seldom their centre, as 'solves my problem' is on the behaviour lens?",
     "Relationship (written: best, worst)", "Codable best (48) and worst (29) answers with two or more SERVQUAL codes", WRITTEN,
     "The vendor's service model (identity) read against the decision-maker's own emphasis (inversion)", "Observed vs expected centres (exact Poisson-binomial); ratio; BH across 8",
     "Whether the dimension a vendor's service model puts first is what a customer's account of the best is about",
     "rotation", "coding lens (behaviour → SERVQUAL), mention ↔ centre of the account, best and worst (named in advance)",
     "Reliability — doing what was promised — is what customers value most (SERVQUAL; lexicon L03 value proposition)",
     "Few multi-dimension answers (threshold 5, set after seeing the layer's size); the centre is a coder's judgement (INFERRED); written answers only (R08)",
     S + "L03_ql02_servqual_centre.py", outs(D + "03", "codes.csv", "centrality.svg", "summary.csv")],
    [D + "04", "analytical", "IS04", "Chi-square test of homogeneity (2 × 2, Fisher's exact beside it): does the public sector more often hold a purchase limit?",
     IS04C, "IS04:Q20_PurchaseLimit",
     "valid (valid.csv, with condition): one item, two readings inside it (R01); public sector (26) against the other five industries n >= 25 pooled within the item (R06, R05); media (14) shown only; chi-square only where every expected count >= 5, Fisher always (R15)",
     "run", "Named on 2026-12-31 (PT107 translated along the budget line): the public sector's one reading that survives correction is money (spend with strategic providers). Does it also more often hold a purchase limit?",
     "Case", "Public sector 26 against the other five industries n >= 25 (279); media, entertainment and leisure 14 shown only", LIMIT,
     "The vendor's vertical key (identity), moved from service to the budget line (translation)", "Shares with Wilson intervals; 2 × 2 chi-square where R15 allows; Fisher exact (one-sided for the prediction)",
     "Whether an industry play for the public sector should expect a customer bound by limits — or the same budget rules as everyone else",
     "translation", "industry (public sector ↔ the rest), from service readings to the purchase limit (named in advance)",
     "The public sector is a different, harder customer with tighter budgets (lexicon L01 target account; L22 economic buyer)",
     "Public sector n 26 (wide interval); 'Don't know' left out; the six-industry test was run on 2026-12-28; groups, not people (R07)",
     S + "L04_is04_public_sector_purchase_limit.py", outs(D + "04", "groups.csv", "tests.csv", "limit.svg", "summary.csv")],
    [D + "05", "holistic", "LM06", "Cochran–Armitage test for trend, used again, on a group-level response-style reading: are the favourable answers more emphatic further along every ordered line?",
     STYLE, "DS03 combinations of 43 items (listed in the data file)",
     "method candidate LM06 on engine-valid DS03 combinations: a ratio inside one item and one format only (R01); groups inside each line do not overlap (R06), groups n >= 25 only (R05); BH across 202 reported tests; R15 (exact test up to four groups; five-group line below R15 shown, not tested)",
     "run", "PT116 reads the most-met customers as louder, not different. Inside each item, among those on the favourable side, does the strongest answer's share rise along contact — and along the other lines a vendor segments by?",
     "Access; Agree; Vision; Case", "43 items × five ordered lines (level 4, employees 3, revenue 4 bands n >= 25, contact 3, sells-to 5)", GRIDS,
     "Every segment key at once (rotation), on how strongly the favourable half answers", "Conditional Cochran–Armitage z per item × line (x = top box, n = top two); BH across 202; sign counts per line",
     "Whether 'our most engaged customers feel more strongly' is a fact about contact or a way some customers answer any survey",
     "rotation; identity", "every ordered line (level, employees, revenue, contact, sells-to), across the rating grids of four gates",
     "Our most engaged customers feel more strongly (lexicon L14 partnership; L26 win/loss)",
     "A group-level proxy: it cannot show that any person answers in a style (SM05 needs each person's answers); conditional counts are small for some items; groups, not people (R07)",
     S + "L05_lm06_louder_on_every_line.py", outs(D + "05", "tests.csv", "lines.csv", "style.svg", "summary.csv")],
    [D + "06", "holistic", "LM44", "Audit of predictions fixed before results (new): across four runs, which of the lab's own predictions held — sameness or difference?",
     AUDIT, "(method candidate LM44 on the lab's own evidence; no inventory combination)",
     "method candidate LM44 (E7, new today): reads only earlier runs' committed summary files (inputs/, checksummed); units, exclusions and kinds stated in the script; kinds authored after the rows were seen (exploratory); changes no status by itself",
     "run", "A lab that reads 'no difference' as a finding should know whether its 'held' predictions lean on tests that cannot fail. Which of the 44 verdicts of 2026-12-28 to -31 held, by kind and by when they were fixed?",
     "all (cross-run)", "44 verdict rows (one excluded as taken after results) from 26 summary files, 2026-12-28 to 2026-12-31", "Prediction verdicts (held / not held / direction only) × kind (sameness, difference) × timing (day before, same day)",
     "The lab's own vantage, turned on its predictions (cross-run)", "Held share with Jeffreys 95% interval; Fisher's exact test (two-sided) by kind and by timing",
     "Which readings about the customer could have failed and did not — and which could not fail",
     "inversion; translation", "the lab's runs: prediction ↔ verdict, sameness ↔ difference, day before ↔ same day (cross-run)",
     "(not applicable — the lab's own synthesis)",
     "Rows share runs, data and authors (descriptive, not independent replications); kinds authored after the rows were seen (INFERRED); four runs only; about the lab, not about decision-makers",
     S + "L06_lm44_which_predictions_hold.py", outs(D + "06", "predictions.csv", "table.csv", "audit.svg", "summary.csv")],
    [D + "07", "analytical", "IS03", "Two-proportion tests with the equivalence test beside them, the vendor-as-customer inversion rotated from the door to what differentiates (Q13)",
     IS03C, "IS03:Q13_1 … IS03:Q13_9 (listed in the data file)",
     "valid (valid.csv, with condition): one item and cut at a time (R01); insiders and others do not overlap (R06), both n >= 25 (R05); sells-to groups summed within one item; BH across 18; TOST margin ±0.10 stated before results",
     "run", "Decision-makers whose companies sell to businesses write vendor positioning at work. Do they call the same things 'a differentiator' as everyone else — or discount the vendor-side claims?",
     "Vision", "Insiders (sells mostly or exclusively to businesses, 108) vs others (211)", Q13,
     "The vendor as customer (inversion), rotated from the door to what sets a vendor apart", "z test per reading (BH across 18); TOST at ±0.10 (90% CI); class per reading",
     "Whether customers who sell for a living read a vendor's claimed differentiators differently",
     "inversion; rotation", "the decision-maker's company as a vendor (sells to businesses) ↔ as a customer, at what differentiates (rotated from the door)",
     "Business buyers who sell themselves see through positioning claims (lexicon L03 value proposition; L02 messaging)",
     "Equivalence is easiest near the ceiling ('important at all'); insiders pooled from two groups; groups, not people (R07)",
     S + "L07_is03_the_vendor_as_customer_on_differentiators.py", outs(D + "07", "readings.csv", "differentiators.svg", "summary.csv")],
    [D + "08", "analytical", "LM43", "Jonckheere–Terpstra test for an ordered alternative (new), translated along the gates on the vendor's deal-size key (company revenue)",
     JT, "IS04 combinations of 48 items (listed in the data file)",
     "method candidate LM43 (E7, new today) on engine-valid IS04 combinations (the same item × non-overlapping groups table): one item at a time (R01); revenue bands do not overlap (R06); four bands n >= 25, four smaller bands never tested (R05); BH across 48",
     "run", "Vendors tier accounts by revenue and script each tier. As the decision-maker's company gets larger, does the whole answer shift in one direction — at the door, in the room, at the case?",
     "Baseline; Access; Agree; Vision; Case", "Four revenue bands n >= 25 ($750m–$999.9m 31; $1bn–$4.9bn 79; $5bn–$9.9bn 37; $10bn+ 117)", ALLORD,
     "The vendor's account tier (identity), read along the gates (translation)", "Jonckheere–Terpstra z (mid-ranks, tie-corrected variance); tau; BH across 48",
     "Whether the enterprise customer a vendor staffs for is a different customer at the door, in the room or at the case",
     "identity; translation", "company revenue (the vendor's deal-size key), along the gates Baseline → Access → Agree → Vision → Case",
     "Bigger accounts are harder to reach and buy differently (lexicon L01 target account)",
     "The smaller bands (under $750m, n 8–24) are left out, so the line starts at $750m; normal approximation with ties; groups, not people (R07)",
     S + "L08_lm43_deal_size_along_the_gates.py", outs(D + "08", "items.csv", "gates.csv", "revenue.svg", "summary.csv")],
    [D + "09", "analytical", "BY03", "Partial pooling across the five sells-to groups, translated from the door (why a meeting was taken) to the exit (why a purchase was pulled back)",
     BY03C, "BY03:Q7_1+Q7_2+Q7_3+Q7_4+Q7_5+Q7_6+Q7_7+Q7_8; BY03:Q15_1+Q15_2+Q15_3+Q15_4+Q15_5+Q15_6+Q15_7+Q15_8",
     "valid (valid.csv, with condition R07): one item per reading (R01); sells-to groups do not overlap (R06), all n >= 25 (R05); heterogeneity Q, BH across 13",
     "run", "Do decision-makers whose companies are business vendors take meetings and walk away for other reasons than those whose companies sell to consumers — once sampling noise is taken out?",
     "Access; Case", "Five sells-to groups (28, 71, 112, 64, 44)", Q7Q15,
     "The vendor as customer (inversion), along the line from consumer sellers to business sellers", "DerSimonian–Laird τ² and shrinkage per reading; Q test, BH across 13; Spearman along the line (descriptive)",
     "Whether a vendor's own experience as a buyer tells it why its customers open the door and why they leave",
     "inversion; translation", "what the decision-maker's company sells to (consumers → businesses), the door (Q7) → the exit (Q15)",
     "We know how buyers think because we are buyers too (lexicon L05 prospecting; L26 win/loss)",
     "Five groups (two below 50); several-answer shares; Spearman over five points is descriptive only; groups, not people (R07)",
     S + "L09_by03_vendors_as_customers_door_and_exit.py", outs(D + "09", "pooling.csv", "cells.csv", "sellsto.svg", "summary.csv")],
    [D + "10", "holistic", "LM04", "Conceptually ordered meta-matrix across outputs (cross-case display), updated with today's cells",
     MILES, "(method candidate LM04, unchanged since 2026-12-04; cross-run)",
     "method candidate LM04 (E7): status rule fixed 2026-12-04 and unchanged; earlier cells read unchanged from the 2026-12-31 meta-matrix (checksum in inputs/inputs_manifest.csv); roles of today's cells authored before status is computed",
     "run", "After today's cells, which readings recur from another vantage point on other questions, which met a contrast — above all in the readings named in advance — and which are new?",
     "all (cross-run)", "Every pattern and every evidence cell 2026-12-03 to today", "Patterns × outputs (roles: supports, robustness, mirror, colour, contrasts)",
     "The lab's readings across thirty runs", "Status per pattern by the fixed rule; tested flag reported beside status",
     "Which readings about the customer survive a change of vantage",
     "translation; rotation; inversion; mirror; identity", "every operation and line used so far (cross-run)",
     "(not applicable — the lab's own synthesis)",
     "Roles are authored (INFERRED); recurrence counts vantages, not people; a pattern stays INFERRED until Scott accepts it",
     S + "L10_lm04_pattern_update.py", outs(D + "10", "meta_matrix.csv", "meta_matrix.svg", "summary.csv")],
    ["P20270101-01", "proposal_only", "CM04", "Correlation across groups between why a meeting was accepted (Q7) and why a purchase was pulled back (Q15): the door-opener against the closer (carried from P20261231-01)",
     ROB, "—", "not expressible (engine gap): valid.csv pairs CM04 only among Q3, Q4, Q8, Q11, Q12, Q13, Q14, Q18 and Q19 — no several-answer Q7 or Q15 option is paired with another question",
     "proposal_only", "Do the kinds of decision-maker who take meetings for their own need walk away for internal reasons, and those moved by the salesperson's conversation walk away to a competitor? L20270101-09 read Q7 and Q15 along one line only.",
     "Access → Case", "—", "—", "—", "—", "—", "translation", "—", "—", "Pairing the Q7 and Q15 options under CM04 in the engine would let it run; it would describe groups only (R07)", "", ""],
    ["P20270101-02", "proposal_only", "IS05", "McNemar test of the primary-contact role, paired by respondent (carried from P20261231-02)",
     "McNemar, Q. (1947). Psychometrika 12, 153–157 (register IS05)", "—", "not expressible (engine gap, carried from P20261208-01): the contact-role extraction (05_open_ended/index/contact_roles.csv, Phase 5 M12) is not a field of 06_visualization/inventory/data_register.csv",
     "proposal_only", "Is the best contact an account manager and the worst a salesperson? Extracted but not registered.",
     "Relationship (written)", "—", "—", "—", "—", "—", "mirror", "—", "—", "Adding the contact-role field to the data register would let the engine pass it", "", ""],
    ["P20270101-03", "proposal_only", "LM40", "Overlap of the vendors named in best and in worst accounts, with a hypergeometric null (carried from P20261231-03)",
     "Jaccard, P. (1912). New Phytologist 11(2), 37–50; Agrawal, R., Imieliński, T., & Swami, A. (1993). Proceedings of the 1993 ACM SIGMOD Conference, 207–216", "—",
     "not expressible (engine gap): the vendor names extracted in Phase 5 (05_open_ended/index/vendor_mentions.csv, M12) are not a field of 06_visualization/inventory/data_register.csv",
     "proposal_only", "Are a person's best and worst written about different vendors — or do the same vendor names appear among the best and the worst?",
     "Relationship (written)", "—", "—", "—", "—", "—", "mirror; inversion", "—", "—", "Adding the vendor-mention field to the data register would let the engine pass it; names are kept unmasked by Scott's decision (D5-4)", "", ""],
    ["P20270101-04", "proposal_only", "QL04", "Joint display of the room from the decision-maker's side: what makes a meeting valuable (Q11) beside what salespeople arrive with (Q8), joined by concept (lead named on 2026-12-31 for PT01)",
     "Register QL04 (joint display; Guetterman, T. C., Fetters, M. D., & Creswell, J. W. 2015. Annals of Family Medicine 13(6), 554–561)", "—",
     "not expressible without an authored join: no entry of the asymmetry lexicon cites both a Q11 option and a Q8 item (Q11_2 → L15, Q11_4 → L13, Q11_6 → L12; Q8_3, Q8_5 → L11, Q8_4 → L02), and the P6.S11 concept-link file is not on main — a pairing written today would be assembled after seeing the items",
     "proposal_only", "PT01 (the room is organised around the vendor) has the most looks without a contrast. Would the room read from the valued side (Q11) contradict it? Side by side by concept only, never subtracted (R01, R08).",
     "Agree", "—", "—", "—", "—", "—", "mirror; inversion", "—", "—", "Merging the P6.S11 concept-link file (or a lexicon entry citing both Q11 and Q8) would let the joint display run", "", ""],
]

REUSE = {"LM04": ("L20270101-10", "used again unchanged by"), "LM06": ("L20270101-05", "used again, as a group-level response-style reading (top box among top two), by"),
         "LM16": ("L20270101-02", "used again unchanged, middle against ends, by"), "LM29": ("L20270101-07", "used again unchanged as a companion, on Q13, by")}
NEW = [
    {"method_id": "LM43", "discipline": "Nonparametric inference (ordered alternatives)",
     "method": "Jonckheere–Terpstra test for an ordered alternative across ordered published groups on an ordinal answer",
     "question": "Along an ordered line of non-overlapping groups, do answers further along the line tend to sit higher on an ordered scale — using the whole answer, not one cut?",
     "arity": "one item × k ordered groups", "formats": "one-answer or grid item, ordinal or binned scale (reconstructed counts)", "min_level": "ordinal", "needs_partition": "yes (ordered, exclusive)",
     "operation": "identity; translate (item by item along the gates)", "needs_respondent_level": "no",
     "output": "Per item: J, its null mean and tie-corrected variance, z and two-sided p (normal approximation), tau = (J − E) / E; BH across items; the direction printed as the option the answers move toward",
     "caveat": "Counts reconstructed as share × base; the test is for a monotone shift, blind to curvature; groups below n = 25 are left out, so the line may start part-way; groups, not people (R07)",
     "citation": JT,
     "prerequisites_testable": "(1) an item × group combination in valid.csv (IS04 family) on an ordinal or binned scale; (2) an ordered exclusive dimension with >= 3 groups of n >= 25; (3) substantive options only, in the source's order; (4) every item of the fixed set reported and corrected together (BH); (5) no role level or stakeholder type on any respondent",
     "origin": "new (analysis lab)", "proposed_on": DATE, "first_used_by": D + "08", "status": "candidate — not in method_register.csv; for Scott"},
    {"method_id": "LM44", "discipline": "Meta-research (replication and preregistration audit), applied to the lab's evidence",
     "method": "Audit of predictions fixed before results: held share with Jeffreys intervals and Fisher's exact test by kind of prediction and by when it was fixed",
     "question": "Of the predictions the lab fixed before results, how many held — and do predictions of sameness hold more easily than predictions of difference?",
     "arity": "verdict rows × runs (cross-run)", "formats": "earlier runs' summary files", "min_level": "binary (held / not)", "needs_partition": "no",
     "operation": "invert (prediction ↔ verdict); translate (along the runs)", "needs_respondent_level": "no",
     "output": "Per group (kind, sameness test, timing, run): n, held, direction only, held share and Jeffreys 95% interval; Fisher's exact test by kind and by timing; every verdict row with its authored kind",
     "caveat": "Rows share runs, data and authors, so the tests describe the lab's record rather than independent replications; kinds are authored (INFERRED); about the lab, not about decision-makers",
     "citation": AUDIT,
     "prerequisites_testable": "(1) earlier runs' summary files with verdict rows, snapshotted and checksummed in inputs/; (2) unit, exclusions and timing rule stated in the script; (3) kinds authored per row and written to the data file; (4) the current run's own predictions excluded; (5) no status changed by the result alone",
     "origin": "new (analysis lab)", "proposed_on": DATE, "first_used_by": D + "06", "status": "candidate — not in method_register.csv; for Scott"},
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
