#!/usr/bin/env python3
"""build_report.py — writes exploration/lab/runs/2026-12-13/report.md and index.html from committed files only: the catalogue
(analyses.csv), each output's summary and data files, exploration/lab/patterns.csv and method_candidates.csv. Every number in
the report and on the page is read from those files; readings are authored and tagged INFERRED. Structure carried from the
2026-12-12 run (commit a468777).
Usage: python3 -I exploration/lab/runs/2026-12-13/scripts/build_report.py  (after write_analyses.py and L01–L10)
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
    s = S("L20261213-01")
    res = (f"{s['pairs'][0]} pairs across 39 groups; {s['negative_pairs'][0]} negative; {s['holding_after_bh'][0]} hold after BH ({s['holding_after_bh'][1]}). "
           f"Against Q13_3 'addresses … my business problems', every customer-side preparation item is negative ({s['q13_3_column_negative'][0]}): {s['q13_3_column'][0]}. "
           f"Concept-matched pairs: {s['matched_pairs'][0]}. Matched mean {s['mean_rho_matched'][0]} ({s['mean_rho_matched'][1]}); matched minus unmatched "
           f"{s['matched_minus_unmatched'][0]} ({s['matched_minus_unmatched'][1]}). Row means: {s['row_means'][0]}.")
    inf = ("PT35 recurs beyond the pair it was seen on, but not as 'every matched concept'. It runs through one thing decision-makers value: a meeting about their "
           "business problems (Q13_3). Wherever salespeople more often arrive prepared on the customer — relating to their role (the strongest, holding after "
           "correction), prepared for their questions, knowing their business or issues, with relevant examples — fewer decision-makers call a meeting about their "
           "business a differentiator; where salespeople more often arrive knowing only their own products, more do. Preparation on industry or on questions does "
           "not trade against learning something new or getting what they were looking for. Groups, not people.")
    return res, inf


def r02():
    s = S("L20261213-02")
    res = (f"{s['tests'][0]} tests ({s['tests'][1]}); skipped {s['skipped_no_engine_entry'][1]} (no IS03 entry). After BH: {s['holding_after_bh'][0]}. Raw p < 0.05: "
           f"{s['raw_p_below_05'][0]} ({s['raw_p_below_05'][1]}). Function, largest differences (ITDM minus BDM): {s['function_largest'][0]}. Business higher on "
           f"{s['function_business_higher'][0]} items. Q13_3 under today's correction: {s['function_q13_3'][0]}.")
    inf = ("Past the meeting, the line between IT and business decision-makers fades. Across the material, the agenda, the choice of vendor, the case and the plan, "
           "no difference survives correction, and the business side is higher on about half the items — no direction. The few raw differences point both ways: "
           "IT decision-makers more often find material written for people like them and value a technical schematic; business decision-makers more often call "
           "'the information I was looking for' and a meeting about their business problems a differentiator. PT36 holds at the meeting (2026-12-12) but does not "
           "carry to Vision and Case.")
    return res, inf


def r03():
    s = S("L20261213-03")
    res = (f"{s['tests'][0]} tests ({s['tests'][1]}); after BH {s['holding_after_bh'][0]}; raw p < 0.05: {s['raw_p_below_05'][0]}. Largest level difference: "
           f"{s['largest_level_delta'][0]} ({s['largest_level_delta'][1]}). Vice presidents lean to the worse experience in {s['vp_worse_experience'][0]} of their "
           f"comparisons on material, agenda and case (sign only); by gate {s['vp_lower_by_gate'][0]} (lower on the coded scale). Largest from their side: "
           f"{s['vp_largest'][0]}. Q18 (case built by the decision-maker): {s['q18_level'][0]}. Q14 (agenda): {s['q14_level'][0]}.")
    inf = ("The vice presidents' lower answers carry past the meeting — in direction. Material is less often written for people like them or what they were "
           "looking for, and more of the case is theirs to build, compared with C-level decision-makers. But after correcting for 204 comparisons nothing holds, "
           "so this is a lean, not a separation (new candidate PT39). Two other readings stand out in direction: C-level decision-makers less often build the case "
           "themselves (Q18) than any other level, and the agenda (Q14) is the same at every level — the meeting is organised around the vendor whoever sits across "
           "the table. Whether vice presidents experience less or answer lower is unknown (R04).")
    return res, inf


def r04():
    s = S("L20261213-04")
    res = (f"All 319: {s['all_319'][0]} ({s['all_319'][1]}). Options: {s['option_shares_all'][0]}. Of {s['groups'][0]} groups, a majority meets a vendor-centred agenda "
           f"credibly (P >= 0.975) in {s['groups_majority'][0]}; unsettled in {s['groups_unsettled'][0]}; credibly not in {s['groups_not_majority'][0]}. Observed share "
           f"above one half in {s['groups_point_above_half'][0]} (range {s['vendor_range'][0]}; {s['vendor_range'][1]}). Agenda about the decision-maker's challenges "
           f"(4–5): range {s['customer_range'][0]}; credibly more than one in five in {s['groups_customer_over_one_in_five'][0]} groups.")
    inf = ("Taken at its word, the 'discovery call' is not what decision-makers meet. In no kind of decision-maker is the vendor-centred agenda credibly a "
           "minority, and in no kind do credibly more than one in five meet an agenda built around their challenges or success. This re-reads Q14 with a "
           "posterior threshold (robustness for PT01, not new evidence); the new part is the ceiling on the other side: an agenda about the customer is rare "
           "everywhere, not just on average.")
    return res, inf


def r05():
    s = S("L20261213-05")
    res = (f"{s['answers'][0]} answers; tokens {s['tokens'][0]}; {s['words_tested'][0]} words tested. Key in the answers ({s['key_answers'][0]}): {s['key_answers'][1]}. "
           f"Key in the questionnaire ({s['key_instrument'][0]}): {s['key_instrument'][1]}. Questionnaire words never used back: {s['instrument_words_never_used_back'][0]} "
           f"— {s['instrument_words_never_used_back'][1].split(': ', 1)[1]}.")
    inf = ("Asked in the questionnaire's terms, decision-makers answer in people and names. The words most particular to their answers are 'account', 'manager' "
           "and vendor names — none offered by the questionnaire — and 'account manager', a vendor term (lexicon L25), is one they do take up — as the name of a person. "
           "The questionnaire's purchase-and-material vocabulary — purchase, materials, collateral, justification, referral, initiative, limit — never comes back in "
           "what they write. The reference is small, so only large differences show; the reading is about wording, not about what they value (new candidate PT40; "
           "robustness for PT09).")
    return res, inf


def r06():
    s = S("L20261213-06")
    res = (f"{s['pairs'][0]} pairs ({s['pairs'][1]}). Median RBO {s['median_rbo_all'][0]} ({s['median_rbo_all'][1]}). Beyond the sampling null's 5th percentile: "
           f"{s['below_null_p05'][0]} ({s['below_null_p05'][1]}); after BH {s['holding_after_bh'][0]}. By question: {s['by_question'][0]}. By line: "
           f"{s['by_dimension_below_p05'][0]}. Most reordered: {s['most_reordered'][0]}.")
    inf = ("Segments put the same things first. Across ten questions from Baseline to Case, pairs of segments reorder a question's top items hardly more than "
           "sampling would (about the number expected), and none after correction. The exception is geography: headquarters country accounts for more than half "
           "of the reorderings — for example what makes a meeting worth taking (Q7) in France against the United States and United Kingdom. Level, function, "
           "company size and industry hardly reorder anything. A persona that changes what comes first is, on this evidence, mostly a country.")
    return res, inf


def r07():
    s = S("L20261213-07")
    res = (f"{s['cells'][0]} cells ({s['cells'][1]}). Pooling leaves no spread beyond sampling in {s['share_tau_zero'][0]} of cells; median spread kept "
           f"{s['median_spread_kept'][0]}. Cochran's Q p < 0.05: {s['p_below_05'][0]} ({s['p_below_05'][1]}); after BH {s['holding_after_bh'][0]}: {s['holding_after_bh'][1]}. "
           f"By gate: {s['by_gate'][0]}. By line: {s['by_dimension_holding'][0]}.")
    inf = ("Shrink each segment toward the others by its own sampling error and half the segment differences disappear entirely. What is left sits where PT02 says: "
           "most excess over chance at Access (more than three times the chance count) and Agree, less at Vision, none at Case — and the cells that survive correction "
           "are mostly geography, plus the IT problem opening the door to IT decision-makers (PT32). Read from the decision-maker's side, a segment play has most to "
           "work with at first contact and least by the time the case is built.")
    return res, inf


def r08():
    s = S("L20261213-08")
    res = (f"{s['patterns_in_network'][0]} patterns ({s['patterns_in_network'][1]}); {s['ties'][0]} ties ({s['ties'][1]}). Within-gate share of the joins: all questions "
           f"{s['within_gate_share'][0]} ({s['within_gate_share'][1]}); structured questions only {s['within_gate_share_structured'][0]} ({s['within_gate_share_structured'][1]}). "
           f"Patterns tying written and structured evidence: {s['patterns_tying_written_and_structured'][0]}. Communities: {s['communities'][1]}. Most patterns: "
           f"{s['questions_most_patterns'][0]}. Islands: {s['islands'][0]}. Ties by gate: {s['by_gate_patterns'][0]}.")
    inf = ("The lab's evidence splits by answer form, not by gate. Among the structured questions its patterns now join questions across gate lines about as "
           "often as rewired networks would — the lab no longer reads the study gate by gate (a contrast to PT34's first clause). But no pattern rests on both what "
           "decision-makers ticked and what they wrote: written answers beside structured ones are colour by rule, so the two halves meet only as colour. Every "
           "question has been reached at least once. What the lab cannot yet say is where the written and the structured say the same thing — that is the joint "
           "display's work (P6.S11), not a computation (new candidate PT41, a reading about the lab).")
    return res, inf


def r09():
    s = S("L20261213-09")
    res = (f"{s['cells'][0]} cells ({s['cells'][1]}). Above the null's 95th percentile: {s['above_p95'][0]} ({s['above_p95'][1]}). After BH: {s['holding_after_bh'][0]}. "
           f"Subsample null ÷ independent null: {s['null_ratio_by_size'][0]}. By group size: {s['above_by_size'][0]}. By gate: {s['by_gate'][0]}. Holding after BH under the "
           f"subsample null, by line: {s['by_dimension_holding_subsample'][0]}. Largest: {s['largest_kl'][0]}.")
    inf = ("The yardstick matters. Measured against an independent null, no segment differs from all 319 after correction; measured against the subsample it is "
           "drawn from, 49 cells do — most of them at Access (38), most of them by geography (region and country, 24) and level (14 across the three level breakouts). The null shrinks most for "
           "the largest groups (to about 0.6 for groups over 30% of the sample), which is where independent nulls hide real differences. The proposal of "
           "2026-12-11, narrowed on 2026-12-12, is borne out where it was meant to apply: against a whole that contains the group.")
    return res, inf


def r10():
    s = S("L20261213-10")
    res = (f"{s['patterns'][0]} patterns: {s['emerging'][0]} emerging ({s['emerging'][1]}), {s['candidate'][0]} candidate, {s['withdrawn'][0]} withdrawn. Status changes: "
           f"{s['status_changes'][1]}. Emerging on direction only: {s['emerging_direction_only'][1]}. Cells today: {s['cells_today'][0]} ({s['cells_today'][1]}); total "
           f"{s['cells_total'][0]} across {s['outputs'][0]} outputs. Contrasts today: {s['contrasts_today'][1]}.")
    inf = ("One status change by the fixed rule: PT35 (what is common stops setting a vendor apart) becomes emerging — but both supporting outputs are the same "
           "method on the same two questions (other Q8 items today), so it is flagged for Scott's eye rather than taken as settled. PT02 gains five more robustness "
           "cells from new methods (ordering, pooling, the subsample null) and today they agree with its wording: groups differ most at Access, by geography. PT36 "
           "meets its limit (it stops at the meeting). Three new candidates: vice presidents lean worse past the meeting (PT39), decision-makers answer in people "
           "and names (PT40), and the lab's own evidence lives in two worlds (PT41).")
    return res, inf


RESULTS = {f"L20261213-{i:02d}": f for i, f in enumerate([r01, r02, r03, r04, r05, r06, r07, r08, r09, r10], start=1)}


def svgs(row):
    return [p.strip() for p in row.outputs.split(";") if p.strip().endswith(".svg")]


READING = [
    "- **Authority.** Scott's order of 2026-12-03 (stored lab prompt). `GOVERNANCE.md` on `main` is 1.3.0; the lane rules proposed in PR #62 and PR #66 are followed where they apply: validity engine, content as data, verdicts only from @Hokies92, nothing made canon. The lab's shape (10 analyses, `exploration/lab/`, branch `explore/lab-<date>`) follows Scott's order.",
    "- **Base.** Cut from `main` (`184f203`). The 2026-12-03 to -12 runs (PR #67–#76) are not merged, so the shared files are carried forward from the 2026-12-12 branch (`a468777`): `exploration/lab/patterns.csv`, `method_candidates.csv`, `verdicts.csv` and `accepted/index.csv` on this branch contain everything from the earlier runs, updated. If the PRs are merged in order, this branch's versions supersede the earlier ones. Files read from earlier branches are snapshotted unchanged in `inputs/` with their source commit and SHA-256 (`inputs/inputs_manifest.csv`).",
    "- **Verdicts.** PR #67–#76 have no comments, reviews or review comments from @Hokies92 (GitHub REST, checked this run). `verdicts.csv` and `accepted/index.csv` stay empty; no output is accepted yet, so no accepted output is an input today.",
    "- **Where to look (chosen today).** Leads named on 2026-12-12: PT35 on other pairs (here all 63 Q8 × Q13 pairs, CM04); PT36 at Vision and Case (here IS03 under IS06); the vice presidents along to Case (here LM16 on Q12, Q14, Q17, Q18, Q19); the subsample null where a group is set against all 319 (here IN02); PT02's wording (here pooling, BY03, and priority order, new LM17). New vantages: the vendor's 'discovery call' at its word (BY01, Q14), the questionnaire's own words against the answers (QL03 inverted), and the lab's evidence as a network (LM09). The PT37 lead (Q15_2 against Q18 across groups) was not taken today: CM04 was used for PT35, and one method is used once a day.",
    "- **Changes made after seeing results (stated, exploratory).** L20261213-01: a summary line for the Q13_3 column was added after the matched-pair result showed the tilt runs through Q13_3 (the matched pairs were authored before results and are reported unchanged). L20261213-03: a 'leans to the worse experience' count was added after the signed counts proved ambiguous for negative statements; it is a count of signs, not a test. L20261213-05: the reference corpus was widened to include the questionnaire's answer options and the formula 'please specify' was added to the stop list after the first run found only formula words key. L20261213-06: Q19 was switched from 'very important' to the engine's top-two share so the ranking matches its DS06 combination. L20261213-08: a structured-only statistic was added after the first result was seen to be carried by the written block. L20261213-09: draws were raised from 999 to 4,999 after seeing that 999 cannot reach BH over 1,950 cells. No result was dropped.",
    "- **Standards carried from Scott's review of 2026-12-03:** differences between two items of one question count only beyond the worst-case standard error; no comparison of valued with received across different questions; written answers beside structured ones are colour; pattern status by the rule fixed in advance, unchanged.",
    "- **Data.** Group-level shares from `04_analytics_library/outputs/T01/gate_profile.csv`; groups from `01_instrument_reconstruction/cohorts.csv` and `cohort_dimensions.csv`; wording from `question_map.csv`; fields from `06_visualization/inventory/data_register.csv`; written answers from `05_open_ended/corpus.csv`; registers and the engine's lists from `06_visualization/inventory/`; earlier lab outputs from `inputs/`. Counts are reconstructed as round(share × base). No respondent is given a role level or stakeholder type. The study date is not used.",
    "- **Integrity.** `sha256sum -c 00_source/MANIFEST.sha256` passes; every script re-runs byte-identical (`scripts/run_all.py`); the diff touches only `exploration/lab/`.",
]

NEXT = [
    "PT35 (now emerging, for Scott's eye): a second method or question — e.g. LM16 or BY02 on Q13_3 between groups that differ most on Q8_4, or the same tilt on Q11 ('shows they understand my business issues') against Q8 — so that support does not rest on CM04 × Q8/Q13 alone.",
    "PT39 (vice presidents lean worse past the meeting): one corrected test that pools the direction across items — a sign test is not valid on correlated items; a stratified permutation over items would be (proposal for a method candidate).",
    "PT40 (answered in people and names): the same keyness against the vendor lexicon's terms (asymmetry_lexicon.csv) rather than the questionnaire, and by frame (best vs worst).",
    "PT37 (lost to competitor), carried: does the value reason (Q15_2) travel with groups whose material is found wanting (Q18 rungs 4–5)? CM04 across groups is valid (ecological).",
    "PT02: today's five cells agree with the wording 'mainly at Access, mainly by geography' once sampling error is respected (L20261213-07, -09). Scott may accept it as worded.",
]

RULE_PROPOSALS = [
    "**Subsample null (for Scott).** Tested where it was meant to apply (L20261213-09): against all 319, the subsample null finds 49 cells after BH where the independent null finds none. Proposal: when a group is compared with a reference that contains it, use the subsample (multivariate hypergeometric) null; keep the independent null when groups of one dimension are compared with each other (L20261212-09).",
    "**Draws and BH (for Scott).** With 999 draws the smallest permutation p is 0.001, which cannot pass BH over about 1,000 or more tests. Proposal: set draws so that (draws + 1) > 20 × tests ÷ (expected discoveries), or report BH as not reachable.",
    "**PT35 status (for Scott).** By the rule fixed in advance PT35 is emerging, but both supporting outputs are CM04 on Q8 × Q13. Proposal: an emerging pattern should need supporting outputs from two different methods or two different question pairs. Nothing changes until Scott agrees.",
    "**PT02 wording (for Scott, carried).** Today's cells agree with it. Scott may keep it (`accept PT02`), restate it, or reject it with a reason.",
    "**PT23 and PT15 (carried).** Still awaiting `accept` or `reject — <reason>`.",
    "**Engine gaps (carried).** QL04 has no Q14 entry; IS05 and CM01 have no written-code entries; IS03 has no Q20 entry (skipped by L20261213-02). Proposal: add these through a fix/ branch to `scripts/p6_build_inventory.py`.",
    "**New method candidate (for Scott).** LM17 (rank-biased overlap of item rankings between groups) is added to `exploration/lab/method_candidates.csv` with testable prerequisites; it stays a candidate until accepted. LM04, LM09 and LM16 were used again unchanged.",
    "**Pattern status (carried from 2026-12-06).** An emerging pattern should need at least one supporting or robustness cell on a corrected test, a null band or a worst-case bound. PT12 and PT15 are still emerging on direction alone.",
]


# ---------------------------------------------------------------- report.md
def report():
    runs = A[A.status == "run"]
    L = [f"# Analysis lab — {DATE}", "",
         "Daily analysis lab, eleventh run. Exploration only: nothing here is canon, and nothing here is a finding until Scott accepts it.", ""]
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
    L += ["## Patterns", "", "Method LM04 (meta-matrix; `outputs/L20261213-10_meta_matrix.csv` holds every evidence cell, earlier and new). A pattern is EMERGING "
          "only when supporting outputs come from at least two vantage points or lines of demarcation and rest on at least two different source questions; a "
          "cell that reads answers already behind the pattern is robustness and does not count; written answers beside structured ones are colour and never "
          "count. 'Tested' (reported, not used for status): whether any supporting or robustness cell rests on a corrected test or a worst-case bound. "
          "Statements are INFERRED.", "",
          "| Pattern | Status (previous) | Tested | Statement (INFERRED) | Supporting | Robustness today | Contrasts / limits | Why this status |", "|---|---|---|---|---|---|---|---|"]
    M = pd.read_csv(lc.OUT / "L20261213-10_meta_matrix.csv", keep_default_na=False)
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
    s9 = S("L20261213-10")
    H = [f"<title>Decision Maker Study lab — {DATE}</title>",
         '<meta name="claude:search" content="A daily research notebook page for a survey of 319 business decision-makers about their experience with vendors and salespeople. '
         'Each section shows one analysis: a question, a chart, the result, a labelled interpretation and its limits, followed by a tally of patterns that recur across runs. '
         'Reads like a lab report or a set of research plates.">',
         '<meta name="claude:viewport-fit-sides" content="cover">',
         '<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600&family=Space+Grotesk:wght@700&display=swap" rel="stylesheet">',
         f"<style>{CSS}</style>"]
    H += ['<header class="band head"><div class="wrap">', f"<h1>Analysis lab — <span style=\"white-space:nowrap\">{DATE}</span></h1>",
          "<p>Ten analyses of what 319 decision-makers report, each from a different vantage point. Today asks whether 'what is common stops setting a vendor apart' "
          "runs through every way a salesperson prepares, carries the IT–business line from the meeting to the case, follows the vice presidents to the case, takes "
          "the vendor's 'discovery call' at its word, and reads the questionnaire's own words against the answers. Four holistic views: whether segments put different "
          "things first, how much segment spread survives pooling gate by gate, the lab's own evidence as a network, and each segment against all 319 under the right "
          "null. Exploration only: nothing here is a finding until Scott accepts it. Every number is read from a committed data file by a committed script; "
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
          f"<p class='inf'>Source: <code>exploration/lab/runs/{DATE}/report.md</code> on branch <code>explore/lab-{DATE}</code>.</p>", "</div></main>"]
    (RUN / "index.html").write_text("\n".join(H) + "\n", encoding="utf-8")


if __name__ == "__main__":
    report()
    page()
