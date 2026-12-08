#!/usr/bin/env python3
"""write_analyses.py — the authored catalogue of the 2026-12-07 run: one row per analysis (and per proposal_only item), with
Scott's five-part frame (scope, items compared, vantage point, scale, stakes for the customer), the operation and the line of
demarcation. Text here is authored, not computed: it holds no result numbers (those live in each output's data file and are
read by build_report.py). Question wording quoted VERBATIM from 01_instrument_reconstruction/question_map.csv.
Also appends today's two new method candidates (LM07, LM08) to exploration/lab/method_candidates.csv if they are not there yet,
and notes LM04's unchanged re-use.
Usage: python3 -I exploration/lab/runs/2026-12-07/scripts/write_analyses.py
"""
import csv
from pathlib import Path

RUN = Path(__file__).resolve().parents[1]
ROOT = Path(__file__).resolve().parents[5]
S = "exploration/lab/runs/2026-12-07/scripts/"
O = "exploration/lab/runs/2026-12-07/outputs/"
F = ["output_id", "lane", "method_id", "method", "citation", "combo_id", "rule_check", "status", "question", "gate", "scope", "items_compared",
     "vantage_point", "scale", "stakes_for_customer", "operation", "line_of_demarcation", "vendor_view_INFERRED", "limits", "script", "outputs"]
Q6 = "Q6 'In a typical week, how many vendor sales person appointments do you accept?' (VERBATIM)"


def outs(oid, *names):
    return "; ".join(O + f"{oid}_{n}" for n in names)


