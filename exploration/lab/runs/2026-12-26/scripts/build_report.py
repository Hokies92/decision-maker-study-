#!/usr/bin/env python3
"""build_report.py — writes exploration/lab/runs/2026-12-26/report.md and index.html from committed files only: the catalogue
(analyses.csv), each output's summary and data files, exploration/lab/patterns.csv and method_candidates.csv. Every number in
the report and on the page is read from those files; readings are authored and tagged INFERRED. Structure carried from the
2026-12-25 run (commit caab02c).
Usage: python3 -I exploration/lab/runs/2026-12-26/scripts/build_report.py  (after write_analyses.py and L01–L10)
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
    s = S("L20261226-01")
    res = (f"Specifications: {s['specifications'][0]} ({s['specifications'][1]}). Bases: {s['bases'][0]}. Each level against the other usable levels of its function (42 readings) — "
           f"business: {s['curves_business'][0]}; IT: {s['curves_it'][0]}. Against every comparator: {s['curves_all126'][0]}. Prediction from PT95 held: {s['prediction_held'][0]} "
           f"({s['prediction_held'][1]}). Beyond BH in total: {s['bh_total'][0]} ({s['bh_total'][1]}).")
    inf = ("Inside each function the worse experience still sits in the middle, but not at one title. Among business decision-makers it falls to vice presidents (worse in "
           "about eight readings of ten), with directors in between and managers clearly better; among IT decision-makers it falls to directors (also about eight in ten), "
           "with IT C-level on the better side in nearly every reading and five readings beyond correction. So the shape PT95 drew on the combined line survives the split "
           "by function, but the level that carries it moves: the vendor's persona key (title) does not locate it; position in each function's hierarchy does "
           "(PT96 new; PT95, PT39, PT43 robustness; a limit on PT95 for business directors and IT managers).")
    return res, inf


def r02():
    s = S("L20261226-02")
    res = (f"Primary test (named in advance, Q13_3 along employees): {s['primary_q13_3_employees'][0]} ({s['primary_q13_3_employees'][1]}). Q13_3 along revenue: {s['q13_3_revenue'][0]} "
           f"({s['q13_3_revenue'][1]}). Bayes factors, largest vs smallest band: {s['bf01_q13_3'][0]} ({s['bf01_q13_3'][1]}). Tests reported: {s['tests_reported'][0]} ({s['tests_reported'][1]}); "
           f"beyond BH {s['bh_below_05'][0]} ({s['bh_below_05'][1]}); p < 0.05 {s['p_below_05'][0]} ({s['p_below_05'][1]}). Teaching items: {s['teaching_items'][0]}. All directions: {s['directions'][0]}. "
           f"Q13_3 by band: {s['q13_3_by_band'][0]}.")
    inf = ("With the reading fixed in advance, the business problem in the room still rises with the customer's size: along revenue clearly (beyond correction, and a Bayes "
           "factor of about 1/500 for the largest against the smallest usable band), along employees before correction only (p 0.011 for the test named in advance; 0.10 "
           "after BH across all 18). The teaching items the tier playbook reserves for the enterprise split evenly — five up, five down, none beyond chance. PT94 is "
           "repeated without the after-the-fact caveat, on the same answers (robustness), and it is the one place today where the vendor's tier key does predict "
           "something (a limit on PT62).")
    return res, inf


def r03():
    s = S("L20261226-03")
    res = (f"Classes (all 319): {s['classes'][0]}. Table stakes {s['table_stakes'][0]} ({s['table_stakes'][1]}); differentiators {s['differentiators'][0]} ({s['differentiators'][1]}); split "
           f"{s['split'][0]} ({s['split'][1]}). Differentiation balance, high to low: {s['order_b_diff'][0]}. Highest 'not important': {s['not_important_max'][0]} ({s['not_important_max'][1]}). "
           f"Groups against all 319: {s['cells'][0]} cells; p < 0.05 {s['cells_p_below_05'][0]} ({s['cells_p_below_05'][1]}); beyond BH {s['cells_beyond_bh'][0]}. Q13_3 by level: {s['level_b_diff_q13_3'][0]}.")
    inf = ("Read as one answer, the nine qualities fall into three kinds. Two set a vendor apart for most decision-makers who call them important: a meeting that is well "
           "structured and to the point, and one that addresses their business problems, not only the product. Two are expected rather than distinguishing: 'a conversation, "
           "not a PowerPoint presentation' and 'changes my mind or teaches me'. The rest — the insight and teaching items — split evenly between expected and distinguishing. "
           "Almost nobody calls any of them unimportant, so what a vendor reads as 'important, lead with it' is mostly table stakes. Kinds of decision-maker split as all "
           "319 do (fewer departures than chance gives). (PT11, PT26, PT31, PT62 robustness.)")
    return res, inf


def r04():
    s = S("L20261226-04")
    res = (f"Classes: {s['classes'][0]}. Received Q8: {s['q8_received'][0]}. Valued Q11: {s['q11_valued'][0]}. Valued Q13: {s['q13_valued'][0]}. Agenda Q14: {s['q14_agenda'][0]}. "
           f"Top item of each question: {s['top_item_each'][0]}. Unnamed items: {s['unnamed_items'][0]} ({s['unnamed_items'][1]}). Robust cross-class pairs: {s['robust_pairs'][0]} ({s['robust_pairs'][1]}); "
           f"performance {s['performance_robust'][0]}; unnamed {s['unnamed_robust'][0]}; work on the customer {s['work_robust'][0]}.")
    inf = ("Classed by the vendor's own vocabulary, the inversion holds and sharpens. In every question the item at the top has no vendor term: what salespeople arrive "
           "with most (knowledge of their own company and products), what decision-makers most want from a meeting (that the salesperson understands and can solve their "
           "business problem) and what most often sets a meeting apart (well structured and to the point). What the vendor does name — pitch, demo, presentation, insight "
           "selling — is valued less than the unnamed items within every question, and what it calls account research and personalization is, as a class, what salespeople least often arrive with. The "
           "agenda decision-makers meet is presentation-led in the vendor's own terms (six in ten). The vendor's vocabulary is detailed where it performs and silent where "
           "the decision-maker decides (PT97 new; PT29, PT23, PT73, PT01 robustness).")
    return res, inf


def r05():
    s = S("L20261226-05")
    res = (f"Answers: {s['answers'][0]} ({s['answers'][1]}). Codable: {s['codable'][0]} ({s['codable'][1]}). Classes: {s['classes'][0]}. Adding a concept the question does not offer: "
           f"{s['share_not_restating'][0]} ({s['share_not_restating'][1]}). Gate shift: {s['gate_shift'][0]} ({s['gate_shift'][1]}). Behaviours: {s['behaviours'][0]}. Lexicon concepts: "
           f"{s['lexicon_written'][0]}. Q15 'other' answers: {s['q15_walked_away'][0]}. Price coded: {s['price_written'][0]} ({s['price_written'][1]}).")
    inf = ("Few decision-makers used the 'other' boxes, and half of what they wrote there is not codable. Of the rest, about half restates what the question already "
           "offered; the other half reaches past it, and the direction is consistent: toward the business case. Asked why an interest stalled, they add budget, cost and "
           "'too expensive', a vendor that could not deliver on its promises, and pushiness — none of which the six options name. Asked what shapes a vision into a plan, "
           "they add ROI and cost estimates. The closed list ran out where money and trust enter (PT98 new; colour for PT60, PT37, PT56).")
    return res, inf


def r06():
    s = S("L20261226-06")
    res = (f"Groups: {s['groups'][0]}. Comparable pairs — channels: {s['channels'][0]} ({s['channels'][1]}); referrals: {s['referrals'][0]} ({s['referrals'][1]}); door (11): {s['door'][0]} "
           f"({s['door'][1]}); later: {s['later'][0]} ({s['later'][1]}); all sixteen: {s['all_sixteen'][0]} ({s['all_sixteen'][1]}). Door × later (fixed): {s['door_vs_later'][0]} "
           f"({s['door_vs_later'][1]}). Channels × later (added after the first run): {s['channels_vs_later'][0]} ({s['channels_vs_later'][1]}). Above on all six channels: {s['channels_top'][0]}; "
           f"below: {s['channels_bottom'][0]}. Combined level, channels: {s['level_channels'][0]}.")
    inf = ("There is a door order, and it is the channels. Kinds of decision-maker that respond more often to one channel respond more often to every channel — six-and-a-half "
           "times as many comparable pairs as chance — so reachability behaves like one trait, not like a channel preference per persona. Referral sources order the groups "
           "far more weakly, and the full door, with the screen added, leaves too few comparable pairs to say anything. Read after the fixed result, the channel order lines up "
           "with the order from the meeting to the case: of 47 pairs comparable in both, 44 run the same way. Those a vendor reaches most easily — weekly contact, C-level, "
           "smaller companies — are also the better served later; the largest companies and finance sit at the bottom of both (PT99 new, exploratory; PT10, PT58, PT81, PT92 "
           "robustness; a limit on PT77).")
    return res, inf


def r07():
    s = S("L20261226-07")
    res = (f"Questions: {s['questions'][0]}. Condorcet winners: {s['condorcet_winners'][0]}. Kemeny order equal to the all-319 order: {s['kemeny_equals_all319'][0]} of 7 ({s['kemeny_equals_all319'][1]}). "
           f"Majority cycles: {s['cycles'][0]}. Distance from the average against sampling: {s['distance_vs_sampling'][0]}; beyond sampling {s['beyond_sampling'][0]} ({s['beyond_sampling'][1]}). "
           f"Same top item: {s['same_top'][0]}. Same top three: {s['same_top3'][0]}. Least typical: {s['least_typical'][0]}. Most typical: {s['most_typical'][0]}.")
    inf = ("For the order of their priorities, the average customer exists. In all seven questions one option beats every other in a majority of the 39 segments, no majority "
           "cycles appear, the consensus order is the all-319 order or differs from it by one pair at most, and the segments' orders sit no farther from the average than sampling would put "
           "them — except why decision-makers take an appointment (Access), where they differ beyond chance. What varies between segments is not what they put first. The "
           "segments farthest from the average are small or particular (one revenue band, France, IT managers and IT C-level); the closest is the large group that meets "
           "salespeople once a quarter to once a month (PT62, PT02, PT11 robustness).")
    return res, inf


def r08():
    s = S("L20261226-08")
    res = (f"Networks: {s['networks'][0]} ({s['networks'][1]}). Brokers now: {s['brokers_now'][0]}. Brokers in the design: {s['brokers_design'][0]}. Hubs now: {s['hubs_now'][0]}. Beyond its number "
           f"of readings (BH): {s['beyond_degree'][0]} ({s['beyond_degree'][1]}); p < 0.05 {s['p_below_05'][0]} ({s['p_below_05'][1]}). Designer vs lab: {s['design_vs_now'][0]}; then: "
           f"{s['design_vs_then'][0]}; then vs now: {s['then_vs_now'][0]}. Betweenness by gate: {s['by_gate_betweenness'][0]}.")
    inf = ("The question that holds the lab's picture together is what salespeople arrive prepared with (Q8): it sits on more shortest paths between the other questions "
           "than any other, beyond what its number of readings gives, and it is also the designer's top broker. Vendor material (Q12) and the business case (Q18) are the "
           "next bridges; Access questions bridge a little. The written answers are the biggest hub but bridge nothing — they link only to each other. The lab's hubs follow "
           "the designer's (strength rho +0.66) while its bridges do not (betweenness rho +0.08): the lab leans on the same questions but routes between them differently "
           "(PT100 new; PT41, PT63 robustness). A reading about the lab, not about decision-makers.")
    return res, inf


def r09():
    s = S("L20261226-09")
    res = (f"Cells: {s['cells'][0]} ({s['cells'][1]}). Departing cells: {s['departing_cells'][0]} ({s['departing_cells'][1]}). By gate: {s['by_gate'][0]}. By dimension: {s['by_dimension'][0]}. "
           f"Beyond BH: {s['beyond_bh'][0]} ({s['beyond_bh'][1]}); p < 0.05 {s['p_below_05'][0]}. Groups with most departures: {s['groups_most_departures'][0]}. Items: {s['items_most_departures'][0]}. "
           f"Fragile items: {s['fragile_items'][0]}. Typical answers of all 319: {s['typical_all319'][0]}.")
    inf = ("Taken from the vendor's side, the persona barely exists. Across 49 items and 39 segments, a segment's typical answer differs from everyone's in 201 cells — about "
           "what drawing the same number of people at random would give (191) — and only one departure survives correction. The departures pile up on items whose overall "
           "answer sits on the edge between two categories, where any subset tips. The small excess sits at Access and on the country and level lines. A persona built on "
           "the middle answer of a segment mostly describes the average customer with noise (PT62, PT02, PT07 robustness; PT59: one more identity reading that finds no limit).")
    return res, inf


def r10():
    s = S("L20261226-10")
    res = (f"{s['patterns'][0]} patterns: {s['emerging'][0]} emerging ({s['emerging'][1]}), {s['candidate'][0]} candidate, {s['withdrawn'][0]} withdrawn. Status changes: "
           f"{s['status_changes'][1]}. Emerging on direction only: {s['emerging_direction_only'][0]} ({s['emerging_direction_only'][1]}). Cells: {s['cells_total'][0]} "
           f"({s['cells_total'][1]}); today {s['cells_today'][0]} ({s['cells_today'][1]}); patterns touched {s['patterns_touched_today'][0]}. Contrasts today: {s['contrasts_today'][1]}.")
    inf = ("No pattern changes status; five new candidates. Two of today's readings meet from different vantages: the vendor's vocabulary is silent where the decision-maker "
           "decides (PT97, inversion) and the meeting's table stakes are what the vendor leads with (L20261226-03, mirror) — both on Q11 and Q13, so they sit as one "
           "candidate and robustness, not yet emergence. Three readings say from three vantages that segments answer like the average (compositions, priority orders, "
           "typical answers), and one exception holds with the reading fixed in advance: larger customers want their business in the room (PT94). The door has an order "
           "after all — by channel — and it runs the same way as the order from the meeting to the case (PT99, exploratory).")
    return res, inf


RESULTS = {f"L20261226-{i:02d}": f for i, f in enumerate([r01, r02, r03, r04, r05, r06, r07, r08, r09, r10], start=1)}


def svgs(row):
    return [p.strip() for p in row.outputs.split(";") if p.strip().endswith(".svg")]


READING = [
    "- **Authority.** Scott's order of 2026-12-03 (stored lab prompt). `GOVERNANCE.md` on `main` is 1.3.0; the lane rules proposed in PR #62 and PR #66 are followed where they apply: validity engine, content as data, verdicts only from @Hokies92, nothing made canon. The lab's shape (10 analyses, `exploration/lab/`, branch `explore/lab-<date>`) follows Scott's order.",
    "- **Base.** Cut from `main` (`184f203`). The 2026-12-03 to -25 runs (PR #67–#89) are not merged, so the shared files are carried forward from the 2026-12-25 branch (`caab02c`): `exploration/lab/patterns.csv`, `method_candidates.csv`, `verdicts.csv` and `accepted/index.csv` on this branch contain everything from the earlier runs, updated. If the PRs are merged in order, this branch's versions supersede the earlier ones. Files read from the 2026-12-25 branch (patterns, meta-matrix, catalogue) are snapshotted unchanged in `inputs/` with their source commit and SHA-256 (`inputs/inputs_manifest.csv`).",
    "- **Verdicts.** PR #67–#89 have no comments, reviews or review comments from @Hokies92 (GitHub REST, checked this run). `verdicts.csv` and `accepted/index.csv` stay empty; no output is accepted yet, so no accepted output is an input today. Twenty-three runs (230 analyses) now wait for a verdict.",
    "- **Where to look (chosen today).** Leads named on 2026-12-25: PT95 inside each function (L20261226-01, rotation); PT94 with the reading fixed in advance (L20261226-02); PT92 with every door indicator (L20261226-06); PT29 / PT73 with a second classification — the vendor's own vocabulary (L20261226-04, inversion). New lines: the three-part Q13 answer read as one composition (L20261226-03, mirror; new method LM34), the 'please specify' answers no run had read (L20261226-05, structured ↔ written), whether an average customer exists for priority orders (L20261226-07, new method LM33), which questions broker the lab's readings (L20261226-08) and the vendor's segment personas as medians (L20261226-09, identity). The PT89 margin stays with Scott (proposal carried).",
    "- **Changes made after seeing results (stated, exploratory).** L20261226-05: stem citations were counted as 'offered' after the first run (L23 'Not yes' is the stem of Q15 itself; without it every Q15 answer 'moved'). L20261226-06: the agreement between the channels order and the later order was added after the first run, because the fixed door × later reading left one pair comparable in both; PT99 rests on it. L20261226-02, -04, -05, -06, -07, -09: label, legend and layout fixes only. The five new patterns (PT96–PT100) were written after seeing their results. No threshold, item set, group set, prior, null or pattern rule was changed after results otherwise.",
    "- **Standards carried from Scott's review of 2026-12-03:** differences between two items of one question count only beyond the worst-case standard error (L20261226-04); no comparison of valued with received across different questions except side by side inside each question (L20261226-04) or as ranks; written answers beside structured ones are colour (L20261226-05); pattern status by the rule fixed in advance, unchanged.",
    "- **Data.** Group-level shares from `04_analytics_library/outputs/T01/gate_profile.csv`; groups from `01_instrument_reconstruction/cohorts.csv` and `cohort_dimensions.csv`; wording from `question_map.csv`; scales from `response_scales.csv`; vendor vocabulary from `asymmetry_lexicon.csv`; written answers and codes from `05_open_ended/corpus.csv` and `codes.csv`; the designer's thread graph from `04_analytics_library/outputs/T06/`; registers and the engine's lists from `06_visualization/inventory/`; earlier lab outputs from `inputs/`. Counts are reconstructed as round(share × base). No respondent is given a role level or stakeholder type. The study date is not used.",
    "- **Integrity.** `sha256sum -c 00_source/MANIFEST.sha256` passes; every script re-runs byte-identical (`scripts/run_all.py`); the diff touches only `exploration/lab/`.",
]

NEXT = [
    "PT97 beside L20261226-03: the vendor's vocabulary is silent on the two qualities that most often set a meeting apart, and names the ones that are table stakes. A third vantage would make this emerging: read the written Q21 answers (what differentiates a vendor) for 'structured / to the point' and 'my business problem' by concept — colour only by rule, so the structured side needs another question (Q1 'what makes a vendor strategic', where 'Understand our business…' leads).",
    "PT99 (reachability travels): the agreement was read after the fixed result. Repeat it with the reading fixed in advance — channels order against each later indicator separately — and with Q6 (appointments accepted) as the Access indicator in place of the channels.",
    "PT96: which level carries the worse experience moves with function. Rotate once more along company size inside each function where groups allow (none of the published cross tables do; proposal only) — or read the same curves for the decision stages (S5) as overlapping groups, descriptively.",
    "PT98: the 'other' boxes lean to money. The structured side of the same move is PT60 (no question asks about price): pair them by concept in a joint display once Scott rules on the written-beside-structured rule.",
    "Q7 (reasons to take an appointment) is the one question whose priority orders differ beyond sampling between segments (L20261226-07): read which segments reorder it, with LM17 rank-biased overlap or BY02 on the top two reasons.",
    "Engine gaps carried: contact roles (P20261226-01); respondent-level rankings for LM33 (P20261226-02); Q9, Q10, Q16, Q19 top-box fields (P20261226-03).",
]

RULE_PROPOSALS = [
    "**An equivalence margin for 'no difference' readings (for Scott; carried).** L20261224-04 (margin) and L20261225-02 (Bayes factors) read the same 3,705 comparisons and disagree. Today three more 'segments answer alike' readings (L20261226-03, -07, -09) were read against sampling nulls, not against a margin, so they count as robustness only. Proposal unchanged: a cell reading sameness may be SUPPORTS only if it shows equivalence within a margin Scott sets. Nothing changes until Scott merges a fix/ branch.",
    "**Readings added after the first run (for Scott; carried from 2026-12-25).** Today two readings were added after results (L20261226-05 stem citations, L20261226-06 channels × later), both stated; PT99 rests on one of them. Proposal unchanged: such a cell may be SUPPORTS for a new candidate but cannot count toward emergence until a later run repeats it with the reading fixed in advance. (Applied today in spirit: L20261226-02 repeats PT94's added reading with the reading fixed in advance.)",
    "**Sibling patterns on the same answers (for Scott; carried).** PT96 reads the same answers as PT39, PT43 and PT95; PT99 the same answers as PT10, PT58 and PT92. Under the proposal of 2026-12-23 each would count as robustness of the older patterns rather than as a new pattern's support.",
    "**The vendor's vocabulary as a classification (for Scott; new).** L20261226-04 and L20261226-05 used the asymmetry lexicon's citations as classes. The lexicon was authored in P1.S10a and its citations are INFERRED; if Scott confirms the citations (or the gap names, `gap_name_by_scott`), lexicon-based classes could be fixed in the engine as a field, so the lab stops authoring them per run.",
    "**Register the contact role (for Scott; carried from 2026-12-08).** Add `05_open_ended/index/contact_roles.csv` as a data-register field so IS05 (paired best / worst) and MK02 can run on it.",
    "**Carried from earlier runs.** Cooling-off for same-run emergence; link vendor views by lexicon id; merge PT73 into PT01; breadth of an evidence cell and whether a broad cell (e.g. 'Q2–Q20') blocks later support on each question (applied conservatively today: L20261226-07 and -09 are robustness of PT62); __topbox fields for Q9, Q10, Q16, Q19; NODF as a register method; Fréchet bounds as a standard output; one-sided nulls on networks; subsample null as the default; an emerging pattern needing at least one tested cell (PT15, PT79 still direction only).",
    "**Two new method candidates today: LM33 social-choice aggregation (Kemeny–Young consensus with a Condorcet check)** (L20261226-07) **and LM34 compositional data analysis of a three-part answer** (L20261226-03), each with citation and testable prerequisites in `method_candidates.csv`. LM04, LM06, LM30, LM31 and LM32 used again unchanged (LM30 with every door indicator, LM32 rotated into each function); the other four analyses use register methods (EC04, QL01, NS01, DS04). Three proposals not run (contact roles not registered; respondent-level rankings for LM33; no top-box fields for Q10 and Q16).",
]

# ---------------------------------------------------------------- report.md
def report():
    runs = A[A.status == "run"]
    L = [f"# Analysis lab — {DATE}", "",
         "Daily analysis lab, twenty-fourth run. Exploration only: nothing here is canon, and nothing here is a finding until Scott accepts it.", ""]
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
    L += ["## Patterns", "", "Method LM04 (meta-matrix; `outputs/L20261226-10_meta_matrix.csv` holds every evidence cell, earlier and new). A pattern is EMERGING "
          "only when supporting outputs come from at least two vantage points or lines of demarcation and rest on at least two different source questions; a "
          "cell that reads answers already behind the pattern is robustness and does not count; written answers beside structured ones are colour and never "
          "count. 'Tested' (reported, not used for status): whether any supporting or robustness cell rests on a corrected test or a worst-case bound. "
          "Statements are INFERRED.", "",
          "| Pattern | Status (previous) | Tested | Statement (INFERRED) | Supporting | Robustness today | Contrasts / limits | Why this status |", "|---|---|---|---|---|---|---|---|"]
    M = pd.read_csv(lc.OUT / "L20261226-10_meta_matrix.csv", keep_default_na=False)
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
    s9 = S("L20261226-10")
    H = ["<!DOCTYPE html>", '<html lang="en">', "<head>", '<meta charset="utf-8">', '<meta name="viewport" content="width=device-width, initial-scale=1">',
         f"<title>Decision Maker Study lab — {DATE}</title>",
         '<meta name="claude:search" content="A daily research notebook page for a survey of 319 business decision-makers about their experience with vendors and salespeople. '
         'Each section shows one analysis: a question, a chart, the result, a labelled interpretation and its limits, followed by a tally of patterns that recur across runs. '
         'Reads like a lab report or a set of research plates.">',
         '<meta name="claude:viewport-fit-sides" content="cover">',
         '<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600&family=Space+Grotesk:wght@700&display=swap" rel="stylesheet">',
         f"<style>{CSS}</style>", "</head>", "<body>"]
    H += ['<header class="band head"><div class="wrap">', f"<h1>Analysis lab — <span style=\"white-space:nowrap\">{DATE}</span></h1>",
          "<p>Ten analyses of what 319 decision-makers report, each from a different vantage point. Today the lab classes the meeting in the vendor's own "
          "vocabulary and finds it silent where decision-makers decide; reads the three-part 'important / differentiator' answer as one composition — what is table "
          "stakes and what sets a vendor apart; reads the 'please specify' answers no run had read; follows the worse experience into each function; and repeats "
          "PT94 with the reading fixed in advance. Holistic views: every door indicator in one order, whether an average customer exists for priority orders, which "
          "questions broker the lab's own readings, the vendor's segment personas as medians, and the pattern matrix. Exploration only: nothing here is a finding "
          "until Scott accepts it. Every number is read from a committed data file by a committed script; readings marked INFERRED are interpretation.</p>",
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
