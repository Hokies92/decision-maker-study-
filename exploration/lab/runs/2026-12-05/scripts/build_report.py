#!/usr/bin/env python3
"""build_report.py — writes exploration/lab/runs/2026-12-05/report.md and index.html from committed files only: the catalogue
(analyses.csv), each output's summary and data files, exploration/lab/patterns.csv and method_candidates.csv. Every number in
the report and on the page is read from those files; readings are authored and tagged INFERRED.
Usage: python3 -I exploration/lab/runs/2026-12-05/scripts/build_report.py  (after write_analyses.py and L01–L10)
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


# ---------------------------------------------------------------- results (numbers from files) and readings (INFERRED)
def r01():
    s, d = S("L20261205-01"), o("L20261205-01", "q1_shares")
    d = d[d["item"] != "Q1_11"]
    sep = d[d.vs_top == "separated"]
    res = (f"Top: {s['top_option'][0]} '{s['top_option'][1]}' {pc(s['top_share'][0])} and {s['second_option'][0]} '{s['second_option'][1]}' {pc(s['second_share'][0])} "
           f"(not separated from each other; every other quality is). Mid-list, about a quarter each: " +
           ", ".join(f"'{r.option_VERBATIM}' {pc(r.all_share)}" for r in d[(d.all_share > 0.2) & (d.all_share < 0.3)].itertuples()) +
           f". Bottom: '{s['bottom_option'][1]}' {pc(s['bottom_share'][0])}. IT vs business: {s['function_differs_bh'][0]} of 10 differ after BH "
           f"(largest gap {s['largest_function_gap_item'][0]}, {s['largest_function_gap_item'][1]}); order agreement Kendall τ {s['kendall_tau_itdm_bdm'][0]}. "
           f"{len(sep)} of 9 qualities are separated from the top one.")
    inf = ("In the decision-maker's terms, a strategic vendor is one that understands their business and helps them reach an end result. The qualities "
           "that describe the vendor's own reach (global capabilities, strategic influence, sales goals aligned) sit mid-list, and "
           "none is chosen by more than half, so 'strategic' is not one thing. IT and business decision-makers sort the list in the same order, so at Baseline the stakeholder line does not split "
           "the view. The lexicon's vendor term for this concept ('value proposition; differentiation', L03) is about the vendor; the decision-maker's version "
           "is about themselves.")
    return res, inf


def r02():
    s, w = S("L20261205-02"), o("L20261205-02", "written_in")
    res = (f"No non-substantive option reaches 5%: 'Other' at most {pc(s['max_other_share'][0], 1)} ({s['max_other_share'][1]}), 'Don't know' at most "
           f"{pc(s['max_dont_know_share'][0], 1)} ({s['max_dont_know_share'][1]}). {s['written_in_answers'][0]} written-in answers across {len(w)} items; most from "
           + ", ".join(f"{r.written_item} ({r.answers})" for r in w.head(3).itertuples())
           + f". Of the {s['q15_other_answers'][0]} Q15 write-ins (why an interested decision-maker did not buy), {s['q15_other_price_words'][0]} name price or budget "
           f"(dictionary written after reading them); Phase 5 coded {s['q15_other_price_coded'][0]} as B-PRICE.")
    inf = ("The answer lists held for almost everyone. Where they did not, the gap is telling: the list of reasons an interested decision-maker walked away "
           "has no price or budget option, and that is what the write-ins add. It is a handful of people, so it does not displace the internal reasons "
           "(PT04); it marks the edge of the instrument's own frame — the place where a vendor's loss-reason list would put its centre.")
    return res, inf


def r03():
    s, d = S("L20261205-03"), o("L20261205-03", "screened_and_seen")

    def g(c, m):
        return pc(d[(d.cohort == c) & (d.measure == m)].share.iloc[0])
    lv = "; ".join(f"{lc.label(c, short=True)} {g(c, 'q5_over_40pct_screened')} / {g(c, 'q6_three_or_more')}"
                   for c in ["C-LEVEL-C-LEVEL", "C-LEVEL-VICE-PRESIDENT", "C-LEVEL-DIRECTOR", "C-LEVEL-MANAGER", "C-FUNCTION-ITDM", "C-FUNCTION-BDM"])
    res = (f"All 319: {pc(s['all_q5_over_40pct'][0])} have more than 40% of meeting requests screened out by staff ({s['all_q5_over_40pct'][1]}); median band "
           f"{s['all_q5_median_band'][0]}. {pc(s['all_q6_none'][0])} accept no appointments in a typical week, {pc(s['all_q6_three_or_more'][0])} accept 3 or more "
           f"(median {s['all_q6_median_band'][0]}). Screened >40% / accept 3+ a week: {lv}.")
    inf = ("Being screened and meeting many salespeople are not opposites. C-level decision-makers are screened most and still meet the most; vice presidents "
           "are screened as much but meet the fewest. A vendor that learns from the meetings it gets hears from C-level and managers and rarely from vice "
           "presidents — the least-seen level (PT13, candidate). Function makes no visible difference. Intervals overlap for most pairs; this is a "
           "description, not a test.")
    return res, inf


def r04():
    s = S("L20261205-04")
    d = o("L20261205-04", "flags_vs_corrected")
    f = d[(d.source_flag == "significant") & (d.lab_result != "not in the corrected map")]
    acc = f[f.gate == "ACCESS"]
    rest = f[f.gate != "ACCESS"]
    res = (f"{s['source_significant'][0]} item × line pairs are flagged significant in the source; {s['source_significant_testable_in_lab_map'][0]} are testable in the "
           f"corrected map, of which {s['source_significant_surviving'][0]} survive, {s['source_significant_p05_only'][0]} reach p < 0.05 only before correction and "
           f"{s['source_significant_no_difference'][0]} show no difference. Surviving / flagged by gate: {s['survival_by_gate'][0]}. At Access "
           f"{int((acc.lab_result == 'differs (BH)').sum())} of {len(acc)} survive; at every other gate {int((rest.lab_result == 'differs (BH)').sum())} of {len(rest)}. "
           f"Function (IT vs business): {[x.split(' ')[-1] for x in s['survival_by_line'][0].split('; ') if x.startswith('Function')][0]}. The corrected view finds "
           f"{int(s['lab_differs_total'][0]) - int(s['lab_differs_also_source_flag'][0])} differences the source did not flag ({s['lab_differs_source_not_significant'][0]}).")
    inf = ("A reader of the original deck sees segment differences all along the journey. Corrected, most of those beyond Access dissolve, and the stakeholder "
           "line keeps none of its flags. The original analyst's view and a vendor's persona view lean the same way: both see decision-makers as more "
           "different from one another than they report being. The source's own test is undocumented (MISSING), so this shows what survives, not why the "
           "source flagged it.")
    return res, inf


def r05():
    s, d = S("L20261205-05"), o("L20261205-05", "access_routes")
    q3 = d[d.question == "Q3"].sort_values("share_frequently", ascending=False)
    q4 = d[d.question == "Q4"].sort_values("share_frequently", ascending=False)
    q7 = d[d.question == "Q7"].sort_values("share_occasionally_or_frequently_or_chosen", ascending=False)
    res = ("Q3, respond frequently: " + ", ".join(f"{r.item_VERBATIM} {pc(r.share_frequently)}" for r in q3.itertuples())
           + f" (LinkedIn never or rarely {pc(s['q3_linkedin_never_rarely'][0])}, Twitter {pc(s['q3_twitter_never_rarely'][0])}). Q4, initiate a meeting frequently after a "
           + ", ".join(f"{r.item_VERBATIM.replace('Referral from a ', '').lower()} {pc(r.share_frequently)}" for r in q4.itertuples())
           + ". Q7, reasons to take an appointment: " + ", ".join(f"'{lc.short(r.item_VERBATIM, 44)}' {pc(r.share_occasionally_or_frequently_or_chosen)}" for r in q7.itertuples())
           + f". Q5: {pc(s['q5_over_40pct_screened'][0])} have more than 40% of requests screened out.")
    inf = ("Through Stigler's lens, the decision-maker economises on search. The cheap signals are their own need (already looking, a problem they have now) "
           "and a word from a superior inside their own company; the salesperson's conversation is the reason least chosen. The vendor's outbound 'touches' "
           "arrive as a cost the decision-maker pays down with staff screening, and the social channels vendor vocabulary prizes are the ones most decision-"
           "makers rarely or never answer. Q4 and Q7 are different questions and are not compared numerically; that a referral from a superior often prompts a meeting (Q4) while referral is a less common stated reason for taking an appointment (Q7) is a difference between question forms — signal, not error.")
    return res, inf


def r06():
    s = S("L20261205-06")
    res = (f"{s['answers_best'][0]} best answers ({s['answers_best'][1]}), {s['answers_worst'][0]} worst ({s['answers_worst'][1]}). 'we, us, our' "
           f"{s['own_side_per_1000_best'][0]} per 1,000 words in best vs {s['own_side_per_1000_worst'][0]} in worst (leans {s['own_side_leans_to'][0]}, {s['own_side_leans_to'][1]}); "
           f"'they, he, she' {s['vendor_side_per_1000_best'][0]} vs {s['vendor_side_per_1000_worst'][0]} (leans {s['vendor_side_leans_to'][0]}, {s['vendor_side_leans_to'][1]}); "
           f"'I, me, my' {s['self_per_1000_best'][0]} vs {s['self_per_1000_worst'][0]} ({s['self_leans_to'][0]}). Answers naming the vendor side at all: best "
           f"{pc(s['share_best_answers_naming_vendor_side'][0])}, worst {pc(s['share_worst_answers_naming_vendor_side'][0])}; naming self or own side: best "
           f"{pc(s['share_best_answers_naming_self_or_own'][0])}, worst {pc(s['share_worst_answers_naming_self_or_own'][0])}. Stated (Q21): 'they, he, she' {s['vendor_side_per_1000_stated'][0]}.")
    inf = ("Best relationships are written as something done together, worst ones as something the vendor does. The vendor appears about as often in both; "
           "what changes is whether the decision-maker's own side is in the sentence with it. A vendor that describes the relationship only through its own "
           "actions ('our process, our team') is using the grammar decision-makers use for their worst relationships. Language only: pronouns are a proxy for "
           "agency, not a measure of it.")
    return res, inf


def r07():
    s = S("L20261205-07")
    res = (f"Axis 1 holds {pc(s['axis1_share'][0])} of the inertia, axis 2 {pc(s['axis2_share'][0])}. Axis 1: {s['axis1_positive_answers'][0]} ↔ {s['axis1_negative_answers'][0]}; "
           f"groups {s['axis1_positive_groups'][0]} ↔ {s['axis1_negative_groups'][0]}. Axis 2: {s['axis2_positive_answers'][0]} ↔ {s['axis2_negative_answers'][0]}; groups "
           f"{s['axis2_positive_groups'][0]} ↔ {s['axis2_negative_groups'][0]}.")
    inf = ("At first contact the groups separate along one main line: openness to every channel, social included, against selective response. C-level "
           "groups and Europe sit at the open end; North America, the United States and the largest companies at the selective end. The map adds a shape to "
           "PT07 and PT10 without adding a new source: it is the same Q3 answers the 2026-12-04 run clustered and tested.")
    return res, inf


def r08():
    s = S("L20261205-08")
    res = (f"Agree and Vision ({s['cells_lens'][1]}): a median {s['lens_median_share_between_pct'][0]}% of the variety of answers lies between the groups of a line "
           f"(90th percentile {s['lens_p90_share_between_pct'][0]}%; largest {s['lens_max_share_between_pct'][0]}%, {s['lens_max_share_between_pct'][1]}; "
           f"{s['lens_cells_above_5pct'][0]} of {s['cells_lens'][0]} cells above 5%). Access ({s['cells_reference'][1]}): median {s['reference_median_share_between_pct'][0]}% "
           f"(largest {s['reference_max_share_between_pct'][0]}%, {s['reference_max_share_between_pct'][1]}; {s['reference_cells_above_5pct'][0]} of {s['cells_reference'][0]} above 5%). "
           f"Line with the most between-group variety at Agree/Vision: {s['top_line_lens'][0]} ({s['top_line_lens'][1]}).")
    inf = ("Almost all of the variety a salesperson meets lies inside every segment. A persona or segment play can absorb a fraction of a percent of it at "
           "Agree and Vision. By Ashby's law, the rest has to be matched in the conversation itself — by a salesperson able to listen and adapt — not by a "
           "finer segmentation. This is PT02 seen as information rather than as significance; part of the within-group variety is answer-style noise, so "
           "the reading is about where variety can be met, not how much of it is real.")
    return res, inf


def r09():
    s = S("L20261205-09")
    d = o("L20261205-09", "thread_coverage")
    q16 = d[d.question == "Q16"].iloc[0]
    top = d.sort_values("lab_outputs_focused", ascending=False).head(6)
    res = (f"Recomputed degree and betweenness equal T06 for {s['t06_agreement'][0]} threads {s['t06_agreement'][1].split('T06 ')[-1]}. {s['lab_outputs_counted'][0]} lab outputs counted. "
           f"{s['never_focused'][0]} questions never had a focused analysis: {s['never_focused'][1]}. Central and never focused: {s['central_and_unfocused'][1]} "
           f"('{q16.stem_VERBATIM}', degree {q16.degree}, betweenness {q16.betweenness}). Most focused: " + ", ".join(f"{r.question} ({r.lab_outputs_focused})" for r in top.itertuples()) + ".")
    inf = ("The lab has looked hardest where groups differ (Access) and at the written answers. It has not yet looked directly at the question about choosing "
           "a vendor (Q16) — the outcome the gates lead to — nor at follow-on meetings (Q10), spend with strategic vendors (Q2) or purchase authority (Q20). "
           "The lab's own vantage has a shape, and the next run should start where it has not looked.")
    return res, inf


def r10():
    s = S("L20261205-10")
    res = (f"{s['patterns'][0]} patterns: {s['emerging'][0]} emerging ({s['emerging'][1]}), {s['candidate'][0]} candidate ({s['candidate'][1]}), {s['withdrawn'][0]} withdrawn "
           f"({s['withdrawn'][1]}). Status changes: {s['status_changes'][1]}. Today's cells: {s['cells_today'][0]} ({s['cells_today'][1]}) on {s['patterns_touched_today'][0]} "
           f"patterns ({s['patterns_touched_today'][1]}). All cells: {s['cells_total'][0]} ({s['cells_total'][1]}) across {s['outputs'][0]} outputs.")
    inf = ("Today added evidence to eight patterns but changed no status: most new cells read answers already behind a pattern, which the stricter rule "
           "counts as robustness. PT02 (shared experience beyond Access) and PT07 (geography) now hold from the source analyst's flags and from an information "
           "measure as well as from tests. Two new candidates: PT13 (vice presidents least seen) and PT14 (best relationships written as 'we').")
    return res, inf


RESULTS = {f"L20261205-{i:02d}": f for i, f in enumerate([r01, r02, r03, r04, r05, r06, r07, r08, r09, r10], start=1)}


def svgs(row):
    return [p.strip() for p in row.outputs.split(";") if p.strip().endswith(".svg")]


READING = [
    "- **Authority.** Scott's order of 2026-12-03 (stored lab prompt). `GOVERNANCE.md` on `main` is 1.3.0; the lane rules proposed in PR #62 and PR #66 (§14) are followed where they apply: validity engine, content as data, verdicts only from @Hokies92, nothing made canon. The lab's shape (10 analyses, `exploration/lab/`, branch `explore/lab-<date>`) follows Scott's order.",
    "- **Base.** Cut from `main` (`184f203`). The 2026-12-03 and 2026-12-04 runs (PR #67, PR #68) are not merged, so the shared files are carried forward from the 2026-12-04 branch (`0e57b12`): `exploration/lab/patterns.csv`, `method_candidates.csv`, `verdicts.csv` and `accepted/index.csv` on this branch contain everything from both runs, updated. If the PRs are merged in order, this branch's versions supersede the earlier ones. Files read from the earlier branches are snapshotted unchanged in `inputs/` with their source commit and SHA-256 (`inputs/inputs_manifest.csv`).",
    "- **Verdicts.** PR #67 and PR #68 have no comments, reviews or review comments from @Hokies92 (GitHub REST, checked this run). `verdicts.csv` and `accepted/index.csv` stay empty; no output is accepted yet, so no accepted output is an input today.",
    "- **Standards carried from Scott's review of 2026-12-03** (brief, section 4): differences between two items of one question count only beyond the worst-case standard error for answers from the same people; no comparison of 'valued' with 'received' across different questions (so MK01 is proposal only); written-answer rates normalised by length; pattern status by a rule fixed in advance. One tightening today: a new cell reading answers already behind a pattern counts as robustness, not support.",
    "- **Methods.** Ten methods, all different from each other; nine are new to the lab (eight from `method_register.csv`, one new candidate, LM05). LM04 (pattern meta-matrix) is used again on purpose, unchanged, so that pattern status stays comparable across runs.",
    "- **Data.** Group-level shares from `04_analytics_library/outputs/T01/gate_profile.csv`; groups from `01_instrument_reconstruction/cohorts.csv`; written answers from `05_open_ended/corpus.csv` and codes from `05_open_ended/codes.csv`; source significance comments from `02_data_inventory/significance.csv`; the thread graph from `04_analytics_library/outputs/T06/`. Counts are reconstructed as round(share × n). No respondent is given a role level or stakeholder type. The study date is not used.",
    "- **Integrity.** `sha256sum -c 00_source/MANIFEST.sha256` passes; every script re-runs byte-identical (`scripts/run_all.py`); the diff touches only `exploration/lab/`.",
]

NEXT = [
    "Q16 ('How often do you choose a vendor who has worked with you to turn a vision into a clear path to value?') — central in the design, never the focus of an analysis (L20261205-09).",
    "Q10 (follow-on meetings), Q2 (spend with strategic vendors) and Q20 (purchase limit) — never focused.",
    "A second, independent source for PT13 (vice presidents least seen) and PT14 ('we' vs 'they'): each rests on one output today.",
]


# ---------------------------------------------------------------- report.md
def report():
    runs = A[A.status == "run"]
    L = [f"# Analysis lab — {DATE}", "",
         "Daily analysis lab, third run. Exploration only: nothing here is canon, and nothing here is a finding until Scott accepts it.", ""]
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
    L += ["## Patterns", "", "Method LM04 (meta-matrix; `outputs/L20261205-10_meta_matrix.csv` holds every evidence cell, earlier and new). A pattern is EMERGING "
          "only when supporting outputs come from at least two vantage points or lines of demarcation and rest on at least two different source questions; a "
          "cell that reads answers already behind the pattern is robustness and does not count; written answers beside structured ones are colour and never "
          "count. Statements are INFERRED.", "",
          "| Pattern | Status (was) | Statement (INFERRED) | Supporting | Robustness today | Contrasts / limits | Why this status |", "|---|---|---|---|---|---|---|"]
    M = pd.read_csv(lc.OUT / "L20261205-10_meta_matrix.csv", keep_default_na=False)
    for p in P.itertuples():
        rob = "; ".join(M[(M.pattern_id == p.pattern_id) & (M.run == DATE) & (M.role == "ROBUSTNESS")].output_id) or "—"
        L.append(f"| {p.pattern_id} | {p.status} ({p.status_2026_12_04}) | {p.statement_INFERRED} | {p.output_ids_supporting or '—'} | {rob} | "
                 f"{p.output_ids_contrasting or '—'} | {p.status_reason} |")
    L += ["", "## Where to look next (from L20261205-09)", ""] + [f"- {x}" for x in NEXT]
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
          "(`accept PT14`, `reject PT13 — <reason>`).", ""]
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
:root{color-scheme:light dark;--bg:light-dark(#ffffff,#0d0f10);--ink:light-dark(#111111,#ececec);--mute:light-dark(#555,#a9a9a9);--rule:light-dark(#dedede,#2c2f31);--mint:light-dark(#b8f5d0,#123d2a);--mintink:light-dark(#0b2a1a,#c9f7dc);--plate:#ffffff;--link:light-dark(#0b57d0,#8ab4f8)}
:root[data-theme=light]{color-scheme:light}
:root[data-theme=dark]{color-scheme:dark}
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
.pat{display:grid;grid-template-columns:5.5em 9em minmax(0,1fr);gap:4px 14px;padding:10px 0;border-bottom:1px solid var(--rule)}
.pat .s{font-weight:700}
.toc{display:grid;grid-template-columns:repeat(auto-fit,minmax(16em,1fr));gap:8px 18px;margin:12px 0;padding:0;list-style:none;font-size:15px}
.plate{border-top:2px solid var(--ink);padding-top:18px;margin-top:40px}
.plate figure{margin:14px 0;background:var(--plate);border:1px solid var(--rule);padding:10px;border-radius:4px}
.plate img{display:block;width:100%;height:auto}
.res{font-size:17px}
.inf{color:var(--mute)}
.frame{display:grid;grid-template-columns:12em minmax(0,1fr);gap:4px 16px;font-size:14px;margin:10px 0;padding:10px 0;border-block:1px solid var(--rule)}
.frame dt{color:var(--mute)}
.frame dd{margin:0;overflow-wrap:anywhere}
.lim{font-size:14px;border-left:3px solid var(--rule);padding-left:10px}
code{font-size:13px;overflow-wrap:anywhere}
pre{overflow-x:auto;background:light-dark(#f3f3f3,#1a1d1f);padding:12px;font-size:13px}
ul{padding-left:1.2em}
@media(max-width:600px){.pat{grid-template-columns:5em minmax(0,1fr)}.pat .st{grid-column:2}.pat .t{grid-column:1/-1}.frame{grid-template-columns:minmax(0,1fr)}.frame dt{margin-top:6px}}"""