ROWS = [
    ["L20261207-01", "analytical", "DS05", "Mean score of an ordinal scale (here a count)",
     "Stevens, S. S. (1946). On the theory of scales of measurement. Science 103, 677–680; Jamieson, S. (2004). Likert scales: how to (ab)use them. Medical Education 38, 1217–1218",
     "DS05:Q6; DS01:Q6", "valid (valid.csv): DS05 passes on Q6 only — the one count question; groups below n = 25 shown in the data file, not described (R05); groups described side by side, not tested", "run",
     "How many vendor appointments does 'the average decision-maker' accept in a week — and how well does that average describe the typical one, in every group?",
     "Access", "All 319 and 39 groups (n >= 25) of 11 non-overlapping dimensions", Q6 + "; values as written, 0 to 80",
     "The decision-maker deciding how much of their week to give salespeople", "Appointments a week: mean with a 95% percentile bootstrap interval; median; share accepting none or one",
     "Whether planning on an 'average customer' describes anyone the vendor will actually meet",
     "identity; rotation", "the average decision-maker taken at its word; every non-overlapping dimension",
     "Plan to the average customer; build the persona (lexicon L01: ideal customer profile; persona)",
     "Counts reconstructed as round(share × n); one answer of 80 a week pulls the mean (reported with and without it); Q6 counts appointments with any vendor; intervals describe, they do not compare groups that share people",
     S + "L01_ds05_q6_mean_appointments.py", outs("L20261207-01", "q6_means.csv", "q6_distribution.csv", "q6_means.svg", "summary.csv")],
    ["L20261207-02", "analytical", "LM07 (new)", "Size-biased (weighted) distribution",
     "Patil, G. P., & Rao, C. R. (1978). Weighted distributions and size-biased sampling with applications to wildlife populations and human families. Biometrics 34(2), 179–189; Feld, S. L. (1991). Why your friends have more friends than you do. American Journal of Sociology 96(6), 1464–1477",
     "LM07 on Q6 (method candidate; DS01:Q6 and DS05:Q6 in valid.csv)", "method candidate (not in the engine), prerequisites checked: one count field (Q6, numeric, R02) weighted by itself only — no other question's result is weighted (R01); groups of one non-overlapping dimension at a time (R06); groups below n = 25 shown, never compared (R05); group-level description (R07)", "run",
     "A vendor learns about decision-makers from the meetings it gets. If meetings come from decision-makers in proportion to the appointments they accept, who is in those meetings — compared with who the decision-makers are?",
     "Access", "All 319; every non-overlapping dimension (all groups enter the totals; 39 with n >= 25 described)",
     Q6 + "; each group's share of decision-makers set beside its share of appointments",
     "The vendor, looking at decision-makers through its own meetings (inverted against the 319 asked)", "Share of decision-makers vs share of appointments, by Q6 value and by group (95% bootstrap interval)",
     "Whether what a vendor learns from its meetings describes the customers it is not meeting",
     "inversion", "the vendor's meetings vs the decision-makers asked (size-biased)",
     "Our meetings tell us what customers think (lexicon L09: meeting set; appointment booked; qualified lead)",
     "Model assumption (INFERRED): meetings are drawn from all accepted appointments in proportion; 9% accept none and are never met; one answer of 80 is reported with and without; describes groups, not people",
     S + "L02_lm07_meeting_weighted_view.py", outs("L20261207-02", "meeting_weighted.csv", "group_mix.csv", "meeting_weighted.svg", "summary.csv")],
    ["L20261207-03", "analytical", "EC03", "Transaction costs",
     "Williamson, O. E. (1985). The Economic Institutions of Capitalism. Free Press",
     "EC03:Q12_1 … EC03:Q12_9; EC03:Q17; EC03:Q18; DS03:Q12_1 … DS03:Q12_9; IS01:Q12_1__top2 … IS01:Q12_9__top2; DS01:Q17; DS01:Q18; IS03:Q12_1 … IS03:Q12_9; IS03:Q17; IS03:Q18",
     "valid_with_condition (valid.csv): EC03 is a lens with no quantity of its own (R12) and speaks to Vision and Case only (R13); numbers are DS03/DS01 shares; Q12 items share stem, scale and base (R11), compared only beyond the worst-case SE; Q12, Q17 and Q18 on separate panels, never combined (R01); function groups do not overlap (R06), BH across 11 tests", "run",
     "When vendor material arrives and a business case has to be made, what work falls to the decision-maker — and what work does the material save?",
     "Vision → Case", "All 319; function (IT 160, business 159)",
     "Q12 'During a long and complex sales cycle, vendors often provide you with a variety of materials, such as collateral, case studies, data sheets, and ROI calculators…' nine statements (Agree + Strongly agree); Q17 'Which of the following best describes the process of developing a business case…'; Q18 '…how well those materials helps you develop convincing reasons to invest?' (VERBATIM, abridged)",
     "The decision-maker doing the work the material creates or saves", "Share agreeing (Q12, Wilson 95%); share choosing grouped options (Q17, Q18)",
     "Whether the content a vendor counts as delivered is, for the decision-maker, an asset or a chore",
     "translation; inversion", "decision-maker's work with material, Vision → Case; content delivered vs work created",
     "Content and collateral move the deal forward (lexicon L16: collateral; content; enablement assets; L20: business case; ROI calculator)",
     "Steps and cost sides are a judgement fixed before reading the numbers (INFERRED); Q12 asks about material 'in general', across vendors; the two-proportion tests read the parent item's IS03 combination (precedent: LM06, 2026-12-06)",
     S + "L03_ec03_material_to_case_costs.py", outs("L20261207-03", "costs.csv", "pairs.csv", "function.csv", "costs.svg", "summary.csv")],
    ["L20261207-04", "analytical", "MK02", "Satisfiers and dissatisfiers from accounts",
     "Johnston, R. (1995). The determinants of service quality: satisfiers and dissatisfiers. International Journal of Service Industry Management 6(5), 53–71; Kano, N., Seraku, N., Takahashi, F., & Tsuji, S. (1984). Attractive quality and must-be quality. Journal of the Japanese Society for Quality Control 14(2), 39–48",
     "MK02:CODE:behaviour", "valid (valid.csv); written answers only, no survey share (R08); best vs worst separated only beyond the worst-case standard error (same people write both frames); no role level or stakeholder type on any respondent", "run",
     "Is the worst vendor relationship the mirror image of the best — or do different behaviours win and lose?",
     "Relationship (cross-gate)", "Decision-makers with a codable answer: best (Q22 or Q24), worst (Q23 or Q25), abstract (Q21)",
     "Q22/Q23 'which 3 companies have sales teams you find MOST / LEAST effective…why'; Q24/Q25 'Thinking about your BEST / WORST vendor/supplier relationships, who is your primary point of contact…and why?' (VERBATIM, abridged); Phase 5 behaviour codes",
     "The decision-maker remembering what won and what lost them", "Share of decision-makers naming each behaviour in the frame; class fixed in advance",
     "Whether fixing what customers complain about earns what they praise",
     "mirror", "best ↔ worst (written): satisfiers vs dissatisfiers",
     "Win/loss: fix the reasons we lose and we win (lexicon L26: win/loss analysis; sales effectiveness)",
     "One coder (INFERRED, blind-checked in Phase 5); half the decision-makers wrote a codable best answer; Q22/Q23 ask for companies first, so many answers name only companies; thresholds fixed before counting",
     S + "L04_mk02_satisfiers_dissatisfiers.py", outs("L20261207-04", "behaviour_classes.csv", "mirror.svg", "summary.csv")],
    ["L20261207-05", "analytical", "QL01", "Qualitative content analysis (means–end layer)",
     "Mayring, P. (2014). Qualitative Content Analysis: Theoretical Foundation, Basic Procedures and Software Solution. SSOAR; Gutman, J. (1982). A means-end chain model based on consumer categorization processes. Journal of Marketing 46(2), 60–72",
     "QL01:CODE:meansend; QL01:CODE:behaviour; QL01:CODE:attribution", "valid (valid.csv); written answers only (R08); frames compared only beyond the worst-case standard error; no role level or stakeholder type on any respondent", "run",
     "How far up the ladder from 'what the vendor is or has' to 'what it did for us' do decision-makers write — in the abstract, about their best, and about their worst?",
     "Relationship (cross-gate)", "Codable answers: Q21, best (Q22 + Q24), worst (Q23 + Q25)",
     "Q21 'What most differentiates a vendor/supplier from their competition?' beside the best and worst questions (VERBATIM); Phase 5 means–end codes (attribute, consequence, value)",
     "The decision-maker putting the experience into words", "Share of answers that climb past the attribute to a consequence or value (Wilson 95%)",
     "Whether vendors hear from customers what their work did for them, or only what they are like",
     "translation; mirror", "up the means–end ladder; abstract vs best vs worst (written)",
     "Lead with features and capabilities; customers buy what we are (lexicon L03: value proposition; differentiation)",
     "One coder (INFERRED); a consequence can be negative ('wastes my time') — the code does not presume praise; counts of behaviours and attribution among climbing answers are descriptive",
     S + "L05_ql01_means_end_ladder.py", outs("L20261207-05", "ladder.csv", "climbers.csv", "ladder.svg", "summary.csv")],
    ["L20261207-06", "analytical", "SM01", "Base and routing audit",
     "Groves, R. M., Fowler, F. J., Couper, M. P., Lepkowski, J. M., Singer, E., & Tourangeau, R. (2009). Survey Methodology (2nd ed.). Wiley",
     "SM01 on the 106 asked structured fields with an SM01 combination in valid.csv", "valid (valid.csv); bases are counts, no statistic; written questions have no SM01 combination — their audit is P20261207-03, not run", "run",
     "At each gate, whom does the study's evidence come from — all 319, or only those a funnel would have kept?",
     "Target → Case", "All 319; 58 published groups, 39 with n >= 25",
     "Every asked structured field: its base, who was asked, and how many groups carry results",
     "The study's own vantage, set against a vendor's funnel", "Fields asked of all 319 vs a subset; groups with results per field",
     "Whether what is known about the Case is heard from everyone, or only from those who got that far with a vendor",
     "inversion; translation", "whom each gate is heard from: the study vs a vendor's funnel",
     "We learn about later stages from the deals that reach them (lexicon L09: meeting set; qualified lead; L23: stalled; no decision; closed-lost)",
     "An audit of the instrument, not a finding about decision-makers; the vendor's funnel is an INFERRED contrast, not measured here",
     S + "L06_sm01_who_answers_each_gate.py", outs("L20261207-06", "bases_by_gate.csv", "fields.csv", "who_answers.svg", "summary.csv")],
    ["L20261207-07", "analytical", "MT01", "Level-of-measurement classification",
     "Stevens, S. S. (1946). On the theory of scales of measurement. Science 103, 677–680",
     "MT01 on every asked field with an MT01 combination in valid.csv", "valid (valid.csv); fields below n = 25 rejected (R05) and written text (no engine combination) counted as not classified", "run",
     "At each gate, what does the decision-maker's answer allow a vendor to do with it — count it, order it, or average it?",
     "Target → Case", "Every asked structured field with an MT01 combination",
     "Each field's level of measurement and the statistics it permits",
     "The decision-maker's answer, as asked, set against a vendor's habit of scoring", "Fields by level per gate; fields that permit a mean",
     "Whether a vendor's averaged scores about customers rest on answers that can be averaged",
     "inversion; translation", "what the answers permit vs how a vendor scores; along the gates",
     "Score the customer; average the satisfaction (INFERRED; lexicon L01: persona; L26: sales effectiveness)",
     "An audit of the instrument, not a finding about decision-makers; the level is the one recorded in the data register",
     S + "L07_mt01_what_can_be_measured.py", outs("L20261207-07", "levels_by_gate.csv", "fields.csv", "levels.svg", "summary.csv")],
    ["L20261207-08", "holistic", "CM03", "Principal components of group profiles",
     "Jolliffe, I. T. (2002). Principal Component Analysis (2nd ed.). Springer",
     "CM03 on Q1, Q3 (top-two), Q4 (top-two), Q7, Q8 (top-two), Q11, Q12 (top-two), Q13 (differentiator), Q15, Q19 (top-two) — ten combinations in valid.csv",
     "valid_with_condition (valid.csv): R07 describes groups, not individuals; R05 groups below n = 25 left out; one question at a time, never pooled (R01); groups of different dimensions share people — no test", "run",
     "Question by question from Baseline to Case, along which line of demarcation do the published groups separate most — and does that line change along the gates?",
     "Baseline → Case", "39 groups (n >= 25) of 11 non-overlapping dimensions; ten questions",
     "Each question's items as shares per group (cuts from the variable dictionary)",
     "Every published group at once, question by question", "Group spread (percentage points); share of spread on the first component; separation of each dimension's groups relative to approximate sampling noise",
     "Whether 'who the customer is' (level, function, geography, size) changes what they experience — and at which gate",
     "translation; rotation", "every gate × every non-overlapping dimension (principal components)",
     "Segment by firmographics and title (lexicon L01: ideal customer profile; target account)",
     "Groups share people: description, not test; the noise ratio is approximate (items treated as independent; the first component is chosen to maximise spread, so ratios are inflated) — compare ratios across dimensions, not against 1",
     S + "L08_cm03_pca_across_gates.py", outs("L20261207-08", "pca_by_question.csv", "scores.csv", "pca_strips.svg", "summary.csv")],
    ["L20261207-09", "holistic", "LM04", "Conceptually ordered meta-matrix across outputs (pattern update)",
     "Miles, M. B., Huberman, A. M., & Saldaña, J. (2014). Qualitative Data Analysis: A Methods Sourcebook (3rd ed.). Sage, ch. 7–8",
     "LM04 (method candidate) over all earlier cells (inputs/from_2026-12-06/) and today's outputs", "method candidate; status rule unchanged since 2026-12-04; written beside structured never counts; 'tested' column reported, not used for status", "run",
     "Which readings of the decision-maker's experience now recur from a different vantage point or along a different line, on other questions?",
     "All gates", "20 patterns × 43 outputs (P6.S10, Phase 5, five lab runs)", "Every evidence cell, earlier and today",
     "The lab's own record, read across runs", "Status by the fixed rule; cell roles",
     "Which readings can be shown to a vendor as holding from more than one side",
     "cross-run pattern search", "all operations and lines used so far",
     "—", "Cell roles are a judgement read from each output's data (INFERRED); patterns stay exploration until Scott accepts them",
     S + "L09_lm04_pattern_update.py", outs("L20261207-09", "meta_matrix.csv", "meta_matrix.svg", "summary.csv") + "; exploration/lab/patterns.csv"],
    ["L20261207-10", "holistic", "LM08 (new)", "Formal concept analysis of the lab's evidence",
     "Wille, R. (1982). Restructuring lattice theory: an approach based on hierarchies of concepts. In I. Rival (Ed.), Ordered Sets (pp. 445–470). Reidel; Ganter, B., & Wille, R. (1999). Formal Concept Analysis: Mathematical Foundations. Springer",
     "LM08 on outputs/L20261207-09_meta_matrix.csv (method candidate)", "method candidate (not in the engine), prerequisites checked: binary context built from committed cells only; no decision-maker data read; attributes from SUPPORTS and ROBUSTNESS cells (COLOUR as its own attribute)", "run",
     "Which readings are seen from the same set of vantage points — and which combinations of vantage point has no reading come from yet?",
     "All gates", "19 patterns (not withdrawn) × 20 vantage attributes",
     "Each pattern's operations, answer form, gates and kinds of line, read from its evidence cells",
     "The lab looking at its own vantage points", "Formal concepts (extent, intent); attribute pairs no pattern holds",
     "Where the lab is still looking from one side only — so the next runs look from the other",
     "cross-run pattern search; inversion", "the lab's own vantages: operations × answer form × gates × lines",
     "—", "Line kinds are assigned by keyword from free text (INFERRED; rules in the script); the context reflects what the lab chose to run, not what is true of decision-makers",
     S + "L10_lm08_formal_concepts.py", outs("L20261207-10", "context.csv", "concepts.csv", "unseen_pairs.csv", "concepts.svg", "summary.csv")],
    # ---------------------------------------------------------------- proposal_only
    ["P20261207-01", "proposal_only", "EC05", "Monetary cost of lost or stalled decisions",
     "Dixon, M., & McKenna, T. (2022). The JOLT Effect. Portfolio (register citation)",
     "EC05 on Q15 / Q18", "needs_data (R09): the survey holds no revenue, cost or deal-value data; the 23 written purchase limits (Q20_2) are below n = 25 and carry no currency", "proposal_only",
     "What does a stalled or lost decision cost, in money?", "Vision, Case", "", "", "", "", "", "translation", "Vision → Case", "",
     "Would need money data (deal value, cost of delay) that this study never collected", "", ""],
    ["P20261207-02", "proposal_only", "LM07", "Size-biased view of what vendors hear (extension of L20261207-02)",
     "Patil, G. P., & Rao, C. R. (1978). Biometrics 34(2), 179–189",
     "LM07 weighting Q9 / Q10 / Q16 by Q6", "not runnable: weighting one question's result by another's is arithmetic across questions (R01), and a correct weighting needs each person's Q6 and Q9 together (R04)", "proposal_only",
     "If a vendor judges its meetings by the decision-makers it meets most, how much better do those meetings look than the decision-makers' own view?",
     "Access → Agree", "", "", "", "", "", "inversion", "the vendor's meetings vs the decision-makers asked", "",
     "Would need respondent-level structured answers (schema slot exists, ADR-009)", "", ""],
    ["P20261207-03", "proposal_only", "SM01", "Base and response audit of the written questions",
     "Groves, R. M., et al. (2009). Survey Methodology (2nd ed.). Wiley",
     "SM01 on Q21–Q25", "not expressible: valid.csv holds no SM01 combination for written fields (the engine audits structured fields only)", "proposal_only",
     "When asked about their worst vendor relationships, do more decision-makers fall silent (no answer, 'n/a', 'rather not say') than when asked about their best?",
     "Relationship (cross-gate)", "", "", "", "", "", "mirror", "best ↔ worst (written): who answers", "",
     "Gap: an engine entry for response audits of written fields (rule change through a fix/ branch); the corpus already flags non-answers and refusals (05_open_ended/corpus.csv)", "", ""],
    ["P20261207-04", "proposal_only", "MK01", "Importance–performance analysis (carried from P20261206-05)",
     "Martilla, J. A., & James, J. C. (1977). Journal of Marketing 41(1), 77–79",
     "MK01:Q13 (valued) × Q8 (received)", "not expressible: valid.csv holds no MK01 combination (R01, R11); and the 2026-12-03 review standard on valued vs received", "proposal_only",
     "Would a quadrant of what decision-makers call important against how often they receive it show where vendors over- and under-deliver?",
     "Agree, Vision", "", "", "", "", "", "mirror", "valued vs received", "",
     "Now also flagged by L20261207-10: 'valued vs received' is the line the lab has looked along least (one pattern); P6.S11 (PR #63) is the route the rules allow", "", ""],
]

