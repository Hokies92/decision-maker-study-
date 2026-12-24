#!/usr/bin/env python3
"""write_analyses.py — the authored catalogue of the 2026-12-23 run: one row per analysis (and per proposal_only item), with Scott's
five-part frame (scope, items compared, vantage point, scale, stakes for the customer), the operation and the line of demarcation.
Text here is authored, not computed: it holds no result numbers (those live in each output's data file and are read by
build_report.py). Question wording quoted VERBATIM from 01_instrument_reconstruction/question_map.csv (abridged where marked).
One new method candidate today (LM28 Mantel test), appended to exploration/lab/method_candidates.csv with its citation and testable
prerequisites; notes the unchanged re-use of LM04, LM06 and LM24. Structure carried from the 2026-12-22 run (commit 8641d09).
Usage: python3 -I exploration/lab/runs/2026-12-23/scripts/write_analyses.py
"""
import csv
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
ROOT = Path(__file__).resolve().parents[5]
DATE = "2026-12-23"
S = f"exploration/lab/runs/{DATE}/scripts/"
O = f"exploration/lab/runs/{DATE}/outputs/"
F = ["output_id", "lane", "method_id", "method", "citation", "combo_id", "rule_check", "status", "question", "gate", "scope", "items_compared",
     "vantage_point", "scale", "stakes_for_customer", "operation", "line_of_demarcation", "vendor_view_INFERRED", "limits", "script", "outputs"]
G39 = "39 groups (n >= 25) of 11 non-overlapping dimensions"
Q15 = ("Q15 'Think of a situation where you were initially interested in what a vendor was talking to you about, but you ultimately decided to pull back…' (VERBATIM, abridged), "
       "several answers: Q15_1 'I pursued the opportunity with a different vendor.' (L24); Q15_2 'I could not envision how the value would be delivered.' (L15); Q15_3 'It became too "
       "risky of a purchase.' (L21); Q15_4 'Others internally got involved and the effort to keep the momentum became too great.' (L18); Q15_5 'I struggled to get others on board "
       "internally.' (L17); Q15_6 'I didn't have a clear path in my mind on who I'd delegate this assignment to for successful execution.' (L19)")
Q20 = ("Q20 'Do you have a purchase limit? If so, what is it?' (VERBATIM): 1 'No purchase limit'; 2 'Yes, purchase limit and I'm willing to share'; 3 'Yes, purchase limit and I'm not "
       "willing to share'; 4 'Don't know/Not applicable' (source spelling in the data file)")
Q9Q10Q16 = ("Q9 'How often would you say that your meetings with sales people are valuable…'; Q10 'Only thinking about your initial meeting with a vendor sales person, in general how "
            "often do you accept follow-on meetings?'; Q16 'How often do you choose a vendor who has worked with you to turn a vision into a clear path to value?' (VERBATIM, abridged) "
            "— Never / Rarely / Occasionally / Frequently")
TASTLE_CA = "Cochran, W. G. (1954). Some methods for strengthening the common χ² tests. Biometrics 10(4), 417–451; Armitage, P. (1955). Tests for linear trends in proportions and frequencies. Biometrics 11(3), 375–386; Benjamini, Y., & Hochberg, Y. (1995). JRSS B 57(1), 289–300"
MANTEL = ("Mantel, N. (1967). The detection of disease clustering and a generalized regression approach. Cancer Research 27(2), 209–220; Legendre, P., & Legendre, L. (2012). "
          "Numerical Ecology (3rd ed.). Elsevier, §10.5; Anderson, M. J., & ter Braak, C. J. F. (2003). Permutation tests for multi-factorial analysis of variance. J. Statist. "
          "Comput. Simul. 73(2), 85–113")
MILES = "Miles, M. B., Huberman, A. M., & Saldaña, J. (2014). Qualitative Data Analysis: A Methods Sourcebook (3rd ed.). SAGE, ch. 7–8"


