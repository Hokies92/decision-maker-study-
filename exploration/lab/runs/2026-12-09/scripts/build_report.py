#!/usr/bin/env python3
"""build_report.py — writes exploration/lab/runs/2026-12-09/report.md and index.html from committed files only: the catalogue
(analyses.csv), each output's summary and data files, exploration/lab/patterns.csv and method_candidates.csv. Every number in
the report and on the page is read from those files; readings are authored and tagged INFERRED. Structure carried from the
2026-12-08 run (commit e46b10c).
Usage: python3 -I exploration/lab/runs/2026-12-09/scripts/build_report.py  (after write_analyses.py and L01–L10)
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
    s = S("L20261209-01")
    res = (f"All 319: {pcs(s['all_shares'][0])}. The compelling presentation or demo (Q11_6) is last of six for all 319 and in {s['groups_rank_demo'][0].split(': ')[1]} of "
           f"{s['groups_usable'][0]} groups; at least two of the three problem items are above it beyond the worst-case SE in {s['groups_two_plus_above_demo'][0]} groups, all three "
           f"in {s['groups_all_three_above_demo'][0]}; the demo is above a problem item in {s['groups_demo_above_a_problem_item'][0]}. Most chosen item by group: {s['leaders'][0]}. "
           f"Demo range {s['demo_range'][0].replace(' to ', '–')} ({s['demo_range'][1]}). PT11 check: {s['pt11_check'][0]} ({s['pt11_check'][1]}).")
    inf = ("The meeting a vendor rehearses — the compelling demo — is the thing decision-makers least often say makes a meeting valuable, and that holds wherever one "
           "stands: every level, function, size, region, industry and contact frequency puts it last. What leads is the salesperson showing they understand the "
           "decision-maker's business issues and can say how to solve them. Read from the vendor's side, a good demo is a good meeting; read from the other side, it is "
           "the least of it.")
    return res, inf


def r02():
    s = S("L20261209-02")
    res = (f"'Frequently' initiate a meeting, all 319: {s['all_up_down_topbox'][0]} ({s['all_up_down_topbox'][1].split(', a above')[0]}); {s['all_in_out_topbox'][0]} "
           f"({s['all_in_out_topbox'][1].split(', a above')[0]}). Groups: superior above subordinate in {s['groups_up_down_topbox'][0].split(';')[0].replace('a above b ', '')}, "
           f"never the reverse; inside above outside in {s['groups_in_out_topbox'][0].split(';')[0].replace('a above b ', '')}, never the reverse (of {s['groups_usable'][0]}). "
           f"By level (superior vs subordinate): {s['levels_up_down_topbox'][0].replace(' (a above b)', ' (separated)')}.")
    inf = ("A vendor's 'warm intro' is one word; the decision-maker hears where it came from. A referral that comes down the org chart opens a meeting far more often "
           "than one that comes up, and one from inside the company more than one from outside. The exception is the top: C-level decision-makers act on a "
           "subordinate's referral about as often as on a superior's — the people below them are their filter, not their audience.")
    return res, inf


def r03():
    s = S("L20261209-03")
    res = (f"{s['significant_bh'][0]} of {s['tests'][0]} between-group differences survive Benjamini–Hochberg (smallest p_BH {s['smallest_p_bh'][0]}; every expected count >= 5 in "
           f"{s['expected_ok'][0]}). 'Frequently' after a subordinate's referral: {s['subordinate_by_level'][0]}; C-level vs manager {s['subordinate_clevel_vs_manager'][0]} "
           f"({s['subordinate_clevel_vs_manager'][1]}). After a superior's: {s['superior_by_level'][0]}. IT minus business: {s['function_tests'][0]}.")
    inf = ("Turned between groups, the same answers hold no difference that survives correction. What is solid is the order inside every group (L20261209-02); the "
           "C-level exception is visible in the shares and its 95% interval excludes zero before correction, but it is not established. An exploratory follow-up, "
           "chosen after seeing L20261209-02, and reported as such.")
    return res, inf


def r04():
    s = S("L20261209-04")
    res = (f"Word tokens {s['tokens'][0]} ({s['tokens'][1]}). Key words (G2 >= 15.13): team {s['key_team'][0]} ({s['key_team'][1]}), person {s['key_person'][0]}. "
           f"Marked words (key or indicative): team only — {s['team_only'][1]}; person only — {s['person_only'][1]}; at both levels — {s['holds_best'][1]} (best); "
           f"flips {s['flips'][0]}.")
    inf = ("At the level of the sales team, decision-makers separate best from worst by competence and by cost and friction (knowledge, expertise vs expensive, "
           "slow, hard, pushy). At the level of the person, by whether they understand the decision-maker's issues or put the sale first. Responsiveness marks the "
           "best at both levels. A vendor that runs its team and its account managers on one scorecard measures neither as the decision-maker does. Exploratory: "
           "each corpus is small and only one word reaches the key tier.")
    return res, inf


def r05():
    s = S("L20261209-05")
    tp = s["dims_tau_positive_significantly_more"][1].split("; ")
    cf = [x for x in tp if x.startswith("Frequency")][0]
    res = (f"All 319: 'Yes, significantly more' {pc(s['all_significantly_more'][0])}; 'Yes' at all {pc(s['all_more_at_all'][0])}. 'Significantly more' — spread beyond "
           f"sampling in {s['dims_tau_positive_significantly_more'][0]} of {s['dimensions'][0]} dimensions, largest along {cf}; none along "
           f"{s['dims_tau_zero_significantly_more'][1]}. Contact frequency: {s['contact_frequency_significantly_more'][0]}. Pooled range {s['pooled_range_significantly_more'][0].replace(' to ', '–')}.")
    inf = ("Most decision-makers say their firms spend more with strategic providers, but only about a quarter say 'significantly more' — the vendor's promise "
           "holds in direction, not in size. Seniority does not change it at all. The one line where the reward differs is how often the decision-maker meets "
           "salespeople: the weekly-contact group says 'significantly more' about twice as often. Groups, not people; which way it runs is not known.")
    return res, inf


def r06():
    s = S("L20261209-06")
    res = (f"{s['items'][0]} ordinal items; consensus {s['consensus_range'][0].replace(' to ', '–')}. Median by gate: {s['by_gate_median'][0]}. Lowest: {s['lowest_items'][0]}. "
           f"Highest: {s['highest_items'][0]}. Splitting by the usual lines makes groups more of one mind than sampling alone in {s['gain_beyond_null'][0]} of "
           f"{s['item_dimension_pairs'][0]} item × line pairs (≈{s['expected_by_chance'][0]} by chance); median gain {s['median_gain'][0]}. Pairs: {s['gain_beyond_null_pairs'][1]}.")
    inf = ("Decision-makers agree most about what meetings are like (preparation, follow-on, value — mostly 'occasionally') and least about whether being taught "
           "or given new insight matters: the Q13 teaching items are the most divided answers in the instrument. And splitting them by level, function, size, "
           "revenue, region, industry, contact or B2B/B2C does not make any group more of one mind than a random group of the same size — fewer such pairs than chance "
           "would give. The disagreement sits inside every segment, not between segments; a persona drawn on those lines speaks to the average of a divided group.")
    return res, inf


def r07():
    s = S("L20261209-07")
    res = (f"Q17 total inertia {s['Q17_total_inertia'][0]} ({s['Q17_total_inertia'][1].replace('null band (groups redrawn from all 319) ', 'null band ')}; ratio "
           f"{s['Q17_inertia_ratio_to_null_median'][0]}); axis 1 ({pc(s['Q17_axis1_share'][0])}): {s['Q17_axis1_positive_options'][0]} ↔ {s['Q17_axis1_negative_options'][0]}. "
           f"Q18 total inertia {s['Q18_total_inertia'][0]} ({s['Q18_total_inertia'][1].replace('null band (groups redrawn from all 319) ', 'null band ')}; ratio "
           f"{s['Q18_inertia_ratio_to_null_median'][0]}); axis 1 ({pc(s['Q18_axis1_share'][0])}): {s['Q18_axis1_positive_options'][0]} ↔ {s['Q18_axis1_negative_options'][0]}; "
           f"groups at the first pole: {s['Q18_axis1_positive_groups'][0]}.")
    inf = ("At the Case gate the published groups spread no more than sampling would draw — on the process (Q17) even less. The maps have shape (the extremes of "
           "difficulty against the middle; 'simple task' against the quantify options, with the C-level groups nearest 'simple task'), but the shape is within noise. "
           "Building the case is a shared experience, whoever the decision-maker is.")
    return res, inf


def r08():
    s = S("L20261209-08")
    cores = s["cores"][1].split("; ", 1)[1] if "; " in s["cores"][1] else s["cores"][1]
    res = (f"{s['threads'][0]} threads ({s['threads'][1]}). Greedy communities equal Phase 4 T06: {s['greedy_equals_t06'][0]}. Modularity of the instrument's communities "
           f"{s['modularity_greedy'][0]} ({s['modularity_greedy'][1]}) vs {s['modularity_gates'][0]} for the gate sequence; NMI with the gates {s['nmi_cores_vs_gates'][0]} "
           f"(stable cores). Stable cores: {cores.replace('T-', '')}. Lab attention: {s['lab_focus_by_core'][0]}; least examined {s['least_examined_core'][0]} "
           f"({s['least_examined_core'][1].replace('T-', '')}).")
    inf = ("The instrument ties its questions together in two large clusters that both cut across the gates: how a vendor gets in and what the meeting is worth "
           "(contact, referrals, preparation, meeting value, choosing the vision vendor — Access to Vision), and what the vendor brings and how the case is made (what "
           "makes a vendor strategic, material, the agenda, stalls, the case, the plan, and the written accounts — Baseline to Case). Walking the gates one at a "
           "time splits both. The lab has looked at the second cluster more than twice as often per question; today's first three analyses sit in the first.")
    return res, inf


def r09():
    s = S("L20261209-09")
    j = o("L20261209-09", "joint_display").set_index("item")
    res = (f"Survey (all 319): {s['survey_classes'][0]}; very important {', '.join(f'{k} {pc(v)}' for k, v in j.survey_very_important.items())}. Written: "
           f"{s['written_classes'][0]} (best / worst: {', '.join(f'{k} {pc(r.written_best_share)} / {pc(r.written_worst_share)}' for k, r in j[j.written_class != 'no linked code'].iterrows())}). "
           f"Convergence: {s['convergence'][0]}. Bases: {s['written_bases'][0]}.")
    inf = ("The survey calls the plan-stage help 'somewhat' important, yet it shows up in the relationships decision-makers remember: product and technical "
           "expertise and the vendor bringing the right people are named in the best accounts more than in the worst, and the big picture on both sides. The survey's "
           "'somewhat' understates what is remembered when it is present. Proving value (measurement, keeping promises) sits on both sides — named when it happened and "
           "when it did not. Concept links are loose and INFERRED.")
    return res, inf


def r10():
    s = S("L20261209-10")
    res = (f"{s['patterns'][0]} patterns: {s['emerging'][0]} emerging ({s['emerging'][1]}), {s['candidate'][0]} candidate, {s['withdrawn'][0]} withdrawn. Status changes: "
           f"{s['status_changes'][1]}. Emerging on direction only: {s['emerging_direction_only'][1]}. Today's cells: {s['cells_today'][0]} ({s['cells_today'][1]}) on "
           f"{s['patterns_touched_today'][0]} patterns; all cells: {s['cells_total'][0]} ({s['cells_total'][1]}).")
    inf = ("One new pattern emerges at once because it was found from two questions: what the salesperson performs — the compelling conversation (Q7, 2026-12-08) "
           "and the compelling demo (Q11, today) — ranks last with decision-makers, in nearly every group. It is assembled across runs and needs Scott's eye. Two new "
           "candidates: referral direction (PT24) and team-vs-person judgement (PT25). PT02 (a shared experience beyond Access) gains two robustness views and one "
           "limit (no group difference at Access on referrals); PT11 meets two contrasts — the teaching items it calls table stakes are the most divided answers in the study.")
    return res, inf


RESULTS = {f"L20261209-{i:02d}": f for i, f in enumerate([r01, r02, r03, r04, r05, r06, r07, r08, r09, r10], start=1)}


def svgs(row):
    return [p.strip() for p in row.outputs.split(";") if p.strip().endswith(".svg")]


READING = [
    "- **Authority.** Scott's order of 2026-12-03 (stored lab prompt). `GOVERNANCE.md` on `main` is 1.3.0; the lane rules proposed in PR #62 and PR #66 (§14) are followed where they apply: validity engine, content as data, verdicts only from @Hokies92, nothing made canon. The lab's shape (10 analyses, `exploration/lab/`, branch `explore/lab-<date>`) follows Scott's order.",
    "- **Base.** Cut from `main` (`184f203`). The 2026-12-03 to -08 runs (PR #67–#72) are not merged, so the shared files are carried forward from the 2026-12-08 branch (`e46b10c`): `exploration/lab/patterns.csv`, `method_candidates.csv`, `verdicts.csv` and `accepted/index.csv` on this branch contain everything from the earlier runs, updated. If the PRs are merged in order, this branch's versions supersede the earlier ones. Files read from earlier branches are snapshotted unchanged in `inputs/` with their source commit and SHA-256 (`inputs/inputs_manifest.csv`).",
    "- **Verdicts.** PR #67–#72 have no comments, reviews or review comments from @Hokies92 (GitHub REST, checked this run). `verdicts.csv` and `accepted/index.csv` stay empty; no output is accepted yet, so no accepted output is an input today.",
    "- **Where to look (chosen today).** Questions the lab had read least as a whole — Q11 (the valuable meeting), Q4 (referrals), Q2 (the strategic reward), the Case gate as a map, Q19 beside the written accounts — and two vantages not used before: agreement among decision-makers and inside segments (new method LM11), and the instrument's own clusters (NS02, the one register method the lab had never run).",
    "- **Changes made after seeing results (stated, exploratory).** L20261209-03 was chosen after L20261209-02 showed the level pattern; all 16 tests are corrected together and the result is called exploratory. L20261209-04 first classed words on the key tier only; one word qualified, so the classes are drawn on key-or-indicative words. PT23 is assembled across runs: one supporting cell re-reads the 2026-12-08 output L20261208-02 (its summary is snapshotted in `inputs/`).",
    "- **Standards carried from Scott's review of 2026-12-03:** differences between two items of one question count only beyond the worst-case standard error; no comparison of valued with received across different questions; written answers beside structured ones are colour; pattern status by the rule fixed in advance, unchanged.",
    "- **Data.** Group-level shares from `04_analytics_library/outputs/T01/gate_profile.csv`; groups from `01_instrument_reconstruction/cohorts.csv`; scales from `response_scales.csv`; written answers from `05_open_ended/corpus.csv` and codes from `05_open_ended/codes.csv`; the thread graph from `04_analytics_library/outputs/T06/`; registers from `06_visualization/inventory/`; earlier lab outputs from `inputs/`. Counts are reconstructed as round(share × n). No respondent is given a role level or stakeholder type. The study date is not used.",
    "- **Integrity.** `sha256sum -c 00_source/MANIFEST.sha256` passes; every script re-runs byte-identical (`scripts/run_all.py`); the diff touches only `exploration/lab/`.",
]

NEXT = [
    "The design cluster the lab has read least (Q3, Q4, Q8–Q11, Q16; L20261209-08): a joint display of Q11 (what makes a meeting valuable) beside Q8 (how salespeople come prepared) by concept, never subtracted, would set valued and received side by side at Agree.",
    "PT23: a third question where the salesperson's performance sits beside the decision-maker's need — Q13_1 'Is structured as a conversation, not a PowerPoint presentation' (table stakes vs differentiator) — would test it from the Vision gate.",
    "PT24: the C-level exception needs a vantage that does not rest on Q4 alone — Q7_4 (a meeting made through a referral from a trusted colleague) by level (P20261209-01 asks for the engine entry).",
    "LM11: the most divided answers (Q13 teaching items) could be read against the written accounts that name 'being taught' as condescension (lexicon L28) — by concept only.",
]

RULE_PROPOSALS = [
    "**PT23 (for Scott).** Emerging today from two questions, one read on 2026-12-08 and one today. `accept PT23` keeps it; `reject PT23 — <reason>` returns it to candidate at the next run.",
    "**PT15 restated (carried from 2026-12-08).** Still awaiting `accept PT15` or `reject PT15 — <reason>`.",
    "**Engine gaps (carried and new).** IS05 (paired), CM01 on written codes and CM04 between Q4 and Q7 have no combinations, so P20261209-01 and P20261209-02 cannot run. Proposal: add these formats through a fix/ branch to `scripts/p6_build_inventory.py`.",
    "**New method candidate (for Scott).** LM11 (ordinal consensus with a segmentation null) is added to `exploration/lab/method_candidates.csv` with testable prerequisites; it stays a candidate until accepted.",
    "**Pattern status (carried from 2026-12-06).** An emerging pattern should need at least one supporting or robustness cell on a corrected test or a worst-case bound. Today PT12 and PT15 are emerging on direction alone.",
]

# ---------------------------------------------------------------- report.md
def report():
    runs = A[A.status == "run"]
    L = [f"# Analysis lab — {DATE}", "",
         "Daily analysis lab, seventh run. Exploration only: nothing here is canon, and nothing here is a finding until Scott accepts it.", ""]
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
    L += ["## Patterns", "", "Method LM04 (meta-matrix; `outputs/L20261209-10_meta_matrix.csv` holds every evidence cell, earlier and new). A pattern is EMERGING "
          "only when supporting outputs come from at least two vantage points or lines of demarcation and rest on at least two different source questions; a "
          "cell that reads answers already behind the pattern is robustness and does not count; written answers beside structured ones are colour and never "
          "count. 'Tested' (reported, not used for status): whether any supporting or robustness cell rests on a corrected test or a worst-case bound. "
          "Statements are INFERRED.", "",
          "| Pattern | Status (previous) | Tested | Statement (INFERRED) | Supporting | Robustness today | Contrasts / limits | Why this status |", "|---|---|---|---|---|---|---|---|"]
    M = pd.read_csv(lc.OUT / "L20261209-10_meta_matrix.csv", keep_default_na=False)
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
          "(`accept PT23`, `reject PT24 — <reason>`).", ""]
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
    s9 = S("L20261209-10")
    H = [f"<title>Decision Maker Study lab — {DATE}</title>",
         '<meta name="claude:search" content="A daily research notebook page for a survey of 319 business decision-makers about their experience with vendors and salespeople. '
         'Each section shows one analysis: a question, a chart, the result, a labelled interpretation and its limits, followed by a tally of patterns that recur across runs. '
         'Reads like a lab report or a set of research plates.">',
         '<meta name="claude:viewport-fit-sides" content="cover">',
         '<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600&family=Space+Grotesk:wght@700&display=swap" rel="stylesheet">',
         f"<style>{CSS}</style>"]
    H += ['<header class="band head"><div class="wrap">', f"<h1>Analysis lab — <span style=\"white-space:nowrap\">{DATE}</span></h1>",
          "<p>Ten analyses of what 319 decision-makers report, each from a different vantage point. Today reads the questions the lab had looked at least as a whole — "
          "what makes a meeting valuable, which referral opens a calendar, whether being strategic earns more spending, the business case as a map, the plan-stage help "
          "beside the written accounts — and two new vantages: how far decision-makers agree with one another (and whether segments agree more), and how the "
          "instrument's own questions cluster. Exploration only: nothing here is a finding until Scott accepts it. Every number is read from a committed data file by a "
          "committed script; readings marked INFERRED are interpretation.</p>",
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
          f"<pre>accept {e(runs.iloc[0].output_id)}\nreject {e(runs.iloc[1].output_id)} — &lt;reason&gt;\naccept PT23</pre>",
          f"<p class='inf'>Source: <code>exploration/lab/runs/{DATE}/report.md</code> on branch <code>explore/lab-{DATE}</code>.</p>", "</div></main>"]
    (RUN / "index.html").write_text("\n".join(H) + "\n", encoding="utf-8")


if __name__ == "__main__":
    report()
    page()
