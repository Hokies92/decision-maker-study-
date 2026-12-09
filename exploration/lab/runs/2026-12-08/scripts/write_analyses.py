#!/usr/bin/env python3
"""write_analyses.py — the authored catalogue of the 2026-12-08 run: one row per analysis (and per proposal_only item), with
Scott's five-part frame (scope, items compared, vantage point, scale, stakes for the customer), the operation and the line of
demarcation. Text here is authored, not computed: it holds no result numbers (those live in each output's data file and are
read by build_report.py). Question wording quoted VERBATIM from 01_instrument_reconstruction/question_map.csv.
Also appends today's two new method candidates (LM09, LM10) to exploration/lab/method_candidates.csv if they are not there yet,
and notes LM04's unchanged re-use. Structure carried from the 2026-12-07 run (commit e5d5ef3).
Usage: python3 -I exploration/lab/runs/2026-12-08/scripts/write_analyses.py
"""
import csv
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
ROOT = Path(__file__).resolve().parents[5]
S = "exploration/lab/runs/2026-12-08/scripts/"
O = "exploration/lab/runs/2026-12-08/outputs/"
F = ["output_id", "lane", "method_id", "method", "citation", "combo_id", "rule_check", "status", "question", "gate", "scope", "items_compared",
     "vantage_point", "scale", "stakes_for_customer", "operation", "line_of_demarcation", "vendor_view_INFERRED", "limits", "script", "outputs"]
WRITTEN = ("Q21 'What most differentiates a vendor/supplier from their competition?'; Q22/Q23 'which 3 companies have sales teams you find MOST / LEAST effective…why'; "
           "Q24/Q25 'Thinking about your BEST / WORST vendor/supplier relationships, who is your primary point of contact…and why?' (VERBATIM, abridged)")
Q12 = [f"Q12_{i}" for i in range(1, 10)]


def outs(oid, *names):
    return "; ".join(O + f"{oid}_{n}" for n in names)


