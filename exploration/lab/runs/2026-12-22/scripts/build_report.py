#!/usr/bin/env python3
"""build_report.py — writes exploration/lab/runs/2026-12-22/report.md and index.html from committed files only: the catalogue
(analyses.csv), each output's summary and data files, exploration/lab/patterns.csv and method_candidates.csv. Every number in
the report and on the page is read from those files; readings are authored and tagged INFERRED. Structure carried from the
2026-12-21 run (commit bc95812).
Usage: python3 -I exploration/lab/runs/2026-12-22/scripts/build_report.py  (after write_analyses.py and L01–L10)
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
    s = S("L20261222-01")
    res = (f"{s['items'][0]} ordinal items; groups: {s['groups'][0]}. The weekly group is less of one mind than the quarterly-to-monthly group on {s['weekly_less_consensus'][0]} of "
           f"{s['items'][0]} items (direction only; median {s['median_delta'][0]} consensus points) and puts more weight on the two end categories on {s['weekly_more_at_ends'][0]}; consensus "
           f"falls at each step of contact on {s['monotone_down'][0]}. p < 0.05 before correction: {s['p_below_05'][0]} ({s['expected_by_chance'][0]} expected by chance). Beyond BH: "
           f"{s['bh_below_05'][0]} — {s['bh_below_05'][1]}. By question (weekly lower / items): {s['by_question'][0]}. Largest drops: {s['largest_drops'][0]}; rises: {s['largest_rises'][0]}.")
    inf = ("Decision-makers who meet salespeople every week are less of one mind than those who meet them once a quarter or month — on three of every four questions, "
           "from how they respond to outreach to how they build the business case — and the difference clears correction on six items across Access, Vision and Case. "
           "More contact does not move the average experience (PT76) but spreads it toward the ends: the weekly group holds the strongest views both ways. PT81, first "
           "seen on vendor material and the vision-to-path question, now holds on outreach (Q3), on being taught a new approach (Q13), on building the case (Q17) and on "
           "the help that turns a vision into a plan (Q19).")
    return res, inf


def r02():
    s = S("L20261222-02")
    res = (f"All 319 — screening: {s['screened_all_319'][0]} ({s['screened_all_319'][1]}); one to five appointments a week {s['accept_one_to_five_all_319'][0]}; reasons: "
           f"{s['reasons_all_319'][0]}; already looking minus the salesperson's conversation {s['own_search_vs_conversation_all'][0]} ({s['own_search_vs_conversation_all'][1]}). Of "
           f"{s['groups'][0]} groups: own search ahead beyond the worst-case bound in {s['own_search_ahead_groups'][0]} ({s['own_search_ahead_groups'][1].split('; ')[1]}). Q5 median band: "
           f"{s['median_band_by_group'][0]}; 41%+ screened across groups {s['most_screened_range'][0]}; Q7_1 {s['looking_range'][0]}; Q7_7 {s['conversation_range'][0]}. Level: "
           f"{s['level'][0]}. Contact: {s['contact_frequency'][0]}. Shown only: {s['shown_only'][0]}.")
    inf = ("At the door the decision-maker does the searching. Six in ten take an appointment because they were already looking for what the vendor sells, against one in "
           "five because of the salesperson who called — the vendor's prospecting is the least of the four reasons read here in every group, and the decision-maker's own "
           "search leads it beyond the worst-case bound in 38 of 39. Meanwhile almost half have 41% or more of requests to meet screened out by staff, and nine in ten "
           "accept at most five appointments a week. The vendor's frame credits the meeting to prospecting and getting past the gatekeeper; read through Stigler's lens, "
           "the search cost sits with the decision-maker, who filters the vendors and arrives when they are ready. C-level and vice presidents screen most (about six in "
           "ten have 41%+ screened). The decision-maker holds back access as they hold back the limit (PT79; PT05, PT69, PT13 robustness).")
    return res, inf


def r03():
    s = S("L20261222-03")
    res = (f"All 319: {s['all_319'][0]}. Company size (presented to / shown the product / helped): {s['employees'][0]} — IS04 on the three classes {s['test_employees_classes'][0]}; "
           f"five options {s['test_employees_options'][0]}. Revenue (bands with n >= 25): {s['revenue'][0]} — three classes {s['test_revenue_classes'][0]}; five options "
           f"{s['test_revenue_options'][0]}. Presented to across size bands {s['presented_range_employees'][0]}; helped across revenue bands {s['helped_range_revenue'][0]} (shares only). "
           f"Shown only (n < 25): {s['shown_only'][0]}.")
    inf = ("The bigger customer does not get a different meeting. About six in ten are presented to in every company-size band and the agenda does not differ by size "
           "beyond chance (a difference of the size the test could detect is unlikely to have been missed); by revenue the test cannot be run under R15 and the shares "
           "move without a direction. Yesterday the salesperson's preparation leaned further to the vendor's side as companies grew (PT78); translated into the room, "
           "the agenda is the vendor's whatever the size — the preparation shifts, the meeting does not (PT78 limit; PT01, PT02 robustness).")
    return res, inf


def r04():
    s = S("L20261222-04")
    res = (f"All 319: {s['all_319'][0]}. Company size: {s['employees'][0]}. Revenue: {s['revenue'][0]}. Over {s['groups'][0]} groups — first: {s['first_by_item'][0]}; last: "
           f"{s['last_by_item'][0]}; demo last and below the fifth beyond the worst-case bound in {s['demo_last_apart'][0]}; first item ahead of the second beyond the bound: "
           f"{s['first_apart'][0]}. Q11_6 across groups {s['demo_range'][0]}; Q11_3 {s['issues_range'][0]}. Shown only: {s['shown_only'][0]}.")
    inf = ("Mirrored across the valued / received line: what makes a meeting valuable does not change with company size either. In every size and revenue band a "
           "salesperson who understands the business issues and helps think through a business problem rank at or near the top, and in every one of the 39 groups the "
           "compelling presentation or demo ranks last — the one thing the vendor brings to the meeting is the one thing decision-makers least count as value. The top "
           "is a near tie (no group's first item leads its second beyond the bound); the bottom is not. Valued and received stand side by side, never subtracted: "
           "decision-makers value understanding and receive presentations, at every size (PT23, PT29 robustness; PT78 mirror).")
    return res, inf


def r05():
    s = S("L20261222-05")
    res = (f"Threshold {s['threshold_bits'][0]} bits ({s['threshold_bits'][1]}). Level cells: {s['level_cells'][0]} ({s['level_cells'][1]}); over the threshold "
           f"{s['top5_level_cells'][0]} ({s['top5_level_cells'][1]}). Vice president: {s['vp_by_gate'][0]} — questions {s['vp_questions'][0]}; cells {s['vp_cells'][0]}. Manager: "
           f"{s['manager_by_gate'][0]} — {s['manager_questions'][0]}; {s['manager_cells'][0]}. Director: {s['director_by_gate'][0]}. C-level: {s['clevel_by_gate'][0]} — "
           f"{s['clevel_questions'][0]}. IT and business level groups: {s['split_groups'][0]}. Shown only: {s['shown_only'][0]}.")
    inf = ("The levels depart from all 319 in different rooms. Vice presidents depart past the door, and downward: material written for people like them and what "
           "they were looking for (Vision), and they almost never say a purchase stalled because they struggled to get others on board — the one level for whom the "
           "internal sale is not the obstacle. Managers depart at Target (less involved in setting budgets, authorizing, RFPs) and in the meeting: more of them call "
           "a compelling presentation or demo valuable and find meetings valuable — the performance plays to the level with least authority (new candidate PT82). "
           "C-level departures sit at the door (outreach, referrals). PT80's 'person keys differ past the door' holds for vice presidents, not for managers or C-level "
           "(PT80, PT39, PT10 robustness).")
    return res, inf


def r06():
    s = S("L20261222-06")
    res = (f"'Don't know / not applicable', all 319: {s['dont_know_all_319'][0]}; highest {s['dont_know_max_all'][0]} ({s['dont_know_max_all'][1]}); below one in twenty on "
           f"{s['dont_know_below_5pct'][0]} of 5. S5: {s['s5_6_screen_out'][0]} ({s['s5_6_screen_out'][1]}). Groups with none: {s['groups_with_zero_dont_know'][0]}. Highest group "
           f"shares: {s['highest_group_dont_know'][0]}. 'Other (please specify)': {s['other_all_319'][0]}; groups with none: {s['groups_with_zero_other'][0]}.")
    inf = ("Decision-makers say they know. Offered a way out on why a purchase stalled, how a business case gets built, what vendor material does for the case and "
           "their own purchase limit, at most about one in twenty-five takes it, and on the case questions one or two in a hundred. They also seldom write in an answer "
           "of their own, except on why a purchase stalled (about one in twenty). The vendor plans around a customer who does not yet know how they buy or what they "
           "can spend; the customers here report knowing — and, on the limit, choosing not to say (PT16). The uncertainty sits on the vendor's side of the table "
           "(new candidate PT83; PT16, PT03 robustness).")
    return res, inf


def r07():
    s = S("L20261222-07")
    res = (f"{s['questions'][0]} questions ({s['questions'][1]}); {s['pairs'][0]} pairs ({s['pairs'][1]}). Mean ARI same gate vs different gates: {s['same_vs_different_k3'][0]} "
           f"({s['same_vs_different_k3'][1]}); k = 4: {s['same_vs_different_k4'][0]} ({s['same_vs_different_k4'][1]}). Gate distance: rho {s['distance_rho_k3'][0]} "
           f"({s['distance_rho_k3'][1]}); k = 4 rho {s['distance_rho_k4'][0]} ({s['distance_rho_k4'][1]}). By distance: {s['by_distance_k3'][0]}. Inside each gate: "
           f"{s['inside_gate_k3'][0]}. Highest pairs: {s['highest_pairs'][0]}. Median ARI {s['median_ari_k3'][0]}.")
    inf = ("No segment stays a segment. Each question sorts the 39 kinds of decision-maker into three types; any two questions' types agree only a little above "
           "chance, and questions of the same gate agree no more than questions of different gates — inside Vision the six questions barely agree at all. Agreement "
           "drifts down with gate distance only in direction. The kinds of decision-maker who look alike on what salespeople arrive with are not the ones who look "
           "alike on material, on the agenda or on the case. A vendor's segment map holds for the question it was drawn on (new candidate PT84; contrasts PT45's "
           "decay along the gates and PT30's one arrangement; PT34 robustness).")
    return res, inf


def r08():
    s = S("L20261222-08")
    res = (f"{s['beliefs'][0]} beliefs; {s['analyses_linked'][0]} ({s['analyses_linked'][1]}). Never examined by id: {s['never_examined'][0]} — {s['never_examined'][1]}. Most examined: "
           f"{s['most_examined'][0]}. Examined with one operation only: {s['one_operation_only'][0]}. Home gate never reached: {s['home_gate_never_reached'][0]} — "
           f"{s['home_gate_never_reached'][1]}. Never examined by an output that supports an emerging pattern: {s['no_emerging_support'][0]} — {s['no_emerging_support'][1]}. "
           f"Ever read from the vendor's own vantage (identity): {s['identity_examined'][0]} of 28. Formal concepts: {s['concepts'][0]}.")
    inf = ("Inverted, the lab's record shows where it has not looked. Every vendor belief but one has been examined, most from several operations, but the lab's "
           "attention still follows the vendor's first question — who the right people are (L01) is examined twice as often as any other belief. Six beliefs have "
           "never been looked at by an output that supports an emerging pattern: the buying committee, the implementation handoff, risk, the account manager, "
           "win/loss and the salesperson working their own company for the customer — what happens after the meeting and around the decision. The emerging readings "
           "sit at the meeting and the case. The champion (L17) was named in early runs only in words and so reads as never examined (new candidate PT85; PT47 "
           "robustness).")
    return res, inf


def r09():
    s = S("L20261222-09")
    res = (f"Total inertia {s['total_inertia'][0]} ({s['total_inertia'][1]}). Axes: {s['axis_shares'][0]}. Axis 1 answers: {s['axis1_answers'][0]}. Axis 2 answers: {s['axis2_answers'][0]}. "
           f"Axis 1 groups: {s['axis1_groups'][0]}; by dimension {s['axis1_by_dimension'][0]}. Axis 2 groups: {s['axis2_groups'][0]}; by dimension {s['axis2_by_dimension'][0]}. "
           f"Level (axis 1 / axis 2): {s['level'][0]}. Most moved by referrals: {s['frequent_side'][0]}; least: {s['seldom_side'][0]}.")
    inf = ("As one map, referrals separate the kinds of decision-maker along two lines. The first is how much the org chart above and beside them moves them — a "
           "superior's or an inside colleague's referral taken frequently or only occasionally — and it runs by geography (the United States and North America "
           "toward frequently, Europe and Germany away) and by level, with vice presidents the most moved. The second is the outside colleague: taken frequently by "
           "C-level decision-makers and the smallest companies, rarely by the largest. The warm introduction is not one door-opener; whose referral counts depends "
           "on where the decision-maker sits (PT64 limit; PT24, PT07 robustness).")
    return res, inf


def r10():
    s = S("L20261222-10")
    res = (f"{s['patterns'][0]} patterns: {s['emerging'][0]} emerging ({s['emerging'][1]}), {s['candidate'][0]} candidate, {s['withdrawn'][0]} withdrawn. Status changes: "
           f"{s['status_changes'][1]}. Emerging on direction only: {s['emerging_direction_only'][0]} ({s['emerging_direction_only'][1]}). Cells: {s['cells_total'][0]} "
           f"({s['cells_total'][1]}); today {s['cells_today'][0]} ({s['cells_today'][1]}); patterns touched {s['patterns_touched_today'][0]}. Contrasts today: {s['contrasts_today'][1]}.")
    inf = ("PT79 — the information gap runs both ways — emerges: the decision-maker holds back the limit (Q20) and the access (Q5) the vendor works to get. Its new "
           "cell reads access rather than information and rests on no test, so it is flagged for Scott (cooling-off proposal). PT81 now holds on six questions with "
           "consensus beyond correction. Four new candidates: managers and the performance (PT82), decision-makers who say they know (PT83), no segment that stays a "
           "segment (PT84), and the lab's own blind spot after the meeting (PT85). Four contrasts mark limits: company size does not change the agenda (PT78), types "
           "do not decay along the gates (PT45) and do not repeat (PT30), and the outside colleague's referral matters at the top (PT64).")
    return res, inf


RESULTS = {f"L20261222-{i:02d}": f for i, f in enumerate([r01, r02, r03, r04, r05, r06, r07, r08, r09, r10], start=1)}


def svgs(row):
    return [p.strip() for p in row.outputs.split(";") if p.strip().endswith(".svg")]


READING = [
    "- **Authority.** Scott's order of 2026-12-03 (stored lab prompt). `GOVERNANCE.md` on `main` is 1.3.0; the lane rules proposed in PR #62 and PR #66 are followed where they apply: validity engine, content as data, verdicts only from @Hokies92, nothing made canon. The lab's shape (10 analyses, `exploration/lab/`, branch `explore/lab-<date>`) follows Scott's order.",
    "- **Base.** Cut from `main` (`184f203`). The 2026-12-03 to -21 runs (PR #67–#85) are not merged, so the shared files are carried forward from the 2026-12-21 branch (`bc95812`): `exploration/lab/patterns.csv`, `method_candidates.csv`, `verdicts.csv` and `accepted/index.csv` on this branch contain everything from the earlier runs, updated. If the PRs are merged in order, this branch's versions supersede the earlier ones. Files read from earlier branches (the 2026-12-21 patterns and meta-matrix; every run's catalogue 2026-12-03 to -21 for L20261222-08) are snapshotted unchanged in `inputs/` with their source commit and SHA-256 (`inputs/inputs_manifest.csv`).",
    "- **Verdicts.** PR #67–#85 have no comments, reviews or review comments from @Hokies92 (GitHub REST, checked this run). `verdicts.csv` and `accepted/index.csv` stay empty; no output is accepted yet, so no accepted output is an input today. Nineteen runs (190 analyses) now wait for a verdict.",
    "- **Where to look (chosen today).** Leads named on 2026-12-21: PT81 through an ordinal dispersion measure along contact frequency (L20261222-01); PT79 with the decision-maker's held-back access, Q5 (L20261222-02); PT78 rotated to the agenda (L20261222-03) and to what is valued (L20261222-04); PT80 by question for vice presidents and managers (L20261222-05). New lines: the 'don't know' answers along the gates (L20261222-06); partitions along the gates (L20261222-07); the vendor's own vocabulary as the lab's object (L20261222-08); the Q4 map, never drawn before (L20261222-09).",
    "- **Changes made after seeing results (stated, exploratory).** L20261222-03: the visual's title first printed a revenue test that R15 does not allow; it now says the test is not reported (wording only). L20261222-06: the S5 'Don't know' share is zero by design (a screen-out, `skip_logic.md` R03); a note saying so was added after the first run (no number changed). L20261222-02: a first run failed on reading the several-answer Q7 shares (a reader error, fixed by a helper; no result had been produced). PT79's new supporting cell was assigned after the result was seen, on the lead named before it; PT82–PT85 were assembled after seeing their results — flagged in their status reasons. No threshold, item set, group set, class, null or pattern rule was changed after results.",
    "- **Standards carried from Scott's review of 2026-12-03:** differences between two items of one question count only beyond the worst-case standard error; no comparison of valued with received across different questions except as ranks across groups (CM04, ecological) or as mirrors; written answers beside structured ones are colour; pattern status by the rule fixed in advance, unchanged.",
    "- **Data.** Group-level shares from `04_analytics_library/outputs/T01/gate_profile.csv`; groups from `01_instrument_reconstruction/cohorts.csv` and `cohort_dimensions.csv`; wording from `question_map.csv`; scales from `response_scales.csv`; vendor terms from `asymmetry_lexicon.csv`; registers and the engine's lists from `06_visualization/inventory/`; earlier lab outputs from `inputs/`. Counts are reconstructed as round(share × base). No respondent is given a role level or stakeholder type. The study date is not used.",
    "- **Integrity.** `sha256sum -c 00_source/MANIFEST.sha256` passes; every script re-runs byte-identical (`scripts/run_all.py`); the diff touches only `exploration/lab/`.",
]

NEXT = [
    "PT81 (weekly contact spreads answers): the spread may come from who meets salespeople weekly (more C-level, more Europe-headquartered: PT19). Read consensus along contact inside level (Mantel–Haenszel-style strata on the top box, LM21) to see whether contact or the person carries it.",
    "PT82 (the performance plays to managers): rotate to the written answers — do the Phase 5 codes for demos and presentations appear in the answers of respondents? (concept only; no level can be given to a respondent, so only the whole corpus can be read; colour, never support).",
    "PT84 (no segment stays a segment): the near-chance agreement may come from k = 3 forced on flat profiles; read the same pairs with a profile-distance correlation (Mantel test on group distance matrices) to separate 'no shared types' from 'no shared distances'.",
    "PT85 (the lab's blind spot after the meeting): aim the next runs at L18 (buying committee: Q15_4, Q15_5), L21 (risk: Q15_3), L25 (account manager: Q24, Q25 codes) and L19 (implementation: Q15_6, Q19).",
    "PT79 (emerging on access and information): Scott's call on whether held-back access belongs in the reading; the cooling-off proposal would hold it at candidate until a later run.",
    "Engine gaps carried: Q9, Q10, Q16, Q19 top-box fields; CM04 with Q7; CM04 Q8 × Q14 (P20261221-03).",
]

RULE_PROPOSALS = [
    "**Cooling-off for same-run emergence (for Scott; carried, now with a second case).** PT79 emerged today on a cell assigned after its result, on a lead named the day before. Proposal (unchanged): a pattern can become emerging only from cells of an earlier run, or by Scott's verdict.",
    "**Link vendor views by id (for Scott).** L20261222-08 links an analysis to a vendor belief only when its vendor view names a lexicon id; early runs named some beliefs in words ('champion'). Proposal: a `lexicon_ids` column in each run's catalogue, filled by the script, so coverage readings do not depend on wording.",
    "**Merge PT73 into PT01 (for Scott; carried).** Both rest on Q8 and Q14.",
    "**Carried from earlier runs.** Breadth of an evidence cell; same-day robustness; __topbox fields for Q9, Q10, Q16 (P20261220-02) and Q19; NODF as a register method; Fréchet bounds as a standard DS07 output; whether a broad cell over many questions blocks later support on each of them (PT62); a cell's role when a new question shows the same principle; one-sided nulls on networks; counts of cells as descriptive; subsample null as the default (used again today in L09); engine gaps (CM04 with Q5, Q7; CM04 Q8 × Q14; QL04 with Q15 and Q14; IS05 and CM01 on written codes; IS03 on Q20); an emerging pattern needing at least one tested cell (PT15 and now PT79 are emerging on direction alone).",
    "**No new method candidate today.** LM04, LM08, LM11, LM19 and LM20 used again unchanged; the other five analyses use register methods (EC02, IS04, DS06, SM02, CM01 — CM01 on Q4 for the first time). Three proposals not run: coorientation (needs a vendor-side survey), requisite variety (duplicate of L20261212-09), importance–performance (blocked by R01).",
]

# ---------------------------------------------------------------- report.md
def report():
    runs = A[A.status == "run"]
    L = [f"# Analysis lab — {DATE}", "",
         "Daily analysis lab, twentieth run. Exploration only: nothing here is canon, and nothing here is a finding until Scott accepts it.", ""]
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
    L += ["## Patterns", "", "Method LM04 (meta-matrix; `outputs/L20261222-10_meta_matrix.csv` holds every evidence cell, earlier and new). A pattern is EMERGING "
          "only when supporting outputs come from at least two vantage points or lines of demarcation and rest on at least two different source questions; a "
          "cell that reads answers already behind the pattern is robustness and does not count; written answers beside structured ones are colour and never "
          "count. 'Tested' (reported, not used for status): whether any supporting or robustness cell rests on a corrected test or a worst-case bound. "
          "Statements are INFERRED.", "",
          "| Pattern | Status (previous) | Tested | Statement (INFERRED) | Supporting | Robustness today | Contrasts / limits | Why this status |", "|---|---|---|---|---|---|---|---|"]
    M = pd.read_csv(lc.OUT / "L20261222-10_meta_matrix.csv", keep_default_na=False)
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
    s9 = S("L20261222-10")
    H = ["<!DOCTYPE html>", '<html lang="en">', "<head>", '<meta charset="utf-8">', '<meta name="viewport" content="width=device-width, initial-scale=1">',
         f"<title>Decision Maker Study lab — {DATE}</title>",
         '<meta name="claude:search" content="A daily research notebook page for a survey of 319 business decision-makers about their experience with vendors and salespeople. '
         'Each section shows one analysis: a question, a chart, the result, a labelled interpretation and its limits, followed by a tally of patterns that recur across runs. '
         'Reads like a lab report or a set of research plates.">',
         '<meta name="claude:viewport-fit-sides" content="cover">',
         '<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600&family=Space+Grotesk:wght@700&display=swap" rel="stylesheet">',
         f"<style>{CSS}</style>", "</head>", "<body>"]
    H += ['<header class="band head"><div class="wrap">', f"<h1>Analysis lab — <span style=\"white-space:nowrap\">{DATE}</span></h1>",
          "<p>Ten analyses of what 319 decision-makers report, each from a different vantage point. Today the lab asks whether weekly contact with salespeople "
          "splits decision-makers' answers on every question, who does the searching at the door, whether the bigger customer gets a different agenda or values "
          "something else in a meeting, which questions carry the levels' departures, and how often decision-makers say they do not know. Holistic views: whether "
          "the kinds of decision-maker sort the same way from gate to gate, the vendor's own vocabulary as the lab has examined it, whose referral moves whom as one "
          "map, and the pattern matrix. "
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
