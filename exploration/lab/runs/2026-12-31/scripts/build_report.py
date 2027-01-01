#!/usr/bin/env python3
"""build_report.py — writes exploration/lab/runs/2026-12-31/report.md and index.html from committed files only: the catalogue
(analyses.csv), each output's summary and data files, exploration/lab/patterns.csv and method_candidates.csv. Every number in
the report and on the page is read from those files; readings are authored and tagged INFERRED. Structure carried from the
2026-12-30 run (commit 7985067).
Usage: python3 -I exploration/lab/runs/2026-12-31/scripts/build_report.py  (after write_analyses.py and L01–L10)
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
    s = S("L20261231-01")
    res = (f"Readings: {s['readings'][0]} ({s['readings'][1]}). Public sector lower: {s['public_lower'][0]} — {s['by_gate'][0]}. Pooled p (Vovk–Wang, the decision): "
           f"{s['pooled_p'][0]}. P1 {s['p1_pooled'][0]}: {s['p1_pooled'][1]}. Sensitivities (assume independent readings): {s['sensitivities'][0]}. Every reading: "
           f"{s['robustness_all'][0]}. Strongest: {s['strongest'][0]}. Below 0.05 before correction: {s['below_05'][0]}.")
    inf = ("The pooled test named yesterday does not give PT107 a corrected cell. The direction is consistent: the public sector is on the worse side in 24 of 29 readings, "
           "and in all 16 readings of the room. But the readings share the same 26 people, and once that is respected the pooled p is 0.67. The tests that look decisive "
           "(Fisher 0.0001, sign test 0.0003) count overlapping readings as independent. One reading survives a family-wise correction on its own: half the public-sector "
           "decision-makers say their firm spends more with strategic providers, against about four in five elsewhere (Bonferroni 0.016). PT107 stays emerging by the fixed "
           "rule, on direction only, and is now contrasted by its own pooled test.")
    return res, inf


def r02():
    s = S("L20261231-02")
    res = (f"Respondents: {s['respondents'][0]}. Distances: {s['distances'][0]}. Nearer the best: {s['nearer_best'][0]}; beyond BH: {s['beyond_bh'][0]}. P1 "
           f"{s['p1_servqual'][0]} ({s['p1_servqual'][1]}). P2 {s['p2_lexicon'][0]} ({s['p2_lexicon'][1]}). Per person: {s['overlap'][0]}.")
    inf = ("PT113 does not travel across layers. Over all codes in each layer, the abstract answer is no nearer the best than the worst: nearer in one layer of five "
           "(behaviours, +0.03, well within the null), and on service dimensions it is nearer the worst. The reading of 2026-12-30 rested on the leading behaviours' "
           "margins. Per person the behaviours lean the old way (57 share one with their best, 39 with their worst; BH 0.08). Asked in the abstract, decision-makers "
           "describe neither their best nor their worst; they answer a third question.")
    return res, inf


def r03():
    s = S("L20261231-03")
    res = (f"Combined levels: {s['combined'][0]}. P1 {s['p1_superior_lower_levels'][0]}: {s['p1_superior_lower_levels'][1]}. Beyond BH: {s['beyond_bh'][0]}. Inside each "
           f"function: {s['rotation'][0]}. R15: {s['expected_ok'][0]}. Not compared: {s['not_compared'][0]}.")
    inf = ("The prediction failed, and the shape is a different reading. A superior's referral is not the lower levels' door. It is the middle's: directors (0.51) "
           "and vice presidents (0.52) act on it most often, managers (0.39) and C-level (0.40) least. Up the hierarchy the other doors open instead. Referrals from a "
           "subordinate (0.15 → 0.31) and from a colleague outside the company (0.11 → 0.27) rise toward C-level beyond correction. Inside IT the subordinate's rise "
           "holds (BH 0.04). New candidate PT118; PT115's 'door from above' is contrasted along the level line.")
    return res, inf


def r04():
    s = S("L20261231-04")
    res = (f"Groups: {s['groups'][0]}. By grid and cut: {s['grids'][0]}. P1 {s['p1_q8'][0]} ({s['p1_q8'][1]}). P2 {s['p2_q12'][0]} ({s['p2_q12'][1]}). Beyond BH: "
           f"{s['beyond_bh'][0]} — {s['beyond_bh'][1]}. Q12 bottom box: {s['q12_bottom_box'][0]}. R15: {s['expected_ok'][0]}.")
    inf = ("Both predictions held. The customers a vendor meets weekly use the top of the scale more at the meeting (5 of 7 items) and on vendor material (8 of 9). "
           "They do not use the favourable half more (1 of 7; 2 of 9). Three top-box rises survive correction: salespeople who 'frequently' arrive with relevant examples or case studies, "
           "and material that is 'relevant and useful' and 'written for people like me'. Two of these pass only by the exact test, because the top-box counts are small. On "
           "vendor material the weekly group also uses 'strongly disagree' most, on all nine items. PT116 now holds at three gates and becomes emerging: the most-heard "
           "customer is louder, not different.")
    return res, inf


def r05():
    s = S("L20261231-05")
    res = (f"Cells: {s['cells'][0]} ({s['cells'][1]}). Between share: {s['between_share'][0]}; excess over the null: {s['excess_over_null'][0]}. P1 {s['p1_q5_inside'][0]} "
           f"({s['p1_q5_inside'][1]}). P2 {s['p2_mostly_inside'][0]} ({s['p2_mostly_inside'][1]}). Beyond BH: {s['beyond_bh'][0]}. Agreement: {s['agreement_inside'][0]}.")
    inf = ("Where decision-makers agree least, the spread sits almost wholly inside each segment. At most 7.6% of any answer's entropy lies between the groups of a "
           "dimension, and the within-group agreement is as low as the pooled agreement. The between part is still real: 18 of 66 cells exceed sampling after correction, "
           "nearly all at the door (screening, LinkedIn, letters) and along level and headquarters geography. P1 failed on that count (Q5 reaches 6.6% across IT levels). "
           "A segment key moves the door a little; no segment key makes the customer typical.")
    return res, inf


def r06():
    s = S("L20261231-06")
    res = (f"Answers: {s['answers'][0]} ({s['answers'][1]}). Tests: {s['tests'][0]}. P1 {s['p1_worst_sale_first'][0]}: {s['p1_worst_sale_first'][1]}. P2 "
           f"{s['p2_best_knows_business'][0]}: {s['p2_best_knows_business'][1]}. Beyond BH: {s['beyond_bh'][0]} ({s['beyond_bh'][1]}). Most central: {s['most_central'][0]}. "
           f"Least central: {s['least_central'][0]}.")
    inf = ("Counting centres instead of mentions changes one thing beyond chance. 'Solves my problem' appears in 32 accounts of the best that name several behaviours, "
           "but the account turns on it in only 4 (12.8 expected). Accounts of the best turn more often on how the salesperson showed up: prepared, competent, personal "
           "attention, responsive, knowing the business (direction only). In the worst, putting the sale first is named most but is the centre only at the chance rate. "
           "New candidate PT119, with a caveat: the centre is a coder's judgement.")
    return res, inf


def r07():
    s = S("L20261231-07")
    res = (f"Patterns: {s['patterns'][0]} ({s['patterns'][1]}). Contrasted: {s['contrasted'][0]} ({s['contrasted'][1]}). Median looks: {s['median_looks'][0]}. Log-rank, "
           f"looks: {s['logrank_looks'][0]}; days: {s['logrank_days'][0]}. P1 {s['p1_structured_sooner'][0]}. Uncontrasted after five looks: {s['survival_at_5_looks'][0]}. "
           f"Most-looked-at without a contrast: {s['never_contrasted_many_looks'][0]}. Emerging and contrasted: {s['emerging_contrasted'][0]}.")
    inf = ("About half the lab's readings (53 of 116) have met a limit, and readings of the survey meet one sooner. Half of the structured patterns are contrasted "
           "within three further looks; half of the written-only ones need six. After five looks about two in three written-only patterns are untouched, against one in "
           "three structured ones (log-rank p 0.02; approximate). This fits PT105: written readings are re-read on the same answers more than they are tested from "
           "another side. It also names what has never met a contrast: PT01, 'the room is organised around the vendor', after 28 looks. New candidate PT120, about "
           "the lab, not about decision-makers.")
    return res, inf


def r08():
    s = S("L20261231-08")
    res = (f"Kendall's W: {s['kendall_W'][0]}. Settled pairs: {s['settled_pairs'][1]}. Reversals: {s['reversals'][0]}. P1 {s['p1_order_holds'][0]}. Breadth: {s['breadth'][0]}. "
           f"P2 {s['p2_weekly_broader'][0]} ({s['p2_weekly_broader'][1]}). Leaders: {s['leaders'][0]}.")
    inf = ("On questions with no top box the most-met customers keep everyone's order. W is 0.85 to 0.96, no settled pair is reversed, and the same item leads in "
           "every contact group in three of four questions. They also tick more options in all four questions (most at Access: 3.38 options for why they took a "
           "meeting, against 2.69), but none of the four clears the worst-case bound. This is the several-answer form of PT116: louder, not reordered.")
    return res, inf


def r09():
    s = S("L20261231-09")
    res = (f"Groups: {s['groups'][0]}. Classes: {s['classes'][0]} ({s['classes'][1]}). P1 {s['p1_insiders_alike'][0]}: {s['p1_insiders_alike'][1]}. Equivalent: "
           f"{s['equivalent'][0]}. Largest gaps: {s['largest_gaps'][0]}. Median |difference|: {s['median_abs_difference'][0]}; interval half-width {s['ci_halfwidth'][0]}.")
    inf = ("At the door, decision-makers whose companies sell to businesses do not differ from the others on any of 17 readings after correction, and the median gap is "
           "two points. Sameness within ten points can be shown on only four readings: two where almost no one answers 'frequently' (LinkedIn, Twitter) and two where the "
           "shares match closely (letters at 'frequently', 0.23 against 0.23; referrals from a colleague inside the company, 0.28 against 0.28). 'Almost exactly as everyone else' (PT28) is what the data allow, not what they show. The design cannot see differences "
           "smaller than about eight points either way (PT89).")
    return res, inf


def r10():
    s = S("L20261231-10")
    res = (f"{s['patterns'][0]} patterns: {s['emerging'][0]} emerging ({s['emerging'][1]}), {s['candidate'][0]} candidate, {s['withdrawn'][0]} withdrawn. Status changes: "
           f"{s['status_changes'][1]}. Emerging on direction only: {s['emerging_direction_only'][0]} ({s['emerging_direction_only'][1]}). Cells: {s['cells_total'][0]} "
           f"({s['cells_total'][1]}); today {s['cells_today'][0]} ({s['cells_today'][1]}); patterns touched {s['patterns_touched_today'][0]}. Contrasts today: {s['contrasts_today'][1]}.")
    inf = ("One change of status: PT116 becomes emerging. The most-met customer answers in stronger terms without reordering, at the plan, the meeting and the material, "
           "and on four several-answer questions. Three new candidates (PT118 to PT120). Seven contrasts, four from leads named in advance. PT107's pooled test does not "
           "hold once shared respondents are respected. PT113 does not travel across coding layers. PT115's door from above belongs to the middle of the hierarchy, not "
           "the bottom. PT28's sameness is not shown. Today's written-answer readings again count as robustness or contrast, not support.")
    return res, inf


RESULTS = {f"L20261231-{i:02d}": f for i, f in enumerate([r01, r02, r03, r04, r05, r06, r07, r08, r09, r10], start=1)}


def svgs(row):
    return [p.strip() for p in row.outputs.split(";") if p.strip().endswith(".svg")]


READING = [
    "- **Authority.** Scott's order of 2026-12-03 (stored lab prompt). `GOVERNANCE.md` on `main` is 1.3.0; the lane rules proposed in PR #62 and PR #66 are followed where they apply: validity engine, content as data, verdicts only from @Hokies92, nothing made canon. The lab's shape (10 analyses, `exploration/lab/`, branch `explore/lab-<date>`) follows Scott's order.",
    "- **Base.** Cut from `main` (`184f203`). The 2026-12-03 to -30 runs (PR #67–#94) are not merged, so the shared files are carried forward from the 2026-12-30 branch (`7985067`): `exploration/lab/patterns.csv`, `method_candidates.csv`, `verdicts.csv` and `accepted/index.csv` on this branch contain everything from the earlier runs, updated. If the PRs are merged in order, this branch's versions supersede the earlier ones. Files read from earlier run branches (patterns, meta-matrix, catalogue; the BY03 cells and pooling files of L20261228-05, L20261229-01 and L20261230-01) are snapshotted unchanged in `inputs/` with their source commit and SHA-256 (`inputs/inputs_manifest.csv`).",
    "- **Verdicts.** PR #67–#94 have no comments, reviews or review comments from @Hokies92 (GitHub REST, checked this run). `verdicts.csv` and `accepted/index.csv` stay empty; no output is accepted yet, so no accepted output is an input today. Twenty-eight runs (280 analyses) now wait for a verdict.",
    "- **Readings named in advance (replication quota, applied as practice; the rule is still for Scott).** Four leads fixed on 2026-12-30 were run as named: the PT107 pooled test (L20261231-01; not held), PT113 rotated to the SERVQUAL and lexicon layers (L20261231-02; not held), PT115 along level (L20261231-03; not held) and PT116 translated to Q8 and Q12 (L20261231-04; held). The Q5 lead ran as a within/between decomposition (L20261231-05). Predictions were also fixed before results in L20261231-06, -07, -08 and -09.",
    "- **Where to look (chosen today).** The leads above, plus lines no run had used: what an account turns on rather than what it mentions (QL02 by centrality), how long the lab's own readings survive before a contrast (LM42, new), the several-answer questions along contact frequency (LM01), and the decision-maker's company as a vendor at the door (LM29, inverted).",
    "- **Changes made after seeing results (stated, exploratory).** L20261231-04: the exact conditional trend test was added for cells with an expected count below 5 (R15) after the first run showed two such cells beyond BH; both stay beyond BH by the exact test. L20261231-08: the combination id was corrected to the engine's full item set (the analysis was unchanged). L20261231-05: the pooled-agreement summary was changed from the maximum to the median over the 11 decompositions (a label; no test changed). L20261231-10: the tested flag for PT107 was not granted from the Bonferroni figure of L20261231-01, because the fixed decision was the Vovk–Wang merge. No design, threshold or prediction was changed after results.",
    "- **Standards carried from Scott's review of 2026-12-03:** many tests corrected together (BH: L20261231-02, -03, -04, -05, -06, -09); dependence respected when p-values share respondents (L20261231-01); worst-case bound for answers of the same people (L20261231-08); written answers compared only within the same person or answer and never with survey shares (L20261231-02, -06); predictions named before results; pattern status by the rule fixed in advance, unchanged.",
    "- **Data.** Group-level shares from `04_analytics_library/outputs/T01/gate_profile.csv`; groups from `01_instrument_reconstruction/cohorts.csv` and `cohort_dimensions.csv`; wording from `question_map.csv`; written codes from `05_open_ended/codes.csv` and `coding_frame.csv`; registers and the engine's lists from `06_visualization/inventory/`; earlier lab files snapshotted in `inputs/`. No respondent is given a role level or stakeholder type; the study date is not used.",
    "- **Integrity.** `sha256sum -c 00_source/MANIFEST.sha256` passes; every script re-runs byte-identical (`scripts/run_all.py`); the diff touches only `exploration/lab/`.",
]

NEXT = [
    "PT116 is now emerging on two vantages. What would limit it: if the weekly group's louder top box is a response style, it should appear on items where the other groups disagree too. Named now: the same top-box-only rise along contact at Access (Q3 channels, Q4 referrals) — prediction: top box weekly-highest on more items than top two in both.",
    "PT118 (the superior's referral is the middle's door) rests on one ordered line. Rotation named now: the same inverted U along company size (employees, three groups) — does the referral from above peak in mid-size companies? Prediction: no curvature along size (the shape belongs to the hierarchy, not the company).",
    "PT119 (solving the problem is mentioned, not the centre) rests on the coder's primary code. Named now: the same centrality test on the SERVQUAL layer — is reliability (keeping promises, solving) named but seldom central in the best? Prediction: reliability's observed/expected ratio in the best is below 1.",
    "PT107: the pooled test failed with the dependence respected. The one reading that survives alone is money (Q2, spending with strategic providers). Translation named now: the same public-sector reading on the purchase limit (Q20) — prediction: public sector more often has a limit (a reading of the same budget line, not of service).",
    "PT01 has 28 looks and no contrast (L20261231-07). A vantage that could contradict it: the room read from the decision-maker's side only — Q11 (what makes a meeting valuable) against Q8 (what salespeople arrive with) joined by the lexicon concept, never subtracted (R01, R08). Proposed for a later run as a joint display (QL04).",
    "Engine gaps carried: Q7 × Q15 under CM04 (P20261231-01); contact roles (P20261231-02); vendor mentions (P20261231-03); a binary Q6 field paired with Q4; industry × function cross tables; Q9, Q10, Q16, Q19 top-box fields.",
]

RULE_PROPOSALS = [
    "**Emergence on an uncorrected reading (for Scott; carried).** PT107's own pooled test (named in advance) does not hold with the dependence respected (Vovk–Wang 0.67). Under the proposal carried since 2026-12-29 PT107 and PT15 would stay candidates; under the current rule PT107 stays emerging on direction only, now with a contrast from its own pooled test.",
    "**Dependence-valid pooling as the standard for readings that share respondents (for Scott; new).** L20261231-01 shows how far apart the answers are: Fisher's combination 0.0001 and the sign test 0.0003 (both assume independent readings) against Vovk–Wang 0.67 (valid under any dependence). When several readings rest on the same people, only a dependence-valid merge (or Bonferroni) should count.",
    "**Replication quota (for Scott; applied today as practice).** Four of ten analyses ran leads named the day before: one held (PT116 translated), three did not (PT107 pooled, PT113 across layers, PT115 along level). Across the last four runs the named leads now hold less often than they fail.",
    "**Written-answer readings on the same answers (for Scott; carried).** L20261231-02 and -06 read the same Q21–Q25 answers as many earlier cells; they count as robustness or contrast. L20261231-07 measures the consequence: written-only patterns go about twice as many looks before a contrast.",
    "**An equivalence margin for 'no difference' readings (for Scott; carried).** L20261231-09 shows it at the door: no difference on 17 readings, equivalence on 4. Readings of sameness (PT28, PT62, PT76) should be worded 'not shown to differ' until a margin is adopted.",
    "**Response style as a line (for Scott; carried from 2026-12-30).** PT116 is now emerging. A group-level response-style check (top box minus top two inside one item, along an ordered line) would make the reading a register method rather than an assembly of DS03 outputs.",
    "**Carried from earlier runs.** Register the contact role; register vendor mentions; pair Q7 and Q15 options under CM04; link vendor views by lexicon id; merge PT73 into PT01; breadth of an evidence cell; __topbox fields for Q9, Q10, Q16, Q19; NODF as a register method; Fréchet bounds as a standard output; one-sided nulls on networks; subsample null as the default; same-run emergence (cooling-off); the vendor's vocabulary as an engine field; weighting with a group below 25.",
    "**Two new method candidates today.** LM41 paired label-swap permutation test of frame-profile distance (L20261231-02) and LM42 Kaplan–Meier with the log-rank test (L20261231-07), each with a full citation and testable prerequisites in `method_candidates.csv`. LM01, LM04, LM06, LM18 and LM29 used again; the other three analyses use register methods (DS03, IN01/IN02, QL02).",
]

# ---------------------------------------------------------------- report.md
def report():
    runs = A[A.status == "run"]
    L = [f"# Analysis lab — {DATE}", "",
         "Daily analysis lab, twenty-ninth run. Exploration only: nothing here is canon, and nothing here is a finding until Scott accepts it.", ""]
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
    L += ["## Patterns", "", "Method LM04 (meta-matrix; `outputs/L20261231-10_meta_matrix.csv` holds every evidence cell, earlier and new). A pattern is EMERGING "
          "only when supporting outputs come from at least two vantage points or lines of demarcation and rest on at least two different source questions; a "
          "cell that reads answers already behind the pattern is robustness and does not count; written answers beside structured ones are colour and never "
          "count. 'Tested' (reported, not used for status): whether any supporting or robustness cell rests on a corrected test or a worst-case bound. "
          "Statements are INFERRED.", "",
          "| Pattern | Status (previous) | Tested | Statement (INFERRED) | Supporting | Robustness today | Contrasts / limits | Why this status |", "|---|---|---|---|---|---|---|---|"]
    M = pd.read_csv(lc.OUT / "L20261231-10_meta_matrix.csv", keep_default_na=False)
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
    s9 = S("L20261231-10")
    H = ["<!DOCTYPE html>", '<html lang="en">', "<head>", '<meta charset="utf-8">', '<meta name="viewport" content="width=device-width, initial-scale=1">',
         f"<title>Decision Maker Study lab — {DATE}</title>",
         '<meta name="claude:search" content="A daily research notebook page for a survey of 319 business decision-makers about their experience with vendors and salespeople. '
         'Each section shows one analysis: a question, a chart, the result, a labelled interpretation and its limits, followed by a tally of patterns that recur across runs. '
         'Reads like a lab report or a set of research plates.">',
         '<meta name="claude:viewport-fit-sides" content="cover">',
         '<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600&family=Space+Grotesk:wght@700&display=swap" rel="stylesheet">',
         f"<style>{CSS}</style>", "</head>", "<body>"]
    H += ['<header class="band head"><div class="wrap">', f"<h1>Analysis lab — <span style=\"white-space:nowrap\">{DATE}</span></h1>",
          "<p>Ten analyses of what 319 decision-makers report, each from a different vantage point. Four ran leads named yesterday. The public sector served worse "
          "at every gate (PT107) does not survive one pooled test once shared respondents are respected. The abstract answer describing the best vendor (PT113) does "
          "not travel across coding layers. A superior's referral turns out to be the door of directors and vice presidents, not of managers. The most-met customers "
          "answer in stronger terms at the meeting and on vendor material too (PT116, now emerging). New lines: the spread where decision-makers agree least sits "
          "inside every segment; the most-met customers keep everyone's order on choose-all questions; accounts of the best vendor mention solving the problem but "
          "seldom turn on it; survey readings meet a limit sooner than written ones; customers who are vendors themselves cannot be shown to differ at the door, nor to "
          "be the same. Exploration only: nothing here is a finding until Scott accepts it. Every number is read from a committed data file by a committed script; "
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
          f"<pre>accept {e(runs.iloc[0].output_id)}\nreject {e(runs.iloc[1].output_id)} — &lt;reason&gt;\naccept PT116</pre>",
          f"<p class='inf'>Source: <code>exploration/lab/runs/{DATE}/report.md</code> on branch <code>explore/lab-{DATE}</code>.</p>", "</div></main>", "</body>", "</html>"]
    (RUN / "index.html").write_text("\n".join(H) + "\n", encoding="utf-8")


if __name__ == "__main__":
    report()
    page()
