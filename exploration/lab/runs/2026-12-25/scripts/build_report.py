#!/usr/bin/env python3
"""build_report.py — writes exploration/lab/runs/2026-12-25/report.md and index.html from committed files only: the catalogue
(analyses.csv), each output's summary and data files, exploration/lab/patterns.csv and method_candidates.csv. Every number in
the report and on the page is read from those files; readings are authored and tagged INFERRED. Structure carried from the
2026-12-24 run (commit 342eed4).
Usage: python3 -I exploration/lab/runs/2026-12-25/scripts/build_report.py  (after write_analyses.py and L01–L10)
"""
import base64
import html
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import pandas as pd  # noqa: E402

RUN = lc.RUNDIR
DATE = lc.RUN
A = pd.read_csv(RUN / "analyses.csv", keep_default_na=False)
P = pd.read_csv(lc.ROOT / "exploration/lab/patterns.csv", keep_default_na=False)
MC = pd.read_csv(lc.ROOT / "exploration/lab/method_candidates.csv", keep_default_na=False)
URL = (RUN / "artifact_url.txt").read_text().strip() if (RUN / "artifact_url.txt").exists() else ""


def S(oid):
    s = pd.read_csv(lc.OUT / f"{oid}_summary.csv", keep_default_na=False, dtype=str)
    return {r.metric: (r.value, r.note) for r in s.itertuples()}


# ---------------------------------------------------------------- results (numbers from files) and readings (INFERRED)
def r01():
    s = S("L20261225-01")
    res = (f"Bases: {s['bases'][0]} ({s['bases'][1]}). Q8 tests: {s['q8_tests'][0]} ({s['q8_tests'][1]}); beyond BH {s['q8_bh_below_05'][0]}; p < 0.05 {s['q8_p_below_05'][0]}. "
           f"Vice presidents below the other levels on {s['q8_vp_lower'][0]} of 7 Q8 items (direction only). Q8 'Frequently': {s['q8_by_item'][0]}. Q11 selected: {s['q11_by_item'][0]}. "
           f"Order inside Q8 — vice presidents: {s['order_q8_vp'][0]} ({s['order_q8_vp'][1]}); others: {s['order_q8_others'][0]}. Order inside Q11 — vice presidents: {s['order_q11_vp'][0]}. "
           f"Rank agreement: {s['rank_agreement'][0]}. Concept A (understanding my business issues): {s['link_A'][0]}. B (my role): {s['link_B'][0]}. C (the vendor's own story): {s['link_C'][0]}.")
    inf = ("Vice presidents get less of every kind of preparation, in the same order as everyone else. On all seven things a salesperson can arrive prepared with, "
           "fewer vice presidents than other levels say 'frequently' — none survives correction — while they rank the seven items almost exactly as the other levels "
           "do. Inside each question the same inversion holds for every level: what decision-makers value most (being shown that the salesperson understands their "
           "business issues, first of six) is what salespeople arrive with second least often, and what they value least (the demo, last of six) sits beside the item "
           "they receive most (the vendor's own company and products, first of seven). The vice president's gap is less of the same meeting, not a different one "
           "(PT39 support at the meeting; PT88, PT29 robustness).")
    return res, inf


def r02():
    s = S("L20261225-02")
    res = (f"Comparisons: {s['comparisons'][0]} ({s['comparisons'][1]}). Same / inconclusive / different — uniform prior: {s['uniform'][0]}; Jeffreys: {s['jeffreys'][0]}. Strong: {s['strong'][0]}. "
           f"By gate 'same': {s['by_gate_same'][0]}; 'different': {s['by_gate_different'][0]}. By line 'same': {s['by_line_same'][0]}. Against the TOST classes: {s['vs_tost'][0]}. "
           f"Gap among 'same': {s['same_abs_difference'][0]}. By the smaller group's n: {s['by_smaller_n'][0]}. Strongest differences: {s['different_uniform_list'][1]}.")
    inf = ("'The same' depends on how sameness is asked. Read as Bayes factors, about six in ten comparisons give moderate evidence that two kinds of decision-maker "
           "share one answer (seven in ten under the Jeffreys prior), and only about one in twenty-five evidence of a difference; at a ten-point margin yesterday, 21 "
           "of 3,705 were shown alike. Both readings are honest and they disagree because they ask different questions: the margin asks whether a gap a vendor would "
           "act on is ruled out; the diffuse prior asks whether one share fits better than two, and with small gaps and modest groups it usually does. Strong evidence "
           "for sameness stays rare (24 comparisons), and the strongest differences sit on the geography lines again. PT89's 'silence' holds for strong evidence and "
           "for a vendor-sized margin, not for every way of asking (PT89 limit; PT02, PT07 robustness).")
    return res, inf