ROWS = [
    ["L20261208-01", "analytical", "DC02", "Stated importance of attributes",
     "Keeney, R. L., & Raiffa, H. (1976). Decisions with Multiple Objectives. Wiley",
     "DC02:Q19_1+Q19_2+Q19_3+Q19_5+Q19_6", "valid (valid.csv); one question, one stem, scale and base (R11): pairs separated only beyond the worst-case SE; valued side only, never set against a received result (R01); groups described side by side, not tested", "run",
     "Where a vision becomes a plan, which help do decision-makers call very important — and does the order change when the bar is 'important at all'?",
     "Case", "All 319; 39 groups (n >= 25) of 11 non-overlapping dimensions",
     "Q19 'How important are the following attributes for shaping a vision into a clear program plan?' — five attributes: a conceptual model or framework; a process map; recommendations for required skills; a technical schematic; a clear way to make sure the initiative continuously adds value, with reporting and measurement (VERBATIM, abridged)",
     "The decision-maker turning a vision into a program plan", "Share 'Very important' (Wilson 95%) beside share 'Very or somewhat important'; pairs beyond the worst-case SE",
     "Whether the help a vendor offers at the plan stage is the help the decision-maker would act on, or only the help they would not refuse",
     "mirror; rotation", "scale cut-point: very important vs important, at the Case gate (valued); every non-overlapping dimension",
     "Customers say all of it is important, so deliver all of it (lexicon L15: solution; vision selling; L19: implementation handoff)",
     "Valued side only; 'very' vs 'somewhat' is the decision-maker's own scale, read as stated importance, not revealed; Q19_4 (quality control) and Q19_7 (Other, n < 25) excluded",
     S + "L01_dc02_q19_vision_to_plan.py", outs("L20261208-01", "q19_importance.csv", "pairs.csv", "groups.csv", "q19_importance.svg", "summary.csv")],
    ["L20261208-02", "analytical", "DS06", "Rank items within one question",
     "Agresti, A. (2013). Categorical Data Analysis (3rd ed.). Wiley",
     "DS06:Q7_1+Q7_2+Q7_3+Q7_4+Q7_5+Q7_6+Q7_7+Q7_8", "valid (valid.csv); items of one question share stem, scale and base (R11), compared within a group only beyond the worst-case SE; groups described side by side, not tested against each other; Q7_8 'Other' listed, not ranked", "run",
     "Does the decision-maker's own need lead the reasons for taking an appointment in every kind of decision-maker — and where does the salesperson's conversation rank?",
     "Access", "All 319 and 39 groups (n >= 25) of 11 non-overlapping dimensions",
     "Q7 'For what reasons do you to take an appointment?' (VERBATIM, several answers): own need (Q7_1 already actively looking; Q7_2 a business problem I currently have) vs Q7_7 'I had a compelling conversation with the sales person who scheduled the meeting.'",
     "The decision-maker deciding whether to give a salesperson an hour", "Share choosing each reason; rank within the group; own-need items above Q7_7 beyond the worst-case SE",
     "Whether the meeting a vendor books was won by its salesperson or was already the decision-maker's to give",
     "rotation", "every non-overlapping dimension: own need vs the salesperson's conversation",
     "The meeting was set by a good conversation (lexicon L09: meeting set; appointment booked; qualified lead)",
     "Q7 is several answers: shares do not add to 100%; recall of reasons in general, not of one meeting; groups share people across dimensions",
     S + "L02_ds06_q7_reasons_every_group.py", outs("L20261208-02", "q7_by_group.csv", "q7_ranks.svg", "summary.csv")],
    ["L20261208-03", "analytical", "LM10 (new)", "Weighted distribution with a banded weight and bound sensitivity",
     "Patil, G. P., & Rao, C. R. (1978). Weighted distributions and size-biased sampling with applications to wildlife populations and human families. Biometrics 34(2), 179–189; Manski, C. F. (2003). Partial Identification of Probability Distributions. Springer",
     "LM10 on Q5 (method candidate; DS01:Q5 and IS04:Q5 in valid.csv)", "method candidate (not in the engine), prerequisites checked: one banded field (Q5, ordinal bands of a percentage) weighted by itself only (R01); results at the band midpoint and both bounds, direction claimed only where all three agree; groups one non-overlapping dimension at a time (R06), groups below n = 25 in the totals, never described (R05); group-level (R07). LM07 does not apply (its weight must be a count with a DS05 combination)", "run",
     "If a vendor sends the same number of meeting requests to every decision-maker, whose requests get past staff — compared with who the decision-makers are?",
     "Access", "All 319; every non-overlapping dimension (all groups in the totals; 39 with n >= 25 described)",
     "Q5 'In your best estimate, what percentage of the requests to meet with you are screened out by a staff member or administrative staff member?' (VERBATIM); five bands, 0%-20% … 81%-100%",
     "The vendor, looking at decision-makers through the requests that reach them (inverted against the 319 asked)",
     "Share of decision-makers vs share of requests that get through, by band and by group (95% bootstrap; midpoint, lower and upper band bound)",
     "Whether the decision-makers a vendor's outreach reaches are the ones it was aiming at",
     "inversion; rotation", "the vendor's requests that get past staff vs the decision-makers asked (weighted)",
     "More touches, more reach; get past the gatekeeper (lexicon L05: prospecting; cadence; touches; L06: getting past the gatekeeper)",
     "Model assumption (INFERRED): equal requests per decision-maker, pass-through at 1 − the band's screened share; the true volume of requests per level is unknown; counts reconstructed as round(share × n); groups, not people",
     S + "L03_lm10_q5_requests_that_get_through.py", outs("L20261208-03", "reach_by_band.csv", "group_mix.csv", "reach.svg", "summary.csv")],
    ["L20261208-04", "analytical", "QL01", "Qualitative content analysis (attribution layer)",
     "Mayring, P. (2014). Qualitative Content Analysis: Theoretical Foundation, Basic Procedures and Software Solution. SSOAR; Weiner, B. (1985). An attributional theory of achievement motivation and emotion. Psychological Review 92(4), 548–573",
     "QL01:CODE:attribution", "valid (valid.csv); written answers only (R08); frames and questions compared only beyond the worst-case SE (same people write several); no role level or stakeholder type on any respondent", "run",
     "Whom do decision-makers credit or blame — the vendor organisation, the salesperson, the product, their own company — in the abstract, about their best, and about their worst?",
     "Relationship (cross-gate)", "Codable answers: Q21 (abstract), best (Q22 + Q24), worst (Q23 + Q25); and each question on its own",
     WRITTEN + "; Phase 5 attribution codes",
     "The decision-maker deciding who made the relationship good or bad",
     "Share of decision-makers naming each actor (Wilson 95%); pairs of frames and of matched questions beyond the worst-case SE",
     "Whether a vendor can learn from praise and blame who, on its side, made the difference",
     "mirror; translation", "credit and blame: abstract vs best vs worst (written), question by question",
     "Our brand and our product win deals; a bad rep loses them (lexicon L26: win/loss analysis)",
     "One coder (INFERRED), blind-checked in Phase 5; the frames combine two questions each, so frame shares are not comparable with Q21's single question — compare question by question; Q22/Q23 ask about companies' sales teams and Q24/Q25 about a point of contact, which steers attribution",
     S + "L04_ql01_attribution_by_frame.py", outs("L20261208-04", "attribution.csv", "frame_pairs.csv", "attribution.svg", "summary.csv")],
    ["L20261208-05", "analytical", "BY02", "Probability one group's share exceeds another's",
     "Gelman, A., Carlin, J. B., Stern, H. S., Dunson, D. B., Vehtari, A., & Rubin, D. B. (2013). Bayesian Data Analysis (3rd ed.). CRC Press",
     "BY02:Q14", "valid_with_condition (valid.csv): R06 — pairs only within one non-overlapping dimension; R05 — groups below n = 25 shown, not compared; 'clear' fixed in advance at Pr > 0.975 or < 0.025, with the count expected by chance reported", "run",
     "Is the salesperson's agenda centred on the vendor for every kind of decision-maker, or do some groups meet a different salesperson?",
     "Vision", "All 319 and 39 groups (n >= 25); 57 within-dimension pairs",
     "Q14 'Thinking of a typical meeting with a vendor sales team (or person), how would you characterize their agenda in your interactions?' (VERBATIM, abridged): options 1–2 ('They only want to tell me about their products and services and present what they do.'; 'They listen for a key word or two so they can launch into a prepared pitch…') vs options 4–5 ('They try to understand our challenges and offer suggestions…'; 'They are genuinely interested in partnering with us…')",
     "The decision-maker across the table, by who they are and where they work",
     "Share per side with a 95% Beta posterior interval; Pr(group A > group B) within each line",
     "Whether a salesperson who pitches is a property of some customers or of the meeting itself",
     "rotation; mirror", "every non-overlapping dimension: vendor- vs customer-centred agenda (Bayesian pairs)",
     "Some segments want product detail; tailor the pitch by persona (lexicon L12: pitch; demo; value proposition)",
     "Option 3 belongs to neither side; counts reconstructed as round(share × n); 'clear' pairs are expected by chance at about 5% of pairs",
     S + "L05_by02_q14_agenda_every_line.py", outs("L20261208-05", "groups.csv", "pairs.csv", "agenda.svg", "summary.csv")],
    ["L20261208-06", "holistic", "CM04", "Correlation of two measures across groups",
     "Robinson, W. S. (1950). Ecological correlations and the behavior of individuals. American Sociological Review 15, 351–357",
     "; ".join(f"CM04:{q}__top2+Q18__self_built" for q in Q12),
     "valid_with_condition (valid.csv): R07 — describes groups, not individuals (ecological); correlation only, never subtracted (R01); no p-value (groups share people across dimensions); expected signs fixed before computing", "run",
     "Do the groups that find vendor material fitting also less often have to build the business case themselves?",
     "Vision → Case", "39 groups (n >= 25) of 11 non-overlapping dimensions",
     "Q12 'During a long and complex sales cycle, vendors often provide you with a variety of materials, such as collateral, case studies, data sheets, and ROI calculators…' nine statements (Agree + Strongly agree) against Q18 options 4–5 ('I can identify potential impact, but not quantify…'; 'Limited materials were provided. We had to do…') (VERBATIM, abridged)",
     "Groups of decision-makers, seen side by side (not people)", "Spearman ρ across groups, pooled and line by line",
     "Whether material a vendor writes for the customer takes work off the customer at the business case",
     "translation", "material (Vision) → building the case (Case) across groups (ecological)",
     "Content is a marketing deliverable; the business case is a sales deliverable (lexicon L16: collateral; L20: business case; ROI calculator)",
     "Ecological: a group-level association says nothing about any decision-maker; the 'fit' / 'cost' split is a judgement fixed before computing (INFERRED); |ρ| moderate at most",
     S + "L06_cm04_material_to_case.py", outs("L20261208-06", "group_points.csv", "correlations.csv", "material_to_case.svg", "summary.csv")],
    ["L20261208-07", "holistic", "QL04", "Joint display of survey and written results (convergence coding)",
     "Fetters, M. D., Curry, L. A., & Creswell, J. W. (2013). Achieving integration in mixed methods designs. Health Services Research 48, 2134–2156; Farmer, T., Robinson, K., Elliott, S. J., & Eyles, J. (2006). Developing and implementing a triangulation protocol for qualitative health research. Qualitative Health Research 16(3), 377–394",
     "; ".join(f"QL04:CODE:behaviour+Q13_{i}__differentiator" for i in range(1, 10)),
     "valid_with_condition (valid.csv): R12 — interpretation only, states no quantity of its own; joined by concept only, never by respondent; survey shares and written counts in separate panels, never on one axis or differenced (R08, R01); concept links and judgements INFERRED, fixed before reading", "run",
     "What the survey calls table stakes or a differentiator in a meeting — is it what decision-makers praise in their best relationships, or blame in their worst?",
     "Vision; Relationship (cross-gate)", "Survey: all 319 (Q13). Written: decision-makers with a codable best (Q22/Q24) or worst (Q23/Q25) answer; Q21 as colour",
     "Q13 'How important and differentiating are the following for a meeting with a vendor sales person?' nine statements (VERBATIM) beside Phase 5 behaviour codes linked by concept (INFERRED)",
     "The decision-maker answering a survey and the same population writing about real relationships",
     "Survey: 'table stakes' vs 'differentiator' beyond the worst-case SE; written: satisfier / dissatisfier / both / rare; judgement agree / expand / disagree / silent",
     "Whether a vendor that does what customers call table stakes avoids the complaints, and whether doing what they call differentiating earns the praise",
     "mirror; inversion", "structured vs written, concept by concept (Q13 ↔ best/worst behaviours)",
     "Differentiate on insight and challenge (lexicon L13: insight selling; thought leadership; L28: challenging the customer)",
     "Concept links are a judgement (INFERRED) and several Q13 items share the same codes, so their written sides are not independent; one coder (written codes)",
     S + "L07_ql04_joint_display_q13_kano.py", outs("L20261208-07", "joint_display.csv", "joint_display.svg", "summary.csv")],
    ["L20261208-08", "holistic", "NS03", "Code co-occurrence network",
     "Carley, K. (1993). Coding choices for textual analysis: a comparison of content analysis and map analysis. Sociological Methodology 23, 75–126; Clauset, A., Newman, M. E. J., & Moore, C. (2004). Finding community structure in very large networks. Physical Review E 70, 066111",
     "NS03:CODE:behaviour", "valid (valid.csv); written answers only (R08); frames compared only beyond the worst-case SE; 'is or has' vs 'how people treat me' fixed before counting (INFERRED); no role level or stakeholder type", "run",
     "Which behaviours travel together in one answer — and is the abstract organised around what the vendor is or has, the remembered around how people treat the decision-maker?",
     "Relationship (cross-gate)", "Codable answers: Q21 (abstract), best (Q22 + Q24), worst (Q23 + Q25)",
     WRITTEN + "; Phase 5 behaviour codes (30)",
     "The decision-maker putting an experience into words, several behaviours at once",
     "Weighted co-occurrence networks; strength and edge mix by class; communities (greedy modularity)",
     "Whether what customers write about vendors is about what vendors are, or how vendors behave",
     "translation; mirror", "co-occurrence structure: abstract vs best vs worst (written)",
     "We are chosen for what we are: products, stability, track record (lexicon L03: value proposition; differentiation)",
     "One coder (INFERRED); answers with a single behaviour add no edge; frames combine two questions each, so decision-maker shares favour the best and worst frames — mention shares are the fairer comparison",
     S + "L08_ns03_cooccurrence_by_frame.py", outs("L20261208-08", "frames.csv", "nodes.csv", "edges.csv", "networks.svg", "summary.csv")],
    ["L20261208-09", "holistic", "LM09 (new)", "Two-mode (affiliation) network, signed by frame",
     "Borgatti, S. P., & Everett, M. G. (1997). Network analysis of 2-mode data. Social Networks 19(3), 243–269; Breiger, R. L. (1974). The duality of persons and groups. Social Forces 53(2), 181–190; Gini, C. (1912). Variabilità e mutabilità. Bologna",
     "LM09 on Q22, Q23 vendor mentions (method candidate; the Phase 5 vendor index)", "method candidate (not in the engine), prerequisites checked: written answers only, no survey share (R08); edges from the committed vendor index, one per decision-maker × vendor × frame; counts described, not tested (one decision-maker names several vendors); no role level or stakeholder type on any respondent", "run",
     "Does a vendor have one sales reputation, or is the same vendor one decision-maker's most effective sales team and another's least effective?",
     "Relationship (cross-gate)", "Decision-makers naming at least one company in Q22 (most effective) or Q23 (least effective)",
     "Q22 'Thinking about all of your vendors/suppliers, which 3 companies have sales teams you find MOST effective and please share your thoughts on why.'; Q23 '…LEAST effective…' (VERBATIM, abridged); vendors as matched in the Phase 5 index",
     "The field of vendors as decision-makers draw it, against each vendor's view of itself",
     "Edges per vendor per side; share most effective (Wilson 95%) beside the share across all vendors; Gini and Lorenz curves (bootstrap over decision-makers)",
     "Whether a vendor's brand tells a customer what its salesperson will be like",
     "inversion", "one brand vs the field: vendors named most and least effective (written)",
     "Our sales reputation is one thing we can measure and manage (lexicon L26: win/loss analysis; sales effectiveness)",
     "Mentions follow exposure — large vendors are named more on both sides; vendor matching is INFERRED; the bootstrap of a concentration index runs high, so its interval is descriptive",
     S + "L09_lm09_vendor_two_mode_network.py", outs("L20261208-09", "vendors.csv", "lorenz.csv", "vendor_network.svg", "summary.csv")],
    ["L20261208-10", "holistic", "LM04", "Conceptually ordered meta-matrix across outputs (pattern update)",
     "Miles, M. B., Huberman, A. M., & Saldaña, J. (2014). Qualitative Data Analysis: A Methods Sourcebook (3rd ed.). SAGE, ch. 7–8",
     "LM04 over all committed lab outputs (method candidate)", "method candidate, unchanged since 2026-12-04; states no quantity of its own (R12); status rule fixed in advance; same-answer cells count as robustness only; written beside structured is colour and never counts", "run",
     "Which readings now recur from another vantage point, on other questions — and which met a contrast today?",
     "All gates", "22 patterns × every lab output so far (six runs) and the earlier step outputs",
     "Every evidence cell, earlier and new (outputs/L20261208-10_meta_matrix.csv)",
     "The lab looking at its own readings", "Roles per cell; status emerging / candidate / withdrawn",
     "Whether a reading that looks true from one side holds from another",
     "cross-run pattern search", "all operations and lines used so far",
     "One study, one conclusion",
     "Role assignment is a judgement written next to each cell (INFERRED); PT15's statement was widened today and becomes emerging only under the wider wording",
     S + "L10_lm04_pattern_update.py", outs("L20261208-10", "meta_matrix.csv", "meta_matrix.svg", "summary.csv")],
    # ---------------------------------------------------------------- proposal only
    ["P20261208-01", "proposal_only", "IS05", "McNemar test of two items (carried from P20261205-02, P20261206-03)",
     "McNemar, Q. (1947). Note on the sampling error of the difference between correlated proportions or percentages. Psychometrika 12, 153–157",
     "IS05 on Q24 × Q25 contact role, paired by respondent", "not expressible: valid.csv holds IS05 combinations for structured fields only, all rejected (R04); written fields are respondent-level but the engine has no IS05 text combination", "proposal_only",
     "Do the same decision-makers name a different kind of contact (account manager, consultant, executive…) for their best and their worst relationship?",
     "Relationship (cross-gate)", "", "", "", "", "", "mirror", "best ↔ worst (written, paired by respondent)", "",
     "Gap: an engine entry for paired tests on written codes (fix/ branch to scripts/p6_build_inventory.py)", "", ""],
    ["P20261208-02", "proposal_only", "CM01", "Correspondence analysis of written codes × frame",
     "Greenacre, M. (2017). Correspondence Analysis in Practice (3rd ed.). CRC Press",
     "CM01 on CODE:behaviour × frame", "not expressible: CM01's 25 combinations are structured fields (valid_with_condition); none reads Phase 5 codes", "proposal_only",
     "On one map, which behaviours sit with the abstract, which with the best and which with the worst — a topology of the written answers?",
     "Relationship (cross-gate)", "", "", "", "", "", "rotation", "abstract vs best vs worst (written), all codes at once", "",
     "L20261208-08 reads the same codes as a network; a CA map would show the same contrasts on two axes", "", ""],
    ["P20261208-03", "proposal_only", "MK01", "Importance–performance analysis (carried from P20261207-04)",
     "Martilla, J. A., & James, J. C. (1977). Importance-performance analysis. Journal of Marketing 41(1), 77–79",
     "MK01:Q13 (valued) × Q8 (received)", "not expressible: valid.csv holds no MK01 combination (R01, R11); the 2026-12-03 review standard on valued vs received", "proposal_only",
     "Would a quadrant of what decision-makers call important against how often they receive it show where vendors over- and under-deliver?",
     "Agree, Vision", "", "", "", "", "", "mirror", "valued vs received", "",
     "Today L20261208-07 sets Q13 (valued) beside written accounts by concept instead — the route the rules allow", "", ""],
    ["P20261208-04", "proposal_only", "EC05", "Monetary cost of lost or stalled decisions (carried from P20261207-01)",
     "Dixon, M., & McKenna, T. (2022). The JOLT Effect. Portfolio",
     "EC05:Q15_1 … Q15_8; EC05:Q18__self_built", "needs_data (valid.csv): R09 — money figures need money data", "proposal_only",
     "What does a stalled decision cost the decision-maker and the vendor?",
     "Vision → Case", "", "", "", "", "", "translation", "Vision → Case", "",
     "Would need deal value or cost-of-delay data that this study never collected", "", ""],
]

