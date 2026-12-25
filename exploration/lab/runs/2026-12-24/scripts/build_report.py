#!/usr/bin/env python3
"""build_report.py — writes exploration/lab/runs/2026-12-24/report.md and index.html from committed files only: the catalogue
(analyses.csv), each output's summary and data files, exploration/lab/patterns.csv and method_candidates.csv. Every number in
the report and on the page is read from those files; readings are authored and tagged INFERRED. Structure carried from the
2026-12-23 run (commit 8d21293).
Usage: python3 -I exploration/lab/runs/2026-12-24/scripts/build_report.py  (after write_analyses.py and L01–L10)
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
    s = S("L20261224-01")
    res = (f"Bases: {s['bases'][0]} ({s['bases'][1]}). Tests: {s['tests'][0]} ({s['tests'][1]}). Beyond BH: {s['bh_below_05'][0]}. p < 0.05 before correction: {s['p_below_05'][0]} "
           f"({s['p_below_05'][1]}). Q11 (share selecting): {s['q11'][0]}. Q13 ('Important, and a differentiator'): {s['q13'][0]}. Top valuable meeting: vice presidents {s['vp_top_q11'][0]}, "
           f"{s['vp_top_q11'][1]}; top differentiator: vice presidents {s['vp_top_q13'][0]}, {s['vp_top_q13'][1]}. Item orders: Spearman rho {s['rank_agreement'][0]} ({s['rank_agreement'][1]}).")
    inf = ("Vice presidents want the meeting every level wants. No item of what makes a meeting valuable or what sets one apart separates them from the other levels "
           "after correction, and they put the items in much the same order: understanding of their business leads for them as for everyone. Before correction they lean "
           "away from the vision picture and from being taught a new approach, and toward a salesperson who shows they understand their business issues — direction only. "
           "Mirrored against PT39, the vice president's worse experience past the meeting reads as a shortfall on the same want, not a different want — so a separate "
           "'VP persona' message would not answer it (new candidate PT88; PT39 mirror; PT11 robustness).")
    return res, inf


def r02():
    s = S("L20261224-02")
    res = (f"Bases: {s['bases'][0]} ({s['bases'][1]}). Tests reported: {s['tests_reported'][0]} ({s['tests_reported'][1]}). p < 0.05: {s['p_below_05'][0]} ({s['p_below_05'][1]}); beyond BH: "
           f"{s['bh_below_05'][0]}. Q17 easy or sometimes / harder, by group: {s['q17_by_group'][0]}. Q18 can quantify / most or all ourselves: {s['q18_by_group'][0]}. Region test Q18: "
           f"{s['q18_region_test'][0]} ({s['q18_region_test'][1]}); Q17: {s['q17_region_test'][0]}. Country (two classes) Q17: {s['q17_country_test_b'][0]}; Q18: {s['q18_country_test_b'][0]}. "
           f"Shown only: {s['shown_only'][0]}. Left out: {s['nonsubstantive'][0]}.")
    inf = ("At the business case, headquarters geography does not separate decision-makers after correction. Before correction North American decision-makers more "
           "often say vendor material left them to do most or all of the justification themselves (about a third, against about one in five in Europe) — a direction "
           "worth a second look, not a finding. The line along which kinds of decision-maker differ most stays at the door: for the second day running it does not carry "
           "past the meeting (PT07 limit; PT02, PT03 robustness).")
    return res, inf


def r03():
    s = S("L20261224-03")
    res = (f"Bases: {s['bases'][0]}. Tests: {s['tests'][0]} ({s['tests'][1]}). Predictions borne out beyond BH: {s['borne_out'][0]}; reversed: {s['reversed'][0]}; in the predicted "
           f"direction: {s['direction_as_predicted'][0]} {s['direction_as_predicted'][1]}. p < 0.05 before correction: {s['p_below_05'][0]} ({s['p_below_05'][1]}). 'Very important': "
           f"{s['very_important'][0]}. 'Very or somewhat': {s['very_or_somewhat'][0]}. Largest gap: {s['largest_gap'][0]}. Most often very important: {s['top_item_both'][0]}. Inside level "
           f"(shown only): {s['inside_level_very'][0]}.")
    inf = ("Taken on its own terms, the vendor's persona key points the right way and explains little. Seven of ten differences run as the playbook predicts — IT a "
           "little more for the technical schematic and the skills plan, business a little more for the conceptual model and for a way to keep adding value — but none "
           "survives correction, and the largest is about thirteen points. Nine in ten in both functions call every kind of help at least somewhat important. Read from "
           "the vendor's own vantage, the identity cell again finds no limit to the reading it bears on (PT54, PT59, PT21 robustness); L20261224-04 shows that such nulls "
           "are 'not shown', not 'the same'.")
    return res, inf


def r04():
    s = S("L20261224-04")
    res = (f"Pairs: {s['pairs'][0]} ({s['pairs'][1]}); fields {s['fields'][0]} ({s['fields'][1]}); comparisons {s['comparisons'][0]}. Equivalent / inconclusive / different at ±0.10: "
           f"{s['all_10'][0]}; at ±0.15: {s['all_15'][0]}. By gate (±0.10): {s['by_gate_10'][0]}; at ±0.15 equivalent: {s['by_gate_15'][0]}. Lenient (unadjusted): "
           f"{s['equivalent_unadjusted'][0]} ({s['equivalent_unadjusted'][1]}). Observed gap under ten points: {s['abs_diff_below_margin'][0]} of comparisons (not a test); median gap "
           f"{s['median_abs_difference'][0]}. Shown different: {s['different'][0]} — {s['different'][1]}. By line (equivalent / different): {s['by_line_10'][0]}.")
    inf = ("'The same' is mostly silence. Seven in ten gaps between kinds of decision-maker are under ten points, yet after correction only 21 of 3,705 comparisons "
           "are shown to be within ten points — none from Agree to Case — and only 14 are shown different, mostly on the geography lines. For 99 in 100 comparisons the "
           "published group sizes cannot tell 'alike' from 'different'. The lab's sameness readings — PT02 (largely the same past the door), PT57 (industry), PT76 "
           "(contact), PT28 (own customers) — are readings of 'no difference shown', not of equivalence; they hold as limits on what a vendor can claim about its "
           "segments, not as proof that segments do not matter (new candidate PT89; PT02, PT57, PT76, PT28 limits; PT07 robustness).")
    return res, inf


def r05():
    s = S("L20261224-05")
    res = (f"Bases: {s['bases'][0]}. Respondents whose answer climbs to consequence or value: {s['frames'][0]}. Best vs worst: {s['best_vs_worst'][0]} ({s['best_vs_worst'][1]}). Team Q22 vs "
           f"Q23: {s['team_q22_vs_q23'][0]} ({s['team_q22_vs_q23'][1]}). Person Q24 vs Q25: {s['person_q24_vs_q25'][0]} ({s['person_q24_vs_q25'][1]}). Best person vs best team: "
           f"{s['best_person_vs_team'][0]} ({s['best_person_vs_team'][1]}). Per question: {s['items'][0]}. Answers reaching value: {s['value_rung'][0]}.")
    inf = ("Decision-makers say why it mattered only when it went well, and above all about the person. A third of best accounts climb from what the vendor was like "
           "to what it did for them, against about one in eight worst; for the contact the gap is about one in three against one in twenty, while for sales teams it "
           "does not separate. The end they care about (value) is almost never written about a vendor. The vendor's value ladder — features, benefits, business value — "
           "is climbed by the customer only for a person who delivered; the worst contact is described by traits (new candidate PT90; PT14, PT20, PT25 robustness).")
    return res, inf


def r06():
    s = S("L20261224-06")
    res = (f"Bases: {s['bases'][0]}. Comparisons: {s['comparisons'][0]} ({s['comparisons'][1]}). Vice presidents clearly higher: {s['vp_clearly_higher'][0]} ({s['vp_clearly_higher'][1]}); "
           f"clearly lower: {s['vp_clearly_lower'][0]} ({s['vp_clearly_lower'][1]}). S5 by level (Manager / Director / VP / C-level): {s['s5_by_level'][0]}. S6 by business level: "
           f"{s['s6_by_level'][0]}. P(VP higher) on choosing (S5_3): {s['s5_3_vp_vs'][0]}; authorizing (S5_4): {s['s5_4_vp_vs'][0]}. Vice presidents: {s['vp_choose_and_authorize'][0]}.")
    inf = ("Vice presidents are the budget level, not the signing level. Nine in ten set or manage budgets — with the C-level, clearly more than managers and "
           "directors — while choosing vendors and authorizing purchases are no more theirs than directors'. In business decisions about IT they leave project "
           "management to directors. The vendor's 'economic buyer' who signs at the top is not where the vice president sits; they hold the money and pass the choice and "
           "the signature to the levels around them (new candidate PT91; PT42 robustness; beside PT87).")
    return res, inf


def r07():
    s = S("L20261224-07")
    res = (f"Yesterday (L20261223-08): {s['full_set_20261223'][0]}. Set A: {s['set_A'][0]} ({s['set_A'][1]}); retained share {s['set_A_retained_share'][0]}. Set B: {s['set_B'][0]} "
           f"({s['set_B'][1]}); retained share {s['set_B_retained_share'][0]}. Highest pairs, set B: {s['set_B_highest'][0]}. Same vs different gate (set B): {s['set_B_same_vs_different_gate'][0]}.")
    inf = ("The shared distances are not built in by how the groups are drawn. With complements removed, and then with nested and crossed groups removed as well, the "
           "median correlation between questions' distances barely moves (0.23 → 0.20); the count beyond correction falls with the number of groups, as it must with "
           "fewer distances. Kinds of decision-maker keep their relative places from question to question even though no question sorts them into the same types — "
           "the contrast to PT84 stands, and PT30 holds without the overlap (PT84 limit; PT30 robustness).")
    return res, inf


def r08():
    s = S("L20261224-08")
    res = (f"Indicators (all 319): {s['all_319'][0]}. Comparable pairs: {s['comparable_pairs'][0]} ({s['comparable_pairs'][1]}); null {s['null'][0]} ({s['null'][1]}); ratio {s['ratio_to_null'][0]}. "
           f"Height {s['height'][0]}. Maximal: {s['maximal'][0]} ({s['maximal'][1]}). Minimal: {s['minimal'][0]} ({s['minimal'][1]}). Isolated: {s['isolated'][1]}. Dominating most: "
           f"{s['most_dominating'][0]}. Above all 319 on every indicator: {s['above_all_everywhere'][1]}; below on every indicator: {s['below_all_everywhere'][1]}. Level: {s['level'][0]}. "
           f"Without complements: {s['sensitivity_37'][0]}.")
    inf = ("Better served is a ranking for a few, not for most. One kind of decision-maker is at least as well served as another on every receiving indicator from "
           "the meeting to the case in about one pair in four — four times what chance gives — so some kinds sit consistently above others: C-level, business "
           "managers and European-headquartered decision-makers on top; directors, vice presidents, North American and public-sector decision-makers below. In the other "
           "three pairs in four, who is better served depends on the gate, and a single tiering of segments misplaces them (new candidate PT92; PT43, PT39, PT07 robustness).")
    return res, inf


def r09():
    s = S("L20261224-09")
    res = (f"Respondents: {s['answers'][0]}. Question pairs beyond BH: {s['pairs_beyond_bh'][0]} ({s['pairs_beyond_bh'][1]}). Abstract → remembered: {s['abstract_to_remembered'][0]}. "
           f"Between remembered: {s['between_remembered'][0]}. Edges tested {s['edges_tested'][0]}; beyond BH {s['edges_beyond_bh'][0]} ({s['edges_beyond_bh'][1]}). Mean ratio to null "
           f"{s['mean_ratio_to_null'][0]}.")
    inf = ("Only the meeting travels with the person. Decision-makers who place what sets a vendor apart in the meeting remember their best and their worst sales team "
           "by the meeting too — about twice what chance gives; vision, the case and the relationship after the sale do not carry from one answer to the next, and the "
           "contact questions pull everyone to 'after the case'. For most decision-makers the gate is set by the question, not by the person; for the meeting-minded, "
           "the meeting is the lens on every vendor (new candidate PT93; PT50, PT33, PT38 robustness).")
    return res, inf


def r10():
    s = S("L20261224-10")
    res = (f"{s['patterns'][0]} patterns: {s['emerging'][0]} emerging ({s['emerging'][1]}), {s['candidate'][0]} candidate, {s['withdrawn'][0]} withdrawn. Status changes: "
           f"{s['status_changes'][1]}. Emerging on direction only: {s['emerging_direction_only'][0]} ({s['emerging_direction_only'][1]}). Cells: {s['cells_total'][0]} "
           f"({s['cells_total'][1]}); today {s['cells_today'][0]} ({s['cells_today'][1]}); patterns touched {s['patterns_touched_today'][0]}. Contrasts today: {s['contrasts_today'][1]}.")
    inf = ("No pattern changes status today; six new candidates. The day's weight is in its limits: the equivalence test turns four of the lab's sameness readings "
           "(PT02, PT57, PT76, PT28) into readings of 'no difference shown', geography again stops at the door (PT07, now at the case), and the shared distances PT84 "
           "met yesterday survive without built-in structure. Two new candidates point the same way from different vantages — vice presidents want the same meeting but "
           "get less of it (PT88 beside PT39), and some kinds of decision-maker are better served at every gate (PT92) — while the written answers say the customer "
           "climbs the value ladder only for the person who delivered (PT90).")
    return res, inf


RESULTS = {f"L20261224-{i:02d}": f for i, f in enumerate([r01, r02, r03, r04, r05, r06, r07, r08, r09, r10], start=1)}


def svgs(row):
    return [p.strip() for p in row.outputs.split(";") if p.strip().endswith(".svg")]


READING = [
    "- **Authority.** Scott's order of 2026-12-03 (stored lab prompt). `GOVERNANCE.md` on `main` is 1.3.0; the lane rules proposed in PR #62 and PR #66 are followed where they apply: validity engine, content as data, verdicts only from @Hokies92, nothing made canon. The lab's shape (10 analyses, `exploration/lab/`, branch `explore/lab-<date>`) follows Scott's order.",
    "- **Base.** Cut from `main` (`184f203`). The 2026-12-03 to -23 runs (PR #67–#87) are not merged, so the shared files are carried forward from the 2026-12-23 branch (`8d21293`): `exploration/lab/patterns.csv`, `method_candidates.csv`, `verdicts.csv` and `accepted/index.csv` on this branch contain everything from the earlier runs, updated. If the PRs are merged in order, this branch's versions supersede the earlier ones. Files read from the 2026-12-23 branch (patterns, meta-matrix, catalogue, and the Mantel pairs used by L20261224-07) are snapshotted unchanged in `inputs/` with their source commit and SHA-256 (`inputs/inputs_manifest.csv`).",
    "- **Verdicts.** PR #67–#87 have no comments, reviews or review comments from @Hokies92 (GitHub REST, checked this run). `verdicts.csv` and `accepted/index.csv` stay empty; no output is accepted yet, so no accepted output is an input today. Twenty-one runs (210 analyses) now wait for a verdict.",
    "- **Where to look (chosen today).** Leads named on 2026-12-23: PT39 read with a test fixed in advance (L20261224-01, on the valued side as a mirror; Q11 and Q13 had not been read for vice presidents); PT87 — where vice presidents sit in the decision (L20261224-06); PT84 with the built-in structure removed (L20261224-07); PT07 through the case (L20261224-02). New lines: an equivalence test of the lab's own sameness readings (L20261224-04), the vendor's persona key taken as the reference (identity, L20261224-03 — PT59 reads that this vantage has never found a limit), the means–end ladder split by team and person (L20261224-05), a partial order of the groups across the gates (L20261224-08) and the gate across one person's own answers (L20261224-09). PT86's contact roles stay an engine gap (proposal only).",
    "- **Changes made after seeing results (stated, exploratory).** L20261224-04: a lenient per-comparison equivalence count (no correction) was added beside the BH count after the first run, because BH across 3,705 comparisons is strict for an equivalence claim; nothing in the stated design changed. L20261224-08: an 'isolated' count (groups comparable with none) was added after the first run showed one group both maximal and minimal. L20261224-01 and -03: label and layout fixes only. The six new patterns (PT88–PT93) were written after seeing their results. No threshold, margin, item set, group set, null or pattern rule was changed after results.",
    "- **Standards carried from Scott's review of 2026-12-03:** differences between two items of one question count only beyond the worst-case standard error; no comparison of valued with received across different questions except as ranks across groups (CM04, ecological) or as mirrors; written answers beside structured ones are colour; pattern status by the rule fixed in advance, unchanged.",
    "- **Data.** Group-level shares from `04_analytics_library/outputs/T01/gate_profile.csv`; groups from `01_instrument_reconstruction/cohorts.csv` and `cohort_dimensions.csv`; wording from `question_map.csv`; scales from `response_scales.csv`; vendor terms from `asymmetry_lexicon.csv`; written answers and codes from `05_open_ended/codes.csv` and `coding_frame.csv`; registers and the engine's lists from `06_visualization/inventory/`; earlier lab outputs from `inputs/`. Counts are reconstructed as round(share × base). No respondent is given a role level or stakeholder type. The study date is not used.",
    "- **Integrity.** `sha256sum -c 00_source/MANIFEST.sha256` passes; every script re-runs byte-identical (`scripts/run_all.py`); the diff touches only `exploration/lab/`.",
]

NEXT = [
    "PT89 (sameness is silence): before any further 'no difference' reading is used as support, decide a margin with Scott. A margin fixed by Scott (e.g. ten points) would let the lab classify every earlier null cell as equivalent / inconclusive — a re-read of PT02, PT57, PT76 and PT28's cells with LM29.",
    "PT88 beside PT39: the vice president wants the same meeting but gets less of it. Read what vice presidents receive item by item against what they value most (Q8 'knows my business' beside Q11_3), as a mirror on separate panels — not a difference (R01).",
    "PT92 (better served for a few): repeat the partial order with the Access indicators added (Q3, Q4, Q5), to see whether the ranking that exists from the meeting to the case already holds at the door — PT77 reads that it does not.",
    "PT93 (the meeting travels): read the gate across answers for the respondents whose abstract answer names no single gate (80 of 289) — do they write their best and worst vendors at any gate in particular?",
    "PT90 (the value ladder only for the person who delivered): the contact-role field (P20261224-01) would say whether that person is an account manager or a salesperson — the fix/ branch for Scott is carried.",
    "Engine gaps carried: contact roles (P20261224-01); Q9, Q10, Q16, Q19 top-box fields (P20261224-02); CM04 with Q15; IT vice presidents below n = 25 (P20261224-03).",
]

RULE_PROPOSALS = [
    "**An equivalence margin for 'no difference' readings (for Scott; new).** L20261224-04 shows that at a ten-point margin the published bases almost never show two kinds of decision-maker to be alike. Proposal: a pattern that reads sameness ('largely the same', 'does not separate') may count a cell as SUPPORTS only if the cell shows equivalence within a margin Scott sets; otherwise the cell is ROBUSTNESS with the note 'not shown different'. Nothing changes until Scott merges a fix/ branch.",
    "**Cooling-off for same-run emergence (for Scott; carried).** A pattern can become emerging only from cells of an earlier run, or by Scott's verdict. (No pattern emerged today.)",
    "**Sibling patterns on the same answers (for Scott; carried).** PT92's supporting cell reads the same answers that support PT43, PT39 and PT07; under the proposal of 2026-12-23 it would count as robustness of those patterns rather than as a new pattern's support.",
    "**Register the contact role (for Scott; carried from 2026-12-08).** Add `05_open_ended/index/contact_roles.csv` as a data-register field so IS05 (paired best / worst) and MK02 can run on it.",
    "**Carried from earlier runs.** Link vendor views by lexicon id; merge PT73 into PT01; breadth of an evidence cell and whether a broad cell (e.g. 'Q2–Q20') blocks later support on each question (applied conservatively today: L20261224-02's Q17 and Q18 cells are robustness for PT02); same-day robustness; __topbox fields for Q9, Q10, Q16, Q19; NODF as a register method; Fréchet bounds as a standard output; one-sided nulls on networks; subsample null as the default; an emerging pattern needing at least one tested cell (PT15, PT79 still direction only).",
    "**Two new method candidates today: LM29 two one-sided tests for equivalence** (L20261224-04) **and LM30 Hasse diagram technique** (L20261224-08), each with citation and testable prerequisites in `method_candidates.csv`. LM04, LM16 and LM28 used again unchanged; the other five analyses use register methods (IS03, IS04, MK02 on the means–end layer, BY02 on S6 for the first time, NS03 on the gate layer for the first time). Three proposals not run (contact roles not registered; no top-box fields for Q10 and Q16; IT vice presidents below n = 25).",
]

# ---------------------------------------------------------------- report.md
def report():
    runs = A[A.status == "run"]
    L = [f"# Analysis lab — {DATE}", "",
         "Daily analysis lab, twenty-second run. Exploration only: nothing here is canon, and nothing here is a finding until Scott accepts it.", ""]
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
    L += ["## Patterns", "", "Method LM04 (meta-matrix; `outputs/L20261224-10_meta_matrix.csv` holds every evidence cell, earlier and new). A pattern is EMERGING "
          "only when supporting outputs come from at least two vantage points or lines of demarcation and rest on at least two different source questions; a "
          "cell that reads answers already behind the pattern is robustness and does not count; written answers beside structured ones are colour and never "
          "count. 'Tested' (reported, not used for status): whether any supporting or robustness cell rests on a corrected test or a worst-case bound. "
          "Statements are INFERRED.", "",
          "| Pattern | Status (previous) | Tested | Statement (INFERRED) | Supporting | Robustness today | Contrasts / limits | Why this status |", "|---|---|---|---|---|---|---|---|"]
    M = pd.read_csv(lc.OUT / "L20261224-10_meta_matrix.csv", keep_default_na=False)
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
    s9 = S("L20261224-10")
    H = ["<!DOCTYPE html>", '<html lang="en">', "<head>", '<meta charset="utf-8">', '<meta name="viewport" content="width=device-width, initial-scale=1">',
         f"<title>Decision Maker Study lab — {DATE}</title>",
         '<meta name="claude:search" content="A daily research notebook page for a survey of 319 business decision-makers about their experience with vendors and salespeople. '
         'Each section shows one analysis: a question, a chart, the result, a labelled interpretation and its limits, followed by a tally of patterns that recur across runs. '
         'Reads like a lab report or a set of research plates.">',
         '<meta name="claude:viewport-fit-sides" content="cover">',
         '<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600&family=Space+Grotesk:wght@700&display=swap" rel="stylesheet">',
         f"<style>{CSS}</style>", "</head>", "<body>"]
    H += ['<header class="band head"><div class="wrap">', f"<h1>Analysis lab — <span style=\"white-space:nowrap\">{DATE}</span></h1>",
          "<p>Ten analyses of what 319 decision-makers report, each from a different vantage point. Today the lab tests its own readings of sameness — when kinds of "
          "decision-maker answer 'the same', is that shown or only not disproved? — and follows the vice president: what they value in a meeting, and where they sit in the "
          "decision. It takes the vendor's persona key as the reference on the help that turns a vision into a plan, rotates geography through the business case, and "
          "asks when decision-makers say why a vendor mattered. Holistic views: the segment distances with built-in structure removed, a partial order of who is better "
          "served at every gate, whether the gate a person writes about travels across their own answers, and the pattern matrix. "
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
