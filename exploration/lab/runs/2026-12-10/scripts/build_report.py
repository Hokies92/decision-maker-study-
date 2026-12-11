#!/usr/bin/env python3
"""build_report.py — writes exploration/lab/runs/2026-12-10/report.md and index.html from committed files only: the catalogue
(analyses.csv), each output's summary and data files, exploration/lab/patterns.csv and method_candidates.csv. Every number in
the report and on the page is read from those files; readings are authored and tagged INFERRED. Structure carried from the
2026-12-09 run (commit a7a86ef).
Usage: python3 -I exploration/lab/runs/2026-12-10/scripts/build_report.py  (after write_analyses.py and L01–L10)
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
    s = S("L20261210-01")
    res = (f"All 319, share 'Important, and a differentiator': {pcs(s['all_topbox'][0])}. Q13_1 'a conversation, not a PowerPoint presentation' is last of nine as a "
           f"differentiator (rank {s['focus_all_rank_topbox'][0]}; {s['focus_all_rank_topbox'][1].split('; ', 1)[1]}) and rank {s['focus_all_rank_top2'][0]} of nine as important at all "
           f"({pc(s['focus_all_rank_top2'][1].split(' ')[-1])}). By group (of {s['groups_usable'][0]}): {s['focus_rank_topbox_by_group'][0]}; never among the top three; at least one item "
           f"above it beyond the worst-case SE in {s['groups_focus_separated_below_any'][0]}. Most often a differentiator: {s['leader_topbox_by_group'][0]} groups. "
           f"Q13_1 range {s['focus_topbox_range'][0].replace(' to ', '–')} ({s['focus_topbox_range'][1]}).")
    inf = ("Dropping the deck does not set a vendor apart. Nine in ten decision-makers call a conversational meeting important, but it is the quality least often "
           "named as a differentiator, in almost every segment. What sets a vendor apart is substance: a meeting that is well structured and to the point, and that "
           "addresses the decision-maker's business problem. Read beside PT23 (the demo and the compelling conversation rank last), the form of the meeting — performed "
           "or refused — is not what decision-makers use to tell vendors apart.")
    return res, inf


def r02():
    s = S("L20261210-02")
    res = (f"Q7_4 'referral from a trusted colleague', by level (manager → C-level): {s['q7_4_by_level'][0].replace('Manager ', 'manager ').replace('; Director', '; director').replace('; Vice president', '; vice president')}; "
           f"trend {s['q7_4_level_trend'][0]} ({s['q7_4_level_trend'][1]}). C-level vs manager {s['q7_4_c_level_vs_manager'][0]} ({s['q7_4_c_level_vs_manager'][1]}). "
           f"{s['tests'][0]} tests ({s['tests'][1]}): {s['level_trends_significant_bh'][0]} level trend and {s['departures_significant_bh'][0]} departure survive BH (smallest p_BH "
           f"{s['smallest_p_bh'][0]}). Level trends z: {s['level_trends_all'][0]}. Q7_4 along other lines: {s['q7_4_other_lines'][0]}.")
    inf = ("From the accepting side the referral climbs with seniority: the higher the decision-maker, the more often a trusted colleague's referral is a reason to take "
           "the meeting — a straight rise, not a step at the top. But the rise does not survive correction, so it is direction only. It neither confirms nor "
           "explains PT24's C-level exception, which rests on who the referral comes from (Q4), a question Q7 does not ask.")
    return res, inf


def r03():
    s = S("L20261210-03")
    res = (f"{s['items'][0]} fields × 5 sells-to groups: {s['sellsto_beyond_null_p95'][0]} of {s['sellsto_cells'][0]} cells beyond the null 95th percentile "
           f"({s['sellsto_beyond_null_p95'][1]}); {s['sellsto_significant_bh'][0]} survive BH. By group: {s['sellsto_by_group'][0]}. 'Exclusively businesses' items: "
           f"{s['exclusively_businesses_items'][0]}. The sells-to line ranks {s['sellsto_line_rank'][0]} lines ({s['sellsto_line_rank'][1]}); all lines: "
           f"{s['lines_by_share_beyond_p95'][0]}. Every line, by gate: {s['beyond_p95_by_gate_all_lines'][0]}; geography alone: {s['beyond_p95_by_gate_geography'][0]}.")
    inf = ("Decision-makers whose companies are themselves vendors to businesses describe vendors almost exactly as everyone else does: being on the selling side "
           "elsewhere does not change the view from the receiving end. Only the group that sells exclusively to businesses leans away, on a few channel and material "
           "items, and none survives correction. Across all lines the old shape holds: groups part mainly at Access, and mainly by where the company is headquartered.")
    return res, inf


def r04():
    s = S("L20261210-04")
    res = (f"Q1, all 319: {pcs(s['all_q1'][0])} (classes, INFERRED: {s['all_q1_classes'][0]}). Q1_3 or Q1_2 leads in {s['groups_q1_3_or_q1_2_lead'][0]} of {s['groups_usable'][0]} groups "
           f"({s['leader_by_group'][0]}); of the qualities ranked first or second by group, {s['top_two_class_by_group'][0]}. Beside it, Q8 'Frequently' (all 319): "
           f"{pcs(s['received_all'][0])}; Q8_1 is the most frequent of the three in {s['received_ref_first_groups'][0]} of {s['groups_usable'][0]} groups and above both customer items "
           f"beyond the worst-case SE in {s['received_ref_above_both_separated'][0]}.")
    inf = ("The quality decision-makers most often say makes a vendor strategic — understanding their business, culture and how to help them execute — is one a "
           "salesperson could show in the very first meeting. It is also the preparation decision-makers least often see: salespeople arrive knowing their own "
           "products far more often than knowing the customer's business. Under the signalling lens, the vendor holds the one costly signal that matters and "
           "rarely sends it; the second quality, an end result realised, can only be promised in the sale and proved later.")
    return res, inf


def r05():
    s = S("L20261210-05")
    res = (f"Bases (respondents with a codable answer): {s['base_respondents'][0]}. Any effective teaching incident: {s['effective_by_frame'][0]}; any ineffective: "
           f"{s['ineffective_by_frame'][0]}. Best vs worst, effective {s['effective_best_vs_worst'][0]} ({s['effective_best_vs_worst'][1]}); worst vs best, ineffective "
           f"{s['ineffective_worst_vs_best'][0]} ({s['ineffective_worst_vs_best'][1]}). Best: {s['codes_best'][0]}. Worst: {s['codes_worst'][0]}. 'Being condescended to' "
           f"appears among the worst in {s['l28_items'][0]}.")
    inf = ("Teaching is remembered in two guises. Among the best vendors it is insight and new ideas; among the worst it never appears as help — it appears as "
           "arrogance, not listening and not respecting what the decision-maker knows. The same move a vendor calls 'teaching the customer' is, on the receiving "
           "end, either the best thing in the relationship or the worst, depending on whether it starts from the customer's problem or from the vendor's view of it.")
    return res, inf


def r06():
    s = S("L20261210-06")
    res = (f"Bases: {s['bases'][0]}. Team, best (Q22): {s['profile_Q22_team_best'][0]}. Team, worst (Q23): {s['profile_Q23_team_worst'][0]}. Person, best (Q24): "
           f"{s['profile_Q24_person_best'][0]}. Person, worst (Q25): {s['profile_Q25_person_worst'][0]}. Separated beyond the worst-case SE: {s['separated_contrasts'][0]} of "
           f"{s['contrasts'][0]} ({s['separated_contrasts'][1]}).")
    inf = ("Empathy is the dimension decision-makers write in most, for the best and the worst, for the team and the person alike — it is the language of the "
           "relationship, not what divides good from bad. What does divide: assurance (competence, knowledge) marks the best sales teams, and reliability failures "
           "are pinned on teams more than on the one person. A vendor that coaches empathy coaches what every account already talks about.")
    return res, inf


def r07():
    s = S("L20261210-07")
    res = (f"{s['cells'][0]} field × segment tables ({s['cells'][1]}). Median τ {pc(s['tau_median_all'][0], 1)} ({s['tau_median_all'][1]}); maximum "
           f"{pc(s['tau_max'][0], 1)} ({s['tau_max'][1]}). τ >= 5%: {s['cells_tau_ge_0.05'][0]} cells; >= 2%: {s['cells_tau_ge_0.02'][0]}. Beyond the null 95th percentile: "
           f"{s['beyond_null_p95'][0]} ({s['beyond_null_p95'][1]}); after BH: {s['beyond_null_bh'][0]} ({s['beyond_null_bh'][1]}). By gate: {s['by_gate'][0]}. "
           f"Median τ by line: {s['by_dimension_median'][0]}.")
    inf = ("Knowing a decision-maker's segment tells a vendor almost nothing about how they will answer: typically about one percent of the guessing error goes away, "
           "never more than eight. The segments are not empty — more cells beat the null than chance would give, and the ones that survive correction sit mostly at "
           "Access and mostly along geography — but a persona built on level, function, size or industry predicts the decision-maker's experience about as well as "
           "no persona at all.")
    return res, inf


def r08():
    s = S("L20261210-08")
    res = (f"Q1 (strategic provider): best k {s['Q1_best_k'][0]} ({s['Q1_best_k'][1]}); clusters {s['Q1_cluster_sizes'][0]}; the outlier: {s['Q1_small_cluster_profile'][0]}. "
           f"Q11 (valuable meeting): best k {s['Q11_best_k'][0]} ({s['Q11_best_k'][1]}); clusters {s['Q11_cluster_sizes'][0]}; outliers: {s['Q11_small_cluster_profile'][0]}. "
           f"Agreement of the two partitions: {s['ari'][0]}.")
    inf = ("There are no types of decision-maker by what they value: on both questions the 39 groups form one body, and the apparent split is no larger than "
           "sampling noise would make. The only groups that sit apart are single cases — German-headquartered decision-makers on what makes a vendor strategic "
           "(alignment of sales goals over responsiveness), vice presidents on what makes a meeting valuable (understanding their business over painting a vision) — "
           "and the two questions do not split the same groups.")
    return res, inf


def r09():
    s = S("L20261210-09")
    res = (f"{s['pairs'][0]} within-question item pairs ({s['pairs'][1]}); {s['pairs_ordered_all'][0]} put in a clear order by all 319. Of {s['looks'][0]} looks, "
           f"{s['robust_reversals'][0]} reverse an order beyond the worst-case SE, on {s['ordered_pairs_with_robust_reversal'][0]} pairs, all in one group: "
           f"{s['reversals_list'][0]}. The sign flips within the bound in {s['flips_within_bound'][0]} looks ({s['ordered_pairs_with_any_flip'][0]} pairs). By question: "
           f"{s['by_question'][0]}.")
    inf = ("The average does not hide a segment that sees things the other way round. Where all 319 decision-makers put two items in a clear order, every segment "
           "keeps that order — the one exception is German-headquartered decision-makers on what makes a vendor strategic, who rank responsiveness far lower. For "
           "a vendor, 'our customers differ by segment' is mostly a story the data do not tell; what differs is how far apart items are, not which comes first.")
    return res, inf


def r10():
    s = S("L20261210-10")
    res = (f"{s['patterns'][0]} patterns: {s['emerging'][0]} emerging ({s['emerging'][1]}), {s['candidate'][0]} candidate, {s['withdrawn'][0]} withdrawn. Status changes: "
           f"{s['status_changes'][1]}. Emerging on direction only: {s['emerging_direction_only'][1]}. Cells today: {s['cells_today'][0]} ({s['cells_today'][1]}); total "
           f"{s['cells_total'][0]} across {s['outputs'][0]} outputs. Patterns touched today: {s['patterns_touched_today'][1]}.")
    inf = ("No pattern changed status today. The strongest reading, PT02 (the experience is largely shared; groups part mainly at Access and by geography), gained "
           "four more vantages — prediction, divergence, clustering and order reversal — and every one of them agrees. PT23 met its sharpest limit: refusing the "
           "performance ranks last too, so the reading may be about form rather than performance (new candidate PT26). Four candidates are new and each needs a "
           "second vantage before it can emerge.")
    return res, inf


RESULTS = {f"L20261210-{i:02d}": f for i, f in enumerate([r01, r02, r03, r04, r05, r06, r07, r08, r09, r10], start=1)}


def svgs(row):
    return [p.strip() for p in row.outputs.split(";") if p.strip().endswith(".svg")]


READING = [
    "- **Authority.** Scott's order of 2026-12-03 (stored lab prompt). `GOVERNANCE.md` on `main` is 1.3.0; the lane rules proposed in PR #62 and PR #66 (§14) are followed where they apply: validity engine, content as data, verdicts only from @Hokies92, nothing made canon. The lab's shape (10 analyses, `exploration/lab/`, branch `explore/lab-<date>`) follows Scott's order.",
    "- **Base.** Cut from `main` (`184f203`). The 2026-12-03 to -09 runs (PR #67–#73) are not merged, so the shared files are carried forward from the 2026-12-09 branch (`a7a86ef`): `exploration/lab/patterns.csv`, `method_candidates.csv`, `verdicts.csv` and `accepted/index.csv` on this branch contain everything from the earlier runs, updated. If the PRs are merged in order, this branch's versions supersede the earlier ones. Files read from earlier branches are snapshotted unchanged in `inputs/` with their source commit and SHA-256 (`inputs/inputs_manifest.csv`).",
    "- **Verdicts.** PR #67–#73 have no comments, reviews or review comments from @Hokies92 (GitHub REST, checked this run). `verdicts.csv` and `accepted/index.csv` stay empty; no output is accepted yet, so no accepted output is an input today.",
    "- **Where to look (chosen today).** The leads the 2026-12-09 run named: PT23 from the Vision gate (Q13_1), PT24 from the accepting side (Q7_4), the valued side of Q11 beside Q8 (here through Q1 under a signalling lens, the route the rules allow), and Q13's divided teaching items against the written accounts. Two new vantages: the decision-maker who is also a vendor (who their company sells to), and the vendor's persona itself — how much a segment predicts (new method LM12) and whether any segment reverses what the whole sample holds.",
    "- **Changes made after seeing results (stated, exploratory).** L20261210-01 was chosen to test PT23 and came back against its framing; the result is reported as a contrast and a new candidate (PT26), not as support. L20261210-03 and L20261210-09 gained two summary lines after the first run (by gate; a per-question count restricted to ordered pairs, which corrected an early count that had included unordered pairs). PT02 cells that read items already behind it are robustness, not support, under the strict same-answers rule.",
    "- **Standards carried from Scott's review of 2026-12-03:** differences between two items of one question count only beyond the worst-case standard error; no comparison of valued with received across different questions; written answers beside structured ones are colour; pattern status by the rule fixed in advance, unchanged.",
    "- **Data.** Group-level shares from `04_analytics_library/outputs/T01/gate_profile.csv`; groups from `01_instrument_reconstruction/cohorts.csv` and `cohort_dimensions.csv`; wording from `question_map.csv`; written answers from `05_open_ended/corpus.csv` and codes from `05_open_ended/codes.csv`; registers and the engine's lists from `06_visualization/inventory/`; earlier lab outputs from `inputs/`. Counts are reconstructed as round(share × n). No respondent is given a role level or stakeholder type. The study date is not used.",
    "- **Integrity.** `sha256sum -c 00_source/MANIFEST.sha256` passes; every script re-runs byte-identical (`scripts/run_all.py`); the diff touches only `exploration/lab/`.",
]

NEXT = [
    "PT26 (the form of the meeting does not differentiate either way) needs a second question: Q14's agenda options run from 'only want to tell me about their products' to 'genuinely interested in partnering' — whether the vendor-centred agenda is a form or a substance complaint could be read in the written accounts (Q23, Q25) by concept.",
    "PT29 (what can be shown in the sale is wanted and least received) needs a second vantage: Q13_3 'addresses not only their product, but my business problems' (Vision, differentiator) beside Q8_3 (Agree, received) under the same lens — side by side, never subtracted.",
    "PT27 (teaching cuts both ways) rests on written answers only; the survey's divided teaching items (Q13_4, Q13_5, Q13_8) could be read by level with LM11 consensus to see whether any segment is of one mind on being taught.",
    "LM12 could be turned on the written codes: does knowing which question a decision-maker answered (best vs worst; team vs person) reduce the error in guessing their SERVQUAL dimension? — within written answers only (R08).",
]

RULE_PROPOSALS = [
    "**PT23 limit (for Scott).** L20261210-01 shows the anti-performance item (Q13_1) also ranks last as a differentiator. PT23 stays emerging by the rule; Scott may prefer the broader reading in PT26 (`accept PT26`) or keep PT23 as stated (`accept PT23`).",
    "**PT23 and PT15 (carried).** Still awaiting `accept` or `reject — <reason>`.",
    "**Engine gaps (carried).** IS05 (paired, written), CM01 on written codes and CM04 between Q4 and Q7 have no combinations, so P20261210-01 and P20261210-03 cannot run. Proposal: add these formats through a fix/ branch to `scripts/p6_build_inventory.py`.",
    "**New method candidate (for Scott).** LM12 (Goodman–Kruskal tau with an independence null) is added to `exploration/lab/method_candidates.csv` with testable prerequisites; it stays a candidate until accepted. LM06 was used again unchanged.",
    "**Pattern status (carried from 2026-12-06).** An emerging pattern should need at least one supporting or robustness cell on a corrected test, a null band or a worst-case bound. Today PT12 and PT15 are still emerging on direction alone.",
]

# ---------------------------------------------------------------- report.md
def report():
    runs = A[A.status == "run"]
    L = [f"# Analysis lab — {DATE}", "",
         "Daily analysis lab, eighth run. Exploration only: nothing here is canon, and nothing here is a finding until Scott accepts it.", ""]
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
    L += ["## Patterns", "", "Method LM04 (meta-matrix; `outputs/L20261210-10_meta_matrix.csv` holds every evidence cell, earlier and new). A pattern is EMERGING "
          "only when supporting outputs come from at least two vantage points or lines of demarcation and rest on at least two different source questions; a "
          "cell that reads answers already behind the pattern is robustness and does not count; written answers beside structured ones are colour and never "
          "count. 'Tested' (reported, not used for status): whether any supporting or robustness cell rests on a corrected test or a worst-case bound. "
          "Statements are INFERRED.", "",
          "| Pattern | Status (previous) | Tested | Statement (INFERRED) | Supporting | Robustness today | Contrasts / limits | Why this status |", "|---|---|---|---|---|---|---|---|"]
    M = pd.read_csv(lc.OUT / "L20261210-10_meta_matrix.csv", keep_default_na=False)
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
          "(`accept PT26`, `reject PT27 — <reason>`).", ""]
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
    s9 = S("L20261210-10")
    H = [f"<title>Decision Maker Study lab — {DATE}</title>",
         '<meta name="claude:search" content="A daily research notebook page for a survey of 319 business decision-makers about their experience with vendors and salespeople. '
         'Each section shows one analysis: a question, a chart, the result, a labelled interpretation and its limits, followed by a tally of patterns that recur across runs. '
         'Reads like a lab report or a set of research plates.">',
         '<meta name="claude:viewport-fit-sides" content="cover">',
         '<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600&family=Space+Grotesk:wght@700&display=swap" rel="stylesheet">',
         f"<style>{CSS}</style>"]
    H += ['<header class="band head"><div class="wrap">', f"<h1>Analysis lab — <span style=\"white-space:nowrap\">{DATE}</span></h1>",
          "<p>Ten analyses of what 319 decision-makers report, each from a different vantage point. Today tests two readings from new sides — whether refusing the "
          "deck sets a vendor apart, and whether a referral matters more toward the top — and turns the vendor's own tools on the data: how much a persona predicts "
          "an answer, whether any segment reverses what the whole sample holds, whether decision-makers fall into types by what they value, and whether "
          "decision-makers who are themselves vendors see vendors differently. Two readings of the written accounts: teaching as insight and as condescension, and "
          "the service dimensions of the team and the person. Exploration only: nothing here is a finding until Scott accepts it. Every number is read from a "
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
          f"<pre>accept {e(runs.iloc[0].output_id)}\nreject {e(runs.iloc[1].output_id)} — &lt;reason&gt;\naccept PT26</pre>",
          f"<p class='inf'>Source: <code>exploration/lab/runs/{DATE}/report.md</code> on branch <code>explore/lab-{DATE}</code>.</p>", "</div></main>"]
    (RUN / "index.html").write_text("\n".join(H) + "\n", encoding="utf-8")


if __name__ == "__main__":
    report()
    page()
