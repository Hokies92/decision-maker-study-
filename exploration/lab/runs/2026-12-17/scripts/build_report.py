#!/usr/bin/env python3
"""build_report.py — writes exploration/lab/runs/2026-12-17/report.md and index.html from committed files only: the catalogue
(analyses.csv), each output's summary and data files, exploration/lab/patterns.csv and method_candidates.csv. Every number in
the report and on the page is read from those files; readings are authored and tagged INFERRED. Structure carried from the
2026-12-16 run (commit b5473f4).
Usage: python3 -I exploration/lab/runs/2026-12-17/scripts/build_report.py  (after write_analyses.py and L01–L10)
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
    s = S("L20261217-01")
    res = (f"All 319 — {s['all_319'][0]} ({s['all_319'][1]}). Superior above subordinate in {s['superior_higher_topbox'][0]} groups ({s['superior_higher_topbox'][1]}); beyond the "
           f"worst-case bound in {s['robust_topbox'][0]} ('Frequently') and {s['robust_top2'][0]} (occasionally or frequently); subordinate robustly higher: {s['robust_subordinate_higher'][0]}. "
           f"By level (subordinate / superior): {s['level_topbox'][0]}; gap {s['level_gap'][0]}. IT: {s['it_level_topbox'][0]}. Business: {s['bus_level_topbox'][0]}. "
           f"Largest gaps: {s['largest_gap_topbox'][0]}.")
    inf = ("Referrals travel down the org chart, not up. In every group a superior's referral moves a decision-maker to initiate a meeting more often than a "
           "subordinate's, and in no group does a subordinate's referral lead. The gap narrows only at the top: C-level decision-makers act on a subordinate's "
           "referral more often than any other level, and their gap is within the bound. A vendor that works its way up from the people it can reach is asking for "
           "the referral that moves decision-makers least — except at the C-level, where the word from below counts nearly as much as the word from above "
           "(PT24 robustness, now across every segment key).")
    return res, inf


def r02():
    s = S("L20261217-02")
    res = (f"All 319: {s['all_319'][0]} ({s['all_319'][1]}). Pairs: {s['pairs'][0]} ({s['pairs'][1]}); decisive {s['decisive'][0]} ({s['decisive'][1]}): {s['decisive_pairs'][0]}. "
           f"By key: {s['by_dimension'][0]}. Contact frequency: {s['contactfreq'][0]}. Whom the company sells to: {s['sellsto'][0]}. Level: {s['level'][0]}. Range: {s['range_usable'][0]}.")
    inf = ("Taken at its word, the wallet promise is not a segment trait: across the vendor's keys, about as many pairs are decisive as chance gives, and none by "
           "level, function, revenue, geography or industry. The one key that separates is contact with salespeople: decision-makers who see salespeople weekly say "
           "their firm spends significantly more with strategic providers about twice as often. The vendor reads this as cadence earning wallet; from the "
           "decision-maker's side the direction is open — a firm that concentrates its spending has fewer, closer providers whose salespeople it sees every week "
           "(PT18, PT02 and PT57 robustness; one limit to PT28).")
    return res, inf


def r03():
    s = S("L20261217-03")
    res = (f"A — the vendor builds the case: survey {s['A_structured'][0]} ({s['A_structured'][1]}); written {s['A_written'][1]}. B — helps carry it inside: survey {s['B_structured'][0]} "
           f"({s['B_structured'][1]}); written {s['B_written'][1]}. C — a way to keep proving value: survey {s['C_structured'][0]} ({s['C_structured'][1]}); the vendor's case words "
           f"written {s['C_written'][1]}. D — price: survey {s['D_structured'][0]} ({s['D_structured'][1]}); written {s['D_written'][1]}. Judgements: {s['judgements'][0]}.")
    inf = ("Side by side, the two voices answer different questions about the case. Where the questionnaire asks (who builds the case, sharing the material, a way "
           "to keep proving value) decision-makers answer, and barely write about it; where they write most at this gate — price and value for money — the "
           "questionnaire never asked. A decision-maker who wrote 'expected us to complete their business case' names the vendor's case work only as a burden. "
           "The instrument, built from the vendor's side of the case, is silent where the decision-maker is loudest (new candidate PT60; PT56 robustness).")
    return res, inf


def r04():
    s = S("L20261217-04")
    res = (f"{s['tests'][0]} tests ({s['tests'][1]}); BH < 0.05: {s['bh_below_05'][0]}; unadjusted p < 0.05: {s['unadjusted_below_05'][0]} (expected by chance {s['expected_by_chance'][0]}): "
           f"{s['unadjusted_below_05'][1]}. All 319: {s['all_319'][0]}; rank {s['all_319_rank'][0]}. Top option by level: {s['top_option_by_level'][0]}. The demo by level: "
           f"{s['demo_q11_6_by_level'][0]}. A business problem by level: {s['business_problem_q11_1_by_level'][0]}.")
    inf = ("One gate along, the same answer: no level differs from another on what makes a meeting valuable after correction. More contrasts fall below 0.05 "
           "before correction than chance gives, so something may move — the compelling demo counts most with managers and least with vice presidents, and "
           "business vice presidents least often value a picture of a future vision — but none holds alone. At every level a meeting is valued for understanding "
           "the business and helping solve its problem, and the demo ranks last (PT23, PT02 and PT54 robustness; PT53 translated from Access to Agree).")
    return res, inf


def r05():
    s = S("L20261217-05")
    res = (f"{s['cells'][0]} cells ({s['cells'][1]}). More uniform than random groups: {s['more_uniform'][0]} ({s['more_uniform'][1]}); more spread out: {s['more_diverse'][0]} "
           f"({s['more_diverse'][1]}); BH: {s['bh_uniform_below_05'][0]}. By key: {s['by_dimension'][0]}. By gate: {s['by_gate'][0]}. Median entropy minus null: "
           f"{s['median_entropy_vs_null'][0]}. Most uniform cells: {s['most_uniform_cells'][0]}.")
    inf = ("A segment barely tells the vendor what a decision-maker will say. Inside the vendor's segments, slightly more cells are more uniform than random groups "
           "of the same size than chance gives — and about as many are more spread out; none survives correction. Geography does a little, at Access; function, "
           "industry and whom the company sells to sit near chance. A persona is a label on a group whose members answer about as variously as anyone "
           "(new emerging PT62, with L20261217-09; PT02, PT07, PT54 and PT57 robustness).")
    return res, inf


def r06():
    s = S("L20261217-06")
    res = (f"{s['answers_with_behaviour'][0]} answers ({s['answers_with_behaviour'][1]}). Price: {s['price_answers'][0]} answers ({s['price_answers'][1]}); alone {s['price_alone'][0]} "
           f"({s['price_alone'][1]}); strength rank {s['price_strength_rank'][0]} ({s['price_strength_rank'][1]}); betweenness rank {s['price_betweenness_rank'][0]} "
           f"({s['price_betweenness_rank'][1]}). Named with price: {s['price_co_top'][0]}. Beyond chance (BH): {s['price_co_bh'][1]}. With the vendor's case work: "
           f"{s['price_with_case_work'][0]}. With the product: {s['price_with_product'][0]}. Hubs: {s['hubs'][0]}.")
    inf = ("Price is not a node apart: after knowing the business, it is the most connected thing decision-makers write about, and it sits on the paths between "
           "other concerns. What it travels with is delivery — keeping promises and product quality, each named with price well beyond chance — not the vendor's "
           "case: quantified value appears with price once, proof three times, help selling it inside never. For decision-makers, price is a question about what "
           "they will get for the money; the vendor answers it with ROI (new candidate PT61; PT56 robustness).")
    return res, inf


def r07():
    s = S("L20261217-07")
    res = (f"Design: {s['design_graph'][0]} ({s['design_graph'][1]}). Evidence: {s['evidence_graph'][0]} ({s['evidence_graph'][1]}). Overlap {s['edge_overlap'][0]} ({s['edge_overlap'][1]}). "
           f"Meaning links walked: {s['meaning_links_walked'][0]} ({s['meaning_links_walked'][1]}). Degree Spearman {s['degree_spearman'][0]} ({s['degree_spearman'][1]}). "
           f"Evidence-only links: {s['evidence_only_links'][0]} ({s['evidence_only_links'][1]}); heaviest: {s['evidence_only_top'][0]}; by emerging weight: "
           f"{s['evidence_only_top_emerging'][0]}. Patterns on written answers (left out): {s['patterns_on_written'][0]}. Threads no pattern rests on: {s['no_evidence_threads'][0]}.")
    inf = ("The evidence walks every link the designer drew between related questions, and then goes far beyond them: most of the weight of the lab's links joins "
           "questions the instrument never linked, mostly across a gate. The heaviest joins what salespeople arrive with (Q8, Agree) to what sets a meeting apart "
           "(Q13, Vision) — received against valued, a mirror the survey asks in two places without drawing it. The designer's intent to ask related things several "
           "ways shows up in the evidence as links between gates, not inside them (new candidate PT63; a limit to PT34 — the lab no longer joins by gate).")
    return res, inf


def r08():
    s = S("L20261217-08")
    res = (f"{s['cells'][0]} cells ({s['cells'][1]}); below 0.05: {s['below_05'][0]} ({s['below_05'][1]}). Combined levels: {s['combined_by_level'][0]}. Most divergent level by gate: "
           f"{s['most_divergent_by_gate'][0]}. Vice president: {s['vp_by_gate'][0]}. C-level: {s['c_level_by_gate'][0]}. Published cross: {s['cross_levels'][0]}. Surviving BH: "
           f"{s['bh_cells'][0]}. Lab patterns naming the vice president: {s['vp_patterns'][0]}.")
    inf = ("The level that departs from the whole is the C-level, not the vice president — above all the IT C-level, and above all at Access. The vice president has "
           "the highest median ratio at Baseline and Case, but its departures are seldom beyond what a random group of its size shows, and at Access none. The "
           "vice-president readings (PT13, PT39, PT55) are about direction; their size is within what chance gives a group that small. If the vice president is "
           "the vendor's blind spot, it is not because vice presidents answer unlike everyone else (PT43 and PT10 robustness; a limit to PT13 at Access; PT55 "
           "robustness at Case).")
    return res, inf


def r09():
    s = S("L20261217-09")
    res = (f"{s['groups'][0]} groups ({s['groups'][1]}). Best k {s['best_k'][0]} ({s['best_k'][1]}). Null: {s['null_best_silhouette'][0]} ({s['null_best_silhouette'][1]}). "
           f"Clusters: {s['cluster_sizes'][0]}. Smallest: {s['smallest_cluster'][0]} — {s['smallest_cluster'][1]}. All 319: {s['all_319'][0]}. Profiles: {s['profiles'][0]}.")
    inf = ("There are no types by why decisions stall: the best clustering of the groups is within what groups drawn from the same 319 give. The only split is "
           "the two vice-president groups — more often gone to another vendor or unable to see how the value would be delivered, much less often stuck getting "
           "others on board — direction only. For everyone else, going to another vendor and not seeing how the value would be delivered lead about equally. The "
           "vendor's loss categories do not follow its personas (PT62 support on another question; PT37 robustness; a limit, not beyond chance, to PT04's "
           "'whoever they are').")
    return res, inf


def r10():
    s = S("L20261217-10")
    res = (f"{s['patterns'][0]} patterns: {s['emerging'][0]} emerging ({s['emerging'][1]}), {s['candidate'][0]} candidate, {s['withdrawn'][0]} withdrawn. Status changes: "
           f"{s['status_changes'][1]}. Emerging on direction only: {s['emerging_direction_only'][1]}. Cells today: {s['cells_today'][0]} ({s['cells_today'][1]}); total "
           f"{s['cells_total'][0]} across {s['outputs'][0]} outputs. Contrasts today: {s['contrasts_today'][1]}.")
    inf = ("One reading newly emerges: PT62 — knowing a decision-maker's segment barely tells a vendor what they will say — from an entropy test and a clustering "
           "on another question, both from today: for Scott's eye. Three new candidates: the questionnaire is silent on price where decision-makers are loudest "
           "(PT60), price is tied to delivery rather than to the vendor's case (PT61), and the lab's evidence links questions the design did not (PT63). Four "
           "readings met a limit today: PT28, PT34, PT13 at Access and PT04 for vice presidents.")
    return res, inf


RESULTS = {f"L20261217-{i:02d}": f for i, f in enumerate([r01, r02, r03, r04, r05, r06, r07, r08, r09, r10], start=1)}

def svgs(row):
    return [p.strip() for p in row.outputs.split(";") if p.strip().endswith(".svg")]


READING = [
    "- **Authority.** Scott's order of 2026-12-03 (stored lab prompt). `GOVERNANCE.md` on `main` is 1.3.0; the lane rules proposed in PR #62 and PR #66 are followed where they apply: validity engine, content as data, verdicts only from @Hokies92, nothing made canon. The lab's shape (10 analyses, `exploration/lab/`, branch `explore/lab-<date>`) follows Scott's order.",
    "- **Base.** Cut from `main` (`184f203`). The 2026-12-03 to -16 runs (PR #67–#80) are not merged, so the shared files are carried forward from the 2026-12-16 branch (`b5473f4`): `exploration/lab/patterns.csv`, `method_candidates.csv`, `verdicts.csv` and `accepted/index.csv` on this branch contain everything from the earlier runs, updated. If the PRs are merged in order, this branch's versions supersede the earlier ones. Files read from earlier branches are snapshotted unchanged in `inputs/` with their source commit and SHA-256 (`inputs/inputs_manifest.csv`).",
    "- **Verdicts.** PR #67–#80 have no comments, reviews or review comments from @Hokies92 (GitHub REST, checked this run). `verdicts.csv` and `accepted/index.csv` stay empty; no output is accepted yet, so no accepted output is an input today.",
    "- **Where to look (chosen today).** Leads named on 2026-12-16: PT53 translated to Agree (Q11 by level, L20261217-04); PT56 by joint display at Case (L20261217-03) and as a network around price (L20261217-06); PT55 with the vice-president readings along every gate (L20261217-08); PT58 (screening vs reach across groups) — not expressible (P20261217-01). New vantages: referrals reflected across the org chart in every group (DS07, L20261217-01); the Baseline gate's wallet promise across every segment key (BY02, L20261217-02); predictability inside segments (IN01, L20261217-05); the design's links mirrored against the evidence's (NS01, L20261217-07); why decisions stall, clustered for the first time (CM02 on Q15, L20261217-09).",
    "- **Changes made after seeing results (stated, exploratory).** L20261217-03: the convergence judgements were written after both columns were seen (Farmer's categories; INFERRED, for Scott); one judgement was reworded after the first run to say what Q18 measures (most or all of the justification done by the decision-maker). L20261217-07: the first run let the written block 'Q21–Q25' form links among the written threads, which the lab names as one block; the written threads were then left out of both graphs, and a count of patterns that every link touched was replaced by the weight carried by emerging patterns. L20261217-10: cell text that sliced a summary note at the wrong place (PT55, PT28, PT43) was corrected. No threshold, item set, group set, null or pattern rule was changed after results.",
    "- **Standards carried from Scott's review of 2026-12-03:** differences between two items of one question count only beyond the worst-case standard error; no comparison of valued with received across different questions; written answers beside structured ones are colour; pattern status by the rule fixed in advance, unchanged.",
    "- **Data.** Group-level shares from `04_analytics_library/outputs/T01/gate_profile.csv`; groups from `01_instrument_reconstruction/cohorts.csv` and `cohort_dimensions.csv`; wording from `question_map.csv`; vendor vocabulary from `asymmetry_lexicon.csv`; written answers and codes from `05_open_ended/corpus.csv`, `codes.csv` and `coding_frame.csv`; the instrument's thread graph from `04_analytics_library/outputs/T06/`; registers and the engine's lists from `06_visualization/inventory/`; earlier lab outputs from `inputs/`. Counts are reconstructed as round(share × base). No respondent is given a role level or stakeholder type. The study date is not used.",
    "- **Integrity.** `sha256sum -c 00_source/MANIFEST.sha256` passes; every script re-runs byte-identical (`scripts/run_all.py`); the diff touches only `exploration/lab/`.",
]

NEXT = [
    "PT62 (the segment barely predicts the answer) with PT54 and PT57: geography at Access is the one key that does a little — read inside geography whether the Access answers concentrate by level (the source publishes no geography × level cross, so this needs a rule decision or stays a proposal).",
    "PT61 (price tied to delivery) beside Q15_2 ('could not envision how the value would be delivered'): delivery is what decision-makers attach to price and what they name when they walk away — a joint display by concept would need a QL04 entry with Q15 (engine gap, carried).",
    "PT63 (evidence links the design did not draw): the second-heaviest, Q8 (preparation received) ↔ Q14 (whose agenda the meeting serves), read across groups with the same care as PT35 (Q8 × Q13).",
    "PT24 (referrals travel down) beside Q4_1 / Q4_2 (a colleague inside vs outside the company), reflected the same way in every group — does the inside referral lead everywhere too?",
    "PT18 (weekly contact goes with concentrated spend): direction unknown in the structured data; what decision-makers write about the person who carries the relationship (lexicon L25) is colour, not a test.",
    "PT02, PT15, PT23, PT42, PT43, PT48, PT54 and PT57 (carried) and today's PT62 (newly emerging): awaiting `accept` or `reject — <reason>`.",
]

RULE_PROPOSALS = [
    "**Written threads in networks (for Scott).** L20261217-07 left Q21–Q25 out of both graphs because the lab names written evidence as one block ('Q21–Q25'). Proposal: from now on, name written evidence cells by item (Q21, Q22, …) so the written threads can take part in thread networks without inventing links among them.",
    "**Silent rows in joint displays (for Scott).** L20261217-03's price row joins no structured field, because none exists. The engine has no combination type for 'a written concept with no structured counterpart'; proposal: allow QL04 rows whose structured side is recorded as silent, so silence can be shown without a workaround.",
    "**Counts of cells as descriptive (for Scott).** L20261217-05 and -08 count group × question cells below 0.05 against 5%; cells of one group are not independent. Proposal: such counts are reported as descriptive, always with BH beside and with the share of cells on the other side (here 'more spread out'), as done today.",
    "**Carried from earlier runs.** Exact nulls with few groups; change-in-estimate on the same people; frame words in keyness; published cross groups as strata (2026-12-16); precision before merging; question-framed codes; definitional cells; subsample null as the default (used again today in L05, L08, L09, fixed before results); merging without a dependence assumption; self-comparison control; lexicon citation; engine gaps (CM04 with Q5, today; CM04 or QL04 with Q15; QL04 with Q14; IS05 and CM01 on written codes; IS03 on Q20; NS01 beyond the thread graph; LM20 on written codes); ecological bounds across two questions; an emerging pattern needing at least one tested cell (still only PT15 is emerging on direction alone).",
    "**No new method candidate today.** All ten analyses use register methods (DS07, BY02, QL04, IS03, IN01, NS03, NS01, IN02, CM02) except the cross-run LM04, used again unchanged.",
]

# ---------------------------------------------------------------- report.md
def report():
    runs = A[A.status == "run"]
    L = [f"# Analysis lab — {DATE}", "",
         "Daily analysis lab, fifteenth run. Exploration only: nothing here is canon, and nothing here is a finding until Scott accepts it.", ""]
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
    L += ["## Patterns", "", "Method LM04 (meta-matrix; `outputs/L20261217-10_meta_matrix.csv` holds every evidence cell, earlier and new). A pattern is EMERGING "
          "only when supporting outputs come from at least two vantage points or lines of demarcation and rest on at least two different source questions; a "
          "cell that reads answers already behind the pattern is robustness and does not count; written answers beside structured ones are colour and never "
          "count. 'Tested' (reported, not used for status): whether any supporting or robustness cell rests on a corrected test or a worst-case bound. "
          "Statements are INFERRED.", "",
          "| Pattern | Status (previous) | Tested | Statement (INFERRED) | Supporting | Robustness today | Contrasts / limits | Why this status |", "|---|---|---|---|---|---|---|---|"]
    M = pd.read_csv(lc.OUT / "L20261217-10_meta_matrix.csv", keep_default_na=False)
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
    s9 = S("L20261217-10")
    H = [f"<title>Decision Maker Study lab — {DATE}</title>",
         '<meta name="claude:search" content="A daily research notebook page for a survey of 319 business decision-makers about their experience with vendors and salespeople. '
         'Each section shows one analysis: a question, a chart, the result, a labelled interpretation and its limits, followed by a tally of patterns that recur across runs. '
         'Reads like a lab report or a set of research plates.">',
         '<meta name="claude:viewport-fit-sides" content="cover">',
         '<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600&family=Space+Grotesk:wght@700&display=swap" rel="stylesheet">',
         f"<style>{CSS}</style>"]
    H += ['<header class="band head"><div class="wrap">', f"<h1>Analysis lab — <span style=\"white-space:nowrap\">{DATE}</span></h1>",
          "<p>Ten analyses of what 319 decision-makers report, each from a different vantage point. Today the lab reflects the vendor's top-down "
          "playbook across the org chart (whose referral opens a door), takes the wallet promise at its word across every segment key, asks whether a "
          "segment makes an answer predictable at all, and goes to the business case from both sides — what decision-makers ticked, what they wrote, and "
          "what they write next to price. Holistic views: price in the network of what decision-makers write, the instrument's designed links against the "
          "lab's evidence, every level gate by gate, types by why decisions stall, and the pattern matrix. "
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
          f"<pre>accept {e(runs.iloc[0].output_id)}\nreject {e(runs.iloc[1].output_id)} — &lt;reason&gt;\naccept PT62</pre>",
          f"<p class='inf'>Source: <code>exploration/lab/runs/{DATE}/report.md</code> on branch <code>explore/lab-{DATE}</code>.</p>", "</div></main>"]
    (RUN / "index.html").write_text("\n".join(H) + "\n", encoding="utf-8")


if __name__ == "__main__":
    report()
    page()