def r03():
    s = S("L20261225-03")
    res = (f"Bases: {s['bases'][0]} ({s['bases'][1]}). Tests reported (fixed reading): {s['tests_reported'][0]} ({s['tests_reported'][1]}). Beyond BH: {s['bh_below_05'][0]}; p < 0.05: "
           f"{s['p_below_05'][0]} ({s['p_below_05'][1]}). Verdicts: {s['verdicts'][0]}. Binary reading (exploratory, added after the first run): {s['binary_exploratory'][0]} "
           f"({s['binary_exploratory'][1]}). Differentiator share, smallest → largest employee band: {s['employees_differentiator'][0]}. Revenue: {s['revenue_differentiator'][0]}. "
           f"Top item: {s['top_item'][0]} ({s['top_item'][1]}). Rank agreement smallest vs largest band: {s['rank_agreement'][0]}.")
    inf = ("Taken on its own terms, the vendor's tier key does not predict the meeting decision-makers call a differentiator. None of the seven predictions is borne "
           "out or reversed; most three-answer tables are too thin to test, and where they can be tested the teaching items move both ways with size. In every size "
           "band a well-structured meeting leads. What does grow with the company — beyond correction only on the revenue line and only in a reading added after the "
           "first run — is a meeting that addresses the decision-maker's business problems, not only the product: about one in three in the smallest usable revenue "
           "band, seven in ten at $10B and over. The enterprise does not want more teaching; it wants more of its own business in the room (new candidate PT94, "
           "exploratory; PT62, PT11 robustness; one more identity cell for PT59).")
    return res, inf


def r04():
    s = S("L20261225-04")
    res = (f"Base: {s['base'][0]} ({s['base'][1]}). Valued (Q11): {s['q11_valued'][0]}. Received (Q8): {s['q8_received'][0]}. Valued, costly above cheap: {s['q11_costly_above_cheap'][0]}. "
           f"Received, costly above cheap: {s['q8_costly_above_cheap'][0]}; cheap above costly: {s['q8_cheap_above_costly'][0]}. Largest gaps — valued: {s['largest_valued_gap'][0]}; "
           f"received: {s['largest_received_gap'][0]}. By function: {s['function_tests'][0]} tests, beyond BH {s['function_bh_below_05'][0]}; p < 0.05 {s['function_p_below_05'][0]} "
           f"({s['function_p_below_05'][1]}). Demo by function: {s['demo'][0]}.")
    inf = ("Read through signalling, the meeting is inverted. Every signal that costs a salesperson work on this customer — helping think through a business "
           "problem, showing they understand the business issues, bringing an unconsidered insight, understanding the role — is valued robustly more than the demo, "
           "the one signal any vendor can send. What salespeople arrive with runs the other way: knowledge of their own company and products, which costs nothing to "
           "send about this customer, is robustly more common than every kind of preparation on the customer. The vendor sends the cheap signal it controls; the "
           "decision-maker believes the costly one it rarely gets. Case studies — the vendor's other proof — are as rare as preparation on the customer (PT29 support "
           "on Q11; PT73, PT01, PT23, PT36 robustness).")
    return res, inf


def r05():
    s = S("L20261225-05")
    res = (f"Q21 classes: {s['q21_classes'][0]} ({s['q21_classes'][1]}). With remembered answers: {s['with_remembered'][0]} ({s['with_remembered'][1]}). Answers: {s['answers'][0]}. "
           f"Distance no-gate class vs rest: {s['distance_all'][0]} ({s['distance_all'][1]}); {s['distance_best_worst'][0]}. By gate: {s['by_gate'][0]}. Beyond BH: {s['bh_below_05'][0]}. "
           f"Meeting class: {s['meeting_class'][0]}. Other class: {s['other_class'][0]}.")
    inf = ("Naming no single gate for what differentiates a vendor does not make a different kind of rememberer. Those decision-makers place their best and worst "
           "teams and contacts where everyone does — mostly after the case, in the running relationship — and no more often at no gate; nothing separates them from "
           "the rest beyond chance. The one class that remembers differently is the meeting-minded, about twice as often at the meeting. 'No gate' does not travel; "
           "the meeting does (PT93 robustness).")
    return res, inf


def r06():
    s = S("L20261225-06")
    res = (f"Indicators (all 319): {s['all_319'][0]}. Door order: {s['door'][0]} ({s['door'][1]}). Later order: {s['later'][0]} ({s['later'][1]}). All eight: {s['all_eight'][0]} ({s['all_eight'][1]}). "
           f"Door against later: {s['door_vs_later'][0]} ({s['door_vs_later'][1]}). Maximal at the door: {s['maximal_door'][0]}; later: {s['maximal_later'][0]}; all eight: {s['maximal_all'][0]}. "
           f"Combined level, door: {s['level_door'][0]}; all eight: {s['level_all'][0]}.")
    inf = ("The order of who is better served stops at the door. At Access no kind of decision-maker is more open than another on all three door indicators more "
           "often than chance gives — if anything less — and where two groups are ordered both at the door and later, the order runs the opposite way more often than "
           "the same (14 against 8, not beyond chance). With the door added, almost nothing is ordered at all (8 of 741 pairs). The customers a vendor reaches most "
           "easily are not the ones it serves best later; a single tier that runs from first contact to the case has no support here (PT92 limit; PT77 robustness).")
    return res, inf


