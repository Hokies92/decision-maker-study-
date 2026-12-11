#!/usr/bin/env python3
"""write_analyses.py — the authored catalogue of the 2026-12-10 run: one row per analysis (and per proposal_only item), with
Scott's five-part frame (scope, items compared, vantage point, scale, stakes for the customer), the operation and the line of
demarcation. Text here is authored, not computed: it holds no result numbers (those live in each output's data file and are
read by build_report.py). Question wording quoted VERBATIM from 01_instrument_reconstruction/question_map.csv.
Also appends today's new method candidate (LM12) to exploration/lab/method_candidates.csv if it is not there yet, and notes the
unchanged re-use of LM04 and LM06. Structure carried from the 2026-12-09 run (commit a7a86ef).
Usage: python3 -I exploration/lab/runs/2026-12-10/scripts/write_analyses.py
"""
import csv
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
ROOT = Path(__file__).resolve().parents[5]
DATE = "2026-12-10"
S = f"exploration/lab/runs/{DATE}/scripts/"
O = f"exploration/lab/runs/{DATE}/outputs/"
F = ["output_id", "lane", "method_id", "method", "citation", "combo_id", "rule_check", "status", "question", "gate", "scope", "items_compared",
     "vantage_point", "scale", "stakes_for_customer", "operation", "line_of_demarcation", "vendor_view_INFERRED", "limits", "script", "outputs"]
WRITTEN = ("Q21 'What most differentiates a vendor/supplier from their competition?'; Q22/Q23 'Thinking about all of your vendors/suppliers, which 3 companies have sales teams "
           "you find MOST / LEAST effective and please share your thoughts on why'; Q24/Q25 'Thinking about your BEST / WORST vendor/supplier relationships, who is your primary "
           "point of contact…and why?' (VERBATIM, abridged)")
G39 = "All 319 and 39 groups (n >= 25) of 11 non-overlapping dimensions"
Q13 = "Q13 'How important and differentiating are the following for a meeting with a vendor sales person?' (VERBATIM)"


def outs(oid, *names):
    return "; ".join(O + f"{oid}_{n}" for n in names)


