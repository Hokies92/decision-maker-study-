#!/usr/bin/env python3
"""write_analyses.py — the authored catalogue of the 2026-12-17 run: one row per analysis (and per proposal_only item), with Scott's
five-part frame (scope, items compared, vantage point, scale, stakes for the customer), the operation and the line of demarcation.
Text here is authored, not computed: it holds no result numbers (those live in each output's data file and are read by
build_report.py). Question wording quoted VERBATIM from 01_instrument_reconstruction/question_map.csv.
No new method candidate today; notes the unchanged re-use of LM04 in exploration/lab/method_candidates.csv. Structure carried from the
2026-12-16 run (commit b5473f4).
Usage: python3 -I exploration/lab/runs/2026-12-17/scripts/write_analyses.py
"""
import csv
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
ROOT = Path(__file__).resolve().parents[5]
DATE = "2026-12-17"
S = f"exploration/lab/runs/{DATE}/scripts/"
O = f"exploration/lab/runs/{DATE}/outputs/"
F = ["output_id", "lane", "method_id", "method", "citation", "combo_id", "rule_check", "status", "question", "gate", "scope", "items_compared",
     "vantage_point", "scale", "stakes_for_customer", "operation", "line_of_demarcation", "vendor_view_INFERRED", "limits", "script", "outputs"]
G39 = "39 groups (n >= 25) of 11 non-overlapping dimensions"
LEVELS = "Level — combined (C-level 52, Vice president 42, Director 151, Manager 74); within IT (C-level 34, Director 70, Manager 44; Vice president 12 shown only) and business (Vice president 30, Director 81, Manager 30; C-level 18 shown only)"
Q4 = "Q4 'How often do you initiate a meeting after the following types of referrals?' (VERBATIM): Q4_3 'Referral from a subordinate' and Q4_4 'Referral from a superior' — 'Frequently' (and 'Occasionally or frequently')"
Q2 = "Q2 'Does your firm generally spend more money with strategic providers than with other vendors?' (VERBATIM): 'Yes, significantly more'"
Q11 = ("Q11 'What would you consider a valuable meeting with a vendor sales person?' (VERBATIM): Q11_1 'The meeting helps me think about how to solve a business problem.' … "
       "Q11_6 'The presentation or demo was compelling.' (seven options, several answers)")
Q15 = ("Q15 'Think of a situation where you were initially interested in what a vendor was talking to you about, but you changed your mind and did not make a purchase…' (VERBATIM, abridged): "
       "Q15_1 'I pursued the opportunity with a different vendor.' … Q15_6 'I didn't have a clear path in my mind on who I'd delegate this assignment to for successful execution.' (several answers; 'Other' and 'Don’t know/Not applicable' left out)")
CASE = ("Q18 'Considering the materials that vendors typically provide you with, which of the following best describe how well those materials helps you develop convincing reasons to invest?' (did most or all of the justification ourselves); "
        "Q12_3 'I can easily share the material with others inside my company.'; Q19_6 'A clear way to make sure the initiative continuously adds value, with reporting and measurement programs factored in' (VERBATIM); "
        "written codes B-QUANTIFIES-VALUE, B-HELPS-SELL-INTERNALLY, B-PRICE and lexicon L20 in Q21–Q25 and 'please specify'")
WRITTEN = ("Q21 'What most differentiates a vendor/supplier from their competition?'; Q22/Q23 'Thinking about all of your vendors/suppliers, which 3 companies have sales teams you find MOST / LEAST effective…'; "
           "Q24/Q25 'Thinking about your BEST / WORST vendor/supplier relationships, who is your primary point of contact…and why?' (VERBATIM, abridged); 'please specify' answers")
BH = "Benjamini, Y., & Hochberg, Y. (1995). Controlling the false discovery rate. JRSS B 57(1), 289–300"
AGRESTI = "Agresti, A. (2013). Categorical Data Analysis (3rd ed.). Wiley"


def outs(oid, *names):
    return "; ".join(O + f"{oid}_{n}" for n in names)


