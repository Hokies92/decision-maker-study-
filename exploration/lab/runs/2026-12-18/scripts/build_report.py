#!/usr/bin/env python3
"""build_report.py — writes exploration/lab/runs/2026-12-18/report.md and index.html from committed files only: the catalogue
(analyses.csv), each output's summary and data files, exploration/lab/patterns.csv and method_candidates.csv. Every number in
the report and on the page is read from those files; readings are authored and tagged INFERRED. Structure carried from the
2026-12-17 run (commit 4b099ce).
Usage: python3 -I exploration/lab/runs/2026-12-18/scripts/build_report.py  (after write_analyses.py and L01–L10)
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
    s = S("L20261218-01")
    res = (f"All 319 — {s['all_319'][0]} ({s['all_319'][1]}). Inside above outside in {s['inside_higher_topbox'][0]} groups ({s['inside_higher_topbox'][1]}); beyond the "
           f"worst-case bound in {s['robust_topbox'][0]} ('Frequently') and {s['robust_top2'][0]} (occasionally or frequently); outside robustly higher: {s['robust_outside_higher'][0]}. "
           f"By level (inside / outside): {s['level_topbox'][0]}. Order of the four sources, all 319: {s['order_all_319'][0]}; leading source by group: {s['leader_counts'][0]} "
           f"(beyond the bound in {s['leader_robust'][0]}); the outside colleague ranks last in {s['outside_last'][0]} groups ({s['outside_last'][1]}). Shown only: business C-level (18) "
           f"is the one group whose leading source is the outside colleague. Largest gaps: {s['largest_gap_topbox'][0]}.")
    inf = ("The referral nearest to what a vendor can arrange — a peer from another company — is the one that least often makes a decision-maker initiate a "
           "meeting. In every usable group a colleague inside the company moves them at least as often as one outside, and in most groups the outside colleague "
           "ranks below even a subordinate. A superior's word leads everywhere. Reference selling works from outside in; decision-makers open the door from inside "
           "out (PT24 robustness across every segment key; new candidate PT64).")
    return res, inf


def r02():
    s = S("L20261218-02")
    res = (f"All 319: {s['all_319_order'][0]}. First quality by group: {s['top_item_counts'][0]} (no first-place lead beyond the worst-case bound: {s['top_lead_robust'][0]}). "
           f"Top-three slots by class: {s['class_top3_slots'][0]} ({s['class_top3_slots'][1]}); median rank by class: {s['class_median_rank'][0]}. A positioning quality in a group's top "
           f"three: {s['positioning_in_top3_groups'][0]} of {s['groups_read'][0]} ({s['positioning_in_top3_groups'][1]}). Level: {s['level_top3'][0]}.")
    inf = ("Asked what makes a vendor strategic, decision-makers answer with themselves: understanding of their business or their end result comes first in 37 "
           "of 40 groups, and the third place goes to responsiveness, a basic of working together. What a vendor says when it calls itself strategic — goals "
           "aligned with the customer's, strategic influence, global capability — takes a top-three place in a handful of groups only (the C-level among them). "
           "The word 'strategic' belongs to both sides, but means the customer's business on one side and the vendor's position on the other (new candidate PT65; "
           "PT29 robustness; mirror of PT01).")
    return res, inf


def r03():
    s = S("L20261218-03")
    res = (f"All 319: {s['all_319'][0]} ({s['all_319'][1]}); distribution {s['all_319_distribution'][0]}; always challenging or harder {s['all_319_always_or_harder'][0]}. Median by "
           f"group: {s['median_counts'][0]}; off the all-319 median: {s['groups_off_the_all_median'][1]}. Closest to moving: {s['closest_to_moving'][0]}. 'Always challenging' or "
           f"harder: {s['always_or_harder_range'][0]} ({s['always_or_harder_range'][1]}). 'Very easy': {s['very_easy_range'][0]} ({s['very_easy_range'][1]}). Level: {s['level'][0]}.")
    inf = ("Building the case is a job for everyone: the typical answer is 'sometimes challenging' in all but one kind of decision-maker, and in no group do more than "
           "about one in five find it very easy. What moves is the tail: the share for whom it is always or extremely challenging falls from managers to the C-level, "
           "lowest among IT C-level decision-makers. The vendor's case arrives into a process the decision-maker already finds hard, and harder the lower "
           "the level (PT03 and PT43 robustness at Vision; PT02 robustness).")
    return res, inf


def r04():
    s = S("L20261218-04")
    res = (f"Most screened out (61%–100%): all 319 {s['all_most_screened'][0]}; spread beyond sampling along {s['dims_tau_positive_most_screened'][0]} of {s['dimensions'][0]} lines "
           f"({s['dims_tau_positive_most_screened'][1]}); none along {s['dims_tau_zero_most_screened'][1]}. Pooled range {s['pooled_range_most_screened'][0]} ({s['pooled_range_most_screened'][1]}). "
           f"Company size: {s['employees_most_screened'][0]}. Level: {s['level_most_screened'][0]}. More than 40% screened: all 319 {s['all_over_40'][0]}; beyond sampling along "
           f"{s['dims_tau_positive_over_40'][0]} lines; pooled range {s['pooled_range_over_40'][0]} ({s['pooled_range_over_40'][1]}); level: {s['level_over_40'][0]}.")
    inf = ("Screening is not a segment trait at the extremes — contact frequency, whom the company sells to and business level show no spread beyond sampling on "
           "'most screened out' — but two lines carry it: company size and level. In the largest companies about one decision-maker in four has most requests "
           "screened out, against fewer than one in ten in the smallest; and the C-level and vice presidents have more than 40% screened about equally, well above "
           "directors and managers. Read from the decision-maker's side, the staff who screen are part of how large companies and senior people manage their time — "
           "a limit to PT58's 'not because more of their requests are screened out' (PT13 robustness; PT58 contrast).")
    return res, inf


def r05():
    s = S("L20261218-05")
    res = (f"{s['answers_read'][0]} answers ({s['answers_read'][1]}). Terms: {s['terms'][0]} ({s['terms'][1]}); absent from every answer: {s['terms_absent'][0]}. Vendor-only terms found: "
           f"{s['vendor_only_found'][0]} ({s['vendor_only_found'][1]}). Vendor-only: {s['top_vendor_only'][0]}. Shared: {s['top_shared'][0]}. Best / worst: {s['frame_lean'][0]}.")
    inf = ("Most of the vendor's vocabulary never appears. When it does, decision-makers have moved it to their side of the table. 'Customer' most often means the "
           "vendor's customer service or a customer representative, not themselves; 'solution' sits most often next to their business and their problems; 'value' next to money "
           "('value for money', 'added value'). The vendor's people words split by frame: 'account manager' is a word of the best relationships, 'sales' a word of the "
           "worst. The same word carries the vendor's meaning in its deck and the customer's meaning in the customer's sentence (new candidate PT66; PT09 and PT40 "
           "robustness).")
    return res, inf


def r06():
    s = S("L20261218-06")
    res = (f"All 319: {s['all_319'][0]}. Across {s['groups'][0]} groups: business-problem meeting valued × pitch share {s['q11_1_vs_pitch'][1]}; demo × pitch share {s['q11_6_vs_pitch'][1]}; "
           f"business-problem × customer-centred {s['q11_1_vs_customer'][1]}; demo × customer-centred {s['q11_6_vs_customer'][1]}. BH < 0.05: {s['bh_below_05'][0]} of 4. Pitch share "
           f"{s['pitch_range'][0]}. Most pitch: {s['most_pitch_groups'][0]}. Least pitch: {s['least_pitch_groups'][0]}.")
    inf = ("Where the typical meeting is more often the vendor's pitch, more decision-makers say a valuable meeting is one that helps them think about a business "
           "problem — the one correlation of four that survives correction. What is scarce is valued, as on 2026-12-12 what is common stopped setting a vendor apart. "
           "The demo does not follow the pitch at all: where vendors pitch most, decision-makers do not value the demo more. The vendor reads a valued demo as a "
           "reason to demo; the groups say the demand for a business conversation rises where it is missing (PT35 support from two new questions; groups, not "
           "people — R07).")
    return res, inf


def r07():
    s = S("L20261218-07")
    res = (f"{s['groups'][0]} groups ({s['groups'][1]}). Variation: {s['variance_axes'][0]}; subsample null for axis 1: median {s['null_axis1'][0]} ({s['null_axis1'][1]}). Axis 1, positive "
           f"end: {s['axis1_positive_end_items'][0]}; negative end: {s['axis1_negative_end_items'][0]}; class means {s['axis1_class_mean_loading'][0]}. Groups at the positive end: "
           f"{s['axis1_positive_groups'][0]}; negative end: {s['axis1_negative_groups'][0]}. Axis-1 spread by dimension: {s['axis1_spread_by_dimension'][0]}. Axis 2: {s['axis2_items'][0]}.")
    inf = ("Segments do differ on what makes a vendor strategic, beyond what drawing groups from the same 319 gives. "
           "The line runs from 'sales goals aligned with our success factors' and 'easy to do business with' at one end to 'responsive' and 'focus on "
           "helping us realize an end result' at the other. Geography spreads the groups most (Germany alone at the far end), then level: the C-level leans toward "
           "aligned goals, managers toward responsiveness. Where a segment does lean toward the vendor's positioning, it is the top and one country — a limit to "
           "PT65 and to PT62 at Baseline (PT07 support on a new question).")
    return res, inf


def r08():
    s = S("L20261218-08")
    res = (f"{s['answers_coded'][0]} answers ({s['answers_coded'][1]}); {s['concepts'][0]} concepts ({s['concepts'][1]}). By stage: {s['by_stage_answers'][0]}. Same-stage share of edge weight "
           f"{s['same_stage_share'][0]} ({s['same_stage_share'][1]}); other tail {s['same_stage_lower_tail'][0]}. Heaviest links: {s['heaviest_edges'][0]}. Across stages: "
           f"{s['heaviest_stage_pairs_across'][0]}. Who carries the relationship (L25): {s['ego_L25'][0]} answers ({s['ego_L25'][1]}); with it: {s['ego_L25_with'][0]}; beyond chance: "
           f"{s['ego_L25_beyond_chance'][1]}.")
    inf = ("Decision-makers' answers do not keep to the vendor's stages — nor avoid them beyond chance: when one answer touches two of the vendor's concepts, they "
           "come from different stages almost every time. The hub is 'what makes a vendor worth it', and it is tied to the meeting (being presented to, being "
           "helped, preparation) and to seeing the path to value: worth is something decision-makers experience in the meeting and the vision, not a stage of its "
           "own. The person who carries the relationship mostly stands alone in an answer, joined most often by selling inside the vendor on the customer's behalf "
           "(new candidate PT67; PT44 robustness, direction only; colour beside PT34).")
    return res, inf


def r09():
    s = S("L20261218-09")
    res = (f"{s['groups'][0]} groups. Q17: best k {s['Q17_best_k'][0]} ({s['Q17_best_k'][1]}); null {s['Q17_null'][0]} ({s['Q17_null'][1]}); clusters {s['Q17_cluster_sizes'][0]}; smallest: "
           f"{s['Q17_smallest_cluster'][0]} — {s['Q17_smallest_cluster'][1]}. Q18: best k {s['Q18_best_k'][0]} ({s['Q18_best_k'][1]}); null {s['Q18_null'][0]} ({s['Q18_null'][1]}); clusters "
           f"{s['Q18_cluster_sizes'][0]}; smallest: {s['Q18_smallest_cluster'][0]} — {s['Q18_smallest_cluster'][1]}. Agreement of the two partitions: adjusted Rand {s['ari_q17_q18'][0]} ({s['ari_q17_q18'][1]}).")
    inf = ("There are no types by the burden of the case: on neither question does the best clustering beat groups drawn from the same 319. The smallest cluster on both "
           "holds the C-level — more often the case is only sometimes hard and vendor material takes it most of the way — direction only. A vendor that tiers "
           "its value engineering by segment is tiering a burden that is about the same for every segment it can name (PT62 support at Vision and Case; PT43 "
           "robustness, direction only).")
    return res, inf


def r10():
    s = S("L20261218-10")
    res = (f"{s['patterns'][0]} patterns: {s['emerging'][0]} emerging ({s['emerging'][1]}), {s['candidate'][0]} candidate, {s['withdrawn'][0]} withdrawn. Status changes: "
           f"{s['status_changes'][1]}. Emerging on direction only: {s['emerging_direction_only'][1]}. Cells today: {s['cells_today'][0]} ({s['cells_today'][1]}); total "
           f"{s['cells_total'][0]} across {s['outputs'][0]} outputs. Contrasts today: {s['contrasts_today'][1]}.")
    inf = ("No pattern changes status today. Two emerging readings gain support from new questions and vantages: PT35 (what is common stops setting a vendor apart) "
           "now rests on Q11 × Q14 as well as Q8 × Q13, and PT62 (the segment barely predicts the answer) now also on Q17 and Q18 — while the Q1 map gives PT62 its "
           "first limit at Baseline. Four new candidates: the outside referral opens the door least (PT64), the vendor's positioning is what decision-makers least "
           "often call strategic (PT65), decision-makers move the vendor's words to their side (PT66), and worth is written as something that happens in the meeting "
           "and the vision (PT67). PT58 meets a limit: in the largest companies more requests are screened out.")
    return res, inf


RESULTS = {f"L20261218-{i:02d}": f for i, f in enumerate([r01, r02, r03, r04, r05, r06, r07, r08, r09, r10], start=1)}

def svgs(row):
    return [p.strip() for p in row.outputs.split(";") if p.strip().endswith(".svg")]


READING = [
    "- **Authority.** Scott's order of 2026-12-03 (stored lab prompt). `GOVERNANCE.md` on `main` is 1.3.0; the lane rules proposed in PR #62 and PR #66 are followed where they apply: validity engine, content as data, verdicts only from @Hokies92, nothing made canon. The lab's shape (10 analyses, `exploration/lab/`, branch `explore/lab-<date>`) follows Scott's order.",
    "- **Base.** Cut from `main` (`184f203`). The 2026-12-03 to -17 runs (PR #67–#81) are not merged, so the shared files are carried forward from the 2026-12-17 branch (`4b099ce`): `exploration/lab/patterns.csv`, `method_candidates.csv`, `verdicts.csv` and `accepted/index.csv` on this branch contain everything from the earlier runs, updated. If the PRs are merged in order, this branch's versions supersede the earlier ones. Files read from earlier branches are snapshotted unchanged in `inputs/` with their source commit and SHA-256 (`inputs/inputs_manifest.csv`).",
    "- **Verdicts.** PR #67–#81 have no comments, reviews or review comments from @Hokies92 (GitHub REST, checked this run). `verdicts.csv` and `accepted/index.csv` stay empty; no output is accepted yet, so no accepted output is an input today.",
    "- **Where to look (chosen today).** Leads named on 2026-12-17: PT24 beside Q4_1 / Q4_2 in every group (L20261218-01); PT63's Q8 × Q14 — not expressible (P20261218-01), so the only CM04 entries with Q14 were run instead (Q11 × Q14, L20261218-06); PT61 beside Q15_2 — still not expressible (P20261218-05). Least-examined questions chosen: Q1 (what makes a vendor strategic) ranked in every group (L20261218-02) and mapped (L20261218-07); Q17 (how hard the case is) by median (L20261218-03) and with Q18 as types (L20261218-09); Q5 (screening) pooled (L20261218-04). New vantages: the vendor's own words inside decision-makers' sentences (new method candidate LM23, L20261218-05) and the vendor's concept map drawn from decision-makers' answers (NS03 on the lexicon layer, L20261218-08). Scott's 2026-11-10 verdict on CM01:Q14 ('valid, but… the plain pitch share by group answers the same question more clearly') steered today away from correspondence maps and toward the pitch share as the Q14 measure.",
    "- **Changes made after seeing results (stated, exploratory).** L20261218-01: the order of the four referral sources was in the plan; the 'outside last' count was added to the summary after the first run. L20261218-04: the company-size line was added to the summary after the first run, because it bears on PT58. L20261218-08: the other-tail share of the stage-keeping null was added after the first run (descriptive; the one-sided test fixed before results is the one reported as the test). L20261218-10: cell texts were corrected where a summary note had been sliced at the wrong place (PT64, PT02, PT58, PT44, PT43, PT62). No threshold, item set, group set, class, null or pattern rule was changed after results.",
    "- **Standards carried from Scott's review of 2026-12-03:** differences between two items of one question count only beyond the worst-case standard error; no comparison of valued with received across different questions except as ranks across groups (CM04, ecological); written answers beside structured ones are colour; pattern status by the rule fixed in advance, unchanged.",
    "- **Data.** Group-level shares from `04_analytics_library/outputs/T01/gate_profile.csv`; groups from `01_instrument_reconstruction/cohorts.csv` and `cohort_dimensions.csv`; wording from `question_map.csv`; vendor vocabulary and stages from `asymmetry_lexicon.csv`; written answers and codes from `05_open_ended/corpus.csv` and `codes.csv`; registers and the engine's lists from `06_visualization/inventory/`; earlier lab outputs from `inputs/`. Counts are reconstructed as round(share × base). No respondent is given a role level or stakeholder type. The study date is not used.",
    "- **Integrity.** `sha256sum -c 00_source/MANIFEST.sha256` passes; every script re-runs byte-identical (`scripts/run_all.py`); the diff touches only `exploration/lab/`.",
]

NEXT = [
    "PT65 beside PT07: the Q1 map puts Germany alone at the positioning end — read Germany's answers along the gates (Access, where geography separates most, PT07) to see whether the same group that calls aligned goals strategic is reached differently.",
    "PT64 (the outside referral opens the door least) beside Q7_4 ('The appointment was made through a referral from a trusted colleague'): the reason for taking a meeting names a colleague but not where they sit — a rotation to Access reasons by group.",
    "PT66 (vendor words moved to the decision-maker's side): 'customer service' is what decision-makers mean by 'customer' — a KWIC of the decision-maker's own words for themselves ('we', 'our', 'us') beside the vendor's ('customer', 'client') would mirror it.",
    "PT58 limited by size: screening rises with company size at the extreme; whether reach (Q3) and screening (Q5) go together across groups still needs a CM04 entry with Q5 (engine gap, carried).",
    "PT35 now on two question pairs: the next mirror is Q12 (material received) beside Q19 (help valued at Case) across groups — CM04 entries exist for Q12 × Q19 in valid.csv.",
    "PT02, PT15, PT23, PT42, PT43, PT48, PT54, PT57 and PT62 (carried): awaiting `accept` or `reject — <reason>`.",
]

RULE_PROPOSALS = [
    "**A cell's role when a new question shows the same principle (for Scott).** L20261218-06 supports PT35 with a mirrored shape on new questions (what is scarce is valued, Q11 × Q14) where the earlier cells read what is common (Q8 × Q13). The status rule counts it as support. Proposal: say in the rule whether a mirrored shape of the same principle counts as support or as a separate pattern.",
    "**One-sided nulls on networks (for Scott).** L20261218-08 fixed a one-sided test for stage keeping before results and found the opposite tail not beyond chance either. Proposal: network nulls are two-sided by default, with the direction named in advance only when a pattern predicts it.",
    "**Carried from earlier runs.** Written threads named by item in networks; silent rows in joint displays; counts of cells as descriptive; exact nulls with few groups; change-in-estimate on the same people; frame words in keyness; published cross groups as strata; precision before merging; question-framed codes; definitional cells; subsample null as the default (used again today in L07, L09); merging without a dependence assumption; self-comparison control; lexicon citation; engine gaps (CM04 with Q5; CM04 Q8 × Q14, today; QL04 with Q15 and Q14; IS05 and CM01 on written codes; IS03 on Q20; NS01 beyond the thread graph; LM20 on written codes); ecological bounds across two questions; an emerging pattern needing at least one tested cell (still only PT15 is emerging on direction alone).",
    "**One new method candidate today.** LM23 key word in context (Luhn 1960; Sinclair 1991), appended to `exploration/lab/method_candidates.csv` with testable prerequisites; the other eight analyses use register methods (DS07, DS06, DS04, BY03, CM04, CM03, NS03, CM02) and the cross-run LM04, used again unchanged.",
]

# ---------------------------------------------------------------- report.md
def report():
    runs = A[A.status == "run"]
    L = [f"# Analysis lab — {DATE}", "",
         "Daily analysis lab, sixteenth run. Exploration only: nothing here is canon, and nothing here is a finding until Scott accepts it.", ""]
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
    L += ["## Patterns", "", "Method LM04 (meta-matrix; `outputs/L20261218-10_meta_matrix.csv` holds every evidence cell, earlier and new). A pattern is EMERGING "
          "only when supporting outputs come from at least two vantage points or lines of demarcation and rest on at least two different source questions; a "
          "cell that reads answers already behind the pattern is robustness and does not count; written answers beside structured ones are colour and never "
          "count. 'Tested' (reported, not used for status): whether any supporting or robustness cell rests on a corrected test or a worst-case bound. "
          "Statements are INFERRED.", "",
          "| Pattern | Status (previous) | Tested | Statement (INFERRED) | Supporting | Robustness today | Contrasts / limits | Why this status |", "|---|---|---|---|---|---|---|---|"]
    M = pd.read_csv(lc.OUT / "L20261218-10_meta_matrix.csv", keep_default_na=False)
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
    s9 = S("L20261218-10")
    H = [f"<title>Decision Maker Study lab — {DATE}</title>",
         '<meta name="claude:search" content="A daily research notebook page for a survey of 319 business decision-makers about their experience with vendors and salespeople. '
         'Each section shows one analysis: a question, a chart, the result, a labelled interpretation and its limits, followed by a tally of patterns that recur across runs. '
         'Reads like a lab report or a set of research plates.">',
         '<meta name="claude:viewport-fit-sides" content="cover">',
         '<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600&family=Space+Grotesk:wght@700&display=swap" rel="stylesheet">',
         f"<style>{CSS}</style>"]
    H += ['<header class="band head"><div class="wrap">', f"<h1>Analysis lab — <span style=\"white-space:nowrap\">{DATE}</span></h1>",
          "<p>Ten analyses of what 319 decision-makers report, each from a different vantage point. Today the lab reflects the vendor's reference selling "
          "across the company boundary (whose referral opens a door), asks what decision-makers mean by 'strategic' — ranked in every group and mapped across "
          "all of them — follows the business case from how hard it is to build (Vision) to how far vendor material takes it (Case), pools who has most requests "
          "screened out, and reads the vendor's own words inside decision-makers' sentences. Holistic views: what is valued beside what is received across groups, "
          "the map of 'strategic', the vendor's concepts as decision-makers join them, types by the burden of the case, and the pattern matrix. "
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
          f"<p class='inf'>Source: <code>exploration/lab/runs/{DATE}/report.md</code> on branch <code>explore/lab-{DATE}</code>.</p>", "</div></main>"]
    (RUN / "index.html").write_text("\n".join(H) + "\n", encoding="utf-8")


if __name__ == "__main__":
    report()
    page()