ROWS = [
    ["L20261210-01", "analytical", "DS03", "Top-box and top-two-box share",
     "Dillman, D. A., Smyth, J. D., & Christian, L. M. (2014). Internet, Phone, Mail, and Mixed-Mode Surveys (4th ed.). Wiley",
     "; ".join(f"DS03:Q13_{i}" for i in range(1, 10)), "valid (valid.csv); both cut-points reported; items of one question share stem, scale and base (R11), ranked within a group only, separated only beyond the worst-case SE; groups side by side, not tested", "run",
     "Is a meeting that refuses the performance — 'structured as a conversation, not a PowerPoint presentation' — something that sets a vendor apart, or only something expected? Where does it rank among nine meeting qualities, for all 319 and in every kind of decision-maker?",
     "Vision", G39,
     Q13 + ": Q13_1 'Is structured as a conversation, not a PowerPoint presentation.' against Q13_2 'Is well structured and to the point.', Q13_3 'Addresses not only their product, but my business problems.' and the six other items",
     "The decision-maker deciding what would make a vendor's meeting stand out from the others", "Share 'Important, and a differentiator' (top box) and share important at all (top two); rank within the group",
     "Whether dropping the deck is what makes a vendor different, or whether something else does",
     "inversion; mirror; rotation", "the performance refused (conversation, not PowerPoint) vs substance; differentiator vs important; every non-overlapping dimension",
     "Ditch the slides and have a conversation, and you will stand out (lexicon L12: pitch; demo; presentation)",
     "Valued side only (what would matter in a meeting), not what meetings deliver; the cut-point is a choice (both shown); groups share people across dimensions",
     S + "L01_ds03_q13_conversation_not_deck.py", outs("L20261210-01", "q13_by_group.csv", "q13_boxes.svg", "summary.csv")],
    ["L20261210-02", "analytical", "LM06 (candidate)", "Cochran–Armitage test for trend in proportions, with Armitage's partition",
     "Cochran, W. G. (1954). Some methods for strengthening the common χ² tests. Biometrics 10(4), 417–451; Armitage, P. (1955). Tests for linear trends in proportions and frequencies. Biometrics 11(3), 375–386; Benjamini, Y., & Hochberg, Y. (1995). JRSS B 57(1), 289–300",
     "; ".join(f"IS03:Q7_{i}" for i in range(1, 8)), "LM06 is a method candidate (no engine entry); each field passes IS03 in valid.csv (its prerequisite 1); one ordered, non-overlapping dimension at a time (R06); groups n >= 25 (R05); every expected count >= 5 (R15); 11 tests corrected together", "run",
     "Moving up the org chart, does the share of decision-makers who take an appointment because it came through a trusted colleague's referral rise, fall, or step at the top — and does the same referral matter differently along other ordered lines?",
     "Access", "Level — combined (manager, director, vice president, C-level; all n >= 25); company employees, revenue (groups n >= 25), contact frequency, who the company sells to",
     "Q7 'For what reasons do you to take an appointment?' (VERBATIM, several answers): Q7_4 'The appointment was made through a referral from a trusted colleague.' along each ordered line; Q7_1–Q7_7 along level",
     "The decision-maker at each level deciding whether to give a vendor an hour", "Share choosing the reason (Wilson 95%); trend z on 1 df; departure from trend on k−2 df; Benjamini–Hochberg-adjusted p",
     "Whether a vendor should expect the referral to matter more, less, or differently as it climbs toward the top",
     "translation", "role level (manager → C-level) and the other ordered lines, on accepting an appointment",
     "Get referred in at the top (lexicon L07: warm intro; referral)",
     "Self-reported reasons in general, several answers; counts reconstructed from group shares; four levels only; a trend that does not survive correction is direction only; Q7 is a different question from Q4 (behind PT24) — set beside it, never differenced",
     S + "L02_lm06_q7_referral_trend.py", outs("L20261210-02", "trend_tests.csv", "q7_by_level.csv", "q7_trend.svg", "summary.csv")],
    ["L20261210-03", "analytical", "IN02", "Divergence of a group from all respondents",
     "Kullback, S., & Leibler, R. A. (1951). On information and sufficiency. Annals of Mathematical Statistics 22, 79–86; Benjamini, Y., & Hochberg, Y. (1995). JRSS B 57(1), 289–300",
     "IN02:Q2 … IN02:Q20 (50 one-answer or grid fields; list in the data file)", "valid_with_condition (valid.csv): groups below n = 25 not used (R05); one non-overlapping dimension at a time (R06); fields shown side by side, never summed (R01); describes groups (R07)", "run",
     "Do decision-makers whose own companies sell to businesses — vendors themselves — answer about vendors differently from those whose companies sell to consumers? On which questions, and is that line any stronger than the other lines a vendor segments by?",
     "Baseline → Case", "The five groups of 'Company's own customers (B2B/B2C)' (28–112); every other usable group for reference",
     "Every one-answer or grid survey field (Q2–Q20) for each sells-to group, against all 319",
     "The decision-maker who is also, through their company, a vendor", "Kullback–Leibler divergence in bits; ratio to a null median; share of cells beyond the null 95th percentile; Benjamini–Hochberg",
     "Whether a vendor that sells to other vendors can assume they see the sale the way it does",
     "inversion; rotation", "decision-makers whose companies sell to businesses (vendors themselves) vs those selling to consumers; against every other line",
     "Customers who sell for a living understand our side (no lexicon entry; INFERRED)",
     "The null treats each group as an independent draw though it is part of all respondents (approximate); 'sells to' describes the company, not the person's own role; many cells: read the share beyond the null, not single cells",
     S + "L03_in02_sellers_on_the_receiving_end.py", outs("L20261210-03", "divergence.csv", "by_line.csv", "sellsto.svg", "summary.csv")],
    ["L20261210-04", "analytical", "EC04", "Signalling",
     "Spence, M. (1973). Job market signaling. Quarterly Journal of Economics 87(3), 355–374; Nelson, P. (1970). Information and consumer behavior. Journal of Political Economy 78(2), 311–329; Darby, M. R., & Karni, E. (1973). Free competition and the optimal amount of fraud. Journal of Law and Economics 16(1), 67–88",
     "; ".join(f"EC04:Q1_{i}" for i in range(1, 11)) + "; EC04:Q8_1; EC04:Q8_3; EC04:Q8_5", "valid (valid.csv); a lens states no quantity of its own (R12) and applies to Baseline and Agree (R13); reads Q1 and Q8 each within its own question; never subtracted or put on one axis (R01, R11); classes and links authored, INFERRED", "run",
     "Of the qualities that make a vendor a strategic provider, which could a salesperson show during the sale and which show only once the relationship runs — and for the two most chosen, how often do salespeople arrive prepared in the matching way?",
     "Baseline; Agree", G39,
     "Q1 'What qualities make a vendor a strategic, value-added provider?' (VERBATIM, several answers): Q1_1–Q1_10; beside Q8 'When you meet with a vendor sales person, in general how often are they prepared for the meeting with you in the following ways?' (VERBATIM): Q8_3 'Knowledgeable about my specific business', Q8_5 'Understands my issues and where they can help', Q8_1 'Knowledgeable about their company and products'",
     "The decision-maker judging, before buying, whether a vendor could become strategic", "Q1 share choosing (several answers); Q8 share 'Frequently'; ranks within each question",
     "Whether what a vendor puts on show in the sale is the evidence decision-makers use for the qualities they value",
     "mirror; inversion", "what can be shown in the sale vs what shows only in the relationship (Baseline) beside what salespeople arrive prepared with (Agree)",
     "Tell them we are strategic: show the capabilities (lexicon L03: value proposition; differentiation)",
     "Classes (sale vs relationship) and the concept links Q1_3 ↔ Q8_3, Q1_2 ↔ Q8_5 are authored judgements (INFERRED, for Scott); two different questions with different scales and bases are shown side by side only; several answers in Q1: shares do not add to 100%",
     S + "L04_ec04_strategic_signals.py", outs("L20261210-04", "q1_signals.csv", "links.csv", "signals.svg", "summary.csv")],
    ["L20261210-05", "analytical", "QL02", "Critical incident technique",
     "Flanagan, J. C. (1954). The critical incident technique. Psychological Bulletin 51(4), 327–358",
     "QL02:CODE:behaviour; QL02:CODE:lexicon", "valid (valid.csv); written answers only (R08); codes from Phase 5 (consistency-checked); family of codes authored, INFERRED; best and worst compared only beyond the worst-case SE; no role level or stakeholder type on any respondent", "run",
     "When decision-makers recall their best and their worst vendors, does being taught appear as an effective incident (insight, new ideas) or as an ineffective one (condescension, not listening, disrespect)?",
     "Agree (cross-gate accounts)", "Respondents with a codable answer: Q21 (abstract), best (Q22 + Q24), worst (Q23 + Q25)", WRITTEN,
     "The decision-maker remembering a vendor who taught them something — or tried to", "Share of respondents with an effective or ineffective teaching incident, by frame; shortest quotes per code (VERBATIM)",
     "Whether 'teach the customer' is received as help or as being told one does not know one's own business",
     "mirror", "best ↔ worst ↔ abstract (written): one behaviour, teaching, as effective vs ineffective incident",
     "Teach and challenge the customer (lexicon L13: insight selling; L28: educating the customer)",
     "Small counts (0–31 respondents per cell): direction, not size; the ineffective side is wider than teaching (respect and listening codes carry most of it); codes are Claude's (INFERRED), checked at P5.S06; Q13 teaching items are colour, by concept only",
     S + "L05_ql02_teaching_incidents.py", outs("L20261210-05", "incidents.csv", "quotes.csv", "teaching.svg", "summary.csv")],
    ["L20261210-06", "analytical", "MK03", "SERVQUAL dimensions",
     "Parasuraman, A., Zeithaml, V. A., & Berry, L. L. (1988). SERVQUAL: a multiple-item scale for measuring consumer perceptions of service quality. Journal of Retailing 64(1), 12–40",
     "MK03:CODE:servqual", "valid (valid.csv); a lens on written codes, not the SERVQUAL scale; written answers only (R08); two shares compared only beyond the worst-case SE", "run",
     "When decision-makers write about the sales teams they find most and least effective and about the person who carries their best and worst relationships, which service dimensions do they write in — and does the profile change with the level, or only with best vs worst?",
     "Relationship (cross-gate)", "Respondents with a codable answer to Q22, Q23, Q24, Q25", WRITTEN,
     "The decision-maker judging the vendor's organisation and, separately, its representative", "Share of respondents writing each SERVQUAL dimension; worst-case SE for each contrast",
     "Whether a vendor that coaches its people on empathy is coaching what separates good from bad",
     "rotation; mirror", "the vendor's sales team vs the person, best vs worst (written; SERVQUAL)",
     "Customer success is about empathy (lexicon L25: account manager; customer success)",
     "Rotation of L20261209-04 (same four questions, another method): robustness, not a new source; dimensions are Phase 5 codes (INFERRED, consistency-checked); Q22/Q23 name companies and Q24/Q25 a contact role, which steers what is written",
     S + "L06_mk03_servqual_team_vs_person.py", outs("L20261210-06", "servqual.csv", "contrasts.csv", "servqual.svg", "summary.csv")],
    ["L20261210-07", "holistic", "LM12 (new)", "Goodman–Kruskal tau (proportional reduction in error) with an independence null",
     "Goodman, L. A., & Kruskal, W. H. (1954). Measures of association for cross classifications. Journal of the American Statistical Association 49(268), 732–764; Agresti, A. (2013). Categorical Data Analysis (3rd ed.). Wiley, §2.4",
     "LM12 has no engine entry (candidate); eligible fields = the 50 IN02:Q… combinations of valid.csv (one-answer or grid, partition)", "candidate prerequisites (method_candidates.csv): partition fields (R03), one non-overlapping dimension at a time (R06), groups n >= 25 (R05), fields never summed (R01), null band and BH; not ecological (a cross-classification of the same people)", "run",
     "If a vendor knows a decision-maker's segment — level, function, size, revenue, region, country, industry, contact frequency, who the company sells to — how much better can it predict what that decision-maker will answer, question by question and gate by gate?",
     "Baseline → Case", "50 answer fields × 11 non-overlapping dimensions (groups n >= 25)",
     "Every one-answer or grid survey field (Q2–Q20), each against each segmentation line",
     "The decision-maker as the vendor's persona model would place them", "Goodman–Kruskal τ: share of guessing error removed by knowing the group (0–1); null band; BH",
     "How much a vendor's persona-based playbook can know about the person in front of it",
     "inversion; translation", "the vendor's segment (persona) vs the decision-maker's answer, every field × every non-overlapping dimension, gates Baseline → Case",
     "Know the persona and you know the buyer (lexicon L01: ideal customer profile; persona)",
     "Counts reconstructed from group shares; groups below 25 dropped (the covered n is in the data file); τ is computed per field and per line, never pooled; null by independent redraws; 550 cells: read the pattern, not a single cell",
     S + "L07_lm12_persona_tau.py", outs("L20261210-07", "tau.csv", "tau_by_gate.csv", "tau.svg", "summary.csv")],
    ["L20261210-08", "holistic", "CM02", "Cohort profile clustering",
     "Kaufman, L., & Rousseeuw, P. J. (1990). Finding Groups in Data. Wiley; Hubert, L., & Arabie, P. (1985). Comparing partitions. Journal of Classification 2, 193–218",
     "CM02:Q1_1+Q1_2+Q1_3+Q1_4+Q1_5+Q1_6+Q1_7+Q1_8+Q1_9+Q1_10+Q1_11; CM02:Q11_1+Q11_2+Q11_3+Q11_4+Q11_5+Q11_6+Q11_7", "valid_with_condition (valid.csv): groups n >= 25 (R05); describes published groups, not people (R07); partitions compared, never the shares across questions (R01); 'Other' left out of the profiles", "run",
     "Do decision-makers fall into types by what they value — what makes a vendor strategic, what makes a meeting valuable — beyond what sampling noise would make, and do the groups that define a strategic vendor alike also define a valuable meeting alike?",
     "Baseline; Agree", "39 groups (n >= 25) of 11 non-overlapping dimensions",
     "Q1 'What qualities make a vendor a strategic, value-added provider?' (Q1_1–Q1_10) and Q11 'What would you consider a valuable meeting with a vendor sales person?' (Q11_1–Q11_6) (VERBATIM): each a profile per group",
     "The decision-maker as one of a 'type' a vendor might tailor to", "Average-linkage clusters; mean silhouette vs a null band; adjusted Rand index between the two partitions (permutation p)",
     "Whether a vendor needs different value stories for different kinds of decision-maker",
     "translation; rotation", "types by what is valued: Baseline (Q1) → Agree (Q11), clustering vs noise",
     "Segment the message by persona (lexicon L02: messaging; personalization)",
     "Items drawn independently in the null (the within-person correlation is unknown, R04); groups share people across dimensions; same procedure as L20261204-09 (Q3, Q8, Q13) so the runs compare",
     S + "L08_cm02_valued_types.py", outs("L20261210-08", "clusters.csv", "silhouettes.csv", "clusters.svg", "summary.csv")],
    ["L20261210-09", "holistic", "DS07", "Difference between two items of the same question",
     "Agresti, A. (2013). Categorical Data Analysis (3rd ed.). Wiley",
     "DS07 item pairs of Q1, Q3__topbox, Q4__topbox, Q7, Q8__topbox, Q11, Q12__top2, Q13__differentiator, Q15, Q19__top2 (220 combinations; each checked against valid.csv in the data file)", "valid (valid.csv); within one question and one group only (R01, R11); separated only beyond the worst-case SE; many looks — not corrected for their number (stated)", "run",
     "For every pair of items that the whole sample puts in a clear order, does any segment of decision-makers see it the other way round?",
     "Baseline → Case", "220 within-question item pairs of 10 questions × 39 groups (n >= 25)",
     "Every substantive item pair within Q1, Q3, Q4, Q7, Q8, Q11, Q12, Q13, Q15, Q19 (VERBATIM wording in the data file)",
     "The decision-maker in a segment whose answers the average might hide", "Difference in points within the group; worst-case SE; reversed = opposite sign beyond 1.96 × the bound",
     "Whether a vendor's reading of 'the average customer' is wrong for any segment it sells to",
     "rotation; inversion", "the whole sample's order vs each segment's order, every within-question item pair",
     "Our customers differ by segment, so the averages mislead (lexicon L01: persona; target account)",
     "Worst-case bound per look is conservative, but 5,226 looks are not corrected together: a robust reversal is a lead; unordered pairs are not searched; groups share people across dimensions",
     S + "L09_ds07_reversal_atlas.py", outs("L20261210-09", "pairs.csv", "reversals.csv", "atlas.svg", "summary.csv")],
    ["L20261210-10", "holistic", "LM04 (candidate)", "Conceptually ordered meta-matrix across outputs (pattern update)",
     "Miles, M. B., Huberman, A. M., & Saldaña, J. (2014). Qualitative Data Analysis: A Methods Sourcebook (3rd ed.). SAGE, ch. 7–8",
     "— (cross-run; every cell reads a committed data file)", "method candidate, unchanged since 2026-12-04; status rule fixed in advance; written beside structured is colour and never counts; same-answers rule strict", "run",
     "After today's nine analyses, which readings now recur from another vantage point on other questions, which met a contrast, and which new readings are candidates?",
     "all", "All outputs of 2026-12-03 to 2026-12-10, the P6.S10 first run and Phase 5 (cells carried unchanged from L20261209-10)",
     "Every pattern × every output that bears on it", "Scott, reading the lab as a whole", "Role of each cell (supports, robustness, mirror, colour, contrasts); status by the fixed rule",
     "Which readings of the decision-maker's side hold from more than one vantage — the ones a vendor could act on first",
     "cross-run pattern search", "all operations and lines used so far",
     "—", "Statements are INFERRED; status counts outputs and questions, not effect sizes; assembly is the lab's own reading",
     S + "L10_lm04_pattern_update.py", outs("L20261210-10", "meta_matrix.csv", "meta_matrix.svg", "summary.csv")],
    # ---------------------------------------------------------------- proposal_only
    ["P20261210-01", "proposal_only", "CM04", "Correlation of two measures across groups (carried from P20261209-01)",
     "Robinson, W. S. (1950). Ecological correlations and the behavior of individuals. American Sociological Review 15(3), 351–357",
     "CM04 on Q4_4__topbox × Q7_4", "not expressible: valid.csv holds CM04 combinations for Q4 against Q8, Q12, Q13, Q18 and Q19, none against Q7 (the engine's CM04 formats exclude several-answer Q7 as the second field)", "proposal_only",
     "Do the groups that more often act on a superior's referral (Q4_4) also more often take a meeting because of a trusted colleague's referral (Q7_4)?",
     "Access", "", "", "", "", "", "translation", "two ways of asking about referrals, across groups (ecological)", "",
     "Today L20261210-02 reads Q7_4 along level on its own; the two questions still cannot be set against each other across groups without the engine entry", "", ""],
    ["P20261210-02", "proposal_only", "IN03", "Mutual information between two questions",
     "Shannon, C. E. (1948). A mathematical theory of communication. Bell System Technical Journal 27, 379–423",
     "IN03 on Q1 × Q11", "rejected by R04: every IN03 cross-question combination in rejected.csv (e.g. IN03:Q11_1+Q14) is rejected because it needs each person's answers to both questions, and the structured source holds group tables only", "proposal_only",
     "Would knowing what a decision-maker calls strategic (Q1) tell a vendor what they will call a valuable meeting (Q11)?",
     "Baseline → Agree", "", "", "", "", "", "translation", "Baseline → Agree, person by person", "",
     "L20261210-08 compares which groups fall together on the two questions instead — the group-level route the rules allow", "", ""],
    ["P20261210-03", "proposal_only", "IS05", "McNemar test of two items (carried from P20261209-02)",
     "McNemar, Q. (1947). Note on the sampling error of the difference between correlated proportions or percentages. Psychometrika 12, 153–157",
     "IS05 on Q24 × Q25 contact role, paired by respondent", "not expressible: valid.csv holds IS05 combinations for structured fields only, all rejected (R04); written fields are respondent-level but the engine has no IS05 text combination", "proposal_only",
     "Do the same decision-makers name a different kind of contact for their best and their worst relationship?",
     "Relationship (cross-gate)", "", "", "", "", "", "mirror", "best ↔ worst (written, paired by respondent)", "",
     "Gap: an engine entry for paired tests on written codes (fix/ branch to scripts/p6_build_inventory.py); L20261210-06 reads the same questions by SERVQUAL dimension instead", "", ""],
    ["P20261210-04", "proposal_only", "MK01", "Importance–performance analysis (carried from P20261209-03)",
     "Martilla, J. A., & James, J. C. (1977). Importance-performance analysis. Journal of Marketing 41(1), 77–79",
     "MK01:Q1 (valued) × Q8 (received)", "not expressible: valid.csv holds no MK01 combination (R01, R11); the 2026-12-03 review standard on valued vs received", "proposal_only",
     "Would a quadrant of what makes a vendor strategic (Q1) against how often salespeople come prepared (Q8) show where vendors over- and under-deliver?",
     "Baseline → Agree", "", "", "", "", "", "mirror", "valued vs received", "",
     "Today L20261210-04 sets Q1 beside Q8 by concept under a lens, without arithmetic — the route the rules allow", "", ""],
    ["P20261210-05", "proposal_only", "EC05", "Monetary cost of lost or stalled decisions (carried from P20261209-04)",
     "Dixon, M., & McKenna, T. (2022). The JOLT Effect. Portfolio",
     "EC05:Q15_1 … Q15_8; EC05:Q18__self_built", "needs_data (valid.csv): R09 — money figures need money data", "proposal_only",
     "What does a stalled decision cost the decision-maker and the vendor?",
     "Vision → Case", "", "", "", "", "", "translation", "Vision → Case", "",
     "Would need deal value or cost-of-delay data that this study never collected", "", ""],
]

