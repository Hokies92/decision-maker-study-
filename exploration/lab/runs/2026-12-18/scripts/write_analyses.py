#!/usr/bin/env python3
"""write_analyses.py — the authored catalogue of the 2026-12-18 run: one row per analysis (and per proposal_only item), with Scott's
five-part frame (scope, items compared, vantage point, scale, stakes for the customer), the operation and the line of demarcation.
Text here is authored, not computed: it holds no result numbers (those live in each output's data file and are read by
build_report.py). Question wording quoted VERBATIM from 01_instrument_reconstruction/question_map.csv (abridged where marked).
One new method candidate today (LM23, key word in context), appended to exploration/lab/method_candidates.csv if absent; notes the unchanged
re-use of LM04. Structure carried from the 2026-12-17 run (commit 4b099ce).
Usage: python3 -I exploration/lab/runs/2026-12-18/scripts/write_analyses.py
"""
import csv
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
ROOT = Path(__file__).resolve().parents[5]
DATE = "2026-12-18"
S = f"exploration/lab/runs/{DATE}/scripts/"
O = f"exploration/lab/runs/{DATE}/outputs/"
F = ["output_id", "lane", "method_id", "method", "citation", "combo_id", "rule_check", "status", "question", "gate", "scope", "items_compared",
     "vantage_point", "scale", "stakes_for_customer", "operation", "line_of_demarcation", "vendor_view_INFERRED", "limits", "script", "outputs"]
G39 = "39 groups (n >= 25) of 11 non-overlapping dimensions"
CROSS = "plus the published function × level cross (IT vice president 12 and business C-level 18 shown only)"
Q4 = ("Q4 'How often do you initiate a meeting after the following types of referrals?' (VERBATIM): Q4_1 'Referral from a colleague in the company' and "
      "Q4_2 'Referral from a colleague outside of the company' — 'Frequently' (and 'Occasionally or frequently'); order of all four with Q4_3 'Referral from a subordinate' and Q4_4 'Referral from a superior'")
Q1 = ("Q1 'What qualities make a vendor a strategic, value-added provider?' (VERBATIM): Q1_1 'Sales goals are aligned with our success factors' … Q1_10 'Accountable' "
      "(ten qualities, several answers; Q1_11 'Other (Please specify)' shown, not ranked)")
Q17 = ("Q17 'Which of the following best describes the process of developing a business case to justify investment for you/your organization?' (VERBATIM): "
       "'Very easy, we do it all the time' … 'We don't have the capability to do this work, we would need external help for this' (five ordered options; 'Don't know/Not applicable' left out)")
Q5 = ("Q5 'In your best estimate, what percentage of the requests to meet with you are screened out by a staff member or administrative staff member?' (VERBATIM): "
      "'61%-80%' or '81%-100%' (most screened out) and '41%-60%' or higher (more than 40%)")
Q11Q14 = ("Q11 'What would you consider a valuable meeting with a vendor sales person?' Q11_1 'The meeting helps me think about how to solve a business problem.' and Q11_6 "
          "'The presentation or demo was compelling.' × Q14 'Thinking of a typical meeting with a vendor sales team (or person), how would you characterize their agenda…' (VERBATIM, abridged): "
          "options 1–2 'They only want to tell me about their products and services…' / 'They listen for a key word or two so they can launch into a prepared pitch…' (pitch share); options 4–5 (customer-centred)")
WRITTEN = ("Q21 'What most differentiates a vendor/supplier from their competition?'; Q22/Q23 'Thinking about all of your vendors/suppliers, which 3 companies have sales teams you find MOST / LEAST effective…'; "
           "Q24/Q25 'Thinking about your BEST / WORST vendor/supplier relationships, who is your primary point of contact…and why?' (VERBATIM, abridged)")
Q17Q18 = (Q17 + "; Q18 'Considering the materials that vendors typically provide you with, which of the following best describe how well those materials helps you develop convincing reasons to invest?' "
          "(VERBATIM): 'It would be a simple task…' … 'Limited materials were provided. We had to do all of the business justification ourselves.' (five options; 'Other' and 'Don't know/Not applicable' left out)")
