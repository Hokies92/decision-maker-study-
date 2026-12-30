#!/usr/bin/env python3
"""build_report.py — writes exploration/lab/runs/2026-12-29/report.md and index.html from committed files only: the catalogue
(analyses.csv), each output's summary and data files, exploration/lab/patterns.csv and method_candidates.csv. Every number in
the report and on the page is read from those files; readings are authored and tagged INFERRED. Structure carried from the
2026-12-28 run (commit 74d4277).
Usage: python3 -I exploration/lab/runs/2026-12-29/scripts/build_report.py  (after write_analyses.py and L01–L10)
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
    s = S("L20261229-01")
    res = (f"Readings: {s['readings'][0]} ({s['readings'][1]}). Spread beyond sampling (tau > 0): {s['tau_positive'][0]} ({s['tau_positive'][1]}). "
           f"P1 {s['p1_door_vs_room'][0]}: {s['p1_door_vs_room'][1]}. P2 {s['p2_public_sector'][0]}: {s['p2_public_sector'][1]}. Public sector raw: {s['public_sector_raw'][0]}. "
           f"Heterogeneity: {s['heterogeneity'][0]} ({s['heterogeneity'][1]}). By question: {s['by_question_tau_positive'][0]}. Industries: {s['industries'][0]}.")
    inf = ("Both predictions fixed in advance held, and both only just. Industries differ at the door in a few more readings than in the room (9 of 22 against 16 of 42), "
           "mostly on which channels they answer (LinkedIn, Twitter, email), and nothing survives correction. Where they differ, the public sector sits on the harder-to-reach "
           "side in 5 of 9 readings — not the 'every reading' of the room — and its raw shares sit near the mean. The vertical key barely opens a door: the industry that "
           "stands out at Access is retail (more reachable in 17 of 22 readings), not the public sector. PT107 emerges on this narrow, uncorrected reading — for Scott's eye.")
    return res, inf


def r02():
    s = S("L20261229-02")
    res = (f"All 319: {s['all319'][0]}. Totals: top-three places settled {s['top3_sure_total'][0]}; ranks settled {s['settled_total'][0]}; pairs ordered {s['pairs_ordered'][0]}. "
           f"First: {s['first'][0]}. Last: {s['last'][0]}. IT: {s['it'][0]}. Business: {s['business'][0]}. Case (Q15): {s['q15_case'][0]}.")
    inf = ("Read as the vendor reads it — a ranked list — the survey says more than the answers can carry. Once every statement about the order must hold at once, fewer than "
           "half of the seven 'top three' places are settled and only 3 of 50 ranks are a single number; inside IT or business alone almost nothing is. What the answers do "
           "settle is the ends: what salespeople most often arrive with is knowledge of their own products (surely first), the compelling demo is surely last of what makes a "
           "meeting valuable, and at the case 'another vendor' and 'could not envision the value' lead together while having no one to hand the work to is surely last. "
           "Decision-makers' priorities come in tiers; the vendor's 'number one' is usually a tie (PT109).")
    return res, inf


def r03():
    s = S("L20261229-03")
    res = (f"Readings: {s['readings'][0]}. Weights (mean appointments a week): {s['weights'][0]}. By partition: {s['by_partition'][0]}. P1 {s['p1_alike'][0]} ({s['p1_alike'][1]}). "
           f"P2 {s['p2_contact_largest'][0]} ({s['p2_contact_largest'][1]}). Largest: {s['largest'][0]}. Contact partition up: {s['contact_up'][0]}; down: {s['contact_down'][0]}. "
           f"Without the answer of 80: {s['without_80'][0]}.")
    inf = ("Both predictions failed, in an informative way. The calendar does not distort the picture along contact frequency (the weekly group differs little in what it "
           "answers) but along headquarters region: Europe accepts about 4.1 appointments a week against 1.6 in North America, so a vendor learning from its meetings would "
           "see more letters answered, fewer meetings after a superior's referral, fewer 'very important' frameworks for the plan — moves of up to five points from the door to "
           "the plan. Along function, size, contact or what the company sells the picture hardly moves. The customer a vendor meets is, first of all, a European one (PT110).")
    return res, inf


def r04():
    s = S("L20261229-04")
    res = (f"All 319: {s['all319'][0]}. IT vs business: {s['function'][0]}. North America vs Europe: {s['region'][0]}. Clear: {s['clear'][0]} ({s['clear'][1]}). "
           f"PT04 prediction {s['prediction_pt04'][0]} ({s['prediction_pt04'][1]}). Largest gaps: {s['largest_gap'][0]}.")
    inf = ("Where a purchase was lost barely depends on the persona key: one reading of twelve is clear, about what chance gives. The leading reasons are the same on every "
           "side — another vendor, and not being able to see how the value would be delivered. The one clear difference is inside the customer's company: North American "
           "decision-makers more often could not get others on board — which broke the prediction fixed from PT04, though at chance level. Business decision-makers lean "
           "toward 'another vendor', IT toward 'too risky' (neither clear).")
    return res, inf


def r05():
    s = S("L20261229-05")
    res = (f"All 319: {s['all319'][0]} ({s['all319'][1]}). Distances: p < 0.05 {s['distance_p05'][0]} ({s['distance_p05'][1]}); beyond BH {s['distance_bh'][0]}. "
           f"P1 {s['p1_alike'][0]}. P2 {s['p2_c_level'][0]}: {s['p2_c_level'][1]}. Harder: {s['can_build_down'][0]}; less routine: {s['routine_down'][0]}. "
           f"Range: {s['range'][0]}. Level: {s['level'][0]}.")
    inf = ("Six in ten organisations can build a business case — 'very easy' or 'sometimes challenging' — and that holds in every kind of decision-maker: no group's composition "
           "departs beyond correction. C-level sit on the easier side, in direction only. The one departure before correction is a surprise: decision-makers whose companies sell "
           "only to businesses — vendors themselves — find the case harder and less routine. The vendor's ROI calculator arrives where most customers already do the work.")
    return res, inf


def r06():
    s = S("L20261229-06")
    res = (f"Respondents: {s['respondents'][0]} ({s['respondents'][1]}). Margins: {s['margins'][0]}. Types beyond BH: {s['types'][0]}; antitypes: {s['antitypes'][0]}. "
           f"Before correction: {s['uncorrected'][0]}. P1 {s['p1_assurance_credited_only'][0]} ({s['p1_assurance_credited_only'][1]}). P2 {s['p2_said_only'][0]} ({s['p2_said_only'][1]}). "
           f"Said and credited, not found (the coherent case): {s['coherent_110'][0]}. All three: {s['all_three_111'][0]}.")
    inf = ("No configuration survives correction, so this is a direction, and it points away from the win/loss interview. The coherent case — said it matters, credited it in the "
           "best, absent from the worst — is never more frequent than independence gives. What comes closest to a type is the opposite of an abstract answer floating free: "
           "people who name assurance name it in all three answers (11 against 4.1), and almost none name it only in the abstract. A decision-maker writes through one lens; "
           "both predictions fixed in advance (PT106's 'competence praised', PT08's free-floating abstract) failed (PT111).")
    return res, inf


def r07():
    s = S("L20261229-07")
    res = (f"S1: {s['s1_primary'][0]} ({s['s1_primary'][1]}). S2: {s['s2_others'][0]} ({s['s2_others'][1]}). S3: {s['s3_split'][0]} ({s['s3_split'][1]}). "
           f"Decision-maker's doors: {s['own_each'][0]}. Others' doors: {s['others_each'][0]}. Comparable pairs: {s['comparable_pairs'][0]}. "
           f"Most open on their own doors: {s['top_own'][0]}; least: {s['bottom_own'][0]}.")
    inf = ("The split named in advance holds where it matters. The doors the decision-maker holds — answering and accepting — order the kinds of decision-maker almost exactly "
           "as the meeting-to-case answers do (43 of 44 pairs); the doors others hold — a referrer, their staff — do not (1 of 7). The third reading failed: where both kinds "
           "of door order a pair, they agree. So the doors are not opposed; the ones others hold simply carry no information about what follows. The way in a vendor can earn "
           "is the one that leads somewhere (PT112; robustness for PT99).")
    return res, inf


def r08():
    s = S("L20261229-08")
    res = (f"All 319: {s['all319'][0]} ({s['all319'][1]}). Best k {s['best_k'][0]} ({s['best_k'][1]}); null mean {s['null'][0]} ({s['null'][1]}). Prediction {s['prediction'][0]}. "
           f"Cluster sizes: {s['cluster_sizes'][0]}; smallest: {s['smallest_cluster'][0]} ({s['smallest_cluster'][1]}). Most agendas about their challenges: {s['toward_customer_top'][0]}; "
           f"fewest: {s['toward_customer_bottom'][0]}. Range (options 4–5): {s['range_4_5'][0]}.")
    inf = ("There is one agenda. The 39 kinds of decision-maker do not fall into types by what salespeople bring to the meeting beyond what sampling gives: about six in ten "
           "of every group meet product talk or a keyword-triggered pitch. The segmented playbook does not reach the customer as a different agenda. Within that one agenda "
           "the share meeting interest in their challenges runs from 24% (companies with $5–9.9 billion revenue, IT C-level) to 4% in the public sector (PT01, PT62 robustness).")
    return res, inf


def r09():
    s = S("L20261229-09")
    res = (f"All 319: {s['all319'][0]}. Inertia {s['inertia'][0]} ({s['inertia'][1]}). Axes: {s['axis_shares'][0]}. Axis 1 bands: {s['band_order_axis1'][0]}; axis 2 bands: "
           f"{s['band_order_axis2'][0]}. Far from the open door: {s['axis1_open_door_low'][0]}. Heaviest screening (axis 2): {s['axis2_heavy'][0]}; lightest: {s['axis2_light'][0]}. "
           f"Levels: {s['levels'][0]}. Fixed readings: levels {s['p_levels'][0]}; countries {s['p_countries'][0]} ({s['p_countries'][1]}). Axis 2 (after results): levels {s['p_levels_axis2'][0]}.")
    inf = ("The kinds of decision-maker do differ on screening — the one 'alike' reading that broke today (inertia over twice the subsample null). But the main line on the map "
           "is not how much is screened: it is whether the door is open at all. Almost no C-level decision-maker (6%) has fewer than a fifth of requests screened out, against "
           "about four in ten directors and US-headquartered decision-makers. The degree of screening is the second line, with vice presidents, weekly takers and the UK at "
           "the heavy end. The 'gatekeeper' is a property of who the vendor wants to reach (PT10, PT13 robustness; PT62 contrast).")
    return res, inf


def r10():
    s = S("L20261229-10")
    res = (f"{s['patterns'][0]} patterns: {s['emerging'][0]} emerging ({s['emerging'][1]}), {s['candidate'][0]} candidate, {s['withdrawn'][0]} withdrawn. Status changes: "
           f"{s['status_changes'][1]}. Emerging on direction only: {s['emerging_direction_only'][0]} ({s['emerging_direction_only'][1]}). Cells: {s['cells_total'][0]} "
           f"({s['cells_total'][1]}); today {s['cells_today'][0]} ({s['cells_today'][1]}); patterns touched {s['patterns_touched_today'][0]}. Contrasts today: {s['contrasts_today'][1]}.")
    inf = ("One status change and four new candidates. PT107 (the public sector served worse) emerges on the replication named in advance — but on a narrow, uncorrected "
           "reading at the door, so it joins PT15 as emerging on direction only, for Scott's eye. Nine contrasts today, the most in a week: the internal stall (PT04) is not "
           "the leading reason a purchase is lost; competence praised (PT106) and the free-floating abstract (PT08) do not survive the person's three answers read together; "
           "and segments do differ on screening (PT62). New candidates: priorities in tiers (PT109), the calendar's European customer (PT110), one lens per person (PT111), "
           "the doors the decision-maker holds (PT112).")
    return res, inf


RESULTS = {f"L20261229-{i:02d}": f for i, f in enumerate([r01, r02, r03, r04, r05, r06, r07, r08, r09, r10], start=1)}


def svgs(row):
    return [p.strip() for p in row.outputs.split(";") if p.strip().endswith(".svg")]


READING = [
    "- **Authority.** Scott's order of 2026-12-03 (stored lab prompt). `GOVERNANCE.md` on `main` is 1.3.0; the lane rules proposed in PR #62 and PR #66 are followed where they apply: validity engine, content as data, verdicts only from @Hokies92, nothing made canon. The lab's shape (10 analyses, `exploration/lab/`, branch `explore/lab-<date>`) follows Scott's order.",
    "- **Base.** Cut from `main` (`184f203`). The 2026-12-03 to -28 runs (PR #67–#92) are not merged, so the shared files are carried forward from the 2026-12-28 branch (`74d4277`): `exploration/lab/patterns.csv`, `method_candidates.csv`, `verdicts.csv` and `accepted/index.csv` on this branch contain everything from the earlier runs, updated. If the PRs are merged in order, this branch's versions supersede the earlier ones. Files read from earlier run branches (patterns, meta-matrix, catalogue) are snapshotted unchanged in `inputs/` with their source commit and SHA-256 (`inputs/inputs_manifest.csv`).",
    "- **Verdicts.** PR #67–#92 have no comments, reviews or review comments from @Hokies92 (GitHub REST, checked this run). `verdicts.csv` and `accepted/index.csv` stay empty; no output is accepted yet, so no accepted output is an input today. Twenty-six runs (260 analyses) now wait for a verdict.",
    "- **Readings named in advance (replication quota, applied as practice; the rule is still for Scott).** Two of ten: PT107 translated to the door on answers not yet behind it (L20261229-01, P1 and P2 fixed) and the split of PT99's doors named on 2026-12-28 (L20261229-07, S1–S3 fixed). Predictions from earlier patterns were also fixed before results in L20261229-03, -04, -05, -06, -08 and -09.",
    "- **Where to look (chosen today).** Leads named on 2026-12-28: PT107 at Access (L20261229-01); the doors split (L20261229-07); PT106 rotated to the abstract answer (L20261229-06, read as configurations, not pairs). New lines: method × question pairs the engine passes and no run had used — BY02 on Q15 (L20261229-04), LM34 on Q17 (L20261229-05), CM02 on Q14 (L20261229-08), CM01 on Q5 (L20261229-09); the size bias carried from appointments to answers (L20261229-03); the vendor's ranked list as a joint statement about ranks (L20261229-02). Not taken: PT108's calendar × meeting value (engine gap, carried); PT15 on the agenda (not expressible, P20261229-01); PT106 on the behaviour layer (named below for a later run).",
    "- **Changes made after seeing results (stated, exploratory).** L20261229-09: axis 1 did not order the screening bands as the orientation rule assumed — it opposes the open door to the middle — so the two fixed readings are reported as fixed (both not held) and the same readings on axis 2, plus each group's open-door share, were added after the first run. L20261229-03: the docstring's count of readings was corrected from 86 to 77 (no reading changed), and a pandas name clash in the plotting code was fixed (no number changed). The statements of PT109–PT112, and the role of each of today's cells, were written after seeing results. No threshold, item set, group set, prior, null, prediction or pattern rule was changed after results.",
    "- **Standards carried from Scott's review of 2026-12-03:** many tests corrected together (BH: L20261229-01, -05, -06, -07; Holm: L20261229-02); worst-case bound for answers of the same people (L20261229-02); written answers compared only within the same person and never with survey shares (L20261229-06); predictions named before results; pattern status by the rule fixed in advance, unchanged.",
    "- **Data.** Group-level shares from `04_analytics_library/outputs/T01/gate_profile.csv`; groups from `01_instrument_reconstruction/cohorts.csv` and `cohort_dimensions.csv`; wording from `question_map.csv`; vendor vocabulary from `asymmetry_lexicon.csv`; written codes from `05_open_ended/codes.csv` and `coding_frame.csv`; registers and the engine's lists from `06_visualization/inventory/`; earlier lab outputs from `inputs/`. Counts are reconstructed as round(share × base). No respondent is given a role level or stakeholder type. The study date is not used.",
    "- **Integrity.** `sha256sum -c 00_source/MANIFEST.sha256` passes; every script re-runs byte-identical (`scripts/run_all.py`); the diff touches only `exploration/lab/`.",
]

NEXT = [
    "PT107 now emerges on a narrow, uncorrected reading. Fixed in advance for a later run: the same BY03 design on the Baseline answers (Q1, Q2) — a third gate — with the prediction 'public sector below the pooled mean in more than half the readings where tau > 0'; if it fails, PT107 should go back to candidate under the cooling-off proposal.",
    "PT110 (the calendar's European customer): rests on a between-group model. A within-region reading needs a region × appointments cross table the source does not publish; meanwhile LM07 with country as the partition is blocked by R05 (P20261229-03 — a ruling for Scott).",
    "PT111 (one lens per person) rests on one configuration before correction. Rotation to the behaviour layer (30 codes, more mentions per person): does a person who names 'knows my business' name it in all three answers? CFA on the five most frequent behaviour codes, BH across 40.",
    "PT112: the doors others hold carry no information about what follows. Named for a later run: does the referral's source matter at the door itself — do groups more moved by a superior's referral (Q4_4) accept more appointments (Q6)? CM04 if the engine pairs Q4_4 with a binned Q6 field (engine gap).",
    "L20261229-05: decision-makers whose companies sell only to businesses find the case harder (before correction). Translation to Vision: do they also find vendor material less useful for building the case (Q18 options 1–3)? LM34 unchanged on Q18 by the sells-to line, prediction fixed now.",
    "Engine gaps carried: contact roles (P20261229-02); a binary Q14 field paired with Q18__self_built (P20261229-01); industry × function cross tables; Q9, Q10, Q16, Q19 top-box fields and a binned Q6 field.",
]

RULE_PROPOSALS = [
    "**Emergence on an uncorrected reading (for Scott; new).** PT107 emerged today on a replication named in advance whose prediction held only as 'more than half' (5 of 9) and with nothing beyond BH. The status rule counts it; the 'tested' flag shows direction only. Proposal: an emerging pattern needs at least one supporting cell that rests on a corrected test or a worst-case bound (carried as a proposal since 2026-12-14) — under it PT15 and PT107 would stay candidates.",
    "**Replication quota (for Scott; applied today as practice).** Two of ten analyses carried readings named in advance; one held narrowly (PT107), one held in two of three readings (the doors split). Proposal unchanged from 2026-12-28.",
    "**Weighting with a small group (for Scott; new).** L20261229-03 left out country, revenue and industry because one group in each is below 25. A weighting puts such a group into a total without comparing it. Ruling asked: may a group below 25 enter a weighted total (shown, never compared), or does R05 exclude it from every computation?",
    "**An equivalence margin for 'no difference' readings (for Scott; carried).** Today four 'alike' readings (L20261229-01, -04, -05, -08) were read against sampling, not a margin, so they count as robustness only.",
    "**Sibling patterns on the same answers (for Scott; carried).** PT112 reads the Q3–Q6 answers behind PT99; PT110 the Q6 answers behind PT19 and PT108. Under the proposal of 2026-12-23 each would count as robustness of the older pattern rather than as a new pattern's support.",
    "**Carried from earlier runs.** Register the contact role; link vendor views by lexicon id; merge PT73 into PT01; breadth of an evidence cell; __topbox fields for Q9, Q10, Q16, Q19; NODF as a register method; Fréchet bounds as a standard output; one-sided nulls on networks; subsample null as the default; same-run emergence (cooling-off); the vendor's vocabulary as an engine field.",
    "**Two new method candidates today.** LM37 configural frequency analysis (L20261229-06) and LM38 joint confidence sets for ranks (L20261229-02), each with a full citation and testable prerequisites in `method_candidates.csv`. LM04, LM07, LM30 and LM34 used again; the other four analyses use register methods (BY03, BY02, CM02, CM01).",
]

# ---------------------------------------------------------------- report.md
def report():
    runs = A[A.status == "run"]
    L = [f"# Analysis lab — {DATE}", "",
         "Daily analysis lab, twenty-seventh run. Exploration only: nothing here is canon, and nothing here is a finding until Scott accepts it.", ""]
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
    L += ["## Patterns", "", "Method LM04 (meta-matrix; `outputs/L20261229-10_meta_matrix.csv` holds every evidence cell, earlier and new). A pattern is EMERGING "
          "only when supporting outputs come from at least two vantage points or lines of demarcation and rest on at least two different source questions; a "
          "cell that reads answers already behind the pattern is robustness and does not count; written answers beside structured ones are colour and never "
          "count. 'Tested' (reported, not used for status): whether any supporting or robustness cell rests on a corrected test or a worst-case bound. "
          "Statements are INFERRED.", "",
          "| Pattern | Status (previous) | Tested | Statement (INFERRED) | Supporting | Robustness today | Contrasts / limits | Why this status |", "|---|---|---|---|---|---|---|---|"]
    M = pd.read_csv(lc.OUT / "L20261229-10_meta_matrix.csv", keep_default_na=False)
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
    s9 = S("L20261229-10")
    H = ["<!DOCTYPE html>", '<html lang="en">', "<head>", '<meta charset="utf-8">', '<meta name="viewport" content="width=device-width, initial-scale=1">',
         f"<title>Decision Maker Study lab — {DATE}</title>",
         '<meta name="claude:search" content="A daily research notebook page for a survey of 319 business decision-makers about their experience with vendors and salespeople. '
         'Each section shows one analysis: a question, a chart, the result, a labelled interpretation and its limits, followed by a tally of patterns that recur across runs. '
         'Reads like a lab report or a set of research plates.">',
         '<meta name="claude:viewport-fit-sides" content="cover">',
         '<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600&family=Space+Grotesk:wght@700&display=swap" rel="stylesheet">',
         f"<style>{CSS}</style>", "</head>", "<body>"]
    H += ['<header class="band head"><div class="wrap">', f"<h1>Analysis lab — <span style=\"white-space:nowrap\">{DATE}</span></h1>",
          "<p>Ten analyses of what 319 decision-makers report, each from a different vantage point. Two carry readings named in advance: the public sector "
          "translated to the door (it holds, narrowly) and the split between the doors a decision-maker holds and the doors others hold (the first order the groups as "
          "everything that follows does; the second does not). Analytical views: the vendor's ranked lists as joint statements about ranks (priorities come in tiers, not "
          "lists); the customer a vendor's calendar shows (a European one); where purchases are lost, by persona key (the same everywhere); the business case as a "
          "composition (most customers can build it). Holistic views: one person's three written answers as configurations (one lens, not a win/loss logic); the agenda "
          "types (there is one agenda); the gatekeeper map (the open door is the main line, and almost no C-level has one); and the pattern matrix. Exploration only: "
          "nothing here is a finding until Scott accepts it. Every number is read from a committed data file by a committed script; readings marked INFERRED are "
          "interpretation.</p>",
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
          f"<pre>accept {e(runs.iloc[0].output_id)}\nreject {e(runs.iloc[1].output_id)} — &lt;reason&gt;\naccept PT112</pre>",
          f"<p class='inf'>Source: <code>exploration/lab/runs/{DATE}/report.md</code> on branch <code>explore/lab-{DATE}</code>.</p>", "</div></main>", "</body>", "</html>"]
    (RUN / "index.html").write_text("\n".join(H) + "\n", encoding="utf-8")


if __name__ == "__main__":
    report()
    page()
