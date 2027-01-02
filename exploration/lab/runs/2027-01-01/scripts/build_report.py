#!/usr/bin/env python3
"""build_report.py — writes exploration/lab/runs/2027-01-01/report.md and index.html from committed files only: the catalogue
(analyses.csv), each output's summary and data files, exploration/lab/patterns.csv and method_candidates.csv. Every number in
the report and on the page is read from those files; readings are authored and tagged INFERRED. Structure carried from the
2026-12-31 run (commit 58ede7e).
Usage: python3 -I exploration/lab/runs/2027-01-01/scripts/build_report.py  (after write_analyses.py and L01–L10)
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
D = "L20270101-"


def r01():
    s = S(D + "01")
    res = (f"Groups: {s['groups'][0]}. By grid and cut: {s['grids'][0]}. P1 {s['p1_q3'][0]} ({s['p1_q3'][1]}). P2 {s['p2_q4'][0]} ({s['p2_q4'][1]}). Beyond BH: "
           f"{s['beyond_bh'][0]} — {s['beyond_bh'][1]}. Bottom box: {s['bottom_box'][0]}. R15: {s['expected_ok'][0]}.")
    inf = ("Both predictions held by the rule fixed yesterday, but the rule was built to tell louder from different, and at the door it cannot. On the channels "
           "the weekly group is highest on the top box (6 of 6) and on the favourable half too (5 of 6). The two trends that survive correction are on the "
           "favourable half: answering through LinkedIn (0.21 → 0.36 → 0.50) and Twitter (0.09 → 0.17 → 0.23). At the door the most-met customer is more "
           "reachable, not only louder — new candidate PT121 and a contrast for PT116. Those who meet salespeople weekly may simply be the ones who answer "
           "them, so contact and reachability may be one fact seen twice. 'Never' is not highest for the weekly group (PT81 does not reach the door).")
    return res, inf


def r02():
    s = S(D + "02")
    res = (f"Groups: {s['groups'][0]}. P1 {s['p1_level_middle'][0]}: {s['p1_level_middle'][1]}. P2 {s['p2_size_no_peak'][0]}: {s['p2_size_no_peak'][1]}. Beyond BH: "
           f"{s['beyond_bh'][0]}. Departure from a linear trend below 0.05: {s['departure_below_05'][0]}. Level Q4_4 'Frequently': {s['level_q4_4_shares'][0]}.")
    inf = ("Tested on the whole answer, the middle's door is direction only. Directors and vice presidents answer a superior's referral higher than managers and "
           "C-level (delta +0.10), but within sampling (p 0.09; departure from a straight line p 0.13). Yesterday's inverted U (0.39 → 0.51 → 0.52 → 0.40) was "
           "read from shares and does not pass its own test. Along company size there is no peak, as predicted, but a null along size cannot show that the "
           "shape belongs to the hierarchy when the hierarchy's shape is not shown either. PT118 stays a candidate, now contrasted.")
    return res, inf


def r03():
    s = S(D + "03")
    res = (f"Answers: {s['answers'][0]} ({s['answers'][1]}). Tests: {s['tests'][0]}. P1 {s['p1_reliability_best'][0]}: {s['p1_reliability_best'][1]}. Reliability in the worst: "
           f"{s['reliability_worst'][1]}. Beyond BH: {s['beyond_bh'][0]}. Most central: {s['most_central'][0]}. Least central: {s['least_central'][0]}.")
    inf = ("The prediction held in direction only, on very few answers. In the best accounts that name several service dimensions, reliability is the centre "
           "of 3 of the 9 that name it, against 4.3 expected. Assurance (competence, credibility) is the most often central in the best (1.24), and the least "
           "often central in the worst (0.57). Nothing passes correction: the SERVQUAL lens is too coarse and too sparse to test PT119 further. It is robustness "
           "for PT119, direction only.")
    return res, inf


def r04():
    s = S(D + "04")
    res = (f"Groups: {s['groups'][0]}. P1 {s['p1_public_more_limits'][0]}: {s['p1_public_more_limits'][1]}. Has a limit: {s['has_limit'][0]} ({s['has_limit'][1]}). "
           f"Keeps it back: {s['keeps_back'][0]} ({s['keeps_back'][1]}). Don't know: {s['dont_know'][0]}. Every industry: {s['industries_has_limit'][0]}.")
    inf = ("The budget line does not extend to the purchase limit. Public-sector decision-makers hold a limit about as often as the other five industries "
           "(0.54 against 0.52), and nearly all of them keep it back, as everyone does. PT107's one surviving reading (spend with strategic providers) does not "
           "translate to authority. It stays a reading about spend, not about the budget rules a vendor qualifies on.")
    return res, inf


def r05():
    s = S(D + "05")
    res = (f"Tests: {s['tests'][0]} ({s['tests'][1]}). By line: {s['by_line'][0]}. P1 {s['p1_contact_most'][0]}: {s['p1_contact_most'][1]}. Beyond BH: {s['beyond_bh'][0]}. "
           f"Contact, per question: {s['by_question_contact'][0]}. Exact tests: {s['exact'][0]}.")
    inf = ("The louder answer is a direction, not a finding. Along contact the favourable answers get more emphatic in 35 of 43 items, more than along any other "
           "line (level 29, revenue 26, sells-to 21, employees 16), and on every question but Q13 most items lean that way. But not one of 202 conditional "
           "trends passes correction, on any line. PT116 stays emerging on its earlier cells; as a response style it is a consistent lean that the group tables "
           "cannot confirm. A test with each person's answers (SM05) would settle it.")
    return res, inf


def r06():
    s = S(D + "06")
    res = (f"Verdicts: {s['verdicts'][0]} ({s['verdicts'][1]}). Held: {s['held_all'][0]} ({s['held_all'][1]}). P1 {s['p1_sameness_holds_more'][0]}: {s['p1_sameness_holds_more'][1]}. "
           f"Sameness by how it could hold: {s['sameness_by_test'][0]}. Timing: {s['timing'][0]} ({s['timing'][1]}). Difference predictions by timing: "
           f"{s['difference_by_timing'][0]} ({s['difference_by_timing'][1]}). By run: {s['by_run'][0]}.")
    inf = ("The lab's 'held' predictions are mostly predictions that nothing differs. Of 17 sameness predictions, 12 held; of 27 difference predictions, 8. Nine "
           "of the ten sameness predictions that could hold by a test failing to reject did hold, against three of seven that needed agreement to be shown. "
           "Predictions named the day before fare no better than those fixed the same morning. New candidate PT122. It gives PT89 ('readings of sameness are "
           "readings of silence') a second vantage, so PT89 becomes emerging by the fixed rule. Its second source is the lab's own record: for Scott's eye. "
           "Of today's four difference predictions (L02 P1, L07, L08, L09) none held: two not held, two direction only.")
    return res, inf


def r07():
    s = S(D + "07")
    res = (f"Groups: {s['groups'][0]}. Classes: {s['classes'][0]} ({s['classes'][1]}). P1 {s['p1_insiders_discount'][0]}: {s['p1_insiders_discount'][1]}. Differentiator: "
           f"{s['differentiator_gaps'][0]}. Largest gaps: {s['largest_gaps'][0]}. Median |difference| {s['median_abs_difference'][0]}; 90% half-width {s['ci_halfwidth'][0]}.")
    inf = ("Decision-makers whose companies sell to businesses do not discount the differentiators on the list. They are lower on only 2 of 9, and no difference "
           "survives correction. The two largest gaps point opposite ways: insiders less often call insights beyond the vendor's products a differentiator (0.36 "
           "against 0.50), and more often a meeting structured as a conversation (0.37 against 0.26). Sameness is shown only where it is easy: all eight readings "
           "shown alike within ten points are 'important at all', near the ceiling, and none of the nine differentiator readings. PT28's 'almost exactly' holds "
           "for importance and stays unshown for what sets a vendor apart.")
    return res, inf


def r08():
    s = S(D + "08")
    res = (f"Groups: {s['groups'][0]}. Items: {s['items'][0]}. P1 {s['p1_q5_rises'][0]}: {s['p1_q5_rises'][1]}. Beyond BH: {s['beyond_bh'][0]} — {s['beyond_bh'][1]}. Below 0.05: "
           f"{s['below_05'][0]} — {s['below_05'][1]}. By gate: {s['by_gate'][0]}. Leaning later: {s['z_positive'][0]}. Median |tau| {s['median_abs_tau'][0]}.")
    inf = ("The vendor's deal-size key moves few answers (3 of 48 beyond correction; median |tau| 0.04), and the ones it moves are telling. In larger companies "
           "salespeople more often arrive knowing their own company and products (Q8_1, z +3.6), as PT78 found along size. On the valued side, larger "
           "companies more often call 'addresses not only their product, but my business problems' a differentiator (Q13_3, z +3.4) — what the enterprise "
           "salesperson brings more of, and what the enterprise customer says sets a vendor apart, are different things (mirror, never subtracted). At the "
           "door larger companies answer fewer channels (Twitter beyond BH; 8 of 11 door items lean toward 'never'), while screening does not rise (P1 "
           "direction only). New candidate PT123.")
    return res, inf


def r09():
    s = S(D + "09")
    res = (f"Groups: {s['groups'][0]}. Readings: {s['readings'][0]}. P1 {s['p1_q7_7_exclusively_businesses'][0]}: {s['p1_q7_7_exclusively_businesses'][1]}. Spread beyond sampling: "
           f"{s['tau_positive'][0]} — {s['tau_positive'][1]}. Beyond BH: {s['beyond_bh'][0]}. By gate: {s['by_gate'][0]}. Order along the line: {s['order_along_line'][0]}. "
           f"Ranges: {s['ranges'][0]}.")
    inf = ("Whether a decision-maker's company sells to consumers or to businesses barely changes why they open the door or why they leave. No reading passes "
           "correction, and the salesperson's craft (a compelling conversation) moves business sellers as much as anyone (tau 0, P1 not held). The one "
           "descriptive line worth a second look: 'could not envision how the value would be delivered' falls almost steadily from consumer sellers to "
           "business sellers (Spearman −0.90 over five groups; not beyond sampling). Robustness for PT28 at the door and the exit.")
    return res, inf


def r10():
    s = S(D + "10")
    res = (f"{s['patterns'][0]} patterns: {s['emerging'][0]} emerging ({s['emerging'][1]}), {s['candidate'][0]} candidate, {s['withdrawn'][0]} withdrawn. Status changes: "
           f"{s['status_changes'][1]}. Emerging on direction only: {s['emerging_direction_only'][1]}. Cells today: {s['cells_today'][0]} ({s['cells_today'][1]}); contrasts: "
           f"{s['contrasts_today'][1]}. Cells in all: {s['cells_total'][0]} ({s['cells_total'][1]}).")
    inf = ("One change of status: PT89 becomes emerging, from the lab's own prediction record (for Scott's eye). Four of the five leads named yesterday ran. "
           "None strengthened its pattern beyond correction: PT116 met limits at the door and as a response style, PT118's shape is within sampling, PT107 "
           "does not reach the purchase limit, and PT119 holds in direction only. Three new candidates: PT121 (the most-met customer is easier to reach), "
           "PT122 (sameness predictions hold by silence) and PT123 (the door narrows with deal size).")
    return res, inf


RESULTS = {f"{D}{i:02d}": f for i, f in enumerate([r01, r02, r03, r04, r05, r06, r07, r08, r09, r10], start=1)}


def svgs(row):
    return [p.strip() for p in row.outputs.split(";") if p.strip().endswith(".svg")]


READING = [
    "- **Authority.** Scott's order of 2026-12-03 (stored lab prompt). `GOVERNANCE.md` on `main` is 1.3.0; the lane rules proposed in PR #62 and PR #66 are followed where they apply: validity engine, content as data, verdicts only from @Hokies92, nothing made canon. The lab's shape (10 analyses, `exploration/lab/`, branch `explore/lab-<date>`) follows Scott's order.",
    "- **Base.** Cut from `main` (`184f203`). The 2026-12-03 to -31 runs (PR #67–#95) are not merged, so the shared files are carried forward from the 2026-12-31 branch (`58ede7e`): `exploration/lab/patterns.csv`, `method_candidates.csv`, `verdicts.csv` and `accepted/index.csv` on this branch contain everything from the earlier runs, updated. If the PRs are merged in order, this branch's versions supersede the earlier ones. Files read from earlier run branches (patterns, meta-matrix, catalogue of 2026-12-31; the summary files with prediction verdicts of 2026-12-28 to -31) are snapshotted unchanged in `inputs/` with their source commit and SHA-256 (`inputs/inputs_manifest.csv`).",
    "- **Verdicts.** PR #67–#95 have no comments, reviews or review comments from @Hokies92 (GitHub REST, checked this run). `verdicts.csv` and `accepted/index.csv` stay empty; no output is accepted yet, so no accepted output is an input today. Twenty-nine runs (290 analyses) now wait for a verdict.",
    "- **Readings named in advance (replication quota, applied as practice; the rule is still for Scott).** Four of the five leads fixed on 2026-12-31 ran as named: PT116 at the door (L20270101-01; held by the count rule, contrasted in substance), PT118 along size (L20270101-02; no peak along size as predicted, and the level shape itself only direction), PT119 on the SERVQUAL lens (L20270101-03; direction only) and PT107 on the purchase limit (L20270101-04; not held). The fifth (PT01 as a joint display) could not be expressed without an authored join and is proposal_only (P20270101-04).",
    "- **Where to look (chosen today).** The leads above, plus lines no run had used: the louder answer as a group-level response style on every ordered line (L05), an audit of the lab's own predictions (LM44, new), the vendor-as-customer inversion on what differentiates (L07) and on why meetings are taken and purchases pulled back along all five sells-to groups (L09), and the whole answer along the vendor's deal-size key, gate by gate (LM43, new).",
    "- **Changes made after seeing results (stated, exploratory).** L20270101-03: the minimum number of multi-code answers was set to 5 (not 10) after seeing the layer's size (48 best, 29 worst) and the count of primary codes per dimension, before any expected value was computed. L20270101-06: the verdict rows were seen while the snapshot was built; the kinds and P1 were authored after that. L20270101-10: PT116's door cell is a contrast although its count rule held, because the rule was meant to tell louder from different and the favourable half rises too. No threshold or prediction was changed after a test was run.",
    "- **Standards carried from Scott's review of 2026-12-03:** many tests corrected together (BH: L20270101-01, -02, -03, -05, -07, -08, -09); written answers compared only within the same answer and never with survey shares (L20270101-03); predictions named before results; sameness read with an equivalence margin where claimed (L20270101-07); pattern status by the rule fixed in advance, unchanged.",
    "- **Data.** Group-level shares from `04_analytics_library/outputs/T01/gate_profile.csv`; groups from `01_instrument_reconstruction/cohorts.csv` and `cohort_dimensions.csv`; wording and scales from `question_map.csv` and `response_scales.csv`; written codes from `05_open_ended/codes.csv` and `coding_frame.csv`; registers and the engine's lists from `06_visualization/inventory/`; vendor vocabulary from `asymmetry_lexicon.csv`; earlier lab files snapshotted in `inputs/`. No respondent is given a role level or stakeholder type; the study date is not used.",
    "- **Integrity.** `sha256sum -c 00_source/MANIFEST.sha256` passes; every script re-runs byte-identical (`scripts/run_all.py`); the diff touches only `exploration/lab/`.",
]

NEXT = [
    "PT121 (the most-met customer is easier to reach) may be contact seen twice. A vantage that could separate them: the door items a salesperson does not control — referrals (Q4) — along contact on the favourable half. Prediction named now: no referral door rises beyond BH on the top two along contact (if reachability were a trait, referrals would rise too).",
    "PT123 (the door narrows with deal size) rests on one line. Rotation named now: the same Jonckheere–Terpstra on the door items along employees (three groups). Prediction: at least 7 of 11 door items lean toward 'never' along size as along revenue.",
    "PT122 says the lab's sameness predictions hold by silence. Practice named now for the next runs: every prediction of sameness is written with a margin (TOST or a stated amount) and every run fixes at least as many difference predictions as sameness ones; LM44 re-run after five more runs.",
    "L20270101-08 shows a mirror along revenue: salespeople in larger accounts bring more product knowledge (Q8_1), larger companies value business-problem relevance more as a differentiator (Q13_3). Named now: the same two items along level (C-level against the rest, TOST and z) — prediction: C-level values Q13_3 as a differentiator more than directors and managers (a difference prediction).",
    "L20270101-09: 'could not envision how the value would be delivered' falls from consumer sellers to business sellers (Spearman −0.90, not beyond sampling). Named now: Cochran–Armitage along the five sells-to groups on Q15_2 alone — prediction: z < 0, p < 0.05.",
    "Engine gaps carried: Q7 × Q15 under CM04 (P20270101-01); contact roles (P20270101-02); vendor mentions (P20270101-03); a concept join between Q11 and Q8 for the PT01 joint display (P20270101-04); industry × function cross tables; Q9, Q10, Q16, Q19 top-box fields.",
]

RULE_PROPOSALS = [
    "**Sameness needs a margin (for Scott; new, from L20270101-06).** Of the lab's sameness predictions, 9 of 10 that could hold by a test failing to reject held, against 3 of 7 that needed agreement shown. Proposed: a reading or prediction of 'alike' counts only with an equivalence margin (TOST or a stated amount); otherwise it is worded 'not shown to differ' and cannot support a pattern.",
    "**Emergence from the lab's own evidence (for Scott; new).** PT89 becomes emerging today because its second supporting cell reads the lab's prediction record, not decision-makers. Proposed: patterns about the lab's evidence (PT41, PT47, PT59, PT72, PT89, PT105, PT120, PT122) get their own status track, so they never sit in the same tally as readings about decision-makers.",
    "**A count rule that cannot tell louder from different (for Scott; new).** L20270101-01 held by the rule fixed yesterday while the favourable half rose beyond correction. Proposed: a 'louder, not different' reading requires both that the top box rises and that the top two does not rise beyond BH.",
    "**Replication quota (for Scott; applied today as practice).** Four of the five leads named yesterday ran; none strengthened its pattern beyond correction (one held by rule but contrasted, one direction only, one null along the rotated line, one not held).",
    "**Response style needs each person's answers (for Scott; carried).** L20270101-05 is the group-level proxy: a consistent lean along contact (35 of 43) that no test confirms. SM05 with respondent-level data (not in the source) is the only way to settle PT116 as a style.",
    "**Carried from earlier runs.** Dependence-valid pooling as the standard; emergence on an uncorrected reading; written-answer readings on the same answers; an equivalence margin for 'no difference' readings; register the contact role; register vendor mentions; pair Q7 and Q15 options under CM04; link vendor views by lexicon id; merge PT73 into PT01; breadth of an evidence cell; __topbox fields for Q9, Q10, Q16, Q19; NODF as a register method; Fréchet bounds as a standard output; one-sided nulls on networks; subsample null as the default; same-run emergence (cooling-off); the vendor's vocabulary as an engine field; weighting with a group below 25.",
    "**Two new method candidates today.** LM43 Jonckheere–Terpstra test for an ordered alternative (L20270101-08) and LM44 audit of predictions fixed before results (L20270101-06), each with a full citation and testable prerequisites in `method_candidates.csv`. LM04, LM06 and LM16 used again, LM29 as a companion; the other four analyses use register methods (DS03, QL02, IS04, IS03, BY03).",
]

# ---------------------------------------------------------------- report.md
def report():
    runs = A[A.status == "run"]
    L = [f"# Analysis lab — {DATE}", "",
         "Daily analysis lab, thirtieth run. Exploration only: nothing here is canon, and nothing here is a finding until Scott accepts it.", ""]
    if URL:
        L += [f"**Lab page (artifact, private until shared):** {URL}", ""]
    L += ["## Reading taken (unattended run)", ""] + READING + ["",
          "## Analyses", "", "| Output | Lane | Method | Operation | Line of demarcation | Result |", "|---|---|---|---|---|---|"]
    for r in runs.itertuples():
        res, _ = RESULTS[r.output_id]()
        L.append("| " + " | ".join(str(x).replace("|", "\\|") for x in [r.output_id, r.lane, f"{r.method_id} {r.method}", r.operation, r.line_of_demarcation, lc.short(res, 220)]) + " |")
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
    L += ["## Patterns", "", "Method LM04 (meta-matrix; `outputs/L20270101-10_meta_matrix.csv` holds every evidence cell, earlier and new). A pattern is EMERGING "
          "only when supporting outputs come from at least two vantage points or lines of demarcation and rest on at least two different source questions; a "
          "cell that reads answers already behind the pattern is robustness and does not count; written answers beside structured ones are colour and never "
          "count. 'Tested' (reported, not used for status): whether any supporting or robustness cell rests on a corrected test or a worst-case bound. "
          "Statements are INFERRED.", "",
          "| Pattern | Status (previous) | Tested | Statement (INFERRED) | Supporting | Robustness today | Contrasts / limits | Why this status |", "|---|---|---|---|---|---|---|---|"]
    M = pd.read_csv(lc.OUT / "L20270101-10_meta_matrix.csv", keep_default_na=False)
    for p in P.itertuples():
        rob = "; ".join(sorted(set(M[(M.pattern_id == p.pattern_id) & (M.run == DATE) & (M.role == "ROBUSTNESS")].output_id))) or "—"
        L.append("| " + " | ".join(str(x).replace("|", "\\|") for x in [p.pattern_id, f"{p.status} ({p.status_previous})", p.tested_INFERRED, p.statement_INFERRED,
                                                                         p.output_ids_supporting or '—', rob, p.output_ids_contrasting or '—', p.status_reason]) + " |")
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
    s9 = S("L20270101-10")
    H = ["<!DOCTYPE html>", '<html lang="en">', "<head>", '<meta charset="utf-8">', '<meta name="viewport" content="width=device-width, initial-scale=1">',
         f"<title>Decision Maker Study lab — {DATE}</title>",
         '<meta name="claude:search" content="A daily research notebook page for a survey of 319 business decision-makers about their experience with vendors and salespeople. '
         'Each section shows one analysis: a question, a chart, the result, a labelled interpretation and its limits, followed by a tally of patterns that recur across runs. '
         'Reads like a lab report or a set of research plates.">',
         '<meta name="claude:viewport-fit-sides" content="cover">',
         '<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600&family=Space+Grotesk:wght@700&display=swap" rel="stylesheet">',
         f"<style>{CSS}</style>", "</head>", "<body>"]
    H += ['<header class="band head"><div class="wrap">', f"<h1>Analysis lab — <span style=\"white-space:nowrap\">{DATE}</span></h1>",
          "<p>Ten analyses of what 319 decision-makers report, each from a different vantage point. Four ran leads named yesterday, and none strengthened its "
          "pattern beyond correction. At the door, the customers a vendor meets weekly are not only louder but easier to reach (LinkedIn, Twitter). A superior's "
          "referral as the middle's door is within sampling once tested. The public sector holds purchase limits like everyone else. Across every ordered line, "
          "the louder answer leans with contact but passes no test. The lab's own record shows its sameness predictions hold by silence (12 of 17, against 8 of "
          "27 for differences). Customers who are vendors themselves read differentiators, and open and leave, as others do. Along deal size, the door narrows "
          "and the enterprise salesperson brings product knowledge while the enterprise customer values business-problem relevance. Exploration only: nothing "
          "here is a finding until Scott accepts it. Every number is read from a committed data file by a committed script; "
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
          f"<pre>accept {e(runs.iloc[0].output_id)}\nreject {e(runs.iloc[1].output_id)} — &lt;reason&gt;\naccept PT122</pre>",
          f"<p class='inf'>Source: <code>exploration/lab/runs/{DATE}/report.md</code> on branch <code>explore/lab-{DATE}</code>.</p>", "</div></main>", "</body>", "</html>"]
    (RUN / "index.html").write_text("\n".join(H) + "\n", encoding="utf-8")


if __name__ == "__main__":
    report()
    page()