AGRESTI = "Agresti, A. (2013). Categorical Data Analysis (3rd ed.). Wiley"
BOUND = "worst-case bound for two shares of the same people (Cauchy–Schwarz; standard of Scott's review 2026-12-03)"


def outs(oid, *names):
    return "; ".join(O + f"{oid}_{n}" for n in names)


ROWS = [
    ["L20261218-01", "analytical", "DS07", "Referral from a colleague in the company beside one from outside it, inside every group (mirror across the company boundary), with the order of all four referral sources",
     f"{AGRESTI} (register); {BOUND}; EC02 lens: Stigler, G. J. (1961). The economics of information. Journal of Political Economy 69(3), 213–225",
     "DS07:Q4_1__topbox+Q4_2__topbox; DS07:Q4_1__top2+Q4_2__top2; DS07 top-box pairs of Q4_1–Q4_4 (six)",
     "valid (valid.csv): one stem, one scale, one base, same people (R01, R11 not engaged); robust only beyond 1.96 × worst-case SE; groups read against themselves, never against each other (R06 not engaged); n < 25 shown only (R05); EC02 lens states no quantity (R12)",
     "run", "The vendor trades on outside proof: the reference customer, the peer at another firm. Reflected across the company boundary: how often does a colleague inside the decision-maker's company, against one outside it, move them to initiate a meeting — in every kind of decision-maker? And which of the four referral sources leads?",
     "Access", f"All 319; {G39}; {CROSS}", Q4, "Each kind of decision-maker, looking at who referred the vendor: inside or outside their own company, above or below them",
     "Share 'Frequently' (and top two) for each referral; difference within the group against 1.96 × worst-case SE; the four sources ordered by 'Frequently'",
     "Whether the introduction a vendor can most easily arrange — a peer from outside — opens the decision-maker's door at all", "mirror; rotation",
     "company boundary (inside ↔ outside), across every segment key", "Reference customers and peer networks open doors (lexicon L07: warm intro; referral)",
     "Same people answer every item (worst-case bound, conservative); counts are shares of each group; the question names the referrer, not who arranged it; the four-source order and the 'outside last' count were added to the summary after the first run (no threshold changed)",
     S + "L01_ds07_referral_inside_outside.py", outs("L20261218-01", "pairs.csv", "order.csv", "mirror.svg", "summary.csv")],
    ["L20261218-02", "analytical", "DS06", "What makes a vendor 'strategic, value-added' (Q1, Baseline), ranked inside every group, read in the vendor's terms and in the decision-maker's",
     f"{AGRESTI} (register); {BOUND}; lexicon L03 (01_instrument_reconstruction/asymmetry_lexicon.csv)", "DS06:Q1_1+Q1_2+Q1_3+Q1_4+Q1_5+Q1_6+Q1_7+Q1_8+Q1_9+Q1_10+Q1_11",
     "valid (valid.csv): items of one several-answer question ranked within a group, never added (R03); lead robust only beyond 1.96 × worst-case SE; groups read against themselves (R06 not engaged); n < 25 shown only (R05); classes INFERRED, fixed before results",
     "run", "A vendor that calls itself strategic describes its position: aligned goals, influence, global capability. Which qualities do decision-makers pick first as what makes a vendor strategic — and does any kind of decision-maker put the vendor's positioning first?",
     "Baseline", f"All 319; {G39}; {CROSS}", Q1, "Each kind of decision-maker, saying what earns a vendor the word 'strategic'",
     "Rank of each quality inside each group (share selecting); top-three slots by class; lead of the first over the second against 1.96 × worst-case SE",
     "Whether the vendor's claim to be strategic is what decision-makers mean by the word", "identity; inversion",
     "vendor's positioning ↔ decision-maker's words (lexicon L03) ↔ working together, across every segment key", "We are strategic: aligned to your goals, with influence and global reach (lexicon L03: value proposition; differentiation)",
     "Classes are authored (INFERRED); several answers: each quality is a separate yes/no share; a rank says nothing about how many chose only one quality",
     S + "L02_ds06_strategic_qualities.py", outs("L20261218-02", "ranks.csv", "items.csv", "ranks.svg", "summary.csv")],
    ["L20261218-03", "analytical", "DS04", "Median category of how hard the business case is to develop (Q17), inside every group, with the margin that would move each median",
     "Stevens, S. S. (1946). On the theory of scales of measurement. Science 103, 677–680 (register); EC03 lens: Williamson, O. E. (1985). The Economic Institutions of Capitalism. Free Press",
     "DS04:Q17; EC03:Q17", "valid (valid.csv): ordinal, median only, no mean (R02); 'Don't know/Not applicable' left out (non-substantive); descriptive, no test between groups (R06 not engaged); n < 25 shown only (R05); EC03 lens states no quantity (R12; Vision and Case, R13)",
     "run", "The vendor hands over a business case; the decision-maker lives with building one. How hard is it, in their company, to develop the case that justifies a purchase — for everyone, or only for some?",
     "Vision", f"All 319; {G39}; {CROSS}", Q17, "Each kind of decision-maker, describing their own company's work of justifying an investment",
     "Median category of options 1–5 (renormalised); margin = share points that would move the median; share at 'always challenging' or harder",
     "How much of the work of buying falls on the decision-maker before a vendor's case can help", "rotation; identity",
     "every segment key of the vendor's map, at the Vision gate (toward Case)", "Our ROI calculator makes the case (lexicon L20: business case; ROI calculator; value engineering)",
     "Ordinal median is coarse (one category covers half the answers); shares renormalised over substantive options; the question is about the decision-maker's process, not a given vendor",
     S + "L03_ds04_case_difficulty_median.py", outs("L20261218-03", "medians.csv", "medians.svg", "summary.csv")],
    ["L20261218-04", "analytical", "BY03", "Partial pooling of the share of meeting requests screened out (Q5, Access) across every segment key",
     "Gelman, A., Carlin, J. B., Stern, H. S., Dunson, D. B., Vehtari, A., & Rubin, D. B. (2013). Bayesian Data Analysis (3rd ed.). CRC Press, ch. 5; DerSimonian, R., & Laird, N. (1986). Meta-analysis in clinical trials. Controlled Clinical Trials 7(3), 177–188",
     "BY03:Q5", "valid_with_condition (valid.csv): R07 groups, not people; R05 n >= 25; pooled within one non-overlapping dimension at a time (R06); two cut-points fixed before results",
     "run", "The vendor's word is 'getting past the gatekeeper'. Inverted: the screen is the decision-maker's own staff acting for them. Once sampling noise is removed, which kinds of decision-maker have most requests screened out — is the gatekeeper a trait of any segment?",
     "Access", f"{G39} in the 9 dimensions with at least 3 usable groups; All 319 as reference", Q5, "Each kind of decision-maker, estimating how much of the vendor's asking their own staff turns away",
     "Share at each cut-point, raw and partially pooled within the dimension; DerSimonian–Laird τ (0 = no spread beyond sampling)",
     "Whether the decision-maker's door is closed by their staff for some kinds of decision-maker more than others", "inversion; rotation",
     "every segment key of the vendor's map, at the Access gate", "Get past the gatekeeper; go around the assistant (lexicon L06)",
     "Counts reconstructed from group shares; τ estimated from 2–8 groups per dimension is imprecise; groups of different dimensions share people (R07); Q5 is the decision-maker's estimate; the employees line was added to the summary after the first run (no cut-point changed)",
     S + "L04_by03_screening_pooled.py", outs("L20261218-04", "pooling.csv", "pooling.svg", "summary.csv")],
    ["L20261218-05", "analytical", "LM23", "Key word in context: the vendor's words as decision-makers use them in their own written answers (Q21–Q25), frame by frame",
     "Luhn, H. P. (1960). Key word-in-context index for technical literature (KWIC index). American Documentation 11(4), 288–295; Sinclair, J. (1991). Corpus, Concordance, Collocation. Oxford University Press",
     "(new method candidate LM23; written answers only)",
     "new method (E7): checked by the same rules — written text only, no structured share joined (R08 not engaged), counts are answers not people, no respondent attribute (R04 not engaged); terms fixed by rule before reading; display rule fixed before results; no test",
     "run", "Earlier runs counted the vendor's vocabulary in decision-makers' answers and found it mostly absent. When a decision-maker does write a vendor word — 'solution', 'customer', 'account', 'value' — what do they attach it to, and in which frame: what differentiates, the best, or the worst?",
     "All gates (written)", "1,403 answers to Q21–Q25 (non-answers and 'please specify' excluded): differentiator, best, worst", WRITTEN + "; terms: every word of the lexicon's vendor terms (rule in the script)",
     "The decision-maker's own sentence, with the vendor's word inside it", "Answers containing each term by frame; five most frequent collocates within four words; concordance lines (VERBATIM)",
     "Whether the vendor's words mean in the customer's mouth what they mean in the vendor's", "inversion; mirror",
     "vendor vocabulary ↔ decision-maker vocabulary (written), best ↔ worst", "Our language is the customer's language: solution, value, partnership, customer success (lexicon L03, L14, L15, L25)",
     "Exact-token matching misses synonyms and catches homonyms ('share' the verb); frames are written by partly the same people; names are kept (D5-4); counts are answers, not people (R08)",
     S + "L05_kwic_vendor_words.py", outs("L20261218-05", "terms.csv", "lines.csv", "kwic.svg", "summary.csv")],
    ["L20261218-06", "holistic", "CM04", "Valued beside received across groups: what makes a meeting valuable (Q11, Agree) and whose agenda the typical meeting serves (Q14, Vision)",
     "Robinson, W. S. (1950). Ecological correlations and the behavior of individuals. American Sociological Review 15(3), 351–357 (register); Spearman, C. (1904). American Journal of Psychology 15(1), 72–101; Anderson, M. J., & ter Braak, C. J. F. (2003). J. Statist. Comput. Simul. 73(2), 85–113",
     "CM04:Q11_1+Q14; CM04:Q11_6+Q14", "valid_with_condition (valid.csv): R07 groups, not people (ecological); each measure on its own axis, ranked across groups, never subtracted (R01, R11); Q14 measure fixed before results (pitch share, the measure of Scott's useful IN01:Q14 verdict)",
     "run", "Across the published groups: where the typical meeting is more often the vendor's pitch, do more decision-makers or fewer value a meeting that helps them think about a business problem — or a compelling demo?",
     "Agree → Vision", f"{G39}", Q11Q14, "The published groups, each seen twice: what its members value in a meeting and what their typical meeting is",
     "Spearman rank correlation across 39 groups; p from 9,999 restricted permutations within dimension; BH across four correlations",
     "Whether what decision-makers value grows where they get it, or where they miss it", "mirror; translation",
     "valued (Q11) ↔ received (Q14), Agree → Vision, across groups", "A compelling demo makes the meeting valuable (lexicon L12: pitch; demo; presentation)",
     "Ecological: says nothing about whether the same person meets the pitch and values the business-problem meeting (R07); groups of different dimensions share respondents; 39 groups",
     S + "L06_cm04_valued_meeting_vs_agenda.py", outs("L20261218-06", "groups.csv", "pairs.csv", "scatter.svg", "summary.csv")],
    ["L20261218-07", "holistic", "CM03", "Principal components of the groups' profiles on Q1 (Baseline): the line along which segments differ on what makes a vendor strategic",
     "Jolliffe, I. T. (2002). Principal Component Analysis (2nd ed.). Springer (register)", "CM03:Q1_1+Q1_2+Q1_3+Q1_4+Q1_5+Q1_6+Q1_7+Q1_8+Q1_9+Q1_10+Q1_11",
     "valid_with_condition (valid.csv): R07 groups, not people; several answers never added (R03); 'Other' left out, subsample null and axis orientation fixed before results",
     "run", "On one map of the 39 published groups: when segments differ on what makes a vendor strategic, what is the axis of difference — and which segment keys sit at its ends?",
     "Baseline", f"{G39}", Q1, "All the vendor's segments at once, on the Baseline question of what earns the word 'strategic'",
     "Share of scaled group variation on each axis (against 500 subsample redraws); loadings of the ten qualities; group scores",
     "Whether 'strategic' means the same to every kind of decision-maker", "rotation; inversion",
     "every segment key of the vendor's map, at the Baseline gate (principal components)", "Strategic accounts want a strategic partner (lexicon L03, L04)",
     "Subsample null treats qualities as independent (the within-person correlation is unknown, R04); scaling by √n; groups share respondents across dimensions (R07)",
     S + "L07_cm03_strategic_map.py", outs("L20261218-07", "scores.csv", "loadings.csv", "map.svg", "summary.csv")],
    ["L20261218-08", "holistic", "NS03", "Code co-occurrence network on the lexicon layer: the vendor's concepts as decision-makers join them, against the vendor's stages",
     "Carley, K. (1993). Coding choices for textual analysis. Sociological Methodology 23, 75–126 (register); Borgatti, S. P., Everett, M. G., & Johnson, J. C. (2013). Analyzing Social Networks. SAGE, ch. 8",
     "NS03:CODE:lexicon", "valid (valid.csv): written codes only, no structured share joined (R08 not engaged); unit = answer; stage-keeping null and ego tests fixed before results",
     "run", "The lexicon files each of the vendor's concepts under a stage of its process. Drawn from decision-makers' own answers, does the network of concepts keep to those stages, or does one answer tie together concepts the funnel keeps apart? And what travels with the person who carries the relationship?",
     "All gates (written)", "593 answers with at least one lexicon code (Q21–Q25 and 'please specify')", WRITTEN + "; lexicon codes L01–L28 (Phase 5, INFERRED)",
     "The decision-maker's answer as one unit that can touch several of the vendor's stages", "Edge weight (answers naming both); share of weight within a stage against 999 relabellings; lift and Fisher BH around L25",
     "Whether the stages the vendor organises around are stages in the customer's experience", "inversion; translation",
     "the vendor's stages (lexicon groups) ↔ the decision-maker's answer, Target → Case", "The funnel: each stage a hand-off to the next (lexicon groups Target → Case)",
     "Codes are Phase 5 judgements (INFERRED, kappa reported there); one concept (L03) dominates; the stage labels are the lexicon's, authored; the lower-tail p was added after the first run (descriptive)",
     S + "L08_ns03_lexicon_network_gates.py", outs("L20261218-08", "nodes.csv", "stages.csv", "ego.csv", "network.svg", "summary.csv")],
    ["L20261218-09", "holistic", "CM02", "Cohort profile clustering at the business case: types by how hard the case is (Q17, Vision) and by how far vendor material takes it (Q18, Case) — and are they the same types?",
     "Kaufman, L., & Rousseeuw, P. J. (1990). Finding Groups in Data. Wiley (register); Hubert, L., & Arabie, P. (1985). Comparing partitions. Journal of Classification 2(1), 193–218",
     "CM02:Q17; CM02:Q18", "valid_with_condition (valid.csv): R07 groups, not people; one answer per person (partition, R03 satisfied); profiles, null and k range fixed before results",
     "run", "The vendor tiers its accounts and builds value engineering for the tier. Are there kinds of decision-maker for whom the case is a different job — and do the same groups form the same types from Vision to Case?",
     "Vision → Case", f"{G39}", Q17Q18, "All the vendor's segments at once, on the two questions where the case is built",
     "Mean silhouette for k = 2…6 against 300 joint subsample redraws; adjusted Rand index between the two partitions against 999 restricted relabellings",
     "Whether the burden of justifying a purchase follows any segment the vendor can target", "rotation; translation",
     "every segment key of the vendor's map, Vision (Q17) → Case (Q18)", "Tier the accounts; build the ROI model for the tier (lexicon L20)",
     "Average linkage on percentage points; groups share respondents across dimensions (R07); the ARI null is discrete with few clusters",
     S + "L09_cm02_case_burden_types.py", outs("L20261218-09", "clusters.csv", "silhouettes.csv", "profiles.csv", "clusters.svg", "summary.csv")],
    ["L20261218-10", "holistic", "LM04", "Conceptually ordered meta-matrix across outputs (cross-case display), updated with today's cells",
     "Miles, M. B., Huberman, A. M., & Saldaña, J. (2014). Qualitative Data Analysis: A Methods Sourcebook (3rd ed.). SAGE, ch. 7–8", "(cross-run; method candidate LM04)",
     "states no quantity of its own (R12); status rule fixed 2026-12-04, unchanged; written beside structured is colour and never counts; earlier cells read unchanged from inputs/",
     "run", "Which readings now recur from another vantage point, on other questions, after today's analyses — and which met a limit?",
     "All gates", "every earlier lab output (2026-12-03 to -17), P6.S10 and Phase 5, plus today's nine", "the readings (patterns) and the evidence cells behind them",
     "The lab's own evidence, read across runs", "Status per pattern: emerging (>= 2 supporting outputs, >= 2 vantages, >= 2 source questions), candidate, withdrawn",
     "Whether a reading about decision-makers holds when seen from another side", "translation; rotation; inversion; mirror",
     "every operation and line used so far (cross-run)", "—", "Roles of cells are authored (INFERRED); the status rule counts vantages, not effect sizes",
     S + "L10_lm04_pattern_update.py", outs("L20261218-10", "meta_matrix.csv", "meta_matrix.svg", "summary.csv")],
    # ---------------------------------------------------------------- proposal_only
    ["P20261218-01", "proposal_only", "CM04", "What salespeople arrive with (Q8) beside whose agenda the meeting serves (Q14), across groups (lead of 2026-12-17, PT63)",
     "Robinson, W. S. (1950). American Sociological Review 15(3), 351–357; Spearman, C. (1904). American Journal of Psychology 15(1), 72–101",
     "CM04:Q8_k__topbox+Q14", "not expressible: valid.csv holds no CM04 combination of Q8 with Q14 (its only Q14 entries are with Q11_1 and Q11_6, run today as L20261218-06)", "proposal_only",
     "PT63's second-heaviest evidence link the design did not draw: in groups whose salespeople more often arrive knowing the business, is the typical meeting less often a pitch?",
     "Agree → Vision", "", "", "", "", "", "translation", "received (Q8) ↔ received (Q14)", "", "Gap: CM04 entries for Q8 × Q14 (fix/ branch to scripts/p6_build_inventory.py)", "", ""],
    ["P20261218-02", "proposal_only", "CM05", "Cross-tabulation of what makes a meeting valuable with whose agenda it served, person by person",
     f"{AGRESTI}", "CM05:Q11_1+Q14", "rejected (R04): needs each person's answers to Q11 and Q14; the structured source holds group tables only", "proposal_only",
     "Today's L20261218-06 finds the business-problem meeting valued more in groups where the pitch is commoner. Is that the same people — those who get the pitch value the business-problem meeting — or different people in the same groups?",
     "Agree → Vision", "", "", "", "", "", "mirror", "valued ↔ received, person by person", "", "Respondent-level structured data would answer the ecological question L20261218-06 cannot", "", ""],
    ["P20261218-03", "proposal_only", "SM04", "Factor analysis of the ten qualities of a strategic vendor (Q1)",
     "Fabrigar, L. R., Wegener, D. T., MacCallum, R. C., & Strahan, E. J. (1999). Psychological Methods 4(3), 272–299", "SM04:Q1_1+…+Q1_10",
     "rejected (R04): needs each person's answers; L20261218-07 maps the groups instead (a different question: where segments differ, not which qualities go together in one person)", "proposal_only",
     "Do decision-makers who pick 'aligned sales goals' also pick 'strategic influence' and 'global understanding' — is the vendor's positioning one thing in a decision-maker's mind?",
     "Baseline", "", "", "", "", "", "inversion", "qualities within a person", "", "Respondent-level structured data", "", ""],
    ["P20261218-04", "proposal_only", "DC03", "Gate-by-gate conversion: where decisions stop, decision by decision",
     "Scott Santucci, gate model (01_instrument_reconstruction/design_intent.md §2.2); schema slot ADR-009", "DC03:*",
     "rejected (R04): needs each decision's path through the gates; the schema reserves the slot (ADR-009), the source has no such data", "proposal_only",
     "Of decisions that pass Access, how many reach a shared vision, and how many a case? (L20261218-09 shows the case is hard for everyone; it cannot show where a given decision stopped)",
     "Target → Case", "", "", "", "", "", "translation", "Target → Case, decision by decision", "", "Needs data the study never collected: one record per decision", "", ""],
    ["P20261218-05", "proposal_only", "QL04", "Joint display of price in decision-makers' words beside walking away because the value could not be seen (Q15_2) (carried lead of 2026-12-17, PT61)",
     "Fetters, M. D., Curry, L. A., & Creswell, J. W. (2013). Health Services Research 48(6pt2), 2134–2156", "QL04:CODE:behaviour+Q15_2",
     "not expressible: valid.csv holds no QL04 combination with Q15", "proposal_only",
     "Delivery is what decision-makers attach to price (PT61) and what they name when they walk away (Q15_2): does the joint display, concept by concept, show the same concern on both sides?",
     "Vision → Case", "", "", "", "", "", "mirror", "structured ↔ written, by concept", "", "Gap: QL04 entries for Q15 (carried since 2026-12-14)", "", ""],
]