def r07():
    s = S("L20261225-07")
    res = (f"Specifications: {s['specifications'][0]} ({s['specifications'][1]}). Vice presidents vs the other three: {s['vp_vs_rest'][0]} ({s['vp_vs_rest'][1]}); against every comparator: "
           f"{s['vp_all168'][0]} ({s['vp_all168'][1]}). By gate: {s['vp_by_gate'][0]}. By comparator: {s['vp_by_comparator'][0]}. Every level against the other three: {s['curves_vs_rest'][0]}. "
           f"Against every comparator: {s['curves_all168'][0]}. Largest worse-side gaps: {s['vp_worst_readings'][0]}; better-side: {s['vp_best_readings'][0]}.")
    inf = ("Every way of reading it, the vice president is on the worse side — 37 of 42 readings against the other three levels, at every gate, against every "
           "comparator — and still no single reading survives correction. Rotated, the curve is not the vice president's alone: directors lean worse in seven readings "
           "in ten, managers better in two in three, the C-level better in nearly nine in ten. The order runs C-level, manager, director, vice president — the worse "
           "experience sits in the middle-to-upper ranks, not at the top and not at the bottom. A 'VP play' would answer part of a hierarchy-wide shape (new candidate "
           "PT95; PT39, PT43 robustness).")
    return res, inf


def r08():
    s = S("L20261225-08")
    res = (f"Cells: {s['cells'][0]} ({s['cells'][1]}); new since 2026-12-21: {s['cells_new'][0]} ({s['cells_new'][1]}). Contrast share overall {s['overall_contrasts_share'][0]} ({s['overall_contrasts_share'][1]}). "
           f"By operation: {s['contrasts_by_operation'][0]}. Out of sample: {s['contrasts_by_operation_new'][0]}. Supports: {s['supports_by_operation'][0]}. Identity outputs: {s['identity_outputs'][0]} "
           f"({s['identity_outputs'][1]}); since 2026-12-21: {s['identity_new'][0]} ({s['identity_new'][1]}). Beyond BH: {s['bh_below_05'][1]}; out of sample: {s['bh_below_05_new'][1]}.")
    inf = ("The lab still sees what its own vantage lets it see. Across all evidence through 2026-12-24, one cell in fifty produced from the vendor's own vantage "
           "limits the reading it bears on, against one in five from the turned views — beyond correction; rotation finds limits most often and confirms least. "
           "Since the last re-read only one output took the identity vantage, so the out-of-sample window cannot test it; rotation still finds more limits there. "
           "PT59 holds as 'rarely', and the lab keeps choosing the identity vantage least (PT59 robustness).")
    return res, inf


def r09():
    s = S("L20261225-09")
    res = (f"Nodes: {s['nodes'][0]}. Edges: {s['edges'][0]}. Readings cells: {s['readings_cells'][0]}. Communities: {s['communities'][0]}. Now: {s['communities_now'][0]}. Then: {s['communities_then'][0]}. "
           f"Against the gates: {s['vs_gates'][0]}. Then vs now: {s['then_vs_now'][0]}. Design vs now: {s['design_vs_now'][0]} ({s['design_vs_now'][1]}). Within-gate link weight: {s['within_gate_weight'][0]}; "
           f"structured only (added after the first run): {s['within_gate_structured'][0]}. Hubs now: {s['hubs_now'][0]}; then: {s['hubs_then'][0]}. New links: {s['new_edges'][0]} ({s['new_edges'][1]}).")
    inf = ("Two weeks on, the lab's readings have collapsed into two worlds: one community for every structured question, one for the written ones — further from "
           "the designer's links than on 2026-12-10 (NMI 0.49 → 0.15). The written questions have become the hubs, partly by construction (they enter as one block). "
           "Among the structured questions the joins now lean slightly to the gates (exploratory, p 0.04), where on 2026-12-10 they did not; most new links cross "
           "gates. The evidence is organised by how it was asked — ticked or written — more than by the customer's journey (PT41 robustness on the two worlds, limit "
           "on the gates).")
    return res, inf


def r10():
    s = S("L20261225-10")
    res = (f"{s['patterns'][0]} patterns: {s['emerging'][0]} emerging ({s['emerging'][1]}), {s['candidate'][0]} candidate, {s['withdrawn'][0]} withdrawn. Status changes: "
           f"{s['status_changes'][1]}. Emerging on direction only: {s['emerging_direction_only'][0]} ({s['emerging_direction_only'][1]}). Cells: {s['cells_total'][0]} "
           f"({s['cells_total'][1]}); today {s['cells_today'][0]} ({s['cells_today'][1]}); patterns touched {s['patterns_touched_today'][0]}. Contrasts today: {s['contrasts_today'][1]}.")
    inf = ("No pattern changes status; two new candidates. The day's weight is in three limits and one widening. PT89's 'sameness is silence' depends on how sameness "
           "is asked (Bayes factors); PT92's ranking stops at the door; PT41's 'joins no longer follow the gates' softens. PT39 widens: the vice president's worse "
           "experience reaches into the meeting itself and holds across every reading — and, rotated, belongs to a hierarchy-wide shape with directors (PT95). Two "
           "readings from different vantages say the same thing about the meeting: the vendor sends the signals it controls and decision-makers value the ones that "
           "cost work on them (PT29 support, PT73 robustness), and larger customers want more of their own business in the room, not more teaching (PT94).")
    return res, inf