LM07 = {"method_id": "LM07", "discipline": "Statistics (sampling theory)", "method": "Size-biased (weighted) distribution",
        "question": "If units are observed with probability proportional to a size (here: appointments accepted), how does the observed population differ from the population asked?",
        "arity": "one; cohort", "formats": "one (count)", "min_level": "numeric (count)", "needs_partition": "yes (the count's answer shares)", "operation": "describe; invert",
        "needs_respondent_level": "no",
        "output": "Share of units vs share of observations at each value; each group's share of units vs share of observations, with percentile bootstrap intervals",
        "caveat": "Rests on a stated sampling model (observation in proportion to the size); sensitive to extreme sizes (report with and without); describes groups, not people (R07)",
        "citation": "Patil, G. P., & Rao, C. R. (1978). Weighted distributions and size-biased sampling with applications to wildlife populations and human families. Biometrics 34(2), 179–189; Cox, D. R. (1969). Some sampling problems in technology. In N. L. Johnson & H. Smith (Eds.), New Developments in Survey Sampling (pp. 506–527). Wiley; Feld, S. L. (1991). American Journal of Sociology 96(6), 1464–1477",
        "prerequisites_testable": "(1) the weight is a count field with a DS05 combination in valid.csv (numeric, R02); (2) the field is weighted by itself only — no other question's result is weighted (R01); (3) groups taken one non-overlapping dimension at a time (R06), every group in the totals, groups below n = 25 shown not compared (R05); (4) the sampling model is stated on the visual; (5) results with and without the largest value; (6) no respondent-level data",
        "origin": "new (analysis lab)", "proposed_on": "2026-12-07", "first_used_by": "L20261207-02", "status": "candidate — not in method_register.csv; for Scott"}