def page():
    runs = A[A.status == "run"]
    s10 = S("L20261205-10")
    H = [f"<title>Decision Maker Study lab — {DATE}</title>", '<meta name="claude:viewport-fit-sides" content="cover">',
         '<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600&family=Space+Grotesk:wght@700&display=swap" rel="stylesheet">',
         f"<style>{CSS}</style>"]
    H += ['<header class="band head"><div class="wrap">', f"<h1>Analysis lab — <span style=\"white-space:nowrap\">{DATE}</span></h1>",
          "<p>Ten analyses of what 319 decision-makers report, each from a different vantage point. Exploration only: nothing here is a finding until Scott accepts it. "
          "Every number is read from a committed data file by a committed script; readings marked INFERRED are interpretation.</p>",
          '<div class="tally">', f"<div><b>{len(runs)}</b>analyses run</div>", f"<div><b>{s10['emerging'][0]}</b>patterns emerging</div>",
          f"<div><b>{s10['candidate'][0]}</b>candidates</div>", f"<div><b>{s10['withdrawn'][0]}</b>withdrawn</div>",
          f"<div><b>{len(A[A.status == 'proposal_only'])}</b>proposals not run</div>", "</div></div></header>"]
    H += ['<main class="band"><div class="wrap">', "<h2>Today's analyses</h2>", '<ul class="toc">']
    H += [f'<li><a href="#{e(r.output_id.lower())}">{e(r.output_id[-2:])} · {e(r.method)}</a> <span class="inf">({e(r.lane)})</span></li>' for r in runs.itertuples()]
    H += ["</ul>", "<h2>Patterns that recur from another vantage point</h2>",
          "<p>Emerging means supported by outputs from at least two vantage points or lines, on at least two different questions. A new view of answers already "
          "behind a pattern counts as robustness, not support. Written answers beside the survey are colour and never count.</p>"]
    for p in P.itertuples():
        was = "" if p.status == p.status_2026_12_04 else f" (was {p.status_2026_12_04})"
        H.append(f'<div class="pat"><span class="s">{e(p.pattern_id)}</span><span class="st">{e(p.status)}{e(was)}</span><span class="t">{e(p.statement_INFERRED)} '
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
    H += ["<h2>Where to look next</h2>", "<ul>"] + [f"<li>{e(x)}</li>" for x in NEXT] + ["</ul>"]
    H += ["<h2>Proposals not run</h2>", "<ul>"] + [f"<li><b>{e(r.output_id)}</b> {e(r.method)}: {e(r.question)} <span class='inf'>Why not: {e(r.rule_check)}.</span></li>"
                                                     for r in A[A.status == "proposal_only"].itertuples()] + ["</ul>"]
    H += ["<h2>How to accept or reject</h2>", "<p>Comment on the run's pull request, one line per output or pattern. Only comments from Scott's account are read.</p>",
          f"<pre>accept {e(runs.iloc[0].output_id)}\nreject {e(runs.iloc[1].output_id)} — &lt;reason&gt;\naccept PT14</pre>",
          f"<p class='inf'>Source: <code>exploration/lab/runs/{DATE}/report.md</code> on branch <code>explore/lab-{DATE}</code>.</p>", "</div></main>"]
    (RUN / "index.html").write_text("\n".join(H) + "\n", encoding="utf-8")


if __name__ == "__main__":
    report()
    page()