def outs(oid, *names):
    return "; ".join(O + f"{oid}_{n}" for n in names)


ROWS = [
    ["L20261223-01", "analytical", "LM06", "Cochran–Armitage trend along company size, revenue and whom the company sells to: do purchases stall more often on the buying committee, the internal sale, risk or the missing owner as the customer grows?",
     TASTLE_CA, "IS03:Q15_k for k = 1 … 6 (listed in the data file)",
     "method candidate LM06, used again with its prerequisites unchanged (E7): one binary share per test across ordered, non-overlapping groups (R06), n >= 25 (R05; revenue bands below shown only); every expected count >= 5 or not reported (R15); each option's group comparison is an engine-valid IS03 combination; options never added across (R01, R03); BH across trends run",
     "run", "The vendor's account plan expects bigger customers to bring bigger buying committees, a harder internal sale, more risk and more people to hand the work to (lexicon L18, L17, L21, L19) — PT85 named these beliefs the lab's blind spot. Translated along company size, revenue and whom the customer's company sells to: does any reason a purchase stalled rise or fall?",
     "Vision", "Employees (3 bands: 96 / 94 / 129); revenue (4 bands with n >= 25; 4 below shown only); sells to (5 bands, consumers → businesses)", Q15,
     "Decision-makers ordered by the size and kind of their company", "Share selecting each reason per band; Cochran–Armitage z (1 df) and departure (k − 2 df); BH across 16 trends",
     "Whether the bigger account really does bring the bigger committee and the bigger risk the vendor plans for",
     "translation", "company size, revenue and own customers (B2C → B2B), at the stall (Vision)",
     "Enterprise deals stall on the buying committee and on risk; the bigger the account, the more stakeholders to map (lexicon L18: buying committee; stakeholder mapping; L21: risk mitigation; L17: multithreading)",
     "Counts reconstructed from rounded shares; Q15 is about one remembered situation; a null reads as 'no linear trend of a detectable size', not 'no difference'; groups, not people (R07)",
     S + "L01_lm06_stall_reasons_along_size.py", outs("L20261223-01", "trends.csv", "trends.svg", "summary.csv")],
    ["L20261223-02", "analytical", "MK02", "Satisfiers and dissatisfiers on the lexicon layer: which of the vendor's own beliefs do decision-makers write into their best accounts, which into their worst — and which never?",
     "Johnston, R. (1995). The determinants of service quality: satisfiers and dissatisfiers. International Journal of Service Industry Management 6(5), 53–71; Kano, N., Seraku, N., Takahashi, F., & Tsuji, S. (1984). Attractive quality and must-be quality. Journal of the Japanese Society for Quality Control 14(2), 39–48 (register); worst-case bound standard of Scott's review of 2026-12-03",
     "MK02:CODE:lexicon", "valid (valid.csv): written answers only, no survey share on the axis (R08); unit respondents per frame; best vs worst separated only beyond the worst-case bound; fewer than 5 respondents shown, not classified; codes INFERRED (Phase 5)",
     "run", "The lab has read the vendor's vocabulary against the survey; inverted, the vocabulary becomes the object: of the 28 vendor beliefs in the lexicon, which do decision-makers write into the accounts of their best and their worst sales teams and relationships — the six PT85 named above all?",
     "Agree → Relationship (written)", "Respondents with codable answers: best (Q22 + Q24), worst (Q23 + Q25), what differentiates (Q21, shown beside)",
     "Lexicon codes L01–L28 (asymmetry_lexicon.csv; vendor terms INFERRED) as the Phase 5 coders assigned them to Q21–Q25 answers",
     "Decision-makers remembering their best and worst vendors, in their own words", "Share of respondents per frame; best minus worst against 1.96 × worst-case SE; Kano-style class",
     "Whether the vendor's planning vocabulary names anything the customer remembers",
     "inversion; mirror", "the vendor's vocabulary ↔ the decision-maker's remembered accounts; best ↔ worst",
     "Our playbook terms — committee, champion, risk, handoff, account management, win/loss — describe what the customer goes through (lexicon L17–L27)",
     "Lexicon codes are INFERRED (Claude-coded, Phase 5); L25 is partly built into Q24 and Q25, which ask who the primary contact is; frames share respondents, hence the worst-case bound; answers, not group tables (no level or stakeholder on any respondent)",
     S + "L02_mk02_vendor_beliefs_best_worst.py", outs("L20261223-02", "lexicon.csv", "lexicon.svg", "summary.csv")],
    ["L20261223-03", "analytical", "EC03", "Transaction costs (interpretive lens) at Vision: who bears the cost of carrying the idea inside — the vendor's 'champion', or the decision-maker who struggles to get others on board?",
     "Williamson, O. E. (1985). The Economic Institutions of Capitalism. Free Press (register); Wilson, E. B. (1927). JASA 22(158), 209–212; Fréchet, M. (1951). Annales de l'Université de Lyon, Section A, 14, 53–77 (LM24)",
     "EC03:Q12_3__top2; EC03:Q15_4; EC03:Q15_5; EC03:Q15_6",
     "valid_with_condition (valid.csv, R12, R13): the lens states no quantity of its own and applies at Vision (all four fields Vision); four panels, four scales, never combined (R01); the union of Q15_4 and Q15_5 only as Fréchet bounds (LM24, unchanged; R04); groups read against themselves (R06 not engaged); n < 25 shown only (R05)",
     "run", "The vendor calls the customer its champion and expects them to carry the deal inside (lexicon L17 — the one belief the lab had never examined by id). On the decision-maker's side: how many can pass the material on easily — and how many saw a purchase stall because getting others on board, the widening circle or the missing owner became too much?",
     "Vision", f"All 319; {G39}; groups below 25 shown only", "Q12_3 'I can easily share the material with others inside my company.' (agree + strongly agree); Q15_4, Q15_5, Q15_6 (VERBATIM as in L20261223-01)",
     "The decision-maker inside their own company, after the meeting", "Shares with Wilson 95%; ranges across 39 groups; Fréchet bounds for 'Q15_4 or Q15_5'",
     "Who does the internal selling the vendor's deal depends on",
     "inversion", "the vendor's champion ↔ the decision-maker's own work inside their company (Vision)",
     "Our champion sells it inside for us; multithreading handles the committee (lexicon L17: champion; internal advocate; multithreading; L18: buying committee)",
     "The lens interprets, it does not measure (R12); Q12_3 and Q15 are different questions and scales, never compared on one axis (R01); groups, not people (R07)",
     S + "L03_ec03_carrying_it_inside.py", outs("L20261223-03", "panels.csv", "panels.svg", "summary.csv")],
    ["L20261223-04", "analytical", "QL01", "Qualitative content analysis of the written-in 'please specify' answers at Vision and Case: when the questionnaire's list runs out, what do decision-makers add — and whom do they hold responsible?",
     "Mayring, P. (2014). Qualitative Content Analysis. Klagenfurt; Krippendorff, K. (2004). Content Analysis (2nd ed.). SAGE (register)",
     "QL01:CODE:attribution; QL01:CODE:lexicon; QL01:CODE:valence",
     "valid (valid.csv): written answers only; every item < 25 answers, so counts only, nothing compared (R05); colour beside the structured options, never a test of them; no count on an axis with a survey share (R08); codes INFERRED",
     "run", "The options of Q12, Q13, Q15, Q18 and Q19 were written from the vendor's side of the table. When decision-makers wrote in their own option instead, what did they add — and did they hold the vendor or their own company responsible?",
     "Vision; Case", "52 'please specify' answers to Q12, Q13, Q15 (Vision), Q18, Q19 (Case)", "Phase 5 attribution, lexicon and valence codes on Q12_Other, Q13_Other, Q15_Other, Q18_Other, Q19_Other (texts VERBATIM in the data file)",
     "Decision-makers in their own words where the list ran out", "Answer counts per code and item; one quotation per item (longest codable answer)",
     "What the customer has to say that the vendor's list did not ask",
     "inversion", "the questionnaire's list (asked) ↔ the decision-maker's own words (structured ↔ written), at Vision and Case",
     "Our options cover the reasons customers buy or stall (lexicon L23: stalled; no decision; L20: business case)",
     "Small counts (R05); written-in answers are a self-selected few; codes INFERRED; answers, not group tables",
     S + "L04_ql01_when_the_list_runs_out.py", outs("L20261223-04", "answers.csv", "codes.csv", "codes.svg", "summary.csv")],
    ["L20261223-05", "analytical", "IS04", "Chi-square test of homogeneity: as the decision-maker's company gets bigger, does their answer on the purchase limit (Q20, Case) change — more limits, more kept back?",
     "Agresti, A. (2013). Categorical Data Analysis (3rd ed.). Wiley, ch. 3 (register); Benjamini, Y., & Hochberg, Y. (1995). JRSS B 57(1), 289–300; Cohen, J. (1988). Statistical Power Analysis for the Behavioral Sciences (2nd ed.). Erlbaum",
     "IS04:Q20_PurchaseLimit", "valid (valid.csv): groups of one non-overlapping dimension per test (R06); three readings of one question fixed before results (R01); every expected count >= 5 or not reported (R15); revenue bands below 25 shown only (R05); BH across tests run",
     "run", "The vendor qualifies on authority: find the economic buyer, learn the limit (lexicon L22). Rotated onto company size and revenue — read before by level, industry and function: does the bigger company bring more limits, and more of them kept back?",
     "Case", "Employees (3 bands); revenue (4 bands with n >= 25; 4 below shown only)", Q20,
     "Decision-makers ordered by the size of their company", "Option shares; chi-square on four options, three substantive options and limit / no limit; Cramér's V; detectable w at 80% power",
     "Whether the size of the account tells the vendor anything about the authority it qualifies on",
     "rotation", "company size and revenue, at authority (Case)",
     "At an enterprise account the economic buyer holds a bigger, known signing limit we can qualify on (lexicon L22: economic buyer; signing authority)",
     "Counts reconstructed from rounded shares; 'kept back' is the decision-maker's choice in a survey, not toward a vendor; a null reads as 'no difference of at least w'; groups, not people (R07)",
     S + "L05_is04_purchase_limit_by_size.py", outs("L20261223-05", "shares.csv", "tests.csv", "limit_by_size.svg", "summary.csv")],
    ["L20261223-06", "analytical", "IS03", "Two-proportion test between headquarters regions: do decision-makers in Europe and North America give different reasons for a purchase that stalled?",
     "Agresti, A. (2013). Categorical Data Analysis (3rd ed.). Wiley (register); Cohen, J. (1988). Statistical Power Analysis for the Behavioral Sciences (2nd ed.). Erlbaum; Benjamini, Y., & Hochberg, Y. (1995). JRSS B 57(1), 289–300",
     "IS03:Q15_k for k = 1 … 6 (listed in the data file)",
     "valid_with_condition (valid.csv): the two regions do not overlap (R06), both n >= 25 (R05); options never added across (R01, R03); BH across six reasons; countries shown, not tested",
     "run", "PT02 says the experience from Agree to Case is much the same whoever the decision-maker is; PT07 says geography is the line along which groups differ most. Rotated onto why purchases stall: Europe against North America, reason by reason.",
     "Vision", "Europe (162) vs North America (157); France, Germany, United Kingdom, United States (n >= 25) shown; Canada (7) shown only", Q15,
     "Decision-makers by where their company is headquartered", "Shares with Wilson 95%; pooled two-proportion z; Cohen's h; detectable h at 80% power",
     "Whether a vendor needs a different account plan on each side of the Atlantic once the meeting is over",
     "rotation", "headquarters geography (Europe ↔ North America), at the stall (Vision)",
     "Regional playbooks: European deals stall on different things than North American ones (lexicon L23: stalled; no decision)",
     "Counts reconstructed from rounded shares; regions differ in size mix and level mix (groups, not people, R07); a null reads as 'no difference of at least h'",
     S + "L06_is03_stall_reasons_by_region.py", outs("L20261223-06", "tests.csv", "countries.csv", "regions.svg", "summary.csv")],
    ["L20261223-07", "holistic", "NS03", "Code co-occurrence network around the person who carries the relationship: which behaviours travel together in the best and the worst relationship — and is the worst the mirror of the best?",
     "Carley, K. (1993). Coding choices for textual analysis: a comparison of content analysis and map analysis. Sociological Methodology 23, 75–126 (register); Good, P. (2005). Permutation, Parametric and Bootstrap Tests of Hypotheses (3rd ed.). Springer; Benjamini, Y., & Hochberg, Y. (1995). JRSS B 57(1), 289–300",
     "NS03:CODE:behaviour; NS03:CODE:lexicon", "valid (valid.csv): written answers only (R08); unit answers; within-respondent label-swap null (999 draws); BH across behaviours; codes INFERRED",
     "run", "PT85 found the account manager (L25) never examined by an output supporting an emerging pattern; L20261223-02 finds it the vendor belief decision-makers write about most. Its structure: when they describe the person who carries their best and their worst relationship, which behaviours go together?",
     "Relationship (written)", "Q24 (best) and Q25 (worst) answers coded L25; behaviour codes", "Behaviour codes (coding_frame.csv) within answers coded lexicon L25",
     "The person on the vendor's side whom decision-makers name as their primary contact", "Answers per behaviour; co-occurrence edges; edge-set Jaccard; best minus worst per behaviour against a within-respondent null",
     "What the person who carries the relationship must be — and fails to be — after the sale",
     "mirror", "best ↔ worst relationship, at the person who carries it (co-occurrence topology)",
     "After the sale the account manager or customer success keeps the relationship healthy (lexicon L25: account manager; customer success)",
     "Codes INFERRED; small worst network (80 answers); co-occurrence within an answer, not causation; answers, not group tables",
     S + "L07_ns03_who_carries_the_relationship.py", outs("L20261223-07", "nodes.csv", "edges.csv", "network.svg", "summary.csv")],
    ["L20261223-08", "holistic", "LM28", "Mantel test between the 39 groups' distance matrices of every pair of questions (new): when the questions sort the kinds of decision-maker into types that barely agree, do they still place the same groups near and far?",
     MANTEL, "CM02:<items of the question> for each of Q1–Q19 (profiles; listed in the data file)",
     "method candidate LM28 (new today, prerequisites in method_candidates.csv): distances computed within one question each (R01); objects the 39 published groups (R05); permutations restricted within dimension because groups of different dimensions share people (R06 spirit); BH across 171 pairs; ecological (R07)",
     "run", "PT84 reads that no segment stays a segment: the questions' partitions of the 39 groups agree barely above chance. Lead named on 2026-12-22: that may come from forcing three types on flat profiles. Read the same pairs without cutting: are the groups' distances alike from question to question even where their types are not?",
     "Baseline → Case", f"{G39}; 19 questions Q1–Q19; 171 pairs", "Every survey question Q1–Q19 as a profile of answer shares (as L20261222-07)",
     "The vendor's segment map, question by question", "Mantel r per pair with a restricted permutation null; BH; same-gate vs different-gate mean r; yesterday's ARI beside it",
     "Whether the segments the vendor plans around hold their relative positions through the journey, even if they do not form the same groups",
     "rotation", "segment types ↔ segment distances, across every pair of questions (topology)",
     "Our segments are stable: the accounts that look alike at one stage look alike at the next (lexicon L01: ideal customer profile; persona; target account)",
     "Groups overlap across dimensions and complementary groups mirror each other, so part of the shared structure is built in; the restricted null and the unweighted robustness reading address this only in part; groups, not people (R07)",
     S + "L08_lm28_mantel_distances_between_questions.py", outs("L20261223-08", "pairs.csv", "mantel.svg", "summary.csv")],
    ["L20261223-09", "holistic", "CM01", "Correspondence analysis of Q9, Q10 and Q16 stacked: one map of the 39 kinds of decision-maker from the meeting to the vendor chosen",
     "Greenacre, M. (2017). Correspondence Analysis in Practice (3rd ed.). CRC Press (register), ch. 18 (stacked tables)",
     "CM01:Q9; CM01:Q10; CM01:Q16",
     "valid (valid.csv): three one-answer questions on the same frequency scale and base (R11), stacked side by side, nothing added or subtracted across questions (R01); subsample null (lab default since 2026-12-15), questions treated as independent within a group — descriptive (R04); groups, not people (R07)",
     "run", "Each of these questions has been read alone; none has been drawn as a map, and never together. Translated along the gates in one picture: do the same kinds of decision-maker sit on the 'frequently' side from the first meeting to the vendor chosen — and which question carries the differences?",
     "Agree → Vision", f"{G39}", Q9Q10Q16,
     "The 39 kinds of decision-maker, from the meeting to the choice", "Symmetric map; principal inertia; inertia share per question; subsample null",
     "Whether the customers for whom meetings work are the customers who end up choosing the vendor who helped them see the path",
     "translation", "Agree → Vision in one map (correspondence topology of three frequency questions)",
     "A good first meeting leads to the follow-on and to the deal, for the same customers (lexicon L10: discovery call; L15: vision selling)",
     "Counts reconstructed from rounded shares; the null treats the three answers of one person as independent (p descriptive); axis 2 is carried by the rare 'never' answers; groups, not people (R07)",
     S + "L09_cm01_meeting_to_vision_map.py", outs("L20261223-09", "coords.csv", "inertia.csv", "map.svg", "summary.csv")],
    ["L20261223-10", "holistic", "LM04", "Conceptually ordered meta-matrix across outputs (cross-case display), updated with today's cells",
     MILES, "(method candidate LM04, unchanged since 2026-12-04; cross-run)",
     "method candidate LM04 (E7): status rule fixed 2026-12-04 and unchanged; earlier cells read unchanged from the 2026-12-22 meta-matrix (checksum in inputs/inputs_manifest.csv); roles of today's cells authored before status is computed",
     "run", "After today's cells, which readings recur from another vantage point on other questions, which met a contrast, and which are new?",
     "all (cross-run)", "Every pattern and every evidence cell 2026-12-03 to today", "Patterns × outputs (roles: supports, robustness, mirror, colour, contrasts)",
     "The lab's readings across twenty-one runs", "Status per pattern by the fixed rule; tested flag reported beside status",
     "Which readings about the customer survive a change of vantage",
     "translation; rotation; inversion; mirror", "every operation and line used so far (cross-run)", "(not applicable — the lab's own synthesis)",
     "Roles are authored (INFERRED); recurrence counts vantages, not people; a pattern stays INFERRED until Scott accepts it",
     S + "L10_lm04_pattern_update.py", outs("L20261223-10", "meta_matrix.csv", "meta_matrix.svg", "summary.csv")],
    # ---- proposal only
    ["P20261223-01", "proposal_only", "LM21", "Mantel–Haenszel stratified comparison: contact frequency read inside level, to see whether PT81 (weekly contact spreads answers) is carried by contact or by who meets salespeople weekly",
     "Mantel, N., & Haenszel, W. (1959). JNCI 22(4), 719–748; Breslow, N. E., & Day, N. E. (1980). IARC (method candidate LM21)",
     "—", "not expressible: the source publishes no contact-frequency × level cross groups (cohorts.csv holds only function × level crosses), so no strata exist; named as a lead on 2026-12-22",
     "proposal_only", "PT81 may be carried by who meets salespeople weekly (more C-level, more Europe-headquartered: PT19) rather than by contact itself.",
     "Baseline → Case", "—", "—", "—", "—", "—", "rotation", "—", "—", "Respondent-level data, or published contact × level tables, would allow the strata", "", ""],
    ["P20261223-02", "proposal_only", "IS05", "McNemar test of the primary-contact role, paired by respondent: is the account manager named for the best relationship and a salesperson for the worst?",
     "McNemar, Q. (1947). Psychometrika 12, 153–157 (register)",
     "—", "not expressible (engine gap, carried from P20261208-01): the contact-role extraction (05_open_ended/index/contact_roles.csv, Phase 5 M12) is not a field of 06_visualization/inventory/data_register.csv, so no IS05 or MK02 combination exists for it; today L20261223-02 and -07 read the person through the lexicon code L25 instead",
     "proposal_only", "PT85 names the account manager (L25) as a blind spot; the role each decision-maker names for their best and worst relationship is extracted but not registered.",
     "Relationship (written)", "—", "—", "—", "—", "—", "mirror", "—", "—", "Adding the contact-role field to the data register would let the engine pass it", "", ""],
    ["P20261223-03", "proposal_only", "CM04", "Correlation across groups between passing material on inside (Q12_3) and the widening circle as the reason a purchase stalled (Q15_4)",
     "Robinson, W. S. (1950). Ecological correlations and the behavior of individuals. American Sociological Review 15(3), 351–357; Agresti (2013) (register CM04)",
     "—", "not expressible: valid.csv holds no CM04 combination with a Q15 option (the several-answer pull-back reasons are not paired with any other measure); today L20261223-03 shows them as side-by-side panels instead",
     "proposal_only", "Do the kinds of decision-maker who can pass vendor material on easily stall less often on the widening circle? (ecological, R07)",
     "Vision", "—", "—", "—", "—", "—", "translation", "—", "—", "Engine gap (CM04 with Q15); would describe groups only", "", ""],
]