LM08 = {"method_id": "LM08", "discipline": "Order theory; qualitative data analysis", "method": "Formal concept analysis",
        "question": "Which objects (here: the lab's patterns) share exactly which attributes (here: the vantages their evidence came from), and which attribute combinations are empty?",
        "arity": "lab record", "formats": "binary context derived from committed lab outputs", "min_level": "binary", "needs_partition": "no", "operation": "cross-run pattern search",
        "needs_respondent_level": "no",
        "output": "Formal context (objects × attributes); every formal concept (extent, intent); attribute pairs held by no object",
        "caveat": "The context reflects what the lab chose to run, not what is true of decision-makers; attribute coding from free text is a judgement (INFERRED); concepts are exact for the context given",
        "citation": "Wille, R. (1982). Restructuring lattice theory: an approach based on hierarchies of concepts. In I. Rival (Ed.), Ordered Sets (pp. 445–470). Reidel; Ganter, B., & Wille, R. (1999). Formal Concept Analysis: Mathematical Foundations. Springer",
        "prerequisites_testable": "(1) objects and attributes read only from committed lab files (meta-matrix, patterns.csv) and registers; (2) the attribute-coding rules are listed in the script; (3) withdrawn patterns excluded; (4) cells that never count (mirror, contrast) give no attribute, colour cells only 'colour:written'; (5) no decision-maker data read",
        "origin": "new (analysis lab)", "proposed_on": "2026-12-07", "first_used_by": "L20261207-10", "status": "candidate — not in method_register.csv; for Scott"}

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
    for new in (LM07, LM08):
        if not any(r["method_id"] == new["method_id"] for r in rows):
            rows.append({k: new.get(k, "") for k in cols})
    for r in rows:
        if r["method_id"] == "LM04":
            base = r["status"].split("; used again unchanged by L20261207-09")[0]
            r["status"] = base + "; used again unchanged by L20261207-09 (2026-12-07)"
    with open(mc, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
