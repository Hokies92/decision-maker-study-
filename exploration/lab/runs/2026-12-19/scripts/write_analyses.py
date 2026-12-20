#!/usr/bin/env python3
"""write_analyses.py — the authored catalogue of the 2026-12-19 run: one row per analysis (and per proposal_only item), with Scott's
five-part frame (scope, items compared, vantage point, scale, stakes for the customer), the operation and the line of demarcation.
Text here is authored, not computed: it holds no result numbers (those live in each output's data file and are read by
build_report.py). Question wording quoted VERBATIM from 01_instrument_reconstruction/question_map.csv (abridged where marked).
Two new method candidates today (LM24 Fréchet bounds; LM25 bibliographic coupling with modularity communities), appended to
exploration/lab/method_candidates.csv if absent; notes the unchanged re-use of LM04 and LM23. Structure carried from the 2026-12-18 run
(commit c34fc19).
Usage: python3 -I exploration/lab/runs/2026-12-19/scripts/write_analyses.py
"""
import csv
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
ROOT = Path(__file__).resolve().parents[5]
DATE = "2026-12-19"
S = f"exploration/lab/runs/{DATE}/scripts/"
O = f"exploration/lab/runs/{DATE}/outputs/"
F = ["output_id", "lane", "method_id", "method", "citation", "combo_id", "rule_check", "status", "question", "gate", "scope", "items_compared",
     "vantage_point", "scale", "stakes_for_customer", "operation", "line_of_demarcation", "vendor_view_INFERRED", "limits", "script", "outputs"]
G39 = "39 groups (n >= 25) of 11 non-overlapping dimensions"
CROSS = "plus the published function × level cross (IT vice president 12 and business C-level 18 shown only)"
Q12STEM = ("Q12 'During a long and complex sales cycle, vendors often provide you with a variety of materials, such as collateral, case studies, data sheets, and ROI calculators, "
           "to futher inform you. Considering the …' (VERBATIM, abridged)")
Q12PAIRS = (Q12STEM + ": P1 Q12_1 'Much of the material is useless.' × Q12_5 'The materials provided are relevant and useful to me.'; P2 Q12_8 'I usually scan the information "
            "then throw it in the trash.' × Q12_7 'The information is what I was looking for at that point in time.'; P3 Q12_4 'The material is more focused on style than substance.' × "
            "Q12_6 'The content feels like it's written for people like me.' — 'Agree' or 'Strongly agree'")
Q7 = ("Q7 'For what reasons do you to take an appointment?' (VERBATIM, several answers): Q7_4 'The appointment was made through a referral from a trusted colleague.' and "
      "Q7_7 'I had a compelling conversation with the sales person who scheduled the meeting.'; reference Q7_2 'The vendor addressed a business problem that I currently have.'")
Q7ALL = ("Q7 'For what reasons do you to take an appointment?' (VERBATIM): Q7_1 'I was already actively looking for the product that the vendor provides.' … Q7_7 "
         "'I had a compelling conversation with the sales person who scheduled the meeting.' (seven reasons, several answers; Q7_8 'Other (Please specify)' left out)")
WRITTEN = ("Q21 'What most differentiates a vendor/supplier from their competition?'; Q22/Q23 'Thinking about all of your vendors/suppliers, which 3 companies have sales teams you find MOST / LEAST effective…'; "
           "Q24/Q25 'Thinking about your BEST / WORST vendor/supplier relationships, who is your primary point of contact…and why?' (VERBATIM, abridged)")
Q12_8_9 = (Q12STEM + ": Q12_9 'I get most of my information from other sources (analysts, trade rags, etc.,) so the mater…' (VERBATIM as recorded) and Q12_8 'I usually scan the "
           "information then throw it in the trash.' — 'Agree' or 'Strongly agree'")
Q12Q19 = ("Q12_5 'The materials provided are relevant and useful to me.' and Q12_1 'Much of the material is useless.' (agree or strongly agree) × Q19 'How important are the following "
          "attributes for shaping a vision into a clear program plan?' Q19_6 'A clear way to make sure the initiative continuously adds value, with reporting and measur…' and Q19_1 "
          "'A conceptual model or framework to see how the pieces all fit together' (very or somewhat important) (VERBATIM, abridged)")
