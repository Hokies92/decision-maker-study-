#!/usr/bin/env python3
"""write_analyses.py — the authored catalogue of the 2026-12-20 run: one row per analysis (and per proposal_only item), with Scott's
five-part frame (scope, items compared, vantage point, scale, stakes for the customer), the operation and the line of demarcation.
Text here is authored, not computed: it holds no result numbers (those live in each output's data file and are read by
build_report.py). Question wording quoted VERBATIM from 01_instrument_reconstruction/question_map.csv (abridged where marked).
One new method candidate today (LM26 NODF nestedness), appended to exploration/lab/method_candidates.csv if absent; notes the unchanged
re-use of LM04, LM06, LM23, LM24 and LM25. Structure carried from the 2026-12-19 run (commit 25d7b68).
Usage: python3 -I exploration/lab/runs/2026-12-20/scripts/write_analyses.py
"""
import csv
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
ROOT = Path(__file__).resolve().parents[5]
DATE = "2026-12-20"
S = f"exploration/lab/runs/{DATE}/scripts/"
O = f"exploration/lab/runs/{DATE}/outputs/"
F = ["output_id", "lane", "method_id", "method", "citation", "combo_id", "rule_check", "status", "question", "gate", "scope", "items_compared",
     "vantage_point", "scale", "stakes_for_customer", "operation", "line_of_demarcation", "vendor_view_INFERRED", "limits", "script", "outputs"]
G39 = "39 groups (n >= 25) of 11 non-overlapping dimensions"
CROSS = "plus the published function × level cross (IT vice president 12 and business C-level 18 shown only)"
Q8STEM = "Q8 'When you meet with a vendor sales person, in general how often are they prepared for the meeting with you in the following ways?' (VERBATIM)"
Q8PAIRS = (Q8STEM + ": P1 Q8_1 'Knowledgeable about their company and products' × not Q8_3 'Knowledgeable about my specific business'; P2 Q8_1 × not Q8_5 'Understands my issues "
           "and where they can help'; P3 (control) Q8_7 'Has relevant examples or case studies to share with me' × not Q8_4 'Can relate to my role and responsibilities in the "
           "organization' — 'Frequently'")
Q8ALL = Q8STEM + ": Q8_1 … Q8_7 (seven arrivals; 'Other' left out) — 'Frequently'"
Q8MAP = Q8STEM + ": Q8_1 … Q8_7 × Never / Rarely / Occasionally / Frequently"
Q13 = ("Q13 'How important and differentiating are the following for a meeting with a vendor sales person?' (VERBATIM, abridged): Q13_1 'Is structured as a conversation, not a "
       "PowerPoint presentation.' … Q13_9 'Provides me with a new or better way to approach my problem.' — 'Important, and a differentiator'")
Q8Q12 = ("Q8_3 'Knowledgeable about my specific business' and Q8_1 'Knowledgeable about their company and products' (frequently) × Q12_6 'The content feels like it's written "
         "for people like me.', Q12_5 'The materials provided are relevant and useful to me.', Q12_4 'The material is more focused on style than substance.', Q12_1 'Much of the "
         "material is useless.' (agree or strongly agree) (VERBATIM)")
WRITTEN = ("Q21 'What most differentiates a vendor/supplier from their competition?'; Q22/Q23 'Thinking about all of your vendors/suppliers, which 3 companies have sales teams you find MOST / LEAST effective…'; "
           "Q24/Q25 'Thinking about your BEST / WORST vendor/supplier relationships, who is your primary point of contact…and why?' (VERBATIM, abridged); Q7_Other 'please specify' answers")
