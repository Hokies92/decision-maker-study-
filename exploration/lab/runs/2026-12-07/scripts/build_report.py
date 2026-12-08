#!/usr/bin/env python3
"""build_report.py — writes exploration/lab/runs/2026-12-07/report.md and index.html from committed files only: the catalogue
(analyses.csv), each output's summary and data files, exploration/lab/patterns.csv and method_candidates.csv. Every number in
the report and on the page is read from those files; readings are authored and tagged INFERRED. Structure carried from the
2026-12-06 run (commit e478f21).
Usage: python3 -I exploration/lab/runs/2026-12-07/scripts/build_report.py  (after write_analyses.py and L01–L10)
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


def after(note, key):
    return note.split(key, 1)[1].strip() if key in note else note


# ---------------------------------------------------------------- results (numbers from files) and readings (INFERRED)
def r01():
    s = S("L20261207-01")
    m = o("L20261207-01", "q6_means").set_index("cohort")

    def g(c):
        r = m.loc[c]
        return f"{float(r['mean']):.2f} ({float(r.boot_lo):.2f}–{float(r.boot_hi):.2f}, median {float(r['median']):g})"
    res = (f"All 319: mean {float(s['all_mean'][0]):.2f} appointments a week ({after(s['all_mean'][1], 'interval').split(';')[0]}); median {s['all_median'][0]}; most common "
           f"answer {s['all_mode'][0]} ({pc(after(s['all_mode'][1], 'share'))}). {pc(s['all_share_0_or_1'][0])} accept none or one; {pc(s['all_share_5_plus'][0])} five or more. "
           f"Without the single answer of 80 the mean is {float(s['all_mean_without_largest'][0]):.2f}. The mean exceeds the median in {s['groups_mean_above_median'][0]} of "
           f"{s['groups_usable'][0]} groups. By level: C-level {g('C-LEVEL-C-LEVEL')}, manager {g('C-LEVEL-MANAGER')}, director {g('C-LEVEL-DIRECTOR')}, vice president "
           f"{g('C-LEVEL-VICE-PRESIDENT')}. By headquarters: United States {g('C-COUNTRY-UNITED-STATES')}, Germany {g('C-COUNTRY-GERMANY')}, France "
           f"{g('C-COUNTRY-FRANCE')}, United Kingdom {g('C-COUNTRY-UNITED-KINGDOM')}.")
    inf = ("The 'average decision-maker' accepts nearly three appointments a week; the typical one accepts two, and the most common answer is one. A plan built on "
           "the average is built on a person who is rarer than the mean suggests: a small number who take many meetings lift it. The level and geography lines "
           "repeat PT10 (C-level most reachable), PT13 (vice presidents least) and PT07 (geography) on a new measure of the same Q6 answers — robustness, not "
           "new recurrence. US-headquartered decision-makers accept about one and a half a week; German- and British-headquartered about four.")
    return res, inf


def r02():
    s = S("L20261207-02")
    res = (f"{pc(s['never_met_share'][0])} accept no appointments: absent from every vendor's meetings. Those accepting none or one are "
           f"{pc(s['low_0_1_share_of_decision_makers'][0])} of decision-makers but {pc(s['low_0_1_share_of_appointments'][0])} of appointments "
           f"({pc(after(s['low_0_1_share_of_appointments'][1], ':'))} without the largest answer); those accepting five or more are {pc(s['high_5plus_share_of_decision_makers'][0])} "
           f"of decision-makers and {pc(s['high_5plus_share_of_appointments'][0])} of appointments ({pc(after(s['high_5plus_share_of_appointments'][1], ':'))} without it). "
           f"Half of all appointments come from {pc(s['top_share_for_half_of_appointments'][0])} of decision-makers. By level (share of decision-makers → share of "
           f"appointments): {s['level_mix'][0]}. By region: {s['region_mix'][0]}. Of 39 usable groups, {s['groups_over_represented'][0]} are over-represented in meetings and "
           f"{s['groups_under_represented'][0]} under-represented beyond the bootstrap interval.")
    inf = ("If a vendor's meetings come from decision-makers in proportion to the meetings they accept, what a vendor learns in meetings is learned mostly from "
           "the minority who take many — more C-level, more Europe-headquartered, more of those in weekly contact — and least from the near-half who take one or "
           "none, from vice presidents and directors, and from US-headquartered firms. This is the friendship paradox in a sales calendar: the customer a vendor "
           "meets is, on average, a heavier meeting-taker than the customer it does not. It answers part of the long-standing proposal 'what does a vendor never "
           "see' (P20261206-04) from data, under a stated model (PT19, new candidate).")
    return res, inf


def r03():
    s = S("L20261207-03")
    c = o("L20261207-03", "costs").set_index("item")
    res = (f"Q12, share agreeing: too much material to sort {pc(c.loc['Q12_2', 'share'])}, style over substance {pc(c.loc['Q12_4', 'share'])}, much of it useless "
           f"{pc(c.loc['Q12_1', 'share'])}, scan then bin {pc(c.loc['Q12_8', 'share'])}, information comes from other sources {pc(c.loc['Q12_9', 'share'])}; on the saving side, "
           f"easy to share inside the company {pc(c.loc['Q12_3', 'share'])}, relevant and useful {pc(c.loc['Q12_5', 'share'])}, what I was looking for at that time "
           f"{pc(c.loc['Q12_7', 'share'])}, written for people like me {pc(c.loc['Q12_6', 'share'])}. {s['q12_pairs_robust'][0]} of 36 pairs differ beyond the worst-case "
           f"SE; the two highest (sort, style) sit above relevance, fit and timing. Q17: developing a business case is challenging or needs help for "
           f"{pc(s['q17_challenging'][0])} (very easy {pc(after(s['q17_challenging'][1], 'Very easy').strip(chr(39) + ' '))}). Q18: built most or all of the case themselves "
           f"{pc(s['q18_most_or_all_self'][0])}; simple or limited customization {pc(after(s['q18_most_or_all_self'][1], 'customization'))}. IT vs business: "
           f"{after(s['function_tests'][1], 'BH-significant:').split(';')[0]} of {s['function_tests'][0]} tests differ after BH.")
    inf = ("Seen as transaction costs, vendor material does both: it saves some work (most can share it, about half find it relevant) and makes more (three in "
           "four have too much to sort and find it more style than substance). The statements decision-makers agree with most are the ones that describe work "
           "the material creates. Building the case is hard for nearly nine in ten; but 'most build it themselves' (PT03's wording) overstates — under three in "
           "ten do most or all of it. IT and business decision-makers do not differ. Robustness for PT03 on Q12; a new supporting question (Q17); a contrast on its "
           "wording.")
    return res, inf


def r04():
    s = S("L20261207-04")
    res = (f"Decision-makers with a codable answer: best {s['n_best_respondents'][0]}, worst {s['n_worst_respondents'][0]}, abstract (Q21) "
           f"{s['n_differentiator_respondents'][0]}. Of {s['behaviours'][0]} behaviours: {s['satisfiers'][0]} satisfiers ({s['satisfiers'][1]}); {s['dissatisfiers'][0]} "
           f"dissatisfiers ({s['dissatisfiers'][1]}); {s['both_sides'][0]} on both sides; {s['rare'][0]} rare. Top three in the best: {s['top_best'][0]}; in the worst: "
           f"{s['top_worst'][0]}.")
    inf = ("The worst is not the best turned upside down. What wins is knowing the decision-maker's business, solving their problem, staying over time and "
           "bringing the vendor's organisation; what loses is a salesperson who puts their sale before the decision-maker's needs — named by about a third of "
           "those describing their worst — and disrespect. Those two are almost never praised when present; they are noticed when absent (Kano's 'must-be'). "
           "'Knows my business' leads the best and is second in the worst: the one behaviour that cuts both ways. A vendor that only fixes its loss reasons "
           "removes the dissatisfiers and still has not done what wins (PT20, new candidate; written answers only).")
    return res, inf


def r05():
    s = S("L20261207-05")
    res = (f"Answers that climb past the attribute to a consequence or value: abstract (Q21) {pc(s['climb_differentiator'][0])} ({s['climb_differentiator'][1].split(';')[0]}), "
           f"best {pc(s['climb_best'][0])} ({s['climb_best'][1].split(';')[0]}), worst {pc(s['climb_worst'][0])} ({s['climb_worst'][1].split(';')[0]}). Best vs worst separated "
           f"beyond the worst-case SE: {'yes' if s['best_vs_worst_separated'][0] == 'True' else 'no'}; abstract vs best: "
           f"{'yes' if s['differentiator_vs_best_separated'][0] == 'True' else 'no'}. Answers reaching a value: {s['value_answers'][1]}. Climbing answers in the best are about "
           f"{s['climbing_behaviours_best'][0]}; in the worst about {s['climbing_behaviours_worst'][0]}.")
    inf = ("When a relationship went well, decision-makers write about what it did for them (solved the problem, knew the business); when it went badly, they "
           "describe what the vendor or salesperson was — pushy, unresponsive — and rarely what it cost them, though the coding frame would count 'wasted my "
           "time' as a consequence. A vendor reading complaints learns about its manner, not about the damage; reading praise, it learns about outcomes. Same "
           "written answers as PT14 (best as 'we', worst as 'they'), seen through another layer: robustness.")
    return res, inf


def r06():
    s = S("L20261207-06")
    res = (f"{s['fields_audited'][0]} asked structured fields audited; {s['experience_asked_of_all_319'][0]} of {s['experience_fields'][0]} experience fields (Baseline to "
           f"Case) were asked of all 319 (bases {s['experience_bases'][0]}); the only subsets are screener splits by function ({s['subset_fields'][0].split(': ')[1]}). Groups "
           f"with n >= 25 carrying results, by gate: {s['usable_groups_by_gate'][0]}. Written questions not audited: {s['written_questions'][1]}.")
    inf = ("The study has no funnel. Every decision-maker answered every gate, so what it says about Vision and Case comes from all 319 — including the 9% who "
           "accept no appointments and the near-half who accept one or none (L20261207-01, -02). A vendor learns about later gates only from those who reached "
           "them with it. This is the vantage the study offers that a vendor's own records cannot: the Case as told by people the vendor may never have met.")
    return res, inf


def r07():
    s = S("L20261207-07")
    res = (f"{s['asked_fields'][0]} asked fields classified ({s['not_classified'][0]} not classified: {s['not_classified'][1]}). By level: {s['by_level'][0]}. Of "
           f"{s['experience_fields'][0]} experience fields, {s['experience_ordinal_or_lower'][0]} are nominal, binary or ordinal; {s['experience_mean_usable'][0]} permits a "
           f"mean ({s['mean_usable_fields'][1]}). Ordinal fields by gate: {s['ordinal_by_gate'][0]}.")
    inf = ("The decision-maker's experience, as asked, can be counted and put in order, not averaged — with one exception, the number of appointments. A vendor "
           "dashboard that averages how 'satisfied' or 'engaged' customers are imposes a scale the customer never answered on. Shares and orders are the honest "
           "unit; every lab analysis uses them, and this audit says why.")
    return res, inf


def r08():
    s = S("L20261207-08")
    p = o("L20261207-08", "pca_by_question")
    res = (f"{s['questions'][0]} questions, {s['groups'][0]} groups. Spread of groups (pp): {s['spread_pp_by_question'][0]}. Share of spread on the first component: "
           f"{s['pc1_share_by_question'][0]}. Most separated line, noise-adjusted (letter, ratio): {s['most_separated_by_question'][0]} — function on "
           f"{int((p.most_separated_dimension == 'D-FUNCTION').sum())}, headquarters country or region on {s['questions_led_by_geography'][0]} ({s['questions_led_by_geography'][1]}), "
           f"level on {int(p.most_separated_dimension.str.startswith('D-LEVEL').sum())}. Raw range (favours dimensions with many small groups): {s['widest_dimension_by_question'][0].split(' (')[0]}.")
    inf = ("Who the decision-maker is matters, but not along one line. Geography separates groups most on what makes a vendor strategic (Q1), how they can be "
           "reached (Q3) and how vendor material lands (Q12). From the reasons for taking a meeting (Q7) through what a valuable meeting is (Q11) and why a purchase "
           "is dropped (Q15) to what shapes a plan (Q19), IT vs business separates them most — partly by content (Q7 names an 'IT problem'). Q12 at Vision spreads "
           "groups about as much as Q3 at Access: a limit on PT02's 'mainly at Access'. No test (groups share people); ratios are approximate and inflated.")
    return res, inf


def r09():
    s = S("L20261207-09")
    res = (f"{s['patterns'][0]} patterns: {s['emerging'][0]} emerging ({s['emerging'][1]}), {s['candidate'][0]} candidate, {s['withdrawn'][0]} withdrawn. Status changes: "
           f"{s['status_changes'][1]}. Emerging on direction only: {s['emerging_direction_only'][1]}. Today's cells: {s['cells_today'][0]} ({s['cells_today'][1]}) on "
           f"{s['patterns_touched_today'][0]} patterns. All cells: {s['cells_total'][0]} ({s['cells_total'][1]}) across {s['outputs'][0]} outputs.")
    inf = ("No pattern changed status. PT03 gains a new supporting question (Q17) and now rests on a worst-case bound (tested), with a contrast on its word "
           "'most'. PT07 gains Q1 (Baseline) but meets its strongest contrast yet: function, not geography, separates groups on half the questions. PT02 meets a "
           "limit at Vision. Most of today's cells are robustness: Q6 seen as a mean and as a meeting-weighted mix re-reads answers that already support PT07, "
           "PT10 and PT13. Two new candidates: PT19 (what a vendor meets is not who decision-makers are) and PT20 (the worst is not the mirror of the best).")
    return res, inf


def r10():
    s = S("L20261207-10")
    res = (f"{s['objects'][0]} patterns × {len(s['attributes'][1].split('; '))} vantage attributes; {s['concepts'][0]} formal concepts. Attribute frequency: "
           f"{s['attribute_frequency'][0]}. Largest shared vantages: {s['largest_nontrivial_concepts'][0][:420]}… Written-only patterns: {s['patterns_written_only'][1]}; "
           f"structured patterns with written colour: {s['structured_with_written_colour'][1].split(' —')[0]}. Line × gate combinations no pattern holds: "
           f"{s['unseen_line_gate_pairs'][0]}.")
    inf = ("The lab has mostly looked along cohort lines and along the gates, with structured answers: every emerging pattern was seen that way. It has hardly "
           "looked along valued vs received (one pattern, by the review standard of 2026-12-03), and best vs worst and abstract vs remembered exist only in the "
           "written answers. No emerging pattern has written support, by design. The blind spots are not in the data but in the lab's choice of vantage: the "
           "next runs should look at Access and Agree from the best-vs-worst and valued-vs-received sides (through P6.S11's joint display, PR #63, where the rules "
           "allow it).")
    return res, inf


RESULTS = {f"L20261207-{i:02d}": f for i, f in enumerate([r01, r02, r03, r04, r05, r06, r07, r08, r09, r10], start=1)}


def svgs(row):
    return [p.strip() for p in row.outputs.split(";") if p.strip().endswith(".svg")]


READING = [
    "- **Authority.** Scott's order of 2026-12-03 (stored lab prompt). `GOVERNANCE.md` on `main` is 1.3.0; the lane rules proposed in PR #62 and PR #66 (§14) are followed where they apply: validity engine, content as data, verdicts only from @Hokies92, nothing made canon. The lab's shape (10 analyses, `exploration/lab/`, branch `explore/lab-<date>`) follows Scott's order.",
    "- **Base.** Cut from `main` (`184f203`). The 2026-12-03 to -06 runs (PR #67–#70) are not merged, so the shared files are carried forward from the 2026-12-06 branch (`e478f21`): `exploration/lab/patterns.csv`, `method_candidates.csv`, `verdicts.csv` and `accepted/index.csv` on this branch contain everything from the earlier runs, updated. If the PRs are merged in order, this branch's versions supersede the earlier ones. Files read from earlier branches are snapshotted unchanged in `inputs/` with their source commit and SHA-256 (`inputs/inputs_manifest.csv`).",
    "- **Verdicts.** PR #67, #68, #69 and #70 have no comments, reviews or review comments from @Hokies92 (GitHub REST, checked this run). `verdicts.csv` and `accepted/index.csv` stay empty; no output is accepted yet, so no accepted output is an input today.",
    "- **Where to look (chosen today).** Methods the lab had never used: seven from `method_register.csv` (DS05, EC03, MK02, QL01, SM01, MT01, CM03) and two new candidates (LM07, LM08); LM04 again, unchanged. Questions and layers not yet read closely: Q6 as a count, Q12 with Q17, the means–end layer of the written answers. The recurring proposal 'what does a vendor never see?' is answered in part from data (L20261207-02).",
    "- **Validity.** One planned analysis was moved to proposal only during the run: the response audit of the written questions (who falls silent about the worst) — the engine has no SM01 combination for written fields, so it is P20261207-03 and none of its numbers are reported. L20261207-06 audits the structured fields only.",
    "- **Standards carried from Scott's review of 2026-12-03:** differences between two items of one question, or two frames written by the same people, count only beyond the worst-case standard error; no comparison of valued with received across different questions; pattern status by the rule fixed in advance, unchanged.",
    "- **Data.** Group-level shares from `04_analytics_library/outputs/T01/gate_profile.csv`; groups from `01_instrument_reconstruction/cohorts.csv`; written answers' codes from `05_open_ended/codes.csv`; registers from `06_visualization/inventory/`; earlier lab outputs from `inputs/`. Counts are reconstructed as round(share × n). No respondent is given a role level or stakeholder type. The study date is not used.",
    "- **Integrity.** `sha256sum -c 00_source/MANIFEST.sha256` passes; every script re-runs byte-identical (`scripts/run_all.py`); the diff touches only `exploration/lab/`.",
]

NEXT = [
    "Look along the lines the lab has barely used (L20261207-10): best vs worst and valued vs received at Access and Agree. Valued vs received across questions needs Scott's ruling or P6.S11's joint display (PR #63).",
    "PT19 rests on one question and a stated model. A second vantage: Q10 (follow-on meetings) or Q5 (screening) describe who a vendor keeps meeting — a several-answer or frequency question read the same way, one question at a time.",
    "PT07 vs function (L20261207-08): geography separates groups on Q1, Q3, Q12; function on Q7, Q11, Q13, Q15, Q19. A corrected test per question (IS04 with BH) would show which of these survive.",
    "PT20: is 'puts my needs before their sale' the written side of Q14 (agenda centred on the vendor's products)? Shown side by side by concept only (R08).",
]

RULE_PROPOSALS = [
    "**Engine gap (for Scott).** SM01 has no combination for written fields, so a response audit of Q21–Q25 (non-answers, refusals) cannot run (P20261207-03). Proposal: add written fields to SM01's formats through a fix/ branch to `scripts/p6_build_inventory.py`.",
    "**New method candidates (for Scott).** LM07 (size-biased distribution) and LM08 (formal concept analysis) are added to `exploration/lab/method_candidates.csv` with testable prerequisites; they stay candidates until accepted.",
    "**Pattern status (carried from 2026-12-06).** An emerging pattern should need at least one supporting or robustness cell on a corrected test or a worst-case bound. Today only PT12 is emerging on direction alone.",
]


# ---------------------------------------------------------------- report.md
def report():
    runs = A[A.status == "run"]
    L = [f"# Analysis lab — {DATE}", "",
         "Daily analysis lab, fifth run. Exploration only: nothing here is canon, and nothing here is a finding until Scott accepts it.", ""]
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
    L += ["## Patterns", "", "Method LM04 (meta-matrix; `outputs/L20261207-09_meta_matrix.csv` holds every evidence cell, earlier and new). A pattern is EMERGING "
          "only when supporting outputs come from at least two vantage points or lines of demarcation and rest on at least two different source questions; a "
          "cell that reads answers already behind the pattern is robustness and does not count; written answers beside structured ones are colour and never "
          "count. 'Tested' (reported, not used for status): whether any supporting or robustness cell rests on a corrected test or a worst-case bound. "
          "Statements are INFERRED.", "",
          "| Pattern | Status (previous) | Tested | Statement (INFERRED) | Supporting | Robustness today | Contrasts / limits | Why this status |", "|---|---|---|---|---|---|---|---|"]
    M = pd.read_csv(lc.OUT / "L20261207-09_meta_matrix.csv", keep_default_na=False)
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
          "(`accept PT19`, `reject PT20 — <reason>`).", ""]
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
    s9 = S("L20261207-09")
    H = [f"<title>Decision Maker Study lab — {DATE}</title>", '<meta name="claude:viewport-fit-sides" content="cover">',
         '<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600&family=Space+Grotesk:wght@700&display=swap" rel="stylesheet">',
         f"<style>{CSS}</style>"]
    H += ['<header class="band head"><div class="wrap">', f"<h1>Analysis lab — <span style=\"white-space:nowrap\">{DATE}</span></h1>",
          "<p>Ten analyses of what 319 decision-makers report, each from a different vantage point. Today looks through methods the lab had not used: who a vendor "
          "actually meets (weighted by the appointments decision-makers accept), what vendor material costs the decision-maker, whether the worst relationship "
          "is the mirror of the best, and where the lab itself has not yet looked. Exploration only: nothing here is a finding until Scott accepts it. Every "
          "number is read from a committed data file by a committed script; readings marked INFERRED are interpretation.</p>",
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
          f"<pre>accept {e(runs.iloc[0].output_id)}\nreject {e(runs.iloc[1].output_id)} — &lt;reason&gt;\naccept PT19</pre>",
          f"<p class='inf'>Source: <code>exploration/lab/runs/{DATE}/report.md</code> on branch <code>explore/lab-{DATE}</code>.</p>", "</div></main>"]
    (RUN / "index.html").write_text("\n".join(H) + "\n", encoding="utf-8")


if __name__ == "__main__":
    report()
    page()