LM09 = {"method_id": "LM09", "discipline": "Network science (two-mode networks)", "method": "Two-mode (affiliation) network, signed by frame",
        "question": "Which entities (here: vendors) are tied to which persons (here: decision-makers) on each side of a frame (most vs least effective), and is an entity's standing one thing or split across persons?",
        "arity": "text (entity mentions) × frame", "formats": "derived nominal (entity index from written answers)", "min_level": "nominal", "needs_partition": "no",
        "operation": "describe; invert", "needs_respondent_level": "yes (written answers only)",
        "output": "Signed bipartite edge list; entities per side and on both sides; share of edges touching contested entities; concentration per side (Gini, Lorenz) with a bootstrap over persons; per-entity share on each side with Wilson intervals",
        "caveat": "Mentions follow exposure (large vendors are named more on both sides); entity matching is a gazetteer judgement (INFERRED); per-entity intervals are described, not tested (one person names several entities); bootstrap of a concentration index is biased upward",
        "citation": "Borgatti, S. P., & Everett, M. G. (1997). Network analysis of 2-mode data. Social Networks 19(3), 243–269; Breiger, R. L. (1974). The duality of persons and groups. Social Forces 53(2), 181–190; Gini, C. (1912). Variabilità e mutabilità. Bologna",
        "prerequisites_testable": "(1) edges read from a committed entity index of written answers (05_open_ended/index/); (2) one edge per person × entity × frame; (3) the two frames come from matched questions (same stem, opposite pole); (4) written answers only, no survey share on the same axis (R08); (5) no test across entities that share persons; (6) no role level or stakeholder type on any person",
        "origin": "new (analysis lab)", "proposed_on": "2026-12-08", "first_used_by": "L20261208-09", "status": "candidate — not in method_register.csv; for Scott"}
