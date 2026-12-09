#!/usr/bin/env python3
"""build_report.py — writes exploration/lab/runs/2026-12-08/report.md and index.html from committed files only: the catalogue
(analyses.csv), each output's summary and data files, exploration/lab/patterns.csv and method_candidates.csv. Every number in
the report and on the page is read from those files; readings are authored and tagged INFERRED. Structure carried from the
2026-12-07 run (commit e5d5ef3).
Usage: python3 -I exploration/lab/runs/2026-12-08/scripts/build_report.py  (after write_analyses.py and L01–L10)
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
    s = S("L20261208-01")
    t = o("L20261208-01", "q19_importance").set_index("item")
    res = (f"All 319, 'Very important': {pcs(s['very_by_item'][0])} (Q19_6 a way to keep adding value with reporting and measurement, highest; Q19_3 skills, lowest). "
           f"'Very or somewhat important': {pcs(s['top2_by_item'][0])}; every attribute is important to at least {pc(s['min_top2'][0])}. Of those calling an attribute "
           f"important, {pc(s['very_share_of_important_range'][0].split(' to ')[0])}–{pc(s['very_share_of_important_range'][0].split(' to ')[1])} call it very important. "
           f"Pairs beyond the worst-case SE: {s['pairs_robust_very'][0]} of 10 at 'very' ({after(s['pairs_robust_very'][1], 'SE:')}), {s['pairs_robust_top2'][0]} at 'important'; "
           f"all five ranks change between the two cut-points (conceptual model first at 'important', {pc(t.loc['Q19_1', 'very_or_somewhat'])}; third at 'very'). "
           f"Across 39 groups, the attribute most often 'very important' is Q19_6 in {s['groups_lead'][0].split(';')[0].split(' ')[1]}; in "
           f"{s['groups_max_very_below_half'][0]} groups no attribute is very important to half.")
    inf = ("At the gate where a vision becomes a plan, decision-makers do not refuse any of the help listed — four in five or more call each item important — "
           "but none is 'very important' to as many as two in five. A vendor that hears 'important' hears consensus; the priority a decision-maker would act on is "
           "smaller and sits elsewhere: a way to keep proving value (measurement and reporting) leads 'very' in about half the groups, while a conceptual model of how the "
           "pieces fit is the most widely accepted and only third as a priority. The two cut-points tell different stories, which is the point of reading both "
           "(new candidate PT21; mirror for PT12 on the valued side).")
    return res, inf


def r02():
    s = S("L20261208-02")
    res = (f"All 319: {pcs(s['all_shares'][0])}; 'compelling conversation with the salesperson' ranks {s['all_rank_q7_7'][0]} of 7. In {s['groups_both_own_above_conversation'][0]} of "
           f"{s['groups_usable'][0]} groups both own-need reasons (already looking; a business problem) sit above the salesperson's conversation beyond the worst-case SE; "
           f"in {s['groups_either_own_above_conversation'][0]} at least one does (not separated: {s['groups_not_separated'][0]}). The conversation ranks last of seven in "
           f"{s['groups_rank_q7_7'][0].split('rank 7: ')[1]} groups (range {pc(s['q7_7_range'][0].split(' to ')[0])}–{pc(s['q7_7_range'][0].split(' to ')[1])}). "
           f"'Already looking' leads 'a business problem' in {s['q7_1_vs_q7_2'][0].split(',')[0].split('in ')[1]} groups, but the two are separated in none.")
    inf = ("Through every line of demarcation the lab can draw — level, function, size, revenue, headquarters, industry, contact frequency, B2B or B2C — the "
           "appointment belongs to the decision-maker's own need, not to the salesperson who booked it. What a vendor records as 'meeting set by our rep' is, "
           "for the decision-maker, a need that already existed. PT05 now holds in nearly every group, on the same answers (robustness, not new recurrence); "
           "which own-need reason leads stays open.")
    return res, inf


def r03():
    s = S("L20261208-03")
    res = (f"Under the stated model (equal requests per decision-maker), {pc(s['mean_pass_through_all'][0])} of requests get past staff on average. The "
           f"{pc(s['share_screened_over_60'][0])} whose staff screen out more than 60% receive {pc(s['heavily_screened_share_of_reach'][0])} of the requests that get "
           f"through ({' / '.join(pc(x) for x in after(s['heavily_screened_share_of_reach'][1], 'basis').split(' / '))} at the lower / upper band bound); the {pc(s['lightly_screened_share_of_dm'][0])} who screen out 20% or less receive "
           f"{pc(after(s['lightly_screened_share_of_dm'][1], 'reaching:'))}. By level (share of decision-makers → share of requests reaching): {s['level_mix'][0]}; "
           f"mean pass-through {s['level_pass_through'][0]}. Less reached beyond the interval, same direction at every band bound: {s['groups_under_represented'][1]}; "
           f"more reached: {s['groups_over_represented'][1]}. Largest gap {s['max_representation_gap_pp'][0]} points; direction stable at the band bounds in "
           f"{s['direction_stable_all_bases'][0]} of {s['groups_usable'][0]} groups.")
    inf = ("Staff screening tilts whom a vendor's outreach reaches, but only a little: managers are slightly over-represented among the requests that get "
           "through, C-level and vice presidents slightly under. Set beside yesterday's meeting-weighted view (L20261207-02), the C-level runs the other way: "
           "fewer of a vendor's requests reach them, yet they accept more of the meetings that happen. Which crowd a vendor sees depends on the door it looks "
           "through — requests or meetings — and vice presidents are the one level under-represented through both. Contrast for PT19 and PT10, robustness for PT13.")
    return res, inf


def r04():
    s = S("L20261208-04")
    res = (f"Share of decision-makers whose answers credit or blame each actor, question by question — the salesperson: {pcs(s['salesperson_by_question'][0])}; the vendor "
           f"organisation: {pcs(s['vendor_by_question'][0])}; the product: {pcs(s['product_by_question'][0])}; their own company: at most "
           f"{pc(s['own_company'][0].split('differentiator ')[1].split(';')[0], 1)}. Best vs worst (frames) separated on {s['sep_best_worst'][0]} of 5 actors; matched wording: "
           f"Q22 vs Q23 on {s['sep_q22_q23'][0]} ({s['sep_q22_q23'][1].split(' — ')[0]}), Q24 vs Q25 on {s['sep_q24_q25'][0]}. Q21 vs each remembered question: "
           f"{s['sep_q21_vs_each'][0]}.")
    inf = ("Whom decision-makers credit or blame follows what they were asked about — companies' sales teams (Q22/Q23) bring the vendor organisation, a point of "
           "contact (Q24/Q25) brings the salesperson — and barely differs between the best and the worst. The same actors carry praise and blame; what differs is "
           "how they behaved (L20261207-04) and how the decision-maker tells it (PT14's pronouns), not who is named. In the abstract (Q21) decision-makers split "
           "between the salesperson and the vendor organisation, and almost never name their own company. Contrast for PT14 and PT08.")
    return res, inf


def r05():
    s = S("L20261208-05")
    res = (f"All 319: the agenda is centred on the vendor (present their products; pitch on a key word) for {pc(s['all_vendor_centred'][0])} "
           f"({after(s['all_vendor_centred'][1], 'posterior')}), on the customer (understand our challenges; partner) for {pc(s['all_customer_centred'][0])}. Vendor-centred "
           f"exceeds customer-centred in {s['groups_vendor_above_customer'][0]} of {s['groups_usable'][0]} groups; vendor-centred ranges "
           f"{pc(s['vendor_centred_range'][0].split(' to ')[0])}–{pc(s['vendor_centred_range'][0].split(' to ')[1])} ({s['vendor_centred_range'][1]}). Within a line, "
           f"{s['pairs_clear_vendor_centred'][0]} of {s['pairs'][0]} pairs differ clearly on the vendor-centred side ({s['pairs_clear_vendor_centred'][1]}) and "
           f"{s['pairs_clear_customer_centred'][0]} on the customer-centred side; about {s['pairs_clear_expected_by_chance'][0]} clear pairs per side are expected by chance.")
    inf = ("No group of decision-makers meets a salesperson whose agenda is more often about them than about the vendor. The pitch is not a property of a "
           "segment a vendor could re-target; it is what the meeting is. The few clear differences are about as many as chance would give; the one that reads "
           "as the largest is contact frequency — those who meet salespeople weekly or more report the vendor-centred agenda most. Robustness for PT01 and PT02 on Q14.")
    return res, inf


def r06():
    s = S("L20261208-06")
    res = (f"Across {s['groups'][0]} groups (building most or all of the case themselves: {pc(s['q18_self_built_range'][0].split(' to ')[0])}–"
           f"{pc(s['q18_self_built_range'][0].split(' to ')[1])}): 'fit' items run negative with building alone in {s['fit_as_expected'][0]} of 4 ({s['fit_rho'][0]}); "
           f"'cost' items positive in {s['cost_as_expected'][0]} of 5 ({s['cost_rho'][0]}). Strongest: {s['abs_rho_max'][1]} (ρ −{float(s['abs_rho_max'][0]):.2f}); "
           f"median |ρ| {float(s['abs_rho_median'][0]):.2f}. Line by line, {s['within_dimension_as_expected'][0]} signs as expected.")
    inf = ("The shape found on 2026-12-06 for preparation (PT15) appears again for material: groups that more often find vendor material relevant, timely and "
           "written for people like them less often carry the business case alone, and groups that more often find it useless or more style than substance more "
           "often do. Three items run against expectation (easy to share; too much to sort, near zero; information from other sources). Ecological: this describes groups, not any decision-maker. "
           "PT15 is restated to cover both preparation and material and becomes emerging, on direction only — for Scott's verdict.")
    return res, inf


def r07():
    s = S("L20261208-07")
    j = o("L20261208-07", "joint_display").set_index("item")
    res = (f"Survey (Q13, all 319): {s['survey_classes'][0]} (beyond the worst-case SE). Written classes: {s['written_classes'][0]}. Convergence: {s['convergence'][0]}. "
           f"Agree: Q13_1 'a conversation, not a PowerPoint' is table stakes ({pc(j.loc['Q13_1', 'survey_table_stakes'])} vs {pc(j.loc['Q13_1', 'survey_differentiator'])}) and "
           f"its written side is a dissatisfier (worst {pc(j.loc['Q13_1', 'written_worst_share'])}, best {pc(j.loc['Q13_1', 'written_best_share'])}); Q13_3 'addresses … my "
           f"business problems' is a differentiator ({pc(j.loc['Q13_3', 'survey_differentiator'])}) and a satisfier (best {pc(j.loc['Q13_3', 'written_best_share'])}, worst "
           f"{pc(j.loc['Q13_3', 'written_worst_share'])}); Q13_8 'changes my mind or teaches me' is table stakes and named on both sides. Insight alone is named by "
           f"{pc(s['insight_written'][0].split('best ')[1].split(';')[0])} of best and {pc(s['insight_written'][0].split('worst ')[1].split(';')[0])} of worst accounts.")
    inf = ("Where the two sources meet, they tell one story in Kano's terms: a conversation rather than a pitch is expected — nobody praises it, its absence "
           "fills the worst accounts — while a meeting about the decision-maker's own business problem is what both the survey and the best accounts single "
           "out. Teaching and insight, which much vendor method is built on, are split in the survey and thin in the written accounts. Concept-level only; "
           "colour for PT11 and PT20, never a count.")
    return res, inf


def r08():
    s = S("L20261208-08")
    f = o("L20261208-08", "frames").set_index("frame")
    res = (f"{s['frames'][0]}. Share of behaviour mentions on 'what the vendor is or has': abstract {pc(f.loc['differentiator', 'mentions_share_is_or_has'])}, best "
           f"{pc(f.loc['best', 'mentions_share_is_or_has'])}, worst {pc(f.loc['worst', 'mentions_share_is_or_has'])}; share of node strength: "
           f"{pc(f.loc['differentiator', 'strength_share_is_or_has'])} / {pc(f.loc['best', 'strength_share_is_or_has'])} / {pc(f.loc['worst', 'strength_share_is_or_has'])}. "
           f"Hubs — abstract: {s['top_nodes_differentiator'][0]}; best: {s['top_nodes_best'][0]}; worst: {s['top_nodes_worst'][0]}. Strongest pairs — abstract: "
           f"{s['top_edges_differentiator'][0]}; worst: {s['top_edges_worst'][0]}. Edge mix (is/has–is/has; treat–treat; across): {s['edge_mix_differentiator'][0]} "
           f"(abstract), {s['edge_mix_worst'][0]} (worst).")
    inf = ("Structurally, the abstract answers are not organised around what the vendor is or has: they centre on knowing the business and solving the problem, "
           "like the best accounts, with price close behind. The worst accounts centre on one hub — a salesperson who puts their sale first — tied to not knowing "
           "the business, inflexibility and dishonesty. So PT08's lexical contrast (capability nouns in the abstract) does not recur in how behaviours cluster; "
           "contrast for PT08, robustness for PT20 (best and worst have different hubs).")
    return res, inf


def r09():
    s = S("L20261208-09")
    res = (f"Decision-makers naming at least one company: {s['decision_makers_naming'][0].replace(';', ',')}; {s['edges'][0]} decision-maker–vendor edges ({s['edges'][1].split(': ')[1]}) across "
           f"{s['vendors'][0]} vendors. {s['vendors_contested'][0]} vendors are named on both sides and carry {pc(s['contested_share_of_edges'][0])} of all edges. Every one of "
           f"the {s['vendors_10_plus'][0]} vendors named by ten or more is named on both sides: {s['vendors_10_plus_detail'][0]}. Against the share across all vendors "
           f"({pc(s['base_share_most_effective'][0])} most effective): {s['vendors_10_plus_vs_all'][0]}. Concentration: Gini most effective {s['gini_most_effective'][0]} "
           f"({after(s['gini_most_effective'][1], 'bootstrap').split(';')[0]}; top five hold {pc(after(s['gini_most_effective'][1], 'top 5 vendors hold').split(' of')[0])}), least "
           f"effective {s['gini_least_effective'][0]} ({after(s['gini_least_effective'][1], 'bootstrap').split(';')[0]}; top five {pc(after(s['gini_least_effective'][1], 'top 5 vendors hold').split(' of')[0])}). "
           f"{s['dm_same_vendor_both_sides'][0]} decision-maker–vendor pairs are named on both sides by the same person.")
    inf = ("A vendor sees one brand with one sales reputation; decision-makers draw a field in which every large vendor is somebody's most effective sales team "
           "and somebody else's least. Only one large vendor sits clearly above the field and two clearly below; the rest overlap it. Praise gathers on a few "
           "familiar names more than blame does, which may say as much about exposure as about effectiveness. What a decision-maker meets is a team or a person, "
           "not a brand (compare L20261208-04: the sales-team questions credit and blame the vendor organisation). New candidate PT22.")
    return res, inf


def r10():
    s = S("L20261208-10")
    res = (f"{s['patterns'][0]} patterns: {s['emerging'][0]} emerging ({s['emerging'][1]}), {s['candidate'][0]} candidate, {s['withdrawn'][0]} withdrawn. Status changes: "
           f"{s['status_changes'][1]}. Emerging on direction only: {s['emerging_direction_only'][1]}. Today's cells: {s['cells_today'][0]} ({s['cells_today'][1]}) on "
           f"{s['patterns_touched_today'][0]} patterns; all cells: {s['cells_total'][0]} ({s['cells_total'][1]}).")
    inf = ("Today found as many contrasts as supports. One candidate became emerging (PT15, under a widened statement that needs Scott's eye); two new "
           "candidates were added (PT21, PT22). Four candidates met a contrast from a new vantage: PT08 (abstract vs remembered) from attribution and from network "
           "structure; PT14 (we vs they) from attribution; PT19 (whom a vendor meets) and PT10 (C-level reachable) from screening. Read together, the contrasts "
           "say the same thing the patterns do from the other side: what a vendor sees depends on where it stands.")
    return res, inf


RESULTS = {f"L20261208-{i:02d}": f for i, f in enumerate([r01, r02, r03, r04, r05, r06, r07, r08, r09, r10], start=1)}


def svgs(row):
    return [p.strip() for p in row.outputs.split(";") if p.strip().endswith(".svg")]


READING = [
    "- **Authority.** Scott's order of 2026-12-03 (stored lab prompt). `GOVERNANCE.md` on `main` is 1.3.0; the lane rules proposed in PR #62 and PR #66 (§14) are followed where they apply: validity engine, content as data, verdicts only from @Hokies92, nothing made canon. The lab's shape (10 analyses, `exploration/lab/`, branch `explore/lab-<date>`) follows Scott's order.",
    "- **Base.** Cut from `main` (`184f203`). The 2026-12-03 to -07 runs (PR #67–#71) are not merged, so the shared files are carried forward from the 2026-12-07 branch (`e5d5ef3`): `exploration/lab/patterns.csv`, `method_candidates.csv`, `verdicts.csv` and `accepted/index.csv` on this branch contain everything from the earlier runs, updated. If the PRs are merged in order, this branch's versions supersede the earlier ones. Files read from earlier branches are snapshotted unchanged in `inputs/` with their source commit and SHA-256 (`inputs/inputs_manifest.csv`).",
    "- **Verdicts.** PR #67, #68, #69, #70 and #71 have no comments, reviews or review comments from @Hokies92 (GitHub REST, checked this run). `verdicts.csv` and `accepted/index.csv` stay empty; no output is accepted yet, so no accepted output is an input today.",
    "- **Where to look (chosen today).** The candidates waiting for a second vantage (PT05, PT08, PT11, PT14, PT15, PT19, PT20), each approached from a line it had not crossed: PT05 through every group; PT08 and PT14 through the attribution layer and through network structure; PT11 and PT20 across structured vs written; PT15 from material instead of preparation; PT19 from screening instead of meetings. Two questions read for the first time from a new angle: Q19 (the plan) and the vendor names in Q22/Q23.",
    "- **Validity.** One planned analysis changed method during the run: the screening view (L20261208-03) was planned under LM07, whose first prerequisite is a count field with a DS05 combination; Q5 is a banded percentage, so it runs under a new candidate, LM10, which reports every result at the band midpoint and both bounds. Two attribution and co-occurrence frames combine two questions each; their decision-maker shares are therefore compared question by question or by mention share, not frame against Q21 alone.",
    "- **Standards carried from Scott's review of 2026-12-03:** differences between two items of one question, or two frames written by the same people, count only beyond the worst-case standard error; no comparison of valued with received across different questions; written answers beside structured ones are colour; pattern status by the rule fixed in advance, unchanged.",
    "- **Data.** Group-level shares from `04_analytics_library/outputs/T01/gate_profile.csv`; groups from `01_instrument_reconstruction/cohorts.csv`; written answers' codes from `05_open_ended/codes.csv`; vendor mentions from `05_open_ended/index/vendor_mentions.csv`; registers from `06_visualization/inventory/`; earlier lab outputs from `inputs/`. Counts are reconstructed as round(share × n). No respondent is given a role level or stakeholder type. The study date is not used.",
    "- **Integrity.** `sha256sum -c 00_source/MANIFEST.sha256` passes; every script re-runs byte-identical (`scripts/run_all.py`); the diff touches only `exploration/lab/`.",
]

NEXT = [
    "PT15 now rests on a widened statement. A third vantage that does not read Q18 would test it properly: Q16 (choosing a vendor who turned a vision into a path to value) against Q8 or Q12 across groups (CM04 combinations exist for Q8 × Q19 and Q12 × Q19).",
    "Two doors, two crowds (L20261208-03 vs L20261207-02): a joint display of Q5 and Q6 by level, side by side and never combined, would show the C-level paradox on one page.",
    "PT22: is a contested vendor contested because of its people? The Q22/Q23 answers that name IBM, HP or Dell could be read for the behaviours named on each side (behaviour codes by vendor; the Phase 5 vendor view already lists them).",
    "PT21 (Case, valued): the received side at the same gate is Q18; set side by side by concept only (measurement and reporting vs 'quantify impacts'), never subtracted.",
]

RULE_PROPOSALS = [
    "**PT15 restated (for Scott).** The statement is widened from preparation to everything the vendor brings (preparation; material), because today's supporting cell reads Q12. Under the original wording PT15 stays a candidate. `accept PT15` keeps the widening; `reject PT15 — <reason>` returns it to the original wording at the next run.",
    "**Engine gap (carried).** IS05 (paired), CM01 (correspondence analysis) and SM01 (response audit) have no combinations for written fields, so best-vs-worst paired tests, a CA map of the written codes and a response audit of Q21–Q25 cannot run (P20261208-01, -02; P20261207-03). Proposal: add written fields to these methods' formats through a fix/ branch to `scripts/p6_build_inventory.py`.",
    "**New method candidates (for Scott).** LM09 (two-mode network) and LM10 (weighted distribution with a banded weight) are added to `exploration/lab/method_candidates.csv` with testable prerequisites; they stay candidates until accepted.",
    "**Pattern status (carried from 2026-12-06).** An emerging pattern should need at least one supporting or robustness cell on a corrected test or a worst-case bound. Today PT12 and PT15 are emerging on direction alone.",
]


# ---------------------------------------------------------------- report.md
def report():
    runs = A[A.status == "run"]
    L = [f"# Analysis lab — {DATE}", "",
         "Daily analysis lab, sixth run. Exploration only: nothing here is canon, and nothing here is a finding until Scott accepts it.", ""]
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
    L += ["## Patterns", "", "Method LM04 (meta-matrix; `outputs/L20261208-10_meta_matrix.csv` holds every evidence cell, earlier and new). A pattern is EMERGING "
          "only when supporting outputs come from at least two vantage points or lines of demarcation and rest on at least two different source questions; a "
          "cell that reads answers already behind the pattern is robustness and does not count; written answers beside structured ones are colour and never "
          "count. 'Tested' (reported, not used for status): whether any supporting or robustness cell rests on a corrected test or a worst-case bound. "
          "Statements are INFERRED.", "",
          "| Pattern | Status (previous) | Tested | Statement (INFERRED) | Supporting | Robustness today | Contrasts / limits | Why this status |", "|---|---|---|---|---|---|---|---|"]
    M = pd.read_csv(lc.OUT / "L20261208-10_meta_matrix.csv", keep_default_na=False)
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
          "(`accept PT15`, `reject PT22 — <reason>`).", ""]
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
    s9 = S("L20261208-10")
    H = [f"<title>Decision Maker Study lab — {DATE}</title>",
         '<meta name="claude:search" content="A daily research notebook page for a survey of 319 business decision-makers about their experience with vendors and salespeople. '
         'Each section shows one analysis: a question, a chart, the result, a labelled interpretation and its limits, followed by a tally of patterns that recur across runs. '
         'Reads like a lab report or a set of research plates.">',
         '<meta name="claude:viewport-fit-sides" content="cover">',
         '<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600&family=Space+Grotesk:wght@700&display=swap" rel="stylesheet">',
         f"<style>{CSS}</style>"]
    H += ['<header class="band head"><div class="wrap">', f"<h1>Analysis lab — <span style=\"white-space:nowrap\">{DATE}</span></h1>",
          "<p>Ten analyses of what 319 decision-makers report, each from a different vantage point. Today follows the readings that had been seen from one side only "
          "and looks at each from a line it had not crossed: every kind of decision-maker, the requests that get past staff, who is credited and blamed, how "
          "behaviours cluster, the survey beside the written accounts, and the vendors decision-makers name at both ends. Exploration only: nothing here is a "
          "finding until Scott accepts it. Every number is read from a committed data file by a committed script; readings marked INFERRED are interpretation.</p>",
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
          f"<pre>accept {e(runs.iloc[0].output_id)}\nreject {e(runs.iloc[1].output_id)} — &lt;reason&gt;\naccept PT15</pre>",
          f"<p class='inf'>Source: <code>exploration/lab/runs/{DATE}/report.md</code> on branch <code>explore/lab-{DATE}</code>.</p>", "</div></main>"]
    (RUN / "index.html").write_text("\n".join(H) + "\n", encoding="utf-8")


if __name__ == "__main__":
    report()
    page()