RESULTS = {f"L20261225-{i:02d}": f for i, f in enumerate([r01, r02, r03, r04, r05, r06, r07, r08, r09, r10], start=1)}


def svgs(row):
    return [p.strip() for p in row.outputs.split(";") if p.strip().endswith(".svg")]


READING = [
    "- **Authority.** Scott's order of 2026-12-03 (stored lab prompt). `GOVERNANCE.md` on `main` is 1.3.0; the lane rules proposed in PR #62 and PR #66 are followed where they apply: validity engine, content as data, verdicts only from @Hokies92, nothing made canon. The lab's shape (10 analyses, `exploration/lab/`, branch `explore/lab-<date>`) follows Scott's order.",
    "- **Base.** Cut from `main` (`184f203`). The 2026-12-03 to -24 runs (PR #67–#88) are not merged, so the shared files are carried forward from the 2026-12-24 branch (`342eed4`): `exploration/lab/patterns.csv`, `method_candidates.csv`, `verdicts.csv` and `accepted/index.csv` on this branch contain everything from the earlier runs, updated. If the PRs are merged in order, this branch's versions supersede the earlier ones. Files read from the 2026-12-24 branch (patterns, meta-matrix, catalogue, the Hasse groups and summary, the TOST pairs used by L20261225-02 and the gate-travel pairs) are snapshotted unchanged in `inputs/` with their source commit and SHA-256 (`inputs/inputs_manifest.csv`).",
    "- **Verdicts.** PR #67–#88 have no comments, reviews or review comments from @Hokies92 (GitHub REST, checked this run). `verdicts.csv` and `accepted/index.csv` stay empty; no output is accepted yet, so no accepted output is an input today. Twenty-two runs (220 analyses) now wait for a verdict.",
    "- **Where to look (chosen today).** Leads named on 2026-12-24: PT88 beside PT39 — what vice presidents receive item by item against what they value (L20261225-01, mirror); PT92 with the door added (L20261225-06); PT93 for the respondents whose abstract answer names no single gate (L20261225-05); PT89 without a margin — the lead asked for Scott's margin first, so today's reading uses Bayes factors, which need none, and the margin proposal stands (L20261225-02). New lines: the vendor's tier key at the meeting (identity, L20261225-03), signalling theory on what the meeting proves (inversion, L20261225-04), every reading of PT39 at once with each level rotated into the focal place (L20261225-07), PT59 re-read four runs on (L20261225-08) and the lab's readings network two weeks apart (L20261225-09). The contact-role field stays an engine gap (proposal only).",
    "- **Changes made after seeing results (stated, exploratory).** L20261225-03: R15 left most three-answer Q13 tables unreported, so a binary reading (differentiator vs not) was added after the first run, with its own BH; the verdicts stay on the reading fixed in advance, and PT94 rests on the added reading only. L20261225-09: the within-gate share on the structured questions only was added after the first run, because the written block joins itself by construction. L20261225-01, -03, -04 and -07: label, legend and title fixes only (the first title of L20261225-04 stated a result before it was computed and was replaced by the question). The two new patterns (PT94, PT95) were written after seeing their results. No threshold, item set, group set, prior, null or pattern rule was changed after results.",
    "- **Standards carried from Scott's review of 2026-12-03:** differences between two items of one question count only beyond the worst-case standard error; no comparison of valued with received across different questions except as ranks inside each question, joined by concept (L20261225-01, -04), or as ranks across groups (CM04, ecological); written answers beside structured ones are colour; pattern status by the rule fixed in advance, unchanged.",
    "- **Data.** Group-level shares from `04_analytics_library/outputs/T01/gate_profile.csv`; groups from `01_instrument_reconstruction/cohorts.csv` and `cohort_dimensions.csv`; wording from `question_map.csv`; scales from `response_scales.csv`; written answers and codes from `05_open_ended/codes.csv`; the designer's thread graph from `04_analytics_library/outputs/T06/`; registers and the engine's lists from `06_visualization/inventory/`; earlier lab outputs from `inputs/`. Counts are reconstructed as round(share × base). No respondent is given a role level or stakeholder type. The study date is not used.",
    "- **Integrity.** `sha256sum -c 00_source/MANIFEST.sha256` passes; every script re-runs byte-identical (`scripts/run_all.py`); the diff touches only `exploration/lab/`.",
]