NEW_CANDIDATES = [{
    "method_id": "LM23", "discipline": "Corpus linguistics (concordance); content analysis",
    "method": "Key word in context (KWIC concordance) with collocates, by frame",
    "question": "When decision-makers use a word from the vendor's vocabulary, what do they attach it to — and in which frame (what differentiates, best, worst)?",
    "arity": "written corpus × fixed term list", "formats": "written (Q21–Q25)", "min_level": "nominal (text)", "needs_partition": "no", "operation": "invert; mirror",
    "needs_respondent_level": "no",
    "output": "Per term: answers by frame, the most frequent collocates within a fixed window, concordance lines (left context, term, right context) quoted VERBATIM",
    "caveat": "Exact-token matching misses synonyms and catches homonyms; counts are answers, not people; no test; never set against survey shares (R08)",
    "citation": "Luhn, H. P. (1960). Key word-in-context index for technical literature (KWIC index). American Documentation 11(4), 288–295; Sinclair, J. (1991). Corpus, Concordance, Collocation. Oxford University Press",
    "prerequisites_testable": "(1) written answers keyed by answer_id with a frame; (2) the term list is fixed by a stated rule from a committed file before any answer is read; (3) the window, the matching rule and the display rule are stated before results; (4) contexts are quoted unaltered; (5) no respondent attribute is used and no count is set against a survey share (R04, R08)",
    "origin": "new (analysis lab)", "proposed_on": DATE, "first_used_by": "L20261218-05", "status": "candidate — not in method_register.csv; for Scott"}]
REUSE = {"LM04": ("L20261218-10", "used again unchanged by")}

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
    have = {r["method_id"] for r in rows}
    for n in NEW_CANDIDATES:
        if n["method_id"] not in have:
            rows.append({c: n.get(c, "") for c in cols})
    with open(mc, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