Q12Q19ALL = (Q12STEM + ": Q12_1 … Q12_9 (nine statements; agree or strongly agree) and Q19 'How important are the following attributes for shaping a vision into a clear program "
             "plan?' Q19_1, Q19_2, Q19_3, Q19_5, Q19_6 (five kinds of help; very or somewhat important; Q19_4 quality-control item and 'Other' left out)")
AGRESTI = "Agresti, A. (2013). Categorical Data Analysis (3rd ed.). Wiley"
GELMAN = "Gelman, A., Carlin, J. B., Stern, H. S., Dunson, D. B., Vehtari, A., & Rubin, D. B. (2013). Bayesian Data Analysis (3rd ed.). CRC Press"


def outs(oid, *names):
    return "; ".join(O + f"{oid}_{n}" for n in names)


ROWS = [
    ["L20261219-01", "analytical", "LM24", "Fréchet bounds: the smallest share of decision-makers who must hold two opposite views of vendor material at once (Q12, Vision), in every group",
     "Fréchet, M. (1951). Sur les tableaux de corrélation dont les marges sont données. Annales de l'Université de Lyon, Section A, 14, 53–77; Hoeffding, W. (1940). Masstabinvariante Korrelationstheorie. Schriften des Mathematischen Instituts der Universität Berlin 5, 181–233; Manski, C. F. (2003). Partial Identification of Probability Distributions. Springer",
     "DS07:Q12_1__top2+Q12_5__top2; DS07:Q12_7__top2+Q12_8__top2; DS07:Q12_4__top2+Q12_6__top2",
     "new method (E7), checked by the same rules: the item pairs are DS07 combinations in valid.csv — two items of one question, same scale, same base, same people (R01, R11 not engaged); bounds from margins only, nothing assumed within a person (R04 not engaged); each group read against itself (R06 not engaged); n < 25 shown only (R05); pairs and agreement cut fixed before results",
     "run", "The vendor reads 'relevant and useful' as the verdict on its content and 'much is useless' as someone else's. The same people answered both. From the margins alone, how many decision-makers must hold both opposite views of vendor material at once — in every kind of decision-maker?",
     "Vision", f"All 319; {G39}; {CROSS}", Q12PAIRS, "Each kind of decision-maker, judging the same vendor material from two opposite sides",
     "Fréchet lower bound max(0, a + b − 1) and upper bound min(a, b) on the share agreeing with both; conservative lower bound from one-sided 97.5% Wilson margins; independence product as reference only",
     "Whether the material a vendor sends is judged by two camps of decision-makers, or by the same people both ways", "mirror; identity",
     "positive ↔ negative statement about the same material (mirror inside one question), across every segment key", "Our content is relevant; the people who call it useless are not our audience (lexicon: collateral, case studies, ROI calculators)",
     "Bounds, not estimates: the true joint share is unknown between the two bounds; the conservative bound uses Bonferroni over two margins; groups of different dimensions share respondents (R07)",
     S + "L01_lm24_material_both_views.py", outs("L20261219-01", "bounds.csv", "bounds.svg", "summary.csv")],
    ["L20261219-02", "analytical", "BY02", "Probability that one group's share exceeds another's: the vendor's own door-openers — a trusted colleague's referral (Q7_4) and a compelling caller (Q7_7) — inside every segment key",
     f"{GELMAN}, ch. 2–3 (register)", "BY02:Q7_4; BY02:Q7_7",
     "valid_with_condition (valid.csv): R06 pairs only inside one non-overlapping dimension; R05 n >= 25; several answers, each reason its own share, never added or set against each other (R03); thresholds fixed before results",
     "run", "On Q4 the outside referral is the one that least often makes a decision-maker initiate a meeting (PT64). Rotated to the reasons for taking an appointment: for which kinds of decision-maker is a colleague's referral, or a compelling caller, a reason more often than for their peers — is there a segment where the vendor's own door-openers work?",
     "Access", f"{G39}; All 319 as reference", Q7, "Each kind of decision-maker beside its peers on the same segment key, giving its reasons for taking an appointment",
     "Beta posterior per group (uniform prior); P(share_i > share_j) for every within-dimension pair ('clear' beyond 0.975); P(highest in dimension) by 20,000 seeded draws ('leads' beyond 0.9)",
     "Whether a vendor can buy its way through the door with referrals or a well-trained caller, for any kind of decision-maker", "rotation; inversion",
     "every segment key of the vendor's map, at the Access gate (the vendor's door-openers ↔ the decision-maker's own need)", "Warm introductions and great first calls get meetings (lexicon L07: warm intro; referral; L08: cold call)",
     "Counts reconstructed from group shares; 57 within-dimension pairs per reason, so about three clear pairs are expected by chance; Q7_4 does not say whether the colleague is inside or outside the company; groups share respondents across dimensions (R07)",
     S + "L02_by02_door_openers.py", outs("L20261219-02", "groups.csv", "pairs.csv", "forest.svg", "summary.csv")],
    ["L20261219-03", "analytical", "IN02", "Divergence of each headquarters country (and region) from all 319, gate by gate (translation Baseline → Case)",
     "Kullback, S., & Leibler, R. A. (1951). On information and sufficiency. Annals of Mathematical Statistics 22(1), 79–86 (register)",
     "IN02:<item> for every one-answer and grid Q item with an IN02 combination in valid.csv (50; listed in the data file)",
     "valid_with_condition (valid.csv): R05 n >= 25 (Canada, 7, left out); a summary of separate questions per gate, never a sum or difference across questions (R01); subsample null and BH fixed before results; groups, not people (R07)",
     "run", "Geography is the line along which groups differ most, chiefly at Access (PT07); the Q1 map put Germany alone at one end (L20261218-07). Translated along every gate: does each country depart from all decision-makers at one gate only, or carry its own experience from Baseline to Case?",
     "Baseline → Case", "France, Germany, United Kingdom, United States (n 54–150); Europe and North America; 50 questions", "every one-answer or grid question from Q2 to Q20 with an IN02 entry (Baseline 1, Access 12, Agree 9, Vision 21, Case 7)",
     "Each headquarters country, walked along the gates beside all 319",
     "KL divergence per question against 999 subsample draws; p, ratio to the null mean; per gate: questions with p < 0.05 and the median ratio; BH across all cells",
     "Whether a vendor that localises one stage of its approach by country has localised the right one", "translation; rotation",
     "headquarters country and region, along the gates Baseline → Case", "Localise the outreach; the rest of the sales motion is global (lexicon: territory; region)",
     "Counts reconstructed from group shares; Baseline holds one question; regions repeat the countries' answers (US within North America; three countries within Europe); groups, not people (R07)",
     S + "L03_in02_country_by_gate.py", outs("L20261219-03", "cells.csv", "country_gate.csv", "geo_patterns.csv", "heatmap.svg", "summary.csv")],
    ["L20261219-04", "analytical", "LM23", "Key word in context, mirrored: the decision-maker's words for themselves ('we', 'our', 'my') beside the vendor's words for them ('customer', 'client', 'buyer', 'prospect', 'user'), Q21–Q25",
     "Luhn, H. P. (1960). Key word-in-context index for technical literature (KWIC index). American Documentation 11(4), 288–295; Sinclair, J. (1991). Corpus, Concordance, Collocation. Oxford University Press",
     "(method candidate LM23, unchanged; written answers only)",
     "new method (E7), checked by the same rules: written text only, no structured share joined (R08 not engaged); counts are answers, not people; no respondent attribute (R04 not engaged); terms, window and display rule fixed before reading; no test",
     "run", "Yesterday the vendor's word 'customer' turned out to mean the vendor's customer service in decision-makers' answers. Mirrored: when decision-makers write about themselves in their own words, what do they call theirs — and what does the vendor's word for them stand beside?",
     "All gates (written)", "1,403 answers to Q21–Q25 (non-answers and 'please specify' excluded): differentiator, best, worst", WRITTEN + "; terms: we, our, ours, us; i, my, mine, me; customer, client, buyer, prospect, user",
     "The decision-maker's own sentence about themselves, beside the vendor's name for them", "Answers by term class and frame (per 100 answers); the word after 'our' or 'my'; collocates within four words; concordance lines (VERBATIM)",
     "Whether the vendor's name for the customer is a name the customer uses for themselves", "inversion; mirror",
     "vendor vocabulary ↔ decision-maker vocabulary (written): the name for the decision-maker", "They are our customers, buyers and prospects (lexicon: buyer persona; prospect; account)",
     "Exact-token matching; 'I' and 'me' include sentences about anything the writer did; frames written by partly the same people; counts are answers, not people (R08)",
     S + "L04_lm23_self_words_mirror.py", outs("L20261219-04", "terms.csv", "owned.csv", "lines.csv", "mirror.svg", "summary.csv")],
    ["L20261219-05", "analytical", "BY01", "Posterior for a share: getting most information from other sources (Q12_9) and scanning vendor material, then throwing it away (Q12_8), in every group, against the half line",
     f"{GELMAN}, ch. 2 (register)", "BY01:Q12_9__top2; BY01:Q12_8__top2",
     "valid (valid.csv): one item, one group at a time, uniform prior; each group read against 0.5 only, never against another group (R06 not engaged); n < 25 shown only (R05); thresholds fixed before results",
     "run", "The vendor's view: our content informs the customer through a long sales cycle. In which kinds of decision-maker does a majority get most of their information elsewhere, and scan the vendor's material and throw it away?",
     "Vision", f"All 319; {G39}; {CROSS}", Q12_8_9, "Each kind of decision-maker, saying where their information comes from and what happens to the vendor's",
     "Beta posterior (uniform prior): mean, 95% interval, P(share > 0.5); 'majority' beyond 0.95, 'minority' below 0.05",
     "Whether the material the vendor produces is part of how the decision-maker learns at all", "identity; inversion",
     "the vendor's content ↔ the decision-maker's other sources, across every segment key", "Content marketing educates the buyer through the cycle (Q12 stem: collateral, case studies, data sheets, ROI calculators)",
     "Counts reconstructed from group shares; agreement with a statement, not observed behaviour; groups share respondents across dimensions (R07)",
     S + "L05_by01_material_bypassed.py", outs("L20261219-05", "posteriors.csv", "forest.svg", "summary.csv")],
    ["L20261219-06", "holistic", "CM04", "Received beside valued across groups: what vendor material is like (Q12, Vision) and the help that turns a vision into a plan (Q19, Case)",
     "Robinson, W. S. (1950). Ecological correlations and the behavior of individuals. American Sociological Review 15(3), 351–357 (register); Spearman, C. (1904). American Journal of Psychology 15(1), 72–101; Anderson, M. J., & ter Braak, C. J. F. (2003). J. Statist. Comput. Simul. 73(2), 85–113",
     "CM04:Q12_5__top2+Q19_6__top2; CM04:Q12_5__top2+Q19_1__top2; CM04:Q12_1__top2+Q19_6__top2; CM04:Q12_1__top2+Q19_1__top2",
     "valid_with_condition (valid.csv): R07 groups, not people (ecological); each measure on its own axis, ranked across groups, never subtracted (R01, R11); pairs fixed before results; no direction predicted",
     "run", "Yesterday across groups a business-problem meeting was valued more where the pitch was commoner: what is scarce is valued (PT35). One gate along: where more decision-makers find vendor material relevant — or useless — do more or fewer call a way to keep proving value, or a conceptual model, important for the plan?",
     "Vision → Case", G39, Q12Q19, "The published groups, each seen twice: what vendor material is like for them and what help they call important for the plan",
     "Spearman rank correlation across 39 groups; p from 9,999 restricted permutations within dimension; BH across four correlations",
     "Whether better material and the help decision-makers want at Case go together, or the want grows where the material is poor", "mirror; translation",
     "received (Q12) ↔ valued (Q19), Vision → Case, across groups", "Better content creates demand for our value framework (lexicon L20: business case; value engineering)",
     "Ecological (R07); the Q19 top-two share is near its ceiling in most groups (0.74–1.00), which limits rank information; groups of different dimensions share respondents",
     S + "L06_cm04_material_vs_plan_help.py", outs("L20261219-06", "groups.csv", "pairs.csv", "scatter.svg", "summary.csv")],
    ["L20261219-07", "holistic", "CM03", "Principal components of the groups' profiles on Q7 (Access): the line along which segments differ on why they take an appointment",
     "Jolliffe, I. T. (2002). Principal Component Analysis (2nd ed.). Springer (register)", "CM03:Q7_1+Q7_2+Q7_3+Q7_4+Q7_5+Q7_6+Q7_7+Q7_8",
     "valid_with_condition (valid.csv): R07 groups, not people; several answers never added (R03); 'Other' left out, classes, subsample null and axis orientation fixed before results",
     "run", "On one map of the 39 published groups: when segments differ on why they take a meeting, what is the axis — the decision-maker's own need, the vendor's door-openers, or circumstance — and which segment keys sit at its ends?",
     "Access", G39, Q7ALL, "All the vendor's segments at once, on the reasons a meeting happens",
     "Share of scaled group variation per axis (against 500 subsample redraws); loadings of the seven reasons; group scores",
     "Whether the reason a meeting happens depends on who the decision-maker is, and on what", "rotation; inversion",
     "every segment key of the vendor's map, at the Access gate (principal components)", "Segment the outreach: each persona has its own trigger (lexicon L05, L07)",
     "Subsample null treats reasons as independent (the within-person correlation is unknown, R04); scaling by √n; groups share respondents across dimensions (R07)",
     S + "L07_cm03_reasons_map.py", outs("L20261219-07", "scores.csv", "loadings.csv", "map.svg", "summary.csv")],
    ["L20261219-08", "holistic", "CM02", "Cohort profile clustering from Vision to Case: types by what vendor material is like (Q12) and by the help that shapes the plan (Q19) — and are they the same types?",
     "Kaufman, L., & Rousseeuw, P. J. (1990). Finding Groups in Data. Wiley (register); Hubert, L., & Arabie, P. (1985). Comparing partitions. Journal of Classification 2(1), 193–218",
     "CM02:Q12_1__top2+Q12_2__top2+Q12_3__top2+Q12_4__top2+Q12_5__top2+Q12_6__top2+Q12_7__top2+Q12_8__top2+Q12_9__top2; CM02:Q19_1__top2+Q19_2__top2+Q19_3__top2+Q19_5__top2+Q19_6__top2",
     "valid_with_condition (valid.csv): R07 groups, not people; items are coordinates, never added (R03 not engaged); profiles, null and k range fixed before results",
     "run", "The vendor builds content and enablement by segment. Are there kinds of decision-maker for whom vendor material is a different thing, or different help shapes the plan — and do the same groups form the same types from Vision to Case?",
     "Vision → Case", G39, Q12Q19ALL, "All the vendor's segments at once, on the material that arrives and the help that shapes the plan",
     "Mean silhouette for k = 2…6 against 300 subsample redraws per item; adjusted Rand index between the two partitions against 999 restricted relabellings",
     "Whether segment-specific content and enablement match any segment the decision-makers form", "rotation; translation",
     "every segment key of the vendor's map, Vision (Q12) → Case (Q19)", "Build a content kit per persona and per tier",
     "Average linkage on percentage points; the per-item null treats items as independent (R04); groups share respondents across dimensions (R07); the ARI null is discrete with few clusters",
     S + "L08_cm02_material_and_plan_types.py", outs("L20261219-08", "clusters.csv", "silhouettes.csv", "profiles.csv", "clusters.svg", "summary.csv")],
    ["L20261219-09", "holistic", "LM25", "Bibliographic coupling of the lab's readings with modularity communities against a fixed-margins null: which readings travel together, and which pull against each other",
     "Kessler, M. M. (1963). Bibliographic coupling between scientific papers. American Documentation 14(1), 10–25; Clauset, A., Newman, M. E. J., & Moore, C. (2004). Finding community structure in very large networks. Physical Review E 70, 066111; Newman, M. E. J. (2006). Modularity and community structure in networks. PNAS 103(23), 8577–8582; Strona, G., Nappo, D., Boccacci, F., Fattorini, S., & San-Miguel-Ayanz, J. (2014). A fast and unbiased procedure to randomize ecological binary matrices with fixed row and column totals. Nature Communications 5, 4114",
     "(cross-run; new method candidate LM25 on the lab's meta-matrix)",
     "new method (E7): reads only the lab's own evidence cells (no survey or written count is computed); states no quantity about decision-makers (R12 for any interpretation); null and community rule fixed before results",
     "run", "Each reading was formed from one vantage. Read from above, do the 67 readings fall into a few families — one story told from many sides — or are they separate observations? And where does one output support one reading and limit another?",
     "All gates", "67 patterns and 140 outputs of the lab's meta-matrix through 2026-12-18 (357 cells)", "the patterns and the outputs that hold evidence cells for them",
     "The lab's own evidence, read as a network of readings", "Coupling weight = shared outputs; greedy modularity; 200 curveball randomisations keeping each pattern's and each output's number of cells; betweenness; tension pairs",
     "Whether what the lab says about decision-makers is one connected account or a list", "rotation; translation; inversion; mirror",
     "every operation and line used so far (cross-run), read as a network", "—",
     "A reading about the lab's own evidence; families depend on which outputs the lab chose to run; today's cells are not included",
     S + "L09_lm25_pattern_families.py", outs("L20261219-09", "edges.csv", "families.csv", "tensions.csv", "network.svg", "summary.csv")],
    ["L20261219-10", "holistic", "LM04", "Conceptually ordered meta-matrix across outputs (cross-case display), updated with today's cells",
     "Miles, M. B., Huberman, A. M., & Saldaña, J. (2014). Qualitative Data Analysis: A Methods Sourcebook (3rd ed.). SAGE, ch. 7–8", "(cross-run; method candidate LM04)",
     "states no quantity of its own (R12); status rule fixed 2026-12-04, unchanged; written beside structured is colour and never counts; earlier cells read unchanged from inputs/",
     "run", "Which readings now recur from another vantage point, on other questions, after today's analyses — and which met a limit?",
     "All gates", "every earlier lab output (2026-12-03 to -18), P6.S10 and Phase 5, plus today's nine", "the readings (patterns) and the evidence cells behind them",
     "The lab's own evidence, read across runs", "Status per pattern: emerging (>= 2 supporting outputs, >= 2 vantages, >= 2 source questions), candidate, withdrawn",
     "Whether a reading about decision-makers holds when seen from another side", "translation; rotation; inversion; mirror",
     "every operation and line used so far (cross-run)", "—", "Roles of cells are authored (INFERRED); the status rule counts vantages, not effect sizes",
     S + "L10_lm04_pattern_update.py", outs("L20261219-10", "meta_matrix.csv", "meta_matrix.svg", "summary.csv")],
    # ---------------------------------------------------------------- proposal_only
    ["P20261219-01", "proposal_only", "CM05", "Exact share of decision-makers who call vendor material both useless and relevant, person by person",
     f"{AGRESTI}", "CM05:Q12_1__top2+Q12_5__top2",
     "rejected (R04): needs each person's answers to both items; the structured source holds group tables only — L20261219-01 gives the bounds instead", "proposal_only",
     "L20261219-01 shows the margins force at least one in six to hold both verdicts and allow up to about one in two. Where between the bounds is the true share?",
     "Vision", "", "", "", "", "", "mirror", "positive ↔ negative statement, person by person", "", "Respondent-level structured data would turn the bounds into one number", "", ""],
    ["P20261219-02", "proposal_only", "CM04", "What vendor material is like (Q12) beside the help called very important for the plan (Q19 top box), across groups",
     "Robinson, W. S. (1950). American Sociological Review 15(3), 351–357; Spearman, C. (1904). American Journal of Psychology 15(1), 72–101",
     "CM04:Q12_k__top2+Q19_k__topbox",
     "not expressible: the data register and valid.csv hold no Q19 top-box field ('very important' alone); the top-two share run today is near its ceiling (0.74–1.00 across groups). A first draft of L20261219-06 computed the top-box measure; it was withdrawn before publication and its numbers are not reported", "proposal_only",
     "Would the discriminating measure — 'very important' — show a scarce-is-valued shape at Case that the near-ceiling top-two share cannot?",
     "Vision → Case", "", "", "", "", "", "mirror; translation", "received (Q12) ↔ valued (Q19)", "", "Gap: a Q19__topbox field in the data register and CM04 entries for it (fix/ branch to scripts/p6_build_inventory.py)", "", ""],
    ["P20261219-03", "proposal_only", "LM24", "Fréchet bounds across two questions: relevant material (Q12_5, Vision) and building the case alone (Q18, Case)",
     "Fréchet, M. (1951); Manski, C. F. (2003). Partial Identification of Probability Distributions. Springer", "LM24:Q12_5__top2+Q18__self_built",
     "rejected (R01): a + b − 1 is arithmetic between results of different questions and answer formats; the method is run inside one question only", "proposal_only",
     "How many decision-makers who find the material relevant still build the case themselves?",
     "Vision → Case", "", "", "", "", "", "translation", "Vision ↔ Case, across questions", "", "Blocked by rule; respondent-level data would answer it directly", "", ""],
    ["P20261219-04", "proposal_only", "CM04", "A trusted colleague's referral as a reason for taking an appointment (Q7_4) beside an outside colleague's referral moving them to initiate a meeting (Q4_2), across groups (PT64 rotated)",
     "Robinson, W. S. (1950); Spearman, C. (1904)", "CM04:Q7_4+Q4_2__topbox",
     "not expressible: valid.csv holds no CM04 combination with any Q7 item", "proposal_only",
     "In groups where the outside colleague moves decision-makers more often (Q4_2), is a colleague's referral more often a reason to take an appointment (Q7_4)?",
     "Access", "", "", "", "", "", "rotation", "initiate (Q4) ↔ accept (Q7)", "", "Gap: CM04 entries with Q7 items (fix/ branch to scripts/p6_build_inventory.py)", "", ""],
    ["P20261219-05", "proposal_only", "CM04", "What salespeople arrive with (Q8) beside whose agenda the meeting serves (Q14), across groups (carried from 2026-12-18, PT63)",
     "Robinson, W. S. (1950); Spearman, C. (1904)", "CM04:Q8_k__topbox+Q14",
     "not expressible: valid.csv holds no CM04 combination of Q8 with Q14 (carried)", "proposal_only",
     "In groups whose salespeople more often arrive knowing the business, is the typical meeting less often a pitch?",
     "Agree → Vision", "", "", "", "", "", "translation", "received (Q8) ↔ received (Q14)", "", "Gap: CM04 entries for Q8 × Q14 (carried since 2026-12-18)", "", ""],
]

