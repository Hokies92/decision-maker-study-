#!/usr/bin/env python3
"""build_report.py — writes exploration/lab/runs/2026-12-21/report.md and index.html from committed files only: the catalogue
(analyses.csv), each output's summary and data files, exploration/lab/patterns.csv and method_candidates.csv. Every number in
the report and on the page is read from those files; readings are authored and tagged INFERRED. Structure carried from the
2026-12-18 run (commit c34fc19).
Usage: python3 -I exploration/lab/runs/2026-12-21/scripts/build_report.py  (after write_analyses.py and L01–L10)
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
    s = S("L20261221-01")
    res = (f"All 319: {s['all_319'][0]} ({s['all_319'][1]}); the vendor's products in any form (options 1–3) {s['vendor_products_all_319'][0]} ({s['vendor_products_all_319'][1].split('; ')[1]}). "
           f"Presented to above helped beyond the worst-case bound in {s['presented_exceeds_helped_robust'][0]} of {s['groups'][0]} groups ({s['presented_exceeds_helped_robust'][1].split('; ')[1]}); "
           f"presented to a majority beyond the Wilson interval in {s['presented_majority'][0]}. Across groups: presented to {s['presented_range'][0]}; helped {s['helped_range'][0]}; products in any form "
           f"{s['vendor_products_range'][0]}. Most helped: {s['highest_helped'][0]}. Most presented to: {s['highest_presented'][0]}. Level (presented to / shown the product / helped): {s['level'][0]}. "
           f"Country: {s['country'][0]}. Shown only (n < 25): {s['shown_only'][0]}.")
    inf = ("In the room the agenda is the vendor's. Six in ten of all 319 say the majority of their sales calls present the vendor's products or launch a prepared pitch on a key "
           "word; about one in seven say they are helped — their challenges understood, suggestions offered, a partner in their initiative. Counting the middle answer (the vendor "
           "helping them see how its products would work), more than eight in ten describe a meeting about the vendor's products in some form. Being presented to exceeds being "
           "helped beyond the worst-case bound in all but one group and is never reversed; even the most-helped groups reach only about a quarter. Translated from Agree (what the "
           "salesperson arrives knowing) to Vision (what the meeting is about), the vendor's side leads again: PT73 now rests on Q8 and Q14 and emerges; Q14 also carries PT01, so "
           "the two readings say one thing from two gates (merge proposed).")
    return res, inf


def r02():
    s = S("L20261221-02")
    res = (f"{s['tests'][0]} tests ({s['tests'][1]}). Beyond BH: {s['bh_below_05'][0]} — {s['bh_below_05'][1]}. p < 0.05 before correction: {s['p_below_05'][1]}. "
           f"Shares low → high — level ({s['shares_level'][1].split(': ')[1]}): {s['shares_level'][0]}. Employees: {s['shares_employees'][0]}. Revenue ({s['shares_revenue'][1].split(': ')[1]}): "
           f"{s['shares_revenue'][0]}. Person–paper pairs: same sign {s['pairs_same_sign'][0]} of 12; with at least one member beyond BH {s['pairs_tested_together'][0]}; with both "
           f"{s['pairs_both_tested'][0]}. Level: {s['pairs_level'][0]}. Employees: {s['pairs_employees'][0]}. Revenue: {s['pairs_revenue'][0]}.")
    inf = ("Going up company size and revenue, salespeople more often arrive knowing their own company and products — from about half of decision-makers in the smaller bands to "
           "about three in four in the largest — and no more often knowing the decision-maker's specific business or issues, which stay at about a quarter or less. The paper does "
           "not follow: no statement about vendor material trends along any line, and no person–paper pair moves together with both members beyond correction; along level nothing "
           "trends at all. PT74's 'one voice' is a pattern across mixed groups, not a co-movement along any ordered line (PT74 limit). New candidate PT78: the larger the "
           "customer's company, the more the salesperson's preparation leans to the vendor's side.")
    return res, inf


def r03():
    s = S("L20261221-03")
    res = (f"Asked (all 319) — 'Frequently': {s['asked_frequently'][0]} ({s['asked_frequently'][1].split(', all 319: ')[1]}); at least occasionally: {s['asked_at_least_occasionally'][0]}; "
           f"'Frequently' across groups: {s['asked_group_range'][0]}. Q7_4 referral from a trusted colleague as the reason an appointment was made: {s['q7_4'][0]} ({s['q7_4'][1].split('; ')[1]}). "
           f"Volunteered — codable answers: {s['codable_answers'][0]}; vendor-vocabulary (lexicon) codes on Q21–Q25: {s['lexicon_codes'][0]} ({s['lexicon_codes'][1]}). "
           f"B-PROVEN (track record, references) {s['b_proven'][0]} answers: {s['b_proven'][1]}. B-HONEST {s['b_honest'][0]}: {s['b_honest'][1]}. B-RELATIONSHIP {s['b_relationship'][0]}: "
           f"{s['b_relationship'][1]}. B-PERSONAL {s['b_personal'][0]}: {s['b_personal'][1]}.")
    inf = ("Asked, a referral opens the door: nearly all decision-makers initiate a meeting at least occasionally after a superior's referral and most after a colleague's inside "
           "the company; about half do so frequently after a superior's. Volunteered, the vendor's concept never appears: not one of the written answers that carry a "
           "vendor-vocabulary code was coded 'introductions'. What stands nearest — a proven record and references — appears mainly when decision-makers say in the abstract what "
           "sets a vendor apart and almost never in a remembered relationship; in remembered best relationships continuity carries that place. Asked and volunteered differ on "
           "purpose: the referral is a door-opener decision-makers acknowledge when asked, not a reason they give when they describe a vendor (colour beside PT69; PT75, PT24, "
           "PT64 robustness).")
    return res, inf


def r04():
    s = S("L20261221-04")
    res = (f"All 319: {s['all_319'][0]}. 'Occasionally' alone above half: {s['occasionally_majority'][0]}. Along contact frequency (low → high) — 'Frequently': {s['top_contactfreq'][0]}; "
           f"'Occasionally' or 'Frequently': {s['top2_contactfreq'][0]}. Along level (manager → C-level) — 'Frequently': {s['top_level'][0]}; 'Occasionally' or 'Frequently': "
           f"{s['top2_level'][0]}. Steps beyond the Wilson rule: {s['steps_shown'][0]} of 12 — {s['steps'][0]}.")
    inf = ("Meetings mostly happen 'occasionally': on all three questions 'Occasionally' alone is the answer of more than half (PT12). Along contact frequency one measure steps "
           "beyond the conservative rule — only just (the two intervals clear each other by about a thousandth): among those who meet salespeople weekly, about four in ten frequently choose the vendor who turned a vision into a clear path to value, "
           "against two in ten of those who meet them quarterly to monthly. Valuable meetings and accepted follow-ons rise in the same direction but inside the intervals. Along "
           "level, vice presidents are lowest on all three — they least often find meetings valuable, accept follow-ons, or choose the vendor who built the path (PT13, PT39 "
           "robustness). This limits PT76: more contact does not make meetings better, but those who meet salespeople most often more often choose the vendor who builds the path "
           "with them (one support for new pattern PT81).")
    return res, inf


def r05():
    s = S("L20261221-05")
    res = (f"All 319 — the salesperson: {s['vendor_side_all_319'][0]}; the decision-maker: {s['decision_maker_side_all_319'][0]}; kept among those with a limit "
           f"{s['kept_among_with_limit_all_319'][0]} ({s['kept_among_with_limit_all_319'][1].split('; ', 1)[1]}). Of {s['groups'][0]} groups: 'knows my specific business' a minority "
           f"beyond the interval in {s['business_known_minority_groups'][0]}; most of those with a limit keep it beyond the interval in {s['kept_majority_groups'][0]} ({s['kept_majority_groups'][1]}); "
           f"both at once in {s['both_sides_groups'][0]}. Ranges: kept {s['kept_range'][0]}; knows my business {s['business_range'][0]}. Level: {s['level'][0]}. Function: {s['function'][0]}. "
           f"Most often shared: {s['lowest_kept'][0]}.")
    inf = ("Each side holds what the other needs. The salesperson arrives frequently knowing its own company and products and seldom the decision-maker's specific business. The "
           "decision-maker holds the purchase limit the vendor qualifies on: about half have one, and of those about six in seven will not say what it is — at least seven in ten "
           "keep it in every group. Vice presidents with a limit all keep it; C-level decision-makers most often have none. The vendor's frame of asymmetry — 'the customer "
           "knows more than ever' — sees one side; the other side is the business and the budget the salesperson has not learned and is not told (new candidate PT79; PT16, "
           "PT49, PT73 robustness).")
    return res, inf


def r06():
    s = S("L20261221-06")
    res = (f"Departure rate per cell by gate — {s['rate_by_gate'][0]} (highest family: {s['highest_family_by_gate'][0]}). Person keys: NODF {s['person_nodf'][0]} ({s['person_nodf'][1]}); "
           f"{s['person_rates'][0]} ({s['person_rates'][1].split('; ', 1)[1]}); only past Access: {s['person_later_without_access'][1]}. Firm keys: NODF {s['firm_nodf'][0]} "
           f"({s['firm_nodf'][1]}); {s['firm_rates'][0]}; only past Access: {s['firm_later_without_access'][1]}; only at Access: {s['firm_access_only'][1]}. Geography: NODF "
           f"{s['geography_nodf'][0]} ({s['geography_nodf'][1]}); {s['geography_rates'][0]}. Contact: NODF {s['contact_nodf'][0]} ({s['contact_nodf'][1]}); {s['contact_rates'][0]}.")
    inf = ("Who differs at the door is a matter of the firm and of geography; who differs past it is a matter of the person. Geography departs from all 319 in about half of its "
           "Access cells and far less later; the firm keys depart mostly at Access and almost never at Case. The person keys — function and level — depart at least as often at "
           "Agree as at Access, and four of them (vice presidents and managers, overall and among business decision-makers) depart only past Access. No family is nested beyond "
           "its null, and geography is far less nested than chance: each country and region departs on its own questions (PT70). A vendor's segment key changes meaning along the "
           "gates: territory and firmographics mark who differs at the door, level and function who differs in the room (new candidate PT80; PT77, PT07 robustness; PT02 limit).")
    return res, inf


def r07():
    s = S("L20261221-07")
    res = (f"Total inertia {s['total_inertia'][0]} ({s['total_inertia'][1]}). Axes: {s['axis_shares'][0]}. Axis 1 answers: {s['axis1_answers'][0]}. Axis 1 groups: {s['axis1_groups'][0]}; "
           f"by dimension {s['axis1_by_dimension'][0]}. Axis 2 answers: {s['axis2_answers'][0]}. Axis 2 groups: {s['axis2_groups'][0]}; by dimension {s['axis2_by_dimension'][0]}. Level "
           f"(axis 1 / axis 2): {s['level'][0]}. Toward 'relevant, written for me': {s['relevant_side'][0]}; the other way: {s['other_side'][0]}.")
    inf = ("The map of vendor material runs along conviction more than direction. Axis 1 separates groups who strongly agree the material is what they were looking for, written "
           "for people like them, easy to share and relevant — C-level decision-makers (IT C-level most of all), France and the weekly-contact group — from those who answer more "
           "moderately, vice presidents furthest. Axis 2 sets strong answers either way (strongly agree it is useless or style over substance, strongly disagree it is written for "
           "them) against plain agreement; it is carried most by those who meet salespeople weekly, then vice presidents and the public sector. Segments differ on the paper beyond "
           "the subsample null (PT62 limit); the level line repeats C-level's better and vice presidents' worse experience (PT43, PT39 robustness); the weekly group's strong "
           "answers both ways join today's Q16 step in new pattern PT81.")
    return res, inf


def r08():
    s = S("L20261221-08")
    res = (f"Complex: {s['complex'][0]} ({s['complex'][1]}). Q-vector: {s['q_vector'][0]}. q = 1: {s['q1'][0]} ({s['q1'][1]}). q = 2: {s['q2'][0]} ({s['q2'][1]}). Highest-dimension "
           f"readings: {s['top_dimension'][1]}. Backbone questions (readings held): {s['backbone_questions'][0]}. Pairs held together: {s['backbone_pairs'][0]}. By gate: "
           f"{s['readings_by_gate'][0]}. Isolated: {s['isolated'][0]}. Most eccentric: {s['most_eccentric'][0]}. Gates spanned by emerging readings: {s['emerging_span'][0]}.")
    m = pd.read_csv(lc.OUT / "L20261221-10_meta_matrix.csv", keep_default_na=False)
    ev = m[(m.output_id == "L20261221-08") & (m.pattern_id == "PT41")].evidence.iloc[0]
    inf = (f"Topologically, the lab's readings about decision-makers are not one structure but separate islands ({ev.split(' (the smallest')[0].replace('at q = 0 the readings fall into ', '')}): "
           "the readings on the survey's questions, the readings on the written answers, and the two readings on referrals (Q4), which share no question with anything else. No "
           "reading holds both a written and a structured question — the two worlds the lab keeps apart by rule stay apart in its evidence (PT41 robustness). Inside the structured "
           "island the readings join only about as much as a fixed-margins complex would, through a few heavily used questions — what the salesperson arrives with (Q8), what makes "
           "a meeting valuable and differentiating (Q11, Q13), the material (Q12) and who builds the case (Q18). The backbone runs through Agree and Vision; Target and Baseline "
           "hold almost nothing. The most eccentric readings hold questions that no other single reading shares with them. A reading about the lab's evidence, not about decision-makers.")
    return res, inf


def r09():
    s = S("L20261221-09")
    res = (f"All cells: {s['cells'][0]} ({s['cells'][1]}); CONTRASTS share {s['overall_contrasts_share'][0]} ({s['overall_contrasts_share'][1]}). By operation (with vs without): "
           f"{s['contrasts_by_operation'][0]}. Out of sample ({s['cells_new'][1]}): {s['contrasts_by_operation_new'][0]}. Identity outputs {s['identity_outputs'][0]} "
           f"({s['identity_outputs'][1]}); since 2026-12-16 {s['identity_new'][0]} ({s['identity_new'][1]}). SUPPORTS by operation: {s['supports_by_operation'][0]}. Beyond BH: "
           f"{s['bh_below_05'][1]} (all cells); {s['bh_below_05_new'][1]} (new cells).")
    inf = ("Five runs on, the vendor's own vantage still finds limits far less often than the turned views: about one in fifty identity cells contrasts the reading it bears on, "
           "against about one in five of the rest, beyond correction. But 'never' no longer holds: one identity cell produced since 2026-12-16 now contrasts, and out of sample "
           "the gap points the same way without clearing correction. Rotation finds limits more often than outputs without it, in sample (direction only after BH) and out of "
           "sample (before correction). PT59 holds as 'rarely', not 'never' (PT59 robustness and limit; a reading about the lab's evidence).")
    return res, inf


def r10():
    s = S("L20261221-10")
    res = (f"{s['patterns'][0]} patterns: {s['emerging'][0]} emerging ({s['emerging'][1]}), {s['candidate'][0]} candidate, {s['withdrawn'][0]} withdrawn. Status changes: "
           f"{s['status_changes'][1]}. Emerging on direction only: {s['emerging_direction_only'][1]}. Cells today: {s['cells_today'][0]} ({s['cells_today'][1]}); total "
           f"{s['cells_total'][0]} across {s['outputs'][0]} outputs. Contrasts today: {s['contrasts_today'][1]}.")
    inf = ("Two readings emerge today. PT73 — the salesperson arrives knowing the vendor's side — now rests on Q8 and, translated to the agenda, Q14; because Q14 also carries "
           "PT01, the two say one thing from two gates, and a merge is proposed. PT81 — those who meet salespeople weekly answer from the ends of the scale — emerges by the rule "
           "from two outputs of today's run that were joined after both results were seen: for Scott's eye, and the reason for a proposed cooling-off rule. New candidates: PT78 "
           "(the bigger the customer's company, the more product-prepared the salesperson), PT79 (the information gap runs both ways), PT80 (the person keys differ past the door, "
           "firm and geography at it). Limits met: PT74 (no co-movement along ordered lines), PT76 (choosing the vendor who built the path rises with contact), PT02 (the person "
           "keys do not settle past Access), PT62 (the material map has structure), PT59 ('never' becomes 'rarely').")
    return res, inf


RESULTS = {f"L20261221-{i:02d}": f for i, f in enumerate([r01, r02, r03, r04, r05, r06, r07, r08, r09, r10], start=1)}


def svgs(row):
    return [p.strip() for p in row.outputs.split(";") if p.strip().endswith(".svg")]


READING = [
    "- **Authority.** Scott's order of 2026-12-03 (stored lab prompt). `GOVERNANCE.md` on `main` is 1.3.0; the lane rules proposed in PR #62 and PR #66 are followed where they apply: validity engine, content as data, verdicts only from @Hokies92, nothing made canon. The lab's shape (10 analyses, `exploration/lab/`, branch `explore/lab-<date>`) follows Scott's order.",
    "- **Base.** Cut from `main` (`184f203`). The 2026-12-03 to -20 runs (PR #67–#84) are not merged, so the shared files are carried forward from the 2026-12-20 branch (`02447d3`): `exploration/lab/patterns.csv`, `method_candidates.csv`, `verdicts.csv` and `accepted/index.csv` on this branch contain everything from the earlier runs, updated. If the PRs are merged in order, this branch's versions supersede the earlier ones. Files read from earlier branches (2026-12-20 and, for L20261221-06, the IN02 cells of 2026-12-13, `d3171f1`) are snapshotted unchanged in `inputs/` with their source commit and SHA-256 (`inputs/inputs_manifest.csv`).",
    "- **Verdicts.** PR #67–#84 have no comments, reviews or review comments from @Hokies92 (GitHub REST, checked this run). `verdicts.csv` and `accepted/index.csv` stay empty; no output is accepted yet, so no accepted output is an input today. Eighteen runs (180 analyses) now wait for a verdict.",
    "- **Where to look (chosen today).** Leads named on 2026-12-20: PT73's second question — moved from Q13 (what is valued) to Q14 (the agenda received), because PT73 is about what is received (L20261221-01); PT74 along ordered lines (L20261221-02); PT77 inside each family of segment keys (L20261221-06); PT75 with Q4 beside the coders' frame (L20261221-03). New lines: the three frequency questions the trend method could not read, through the register's top box (L20261221-04); both sides of the information gap (L20261221-05); the paper as one map (L20261221-07); the lab's readings as a topology (new method candidate LM27, L20261221-08); PT59 re-read five runs on, in and out of sample (L20261221-09).",
    "- **Changes made after seeing results (stated, exploratory).** L20261221-08: a first run kept cells that list more than three questions one by one (e.g. a trend over 70 measures); a few broad readings (PT54, PT02, PT57, PT62 among them) then contained nearly every other reading and every eccentricity was zero by construction. The rule already left out ranges over more than three questions; it was tightened to leave out any cell naming more than three questions, however written, before publication. L20261221-02: a first run labelled a person–paper pair 'tested' when only one member cleared BH; the label now reads 'one side tested' or 'both tested' (wording only; no threshold changed). PT81 was assembled after both of its supporting results (L20261221-04, -07) were seen — flagged in its status reason. No threshold, item set, group set, family, class, null or pattern rule was changed after results otherwise.",
    "- **Standards carried from Scott's review of 2026-12-03:** differences between two items of one question count only beyond the worst-case standard error; no comparison of valued with received across different questions except as ranks across groups (CM04, ecological) or as mirrors; written answers beside structured ones are colour; pattern status by the rule fixed in advance, unchanged.",
    "- **Data.** Group-level shares from `04_analytics_library/outputs/T01/gate_profile.csv`; groups from `01_instrument_reconstruction/cohorts.csv` and `cohort_dimensions.csv`; wording from `question_map.csv` and `asymmetry_lexicon.csv`; written codes from `05_open_ended/codes.csv`; registers and the engine's lists from `06_visualization/inventory/`; earlier lab outputs from `inputs/`. Counts are reconstructed as round(share × base). No respondent is given a role level or stakeholder type. The study date is not used.",
    "- **Integrity.** `sha256sum -c 00_source/MANIFEST.sha256` passes; every script re-runs byte-identical (`scripts/run_all.py`); the diff touches only `exploration/lab/`.",
]

NEXT = [
    "PT81 (weekly contact, answers from the ends of the scale) rests on a descriptive step and one map axis: an ordinal dispersion measure (LM11 Tastle–Wierman consensus) along contact frequency on every grid question would say whether weekly contact polarises answers in general.",
    "PT78 (the bigger the company, the more product-prepared the salesperson): rotate to the agenda (Q14 classes by company size and revenue) and to what is valued (Q11 by size), to see whether the larger customer also gets presented to more.",
    "PT80 (the person keys differ past the door): rank the Agree and Vision questions that carry the vice president and manager departures (IN02 cells by item) — which part of the room differs for them.",
    "PT79 (the gap runs both ways): add the decision-maker's other held-back resource — access, Q5 (requests screened out) — beside what the salesperson brings at Access (EC01/EC02 lens).",
    "PT73 and PT01: a merge decision for Scott (rule proposals).",
    "Engine gaps carried: Q9, Q10, Q16, Q19 top-box fields; CM04 with Q7; CM04 Q8 × Q14 (P20261221-03).",
]

RULE_PROPOSALS = [
    "**Merge PT73 into PT01 (for Scott).** Both now rest on Q8 and Q14: PT01 'what happens in the room is organised around the vendor', PT73 'the salesperson arrives knowing the vendor's side, not the decision-maker's'. Proposal: keep PT01 as the reading and carry PT73's two-sided wording into it, or keep both with a cross-reference.",
    "**Cooling-off for same-run emergence (for Scott).** PT81 emerged on the day it was proposed, from two outputs of one run joined after both results were seen. Proposal: a pattern first seen today can become emerging only on a later run, or by Scott's verdict.",
    "**Breadth of an evidence cell (for Scott).** The Q-analysis showed that cells naming many questions make a few broad readings contain all others. Proposal: an LM04 field giving each cell's number of questions, so topology and network readings filter by a rule in the matrix rather than in each script.",
    "**Carried from earlier runs.** Same-day robustness; __topbox fields for Q9, Q10, Q16 (P20261220-02) and Q19; NODF as a register method; Fréchet bounds as a standard DS07 output; whether a broad cell over many questions blocks later support on each of them (PT62); a cell's role when a new question shows the same principle; one-sided nulls on networks; counts of cells as descriptive; subsample null as the default (used again today in L07); engine gaps (CM04 with Q5, Q7; CM04 Q8 × Q14; QL04 with Q15 and Q14; IS05 and CM01 on written codes; IS03 on Q20); an emerging pattern needing at least one tested cell (still only PT15 is emerging on direction alone).",
    "**One new method candidate today.** LM27 Q-analysis (Atkin 1974; Atkin 1977; Freeman 1980; Johnson 1983), appended to `exploration/lab/method_candidates.csv` with testable prerequisites; LM04, LM06, LM22 and LM26 used again unchanged; the other five analyses use register methods (DS01, DS03, QL04, EC01, CM01). One proposal not run as a duplicate (P20261221-02: the Q8–Q12 map concordance was answered on 2026-12-11).",
]

# ---------------------------------------------------------------- report.md
def report():
    runs = A[A.status == "run"]
    L = [f"# Analysis lab — {DATE}", "",
         "Daily analysis lab, nineteenth run. Exploration only: nothing here is canon, and nothing here is a finding until Scott accepts it.", ""]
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
    L += ["## Patterns", "", "Method LM04 (meta-matrix; `outputs/L20261221-10_meta_matrix.csv` holds every evidence cell, earlier and new). A pattern is EMERGING "
          "only when supporting outputs come from at least two vantage points or lines of demarcation and rest on at least two different source questions; a "
          "cell that reads answers already behind the pattern is robustness and does not count; written answers beside structured ones are colour and never "
          "count. 'Tested' (reported, not used for status): whether any supporting or robustness cell rests on a corrected test or a worst-case bound. "
          "Statements are INFERRED.", "",
          "| Pattern | Status (previous) | Tested | Statement (INFERRED) | Supporting | Robustness today | Contrasts / limits | Why this status |", "|---|---|---|---|---|---|---|---|"]
    M = pd.read_csv(lc.OUT / "L20261221-10_meta_matrix.csv", keep_default_na=False)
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
    s9 = S("L20261221-10")
    H = ["<!DOCTYPE html>", '<html lang="en">', "<head>", '<meta charset="utf-8">', '<meta name="viewport" content="width=device-width, initial-scale=1">',
         f"<title>Decision Maker Study lab — {DATE}</title>",
         '<meta name="claude:search" content="A daily research notebook page for a survey of 319 business decision-makers about their experience with vendors and salespeople. '
         'Each section shows one analysis: a question, a chart, the result, a labelled interpretation and its limits, followed by a tally of patterns that recur across runs. '
         'Reads like a lab report or a set of research plates.">',
         '<meta name="claude:viewport-fit-sides" content="cover">',
         '<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600&family=Space+Grotesk:wght@700&display=swap" rel="stylesheet">',
         f"<style>{CSS}</style>", "</head>", "<body>"]
    H += ['<header class="band head"><div class="wrap">', f"<h1>Analysis lab — <span style=\"white-space:nowrap\">{DATE}</span></h1>",
          "<p>Ten analyses of what 319 decision-makers report, each from a different vantage point. Today the lab follows the salesperson from what they "
          "arrive knowing into the agenda of the meeting, asks whether the person and the paper move together as companies grow, sets introductions as asked beside "
          "introductions as volunteered, reads the three frequency questions along contact, and looks at both sides of the information gap. Holistic views: who "
          "differs at the door and who differs past it, by family of segment key; the vendor's material as one map; the lab's readings as a topology; whether the "
          "vendor's own vantage still finds no limits; and the pattern matrix. "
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