REUSE = {"LM04": ("L20261223-10", "used again unchanged by"), "LM06": ("L20261223-01", "used again unchanged by"), "LM24": ("L20261223-03", "used again unchanged by")}
NEW = {"method_id": "LM28", "discipline": "Multivariate statistics (numerical ecology)", "method": "Mantel test between distance matrices of the published groups, with a restricted permutation null",
       "question": "Do two questions place the same groups near and far from each other, whatever types they form?", "arity": "question pair × cohorts", "formats": "one;grid;several",
       "min_level": "nominal", "needs_partition": "no", "operation": "associate", "needs_respondent_level": "no",
       "output": "Mantel r per question pair (Pearson on the upper triangles); one-sided p from a restricted permutation null; BH across pairs",
       "caveat": "Describes groups, not people (R07); groups of different dimensions share respondents and complementary groups mirror each other, so part of the shared structure is built in; distances are computed within one question (R01) and only their structures are compared",
       "citation": MANTEL,
       "prerequisites_testable": "(1) each distance matrix computed from one question's answer shares only (R01); (2) the same objects in both matrices: the published groups with n >= 25 (R05), at least 10; (3) the profile of each question is an engine-valid CM02 combination; (4) the permutation null relabels groups only within their own dimension (groups of one dimension do not overlap, R06); (5) multiple pairs corrected together (BH)",
       "origin": "new (analysis lab)", "proposed_on": DATE, "first_used_by": "L20261223-08", "status": "candidate — not in method_register.csv; for Scott"}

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
    rows = [r for r in rows if r["method_id"] != NEW["method_id"]] + [NEW]
    for r in rows:
        if r["method_id"] in REUSE:
            oid, phrase = REUSE[r["method_id"]]
            base = r["status"].split(f"; {phrase} {oid}")[0]
            r["status"] = base + f"; {phrase} {oid} ({DATE})"
    with open(mc, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