LM10 = {"method_id": "LM10", "discipline": "Statistics (sampling theory; partial identification)", "method": "Weighted distribution with a banded weight and bound sensitivity",
        "question": "If units are reached with a probability known only to a band (here: the share of requests that get past staff), how does the reached population differ from the population asked — in the directions every value inside the bands agrees on?",
        "arity": "one; cohort", "formats": "one (ordinal bands of a ratio quantity)", "min_level": "ordinal (numeric bands)", "needs_partition": "yes (the field's answer shares)",
        "operation": "describe; invert", "needs_respondent_level": "no",
        "output": "Share of units vs share of reached units by band and by group, at the band midpoint and both band bounds, with percentile bootstrap intervals at the midpoint; direction reported only where midpoint and bounds agree",
        "caveat": "Rests on a stated reach model (equal attempts per unit; reach at 1 − the band value); the band midpoint is an assumption, bounded by the band edges; describes groups, not people (R07)",
        "citation": "Patil, G. P., & Rao, C. R. (1978). Weighted distributions and size-biased sampling with applications to wildlife populations and human families. Biometrics 34(2), 179–189; Manski, C. F. (2003). Partial Identification of Probability Distributions. Springer",
        "prerequisites_testable": "(1) the weight is one field with a DS01 combination in valid.csv whose options are numeric bands of a ratio quantity; (2) the field is weighted by itself only (R01); (3) every result at the band midpoint and at both band bounds, direction claimed only where all three agree; (4) groups one non-overlapping dimension at a time (R06), every group in the totals, groups below n = 25 not described (R05); (5) the reach model is stated on the visual; (6) no respondent-level data",
        "origin": "new (analysis lab); a banded-weight variant of LM07", "proposed_on": "2026-12-08", "first_used_by": "L20261208-03", "status": "candidate — not in method_register.csv; for Scott"}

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
    for new in (LM09, LM10):
        if not any(r["method_id"] == new["method_id"] for r in rows):
            rows.append({k: new.get(k, "") for k in cols})
    for r in rows:
        if r["method_id"] == "LM04":
            base = r["status"].split("; used again unchanged by L20261208-10")[0]
            r["status"] = base + "; used again unchanged by L20261208-10 (2026-12-08)"
    with open(mc, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