NEXT = [
    "PT89 and today's Bayes factors: the two readings of sameness disagree because they ask different questions. A margin set by Scott (the proposal carried below) would settle which one the lab uses for support; until then a 'no difference' cell counts as robustness only.",
    "PT95 (the worse experience in the middle of the hierarchy): read the same specification curve inside each function — business directors and vice presidents can be compared (n 81, 30); IT vice presidents cannot (n 12, R05).",
    "PT94 (larger customers want their business in the room): it rests on one item and a reading added after the first run. Read Q13_3 against company size with a reading fixed in advance (LM06 trend along revenue, or LM31 for the largest vs smallest bands) and the written Q21 answers by concept (colour only).",
    "PT92 and the door: the door indicators were one channel, one referral source and the screen. Read the door order with every Q3 channel and Q4 source as indicators (still one share each) to see whether any door order exists at all.",
    "PT29 / PT73 through signalling: the costly-signal classes were authored by the lab. A second classification (Scott's, or the asymmetry lexicon's vendor terms) would show whether the inversion depends on the classes.",
    "Engine gaps carried: contact roles (P20261225-01); joint null for specification curves (respondent-level data, P20261225-02); Q9, Q10, Q16, Q19 top-box fields (P20261225-03).",
]

RULE_PROPOSALS = [
    "**An equivalence margin for 'no difference' readings (for Scott; carried, sharpened).** L20261224-04 (margin) and L20261225-02 (Bayes factors) read the same 3,705 comparisons and disagree: 21 shown alike at ±0.10, about 2,200 with moderate Bayesian evidence for one common share. Proposal unchanged: a pattern that reads sameness may count a cell as SUPPORTS only if the cell shows equivalence within a margin Scott sets; otherwise ROBUSTNESS with the note 'not shown different'. Nothing changes until Scott merges a fix/ branch.",
    "**Readings added after the first run (for Scott; new).** Today two readings were added after results (L20261225-03 binary, L20261225-09 structured-only), both stated. Proposal: a cell that rests only on a reading added after the first run may be SUPPORTS for a new candidate but cannot count toward emergence until a later run repeats it with the reading fixed in advance.",
    "**Cooling-off for same-run emergence (for Scott; carried).** A pattern can become emerging only from cells of an earlier run, or by Scott's verdict. (No pattern emerged today.)",
    "**Sibling patterns on the same answers (for Scott; carried).** PT95's supporting cell reads the same answers that support PT39 and PT43; under the proposal of 2026-12-23 it would count as robustness of those patterns rather than as a new pattern's support.",
    "**Register the contact role (for Scott; carried from 2026-12-08).** Add `05_open_ended/index/contact_roles.csv` as a data-register field so IS05 (paired best / worst) and MK02 can run on it.",
    "**Carried from earlier runs.** Link vendor views by lexicon id; merge PT73 into PT01; breadth of an evidence cell and whether a broad cell (e.g. 'Q2–Q20') blocks later support on each question (applied conservatively today: L20261225-06's cell for PT77 is robustness); same-day robustness; __topbox fields for Q9, Q10, Q16, Q19; NODF as a register method; Fréchet bounds as a standard output; one-sided nulls on networks; subsample null as the default; an emerging pattern needing at least one tested cell (PT15, PT79 still direction only).",
    "**Two new method candidates today: LM31 Bayes factor for equality of two shares** (L20261225-02) **and LM32 specification curve / multiverse analysis** (L20261225-07), each with citation and testable prerequisites in `method_candidates.csv`. LM04, LM22 and LM30 used again unchanged (LM30 with door indicators added); the other five analyses use register methods (DS06 with IS01 and IS03, DC02, EC04, QL01 with a respondent-level permutation null, NS02). Three proposals not run (contact roles not registered; no joint null for a specification curve from group tables; no top-box fields for Q10 and Q16).",
]

