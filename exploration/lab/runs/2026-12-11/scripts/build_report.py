#!/usr/bin/env python3
"""build_report.py — writes exploration/lab/runs/2026-12-11/report.md and index.html from committed files only: the catalogue
(analyses.csv), each output's summary and data files, exploration/lab/patterns.csv and method_candidates.csv. Every number in
the report and on the page is read from those files; readings are authored and tagged INFERRED. Structure carried from the
2026-12-10 run (commit 5991ef0).
Usage: python3 -I exploration/lab/runs/2026-12-11/scripts/build_report.py  (after write_analyses.py and L01–L10)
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


def o(oid, name):
    return pd.read_csv(lc.OUT / f"{oid}_{name}.csv", keep_default_na=False)


def pc(x, d=0):
    return f"{float(x) * 100:.{d}f}%"


def pcs(lst):
    """'Q19_6 0.392; Q19_2 0.367' -> 'Q19_6 39%; Q19_2 37%' (formatting only; values from the summary file)."""
    return "; ".join(f"{k} {pc(v)}" for k, v in (x.strip().rsplit(" ", 1) for x in lst.split(";")))


def after(note, key):
    return note.split(key, 1)[1].strip() if key in note else note


# ---------------------------------------------------------------- results (numbers from files) and readings (INFERRED)
def r01():
    s = S("L20261211-01")
    res = (f"Q13_3 'addresses … my business problems' is 'Important, and a differentiator' for {pc(s['all_q13_3_differentiator'][0])} of all 319 ({s['all_q13_3_differentiator'][1]}); "
           f"Q13_2 'well structured and to the point' {pc(s['all_q13_2_differentiator'][0])} — not separated ({s['all_q13_2_vs_q13_3_separated'][1]}). In {s['groups_q13_3_lower_bound_ge_0.5'][0]} of "
           f"{s['groups_usable'][0]} groups even the lower bound for Q13_3 is at least half. Beside it, Q8 'Frequently' (all 319): {pcs(s['all_q8_frequently'][0])}. Q8_1 (their products) "
           f"exceeds Q8_3 (my business) beyond the worst-case SE in {s['groups_q8_1_above_q8_3_separated'][0]} groups and Q8_5 (my issues) in {s['groups_q8_1_above_q8_5_separated'][0]}; "
           f"the upper bound of Q8_3 is at most half in {s['groups_q8_3_upper_bound_le_0.5'][0]} groups. Ranges across groups: Q13_3 {s['q13_3_range'][0]} ({s['q13_3_range'][1]}); "
           f"Q8_3 {s['q8_3_range'][0]} ({s['q8_3_range'][1]}).")
    inf = ("The second way into PT29, from the meeting rather than from the strategic relationship, points the same way: a meeting about the decision-maker's "
           "business problems is what sets a vendor apart for most of them, in almost every group, and salespeople arrive knowing that business about a quarter of "
           "the time — while arriving knowing their own products well over half the time, in nearly every group. The two questions are never subtracted; the gap is "
           "seen only by setting them side by side. One curiosity for later: where salespeople most often arrive knowing the business (C-level), it is among the least often "
           "called a differentiator — perhaps what is common stops setting anyone apart (CM04 can test this across groups).")
    return res, inf


def r02():
    s = S("L20261211-02")
    res = (f"Within Q13 (differentiator): 'changes my mind or teaches me' vs 'a new or better way to approach my problem' — {s['P1_all'][0]} ({s['P1_all'][1].split('; ', 1)[1]}); "
           f"groups: {s['P1_groups'][0]}. Important at all: {s['P2_all'][0]}; {s['P2_groups'][0]} ({s['P2_groups'][1].split('; ', 1)[1]}). 'Teaches me a new way of approaching my "
           f"problems' vs the same outcome: {s['P3_all'][0]} ({s['P3_all'][1].split('; ', 1)[1]}); groups: {s['P3_groups'][0]}. Within Q11 (valuable meeting): insights I had not "
           f"considered {s['P5_all'][0]} ({s['P5_all'][1].split('; ', 1)[1]}); and against 'shows they understand my business issues' {s['P6_all'][0]} "
           f"({s['P6_all'][1].split('; ', 1)[1]}); {s['P6_groups'][0]} ({s['P6_groups'][1].split('; ', 1)[1]}). Of {s['looks_outcome_higher'][1].split('of ')[1]}, the "
           f"outcome wording is higher in {s['looks_outcome_higher'][0]}; {s['looks_separated'][0]} are separated ({s['looks_separated'][1].split('; ')[1]}).")
    inf = ("The word 'teach' is not what loses. Teaching that starts from the decision-maker's problems ('a new way of approaching my problems') sets a vendor "
           "apart about as often as the outcome itself; what trails, in direction, is teaching framed as changing the decision-maker's mind. And when a meeting is "
           "judged valuable, being shown that the salesperson understands the business beats being handed insights. The vendor's 'challenge the customer' and the "
           "decision-maker's 'help me with my problem' describe the same visit from opposite sides — most gaps are inside the worst-case band, so this is direction, "
           "except on Q11.")
    return res, inf


def r03():
    s = S("L20261211-03")
    res = (f"All 319 (313 on the ladder): {s['all_ladder'][0]}; median rung {s['all_median_rung'][0]} — {s['all_median_rung'][1]}. Cumulative: {s['all_cumulative'][0]}. Rungs 4–5 "
           f"(most or all of the justification by the decision-maker): {pc(s['all_self_built_4_5'][0])}; rungs 1–2: {pc(s['all_quantify_with_change_1_2'][0])}. Medians by group: "
           f"{s['median_rung_by_group'][0]} ({s['groups_median_fragile'][0]} of {s['groups_usable'][0]} fragile). Not rung 3: {s['groups_median_not_3'][0]}. Rungs 4–5 range "
           f"{s['self_built_range'][0]} ({s['self_built_range'][1]}). 'A simple task' below 15% in {s['groups_rung1_below_0.15'][0]} groups.")
    inf = ("The typical decision-maker, holding the vendor's material, can put numbers on the impact but not on how it changes in their own environment, and must "
           "customise heavily — that is the median in almost every kind of decision-maker. About one in ten finds it simple. The vendor's business-case kit gets the "
           "customer onto the ladder, not up it. Only the C-level groups (and Germany) sit a rung higher, and not reliably.")
    return res, inf


def r04():
    s = S("L20261211-04")
    res = (f"All 319: {s['all_q7_2_q7_3'][0]} ({s['all_q7_2_q7_3'][1]}). ITDM: {s['itdm_q7_2_q7_3'][0]} ({s['itdm_q7_2_q7_3'][1]}). BDM: {s['bdm_q7_2_q7_3'][0]} "
           f"({s['bdm_q7_2_q7_3'][1]}). Between functions — IT problem: {s['function_q7_3'][0]} ({s['function_q7_3'][1]}; {s['q7_3_function_effect'][0]}); business problem: "
           f"{s['function_q7_2'][0]} ({s['function_q7_2'][1]}). Within levels: {s['level_pairs'][0]}. {s['significant_bh'][0]} of {s['tests'][0]} tests survive BH: "
           f"{s['significant_bh'][1]}. Shown, not tested: {s['shown_not_tested'][0]}.")
    inf = ("The persona is half right. The IT problem opens the door to IT decision-makers and hardly to anyone else. But the business problem opens it to both: "
           "IT decision-makers take a meeting for a business problem about as often as for an IT problem. A vendor that brings IT problems to IT is talking to one "
           "door; a vendor that brings the business problem is talking to every door. This is also the largest single difference between groups the lab has "
           "measured — and it runs along function, not geography.")
    return res, inf


def r05():
    s = S("L20261211-05")
    res = (f"Survey, Q8 'Frequently' (all 319): {pcs(s['survey_q8_frequently'][0])}; Q8_1 is above all six others beyond the worst-case SE ({s['survey_q8_1_above_others_separated'][0]} of 6). "
           f"Written (bases {s['bases'][0]}): credited in the best — {pcs(s['written_best_plus'][0])}; blamed in the worst — {pcs(s['written_worst_minus'][0])}; named in Q21 — "
           f"{pcs(s['written_differentiator'][0])}. Best vs worst beyond the worst-case SE: {s['best_vs_worst_separated'][0]}. Concepts (INFERRED): {s['concepts_INFERRED'][0]}.")
    inf = ("What salespeople arrive with most — their own products — is rarely what decision-makers miss when a relationship goes wrong; what they arrive with "
           "least — the customer's business — is what decision-makers most often credit in their best relationships and most often blame in their worst. Seen from "
           "the receiving end, the preparation is upside down. (Survey and written answers are different units on different questions; they meet here by concept, "
           "never by number.)")
    return res, inf


def r06():
    s = S("L20261211-06")
    res = (f"{s['answers'][0]} answers ({s['answers'][1]}). τ by question (Q21–Q25): {s['tau_question'][0]}. By best vs worst: {s['tau_best_worst'][0]}. By team vs person: "
           f"{s['tau_team_person'][0]}. Beyond the within-respondent null after BH: {s['beyond_within_null_bh'][0]} of 18; not: {s['not_beyond_within_null_bh'][1]}. Primary attribution: "
           f"{s['attribution_by_team_person'][0]}. Gate by question: {s['gate_by_question'][0]}. Highest means-end rung: {s['meansend_by_question'][0]}.")
    inf = ("What decision-makers tell a vendor depends far more on whom it asks about than on whether the relationship went well. Asked about a sales team, they "
           "talk about the vendor and the first meeting (the worst teams are judged at the first meeting most of all); asked about their contact, they talk about the "
           "salesperson and the running relationship. Best or worst changes the verdict — and how far they go toward what the vendor did for them (the best contacts "
           "are described by consequences, the worst by attributes) — but hardly what the answer is about. A win/loss interview hears the frame of its own question.")
    return res, inf


def r07():
    s = S("L20261211-07")
    res = (f"All 319: {s['all_q14'][0]} (1 only our products … 5 partnering). Total inertia {s['total_inertia'][0]}: {s['inertia_ratio_to_null_median'][0]} of the redraw null median "
           f"({s['total_inertia'][1]}); {s['total_inertia_vs_subsample_null'][0]} of the subsample null median ({s['total_inertia_vs_subsample_null'][1]}). Axes: {s['axis_shares'][0]}. "
           f"Axis 1 — options {s['axis1_positive_options'][0]} against {s['axis1_negative_options'][0]}; groups {s['axis1_positive_groups'][0]} against {s['axis1_negative_groups'][0]}. "
           f"Options 1–2 above half in {s['groups_pitch_majority'][0]} of {s['groups'][0]} groups ({s['pitch_1_2_range'][0]}; {s['pitch_1_2_range'][1]}); options 4–5 {s['customer_4_5_range'][0]}.")
    inf = ("No kind of decision-maker escapes the pitch: in nearly every group most say the typical sales call is about the vendor's products or a prepared pitch, "
           "and the groups differ on this no more than random slices of the same 319 would. The map has shape, but the shape is chance. (Added today: a null that "
           "draws groups as parts of the same 319; the older redraw null overstates how much groups would differ by chance — see the rule proposals.)")
    return res, inf


def r08():
    s = S("L20261211-08")
    res = (f"{s['questions'][0]} questions, {s['pairs'][0]} pairs ({s['pairs'][1]}). Concordant beyond the restricted null after BH: {s['concordant_bh_2axes'][0]} ({s['concordant_bh_2axes'][1]}). "
           f"Median r {s['r_median_2axes'][0]} ({s['r_median_2axes'][1]}). Largest: {s['top_pairs_excess'][0]}. Links per question: {s['questions_by_concordant_links'][0]}. "
           f"{s['same_gate_vs_cross_gate_excess'][0]}; Spearman of excess with gate distance {s['excess_vs_gate_distance_spearman'][0]} ({s['excess_vs_gate_distance_spearman'][1]}).")
    inf = ("The differences between kinds of decision-maker are small (PT02), but they are not new at each gate: a group's place on the map of how it is reached "
           "(Q3) predicts its place on the maps of preparation (Q8), material (Q12) and what sets a meeting apart (Q13), and the link does not fade from Access to "
           "Case. Whether that is the segment itself, who happens to be in it, or some groups answering every scale more generously is unknown — the data that "
           "would separate these (each person's answers) do not exist for the survey.")
    return res, inf


def r09():
    s = S("L20261211-09")
    res = (f"Networks: {s['nodes'][0]} questions; {s['edges'][0]} links; {s['communities'][0]}. Agreement: {s['partition_agreement'][0]}. Edges: {s['edge_overlap'][0]}. "
           f"Answers' communities: {s['communities_ANSWERS'][0]}. Readings' communities: {s['communities_READINGS'][0]}. Links the answers make that neither the design nor the "
           f"readings make: {s['answers_links_neither_design_nor_readings'][0]}. Readings never join {s['questions_unjoined_in_readings'][0]} to another question; most connected: "
           f"{s['readings_most_connected'][0]}.")
    inf = ("The lab has a vantage point too, and it is the gates. Its readings group questions by gate more than the questionnaire's own links do — and far more "
           "than the decision-makers' answers do, whose groupings cut across the gate lines (how a group is reached travels with how it is prepared for and what it "
           "values in a meeting). Thirty-six links in the answers have not been looked at by design or by the lab. Purchase limits (Q20), strategic spending (Q2) and "
           "plan-stage help (Q19) are not yet joined to anything in the lab's readings.")
    return res, inf


def r10():
    s = S("L20261211-10")
    res = (f"{s['patterns'][0]} patterns: {s['emerging'][0]} emerging ({s['emerging'][1]}), {s['candidate'][0]} candidate, {s['withdrawn'][0]} withdrawn. Status changes: "
           f"{s['status_changes'][1]}. Emerging on direction only: {s['emerging_direction_only'][1]}. Cells today: {s['cells_today'][0]} ({s['cells_today'][1]}); total "
           f"{s['cells_total'][0]} across {s['outputs'][0]} outputs. Contrasts today: {s['contrasts_today'][1]}.")
    inf = ("Two readings now recur from a second vantage on another question: PT29 (what a salesperson could show in the sale is what decision-makers most want and "
           "least often get — now from the meeting, Q13, as well as the relationship, Q1) and PT11 (the business problem over teaching — now from what makes a "
           "meeting valuable, Q11). Today brought more limits than support: PT02's 'mainly by geography' meets its largest exception (function, on the IT problem), "
           "and its 'mainly at Access' meets group maps that hold across every gate; three readings of the written accounts (PT17, PT20, PT25) meet the finding that "
           "best and worst share one vocabulary. Five candidates are new.")
    return res, inf


RESULTS = {f"L20261211-{i:02d}": f for i, f in enumerate([r01, r02, r03, r04, r05, r06, r07, r08, r09, r10], start=1)}


def svgs(row):
    return [p.strip() for p in row.outputs.split(";") if p.strip().endswith(".svg")]


READING = [
    "- **Authority.** Scott's order of 2026-12-03 (stored lab prompt). `GOVERNANCE.md` on `main` is 1.3.0; the lane rules proposed in PR #62 and PR #66 are followed where they apply: validity engine, content as data, verdicts only from @Hokies92, nothing made canon. The lab's shape (10 analyses, `exploration/lab/`, branch `explore/lab-<date>`) follows Scott's order.",
    "- **Base.** Cut from `main` (`184f203`). The 2026-12-03 to -10 runs (PR #67–#74) are not merged, so the shared files are carried forward from the 2026-12-10 branch (`5991ef0`): `exploration/lab/patterns.csv`, `method_candidates.csv`, `verdicts.csv` and `accepted/index.csv` on this branch contain everything from the earlier runs, updated. If the PRs are merged in order, this branch's versions supersede the earlier ones. Files read from earlier branches are snapshotted unchanged in `inputs/` with their source commit and SHA-256 (`inputs/inputs_manifest.csv`).",
    "- **Verdicts.** PR #67–#74 have no comments, reviews or review comments from @Hokies92 (GitHub REST, checked this run). `verdicts.csv` and `accepted/index.csv` stay empty; no output is accepted yet, so no accepted output is an input today.",
    "- **Where to look (chosen today).** Leads named on 2026-12-10: a second question for PT29 (here Q13_3 beside Q8, with intervals) and for PT11 and PT27 (the teaching items, read as wording pairs). New vantages: the study's own stakeholder line mirrored (IT vs business problem); the typical decision-maker at the Case gate (median of Q18); the written accounts asked whether the question shapes the answer; a joint display of preparation; and three holistic views — the agenda map (Q14), whether group maps hold from gate to gate (new method LM14), and three networks of questions: designed, answered and read by the lab.",
    "- **Changes made after seeing results (stated, exploratory).** L20261211-06: the primary means-end code is always the attribute rung, so the layer was re-read as the highest rung reached; an answer without a primary behaviour code is left out of that layer only. L20261211-07: a second null (groups as subsamples of the 319) was added after the first null put the observed spread below its band. L20261211-04: a phi / tau effect size was added to set the function difference beside the 2026-12-10 tau results. Several visuals were re-laid out for legibility. No result was dropped.",
    "- **Standards carried from Scott's review of 2026-12-03:** differences between two items of one question count only beyond the worst-case standard error; no comparison of valued with received across different questions; written answers beside structured ones are colour; pattern status by the rule fixed in advance, unchanged.",
    "- **Data.** Group-level shares from `04_analytics_library/outputs/T01/gate_profile.csv`; groups from `01_instrument_reconstruction/cohorts.csv` and `cohort_dimensions.csv`; wording from `question_map.csv`; scales from `response_scales.csv`; fields from `06_visualization/inventory/data_register.csv`; written answers from `05_open_ended/corpus.csv` and codes from `05_open_ended/codes.csv`; the instrument's thread graph from `04_analytics_library/outputs/T06/`; registers and the engine's lists from `06_visualization/inventory/`; earlier lab outputs from `inputs/`. Counts are reconstructed as round(share × n). No respondent is given a role level or stakeholder type. The study date is not used.",
    "- **Integrity.** `sha256sum -c 00_source/MANIFEST.sha256` passes; every script re-runs byte-identical (`scripts/run_all.py`); the diff touches only `exploration/lab/`.",
]

NEXT = [
    "PT29 and PT01 across groups: CM04:Q8_3__topbox+Q13_3__differentiator is valid — do the groups whose salespeople more often arrive knowing the business less often call it a differentiator (what is common stops setting anyone apart)? Ecological, across groups only.",
    "PT32 (business problem opens every door): a second question — Q11_1 'helps me think about how to solve a business problem' and Q13_3 by function (IS03), and Q8_3 vs Q8_1 by function, to see whether IT decision-makers are also prepared for as product buyers.",
    "PT30 (groups keep their places): which line drives the shared arrangement — the first axis of the Q3 map read by dimension, and the same map with geography removed; and the subsample null (L20261211-07) applied to earlier null bands.",
    "PT33 (the question shapes the answer): LM13 on the 'please specify' answers (Q1, Q7, Q11, Q15, Q18 Other) — does the question they were written to predict what they say?",
    "PT34 (the lab reads by gate): pick the next analyses from the 36 links in the answers that neither the design nor the lab has looked at (e.g. Q2 with Q12, Q14, Q18; Q3 with Q19).",
]

RULE_PROPOSALS = [
    "**Null bands for group spread (for Scott).** L20261209-07 (CM01 on Q17, Q18) and today's L20261211-07 use a null that redraws each group independently from the all-319 shares. Groups are large parts of the same 319 (finite population), so that null overstates how far groups would scatter by chance; on Q14 the observed spread fell below it. Proposal: use the subsample (multivariate hypergeometric) null as the reference in later runs and re-read earlier 'within the null band' results against it. Nothing changes until Scott agrees.",
    "**PT02 wording (for Scott).** PT02 ('groups differ mainly at Access, and mainly by geography') met two limits today: the largest single difference sits at Access along function (L20261211-04), and group arrangements hold across all gates (L20261211-08). Scott may keep it (`accept PT02`), restate it, or reject it with a reason.",
    "**PT23 and PT15 (carried).** Still awaiting `accept` or `reject — <reason>`.",
    "**Engine gaps (carried and new).** QL04 has no Q14 entry (P20261211-01); IS05 has no written-code entry (P20261211-03). Proposal: add these through a fix/ branch to `scripts/p6_build_inventory.py`.",
    "**New method candidates (for Scott).** LM13 (Goodman–Kruskal τ on answer-level codes with a within-respondent null) and LM14 (PROTEST with restricted permutations) are added to `exploration/lab/method_candidates.csv` with testable prerequisites; they stay candidates until accepted. LM04 was used again unchanged.",
    "**Pattern status (carried from 2026-12-06).** An emerging pattern should need at least one supporting or robustness cell on a corrected test, a null band or a worst-case bound. Today PT12 and PT15 are still emerging on direction alone.",
]


# ---------------------------------------------------------------- report.md
def report():
    runs = A[A.status == "run"]
    L = [f"# Analysis lab — {DATE}", "",
         "Daily analysis lab, ninth run. Exploration only: nothing here is canon, and nothing here is a finding until Scott accepts it.", ""]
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
    L += ["## Patterns", "", "Method LM04 (meta-matrix; `outputs/L20261211-10_meta_matrix.csv` holds every evidence cell, earlier and new). A pattern is EMERGING "
          "only when supporting outputs come from at least two vantage points or lines of demarcation and rest on at least two different source questions; a "
          "cell that reads answers already behind the pattern is robustness and does not count; written answers beside structured ones are colour and never "
          "count. 'Tested' (reported, not used for status): whether any supporting or robustness cell rests on a corrected test or a worst-case bound. "
          "Statements are INFERRED.", "",
          "| Pattern | Status (previous) | Tested | Statement (INFERRED) | Supporting | Robustness today | Contrasts / limits | Why this status |", "|---|---|---|---|---|---|---|---|"]
    M = pd.read_csv(lc.OUT / "L20261211-10_meta_matrix.csv", keep_default_na=False)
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
    s9 = S("L20261211-10")
    H = [f"<title>Decision Maker Study lab — {DATE}</title>",
         '<meta name="claude:search" content="A daily research notebook page for a survey of 319 business decision-makers about their experience with vendors and salespeople. '
         'Each section shows one analysis: a question, a chart, the result, a labelled interpretation and its limits, followed by a tally of patterns that recur across runs. '
         'Reads like a lab report or a set of research plates.">',
         '<meta name="claude:viewport-fit-sides" content="cover">',
         '<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600&family=Space+Grotesk:wght@700&display=swap" rel="stylesheet">',
         f"<style>{CSS}</style>"]
    H += ['<header class="band head"><div class="wrap">', f"<h1>Analysis lab — <span style=\"white-space:nowrap\">{DATE}</span></h1>",
          "<p>Ten analyses of what 319 decision-makers report, each from a different vantage point. Today sets what decision-makers want from a meeting beside "
          "what salespeople arrive with, reads teaching in the vendor's words and in the decision-maker's, mirrors the study's own stakeholder line (the IT "
          "problem and the business problem), finds the typical decision-maker's rung on the business-case ladder, and asks whether a win/loss question shapes "
          "its own answer. Three holistic views: a map of the agenda decision-makers meet, whether each kind of decision-maker keeps its place from gate to gate, "
          "and three networks of questions — as designed, as answered, and as the lab has read them. Exploration only: nothing here is a finding until Scott "
          "accepts it. Every number is read from a committed data file by a committed script; readings marked INFERRED are interpretation.</p>",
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
          f"<pre>accept {e(runs.iloc[0].output_id)}\nreject {e(runs.iloc[1].output_id)} — &lt;reason&gt;\naccept PT29</pre>",
          f"<p class='inf'>Source: <code>exploration/lab/runs/{DATE}/report.md</code> on branch <code>explore/lab-{DATE}</code>.</p>", "</div></main>"]
    (RUN / "index.html").write_text("\n".join(H) + "\n", encoding="utf-8")


if __name__ == "__main__":
    report()
    page()
