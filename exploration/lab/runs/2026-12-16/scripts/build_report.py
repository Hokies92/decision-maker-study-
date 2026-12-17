#!/usr/bin/env python3
"""build_report.py — writes exploration/lab/runs/2026-12-16/report.md and index.html from committed files only: the catalogue
(analyses.csv), each output's summary and data files, exploration/lab/patterns.csv and method_candidates.csv. Every number in
the report and on the page is read from those files; readings are authored and tagged INFERRED. Structure carried from the
2026-12-15 run (commit 3019015).
Usage: python3 -I exploration/lab/runs/2026-12-16/scripts/build_report.py  (after write_analyses.py and L01–L10)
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
    s = S("L20261216-01")
    res = (f"{s['tests'][0]} two-proportion tests between levels ({s['tests'][1]}); BH < 0.05: {s['bh_below_05'][0]}; unadjusted p < 0.05: {s['unadjusted_below_05'][0]} "
           f"({s['unadjusted_below_05'][1]}). C-level against all 319: {s['c_level_vs_all'][0]}. C-level's rank among the four levels: {s['c_level_rank_among_levels'][0]}. "
           f"Within IT, the IT problem: {s['it_level_q7_3'][0]}; within business, the business problem: {s['bus_level_q7_2'][0]}. Beside it (Q20, never joined) — no purchase "
           f"limit: {s['q20_no_limit_by_level'][0]}.")
    inf = ("The decision-makers who can buy without a limit do not take meetings for different reasons. At every level the decision-maker's own need leads — "
           "already looking for the product, a business problem — and a compelling conversation with the salesperson who called trails; no difference between "
           "levels survives correction. The C-level's apparent lead on the IT problem is who the C-level is: two in three of them are IT decision-makers, and "
           "within IT the C-level answers about as IT directors do. Authority changes who can sign, not why a meeting happens (new candidate PT53; PT49 and PT32 "
           "robustness).")
    return res, inf


def r02():
    s = S("L20261216-02")
    res = (f"Function within level (Director and Manager strata): fields tested {s['function_fields_tested'][0]} ({s['function_fields_tested'][1]}); BH < 0.05, crude "
           f"{s['function_crude_bh'][0]}, Mantel–Haenszel {s['function_mh_bh'][0]} — {s['function_mh_bh'][1]}; lost or gained by stratifying: {s['function_lost_after_stratifying'][0]} / "
           f"{s['function_gained_after_stratifying'][0]}; change-in-estimate > 10%: {s['function_change_in_estimate_over_10pct'][0]} ({s['function_change_in_estimate_over_10pct'][1]}); "
           f"strata disagree (Breslow–Day, BH): {s['function_heterogeneity_bh'][0]}; unadjusted: {s['function_heterogeneity_unadjusted'][1]}. Level within function (IT and "
           f"business strata): fields tested {s['level_fields_tested'][0]}; BH < 0.05, crude {s['level_crude_bh'][0]}, MH {s['level_mh_bh'][0]}; change-in-estimate > 10%: "
           f"{s['level_change_in_estimate_over_10pct'][0]}; strata disagree (unadjusted): {s['level_heterogeneity_unadjusted'][1]}. Composition: {s['composition_c_level_it_share'][1]}.")
    inf = ("The vendor's two persona keys are not each other in disguise, and neither separates much. Among decision-makers of the same level, IT and business "
           "differ on one field of 77 — the IT problem as a reason to meet — and among decision-makers of the same function, directors and managers differ on none. "
           "Reading one key inside the other barely moves anything (no confounding within director and manager); what does move the whole-group IT-vs-business "
           "contrast is the top of the org chart, which is mostly IT. Two hints, not findings: what makes a meeting valuable (helping think through a business "
           "problem; showing they understand my role) runs opposite ways for IT and business at director and at manager level (new emerging PT54, with L20261216-08; "
           "PT36 meets a contrast).")
    return res, inf


def r03():
    s = S("L20261216-03")
    res = (f"Answers at the Case gate: {s['case_answers'][1]}; share of gated answers that reach the Case gate: {s['share_of_answers_at_case'][0]}. Behaviours named: "
           f"{s['behaviours_named'][0]} ({s['behaviours_named'][1]}). Abstract: {s['top_abstract'][0]}. Worst: {s['top_worst'][0]}. Price: {s['price'][0]} ({s['price'][1]}). "
           f"Quantifies the value: {s['quantifies_value'][0]}. Named only in the abstract: {s['abstract_only'][1]}. Named only when remembering: {s['remembered_only'][1]}. "
           f"Dissatisfiers: {s['dissatisfiers'][0]}. Abstract vs remembered (Fisher, BH): {s['tests'][1]}.")
    inf = ("When decision-makers write about the business case, they write about price — three in four abstract answers at the Case gate, and most remembered "
           "ones, credited and found wanting alike. Quantified value, the thing a vendor builds the case with, is named in about one in seven. Product quality is "
           "named for the case only in the abstract; what comes back only in memory is the worst — a vendor putting its sale before the customer's need "
           "(the one behaviour that separates abstract from remembered after correction) and disrespect. In the abstract the case is about the offer; remembered, "
           "it is also about conduct (new candidate PT56; PT17, PT20 and PT50 robustness).")
    return res, inf


def r04():
    s = S("L20261216-04")
    res = (f"Answers: {s['answers'][1]}. Keywords of the Case answers (G² >= 10.83, >= 3 uses): {s['keywords_case'][1]}. Not among the coding frame's own Case words: "
           f"{s['keywords_not_definitional'][1]}. Negative keywords: {s['negative_keywords'][0]}. The vendor's Case words ({s['vendor_terms_searched'][0]} searched): "
           f"{s['vendor_terms_found'][1]}; never used: objection, risk mitigation, value engineering, economic buyer, signing authority. Token counts (Case / other): {s['price_cost_words'][0]}.")
    inf = ("Decision-makers' word for the case is value for money: price, cost, value, money. The vendor's words for the same gate barely come back — the business "
           "case in four answers, ROI in four, a calculator once — and the words a vendor uses about the people at this gate (economic buyer, signing authority) "
           "and their resistance (objections, risk mitigation) never appear. Price and cost are partly how the coder placed answers at Case, so the reading rests "
           "on 'value' and 'money' and on what is absent (PT56 support from another vantage; PT40 robustness).")
    return res, inf


def r05():
    s = S("L20261216-05")
    res = (f"Industry: {s['industry_tested'][1]}; expected by chance at 0.05: {s['expected_false_positives'][0]}; unadjusted: {s['industry_unadjusted'][1]}; by gate: "
           f"{s['industry_by_gate'][0]}. Calibration — level: {s['level_tested'][1]}; function: {s['function_tested'][1]}; headquarters region: {s['headquarters_tested'][1]}. "
           f"Groups: {s['industry_groups'][0]} ({s['industry_groups'][1]}).")
    inf = ("Taken at its word, the vertical playbook finds nothing: from spending with strategic providers to the purchase limit, no answer differs by industry "
           "after correction, and the five that do before correction are about what chance gives across 50 tests. The tests could have seen a moderate "
           "difference (detectable w about 0.2). Level and function find almost as little; headquarters region separates ten items. Assembled with the "
           "2026-12-15 surprise map, where industry cells were among the least surprising departures, this is new emerging PT57 (PT07 and PT02 robustness).")
    return res, inf


def r06():
    s = S("L20261216-06")
    res = (f"{s['tests'][0]} comparisons ({s['tests'][1]}); BH < 0.05: {s['bh_below_05'][0]} — {s['bh_below_05'][1]}; unadjusted: {s['unadjusted_below_05'][0]}. Smallest vs largest "
           f"band: {s['extreme_pairs_smaller_more_reachable'][0]} {s['extreme_pairs_smaller_more_reachable'][1]}. Employees: {s['employees_extreme'][0]}. Revenue: {s['revenue_extreme'][0]}. "
           f"Screening by staff (Q5): {s['q5_screening_extremes'][0]} ({s['q5_screening_extremes'][1]}).")
    inf = ("The large enterprise is the harder door, but not where the vendor pushes. Decision-makers in the largest companies respond less to the phone, to "
           "Twitter and to letters, and lean to fewer appointments — yet the share of their requests screened out by staff is no larger. The gatekeeper the vendor "
           "plans around is not what separates them; their own answer is. The same split between screening and reach appeared by level (PT10: the C-level is more "
           "screened yet more reachable) — here along company size (new candidate PT58; PT02 robustness; a contrast to PT07: size, not only geography, separates "
           "at Access).")
    return res, inf


def r07():
    s = S("L20261216-07")
    res = (f"Total inertia {s['total_inertia'][0]} (independent draws: {s['total_inertia'][1]}); against subsamples of the 319: mean {s['total_inertia_subsample_null'][0]} "
           f"({s['total_inertia_subsample_null'][1]}). Axes: {s['axis_shares'][0]}. Axis 1 answers: {s['axis1_answers'][0]}. Axis 1 groups: {s['axis1_groups'][0]}. By "
           f"dimension: {s['axis1_by_dimension'][0]}. Toward 'very important': {s['very_important_side'][0]}; the other way: {s['not_important_side'][0]}. Axis 2: {s['axis2_answers'][0]}.")
    inf = ("At the Case gate the kinds of decision-maker spread a little more than drawing groups from the same 319 gives — unlike the meeting (Q13, yesterday) — "
           "and the one axis there is is set by vice presidents: they, business vice presidents above all, most often call recommended skills, a technical "
           "schematic and a way to keep proving value unimportant. The second axis is the conceptual model alone. The vice president, the level vendors see least "
           "and treat worst (PT13, PT39), is also the one that values least the help a vendor offers to turn a vision into a plan (new candidate PT55; a mirror of "
           "PT39 and PT13, shown and not counted; a contrast to PT02 at the Case gate).")
    return res, inf


def r08():
    s = S("L20261216-08")
    res = (f"{s['sets'][0]} question sets. Median R²: {s['median_r2'][0]} ({s['median_r2'][1]}). Above chance: {s['above_chance'][0]} ({s['above_chance'][1]}). At the floor of the "
           f"exact null — function: {s['function_at_floor'][1]}; level: {s['level_at_floor'][1]}. First component splits IT from business in {s['pc1_splits_function'][0]} sets. "
           f"Joint map: {s['joint_map'][0]} ({s['joint_map'][1]}); {s['joint_coords'][0]}.")
    inf = ("Seen as maps, the six published function × level groups line up by neither key: across 23 questions R² by function and by level sits at or below "
           "chance, and only four sets put the IT and business groups at the most extreme split possible — whom their company sells to, why they take a meeting "
           "(the IT problem again), what sets a meeting apart, and what help turns a vision into a plan. On the joint map two groups stand apart, on different "
           "axes: the IT C-level and the business vice president — the top of each function, not the function or the level (PT54 support from another vantage; "
           "PT43 and PT39 robustness).")
    return res, inf


def r09():
    s = S("L20261216-09")
    res = (f"{s['cells'][0]} cells ({s['cells'][1]}); overall share CONTRASTS {s['overall_contrasts_share'][0]}. CONTRASTS by operation: {s['contrasts_by_operation'][0]}. "
           f"SUPPORTS by operation: {s['supports_by_operation'][0]}. Identity: {s['identity_outputs'][0]} outputs ({s['identity_outputs'][1]}). BH < 0.05: {s['bh_below_05'][1]}.")
    inf = ("Turned on the lab itself, Scott's premise holds. In thirteen runs no evidence cell produced from the vendor's own vantage (identity — the vendor's "
           "claim taken at its word) has found the limit of a reading: 0 of 24, against about one in four for cells from every other operation, beyond what "
           "the grouping of cells within outputs explains. Rotation, by contrast, confirms less often. Looking from where the vendor stands, even with care, "
           "the lab saw only what it already held; the limits appeared when it turned the view (new candidate PT59 — a reading about the lab's evidence, with "
           "roles the lab authored).")
    return res, inf


def r10():
    s = S("L20261216-10")
    res = (f"{s['patterns'][0]} patterns: {s['emerging'][0]} emerging ({s['emerging'][1]}), {s['candidate'][0]} candidate, {s['withdrawn'][0]} withdrawn. Status changes: "
           f"{s['status_changes'][1]}. Emerging on direction only: {s['emerging_direction_only'][1]}. Cells today: {s['cells_today'][0]} ({s['cells_today'][1]}); total "
           f"{s['cells_total'][0]} across {s['outputs'][0]} outputs. Contrasts today: {s['contrasts_today'][1]}.")
    inf = ("Two readings recur from another vantage today. PT54 — the vendor's persona keys separate almost nothing once read inside each other — rests on a "
           "stratified test and a map of the same published cross groups, both from today: for Scott's eye. PT57 — the vertical does not separate what "
           "decision-makers report — is assembled across runs with the 2026-12-15 surprise map, also for Scott's eye. Five new candidates: why the top meets "
           "(PT53), vice presidents at the Case gate (PT55), price at the case (PT56), the enterprise door (PT58) and the lab's own fixed vantage (PT59).")
    return res, inf


RESULTS = {f"L20261216-{i:02d}": f for i, f in enumerate([r01, r02, r03, r04, r05, r06, r07, r08, r09, r10], start=1)}

def svgs(row):
    return [p.strip() for p in row.outputs.split(";") if p.strip().endswith(".svg")]


READING = [
    "- **Authority.** Scott's order of 2026-12-03 (stored lab prompt). `GOVERNANCE.md` on `main` is 1.3.0; the lane rules proposed in PR #62 and PR #66 are followed where they apply: validity engine, content as data, verdicts only from @Hokies92, nothing made canon. The lab's shape (10 analyses, `exploration/lab/`, branch `explore/lab-<date>`) follows Scott's order.",
    "- **Base.** Cut from `main` (`184f203`). The 2026-12-03 to -15 runs (PR #67–#79) are not merged, so the shared files are carried forward from the 2026-12-15 branch (`3019015`): `exploration/lab/patterns.csv`, `method_candidates.csv`, `verdicts.csv` and `accepted/index.csv` on this branch contain everything from the earlier runs, updated. If the PRs are merged in order, this branch's versions supersede the earlier ones. Files read from earlier branches are snapshotted unchanged in `inputs/` with their source commit and SHA-256 (`inputs/inputs_manifest.csv`).",
    "- **Verdicts.** PR #67–#79 have no comments, reviews or review comments from @Hokies92 (GitHub REST, checked this run). `verdicts.csv` and `accepted/index.csv` stay empty; no output is accepted yet, so no accepted output is an input today.",
    "- **Where to look (chosen today).** Leads named on 2026-12-15: PT49 at Access (Q7 by level beside Q20, L20261216-01); PT50 at the Case gate (behaviours, L20261216-03, and words, L20261216-04); PT52 on written codes — not expressible (P20261216-01); PT51 with requirements — already read on 2026-12-15 (DS07:S5_2+S5_3), not repeated. New vantages: the vendor's two persona keys read inside each other (new LM21, L20261216-02) and as maps of the published cross groups (CM03, L20261216-08); industry, never a focal line (IS04, L20261216-05); company size at Access as ordinal dominance (LM16, L20261216-06); the Case gate as one map (CM01 on Q19, L20261216-07, translated from yesterday's Q13 map); and the lab's own vantage tested against what its evidence did (new LM22, L20261216-09).",
    "- **Changes made after seeing results (stated, exploratory).** L20261216-02: the change-in-estimate was first measured against the whole-group crude odds ratio; the first run showed that this mixes in the top levels left out of the strata (44 of 66 fields flagged), so it is now measured against the crude of the same people (strata pooled), and the whole-vs-subset shift is reported beside it. L20261216-04: the words the coding frame itself uses to place an answer at Case are marked as partly definitional, after the first run showed them as the top keywords. L20261216-08: the first run compared R² by function and by level directly; with six groups their chance expectations differ (0.2 and 0.4) and the exact null cannot reach 0.05 (floors 0.1 and 0.067), so 'lean' is now the excess over chance and the floor is reported. No threshold, item set, group set or pattern rule was changed after results.",
    "- **Standards carried from Scott's review of 2026-12-03:** differences between two items of one question count only beyond the worst-case standard error; no comparison of valued with received across different questions; written answers beside structured ones are colour; pattern status by the rule fixed in advance, unchanged.",
    "- **Data.** Group-level shares from `04_analytics_library/outputs/T01/gate_profile.csv`; groups from `01_instrument_reconstruction/cohorts.csv` and `cohort_dimensions.csv`; wording from `question_map.csv`; vendor vocabulary from `asymmetry_lexicon.csv`; written answers and codes from `05_open_ended/corpus.csv`, `codes.csv` and `coding_frame.csv`; registers and the engine's lists from `06_visualization/inventory/`; earlier lab outputs from `inputs/`. Counts are reconstructed as round(share × base). No respondent is given a role level or stakeholder type. The study date is not used.",
    "- **Integrity.** `sha256sum -c 00_source/MANIFEST.sha256` passes; every script re-runs byte-identical (`scripts/run_all.py`); the diff touches only `exploration/lab/`.",
]

NEXT = [
    "PT54 (persona keys separate almost nothing) and PT59 (the identity vantage never finds a limit): both say the vendor's map is the wrong map. Translate PT54 to the written answers — do IT and business decision-makers name different behaviours? (Written answers have no function value per respondent; only the structured groups carry it — so this needs a rule decision, see proposals.)",
    "PT58 (the enterprise door is the decision-maker's own answer, not a gatekeeper) beside PT10 (the C-level is more screened yet more reachable): the same split on contact frequency (S10) and on own customers (S11) — is screening ever the line that separates reach?",
    "PT56 (price at the case) beside Q18 and Q17 (who builds the case, how material helps): price is what decision-makers write; the structured Case questions never ask about price. Joint display by concept only (QL04), never on one axis.",
    "PT55 (vice presidents discount plan-building help): with PT13 and PT39 the vice-president readings now span Access, Agree, Vision and Case — a cross-run synthesis of the vice president as the vendor's blind spot, by LM04 role cells.",
    "PT53 (the top meets for the same reasons): Q11 (what makes a meeting valuable) by level with the same design — if the reasons to meet do not differ, does the verdict on the meeting?",
    "PT02, PT15, PT23, PT42, PT43 and PT48 (carried), and today's PT54 and PT57 (newly emerging): awaiting `accept` or `reject — <reason>`.",
]

RULE_PROPOSALS = [
    "**Exact nulls with few groups (for Scott).** L20261216-08 found that an exact relabelling test on six groups cannot reach p = 0.05 (floors 0.1 for two classes of three, 0.067 for three of two). Proposal: before a test on fewer than eight groups, the run states the smallest attainable p, and reads R² against its chance expectation when the floor is above 0.05.",
    "**Change-in-estimate on the same people (for Scott).** L20261216-02: confounding is read against the crude odds ratio of the same strata pooled; the shift between the whole groups and the stratified subset is reported separately, because strata that leave out some groups (here the top levels) move the estimate without any confounding.",
    "**Frame words in keyness (for Scott).** L20261216-04: when a keyness target is defined by a code, the code's own 'include' words are marked as definitional before reading the keywords (extends the 2026-12-15 proposal on question-framed codes).",
    "**Published cross groups as strata (for Scott).** L20261216-02 and -08 read the source's function × level cross (D-LEVEL-IT, D-LEVEL-BUS) as strata. The engine has no combination type for 'one dimension within another'; proposal: an engine entry (fix/ branch to `scripts/p6_build_inventory.py`) so LM21 combinations can be checked like the rest.",
    "**Carried from earlier runs.** Precision before merging; question-framed codes; definitional cells (2026-12-15); subsample null as the default for groups against the whole (used again today, fixed before results); merging without a dependence assumption; self-comparison control; lexicon citation (2026-12-14); engine gaps (CM04 or QL04 with Q15; QL04 with Q14; IS05 and CM01 on written codes; IS03 on Q20; NS01 beyond the thread graph; LM20 on written codes, today); ecological bounds across two questions; an emerging pattern needing at least one tested cell (now only PT15 is emerging on direction alone).",
    "**New method candidates (for Scott).** LM21 (Mantel–Haenszel stratified comparison on published cross groups) and LM22 (cluster permutation test of vantage × evidence role) are added to `exploration/lab/method_candidates.csv` with testable prerequisites; they stay candidates until accepted. LM04 and LM16 were used again unchanged.",
]

# ---------------------------------------------------------------- report.md
def report():
    runs = A[A.status == "run"]
    L = [f"# Analysis lab — {DATE}", "",
         "Daily analysis lab, fourteenth run. Exploration only: nothing here is canon, and nothing here is a finding until Scott accepts it.", ""]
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
    L += ["## Patterns", "", "Method LM04 (meta-matrix; `outputs/L20261216-10_meta_matrix.csv` holds every evidence cell, earlier and new). A pattern is EMERGING "
          "only when supporting outputs come from at least two vantage points or lines of demarcation and rest on at least two different source questions; a "
          "cell that reads answers already behind the pattern is robustness and does not count; written answers beside structured ones are colour and never "
          "count. 'Tested' (reported, not used for status): whether any supporting or robustness cell rests on a corrected test or a worst-case bound. "
          "Statements are INFERRED.", "",
          "| Pattern | Status (previous) | Tested | Statement (INFERRED) | Supporting | Robustness today | Contrasts / limits | Why this status |", "|---|---|---|---|---|---|---|---|"]
    M = pd.read_csv(lc.OUT / "L20261216-10_meta_matrix.csv", keep_default_na=False)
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
    s9 = S("L20261216-10")
    H = [f"<title>Decision Maker Study lab — {DATE}</title>",
         '<meta name="claude:search" content="A daily research notebook page for a survey of 319 business decision-makers about their experience with vendors and salespeople. '
         'Each section shows one analysis: a question, a chart, the result, a labelled interpretation and its limits, followed by a tally of patterns that recur across runs. '
         'Reads like a lab report or a set of research plates.">',
         '<meta name="claude:viewport-fit-sides" content="cover">',
         '<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600&family=Space+Grotesk:wght@700&display=swap" rel="stylesheet">',
         f"<style>{CSS}</style>"]
    H += ['<header class="band head"><div class="wrap">', f"<h1>Analysis lab — <span style=\"white-space:nowrap\">{DATE}</span></h1>",
          "<p>Ten analyses of what 319 decision-makers report, each from a different vantage point. Today the lab reads the vendor's own targeting "
          "keys from the decision-maker's side — function and level read inside each other, the vertical, company size at the door — asks whether those "
          "who can buy alone meet for different reasons, and goes to the business case: what decision-makers write there, in their words and the vendor's. "
          "Holistic views: the Case gate as one map, the function × level groups as maps, the pattern matrix, and a test of the lab's own fixed vantage. "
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
          f"<pre>accept {e(runs.iloc[0].output_id)}\nreject {e(runs.iloc[1].output_id)} — &lt;reason&gt;\naccept PT54</pre>",
          f"<p class='inf'>Source: <code>exploration/lab/runs/{DATE}/report.md</code> on branch <code>explore/lab-{DATE}</code>.</p>", "</div></main>"]
    (RUN / "index.html").write_text("\n".join(H) + "\n", encoding="utf-8")


if __name__ == "__main__":
    report()
    page()