# ---------------------------------------------------------------- report.md
def report():
    runs = A[A.status == "run"]
    L = [f"# Analysis lab — {DATE}", "",
         "Daily analysis lab, twenty-third run. Exploration only: nothing here is canon, and nothing here is a finding until Scott accepts it.", ""]
    if URL:
        L += [f"**Published page (private until shared):** {URL}", ""]
    L += ["## Reading taken (unattended run)", ""] + READING + ["",
          "## Analyses", "", "| Output | Lane | Method | Operation | Line of demarcation | Result |", "|---|---|---|---|---|---|"]
    for r in runs.itertuples():
        res, _ = RESULTS[r.output_id]()
        L.append(f"| {r.output_id} | {r.lane} | {r.method_id} {r.method} | {r.operation} | {r.line_of_demarcation} | {lc.short(res, 220)} |")
    L.append("")
    for r in runs.itertuples():
        res, inf = RESULTS[r.output_id]()
        L += [f"### {r.output_id} — {r.method}", "", f"**Question.** {r.question}", "",
              f"- **Method and citation:** {r.method_id} {r.method}. {r.citation}",
              f"- **Combination and rule check:** `{r.combo_id}` — {r.rule_check}",
              f"- **Data:** script `{r.script}`; outputs " + ", ".join(f"`{p.strip()}`" for p in r.outputs.split(";")),
              f"- **Operation:** {r.operation} · **Line of demarcation:** {r.line_of_demarcation} · **Gate:** {r.gate}",
              f"- **Scope:** {r.scope}", f"- **Items compared:** {r.items_compared}", f"- **Vantage point:** {r.vantage_point}", f"- **Scale:** {r.scale}",
              f"- **Stakes for the customer:** {r.stakes_for_customer}", f"- **Vendor view (INFERRED):** {r.vendor_view_INFERRED}", "",
              f"**Result.** {res}", "", f"**Reading (INFERRED).** {inf}", "",
              "**Visual:** " + ", ".join(f"`{p}`" for p in svgs(r)), "", f"**Limits.** {r.limits}", ""]
    L += ["## Patterns", "", "Method LM04 (meta-matrix; `outputs/L20261225-10_meta_matrix.csv` holds every evidence cell, earlier and new). A pattern is EMERGING "
          "only when supporting outputs come from at least two vantage points or lines of demarcation and rest on at least two different source questions; a "
          "cell that reads answers already behind the pattern is robustness and does not count; written answers beside structured ones are colour and never "
          "count. 'Tested' (reported, not used for status): whether any supporting or robustness cell rests on a corrected test or a worst-case bound. "
          "Statements are INFERRED.", "",
          "| Pattern | Status (previous) | Tested | Statement (INFERRED) | Supporting | Robustness today | Contrasts / limits | Why this status |", "|---|---|---|---|---|---|---|---|"]
    M = pd.read_csv(lc.OUT / "L20261225-10_meta_matrix.csv", keep_default_na=False)
    for p in P.itertuples():
        rob = "; ".join(sorted(set(M[(M.pattern_id == p.pattern_id) & (M.run == DATE) & (M.role == "ROBUSTNESS")].output_id))) or "—"
        L.append(f"| {p.pattern_id} | {p.status} ({p.status_previous}) | {p.tested_INFERRED} | {p.statement_INFERRED} | {p.output_ids_supporting or '—'} | {rob} | "
                 f"{p.output_ids_contrasting or '—'} | {p.status_reason} |")
    L += ["", "## Rule-change proposals (nothing changes until Scott merges a fix/ branch)", ""] + [f"- {x}" for x in RULE_PROPOSALS]
    L += ["", "## Where to look next", ""] + [f"- {x}" for x in NEXT]
    L += ["", "## Proposal only", ""]
    for r in A[A.status == "proposal_only"].itertuples():
        L.append(f"- **{r.output_id}** — {r.method} ({r.method_id}; {r.citation}). {r.question} Why not run: {r.rule_check}. {r.limits}")
    L += ["", "## New method candidates (for Scott)", ""]
    for m in MC.itertuples():
        L.append(f"- **{m.method_id}** {m.method} — {m.citation}. Status: {m.status}.")
    L += ["", "## How to accept or reject", "",
          "Comment on this run's pull request, one line per output (only comments from @Hokies92 are read by the next run):", "", "```",
          f"accept {runs.iloc[0].output_id}", f"reject {runs.iloc[1].output_id} — <reason>", f"verdict {runs.iloc[2].output_id}: useful|misleading|wrong|duplicate — <reason>", "```", "",
          "Accepted outputs are copied to `exploration/lab/accepted/` and become inputs for later runs. Verdicts on patterns use the pattern id "
          "(`accept PT29`, `reject PT30 — <reason>`).", ""]
    (RUN / "report.md").write_text("\n".join(L), encoding="utf-8")


# ---------------------------------------------------------------- index.html
def svg_uri(path):
    t = (lc.ROOT / path).read_text(encoding="utf-8")
    t = t.replace("font-family: 'DejaVu Sans'", "font-family: 'DejaVu Sans', Verdana, 'Bitstream Vera Sans', Arial, sans-serif")
    return "data:image/svg+xml;base64," + base64.b64encode(t.encode("utf-8")).decode("ascii")


def e(x):
    return html.escape(str(x), quote=True)


