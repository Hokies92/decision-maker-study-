#!/usr/bin/env python3
"""build_report.py — writes exploration/lab/runs/2026-12-23/report.md and index.html from committed files only: the catalogue
(analyses.csv), each output's summary and data files, exploration/lab/patterns.csv and method_candidates.csv. Every number in
the report and on the page is read from those files; readings are authored and tagged INFERRED. Structure carried from the
2026-12-22 run (commit 8641d09).
Usage: python3 -I exploration/lab/runs/2026-12-23/scripts/build_report.py  (after write_analyses.py and L01–L10)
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
    s = S("L20261223-01")
    res = (f"All 319: {s['all_319'][0]}. Trends run: {s['trends_run'][0]} ({s['trends_run'][1]}); not run: {s['not_run_r15'][1]}. p < 0.05: {s['p_below_05'][0]}; beyond BH: "
           f"{s['bh_below_05'][0]}; share rising along the line in {s['rising_with_line'][0]} of {s['trends_run'][0]} (direction only). Committee (L18): {s['committee_L18'][0]}. "
           f"Internal sale (L17): {s['internal_sale_L17'][0]}. Risk (L21): {s['risk_L21'][0]}. Implementation (L19): {s['implementation_L19'][0]}. Departure from trend below 0.05: "
           f"{s['departure_below_05'][0]}. Shown only: {s['shown_only'][0]}.")
    inf = ("The bigger account does not bring the bigger committee. Along company size, revenue and whom the customer's company sells to, none of the six reasons a "
           "purchase stalled — another vendor, value not envisioned, risk, the widening circle, the internal sale, nobody to hand it to — rises or falls beyond chance "
           "(none even before correction); about one in four stalls on the widening circle in every band, and risk does not grow with the company. The vendor's "
           "account tiers plan for a committee and a risk that scale with the customer; the customers report much the same stalls at every size (PT02, PT04 "
           "robustness; read as 'no linear trend of the size these bases can detect', not as 'no difference').")
    return res, inf


def r02():
    s = S("L20261223-02")
    res = (f"Bases: {s['bases'][0]}. Satisfiers: {s['satisfiers'][0]} ({s['satisfiers'][1]}). Dissatisfiers: {s['dissatisfiers'][0]} ({s['dissatisfiers'][1]}). Present in both, not "
           f"separated: {s['critical_both'][0]} ({s['critical_both'][1]}). Rare (< 5 respondents): {s['rare'][0]}. Never written: {s['never_written'][0]} — {s['never_written'][1]}. "
           f"The six beliefs PT85 named: {s['pt85_beliefs'][0]}. Inside the person questions: {s['L25_person'][0]} ({s['L25_person'][1]}). Most written: {s['most_written'][0]}.")
    inf = ("Of the vendor's after-the-meeting vocabulary, decision-makers write about one thing: the person who carries the relationship — in seven of ten best "
           "accounts and six of ten worst. The buying committee, risk, the implementation handoff and win/loss barely appear or never do; nor do the vendor's words "
           "for reaching them (screening, introductions, the meeting set). Being taught and being shown the path to value appear only in the best accounts; being "
           "condescended to only in the worst. Inside the person questions, nearly every best-relationship answer was coded to the person, against three in four "
           "worst-relationship answers. The vendor plans in "
           "stages and roles; the customer remembers a person (new candidate PT86; PT27, PT20, PT44, PT09, PT40 robustness; PT85 limit — the six beliefs are now examined).")
    return res, inf


def r03():
    s = S("L20261223-03")
    res = (f"All 319: {s['all_319'][0]}. 'Others got involved' or 'struggled to get others on board': {s['union_q15_4_5_all'][0]} ({s['union_q15_4_5_all'][1]}); lower bound "
           f"across the {s['groups'][0]} groups {s['union_lower_bound_range'][0]}. Across groups — easy to share inside: {s['easy_share_range'][0]} (below half in "
           f"{s['easy_below_half_groups'][0]}); committee {s['committee_range'][0]}; on board {s['internal_sale_range'][0]}; nobody to delegate to {s['delegate_range'][0]}. Level: "
           f"{s['level'][0]}. Shown only: {s['shown_only'][0]}.")
    inf = ("Two in three decision-makers say they can pass the vendor's material on inside — and between a quarter and a half saw a purchase stall on the widening "
           "circle or the internal sale. Read through Williamson's lens, the cost of carrying the idea inside sits with the decision-maker: the vendor's 'champion' "
           "is a person doing the vendor's work inside their own company, and for at least one in four it is where the purchase dies. Vice presidents are the exception: about one in twenty "
           "stalled on getting others on board and one in seven on the widening circle, against one in five or more at every other level (new candidate PT87; PT04 "
           "robustness; a limit to PT39, which reads vice presidents' experience as the worse one past the meeting).")
    return res, inf


def r04():
    s = S("L20261223-04")
    res = (f"Answers: {s['answers'][0]} ({s['answers'][1]}); codable {s['codable'][0]} ({s['codable'][1]}). Attribution: {s['attribution'][0]}; own company in the Q15 additions "
           f"{s['own_company_q15'][0]}. Valence: {s['valence'][0]}. Vendor beliefs seen by the coders: {s['lexicon'][0]}. Quotations (VERBATIM): {s['quotes'][0]}. Tests: none (R05).")
    inf = ("When the list runs out, decision-makers write about the vendor and its offer more than about their own company: what they add to why a purchase stalled "
           "is mostly the vendor's or the product's doing ('vaporware', budget), and where the help to shape a vision or build a case was not on the list they ask for "
           "cost and return — a project plan and cost estimate, a quantified ROI. Small, self-selected counts: colour beside the structured answers, never a test of "
           "them (PT04, PT37, PT60 colour).")
    return res, inf


def r05():
    s = S("L20261223-05")
    res = (f"All 319: {s['all_319'][0]}; kept back among those with a limit {s['kept_back_of_limit_all'][0]}. Employees (no limit / shared / kept back / don't know): {s['employees'][0]}. "
           f"Revenue: {s['revenue'][0]}. Tests, employees: {s['tests_employees'][0]}. Tests, revenue: {s['tests_revenue'][0]}. Beyond BH: {s['bh_below_05'][0]}. A limit across bands "
           f"{s['has_limit_range'][0]}; kept back of a limit {s['kept_back_range'][0]}. Shown only: {s['shown_only'][0]}.")
    inf = ("Company size tells the vendor nothing about the authority it qualifies on. In every size and revenue band about half have a purchase limit and more than "
           "eight in ten of those keep it to themselves; the answer does not differ by size beyond chance (where R15 allows the test). The enterprise account does not "
           "come with a bigger, known signing limit — the limit is held back the same way at every size (PT16, PT02 robustness).")
    return res, inf


def r06():
    s = S("L20261223-06")
    res = (f"Bases: {s['bases'][0]}. {s['regions'][0]}. p < 0.05: {s['p_below_05'][0]} ({s['p_below_05'][1]}); beyond BH: {s['bh_below_05'][0]}. Largest difference "
           f"{s['largest_difference'][0]}; detectable h {s['detectable_h'][0]}. Countries (Q15_1 … Q15_6): {s['countries'][0]}; ranges {s['country_range'][0]}. Shown only: {s['shown_only'][0]}.")
    inf = ("Past the meeting, geography does not separate why purchases stall. Europe and North America give the same reasons within chance after correction; the "
           "largest gap — North American decision-makers more often struggled to get others on board — does not survive it. The line along which kinds of decision-maker "
           "differ most is drawn at the door, not at the stall (PT07 limit; PT02 robustness).")
    return res, inf


def r07():
    s = S("L20261223-07")
    res = (f"Answers coded L25: {s['answers'][0]} ({s['answers'][1]}). Best network: {s['network_best'][0]}; worst: {s['network_worst'][0]}. Edge overlap {s['edge_overlap'][0]} "
           f"({s['edge_overlap'][1]}). Most frequent, best: {s['top_best'][0]}; worst: {s['top_worst'][0]}. Beyond BH: {s['beyond_bh'][0]} — {s['beyond_bh'][1]}. p < 0.05: "
           f"{s['p_below_05'][1]}.")
    inf = ("The best contact is described by what they bring — knowledge of the business, continuity, the vendor's organisation worked on the customer's behalf — "
           "and the worst by what they fail to do: put the customer before the sale, know the business, stay committed. The two networks share fewer links than chance "
           "would give: the worst relationship is not the best one with the signs turned. The vendor's 'account management' is, in the customer's words, a person who "
           "either works their own company for the customer or works the customer for the sale (PT20, PT44 robustness, now beyond correction).")
    return res, inf


def r08():
    s = S("L20261223-08")
    res = (f"{s['pairs'][0]} pairs. Median Mantel r {s['median_r'][0]} ({s['median_r'][1]}); p < 0.05 {s['p_below_05'][0]} ({s['p_below_05'][1]}); beyond BH {s['bh_below_05'][0]}. "
           f"Unweighted robustness: {s['unweighted_bh_below_05'][0]} ({s['unweighted_bh_below_05'][1]}). Alike distances but barely agreeing types: {s['alike_distances_flat_types'][0]} "
           f"({s['alike_distances_flat_types'][1]}). Spearman r with yesterday's ARI {s['spearman_r_vs_ari'][0]}. Same gate vs different gates: {s['same_vs_different_gate'][0]} "
           f"({s['same_vs_different_gate'][1]}). By gate distance: {s['by_distance'][0]}. Highest: {s['highest_pairs'][0]}. Lowest: {s['lowest_pairs'][0]}. Most connected: "
           f"{s['most_connected_questions'][0]}; least: {s['least_connected_questions'][0]}.")
    inf = ("The segments do not form the same groups from question to question, but they keep their relative places: on more than half of the question pairs the "
           "39 kinds of decision-maker sit near and far from each other in the same way beyond chance, and on most of those the partitions agree barely. PT84 holds "
           "for types, not for distances. The shared structure does not follow the gates, and it is strongest at the door (how decision-makers respond to outreach, "
           "Q3) and weakest at the agenda and the case (Q14, Q17, Q15). Part of the shared structure is built in — groups overlap and complementary groups mirror "
           "each other — so this limits PT84 rather than overturning it (PT84 contrast; PT30, PT34 robustness).")
    return res, inf


def r09():
    s = S("L20261223-09")
    res = (f"Total inertia {s['total_inertia'][0]} ({s['total_inertia'][1]}). Axes: {s['axis_shares'][0]}. Inertia by question: {s['inertia_by_question'][0]}. 'Frequently' "
           f"positions: {s['frequently_positions'][0]}. Axis 1: {s['axis1_answers'][0]}; by dimension {s['axis1_by_dimension'][0]}; frequent side {s['frequent_side'][0]}; "
           f"seldom side {s['seldom_side'][0]}. Axis 2: {s['axis2_answers'][0]}; by dimension {s['axis2_by_dimension'][0]}. Level, 'Frequently' on Q9/Q10/Q16: "
           f"{s['level_frequently'][0]}; axis 1 {s['level_axis1'][0]}.")
    inf = ("From the meeting to the vendor chosen, the kinds of decision-maker line up on one axis: the same groups say 'frequently' to valuable meetings, to "
           "follow-on meetings and to choosing the vendor who turned a vision into a path — and the three questions carry the differences about equally. The axis "
           "runs by country first (France toward frequently, the United Kingdom away) and by level: vice presidents sit furthest toward seldom on all three (one in "
           "ten finds meetings frequently valuable, one in twenty frequently accepts a follow-on, one in eight frequently chooses the vision vendor), managers toward "
           "frequently. PT39 — vice presidents lean to the worse experience beyond the meeting — now recurs on a second vantage and other questions (PT39 support; "
           "PT07, PT12, PT82 robustness).")
    return res, inf


def r10():
    s = S("L20261223-10")
    res = (f"{s['patterns'][0]} patterns: {s['emerging'][0]} emerging ({s['emerging'][1]}), {s['candidate'][0]} candidate, {s['withdrawn'][0]} withdrawn. Status changes: "
           f"{s['status_changes'][1]}. Emerging on direction only: {s['emerging_direction_only'][0]} ({s['emerging_direction_only'][1]}). Cells: {s['cells_total'][0]} "
           f"({s['cells_total'][1]}); today {s['cells_today'][0]} ({s['cells_today'][1]}); patterns touched {s['patterns_touched_today'][0]}. Contrasts today: {s['contrasts_today'][1]}.")
    inf = ("PT39 — vice presidents lean to the worse experience beyond the meeting — emerges: a correspondence map of the meeting-to-vision questions puts them furthest "
           "toward seldom, on questions and a vantage different from its first support. It emerges on a cell read after the map was drawn and on answers that already "
           "support PT13, and the same day it meets a limit: vice presidents are the level least troubled by the internal sale (new candidate PT87). Flagged for Scott "
           "(cooling-off proposal). New candidate PT86: the customer remembers the person, not the vendor's stages. Four contrasts mark limits: the lab's blind spot "
           "is now examined (PT85), geography stops at the door (PT07), segment distances repeat where segment types do not (PT84), and vice presidents' internal sale (PT39).")
    return res, inf


RESULTS = {f"L20261223-{i:02d}": f for i, f in enumerate([r01, r02, r03, r04, r05, r06, r07, r08, r09, r10], start=1)}


def svgs(row):
    return [p.strip() for p in row.outputs.split(";") if p.strip().endswith(".svg")]


READING = [
    "- **Authority.** Scott's order of 2026-12-03 (stored lab prompt). `GOVERNANCE.md` on `main` is 1.3.0; the lane rules proposed in PR #62 and PR #66 are followed where they apply: validity engine, content as data, verdicts only from @Hokies92, nothing made canon. The lab's shape (10 analyses, `exploration/lab/`, branch `explore/lab-<date>`) follows Scott's order.",
    "- **Base.** Cut from `main` (`184f203`). The 2026-12-03 to -22 runs (PR #67–#86) are not merged, so the shared files are carried forward from the 2026-12-22 branch (`8641d09`): `exploration/lab/patterns.csv`, `method_candidates.csv`, `verdicts.csv` and `accepted/index.csv` on this branch contain everything from the earlier runs, updated. If the PRs are merged in order, this branch's versions supersede the earlier ones. Files read from the 2026-12-22 branch (patterns, meta-matrix, catalogue, and the ARI pairs used by L20261223-08) are snapshotted unchanged in `inputs/` with their source commit and SHA-256 (`inputs/inputs_manifest.csv`).",
    "- **Verdicts.** PR #67–#86 have no comments, reviews or review comments from @Hokies92 (GitHub REST, checked this run). `verdicts.csv` and `accepted/index.csv` stay empty; no output is accepted yet, so no accepted output is an input today. Twenty runs (200 analyses) now wait for a verdict.",
    "- **Where to look (chosen today).** Leads named on 2026-12-22: PT85's blind spot — the buying committee, risk, implementation, the internal sale (L20261223-01, -03) and the account manager (L20261223-02, -07); PT84 read with a distance correlation instead of partitions (L20261223-08). PT81 inside level and the paired contact roles could not be run (proposal only). New lines: the purchase limit along company size (L20261223-05), the stall by region (L20261223-06), the written-in answers where the list runs out (L20261223-04), and the meeting-to-vision map, never drawn (L20261223-09).",
    "- **Changes made after seeing results (stated, exploratory).** L20261223-03: the first run used the joint (both) Fréchet bounds where the union (either) was meant; corrected to the union bounds (a reader error, fixed before any reading). L20261223-04: the quotation rule changed from 'first codable answer by id' to 'longest codable answer' (selection only, no count changed). L20261223-08: an unweighted robustness reading was added after the first run, because the √base weighting could build a shared component into every question (no number of the stated design changed). L20261223-09: a level read-out ('Frequently' shares and axis-1 positions of the level groups) was added after the map was drawn; PT39's new supporting cell rests on it. PT86 and PT87 were assembled after seeing their results. No threshold, item set, group set, class, null or pattern rule was changed after results.",
    "- **Standards carried from Scott's review of 2026-12-03:** differences between two items of one question count only beyond the worst-case standard error; no comparison of valued with received across different questions except as ranks across groups (CM04, ecological) or as mirrors; written answers beside structured ones are colour; pattern status by the rule fixed in advance, unchanged.",
    "- **Data.** Group-level shares from `04_analytics_library/outputs/T01/gate_profile.csv`; groups from `01_instrument_reconstruction/cohorts.csv` and `cohort_dimensions.csv`; wording from `question_map.csv`; scales from `response_scales.csv`; vendor terms from `asymmetry_lexicon.csv`; written answers and codes from `05_open_ended/corpus.csv`, `codes.csv`, `coding_frame.csv`; registers and the engine's lists from `06_visualization/inventory/`; earlier lab outputs from `inputs/`. Counts are reconstructed as round(share × base). No respondent is given a role level or stakeholder type. The study date is not used.",
    "- **Integrity.** `sha256sum -c 00_source/MANIFEST.sha256` passes; every script re-runs byte-identical (`scripts/run_all.py`); the diff touches only `exploration/lab/`.",
]

NEXT = [
    "PT39 (emerging today, flagged): read vice presidents on the remaining Agree–Case questions not yet behind it (Q11, Q13, Q19) with a test fixed in advance (LM16 ordinal dominance against all other levels), so the next cell is not read off a map.",
    "PT87 (the internal sale is not the vice president's obstacle) beside PT13 (vice presidents least seen): are vice presidents the level that decides alone? Read S5/S6 decision stages for vice presidents (authorizing, choosing) — overlapping groups, so shares only.",
    "PT86 (the customer remembers the person): the contact-role extraction (account manager vs salesperson, best vs worst) needs a data-register field before the engine can pass it (P20261223-02); a fix/ branch for Scott.",
    "PT84 / L20261223-08: separate built-in structure from shared structure — repeat the Mantel reading with one group per complementary pair (drop BDM, North America, one of each binary split) and see how much of the shared distance survives.",
    "PT07 limit (geography stops at the door): rotate the region line through Case — Q17 and Q18 by Europe / North America (IS04, R15).",
    "Engine gaps carried: CM04 with Q15 (P20261223-03); contact roles (P20261223-02); Q9, Q10, Q16, Q19 top-box fields; CM04 with Q7.",
]

RULE_PROPOSALS = [
    "**Cooling-off for same-run emergence (for Scott; carried, now a third case).** PT39 emerged today on a cell assigned after the map was drawn. Proposal (unchanged): a pattern can become emerging only from cells of an earlier run, or by Scott's verdict.",
    "**Sibling patterns on the same answers (for Scott; new).** PT39's new support reads Q10 and Q16 for vice presidents — answers that already support PT13. The strict same-answers rule is per pattern; a sibling pattern can count answers another pattern already rests on. Proposal: treat cells on answers already behind a pattern about the same group as robustness.",
    "**Register the contact role (for Scott; carried from 2026-12-08).** Add `05_open_ended/index/contact_roles.csv` as a data-register field so IS05 (paired best / worst) and MK02 can run on it.",
    "**Carried from earlier runs.** Link vendor views by lexicon id; merge PT73 into PT01; breadth of an evidence cell and whether a broad cell (e.g. 'Q2–Q20') blocks later support on each question (applied conservatively today: L20261223-05's Q20 cell is robustness for PT02); same-day robustness; __topbox fields for Q9, Q10, Q16, Q19; NODF as a register method; Fréchet bounds as a standard output; one-sided nulls on networks; subsample null as the default (used again in L09); an emerging pattern needing at least one tested cell (PT15, PT79 still direction only).",
    "**One new method candidate today: LM28 Mantel test** (L20261223-08), with citation and testable prerequisites in `method_candidates.csv`. LM04, LM06 and LM24 used again unchanged; the other six analyses use register methods (MK02 on the lexicon layer for the first time, EC03, QL01, IS04, IS03, NS03, CM01 — CM01 on Q9, Q10, Q16 for the first time). Three proposals not run (strata not published; contact roles not registered; CM04 with Q15 not in the engine).",
]

# ---------------------------------------------------------------- report.md
def report():
    runs = A[A.status == "run"]
    L = [f"# Analysis lab — {DATE}", "",
         "Daily analysis lab, twenty-first run. Exploration only: nothing here is canon, and nothing here is a finding until Scott accepts it.", ""]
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
    L += ["## Patterns", "", "Method LM04 (meta-matrix; `outputs/L20261223-10_meta_matrix.csv` holds every evidence cell, earlier and new). A pattern is EMERGING "
          "only when supporting outputs come from at least two vantage points or lines of demarcation and rest on at least two different source questions; a "
          "cell that reads answers already behind the pattern is robustness and does not count; written answers beside structured ones are colour and never "
          "count. 'Tested' (reported, not used for status): whether any supporting or robustness cell rests on a corrected test or a worst-case bound. "
          "Statements are INFERRED.", "",
          "| Pattern | Status (previous) | Tested | Statement (INFERRED) | Supporting | Robustness today | Contrasts / limits | Why this status |", "|---|---|---|---|---|---|---|---|"]
    M = pd.read_csv(lc.OUT / "L20261223-10_meta_matrix.csv", keep_default_na=False)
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
    s9 = S("L20261223-10")
    H = ["<!DOCTYPE html>", '<html lang="en">', "<head>", '<meta charset="utf-8">', '<meta name="viewport" content="width=device-width, initial-scale=1">',
         f"<title>Decision Maker Study lab — {DATE}</title>",
         '<meta name="claude:search" content="A daily research notebook page for a survey of 319 business decision-makers about their experience with vendors and salespeople. '
         'Each section shows one analysis: a question, a chart, the result, a labelled interpretation and its limits, followed by a tally of patterns that recur across runs. '
         'Reads like a lab report or a set of research plates.">',
         '<meta name="claude:viewport-fit-sides" content="cover">',
         '<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600&family=Space+Grotesk:wght@700&display=swap" rel="stylesheet">',
         f"<style>{CSS}</style>", "</head>", "<body>"]
    H += ['<header class="band head"><div class="wrap">', f"<h1>Analysis lab — <span style=\"white-space:nowrap\">{DATE}</span></h1>",
          "<p>Ten analyses of what 319 decision-makers report, each from a different vantage point. Today the lab aims at what happens after the meeting — the vendor's "
          "buying committee, risk, internal sale and account manager: whether purchases stall differently as the customer's company grows, which of the vendor's own "
          "beliefs decision-makers write into their best and worst accounts, who carries the idea inside, what they add when the list runs out, whether the purchase "
          "limit changes with size, and whether Europe and North America stall for different reasons. Holistic views: the person who carries the relationship as a "
          "network, whether segments keep their distances where they do not keep their types, the meeting-to-vision map, and the pattern matrix. "
          "Exploration only: nothing here is a finding until Scott accepts it. Every number is read from a committed data file by a committed "
          "script; readings marked INFERRED are interpretation.</p>",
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