LM12 = {"method_id": "LM12", "discipline": "Categorical data analysis (association)", "method": "Goodman–Kruskal tau (proportional reduction in error) with an independence null",
        "question": "If the group a respondent belongs to is known, what share of the error in guessing their answer does that knowledge remove?",
        "arity": "one; cohort", "formats": "one; grid (partition)", "min_level": "nominal", "needs_partition": "yes",
        "operation": "associate; rotate", "needs_respondent_level": "no",
        "output": "τ(answer | group) 0–1 per field × dimension, from the groups × options table (counts round(share × n)); null median and 95th percentile from tables redrawn under independence at each group's n; empirical p; Benjamini–Hochberg across cells",
        "caveat": "Proportional-prediction error, not modal; small τ can still hide a large difference in one small group; groups below 25 dropped (covered n stated); τ of different fields shown side by side, never pooled or differenced (R01); not ecological — the table cross-classifies two variables of the same people",
        "citation": "Goodman, L. A., & Kruskal, W. H. (1954). Measures of association for cross classifications. Journal of the American Statistical Association 49(268), 732–764; Agresti, A. (2013). Categorical Data Analysis (3rd ed.). Wiley, §2.4",
        "prerequisites_testable": "(1) the field has an IN02 combination in 06_visualization/inventory/valid.csv (one-answer or grid, partition; R03); (2) the groups are those of ONE exclusive, tabulated dimension in 01_instrument_reconstruction/cohort_dimensions.csv (R06); (3) only groups with n >= 25, at least 2 (R05); (4) counts reconstructed as round(share × n) and the covered n reported; (5) null draws seeded and reproducible; BH across all cells reported; (6) no respondent-level data",
        "origin": "new (analysis lab)", "proposed_on": DATE, "first_used_by": "L20261210-07", "status": "candidate — not in method_register.csv; for Scott"}

REUSE = {"LM04": "L20261210-10", "LM06": "L20261210-02"}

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
    if not any(r["method_id"] == LM12["method_id"] for r in rows):
        rows.append({k: LM12.get(k, "") for k in cols})
    for r in rows:
        if r["method_id"] in REUSE:
            oid = REUSE[r["method_id"]]
            base = r["status"].split(f"; used again unchanged by {oid}")[0]
            r["status"] = base + f"; used again unchanged by {oid} ({DATE})"
    with open(mc, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
