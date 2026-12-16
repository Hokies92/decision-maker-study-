#!/usr/bin/env python3
"""build_report.py — writes exploration/lab/runs/2026-12-15/report.md and index.html from committed files only: the catalogue
(analyses.csv), each output's summary and data files, exploration/lab/patterns.csv and method_candidates.csv. Every number in
the report and on the page is read from those files; readings are authored and tagged INFERRED. Structure carried from the
2026-12-14 run (commit 83960a2).
Usage: python3 -I exploration/lab/runs/2026-12-15/scripts/build_report.py  (after write_analyses.py and L01–L10)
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
    s = S("L20261215-01")
    res = (f"{s['cells'][0]} cells ({s['cells'][1]}); {s['definitional'][0]} definitional, excluded. The source flags {s['source_flags'][0]} cells "
           f"({s['source_flags_on_definitional'][0]} of them definitional). Re-tested under the lab's rules: {s['tested'][0]} cells; R15 fails in {s['r15_fails'][0]}. "
           f"Source flag holds (BH < 0.05): {s['both_differ'][0]}; source flag does not hold: {s['source_only'][0]}; source flag not testable: {s['source_flag_not_testable'][0]}; "
           f"lab finds a difference the source does not flag: {s['lab_only'][0]}; neither: {s['neither'][0]}. Decision stages (S5): {s['s5_tested'][1]} of {s['s5_tested'][0]} re-tests; "
           f"median uncertainty coefficient {s['s5_median_u'][0]}; largest {s['s5_largest_u'][0]}. S6: {s['s6_tested'][1]} of {s['s6_tested'][0]}.")
    inf = ("Read through the publisher's own flags, the Target tables say that kinds of decision-maker differ in many ways; under the lab's rules about half of the "
           "testable flags hold, and none of the differences the publisher missed appear. What holds is mostly composition — bigger companies by revenue and "
           "headquarters, the level mix by function and country, contact with salespeople by IT level — and, among decision stages, only budgets and RFP management "
           "by level. 'Authorizing purchases × level' is flagged by the source and does not hold. Knowing a decision-maker's segment removes about one per cent of "
           "the uncertainty about which decision stage they are in: a vendor's targeting keys say little about who decides what (PT42 robustness; new "
           "PT48 with the 2026-12-05 reading of the Q items).")
    return res, inf


def r02():
    s = S("L20261215-02")
    res = (f"{s['items'][0]} items ({s['items'][1]}). C-level (combined): {s['c_level_all'][0]}; {s['c_level_more_open_items'][0]} {s['c_level_more_open_items'][1]}; "
           f"merged toward 'less open' {s['c_level_all'][1]}; toward 'more open' {s['c_level_more_open_p'][0]} ({s['c_level_more_open_p'][1]}). By gate (less open): "
           f"{s['c_level_by_gate'][0]}. Control — each level as focal: {s['control_levels'][0]}. IT: {s['control_it'][0]}. Business: {s['control_bus'][0]}. "
           f"Lowest items toward 'less open': {s['lowest_item_p'][0]}. C-level most open: {s['c_level_most_open_items'][0]}.")
    inf = ("The top answers most favourably to vendors before the meeting too. C-level decision-makers lean more open in five of six comparisons — they accept "
           "more appointments, respond more to LinkedIn, Twitter and letters, act more on referrals and accept follow-on meetings more — and the merger toward "
           "'more open' holds without any assumption about how answers hang together. The one item that runs the other way is not theirs: more of their requests are "
           "screened out by staff. Every level below the top leans less open against someone (mostly against the C-level). PT43 now recurs at another gate on other "
           "questions (emerging), but the Access answers are those behind PT10; whether it is position or answer style is unknown (R04).")
    return res, inf


def r03():
    s = S("L20261215-03")
    res = (f"All 319: no purchase limit {s['all_no_limit'][0]} ({s['all_no_limit'][1]}). By level: {s['no_limit_by_level'][0]}. Unwilling to say, among those with a limit: "
           f"{s['unwilling_by_level'][0]}. Tests: {s['q20_tests'][0]}. Those who authorize purchases (overlapping stage group, shown only): no limit {s['authorizers_no_limit'][0]} "
           f"({s['authorizers_no_limit'][1]}). Stage groups: {s['stage_groups_no_limit'][0]}. S6 by business level: {s['s6_by_business_level'][0]}; {s['s6_tests'][0]} tests, "
           f"{s['s6_tests'][1]}; lowest {s['s6_lowest_p'][0]}.")
    inf = ("Two readings of authority pull apart. Taking part in decisions is spread down the org chart — among business decision-makers, vice presidents, "
           "directors and managers take part in choosing vendors and authorizing IT purchases about equally (nothing survives correction), which joins S5 in "
           "supporting PT42 (now emerging, with a limit). But the authority to buy without a limit does gather at the top: two in three C-level decision-makers "
           "report no purchase limit, against about two in five directors and managers (new candidate PT49). Those who authorize purchases are no more often "
           "limit-free than everyone else (about half), and about six in seven of those with a limit will not say what it is (PT16 robustness).")
    return res, inf


def r04():
    s = S("L20261215-04")
    res = (f"Bases: {s['bases'][0]}. Abstract (Q21): {s['abstract'][0]}. Sales team, best (Q22): {s['team_best'][0]}; worst (Q23): {s['team_worst'][0]}. Contact, best (Q24): "
           f"{s['contact_best'][0]}; worst (Q25): {s['contact_worst'][0]}. Clean comparison (Q21 against the team questions): {s['abstract_vs_team'][0]}. Separated beyond the "
           f"worst-case SE: {s['separated'][0]} comparisons.")
    inf = ("Asked in the abstract what sets a vendor apart, decision-makers spread their answers along the meeting, the vision and the business case. Remembering a "
           "real sales team, they go back to the meeting: the business case nearly vanishes from the best teams, and the vision from the worst, where the meeting "
           "takes more than four in ten answers (new candidate PT50). Asked about the person who carries the relationship, they answer about the relationship — "
           "the question sets the gate (PT33 robustness). What decision-makers say matters reaches further down the decision than what they remember vendors doing.")
    return res, inf


def r05():
    s = S("L20261215-05")
    res = (f"Answers: {s['answers'][0]}. Attribution: {s['who_mix'][0]}. Best team, single attribution by gate: {s['team_best_cross'][0]}. Worst team: {s['team_worst_cross'][0]}. "
           f"Best: {s['test_best'][0]} ({s['test_best'][1]}). Worst: {s['test_worst'][0]} ({s['test_worst'][1]}). Salesperson-attributed answers at the meeting: "
           f"{s['salesperson_at_meeting'][0]} ({s['salesperson_at_meeting'][1]}). Organisation-attributed at Relationship: {s['organisation_at_relationship'][0]} "
           f"({s['organisation_at_relationship'][1]}). Worst, salesperson at the meeting: {s['worst_salesperson_meeting_behaviours'][0]}.")
    inf = ("Asked about sales teams, decision-makers credit and blame the vendor organisation in about four answers in five; asked about the contact, the salesperson — "
           "whom they name is set by the question (PT33 robustness). Inside the worst team answers, the few that blame a salesperson sit at the meeting more often "
           "than those that blame the organisation — not knowing the business, not communicating, putting the sale first — while blame on the organisation spreads "
           "across the case, the relationship and no gate at all (PT46 robustness, located). In the best team answers the two do not separate, and best against "
           "worst is not separated either: a lead, not a pattern.")
    return res, inf


def r06():
    s = S("L20261215-06")
    res = (f"All 319: choosing vendors vs authorizing purchases {s['all_choose_vs_authorize'][0]} ({s['all_choose_vs_authorize'][1]}); choose without authorizing "
           f"{s['all_choose_not_authorize_bounds'][0]}; authorize without choosing {s['all_authorize_not_choose_bounds'][0]}; both {s['all_both_bounds'][0]} (Fréchet bounds). "
           f"Choosing leads in {s['choose_vs_authorize_robust_groups'][1].split(':')[0].replace('of ', 'of the ')}; robust in {s['choose_vs_authorize_robust_groups'][0]}. Budgets vs authorizing "
           f"{s['all_budgets_vs_authorize'][0]} ({s['all_budgets_vs_authorize'][1]}). Requirements vs choosing {s['all_requirements_vs_choose'][0]} ({s['all_requirements_vs_choose'][1]}). "
           f"By level: {s['level_choose_vs_authorize'][0]}.")
    inf = ("Inside one question the chooser and the signer are different populations. More decision-makers choose or recommend vendors than authorize purchases "
           "in nearly every kind of decision-maker, so at least one in seven of all 319 — and up to a third — choose without signing; the gap is widest for IT "
           "directors and managers and in the largest companies, and smallest at the C-level. A vendor that finds the signer has not found everyone who chooses "
           "(new candidate PT51). Among business decision-makers in IT decisions the same lean appears but does not pass the worst-case bound.")
    return res, inf


def r07():
    s = S("L20261215-07")
    res = (f"{s['pairs'][0]} pairs ({s['pairs'][1]}). Groups kept: {s['objects_by_question'][0]}. Target × later, k = 3: {s['target_vs_later'][0]}. Total below 0.05: "
           f"{s['target_vs_later_p05_total'][0]} ({s['target_vs_later_p05_total'][1]}). S5 today: {s['s5_today'][0]}. Most concordant: {s['most_concordant'][0]}.")
    inf = ("PT45 holds for the decision stages and softens for the rest of the Target gate. S5 again sorts the groups like no later question. Other 'who they are' "
           "questions — level, business decision-makers' IT stages, whom the company sells to — sort the groups into types that match some later questions more "
           "often than chance would (about four times as many pairs below 0.05 as expected), mostly at Access (responding to contact, screening, appointments), "
           "but no single pair survives correction. Who decision-makers are says something about how they are reached, little about what they experience after.")
    return res, inf


def r08():
    s = S("L20261215-08")
    res = (f"Total inertia {s['total_inertia'][0]} ({s['total_inertia'][1]}); against subsamples of the 319: {s['total_inertia_subsample_null'][0]} "
           f"({s['total_inertia_subsample_null'][1]}). Axes: {s['axis_shares'][0]}. Axis 1 answers: {s['axis1_answers'][0]}. Axis 2: {s['axis2_answers'][0]}. "
           f"Axis 1 groups: {s['axis1_groups'][0]}. Toward 'a differentiator': {s['differentiator_side'][0]}; the other way: {s['not_important_side'][0]}.")
    inf = ("On one map, the kinds of decision-maker barely separate on what sets a meeting apart: the spread is about what drawing groups from the same 319 "
           "gives (PT02 robustness). The one axis there is runs through two qualities — a meeting about the decision-maker's business problems and a meeting that is "
           "well structured and to the point — and asks whether they are a differentiator or only important (PT11 robustness). Business directors and "
           "companies that sell only to businesses lean toward 'differentiator'; the C-level, especially IT C-level, toward 'important, but not a differentiator' "
           "(PT36 robustness, direction only). One meeting done well, not one per persona.")
    return res, inf


def r09():
    s = S("L20261215-09")
    res = (f"{s['cells'][0]} cells ({s['cells'][1]}). Spearman, gap vs surprise: {s['spearman_gap_vs_surprise'][0]}. Top-5% overlap: {s['top5_overlap'][0]} "
           f"({s['top5_overlap'][1]}). Median group size: biggest gaps {s['top5_gap_median_n'][0]}; {s['top5_gap_median_n'][1]}. Top-5% surprise by gate: "
           f"{s['top5_surprise_by_gate'][0]}. By dimension: {s['top5_surprise_by_dimension'][0]}. Big gap, not surprising: {s['big_gap_not_surprising'][0]}. "
           f"Surprising, smaller gap: {s['surprising_small_gap'][0]}. Most surprising: {s['most_surprising'][0]}.")
    inf = ("Gap and surprise agree in rank overall, but not at the top: fewer than half of the most surprising departures are among the biggest gaps. The biggest "
           "gaps sit in small groups (a business manager, a revenue band, an industry of 26 to 31 people), where they are what sampling gives; the departures "
           "sampling cannot explain sit in large groups — IT against business on the IT problem, North America against Europe on the letter, the United States on "
           "referrals — and mostly at Access and along headquarters geography (PT07 and PT02 robustness; new candidate PT52). A vendor reading the biggest number in "
           "a segment table is usually reading noise.")
    return res, inf


def r10():
    s = S("L20261215-10")
    res = (f"{s['patterns'][0]} patterns: {s['emerging'][0]} emerging ({s['emerging'][1]}), {s['candidate'][0]} candidate, {s['withdrawn'][0]} withdrawn. Status changes: "
           f"{s['status_changes'][1]}. Emerging on direction only: {s['emerging_direction_only'][1]}. Cells today: {s['cells_today'][0]} ({s['cells_today'][1]}); total "
           f"{s['cells_total'][0]} across {s['outputs'][0]} outputs. Contrasts today: {s['contrasts_today'][1]}.")
    inf = ("Three readings now recur from another vantage on other questions. PT42 (taking part in decisions is spread below the top) gains S6 — with a limit: "
           "the authority to buy without a limit does gather at the top (PT49). PT43 (the top answers most favourably) gains the gates before the meeting, on answers "
           "PT10 already reads. PT48 (the publisher's flags overstate differences) is assembled across runs from the Q items (2026-12-05) and the Target gate "
           "(today). All three are flagged for Scott's eye. Five new candidates.")
    return res, inf


RESULTS = {f"L20261215-{i:02d}": f for i, f in enumerate([r01, r02, r03, r04, r05, r06, r07, r08, r09, r10], start=1)}

def svgs(row):
    return [p.strip() for p in row.outputs.split(";") if p.strip().endswith(".svg")]


READING = [
    "- **Authority.** Scott's order of 2026-12-03 (stored lab prompt). `GOVERNANCE.md` on `main` is 1.3.0; the lane rules proposed in PR #62 and PR #66 are followed where they apply: validity engine, content as data, verdicts only from @Hokies92, nothing made canon. The lab's shape (10 analyses, `exploration/lab/`, branch `explore/lab-<date>`) follows Scott's order.",
    "- **Base.** Cut from `main` (`184f203`). The 2026-12-03 to -14 runs (PR #67–#78) are not merged, so the shared files are carried forward from the 2026-12-14 branch (`83960a2`): `exploration/lab/patterns.csv`, `method_candidates.csv`, `verdicts.csv` and `accepted/index.csv` on this branch contain everything from the earlier runs, updated. If the PRs are merged in order, this branch's versions supersede the earlier ones. Files read from earlier branches are snapshotted unchanged in `inputs/` with their source commit and SHA-256 (`inputs/inputs_manifest.csv`).",
    "- **Verdicts.** PR #67–#78 have no comments, reviews or review comments from @Hokies92 (GitHub REST, checked this run). `verdicts.csv` and `accepted/index.csv` stay empty; no output is accepted yet, so no accepted output is an input today.",
    "- **Where to look (chosen today).** Leads named on 2026-12-14, all four taken: PT42 at the Case gate (Q20 by level) and in S6 by business level (L20261215-03); PT43 translated to Baseline and Access (LM18, L20261215-02); PT45 with the rest of the Target gate (LM19, L20261215-07); PT44/PT46 by the gate codes of the same answers (L20261215-05 — the contact questions cannot locate incidents, so the sales-team questions are read). New vantages: the publisher's own flags at Target, never read (identity, IS02); chooser against signer inside one question (mirror at Target, DS07 with Fréchet bounds); the gate layer against the abstract-vs-remembered line (QL01, one of the unseen pairs of L20261214-10); Q13 as one map (CM01, never drawn whole); and the vendor's eye on a segment table against Bayesian surprise (new LM20).",
    "- **Changes made after seeing results (stated, exploratory).** L20261215-02: the item p-values were first rounded to five decimals before merging (carried from L20261214-03), which turned two p-values below 0.000005 into zero; the script now keeps six significant digits. L20261214-03 had the same rounding (its smallest item p was 0.00003), so its smallest mergers (IT director 0.0012) may be off by up to about a sixth; not re-run today. L20261215-02: the merger toward 'more open' was added after the first run showed the C-level leaning that way. L20261215-04: three sales-team comparisons (abstract vs best team, abstract vs worst team, best vs worst team) were added after the first run showed that the contact questions' answers sit at Relationship by the question's frame. L20261215-08: the subsample null (without replacement from the 319, the proposal carried from 2026-12-13) was added after the first run showed the multinomial null too wide. L20261215-07: profiles cached (speed only). No threshold, item set or pattern rule was changed after results.",
    "- **Standards carried from Scott's review of 2026-12-03:** differences between two items of one question count only beyond the worst-case standard error; no comparison of valued with received across different questions; written answers beside structured ones are colour; pattern status by the rule fixed in advance, unchanged.",
    "- **Data.** Group-level shares from `04_analytics_library/outputs/T01/gate_profile.csv`; the publisher's significance comments from `02_data_inventory/significance.csv`; groups from `01_instrument_reconstruction/cohorts.csv` and `cohort_dimensions.csv`; wording from `question_map.csv`; fields from `06_visualization/inventory/data_register.csv`; written codes from `05_open_ended/codes.csv`; scales from `response_scales.csv`; registers and the engine's lists from `06_visualization/inventory/`; earlier lab outputs from `inputs/`. Counts are reconstructed as round(share × base). No respondent is given a role level or stakeholder type. The study date is not used.",
    "- **Integrity.** `sha256sum -c 00_source/MANIFEST.sha256` passes; every script re-runs byte-identical (`scripts/run_all.py`); the diff touches only `exploration/lab/`.",
]

NEXT = [
    "PT49 (authority without a limit at the top) beside PT42 (participation spread below the top): the same contrast at Access — are C-level decision-makers' meetings ones they can act on alone? Q7 reasons by level, read with Q20 by level side by side (never joined).",
    "PT50 (abstract reaches the case, memory stays at the meeting): the behaviour layer of Q21 against Q22/Q23 at the Case gate — which behaviours decision-makers name for the case in the abstract that never appear in remembered teams?",
    "PT51 (chooser ≠ signer): S6 for business decision-makers is not robust in any group; with S5's 'Requirements definition' the same mirror toward the start of the decision (requirements without choosing).",
    "PT52 (biggest gap ≠ surprise): run the surprise map on the written codes by frame (abstract, best, worst) — which behaviours depart from the whole more than the number of answers makes expected?",
    "PT48 (publisher's flags): Scott to say whether readings about the source's own reporting belong among the patterns, or in a separate list.",
    "PT02, PT15 and PT23 (carried), and today's PT42, PT43 and PT48 (newly emerging): awaiting `accept` or `reject — <reason>`.",
]

RULE_PROPOSALS = [
    "**Precision before merging (for Scott).** L20261215-02 found that rounding item p-values before merging can turn the smallest into zero. Proposal: data files keep p-values to six significant digits; rounding only for display.",
    "**Question-framed codes (for Scott).** L20261215-04 shows that the gate code of the contact questions (Q24, Q25) is set by the question (nearly every answer at 'Relationship'), and L20261215-05 that their attribution is (the salesperson). Proposal: a written-code comparison across questions states, before results, which codes the question itself fixes, and does not count those as findings.",
    "**Definitional cells (for Scott).** L20261215-01 found 11 source flags on cells where an item is crossed with the dimension it defines (e.g. revenue by revenue band). Proposal: the engine marks such cells (item × own dimension) as not_applicable.",
    "**Subsample null as the default for groups against the whole (carried from 2026-12-13, now used).** L20261215-08 shows the independent-draw null is too wide for groups drawn from the same 319 (observed spread below it); the subsample null corrects it. LM20 uses the finite-population form for the same reason.",
    "**Carried from earlier runs.** Merging without a dependence assumption (2026-12-14); self-comparison control (2026-12-14, used again today); lexicon citation (2026-12-14); engine gaps (no CM04 or QL04 with Q15; QL04 with Q14; IS05 and CM01 on written codes; IS03 on Q20; NS01 on graphs other than the thread graph, today); ecological bounds across two questions (P20261215-05); an emerging pattern needing at least one tested cell (now only PT15 is emerging on direction alone).",
    "**New method candidate (for Scott).** LM20 (Bayesian surprise map) is added to `exploration/lab/method_candidates.csv` with testable prerequisites; it stays a candidate until accepted. LM04 and LM18 were used again unchanged; LM19 again with the groups restricted per question.",
]

# ---------------------------------------------------------------- report.md
def report():
    runs = A[A.status == "run"]
    L = [f"# Analysis lab — {DATE}", "",
         "Daily analysis lab, thirteenth run. Exploration only: nothing here is canon, and nothing here is a finding until Scott accepts it.", ""]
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
    L += ["## Patterns", "", "Method LM04 (meta-matrix; `outputs/L20261215-10_meta_matrix.csv` holds every evidence cell, earlier and new). A pattern is EMERGING "
          "only when supporting outputs come from at least two vantage points or lines of demarcation and rest on at least two different source questions; a "
          "cell that reads answers already behind the pattern is robustness and does not count; written answers beside structured ones are colour and never "
          "count. 'Tested' (reported, not used for status): whether any supporting or robustness cell rests on a corrected test or a worst-case bound. "
          "Statements are INFERRED.", "",
          "| Pattern | Status (previous) | Tested | Statement (INFERRED) | Supporting | Robustness today | Contrasts / limits | Why this status |", "|---|---|---|---|---|---|---|---|"]
    M = pd.read_csv(lc.OUT / "L20261215-10_meta_matrix.csv", keep_default_na=False)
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
    s9 = S("L20261215-10")
    H = [f"<title>Decision Maker Study lab — {DATE}</title>",
         '<meta name="claude:search" content="A daily research notebook page for a survey of 319 business decision-makers about their experience with vendors and salespeople. '
         'Each section shows one analysis: a question, a chart, the result, a labelled interpretation and its limits, followed by a tally of patterns that recur across runs. '
         'Reads like a lab report or a set of research plates.">',
         '<meta name="claude:viewport-fit-sides" content="cover">',
         '<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600&family=Space+Grotesk:wght@700&display=swap" rel="stylesheet">',
         f"<style>{CSS}</style>"]
    H += ['<header class="band head"><div class="wrap">', f"<h1>Analysis lab — <span style=\"white-space:nowrap\">{DATE}</span></h1>",
          "<p>Ten analyses of what 319 decision-makers report, each from a different vantage point. Today the lab reads the Target gate as the study's "
          "publisher flagged it and re-tests it; turns 'signing authority is not at the top' to the purchase limit; asks whether the top answers most "
          "favourably before the meeting too; mirrors the chooser against the signer inside one question; and places what decision-makers write along the "
          "gates — in the abstract and in memory — and whom they blame where. Four holistic views: whether any 'who they are' question sorts decision-makers "
          "like their experience does, what sets a meeting apart as one map, where segments depart from the whole beyond what their size explains, and the "
          "pattern matrix. Exploration only: nothing here is a finding until Scott accepts it. Every number is read from a committed data file by a committed "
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
          f"<pre>accept {e(runs.iloc[0].output_id)}\nreject {e(runs.iloc[1].output_id)} — &lt;reason&gt;\naccept PT42</pre>",
          f"<p class='inf'>Source: <code>exploration/lab/runs/{DATE}/report.md</code> on branch <code>explore/lab-{DATE}</code>.</p>", "</div></main>"]
    (RUN / "index.html").write_text("\n".join(H) + "\n", encoding="utf-8")


if __name__ == "__main__":
    report()
    page()
