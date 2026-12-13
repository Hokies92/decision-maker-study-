#!/usr/bin/env python3
"""build_report.py — writes exploration/lab/runs/2026-12-12/report.md and index.html from committed files only: the catalogue
(analyses.csv), each output's summary and data files, exploration/lab/patterns.csv and method_candidates.csv. Every number in
the report and on the page is read from those files; readings are authored and tagged INFERRED. Structure carried from the
2026-12-11 run (commit fcd6e76).
Usage: python3 -I exploration/lab/runs/2026-12-12/scripts/build_report.py  (after write_analyses.py and L01–L10)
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
    s = S("L20261212-01")
    res = (f"All 319: {s['all_319'][0]}. Across the {s['groups_usable'][0]} groups, Q8_3 'knowledgeable about my specific business' ('Frequently', range "
           f"{s['range_q8_3'][0]}) and Q13_3 'addresses … my business problems' ('differentiator', range {s['range_q13_3'][0]}) move in opposite directions: "
           f"Spearman {s['rho_q8_3_q13_3'][0]} ({after(s['rho_q8_3_q13_3'][1], 'Spearman across 39 groups; ')}; p {s['p_q8_3_q13_3'][0]}, "
           f"{after(s['p_q8_3_q13_3'][1], 'draws); ')}). Within dimensions: negative in {s['dimensions_negative'][0]} with three or more groups; opposite in "
           f"{s['two_group_dimensions_opposite'][0]} two-group dimensions. The contrast pair goes the other way: Q8_1 'knowledgeable about their company and products' "
           f"× Q13_3 Spearman {s['rho_q8_1_q13_3'][0]} (p {s['p_q8_1_q13_3'][0]}). Most-prepared groups: {s['top_q8_3_groups'][0]}.")
    inf = ("Yesterday's curiosity holds up across groups: where salespeople more often arrive knowing the business, fewer decision-makers call a meeting about their "
           "business a differentiator — consistent with 'what is common stops setting a vendor apart'. And where salespeople more often arrive knowing only their "
           "products, more decision-makers do. Read from the decision-maker's side, being met on their business is valued most where it is scarce. This describes "
           "groups, not people: it does not say a person who meets prepared salespeople values it less.")
    return res, inf


def r02():
    s = S("L20261212-02")
    res = (f"All levels (ITDM 160 vs BDM 159), P(ITDM share > BDM share): {s['function_readings'][0]}. Shares: {s['function_shares'][0]}. Q7_3 (the IT problem) "
           f"ITDM minus BDM {s['q7_3_function'][0]}. Within levels, beyond the threshold: {s['within_levels'][0]}.")
    inf = ("Turned from the door to the meeting, the IT line looks different. Only the IT problem pulls IT decision-makers in more; on everything about the business, "
           "business decision-makers ask more of the meeting — shown that the salesperson understands their business (Q11_3) and a meeting about their business "
           "problems as a differentiator (Q13_3). IT decision-makers take a meeting for a business problem about as often, but hold the meeting to the business "
           "less. Business decision-makers also more often meet salespeople who know their products (Q8_1). 'Speak tech to IT and business to the business' "
           "fits the door, not the room.")
    return res, inf


def r03():
    s = S("L20261212-03")
    res = (f"{s['tests'][0]} tests ({s['tests'][1]}); {s['holding_after_bh'][0]} hold after BH. Largest level difference: {s['largest_level_delta'][0]} "
           f"({s['largest_level_delta'][1]}). C-level vs others: Q5 (screened) {s['clevel_q5'][0]}; Q6 (appointments) {s['clevel_q6'][0]}. Vice presidents answer "
           f"lower in {s['vp_lower_in'][0]} of their comparisons: {s['vp_by_item'][0]}. Within function: {s['within_function_holding'][0]} tests hold.")
    inf = ("Seniority does not close the door; it opens it wider. C-level decision-makers have more requests screened out than directors and managers, yet accept "
           "more appointments than every other level. The vice presidents are the exception along the whole path: about as screened as C-level, fewer appointments, "
           "meetings less often worth it, and the vendor who turned a vision into a path to value less often chosen. 'Go high' meets the C-level; the level just "
           "below it is where the vendor's view and the decision-maker's diverge most. Whether vice presidents experience less or answer lower is unknown.")
    return res, inf


def r04():
    s = S("L20261212-04")
    res = (f"All 319 (several answers): {s['all_319_shares'][0]}. Fréchet bounds: at most {s['all_only_competitor_upper'][0]} gave the competitor reason alone "
           f"(the shares cannot rule out that all did); at least {s['all_some_other_reason_lower'][0]} gave another reason. 'A different vendor' vs 'could not "
           f"envision how the value would be delivered': {s['all_q15_1_vs_q15_2'][0]} ({s['all_q15_1_vs_q15_2'][1]}). In {s['groups_largest_other_q15_2'][0]} of "
           f"{s['groups_usable'][0]} groups the value reason is the largest after the competitor; it is as common or more in {s['groups_q15_2_ge_q15_1'][0]}; the "
           f"competitor reason is separated above it in {s['groups_q15_1_separated_above_q15_2'][0]}. Upper bound on 'competitor alone' across groups: "
           f"{s['only_competitor_upper_range'][0]}. Written 'other' reasons: {s['written_other'][0]}.")
    inf = ("A win/loss record that says 'lost to competitor' captures the most common answer, but not a separable one: in no group does going to another vendor "
           "stand clearly above not seeing how the value would be delivered. At least four in ten who walked away gave a reason that sits with the vendor's case "
           "or inside their own company. The bounds cannot tell how often the two come together — only that the competitor category can hide the value reason.")
    return res, inf


def r05():
    s = S("L20261212-05")
    res = (f"All 319: {s['all_319'][0]}; of those with a limit, {s['all_not_willing_given_limit'][0]} will not say what it is. Test A (limit vs none): "
           f"{s['tests_A'][0]}. Test B (willing vs not, given a limit): {s['tests_B'][0]}. Level — combined, share with a limit: {s['level_has_limit'][0]}; will "
           f"not share: {s['level_not_willing'][0]}. Range across groups: {s['has_limit_range'][0]} ({s['has_limit_range'][1]}).")
    inf = ("The persona map predicts authority less than a salesperson assumes. In direction, more senior decision-makers less often have a limit (C-level about a "
           "third, directors and managers more than half) — but after correction no line of demarcation separates who has one, and the differences that exist "
           "are near the smallest this study could detect. What holds everywhere is reticence: most of those with a limit will not tell the salesperson.")
    return res, inf


def r06():
    s = S("L20261212-06")
    res = (f"Behaviour mentions: {s['mentions'][0]}; per answer {s['codes_per_answer'][0]} ({s['codes_per_answer'][1]}). Coverage {s['coverage'][0]}. Rarefied to "
           f"{s['rarefied_to'][0]} mentions each — richness: {s['q0_rarefied'][0]}; exp Shannon: {s['q1_rarefied'][0]}; inverse Simpson: {s['q2_rarefied'][0]}. "
           f"Best minus worst: {s['best_minus_worst_rarefied'][0]}; intervals separated: {s['best_vs_worst_separated'][0]}. Most frequent: {s['top3'][0]}.")
    inf = ("Held to the same amount said, praise and blame are about equally varied: the best accounts name one or two more distinct behaviours than the worst, "
           "within the intervals. This supports the review that withdrew 'praise is plural, blame is singular' — the difference was length. What differs is "
           "which behaviour leads: knowing the business leads both the abstract and the best; not putting the customer first leads the worst.")
    return res, inf


def r07():
    s = S("L20261212-07")
    res = (f"{s['questions'][0]} questions. Axis 1 holds {s['axis1_share'][0]} of the variation ({s['axis1_share'][1]}); axes 1–2 {s['axes12_share'][0]} "
           f"({s['axes12_share'][1]}). Axis 1 by dimension (vs share of groups): {s['axis1_by_dimension'][0]}. Axis 2, top: {s['axis2_by_dimension_top3'][0]}. "
           f"Questions carrying axis 1 most: {s['axis1_by_question_top5'][0]}; least: {s['axis1_by_question_bottom3'][0]}. Ends of axis 1 — {s['axis1_ends'][0]}. "
           f"Without region and country groups: {s['without_geography'][0]} ({s['without_geography'][1]}).")
    inf = ("There is one shared arrangement across the gates, well beyond chance, and geography sets most of it: Europe and France at one end, North America and the "
           "United States at the other, with IT C-level beside Europe and business vice presidents beside the United States. It is carried by how decision-makers are "
           "reached and why they meet (Q3, Q7), how salespeople arrive (Q8), what makes a meeting valuable (Q11) and how material lands (Q12) — not by vision and "
           "case-building (Q14, Q16, Q17). Remove geography and the arrangement barely moves (function then leads): the groups' places are not geography alone.")
    return res, inf


def r08():
    s = S("L20261212-08")
    res = (f"Respondents: {s['respondents'][0]}. Same code in the abstract and the best account: {s['same_code_best'][0]} ({s['same_code_best'][1]}); in the worst: "
           f"{s['same_code_worst'][0]} ({s['same_code_worst'][1]}). {s['pairs_tested'][0]} abstract → remembered pairs tested; {s['pairs_holding_after_bh'][0]} hold "
           f"after BH. Strongest same-code pairs: {s['same_code_pairs_top'][0]}. Strongest cross pairs: {s['top_cross_pairs'][0]}.")
    inf = ("Asking what matters is not empty: for nearly half the decision-makers, what they call a differentiator reappears in what they credit their best vendor "
           "with, and for a third in what their worst lacked — well above chance. But for most it does not; no single pairing is strong enough to survive "
           "correction. A voice-of-the-customer question recovers part of what customers remember, not a reliable map of it.")
    return res, inf


def r09():
    s = S("L20261212-09")
    res = (f"{s['cells'][0]} cells ({s['cells'][1]}). Median share of answer variety between groups {s['median_between_share'][0]} ({s['median_between_share'][1]}); "
           f"within groups {s['median_within_share'][0]}. Null medians: {s['null_medians'][0]} ({s['null_medians'][1]}). Cells above the 95th percentile: "
           f"{s['above_p95'][0]} ({s['above_p95'][1]}). After BH: {s['holding_after_bh'][0]}. By line: {s['by_dimension_top3'][0]}; lowest {s['by_dimension_bottom2'][0]}.")
    inf = ("About 98–99% of the variety in what decision-makers answer at Agree and Vision lies within the published segments, where only the person in the room "
           "can meet it. There is a little more between-group variety than chance (about three times as many cells above the 95th percentile as expected), led "
           "by country — but no single cell survives correction. The null proposed yesterday does not change this: when the groups partition the sample, the "
           "subsample and independent nulls agree. The proposal matters only where a group is set against all 319, which contains it.")
    return res, inf


def r10():
    s = S("L20261212-10")
    res = (f"{s['patterns'][0]} patterns: {s['emerging'][0]} emerging ({s['emerging'][1]}), {s['candidate'][0]} candidate, {s['withdrawn'][0]} withdrawn. Status changes: "
           f"{s['status_changes'][1]}. Emerging on direction only: {s['emerging_direction_only'][1]}. Cells today: {s['cells_today'][0]} ({s['cells_today'][1]}); total "
           f"{s['cells_total'][0]} across {s['outputs'][0]} outputs. Contrasts today: {s['contrasts_today'][1]}.")
    inf = ("No pattern changed status today; four new candidates (PT35–PT38). Today strengthened readings more than it extended them: C-level reachability (PT10) "
           "gains a new question (screening), vice presidents (PT13), purchase limits (PT16) and the shared arrangement (PT30, PT34) are confirmed another way. "
           "PT02 meets three more limits — function and level separate groups at Agree and Vision, and the shared axis runs through Agree and Vision too — so its "
           "wording 'mainly at Access' now has more contrasts than support from today. PT04's 'inside the company' meets the larger value reason.")
    return res, inf


RESULTS = {f"L20261212-{i:02d}": f for i, f in enumerate([r01, r02, r03, r04, r05, r06, r07, r08, r09, r10], start=1)}


def svgs(row):
    return [p.strip() for p in row.outputs.split(";") if p.strip().endswith(".svg")]


READING = [
    "- **Authority.** Scott's order of 2026-12-03 (stored lab prompt). `GOVERNANCE.md` on `main` is 1.3.0; the lane rules proposed in PR #62 and PR #66 are followed where they apply: validity engine, content as data, verdicts only from @Hokies92, nothing made canon. The lab's shape (10 analyses, `exploration/lab/`, branch `explore/lab-<date>`) follows Scott's order.",
    "- **Base.** Cut from `main` (`184f203`). The 2026-12-03 to -11 runs (PR #67–#75) are not merged, so the shared files are carried forward from the 2026-12-11 branch (`fcd6e76`): `exploration/lab/patterns.csv`, `method_candidates.csv`, `verdicts.csv` and `accepted/index.csv` on this branch contain everything from the earlier runs, updated. If the PRs are merged in order, this branch's versions supersede the earlier ones. Files read from earlier branches are snapshotted unchanged in `inputs/` with their source commit and SHA-256 (`inputs/inputs_manifest.csv`).",
    "- **Verdicts.** PR #67–#75 have no comments, reviews or review comments from @Hokies92 (GitHub REST, checked this run). `verdicts.csv` and `accepted/index.csv` stay empty; no output is accepted yet, so no accepted output is an input today.",
    "- **Where to look (chosen today).** Leads named on 2026-12-11: PT29 across groups (here CM04, Q8_3 × Q13_3); PT32 on a second question (here BY02 on Q8, Q11, Q13); PT30's driving line (here one joint CM03 map); the subsample null proposed for group spread (here CY01, both nulls side by side). New vantages: level along the gates with a new ordinal method (LM16); the vendor's 'lost to competitor' inverted with bounds (DC01); qualification on authority taken at its word (IS04, Q20 — one of the least-joined questions); praise and blame at equal length (new method LM15); and said vs remembered person by person (NS03). The LM13 lead on 'please specify' answers was dropped: only 14 Q15 'other' answers are codable — too few; they appear as colour in L20261212-04.",
    "- **Changes made after seeing results (stated, exploratory).** L20261212-02: the visual's title was rewritten from the data after the result contradicted the title drafted in advance. L20261212-06: the bootstrap interval was centred on the rarefied estimate after it was seen to sit below it (resampling with replacement lowers diversity); the bias is reported. L20261212-08: the null was stratified by how many abstract codes a person gave, after noticing that wordier people could inflate the match (the result held, with a slightly smaller ratio to the null). L20261212-10: one cell (PT29 ← L20261212-01) was removed as not matching that pattern's claim; the reading became PT35. No result was dropped.",
    "- **Standards carried from Scott's review of 2026-12-03:** differences between two items of one question count only beyond the worst-case standard error; no comparison of valued with received across different questions; written answers beside structured ones are colour; pattern status by the rule fixed in advance, unchanged.",
    "- **Data.** Group-level shares from `04_analytics_library/outputs/T01/gate_profile.csv`; groups from `01_instrument_reconstruction/cohorts.csv` and `cohort_dimensions.csv`; wording from `question_map.csv`; scales from `response_scales.csv`; fields from `06_visualization/inventory/data_register.csv`; written answers from `05_open_ended/corpus.csv` and codes from `05_open_ended/codes.csv`; registers and the engine's lists from `06_visualization/inventory/`; earlier lab outputs from `inputs/`. Counts are reconstructed as round(share × n). No respondent is given a role level or stakeholder type. The study date is not used.",
    "- **Integrity.** `sha256sum -c 00_source/MANIFEST.sha256` passes; every script re-runs byte-identical (`scripts/run_all.py`); the diff touches only `exploration/lab/`.",
]

NEXT = [
    "PT35 (what is common stops setting apart) on a second pair: CM04 on another Q8 item × its Q13 counterpart (e.g. Q8_5 'understands my issues' × Q13_3, or Q8_4 × Q13 'relates to my role'), to see whether scarcity drives value beyond this one pair.",
    "PT36 (business decision-makers hold the meeting to their business): a second question at Vision or Case — Q12 material items and Q19 plan help by function (BY02 or LM16).",
    "PT13 and L20261212-03 (vice presidents lower along the path): LM16 on Q12, Q17 and Q18 by level, to see whether it reaches Case.",
    "PT37 (lost to competitor): does the value reason (Q15_2) travel with groups whose material is found wanting (Q18 rungs 4–5)? CM04 across groups is valid (ecological).",
    "PT02: three contrasts today. Scott may restate it (e.g. 'groups differ little at any gate; where they differ, geography leads') — see rule-change proposals.",
]

RULE_PROPOSALS = [
    "**Subsample null — narrowed (for Scott).** Yesterday's proposal (use a subsample null for group spread) was tested today (L20261212-09): when the groups of one dimension partition the sample, the subsample and independent nulls agree (L20261212-09 summary, `null_medians`). The proposal should apply only where each group is compared with all 319 (a reference that contains it), as in L20261211-07 and L20261209-07. Nothing changes until Scott agrees.",
    "**PT02 wording (for Scott, carried).** PT02 ('groups differ mainly at Access, and mainly by geography') met three more limits today (L20261212-02, -03, -07). Scott may keep it (`accept PT02`), restate it, or reject it with a reason.",
    "**PT23 and PT15 (carried).** Still awaiting `accept` or `reject — <reason>`.",
    "**Engine gaps (carried).** QL04 has no Q14 entry; IS05 and CM01 have no written-code entries (P20261212-01, -03). Proposal: add these through a fix/ branch to `scripts/p6_build_inventory.py`.",
    "**New method candidates (for Scott).** LM15 (Hill-number diversity with rarefaction) and LM16 (ordinal dominance with Brunner–Munzel) are added to `exploration/lab/method_candidates.csv` with testable prerequisites; they stay candidates until accepted. LM04 was used again unchanged.",
    "**Pattern status (carried from 2026-12-06).** An emerging pattern should need at least one supporting or robustness cell on a corrected test, a null band or a worst-case bound. PT12 and PT15 are still emerging on direction alone.",
]


# ---------------------------------------------------------------- report.md
def report():
    runs = A[A.status == "run"]
    L = [f"# Analysis lab — {DATE}", "",
         "Daily analysis lab, tenth run. Exploration only: nothing here is canon, and nothing here is a finding until Scott accepts it.", ""]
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
    L += ["## Patterns", "", "Method LM04 (meta-matrix; `outputs/L20261212-10_meta_matrix.csv` holds every evidence cell, earlier and new). A pattern is EMERGING "
          "only when supporting outputs come from at least two vantage points or lines of demarcation and rest on at least two different source questions; a "
          "cell that reads answers already behind the pattern is robustness and does not count; written answers beside structured ones are colour and never "
          "count. 'Tested' (reported, not used for status): whether any supporting or robustness cell rests on a corrected test or a worst-case bound. "
          "Statements are INFERRED.", "",
          "| Pattern | Status (previous) | Tested | Statement (INFERRED) | Supporting | Robustness today | Contrasts / limits | Why this status |", "|---|---|---|---|---|---|---|---|"]
    M = pd.read_csv(lc.OUT / "L20261212-10_meta_matrix.csv", keep_default_na=False)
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
    s9 = S("L20261212-10")
    H = [f"<title>Decision Maker Study lab — {DATE}</title>",
         '<meta name="claude:search" content="A daily research notebook page for a survey of 319 business decision-makers about their experience with vendors and salespeople. '
         'Each section shows one analysis: a question, a chart, the result, a labelled interpretation and its limits, followed by a tally of patterns that recur across runs. '
         'Reads like a lab report or a set of research plates.">',
         '<meta name="claude:viewport-fit-sides" content="cover">',
         '<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600&family=Space+Grotesk:wght@700&display=swap" rel="stylesheet">',
         f"<style>{CSS}</style>"]
    H += ['<header class="band head"><div class="wrap">', f"<h1>Analysis lab — <span style=\"white-space:nowrap\">{DATE}</span></h1>",
          "<p>Ten analyses of what 319 decision-makers report, each from a different vantage point. Today asks whether what is common stops setting a "
          "vendor apart, turns the IT line from the door to the meeting, walks up the org chart along the gates with a new ordinal method, reads the vendor's "
          "'lost to competitor' against the decision-maker's reasons, takes qualification on authority at its word, and weighs praise against blame at equal "
          "length. Three holistic views: one map of every segment across all gates, what a person says matters set against what they remember, and how much of "
          "the decision-makers' variety a segment map could hold. Exploration only: nothing here is a finding until Scott accepts it. Every number is read from a "
          "committed data file by a committed script; readings marked INFERRED are interpretation.</p>",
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
          f"<p class='inf'>Source: <code>exploration/lab/runs/{DATE}/report.md</code> on branch <code>explore/lab-{DATE}</code>.</p>", "</div></main>"]
    (RUN / "index.html").write_text("\n".join(H) + "\n", encoding="utf-8")


if __name__ == "__main__":
    report()
    page()