GELMAN = "Gelman, A., Carlin, J. B., Stern, H. S., Dunson, D. B., Vehtari, A., & Rubin, D. B. (2013). Bayesian Data Analysis (3rd ed.). CRC Press"
ROBINSON = "Robinson, W. S. (1950). Ecological correlations and the behavior of individuals. American Sociological Review 15(3), 351–357"
SPEARMAN = "Spearman, C. (1904). American Journal of Psychology 15(1), 72–101"
NODF_CIT = ("Almeida-Neto, M., Guimarães, P., Guimarães, P. R., Loyola, R. D., & Ulrich, W. (2008). A consistent metric for nestedness analysis in ecological systems: "
            "reconciling concept and measurement. Oikos 117(8), 1227–1239; Strona, G., Nappo, D., Boccacci, F., Fattorini, S., & San-Miguel-Ayanz, J. (2014). A fast and unbiased "
            "procedure to randomize ecological binary matrices with fixed row and column totals. Nature Communications 5, 4114; Ulrich, W., & Gotelli, N. J. (2007). Null model "
            "analysis of species nestedness patterns. Ecology 88(7), 1824–1831")


def outs(oid, *names):
    return "; ".join(O + f"{oid}_{n}" for n in names)


ROWS = [
    ["L20261220-01", "analytical", "LM24", "Fréchet bounds: the smallest share of decision-makers whose salespeople frequently arrive knowing the vendor's side but not theirs (Q8, Agree), in every group",
     "Fréchet, M. (1951). Sur les tableaux de corrélation dont les marges sont données. Annales de l'Université de Lyon, Section A, 14, 53–77; Hoeffding, W. (1940). Masstabinvariante Korrelationstheorie. Schriften des Mathematischen Instituts der Universität Berlin 5, 181–233; Manski, C. F. (2003). Partial Identification of Probability Distributions. Springer",
     "DS07:Q8_1__topbox+Q8_3__topbox; DS07:Q8_1__topbox+Q8_5__topbox; DS07:Q8_4__topbox+Q8_7__topbox",
     "method candidate LM24, unchanged (E7), checked by the same rules: the item pairs are DS07 combinations in valid.csv — two items of one question, same scale, same base, same people (R01, R11 not engaged); bounds from margins only, nothing assumed within a person (R04 not engaged); each group read against itself (R06 not engaged); n < 25 shown only (R05); pairs and the 'frequently' cut fixed before results",
     "run", "Yesterday the margins forced one decision-maker in six to hold two opposite verdicts on vendor material. Rotated to what salespeople arrive with: from the margins alone, how many decision-makers must meet salespeople who frequently know their own company and products but not frequently the decision-maker's business or issues — in every kind of decision-maker?",
     "Agree", f"All 319; {G39}; {CROSS}", Q8PAIRS, "Each kind of decision-maker, meeting a salesperson prepared on one side of the table",
     "Fréchet lower bound max(0, a − b) and upper bound min(a, 1 − b) on the share with the vendor-side item frequent and the customer-side item not; conservative lower bound from one-sided 97.5% Wilson limits; independence product as reference only",
     "Whether the salesperson who arrives 'prepared' is prepared on the decision-maker's side at all", "inversion; mirror",
     "vendor's side ↔ decision-maker's side of the same preparation (inside one question), across every segment key", "Our reps are prepared: they know our products cold (lexicon L11: account research; call prep)",
     "Bounds, not estimates: the true joint share lies between the bounds; 'frequently' is the top of a four-point frequency scale; groups of different dimensions share respondents (R07)",
     S + "L01_lm24_knows_their_side.py", outs("L20261220-01", "bounds.csv", "bounds.svg", "summary.csv")],
    ["L20261220-02", "analytical", "DS07", "Difference between two items of the same question, inside each headquarters country: the order of what salespeople frequently arrive with (Q8)",
     "Agresti, A. (2013). Categorical Data Analysis (3rd ed.). Wiley (register); worst-case bound standard of Scott's review of 2026-12-03; Kendall, M. G. (1938). A new measure of rank correlation. Biometrika 30(1/2), 81–93",
     "DS07:Q8_i__topbox+Q8_j__topbox for all 21 pairs of Q8_1 … Q8_7 (listed in the data file)",
     "valid (valid.csv): two items of one question, same scale, same base (R01, R11 not engaged); robust only beyond the worst-case standard error for two shares of the same people (no within-person assumption, R04 not engaged); each country read inside itself, never tested against another (R06 not engaged); Canada (7) left out (R05)",
     "run", "Germany departs from all decision-makers most at Agree (L20261219-03), but divergence does not say how. Inside each country: which arrival leads and which trails — and does the products-first order of all 319 hold in Germany?",
     "Agree", "France, Germany, United Kingdom (54 each), United States (150); all 319 as reference", Q8ALL, "Each headquarters country, item against item, read inside itself",
     "Per country: 21 differences of 'frequently' shares, robust beyond 1.96 × worst-case SE; rank of the seven items; Kendall's tau with the all-319 order (descriptive)",
     "Whether a vendor's preparation habit — products first — is what decision-makers meet everywhere", "rotation; inversion",
     "headquarters country, inside one question at the Agree gate (vendor's side ↔ decision-maker's side)", "Preparation is a global playbook: product training first (lexicon L11)",
     "Counts not needed (shares and bases); the worst-case bound is conservative; countries of 54 can show only large gaps; Kendall's tau is descriptive",
     S + "L02_ds07_q8_inside_country.py", outs("L20261220-02", "pairs.csv", "order.csv", "dots.svg", "summary.csv")],
    ["L20261220-03", "analytical", "LM23", "Key word in context: who vouches for a vendor in decision-makers' own words — the vendor's door-opener words (referral, introduction, peers, references) beside words of standing (trust, reputation), Q21–Q25",
     "Luhn, H. P. (1960). Key word-in-context index for technical literature (KWIC index). American Documentation 11(4), 288–295; Sinclair, J. (1991). Corpus, Concordance, Collocation. Oxford University Press",
     "(method candidate LM23, unchanged; written answers only)",
     "method candidate LM23, unchanged (E7), checked by the same rules: written text only, no structured share joined (R08 not engaged); counts are answers, not people; no respondent attribute (R04 not engaged); term classes, window and display rule fixed before reading; the third-party reading of each hit authored after the concordance and stated; no test",
     "run", "On Q7 a trusted colleague's referral is a minority reason for taking an appointment everywhere (PT69). In their own words, about what sets a vendor apart and about their best and worst relationships, does anyone else — a referrer, a peer, a reference — vouch for a vendor at all?",
     "All gates (written)", "1,403 answers to Q21–Q25 (non-answers excluded): differentiator, best, worst; four 'please specify' answers to Q7", WRITTEN + "; term classes: referral (refer, referral, recommend, introduce …); peers and references; reputation; trust",
     "The decision-maker's own sentence about who or what stands behind a vendor", "Answers by term class and frame (per 100 answers); collocates within four words; every door-opener hit read in context (VERBATIM)",
     "Whether the vendor's door-opener — someone else vouching — is part of how decision-makers describe vendors at all", "inversion; mirror",
     "vendor vocabulary ↔ decision-maker vocabulary (written): who vouches for the vendor", "Warm introductions and referrals open doors; social proof sells (lexicon L07: warm intro; referral)",
     "Exact-token matching; word senses read by hand after matching (INFERRED); small counts; frames written by partly the same people; counts are answers, not people (R08)",
     S + "L03_lm23_who_vouches.py", outs("L20261220-03", "terms.csv", "lines.csv", "hits.csv", "q7_other.csv", "vouch.svg", "summary.csv")],
    ["L20261220-04", "analytical", "LM06", "Cochran–Armitage trend along how often decision-makers meet salespeople, for every yes/no answer from Baseline to Case",
     "Cochran, W. G. (1954). Some methods for strengthening the common χ² tests. Biometrics 10(4), 417–451; Armitage, P. (1955). Tests for linear trends in proportions and frequencies. Biometrics 11(3), 375–386; Benjamini, Y., & Hochberg, Y. (1995). JRSS B 57(1), 289–300",
     "IS03:<item> for every item behind the 70 measures (valid.csv; listed in the data file)",
     "method candidate LM06, unchanged (E7): one ordered, non-overlapping dimension (R06), every group n >= 25 (R05); each measure tested on its own, nothing added or differenced across questions (R01); tested only when every expected count >= 5 (R15); BH across all tests; measure set fixed before results",
     "run", "The vendor's view: more touches build the relationship. Along how often decision-makers meet salespeople, does any answer from Baseline to Case rise or fall — and at which gate?",
     "Baseline → Case", "Contact frequency: between once a quarter and once a month (148), between once a month and once a week (115), once a week or more (56); 70 yes/no measures",
     "every engine headline yes/no measure on the whole base (Q3, Q4, Q8 top box; Q12, Q19 top two; Q13 differentiator; Q18 self-built) and every several-answer option (Q1, Q7, Q11, Q15), 'Other' and 'Don't know' left out",
     "Decision-makers ordered by how often they meet salespeople, walked along the gates", "Trend z (1 df) and departure from trend (1 df) per measure; BH; count of measures with a trend by gate; direction read as better or worse per measure (authored before results, INFERRED)",
     "Whether more meetings with salespeople change what decision-makers experience", "identity; translation",
     "how often decision-makers meet salespeople (exposure), along the gates Baseline → Case", "More touches, better relationship (lexicon L05: cadence; touches)",
     "Counts reconstructed from group shares; three groups only; one-answer questions without a yes/no measure left out (P20261220-02); groups, not people (R07)",
     S + "L04_lm06_contact_trend_gates.py", outs("L20261220-04", "trends.csv", "by_gate.csv", "trend.svg", "summary.csv")],
    ["L20261220-05", "analytical", "BY01", "Posterior for a share: is 'important, and a differentiator' a majority answer for each meeting quality (Q13, Vision), in every group?",
     f"{GELMAN}, ch. 2 (register)", "BY01:Q13_k__differentiator, k = 1 … 9",
     "valid (valid.csv): one item, one group at a time, uniform prior; each group read against 0.5 only, never against another group (R06 not engaged); n < 25 shown only (R05); thresholds and item classes fixed before results",
     "run", "The vendor's view: teaching sets our meeting apart. Per group, against the half line: which qualities does a majority call a differentiator — and is there any kind of decision-maker for whom teaching is one?",
     "Vision", f"All 319; {G39}; {CROSS}", Q13, "Each kind of decision-maker, saying what would set a meeting apart",
     "Beta posterior (uniform prior): 95% interval, P(share > 0.5); 'majority' beyond 0.95, 'minority' below 0.05; item classes substance / form / teaching (INFERRED)",
     "Whether a vendor that leads with insight is leading with what any kind of decision-maker calls a differentiator", "identity; rotation",
     "the vendor's teaching claim ↔ the decision-maker's substance, across every segment key", "Challenge and teach: insight differentiates (lexicon L28: educating the customer; thought leadership)",
     "Counts reconstructed from group shares; 'differentiator' is the top of a three-point scale; groups share respondents across dimensions (R07)",
     S + "L05_by01_q13_majority_differentiator.py", outs("L20261220-05", "posteriors.csv", "grid.svg", "summary.csv")],
    ["L20261220-06", "holistic", "CM01", "Correspondence analysis of Q8 (Agree): one map of 39 kinds of decision-maker and what salespeople arrive with",
     "Greenacre, M. (2007). Correspondence Analysis in Practice (2nd ed.). Chapman & Hall (register); Greenacre, M. (2017). Correspondence Analysis in Practice (3rd ed.). CRC Press",
     "CM01:Q8_1+Q8_2+Q8_3+Q8_4+Q8_5+Q8_6+Q8_7",
     "valid_with_condition (valid.csv): one question, one scale, one base (R01, R11 not engaged); R07 groups, not people; subsample null and axis orientation fixed before results; items treated as independent in the null (R04) — p descriptive",
     "run", "Along which axis do the 39 groups separate in what salespeople arrive with — the vendor's side against the decision-maker's side, or simply more against less preparation — which segment keys carry it, and where does Germany sit?",
     "Agree", G39, Q8MAP, "All the vendor's segments at once, on what the salesperson arrives with",
     "Total inertia against 999 subsamples of the 319; axis shares; contributions of answers and groups; contributions summed by dimension",
     "Whether the salesperson's preparation differs by kind of decision-maker, and along which line", "rotation; inversion",
     "every segment key of the vendor's map, at the Agree gate (correspondence topology)", "Preparation is one skill, more or less of it (lexicon L11)",
     "Counts reconstructed from group shares; items independent in the null; scaling by group size; groups share respondents across dimensions (R07)",
     S + "L06_cm01_arrival_map.py", outs("L20261220-06", "coords.csv", "inertia.csv", "map.svg", "summary.csv")],
    ["L20261220-07", "holistic", "CM04", "Received beside received across groups: what salespeople arrive with (Q8, Agree) and what vendor material is like (Q12, Vision) — the person and the paper",
     f"{ROBINSON} (register); {SPEARMAN}; Anderson, M. J., & ter Braak, C. J. F. (2003). J. Statist. Comput. Simul. 73(2), 85–113",
     "CM04:Q8_3__topbox+Q12_6__top2; CM04:Q8_3__topbox+Q12_5__top2; CM04:Q8_1__topbox+Q12_4__top2; CM04:Q8_1__topbox+Q12_1__top2",
     "valid_with_condition (valid.csv): R07 groups, not people (ecological); each measure on its own axis, ranked across groups, never subtracted (R01, R11); pairs fixed before results; no direction predicted",
     "run", "The vendor builds two channels — the salesperson and the content. Across groups: where salespeople more often arrive knowing the decision-maker's business, is the material more often relevant and written for them; where they arrive knowing their products, is it more often style over substance?",
     "Agree → Vision", G39, Q8Q12, "The published groups, each seen twice: the salesperson who arrives and the material that arrives",
     "Spearman rank correlation across 39 groups; p from 9,999 restricted permutations within dimension; BH across four correlations",
     "Whether the vendor's two channels tell the decision-maker the same thing", "translation; mirror",
     "received (Q8, person) ↔ received (Q12, paper), Agree → Vision, across groups", "Sales and marketing are separate functions with separate content (lexicon L11; Q12 stem: collateral, case studies)",
     "Ecological (R07): groups, not people — says nothing about whether the same decision-maker meets both; groups of different dimensions share respondents",
     S + "L07_cm04_arrival_and_material.py", outs("L20261220-07", "groups.csv", "pairs.csv", "scatter.svg", "summary.csv")],
    ["L20261220-08", "holistic", "LM25", "Bibliographic coupling of the lab's readings, re-read one day on: do the families hold with the cells of 2026-12-19?",
     "Kessler, M. M. (1963). Bibliographic coupling between scientific papers. American Documentation 14(1), 10–25; Clauset, A., Newman, M. E. J., & Moore, C. (2004). Physical Review E 70, 066111; Newman, M. E. J. (2006). PNAS 103(23), 8577–8582; Strona, G., et al. (2014). Nature Communications 5, 4114; Hubert, L., & Arabie, P. (1985). Comparing partitions. Journal of Classification 2(1), 193–218",
     "(cross-run; method candidate LM25, unchanged, on the lab's meta-matrix through 2026-12-19)",
     "method candidate LM25, unchanged (E7): reads only the lab's own evidence cells (no survey or written count is computed); states no quantity about decision-makers (R12 for any interpretation); null, community rule and the stability measure fixed before results",
     "run", "Yesterday the readings formed about seven families beyond a fixed-margins null. One day on, with 25 more cells and five new readings: do the families hold, which readings move, and where does the PT07–PT02 tension sit?",
     "All gates", "72 patterns and the outputs of the lab's meta-matrix through 2026-12-19", "the patterns and the outputs that hold evidence cells for them",
     "The lab's own evidence, read as a network of readings, one day on", "Coupling weight = shared outputs; greedy modularity; 200 curveball randomisations; betweenness; tensions; adjusted Rand index with yesterday's families",
     "Whether what the lab says about decision-makers is a stable account or a property of the day", "rotation; translation",
     "every operation and line used so far (cross-run), read as a network, one day on", "—",
     "A reading about the lab's own evidence; families depend on which outputs the lab chose to run; today's cells are not included",
     S + "L08_lm25_families_again.py", outs("L20261220-08", "edges.csv", "families.csv", "tensions.csv", "moves.csv", "network.svg", "summary.csv")],
    ["L20261220-09", "holistic", "LM26", "Nestedness (NODF) of where kinds of decision-maker depart from all 319, along the gates: are later departures nested in Access?",
     NODF_CIT, "(new method candidate LM26 on the IN02 cells of L20261213-09: IN02:<item> × 39 groups)",
     "new method (E7), checked by the same rules: reads the committed IN02 cells of L20261213-09 unchanged (combinations in valid.csv); no new survey count; groups, not people (R07); the matrix and its threshold, the null and the gate reading fixed before results",
     "run", "PT07 says geography separates groups, chiefly at Access; PT02 says from Agree to Case the experience is largely the same whoever the decision-maker is. Are the groups that depart past Access the same groups that depart at the door — one nested structure — or different groups?",
     "Baseline → Case", "39 groups × 50 questions (1,950 cells of L20261213-09)", "every one-answer or grid question Q2–Q20 with an IN02 combination; a cell = the group's answers depart from all 319 beyond the subsample null",
     "All the vendor's segments at once, walked along the gates as one matrix", "NODF (rows, columns, total) against 999 curveball randomisations (fixed margins); containment of each later gate's departing groups in Access's, against the null; BH-only sensitivity",
     "Whether a vendor that segments its approach at the door has segmented the rest of the journey", "translation; rotation",
     "every segment key, along the gates Baseline → Case (topology of departures)", "Segment once at the top of the funnel; the persona carries through (lexicon L05, L09)",
     "Departure cells inherit the limits of L20261213-09 (reconstructed counts; subsample null); a fixed-margins null is conservative for nestedness; groups share respondents (R07)",
     S + "L09_lm26_nested_departures.py", outs("L20261220-09", "incidence.csv", "containment.csv", "nodf.svg", "summary.csv")],
    ["L20261220-10", "holistic", "LM04", "Conceptually ordered meta-matrix across outputs (cross-case display), updated with today's cells",
     "Miles, M. B., Huberman, A. M., & Saldaña, J. (2014). Qualitative Data Analysis: A Methods Sourcebook (3rd ed.). SAGE, ch. 7–8", "(cross-run; method candidate LM04)",
     "states no quantity of its own (R12); status rule fixed 2026-12-04, unchanged; written beside structured is colour and never counts; earlier cells read unchanged from inputs/",
     "run", "Which readings now recur from another vantage point, on other questions, after today's analyses — and which met a limit?",
     "All gates", "every earlier lab output (2026-12-03 to -19), P6.S10 and Phase 5, plus today's nine", "the readings (patterns) and the evidence cells behind them",
     "The lab's own evidence, read across runs", "Status per pattern: emerging (>= 2 supporting outputs, >= 2 vantages, >= 2 source questions), candidate, withdrawn",
     "Whether a reading about decision-makers holds when seen from another side", "translation; rotation; inversion; mirror",
     "every operation and line used so far (cross-run)", "—", "Roles of cells are authored (INFERRED); the status rule counts vantages, not effect sizes",
     S + "L10_lm04_pattern_update.py", outs("L20261220-10", "meta_matrix.csv", "meta_matrix.svg", "summary.csv")],
    # ---------------------------------------------------------------- proposal_only
    ["P20261220-01", "proposal_only", "LM24", "Fréchet bounds across two questions: a salesperson who knows their products (Q8_1, Agree) and material that is style over substance (Q12_4, Vision)",
     "Fréchet, M. (1951); Manski, C. F. (2003). Partial Identification of Probability Distributions. Springer", "LM24:Q8_1__topbox+Q12_4__top2",
     "rejected (R01): a + b − 1 is arithmetic between results of different questions and answer formats; across groups the pair is read as ranks only (L20261220-07)", "proposal_only",
     "How many decision-makers meet both a product-prepared salesperson and style-over-substance material — the same person, both channels?",
     "Agree → Vision", "", "", "", "", "", "translation", "person ↔ paper, across questions", "", "Blocked by rule; respondent-level structured data would answer it directly", "", ""],
    ["P20261220-02", "proposal_only", "LM06", "Trend along contact frequency for the one-answer frequency questions: valuable meetings (Q9), accepting follow-on meetings (Q10), choosing the vendor who turned a vision into a path (Q16)",
     "Cochran, W. G. (1954); Armitage, P. (1955); Agresti, A. (2013). Categorical Data Analysis (3rd ed.). Wiley, §2.5 (linear-by-linear association)", "LM06:Q9__topbox; LM06:Q10__topbox; LM06:Q16__topbox",
     "not expressible: the data register holds no yes/no measure (top box) for Q9, Q10 or Q16, so L20261220-04 left them out rather than cut them after the fact", "proposal_only",
     "Are meetings more often valuable, and followed up, for decision-makers who meet salespeople more often?",
     "Agree → Vision", "", "", "", "", "", "translation", "exposure ↔ value of the meeting", "", "Gap: __topbox fields for the SC-FREQ4 one-answer items in the data register (fix/ branch to scripts/p6_build_inventory.py)", "", ""],
    ["P20261220-03", "proposal_only", "CM04", "Engine gaps carried: CM04 with any Q7 item (P20261219-04); CM04 Q8 × Q14 (P20261219-05); Q19 top-box field (P20261219-02)",
     f"{ROBINSON}; {SPEARMAN}", "CM04:Q7_4+Q4_2__topbox; CM04:Q8_k__topbox+Q14; CM04:Q12_k__top2+Q19_k__topbox",
     "not expressible (carried): valid.csv holds no CM04 combination with Q7 items or of Q8 with Q14, and the data register no Q19 top-box field", "proposal_only",
     "Carried unchanged so the gaps stay visible: the referral read both ways across groups; arrival beside agenda; material beside the help called very important.",
     "Access → Case", "", "", "", "", "", "rotation; translation", "across groups", "", "Gap: fix/ branch to scripts/p6_build_inventory.py (carried since 2026-12-18 and -19)", "", ""],
]

