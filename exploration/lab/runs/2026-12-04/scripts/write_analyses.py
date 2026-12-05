#!/usr/bin/env python3
"""write_analyses.py — the authored catalogue of the 2026-12-04 run: one row per analysis (and per proposal_only item),
with Scott's five-part frame (scope, items compared, vantage point, scale, stakes for the customer), the operation and the
line of demarcation. Text here is authored, not computed: it holds no result numbers (those live in each output's
data file and are read by build_report.py). Question wording quoted from 01_instrument_reconstruction/question_map.csv.
Usage: python3 -I exploration/lab/runs/2026-12-04/scripts/write_analyses.py
"""
import csv
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
S = "exploration/lab/runs/2026-12-04/scripts/"
O = "exploration/lab/runs/2026-12-04/outputs/"
F = ["output_id", "lane", "method_id", "method", "citation", "combo_id", "rule_check", "status", "question", "gate", "scope", "items_compared",
     "vantage_point", "scale", "stakes_for_customer", "operation", "line_of_demarcation", "vendor_view_INFERRED", "limits", "script", "outputs"]

ROWS = [
    ["L20261204-01", "analytical", "IS04", "Chi-square test of homogeneity", "Agresti, A. (2013). Categorical Data Analysis (3rd ed.). Wiley, ch. 3; Benjamini, Y., & Hochberg, Y. (1995). JRSS B 57, 289–300; Harzing, A.-W. (2006). Response styles in cross-national survey research. International Journal of Cross Cultural Management 6(2), 243–266",
     "IS04:Q10; IS04:Q14; IS04:Q8_1 … IS04:Q8_7; IS04:Q9 (reference)", "valid_with_condition (valid.csv): R06 country groups do not overlap; R05 Canada (n 7) excluded; R15 every expected count >= 5 (Q8_1 on the pre-set fallback banding)", "run",
     "Does the one group difference the 2026-12-03 run found — meetings 'frequently valuable' by headquarters country — recur on the related measures the brief named (follow-on meetings, the typical agenda, preparation)?",
     "Agree, Vision", "France, Germany, United Kingdom (n 54 each), United States (n 150)",
     "Q10 '…how often do you accept follow-on meetings?'; Q14 '…how would you characterize their agenda…'; Q8_1–Q8_7 '…how often are they prepared for the meeting with you in the following ways?' (VERBATIM); control: Q12_1, Q12_2, Q12_4, Q12_8",
     "The decision-maker in a given home country, meeting salespeople", "Distribution of answers per country (3 bands, Q14 4 bands); chi-square, Cramér's V, BH within a family of 9 fixed in advance",
     "Whether a country effect is real enough to change how a vendor runs meetings in that country", "rotation", "headquarters country (confirmatory family, fixed before looking)",
     "We segment by size and industry; country is a sales-territory matter, not a difference in the customer's experience",
     "Counts reconstructed as round(share × n); 'country' is where the company is headquartered; group-level only; response style can be checked only by proxy (control items), not removed (needs respondent data, R04)",
     S + "L01_is04_country_replication.py", O + "L20261204-01_country_family.csv; " + O + "L20261204-01_response_style_control.csv; " + O + "L20261204-01_country_family.svg; " + O + "L20261204-01_summary.csv"],
    ["L20261204-02", "analytical", "DS03", "Top-box and top-two-box share", "Dillman, D. A., Smyth, J. D., & Christian, L. M. (2014). Internet, Phone, Mail, and Mixed-Mode Surveys (4th ed.). Wiley",
     "DS03:Q8_1 … DS03:Q8_7", "valid (valid.csv); one question, one scale, one base (R01, R11); item differences only beyond 1.96 × worst-case SE", "run",
     "How prepared are salespeople if the line is drawn where a vendor draws it ('at least occasionally') and where a decision-maker relies on it ('frequently')?",
     "Agree", "All 319; every usable group of every non-overlapping dimension (39) for the within-group check",
     "Q8_1–Q8_7 under '…how often are they prepared for the meeting with you in the following ways?' (VERBATIM)",
     "The decision-maker across the table from a salesperson", "Share Frequently; share Occasionally or Frequently; share Never or Rarely",
     "Whether the decision-maker can count on the salesperson knowing their business, or only sometimes", "mirror; inversion", "scale cut-point: frequently vs at least occasionally (vendor's threshold vs decision-maker's)",
     "Our people are prepared — nearly every customer says they are at least occasionally",
     "The cut-point is a choice (Dillman et al. 2014): both are shown; two items answered by the same people are compared with the worst-case bound, not a paired test (R04)",
     S + "L02_ds03_q8_threshold_mirror.py", O + "L20261204-02_q8_thresholds.csv; " + O + "L20261204-02_q8_gap_by_threshold.csv; " + O + "L20261204-02_q8_thresholds.svg; " + O + "L20261204-02_summary.csv"],
    ["L20261204-03", "analytical", "DS04", "Median category", "Stevens, S. S. (1946). On the theory of scales of measurement. Science 103(2684), 677–680",
     "DS04:Q3_1 … Q3_6; DS04:Q4_1 … Q4_4; DS04:Q8_1 … Q8_7; DS04:Q9; DS04:Q10; DS04:Q16", "valid (valid.csv); ordinal items, median only (R02); items of different questions shown side by side, never subtracted (R01)", "run",
     "Walking the gates from first contact to the path to value, what do decision-makers experience 'frequently', and what only 'occasionally'?",
     "Access, Agree, Vision", "All 319; median re-checked in every usable group (39)",
     "Every item on the Never / Rarely / Occasionally / Frequently scale: Q3 (likely to respond to each contact method), Q4 (initiate after referrals), Q8 (prepared), Q9 (meetings valuable), Q10 (accept follow-on), Q16 (choose a vendor who turned a vision into a clear path to value)",
     "The decision-maker moving through the gates", "Full distribution and median category; groups whose median differs",
     "Which parts of the experience a decision-maker can rely on", "translation", "gates Access → Agree → Vision",
     "Our process works stage by stage; we do each step",
     "Medians are coarse on 4 points and flip near 50% (two items flagged borderline); different stems: no arithmetic across items",
     S + "L03_ds04_frequency_median_map.py", O + "L20261204-03_frequency_medians.csv; " + O + "L20261204-03_frequency_medians.svg; " + O + "L20261204-03_summary.csv"],
    ["L20261204-04", "analytical", "DC02", "Stated importance of attributes", "Keeney, R. L., & Raiffa, H. (1976). Decisions with Multiple Objectives. Wiley",
     "DC02:Q13_1+…+Q13_9; DC02:Q19_1+Q19_2+Q19_3+Q19_5+Q19_6", "valid (valid.csv); R14 scale family importance-differentiation and importance; arithmetic only inside one item (R01)", "run",
     "Of the meeting qualities decision-makers call important, which set a vendor apart and which are only the price of entry? Which aid most helps turn a vision into a program plan?",
     "Vision, Case", "All 319",
     "Q13_1–Q13_9 'How important and differentiating are the following for a meeting with a vendor sales person?'; Q19_1–Q19_6 'How important are the following attributes for shaping a vision into a clear program plan?' (VERBATIM)",
     "The decision-maker judging what a meeting must have and what would set one vendor apart", "Q13: not important / important but not a differentiator / important and a differentiator; Q19: very important share",
     "Whether vendors invest in what merely qualifies them or in what sets them apart", "mirror", "valued: important (table stakes) vs differentiator",
     "Teaching and challenging the customer is what sets us apart",
     "Stated, not revealed importance; class rule INFERRED (exact multinomial SE); Q19 separate panel, no item separable from its neighbour",
     S + "L04_dc02_q13_table_stakes.py", O + "L20261204-04_q13_table_stakes.csv; " + O + "L20261204-04_q19_very_important.csv; " + O + "L20261204-04_q13_q19_importance.svg; " + O + "L20261204-04_summary.csv"],
    ["L20261204-05", "analytical", "DC01", "Reasons for not deciding", "Payne, J. W., Bettman, J. R., & Johnson, E. J. (1993). The Adaptive Decision Maker. Cambridge University Press; Cohen, J. (1988). Statistical Power Analysis for the Behavioral Sciences (2nd ed.). Erlbaum",
     "DC01:Q15_1 … DC01:Q15_8", "valid (valid.csv); several answers: shares never summed (R03); R05, R06 within each line; R15 every expected count >= 5", "run",
     "When an interested decision-maker walks away, does the reason change with how often they meet salespeople, with company size or with function?",
     "Vision", "Contact frequency (148, 115, 56), employees (96, 94, 129), function (160, 159)",
     "Q15_1–Q15_8 under 'Think of a situation where you were initially interested in what a vendor was talking to you about, but you changed your mind and did not make a purchase…' (VERBATIM)",
     "The decision-maker after initial interest, deciding not to buy", "Share citing each reason; Wilson intervals; chi-square per reason and line, BH over 18; detectable effect at 80% power",
     "Whether the reasons purchases die are particular to some customers or common to all", "rotation", "frequency of contact with salespeople; company employees; function — lines with no verdict yet",
     "We lose deals to competitors; heavy-contact accounts and big companies stall for different reasons",
     "Recall of one situation, not a rate; counts reconstructed; a null finding rules out only differences of about w 0.17 or more",
     S + "L05_dc01_q15_rotation.py", O + "L20261204-05_q15_shares.csv; " + O + "L20261204-05_q15_tests.csv; " + O + "L20261204-05_q15_rotation.svg; " + O + "L20261204-05_summary.csv"],
    ["L20261204-06", "analytical", "QL03", "Keyness of best vs worst accounts (here: stated vs remembered)", "Dunning, T. (1993). Computational Linguistics 19(1), 61–74; Rayson, P., Berridge, D., & Francis, B. (2004). JADT 2004, 926–936; Hardie, A. (2014). Log ratio: an informal introduction. CASS, Lancaster University",
     "QL03:Q21; QL03:Q22; QL03:Q23; QL03:Q24; QL03:Q25", "valid (valid.csv); written answers only; joined to nothing structured (R08)", "run",
     "When decision-makers say in general what sets a vendor apart, do they use the same words as when they describe their best and worst sales teams?",
     "Cross-gate", "Written answers: Q21 (stated), Q22 + Q24 (best), Q23 + Q25 (worst); non-answers dropped; vendor names and the questions' own words removed",
     "Q21 'What most differentiates a vendor/supplier from their competition?' against Q22–Q25 (VERBATIM stems in question_map.csv)",
     "The decision-maker answering in the abstract, then remembering real relationships", "Word frequency; G2 log-likelihood; log ratio",
     "Whether what customers say they value is the same thing they remember", "mirror", "stated criteria vs remembered experience (written)",
     "Ask customers what they value and you learn what wins",
     "Word counts, not meanings; Q21 invites short noun lists, which shapes word class; prompt words removed by rule",
     S + "L06_ql03_stated_vs_experienced_keyness.py", O + "L20261204-06_keyness.csv; " + O + "L20261204-06_keyness.svg; " + O + "L20261204-06_summary.csv"],
    ["L20261204-07", "analytical", "LM03 (new)", "Dictionary-based content analysis", "Stone, P. J., et al. (1966). The General Inquirer. MIT Press; Pennebaker, J. W., et al. (2015). LIWC2015. University of Texas at Austin",
     "(new — LM03 × written answers × asymmetry_lexicon.csv vendor terms)", "checked against rules.csv by hand: written only; no arithmetic against survey shares (R08); no level or stakeholder on any respondent; not yet in the engine (method candidate)", "run",
     "When decision-makers write freely, how often do they use the vendor's own vocabulary — and which of those words never appear?",
     "all", "All 1,361 written answers with content (Q21–Q25 and 'please specify')",
     "Vendor terms of lexicon L01–L28 (INFERRED in source) plus 'buyer', 'buying'",
     "The decision-maker's own words, read for the vendor's vocabulary", "Uses per 1,000 words (exact Poisson); terms ever used",
     "Whether the vendor's language describes anything the customer recognises", "inversion", "vendor vocabulary vs decision-maker vocabulary",
     "Our process vocabulary (solution, champion, business case, pipeline) is how the customer thinks about the purchase too",
     "Words, not meanings; variants INFERRED; Q21–Q25 do not ask about first contact, so absence of Access words partly reflects the questions",
     S + "L07_lm03_vendor_vocabulary.py", O + "L20261204-07_terms.csv; " + O + "L20261204-07_frames.csv; " + O + "L20261204-07_vendor_vocabulary.svg; " + O + "L20261204-07_summary.csv"],
    ["L20261204-08", "holistic", "IS06", "False discovery rate control", "Benjamini, Y., & Hochberg, Y. (1995). JRSS B 57, 289–300; Benjamini, Y., & Yekutieli, D. (2001). Annals of Statistics 29(4), 1165–1188",
     "IS06 over every IS04 Q-item combination in valid.csv × 11 non-overlapping dimensions", "valid_with_condition: R06 within each line; R05; R15 after a fixed merging rule; R07 lines overlap", "run",
     "Across the whole instrument, in which gates and along which cohort lines do groups of decision-makers answer differently at all?",
     "Baseline → Case", "50 one-answer and grid items × 11 lines (550 tests)",
     "Every one-answer and grid item from Q2 to Q20", "Every cohort line at once", "Chi-square per item × line; BH over all; detectable effect",
     "Where segmenting customers would change anything a vendor does", "translation; rotation", "every gate × every non-overlapping dimension",
     "Our personas and segments see the sales process differently",
     "Tests share items and respondents; power differs by line; several-answer items not covered (engine gap, proposal P20261204-01)",
     S + "L08_is06_difference_map.py", O + "L20261204-08_difference_map.csv; " + O + "L20261204-08_difference_rollup.csv; " + O + "L20261204-08_difference_map.svg; " + O + "L20261204-08_summary.csv"],
    ["L20261204-09", "holistic", "CM02", "Cohort profile clustering", "Kaufman, L., & Rousseeuw, P. J. (1990). Finding Groups in Data. Wiley; Rousseeuw, P. J. (1987). Journal of Computational and Applied Mathematics 20, 53–65",
     "CM02:Q3_1__top2+…+Q3_6__top2; CM02:Q8_1__topbox+…+Q8_7__topbox; CM02:Q13_1__differentiator+…+Q13_9__differentiator", "valid_with_condition (valid.csv): R07 describes groups; R05 n >= 25", "run",
     "Do the published groups of decision-makers fall into distinct types at Access, Agree and Vision — or is any grouping no more than sampling noise?",
     "Access, Agree, Vision", "39 usable groups of 11 non-overlapping dimensions",
     "Q3 likely to respond (occasionally or frequently); Q8 prepared (frequently); Q13 important and a differentiator",
     "Each published group as a profile", "Silhouette of the best clustering against 300 parametric-bootstrap redraws",
     "Whether customer 'types' exist to tailor to", "translation", "gates Access → Agree → Vision; clustering vs noise",
     "Our customers come in personas that want different things",
     "Items independent in the null (simplification); groups overlap across dimensions (R07); clusters of 2–5 groups",
     S + "L09_cm02_cluster_vs_noise.py", O + "L20261204-09_clustering_vs_noise.csv; " + O + "L20261204-09_cluster_members.csv; " + O + "L20261204-09_cluster_vs_noise.svg; " + O + "L20261204-09_summary.csv"],
    ["L20261204-10", "holistic", "LM04 (new)", "Conceptually ordered meta-matrix across outputs", "Miles, M. B., Huberman, A. M., & Saldaña, J. (2014). Qualitative Data Analysis: A Methods Sourcebook (3rd ed.). SAGE, ch. 7–8",
     "(new — LM04 over P6.S10, 2026-12-03 and today's outputs, and Phase 5 views)", "checked against rules.csv by hand: R12 no quantity of its own; R01, R08 no arithmetic across questions or answer forms; written beside structured is colour only", "run",
     "Which readings of the decision-maker's experience recur from a different vantage point or along a different line, on different questions?",
     "all", "20 outputs from four sources", "12 pattern statements (INFERRED)", "Across outputs, not inside one",
     "Cell roles; status emerging / candidate / withdrawn by a rule fixed in advance",
     "Which readings of the customer survive a change of vantage", "cross-run pattern search", "all lines used so far",
     "n/a (holistic)", "Roles are judgements stated next to each cell; patterns are INFERRED; none is a finding until Scott says so",
     S + "L10_lm04_meta_matrix.py", O + "L20261204-10_meta_matrix.csv; " + O + "L20261204-10_meta_matrix.svg; " + O + "L20261204-10_summary.csv; exploration/lab/patterns.csv"],
    ["P20261204-01", "proposal_only", "IS04", "Chi-square test of homogeneity on several-answer items", "Agresti (2013)",
     "IS04:Q7_x, Q11_x, Q15_x (each option as yes/no)", "not expressible: R10 — the register gives IS04 formats 'one;grid'; each several-answer option is a valid yes/no field for a k-group test", "proposal_only",
     "Would the difference map (L08) change if Q1, Q7, Q11 and Q15 options were included?", "Baseline, Access, Agree, Vision", "", "", "", "", "", "rotation", "every non-overlapping dimension", "",
     "Gap: register IS04 for several-answer options taken one at a time (rule change through a fix/ branch). L05 ran the equivalent by hand for Q15 under DC01", "", ""],
    ["P20261204-02", "proposal_only", "SM05", "Response-style check", "Baumgartner, H., & Steenkamp, J.-B. E. M. (2001). Journal of Marketing Research 38(2), 143–156; Harzing (2006)",
     "SM05 on Q8, Q12 by country", "not expressible: R04 — needs each person's answers across items", "proposal_only",
     "Is the country split (PT07) partly a difference in how people use answer scales?", "Agree, Vision", "", "", "", "", "", "inversion", "headquarters country", "",
     "Gap: respondent-level structured data are not held; L01 uses a group-level proxy (negatively worded control items)", "", ""],
    ["P20261204-03", "proposal_only", "—", "Analogue: the bullet holes on returning aircraft", "Wald, A. (1943), reprinted as A Method of Estimating Plane Vulnerability Based on Damage of Survivors (1980), Center for Naval Analyses CRC 432; Mangel, M., & Samaniego, F. J. (1984). JASA 79(386), 259–267",
     "(analogue — no study numbers)", "not expressible: the run's catalogue has no analogue type; GOVERNANCE §14 E5a (proposed, PR #62/#66) defines one", "proposal_only",
     "A vendor learns from the meetings it gets and the deals it closes — the planes that came back. What does it never see?", "Access", "", "", "", "", "", "inversion", "observed vs unobserved", "",
     "Pairs with PT02, PT05 and PT10: decision-makers screen out a large share of requests (Q5) and take meetings on their own need (Q7); the vendor's view is built from the survivors. Needs an analogue type before it runs", "", ""],
]


def main():
    with open(RUN / "analyses.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(F)
        for r in ROWS:
            assert len(r) == len(F), (r[0], len(r))
            w.writerow(r)


if __name__ == "__main__":
    main()