CSS = """/* VOICE work: a lab notebook for one reader who checks every number
   IDEA a printed research plate: finding, figure, frame, limits
   PICTURE each analysis's own figure, full column width, on a white plate
   COLOUR white ground, black ink, mint field for the headline, one blue for links
   TYPE Space Grotesk 700 + Inter
   LAYOUT title band with the patterns tally; then one plate per analysis; phone: single column */
:root{color-scheme:light;--bg:#ffffff;--ink:#111111;--mute:#555555;--rule:#dedede;--mint:#b8f5d0;--mintink:#0b2a1a;--plate:#ffffff;--link:#0b57d0;--pre:#f3f3f3}
@media (prefers-color-scheme:dark){:root:not([data-theme=light]){color-scheme:dark;--bg:#0d0f10;--ink:#ececec;--mute:#a9a9a9;--rule:#2c2f31;--mint:#123d2a;--mintink:#c9f7dc;--link:#8ab4f8;--pre:#1a1d1f}}
:root[data-theme=dark]{color-scheme:dark;--bg:#0d0f10;--ink:#ececec;--mute:#a9a9a9;--rule:#2c2f31;--mint:#123d2a;--mintink:#c9f7dc;--link:#8ab4f8;--pre:#1a1d1f}
*{box-sizing:border-box;min-width:0}
body{background:var(--bg);color:var(--ink);font:16px/1.55 Inter,system-ui,sans-serif;margin:0;overflow-x:clip}
a{color:var(--link)}
h1,h2,h3{font-family:'Space Grotesk',Inter,sans-serif;letter-spacing:-.02em;line-height:1.1;margin:0 0 .4em}
h1{font-size:clamp(30px,4.4vw,48px)}
h2{font-size:clamp(22px,2.6vw,30px);margin-top:1.2em}
h3{font-size:20px}
.band{padding-block:clamp(24px,4vw,56px);padding-left:max(5vw,16px,env(safe-area-inset-left,0px));padding-right:max(5vw,16px,env(safe-area-inset-right,0px))}
.wrap{max-width:1160px;margin:0 auto}
.head{background:var(--mint);color:var(--mintink)}
.head p{max-width:70ch;margin:.4em 0}
.tally{display:grid;grid-template-columns:repeat(auto-fit,minmax(9em,1fr));gap:12px;margin-top:20px}
.tally div{border-top:2px solid currentColor;padding-top:6px}
.tally b{display:block;font:700 clamp(28px,3.4vw,40px)/1 'Space Grotesk',sans-serif}
.pat{display:grid;grid-template-columns:5.5em 11em minmax(0,1fr);gap:4px 14px;padding:10px 0;border-bottom:1px solid var(--rule)}
.pat .s{font-weight:700}
.toc{display:grid;grid-template-columns:repeat(auto-fit,minmax(16em,1fr));gap:8px 18px;margin:12px 0;padding:0;list-style:none;font-size:15px}
.plate{border-top:2px solid var(--ink);padding-top:18px;margin-top:40px}
.plate figure{margin:14px 0;background:var(--plate);border:1px solid var(--rule);padding:10px;border-radius:4px;overflow-x:auto}
.plate img{display:block;width:100%;height:auto;min-width:560px}
.res{font-size:17px}
.inf{color:var(--mute)}
.frame{display:grid;grid-template-columns:12em minmax(0,1fr);gap:4px 16px;font-size:14px;margin:10px 0;padding:10px 0;border-block:1px solid var(--rule)}
.frame dt{color:var(--mute)}
.frame dd{margin:0;overflow-wrap:anywhere}
.lim{font-size:14px;border-left:3px solid var(--rule);padding-left:10px}
code{font-size:13px;overflow-wrap:anywhere}
pre{overflow-x:auto;background:var(--pre);padding:12px;font-size:13px}
ul{padding-left:1.2em}
@media(max-width:600px){.pat{grid-template-columns:5em minmax(0,1fr)}.pat .st{grid-column:2}.pat .t{grid-column:1/-1}.frame{grid-template-columns:minmax(0,1fr)}.frame dt{margin-top:6px}}"""