NEW_CANDIDATES = [{
    "method_id": "LM24", "discipline": "Probability; partial identification",
    "method": "Fréchet–Hoeffding bounds on the joint share of two yes/no answers of the same people",
    "question": "From the margins alone, what share of a group must (and at most can) hold two views at once?",
    "arity": "two items of one question, same people", "formats": "one; grid (binary cut)", "min_level": "nominal (binary)", "needs_partition": "no", "operation": "mirror",
    "needs_respondent_level": "no",
    "output": "Per group: the two margins, lower bound max(0, a + b − 1), upper bound min(a, b), conservative lower bound from one-sided 97.5% Wilson margins (Bonferroni), and the independence product as a reference only",
    "caveat": "Bounds, not an estimate; only within one question and one base (R01 blocks cross-question use); nothing assumed about within-person association",
    "citation": "Fréchet, M. (1951). Sur les tableaux de corrélation dont les marges sont données. Annales de l'Université de Lyon, Section A, 14, 53–77; Hoeffding, W. (1940). Masstabinvariante Korrelationstheorie. Schriften des Mathematischen Instituts der Universität Berlin 5, 181–233; Manski, C. F. (2003). Partial Identification of Probability Distributions. Springer",
    "prerequisites_testable": "(1) both items belong to one question with one base and the same respondents (a DS07 pair in valid.csv); (2) each item is cut to yes/no by a rule fixed before results; (3) group n >= 25 for any reading (R05); (4) no assumption about within-person association is made or reported as an estimate; (5) the conservative bound states its coverage",
    "origin": "new (analysis lab)", "proposed_on": DATE, "first_used_by": "L20261219-01", "status": "candidate — not in method_register.csv; for Scott"}, {
    "method_id": "LM25", "discipline": "Bibliometrics; network science",
    "method": "Bibliographic coupling of readings with modularity communities against a fixed-margins (curveball) null",
    "question": "Which of the lab's readings travel together because the same outputs bear on them, and which pull against each other?",
    "arity": "patterns × outputs incidence (lab meta-matrix)", "formats": "lab evidence cells", "min_level": "nominal", "needs_partition": "no", "operation": "rotate; translate",
    "needs_respondent_level": "no",
    "output": "Coupled-pattern edges (shared outputs), communities (families), modularity against the null, betweenness bridges, and tension pairs (an output that supports one pattern and contrasts another)",
    "caveat": "A reading about the lab's own evidence, shaped by which outputs the lab chose to run; states no quantity about decision-makers (R12)",
    "citation": "Kessler, M. M. (1963). Bibliographic coupling between scientific papers. American Documentation 14(1), 10–25; Clauset, A., Newman, M. E. J., & Moore, C. (2004). Physical Review E 70, 066111; Newman, M. E. J. (2006). PNAS 103(23), 8577–8582; Strona, G., et al. (2014). Nature Communications 5, 4114",
    "prerequisites_testable": "(1) the meta-matrix is read unchanged from a committed earlier run with its checksum; (2) the coupling unit and roles counted are fixed before results; (3) the null keeps every pattern's and every output's number of cells; (4) community algorithm and seed are fixed; (5) no new survey or written count is computed",
    "origin": "new (analysis lab)", "proposed_on": DATE, "first_used_by": "L20261219-09", "status": "candidate — not in method_register.csv; for Scott"}]
REUSE = {"LM04": ("L20261219-10", "used again unchanged by"), "LM23": ("L20261219-04", "used again unchanged by")}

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