NEW_CANDIDATES = [{
    "method_id": "LM26", "discipline": "Ecology; network science",
    "method": "NODF nestedness of a groups × questions departure matrix against a fixed-margins (curveball) null, with gate containment",
    "question": "Are the groups that depart from the whole on some questions a subset of those that depart on others — one ordered structure along the gates — or different groups at different gates?",
    "arity": "groups × questions incidence (departure cells of a committed IN02 output)", "formats": "binary cells", "min_level": "nominal (binary)", "needs_partition": "no",
    "operation": "translate; rotate", "needs_respondent_level": "no",
    "output": "NODF (total, rows, columns) with rows and columns sorted by fill; z and one-sided p against curveball randomisations keeping every group's and every question's number of departures; per later gate, the share of departing groups that also depart at Access, against the null; a sensitivity on corrected cells",
    "caveat": "Reads departures, not effect sizes; a fixed-margins null is conservative for nestedness; inherits the limits of the IN02 cells it reads; groups share respondents (R07)",
    "citation": NODF_CIT,
    "prerequisites_testable": "(1) the departure cells are read unchanged from a committed IN02 output with its checksum; (2) the departure threshold is fixed before results; (3) only usable groups (n >= 25) of non-overlapping dimensions; (4) the null keeps row and column totals and its seed is fixed; (5) no survey count is recomputed",
    "origin": "new (analysis lab)", "proposed_on": DATE, "first_used_by": "L20261220-09", "status": "candidate — not in method_register.csv; for Scott"}]
REUSE = {"LM04": ("L20261220-10", "used again unchanged by"), "LM23": ("L20261220-03", "used again unchanged by"), "LM24": ("L20261220-01", "used again unchanged by"),
         "LM25": ("L20261220-08", "used again unchanged by"), "LM06": ("L20261220-04", "used again unchanged by")}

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