def page():
    runs = A[A.status == "run"]
    s9 = S("L20261225-10")
    H = ["<!DOCTYPE html>", '<html lang="en">', "<head>", '<meta charset="utf-8">', '<meta name="viewport" content="width=device-width, initial-scale=1">',
         f"<title>Decision Maker Study lab — {DATE}</title>",
         '<meta name="claude:search" content="A daily research notebook page for a survey of 319 business decision-makers about their experience with vendors and salespeople. '
         'Each section shows one analysis: a question, a chart, the result, a labelled interpretation and its limits, followed by a tally of patterns that recur across runs. '
         'Reads like a lab report or a set of research plates.">',
         '<meta name="claude:viewport-fit-sides" content="cover">',
         '<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600&family=Space+Grotesk:wght@700&display=swap" rel="stylesheet">',
         f"<style>{CSS}</style>", "</head>", "<body>"]
    H += ['<header class="band head"><div class="wrap">', f"<h1>Analysis lab — <span style=\"white-space:nowrap\">{DATE}</span></h1>",
          "<p>Ten analyses of what 319 decision-makers report, each from a different vantage point. Today the lab follows the vice president into the meeting — what "
          "they get beside what they want — and lays out every reading of their worse experience at once, with each level rotated into their place. It reads the "
          "lab's own 'sameness is silence' without a margin (Bayes factors), takes the vendor's tier key as the reference at the meeting, reads the meeting through "
          "signalling theory, and asks where decision-makers who name no single gate remember their vendors. Holistic views: the order of who is better served with "
          "the door added, the vendor's vantage against the turned views across all the lab's evidence, the lab's readings network two weeks apart, and the pattern "
          "matrix. Exploration only: nothing here is a finding until Scott accepts it. Every number is read from a committed data file by a committed script; "
          "readings marked INFERRED are interpretation.</p>",
          '<div class="tally">', f"<div><b>{len(runs)}</b>analyses run</div>", f"<div><b>{s9['emerging'][0]}</b>patterns emerging</div>",
          f"<div><b>{s9['candidate'][0]}</b>candidates</div>", f"<div><b>{s9['emerging_direction_only'][0]}</b>emerging on direction only</div>",
          f"<div><b>{len(A[A.status == 'proposal_only'])}</b>proposals not run</div>", "</div></div></header>"]
    H += ['<main class="band"><div class="wrap">', "<h2>Today's analyses</h2>", '<ul class="toc">']
    H += [f'<li><a href="#{e(r.output_id.lower())}">{e(r.output_id[-2:])} · {e(r.method)}</a> <span class="inf">({e(r.lane)})</span></li>' for r in runs.itertuples()]
    H += ["</ul>", "<h2>Patterns that recur from another vantage point</h2>",
          "<p>Emerging means supported by outputs from at least two vantage points or lines, on at least two different questions. A new view of answers already "
          "behind a pattern counts as robustness, not support. Written answers beside the survey are colour and never count. 'Direction only' means no cell behind "
          "the pattern rests on a corrected test or a worst-case bound.</p>"]
    for p in P.itertuples():
        was = "" if p.status == p.status_previous else f" (was {p.status_previous})"
        tst = "" if p.status == "withdrawn" else (" · tested" if p.tested_INFERRED == "yes" else " · direction only")
        H.append(f'<div class="pat"><span class="s">{e(p.pattern_id)}</span><span class="st">{e(p.status)}{e(was)}{e(tst)}</span><span class="t">{e(p.statement_INFERRED)} '
                 f'<span class="inf">— supporting: {e(p.output_ids_supporting or "none")}{"; limits: " + e(p.output_ids_contrasting) if p.output_ids_contrasting else ""}</span></span></div>')
    for r in runs.itertuples():
        res, inf = RESULTS[r.output_id]()
        H += [f'<section class="plate" id="{e(r.output_id.lower())}">', f"<h3>{e(r.output_id)} · {e(r.question)}</h3>", f'<p class="res">{e(res)}</p>',
              f'<p class="inf"><b>Reading (INFERRED).</b> {e(inf)}</p>']
        for sv in svgs(r):
            H.append(f'<figure><img src="{svg_uri(sv)}" alt="{e(r.output_id)}: {e(r.method)} — {e(lc.short(r.question, 120))}" loading="lazy"></figure>')
        H += ['<dl class="frame">', f"<dt>Method</dt><dd>{e(r.method_id)} {e(r.method)} — {e(r.citation)}</dd>",
              f"<dt>Operation · line</dt><dd>{e(r.operation)} · {e(r.line_of_demarcation)} · gate {e(r.gate)}</dd>",
              f"<dt>Scope</dt><dd>{e(r.scope)}</dd>", f"<dt>Items compared</dt><dd>{e(r.items_compared)}</dd>", f"<dt>Vantage point</dt><dd>{e(r.vantage_point)}</dd>",
              f"<dt>Scale</dt><dd>{e(r.scale)}</dd>", f"<dt>Stakes for the customer</dt><dd>{e(r.stakes_for_customer)}</dd>",
              f"<dt>Vendor view (INFERRED)</dt><dd>{e(r.vendor_view_INFERRED)}</dd>", f"<dt>Rule check</dt><dd>{e(r.rule_check)}</dd>",
              f"<dt>Data</dt><dd><code>{e(r.script)}</code></dd>", "</dl>", f'<p class="lim"><b>Limits.</b> {e(r.limits)}</p>', "</section>"]
    H += ["<h2>Rule-change proposals</h2>", "<ul>"] + [f"<li>{e(x.replace('**', ''))}</li>" for x in RULE_PROPOSALS] + ["</ul>"]
    H += ["<h2>Where to look next</h2>", "<ul>"] + [f"<li>{e(x)}</li>" for x in NEXT] + ["</ul>"]
    H += ["<h2>Proposals not run</h2>", "<ul>"] + [f"<li><b>{e(r.output_id)}</b> {e(r.method)}: {e(r.question)} <span class='inf'>Why not: {e(r.rule_check)}.</span></li>"
                                                     for r in A[A.status == "proposal_only"].itertuples()] + ["</ul>"]
    H += ["<h2>How to accept or reject</h2>", "<p>Comment on the run's pull request, one line per output or pattern. Only comments from Scott's account are read.</p>",
          f"<pre>accept {e(runs.iloc[0].output_id)}\nreject {e(runs.iloc[1].output_id)} — &lt;reason&gt;\naccept PT35</pre>",
          f"<p class='inf'>Source: <code>exploration/lab/runs/{DATE}/report.md</code> on branch <code>explore/lab-{DATE}</code>.</p>", "</div></main>", "</body>", "</html>"]
    (RUN / "index.html").write_text("\n".join(H) + "\n", encoding="utf-8")


if __name__ == "__main__":
    report()
    page()