ROWS = [
    ["L20261217-01", "analytical", "DS07", "Referral from a subordinate beside referral from a superior, inside every group (mirror across the org chart)",
     f"Agresti (2013) (register); worst-case bound for two shares of the same people (Cauchy–Schwarz; standard of Scott's review 2026-12-03); EC02 lens: Stigler, G. J. (1961). The economics of information. Journal of Political Economy 69(3), 213–225",
     "DS07:Q4_3__topbox+Q4_4__topbox; DS07:Q4_3__top2+Q4_4__top2",
     "valid (valid.csv): one stem, one scale, one base, same people (R01, R11 not engaged); robust only beyond 1.96 × worst-case SE; groups read against themselves, never against each other (R06 not engaged); n < 25 shown only (R05); EC02 lens states no quantity (R12)",
     "run", "The vendor's door-opening playbook runs top-down. Reflected across the org chart: how often does a decision-maker initiate a meeting after a referral from someone below them, against someone above — and does it flip as one moves up?",
     "Access", f"All 319; {G39}; plus the published function × level cross (IT vice president 12 and business C-level 18 shown only)", Q4,
     "Each kind of decision-maker, looking down and up its own org chart", "Share 'Frequently' (and top two) for each referral; difference within the group against 1.96 × worst-case SE",
     "Whether a referral from below — the people a vendor can reach — opens the decision-maker's door at all", "mirror; rotation",
     "org chart (below ↔ above), across every segment key", "Sell top-down: the executive's word opens every door (lexicon L07: warm intro; referral)",
     "Same people answer both items (worst-case bound, conservative); counts are shares of each group; the question names the referrer's position, not who the vendor reached first",
     S + "L01_ds07_referral_up_down.py", outs("L20261217-01", "pairs.csv", "mirror.svg", "summary.csv")],
    ["L20261217-02", "analytical", "BY02", "Probability one segment's firms concentrate spending with strategic providers more than another's (Q2, Baseline)",
     "Gelman, A., Carlin, J. B., Stern, H. S., Dunson, D. B., Vehtari, A., & Rubin, D. B. (2013). Bayesian Data Analysis (3rd ed.). CRC Press, ch. 2",
     "BY02:Q2; DS03:Q2", "valid_with_condition (valid.csv): pairs only within one non-overlapping dimension (R06); n >= 25 (R05); measure (top box) fixed before results; decisive pairs read as a count against 5% by chance",
     "run", "The vendor's promise taken at its word — become strategic and the wallet follows. Is the firm that spends 'significantly more' with strategic providers a segment the vendor can target, or the same everywhere?",
     "Baseline", f"All 319; {G39}; plus the function × level cross", Q2, "The decision-maker as the vendor segments them, saying where their firm's money goes",
     "Share 'Yes, significantly more' with Beta(1, 1) posterior intervals; P(A > B) for every within-dimension pair; decisive at >= 0.975 or <= 0.025",
     "Whether 'strategic provider' status is earned by the vendor or carried by the decision-maker's own habits", "identity; rotation",
     "every segment key of the vendor's map, at the Baseline gate", "Become strategic and earn share of wallet; target the accounts that consolidate (lexicon L04: share of wallet; account expansion)",
     "Counts reconstructed; 57 pairs, ~3 decisive by chance; Q2 is the firm's spending as the decision-maker reports it; direction between contact and spend unknown (R07)",
     S + "L02_by02_wallet_by_segment.py", outs("L20261217-02", "groups.csv", "pairs.csv", "wallet.svg", "summary.csv")],
    ["L20261217-03", "analytical", "QL04", "Joint display at the Case gate: price and the case in decision-makers' words, beside the structured Case questions — by concept only",
     "Fetters, M. D., Curry, L. A., & Creswell, J. W. (2013). Health Services Research 48(6), 2134–2156; Farmer, T., Robinson, K., Elliott, S. J., & Eyles, J. (2006). Qualitative Health Research 16(3), 377–394",
     "QL04:CODE:behaviour+Q18__self_built; QL04:CODE:behaviour+Q12_3__top2; QL04:CODE:behaviour+CODE:lexicon+Q19_6__top2",
     "valid (valid.csv): joined by concept, never by respondent; survey shares and written counts on separate axes, never differenced (R08); price row has no structured item (written side only; no combination needed); judgements INFERRED, authored after both columns were seen",
     "run", "Decision-makers write about price at the Case gate; the structured Case questions never ask about it. Concept by concept: where do the two sources agree, where does one expand the other, where is one silent?",
     "Case", "All 319 (structured); respondents with a codable written answer, by frame (differentiator 289, best 160, worst 138), and 'please specify' answers", CASE,
     "The business case from the decision-maker's two voices: what they ticked and what they wrote", "Structured share (Wilson 95%) beside written respondents by frame and polarity; Farmer's convergence categories",
     "Whether the vendor's case work is what decision-makers need at the case, or price is", "mirror; inversion",
     "structured ↔ written, at the Case gate", "Win the case with ROI and a business case (lexicon L20: business case; ROI calculator; value engineering)",
     "Concept links authored (INFERRED); codes are Phase 5 (INFERRED); judgements are interpretation; the price row joins nothing",
     S + "L03_ql04_case_joint_display.py", outs("L20261217-03", "joint.csv", "quotes.csv", "joint.svg", "summary.csv")],
    ["L20261217-04", "analytical", "IS03", "What makes a meeting valuable (Q11) by role level — translated from why decision-makers meet (Q7)",
     f"Newcombe, R. G. (1998). Statistics in Medicine 17, 873–890 (register); {AGRESTI}, §2.4; Wilson, E. B. (1927). JASA 22(158), 209–212; {BH}",
     "IS03:Q11_1 … Q11_6; DS02:Q11_1 … Q11_7",
     "valid (valid.csv): non-overlapping level groups within one dimension (R06); n >= 25 (R05); R15 per test; BH over all tests; options never added (R03); design carried unchanged from L20261216-01",
     "run", "Yesterday the reasons to take a meeting did not differ by level. One gate along: does the verdict on what makes a meeting valuable differ — does the top judge a meeting by different things?",
     "Agree", LEVELS, Q11, "Each level of decision-maker, saying what makes a meeting worth it", "Share per option with Wilson intervals; two-proportion z between levels with BH",
     "Whether 'tailor the pitch to the executive' changes what makes the meeting valuable", "translation; rotation",
     "role level: Access (Q7, 2026-12-16) → Agree (Q11)", "Executives want a different meeting: strategy for the top, demos for the bottom (lexicon L12: pitch; demo; presentation)",
     "Several answers: shares overlap; counts reconstructed; business C-level (18) and IT vice presidents (12) shown only",
     S + "L04_is03_valuable_meeting_by_level.py", outs("L20261217-04", "shares.csv", "tests.csv", "levels.svg", "summary.csv")],
    ["L20261217-05", "analytical", "IN01", "Entropy inside the vendor's segments against random groups of the same size: does the segment make the answer predictable?",
     "Shannon, C. E. (1948). Bell System Technical Journal 27, 379–423; Cover, T. M., & Thomas, J. A. (2006). Elements of Information Theory (2nd ed.). Wiley",
     "IN01:Q2 … IN01:Q20_PurchaseLimit (50 one-answer or grid questions; listed in the data file)",
     "valid (valid.csv): one group × one question per cell, nothing added across questions (R01); n >= 25 (R05); subsample null fixed before results (999 draws without replacement from the 319); read as a count against 5%",
     "run", "A persona promises that people in one segment answer alike. Inside each segment, are the answers less spread out than inside a random group of the same size?",
     "Baseline → Case", G39, "50 one-answer or grid questions Q2–Q20 (VERBATIM wording in 01_instrument_reconstruction/question_map.csv); screener items left out because they define the segments",
     "The vendor's segment, asked whether it predicts what a decision-maker will say", "Normalised Shannon entropy; p against 999 subsample draws; count of cells more uniform / more spread out than chance, by key and by gate",
     "Whether a persona tells a salesperson anything about the person in front of them", "inversion; rotation",
     "every segment key of the vendor's map × every gate", "Personas predict what a customer will want (lexicon L01: ideal customer profile; persona)",
     "Counts reconstructed; groups share respondents across dimensions (R07); cells within a group are not independent, so the count is descriptive",
     S + "L05_in01_segment_predictability.py", outs("L20261217-05", "cells.csv", "by_dimension.csv", "entropy.svg", "summary.csv")],
    ["L20261217-06", "holistic", "NS03", "Code co-occurrence network, rotated around price: what decision-makers name together with price, and where price sits in the whole network",
     "Carley, K. (1993). Sociological Methodology 23, 75–126 (register); Borgatti, S. P., Everett, M. G., & Johnson, J. C. (2013). Analyzing Social Networks. SAGE; Freeman, L. C. (1977). Sociometry 40(1), 35–41; Fisher exact; " + BH,
     "NS03:CODE:behaviour", "valid (valid.csv): written answers only, joined to nothing structured (R08); unit the answer; no respondent given a role level or stakeholder type",
     "run", "At the Case gate decision-makers write about price. In their own answers, does price travel with the vendor's case work, with the product, or with conduct — and is it a hub or a node apart?",
     "Case ↔ every gate", "741 written answers with at least one behaviour code (Q21–Q25 and 'please specify'); 30 behaviour codes", WRITTEN,
     "The decision-maker's own words, read as a network of what they name together", "Co-occurrence counts, lift, one-sided Fisher exact with BH; strength and betweenness of every code",
     "Whether a vendor that answers price with ROI is answering the question decision-makers ask", "rotation; inversion",
     "price at the centre of the written network (written)", "Price objections are handled by building value: ROI, business case, value engineering (lexicon L20, L21)",
     "Codes are Phase 5 (INFERRED); co-occurrence in one answer is not a causal link; answers differ in length",
     S + "L06_ns03_price_ego_network.py", outs("L20261217-06", "ego.csv", "nodes.csv", "ego.svg", "summary.csv")],
    ["L20261217-07", "holistic", "NS01", "Thread network: the links the instrument was designed with, mirrored against the links the lab's patterns make (cross-run)",
     "Newman, M. (2018). Networks (2nd ed.). OUP (register); Newman, M. E. J. (2001). Scientific collaboration networks II. Phys. Rev. E 64, 016132",
     "NS01:THREAD-GRAPH", "valid (valid.csv); no survey numbers; patterns read from the 2026-12-16 state (inputs/); written threads (Q21–Q25) left out because the lab names them as one block",
     "run", "The survey asks related things several ways on purpose. Which designed links has the lab's evidence walked along — and which links has it made that the design did not draw?",
     "All gates", "32 structured threads; 58 patterns (not withdrawn) after 2026-12-16", "The instrument's question graph (04_analytics_library/outputs/T06/thread_network_questions.graphml) and patterns.csv source questions",
     "The lab and the designer, each with their own map of how the questions connect", "Degree, betweenness, Newman-weighted evidence links; Jaccard overlap; Spearman of degree",
     "Whether the findings follow the questions as designed or find links a fixed design would miss", "mirror; translation",
     "design ↔ evidence (cross-run), along the gates", "n/a (the designer's and the lab's vantage)",
     "A reading about the lab's evidence and the design, not about decision-makers; pattern question lists are authored; broad patterns spread thin weight",
     S + "L07_ns01_design_vs_evidence.py", outs("L20261217-07", "nodes.csv", "edges.csv", "graphs.svg", "summary.csv")],
    ["L20261217-08", "holistic", "IN02", "Divergence of each level from all 319, gate by gate, with the lab's vice-president readings beside it (cross-run)",
     "Kullback, S., & Leibler, R. A. (1951). Ann. Math. Stat. 22, 79–86 (register)",
     "IN02:Q2 … IN02:Q20_PurchaseLimit (50 questions; listed in the data file)",
     "valid_with_condition (valid.csv): n >= 25 (R05); subsample null fixed before results; per level × gate a count and a median of separate questions, never a sum across questions (R01)",
     "run", "The vice-president readings span Access, Agree, Vision and Case. Along every gate at once: is the vice president the level that departs most from all decision-makers — or does each level depart at its own gate?",
     "Baseline → Case", "Combined level (C-level 52, Vice president 42, Director 151, Manager 74); IT C-level 34, director 70, manager 44; business vice president 30, director 81, manager 30",
     "50 one-answer or grid questions Q2–Q20 (VERBATIM wording in question_map.csv); patterns naming the vice president (patterns.csv after 2026-12-16)",
     "Each level of decision-maker, gate by gate, against all of them", "KL divergence against 999 subsample draws; per level × gate: questions with p < 0.05 and the median ratio",
     "Whether one level is the vendor's blind spot all along the way, or each level at its own gate", "translation; rotation",
     "role level × gate (Target → Case), cross-run", "Map the buying committee by title; the VP is the gatekeeper to the C-suite (lexicon L18: buying committee; stakeholder mapping)",
     "Counts reconstructed; questions within a gate are not independent; the medians are descriptive; vice-president patterns read as text, no new numbers",
     S + "L08_in02_level_by_gate.py", outs("L20261217-08", "cells.csv", "level_gate.csv", "vp_patterns.csv", "heatmap.svg", "summary.csv")],
    ["L20261217-09", "holistic", "CM02", "Cohort profile clustering on why decision-makers walked away (Q15): types by the reason a decision stalled?",
     "Kaufman, L., & Rousseeuw, P. J. (1990). Finding Groups in Data. Wiley (register); Rousseeuw, P. J. (1987). Silhouettes. J. Comput. Appl. Math. 20, 53–65",
     "CM02:Q15_1+Q15_2+Q15_3+Q15_4+Q15_5+Q15_6+Q15_7+Q15_8",
     "valid (valid.csv): one question, several answers, never added (R03); n >= 25 (R05); 'Other' and 'Don’t know' left out before results; subsample null (300 redraws per option) fixed before results; groups share respondents (R07)",
     "run", "The vendor files lost deals by its own categories and segments its pipeline by persona. Do kinds of decision-maker walk away for different reasons — and which key do the clusters follow?",
     "Vision", G39, Q15, "The decision-maker who walked away, grouped by the reasons they give",
     "Average-linkage clustering on option shares; mean silhouette for k = 2…6 against the subsample null",
     "Whether a vendor can predict from the persona why a decision will stall", "rotation; inversion",
     "every segment key of the vendor's map, at the Vision gate (why decisions stall)", "Loss reasons follow the persona: price-sensitive procurement, risk-averse IT, competitive bake-offs (lexicon L23: stalled; no decision; closed-lost; L24: lost to competitor)",
     "Options independent in the null (within-person correlation unknown, R04); counts reconstructed; clusters describe published groups, not people",
     S + "L09_cm02_walk_away_types.py", outs("L20261217-09", "clusters.csv", "silhouettes.csv", "profiles.csv", "clusters.svg", "summary.csv")],
    ["L20261217-10", "holistic", "LM04", "Conceptually ordered meta-matrix across outputs (cross-case display), updated with today's cells",
     "Miles, M. B., Huberman, A. M., & Saldaña, J. (2014). Qualitative Data Analysis: A Methods Sourcebook (3rd ed.). SAGE, ch. 7–8",
     "(method candidate; cross-run)", "method candidate (exploration/lab/method_candidates.csv), status rule unchanged since 2026-12-04; earlier cells read unchanged from inputs/from_2026-12-16/",
     "run", "After today, which readings recur from another vantage point on other questions — and which met a contrast?",
     "Target → Case", "Every lab output 2026-12-03 to 2026-12-17, P6.S10 and Phase 5 cells", "patterns.csv and the meta-matrix of evidence cells",
     "The lab's own evidence, pattern by pattern", "Roles per cell (supports, robustness, mirror, colour, contrasts); status by the fixed rule",
     "Which readings a vendor could rely on as seen from more than one side", "translation; rotation; inversion; mirror",
     "every operation and line used so far (cross-run)", "n/a (the lab's vantage)",
     "Roles and statements are authored (INFERRED); a pattern is not a finding until Scott accepts it",
     S + "L10_lm04_pattern_update.py", outs("L20261217-10", "meta_matrix.csv", "meta_matrix.svg", "summary.csv")],
    # ---------------------------------------------------------------- proposal_only
    ["P20261217-01", "proposal_only", "CM04", "Screening beside reach across groups (lead of 2026-12-16, PT58)",
     "Spearman, C. (1904). American Journal of Psychology 15(1), 72–101; Robinson, W. S. (1950). American Sociological Review 15(3), 351–357",
     "CM04:Q5+Q3_k", "not expressible: valid.csv holds no CM04 combination with Q5", "proposal_only",
     "Across the published groups, do those whose requests are screened out more often respond less to outreach — is screening ever the line that separates reach?",
     "Access", "", "", "", "", "", "mirror", "screening ↔ reach", "", "Gap: CM04 entries for Q5 (fix/ branch to scripts/p6_build_inventory.py); L20261217-05 and -08 read Q5 inside each group only", "", ""],
    ["P20261217-02", "proposal_only", "(new) Bivariate respondent cross", "What makes a meeting valuable among those who took it for their own need, person by person",
     f"{AGRESTI}, ch. 2", "(none)", "rejected (R04): needs each person's answers to Q7 and Q11; the structured source holds group tables only", "proposal_only",
     "Do the decision-makers who take meetings for their own need judge the meeting by their business more than those who took it because of the salesperson?",
     "Access → Agree", "", "", "", "", "", "translation", "Q7 ↔ Q11, person by person", "", "Respondent-level structured data would answer it", "", ""],
    ["P20261217-03", "proposal_only", "LM20", "Bayesian surprise on the written codes by frame (carried from P20261216-01)",
     "Correll, M., & Heer, J. (2017). IEEE TVCG 23(1), 651–660; Spiegelhalter, D. J. (2005). Statistics in Medicine 24(8), 1185–1202",
     "(LM20 over written codes)", "not expressible: LM20's prerequisite (1) needs a DS02 or DS03 combination per field; written codes have none in valid.csv", "proposal_only",
     "Which behaviours depart from the whole more than the number of answers in a frame makes expected — abstract, best, worst?",
     "All gates", "", "", "", "", "", "rotation", "abstract ↔ best ↔ worst (written)", "", "Gap: an engine entry (or an amended LM20 prerequisite) for written codes by frame", "", ""],
    ["P20261217-04", "proposal_only", "CM01", "Correspondence analysis of written codes (carried from P20261216-04)",
     "Greenacre, M. (2017). Correspondence Analysis in Practice (3rd ed.). CRC Press", "(CM01 over written codes)",
     "not expressible: valid.csv holds CM01 combinations for structured fields only", "proposal_only",
     "On one map, which behaviours sit with price and which with the vendor's case work — and with the abstract, the best or the worst? (today's L20261217-06 reads the same codes as a network)",
     "All gates", "", "", "", "", "", "rotation", "frames × behaviours (written)", "", "Gap: an engine entry for CM01 on written codes", "", ""],
    ["P20261217-05", "proposal_only", "(new) Fréchet–Hoeffding bounds across two questions", "Bounds on the share who both receive and value a thing (carried from P20261216-06)",
     "Fréchet, M. (1951). Annales de l'Université de Lyon 3(14), 53–77; Duncan, O. D., & Davis, B. (1953). American Sociological Review 18(6), 665–666",
     "(none)", "rejected (R01): the lower bound max(0, a + b − 1) adds shares of two different questions", "proposal_only",
     "Today's heaviest evidence link the design did not draw is Q8 (what salespeople arrive with) ↔ Q13 (what sets a meeting apart). Within one group, could the people on both sides be the same?",
     "Agree → Vision", "", "", "", "", "", "inversion", "groups vs people", "", "Needs a rule decision: bounds (not point values) across two questions answered by the same group", "", ""],
    ["P20261217-06", "proposal_only", "EC05", "Monetary cost of lost or stalled decisions (carried from P20261216-08)",
     "Dixon, M., & McKenna, T. (2022). The JOLT Effect. Portfolio", "EC05:Q15_1 … Q15_8; EC05:Q18__self_built", "needs_data (valid.csv): R09 — money figures need money data", "proposal_only",
     "What does a stalled decision cost? (Today price is the hub of what decision-makers write, L20261217-06 — still not money at stake.)",
     "Vision → Case", "", "", "", "", "", "translation", "Vision → Case", "", "Would need deal value or cost-of-delay data that this study never collected", "", ""],
]

REUSE = {"LM04": ("L20261217-10", "used again unchanged by")}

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
