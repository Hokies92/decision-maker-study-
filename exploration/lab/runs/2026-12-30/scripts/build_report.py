#!/usr/bin/env python3
"""build_report.py — writes exploration/lab/runs/2026-12-30/report.md and index.html from committed files only: the catalogue
(analyses.csv), each output's summary and data files, exploration/lab/patterns.csv and method_candidates.csv. Every number in
the report and on the page is read from those files; readings are authored and tagged INFERRED. Structure carried from the
2026-12-29 run (commit a711d62).
Usage: python3 -I exploration/lab/runs/2026-12-30/scripts/build_report.py  (after write_analyses.py and L01–L10)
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
    s = S("L20261230-01")
    res = (f"Readings: {s['readings'][0]} ({s['readings'][1]}). Spread beyond sampling (tau > 0): {s['tau_positive'][0]} ({s['tau_positive'][1]}); share {s['share_tau_positive'][0]} "
           f"({s['share_tau_positive'][1]}). P1 {s['p1_public_sector'][0]}: {s['p1_public_sector'][1]}. Where it was decided: {s['public_where_spread'][0]}. Public sector raw: "
           f"{s['public_sector_raw'][0]}. Heterogeneity: {s['heterogeneity'][0]} ({s['heterogeneity'][1]}). Industries: {s['industries'][0]}.")
    inf = ("The prediction fixed yesterday held again, by one reading: where industries spread beyond sampling at Baseline, the public sector sits below the mean in three of "
           "four. The clearest case is money, not a quality: half the public-sector decision-makers say their firm spends more with strategic providers, against about four in "
           "five across the industries (before correction, BH 0.07). With the room and the door, PT107 now holds at three gates, each time narrowly and never beyond "
           "correction: the public sector stands a little apart before, at and after the first contact, and no single reading proves it.")
    return res, inf


def r02():
    s = S("L20261230-02")
    res = (f"Respondents: {s['respondents'][0]}. Behaviours: {s['top_codes'][0]}. Margins: {s['margins'][0]}. Types beyond BH: {s['types'][0]}; antitypes: {s['antitypes'][0]}; "
           f"before correction: {s['uncorrected'][0]}. P1 {s['p1_knows_business_all_three'][0]}: {s['p1_knows_business_all_three'][1]}. P2 {s['p2_no_coherent_type'][0]}: "
           f"{s['p2_no_coherent_type'][1]}.")
    inf = ("No configuration is a type after correction, so 'one lens per person' stays at direction only (knowing the business named in all three answers by 6 people against "
           "3.6 expected). The margins carry the sharper reading. What the same people say sets a vendor apart (knowing the business 0.37, solving the problem 0.19) is what they "
           "credit in their best (0.36, 0.20). What they find in their worst is a salesperson putting the sale before their needs (0.33): they rarely say it (0.11) and almost "
           "never credit it (0.06). New candidate PT113: ask customers what matters and you hear the winner's virtues, not the failure that loses.")
    return res, inf


def r03():
    s = S("L20261230-03")
    res = (f"All 319: {s['all319'][0]} ({s['all319'][1]}). Distance beyond BH: {s['distance_bh'][0]} ({s['distance_p05'][0]} below 0.05; {s['distance_p05'][1]}). P1 "
           f"{s['p1_exclusively_businesses'][0]}: {s['p1_exclusively_businesses'][1]}. P2 {s['p2_alike'][0]}. Sells-to trend: {s['sellsto_trend'][0]} ({s['sellsto_trend'][1]}). "
           f"Carries more: {s['carries_up'][0]}; less: {s['carries_down'][0]}. Travels less: {s['travels_down'][0]}.")
    inf = ("The lead named yesterday does not carry. Decision-makers whose companies sell only to businesses read vendor material slightly less favourably than all 319, well "
           "within sampling, and there is no trend along what a company sells. No kind of decision-maker departs from all 319 after correction. Before correction, C-level "
           "decision-makers stand out on the favourable side and the public sector on the other, the same two groups that sit at the ends of earlier readings (PT43, PT107). "
           "About seven in ten say vendor material lets them quantify impact at least in part. About three in ten build the case largely or wholly themselves.")
    return res, inf


def r04():
    s = S("L20261230-04")
    res = (f"Items: {s['items'][0]}. A: {s['A_range'][0]} ({s['A_range'][1]}). By gate: {s['by_gate'][0]}. Least agreement: {s['lowest'][0]}. Most: {s['highest'][0]}. "
           f"P1 {s['p1_no_two_camps'][0]} ({s['p1_no_two_camps'][1]}). P2 {s['p2_access_lowest'][0]} ({s['p2_access_lowest'][1]}). P3 {s['p3_alike'][0]} ({s['p3_alike'][1]}).")
    inf = ("Most answers have a typical customer, and no answer splits decision-makers into two camps. Agreement is weakest at the door: how many requests staff screen out "
           "(0.28), and answering through LinkedIn or by letter. It is also weak on what vendor material does for the case (0.44). It is strongest at the meeting: follow-ons "
           "(0.82) and salespeople prepared on their own products (0.80). The prediction that Access would have the lowest median by gate failed. Baseline has a single item, "
           "and Access, Vision and Case sit close together. After correction, no group's answer has a different shape from all 319, and before correction fewer depart than "
           "chance would give. New candidate PT114.")
    return res, inf


def r05():
    s = S("L20261230-05")
    res = (f"Respondents: {s['respondents'][0]}. Rules: {s['rules'][0]} ({s['rules'][1]}). Beyond BH: {s['beyond_bh'][0]} ({s['beyond_bh'][1]}). Before correction: "
           f"{s['uncorrected'][1]}. P1 {s['p1_diagonal_lift'][0]}: {s['p1_diagonal_lift'][1]}. P2 {s['p2_diagonal_bh'][0]}. Frame shift inside the person (exact McNemar, BH): "
           f"{s['frame_shift_mcnemar'][0]}.")
    inf = ("Rules linking the best to the worst are weak. None survives correction, and the same behaviour on both sides is only somewhat more common than chance (median lift "
           "1.9 against 1.1). The companion test is the finding: inside the same person, six of ten behaviours sit almost entirely on one side. 'Puts my needs before their "
           "sale' is named only in the worst by 36 people and only in the best by 4; continuity, solving the problem, insight and product knowledge sit on the best side. A "
           "customer's worst is not the absence of what they praise in their best. It is a different failure. This strengthens PT20 and PT104 on the same written answers "
           "(robustness, not new support).")
    return res, inf


def r06():
    s = S("L20261230-06")
    res = (f"Pairs: {s['pairs'][0]} ({s['pairs'][1]}). ρ: {s['rho_range'][0]} ({s['rho_range'][1]}). Beyond BH: {s['beyond_bh'][0]} ({s['beyond_bh'][1]}). Before correction "
           f"only: {s['uncorrected'][1]}. P1 {s['p1_others_doors_unrelated'][0]}: {s['p1_others_doors_unrelated'][1]}. By referral: {s['by_referral'][0]}.")
    inf = ("The prediction held only at its boundary (5 of 24 positive pairs beyond correction), and the shape matters more than the count: the source of the referral splits "
           "the groups. Kinds of decision-maker who more often act on a referral from a subordinate or an outside colleague are the kinds who answer salespeople directly. "
           "Kinds more often moved by a superior's referral are the kinds who answer less (email −0.46, beyond correction). For groups that do not take the direct approach, the "
           "door from above may be the one that opens. New candidate PT115, and a limit on 'reachability is one trait' (PT99). These are groups, not people.")
    return res, inf


def r07():
    s = S("L20261230-07")
    res = (f"Tests: {s['tests'][0]}. Beyond BH: {s['beyond_bh'][0]}. Before correction: {s['uncorrected'][1]}. P1 {s['p1_no_trend'][0]}. P2 {s['p2_measurement_first'][0]}: "
           f"{s['p2_measurement_first'][1]}. Leaders: {s['leaders'][0]}. Weekly group above: {s['weekly_above'][0]}. Very important by contact: {s['very_important'][0]}.")
    inf = ("Nothing trends along contact frequency beyond correction, so more contact does not change what decision-makers need at the plan (PT76 holds). What changes is "
           "intensity. The weekly-contact group calls the kinds of help 'very important' more often than the other groups (all five items against "
           "the monthly group, four of five against the quarterly), while 'important at all' does not move the same way. The customers a vendor hears most amplify the list; they do not reorder it (new candidate PT116, direction only). Measurement leads "
           "overall, but not robustly, and not in the quarterly group (P2 not held).")
    return res, inf


def r08():
    s = S("L20261230-08")
    res = (f"Variance: {s['eigen'][0]}. PC1: {s['pc1_vs_null'][0]}; {s['pc1_vs_null'][1]}. P1 {s['p1_no_structure'][0]}. P2 {s['p2_vendor_vs_inside'][0]}: "
           f"{s['p2_vendor_vs_inside'][1]}. PC2: {s['pc2_loadings'][0]}. Ends of PC1: {s['pc1_ends'][0]}.")
    inf = ("The first component of why kinds of decision-maker pull back from a purchase is not beyond sampling (p 0.07), so segments do not form loss types (PT62). The "
           "fixed reading that the main line would run between the vendor's side and the inside of the company failed. The first line runs from 'went with a different "
           "vendor' to 'too risky', with managers toward risk and vice presidents toward the competitor (descriptive only). Two internal reasons (others not on board, "
           "momentum lost) load most on the second component, beside 'a different vendor' (p 0.047 before correction).")
    return res, inf


def r09():
    s = S("L20261230-09")
    res = (f"Tau-b: {s['tau_b'][0]} ({s['tau_b'][1]}). Flips: {s['flips'][0]}. P1 {s['p1_same_first'][0]}: {s['p1_same_first'][1]}. P2 {s['p2_median_tau'][0]}. Settled "
           f"reversals: {s['settled_reversals'][0]}. Largest rank shifts: {s['largest_rank_shift'][0]}. Groups: {s['groups'][0]}.")
    inf = ("The inversion the lab expected is not there: the vendor's favourable cut keeps the decision-maker's order. In every grid the two cuts rank items alike (median "
           "τb 0.72), no reversal is settled at the worst-case bound, and five of six grids keep the same leader. The exception is the plan (Q19): measurement leads what is "
           "'very important', and a model of how the pieces fit leads what is 'important at all' (PT21 again). What a favourable summary hides is intensity, not order (new "
           "candidate PT117). Orders inside groups vary more, above all for vendor material and the plan.")
    return res, inf


def r10():
    s = S("L20261230-10")
    res = (f"{s['patterns'][0]} patterns: {s['emerging'][0]} emerging ({s['emerging'][1]}), {s['candidate'][0]} candidate, {s['withdrawn'][0]} withdrawn. Status changes: "
           f"{s['status_changes'][1]}. Emerging on direction only: {s['emerging_direction_only'][0]} ({s['emerging_direction_only'][1]}). Cells: {s['cells_total'][0]} "
           f"({s['cells_total'][1]}); today {s['cells_today'][0]} ({s['cells_today'][1]}); patterns touched {s['patterns_touched_today'][0]}. Contrasts today: {s['contrasts_today'][1]}.")
    inf = ("Five new candidates and no change of status. PT107 holds at a third gate on the reading fixed in advance, again narrowly and without correction, so it stays "
           "emerging on direction only, for Scott's eye. The day's sharpest reading sits on written answers and counts as robustness of PT20 and PT104: a person's worst is "
           "written about putting the sale first, which their best and their abstract answer almost never name. Five contrasts: the main loss line is competitor against risk "
           "(PT04); reachability splits by referral source (PT99); measurement is not first in every contact group (PT21); agreement is not lowest at the door by gate (PT02); "
           "and PT107 again holds only in its narrow form.")
    return res, inf


RESULTS = {f"L20261230-{i:02d}": f for i, f in enumerate([r01, r02, r03, r04, r05, r06, r07, r08, r09, r10], start=1)}


def svgs(row):
    return [p.strip() for p in row.outputs.split(";") if p.strip().endswith(".svg")]


READING = [
    "- **Authority.** Scott's order of 2026-12-03 (stored lab prompt). `GOVERNANCE.md` on `main` is 1.3.0; the lane rules proposed in PR #62 and PR #66 are followed where they apply: validity engine, content as data, verdicts only from @Hokies92, nothing made canon. The lab's shape (10 analyses, `exploration/lab/`, branch `explore/lab-<date>`) follows Scott's order.",
    "- **Base.** Cut from `main` (`184f203`). The 2026-12-03 to -29 runs (PR #67–#93) are not merged, so the shared files are carried forward from the 2026-12-29 branch (`a711d62`): `exploration/lab/patterns.csv`, `method_candidates.csv`, `verdicts.csv` and `accepted/index.csv` on this branch contain everything from the earlier runs, updated. If the PRs are merged in order, this branch's versions supersede the earlier ones. Files read from earlier run branches (patterns, meta-matrix, catalogue) are snapshotted unchanged in `inputs/` with their source commit and SHA-256 (`inputs/inputs_manifest.csv`).",
    "- **Verdicts.** PR #67–#93 have no comments, reviews or review comments from @Hokies92 (GitHub REST, checked this run). `verdicts.csv` and `accepted/index.csv` stay empty; no output is accepted yet, so no accepted output is an input today. Twenty-seven runs (270 analyses) now wait for a verdict.",
    "- **Readings named in advance (replication quota, applied as practice; the rule is still for Scott).** Three leads fixed on 2026-12-29 were run as named: PT107 at Baseline (L20261230-01), PT111 rotated to behaviours (L20261230-02), the business-case lead translated to vendor material (L20261230-03); the PT112 lead ran in its expressible form (L20261230-06; the named form is P20261230-02). Predictions were also fixed before results in L20261230-04, -05, -07, -08 and -09.",
    "- **Where to look (chosen today).** The leads above, plus lines no run had used: the shape of every ordered answer (LM39, new), rules between one person's best and worst (LM40, new), the plan along contact frequency (DC02 on Q19 by contact), a map of the loss reasons (CM03 on Q15) and the favourable against the emphatic cut inside every grid (DS03 with tau-b).",
    "- **Changes made after seeing results (stated, exploratory).** L20261230-05: the exact McNemar companion (frame shift of each behaviour inside the person) was added after the rules were first computed; it is reported as a companion, not a prediction. L20261230-03: the P1 label was refined after the first run to separate 'held' from 'direction only (within sampling)'; the number did not change. L20261230-02: a label format was clarified (respondent counts). No design, threshold or prediction was changed after results.",
    "- **Standards carried from Scott's review of 2026-12-03:** many tests corrected together (BH: L20261230-01, -02, -04, -05, -06, -07); worst-case bound for answers of the same people (L20261230-07, -09); written answers compared only within the same person and never with survey shares (L20261230-02, -05); predictions named before results; pattern status by the rule fixed in advance, unchanged.",
    "- **Data.** Group-level shares from `04_analytics_library/outputs/T01/gate_profile.csv`; groups from `01_instrument_reconstruction/cohorts.csv` and `cohort_dimensions.csv`; wording from `question_map.csv`; written codes from `05_open_ended/codes.csv` and `coding_frame.csv`; registers and the engine's lists from `06_visualization/inventory/`; earlier lab files from the 2026-12-29 branch, snapshotted in `inputs/`. No respondent is given a role level or stakeholder type; the study date is not used.",
    "- **Integrity.** `sha256sum -c 00_source/MANIFEST.sha256` passes; every script re-runs byte-identical (`scripts/run_all.py`); the diff touches only `exploration/lab/`.",
]

NEXT = [
    "PT107 now holds at three gates on narrow, uncorrected readings. A reading that could settle it: one pooled test of 'public sector below the mean' across every reading with tau > 0 from all three gates (Fisher's combination or a sign test across the 29 readings), fixed now — it would give PT107 its first corrected cell or send it back to candidate.",
    "PT113 (the abstract answer describes the best vendor): rests on descriptive shares of one layer. Rotation named now: the same three-frame margins on the SERVQUAL and lexicon layers — does the abstract answer match the best more than the worst on every layer? Prediction: in each layer the said–credited distance (L1 over codes) is smaller than the said–found distance.",
    "PT115 (the door from above): ecological. Named now: does the superior's referral run against the direct channels inside role level — is it the managers' and directors' door? Q4_4 'Frequently' along level with Cochran–Armitage (IS/LM06, expressible), prediction: rises toward the lower levels.",
    "PT116 (the weekly customer speaks in stronger terms): one question. Translation named now: the same top-box-only rise along contact frequency at Agree (Q8) and Vision (Q12), DS03 top box vs top two by contact; prediction: top box rises on more items than top two in both.",
    "L20261230-04 (agreement): the least agreement sits on screening (Q5). Whether the flat spread on Q5 is a spread inside every group or a mix of groups that each agree is a within/between decomposition (CY01 lens on A) for a later run.",
    "Engine gaps carried: vendor mentions (P20261230-01); a binary Q6 field paired with Q4 (P20261230-02); contact roles (P20261230-03); a binary Q14 field paired with Q18__self_built; industry × function cross tables; Q9, Q10, Q16, Q19 top-box fields.",
]

RULE_PROPOSALS = [
    "**Emergence on an uncorrected reading (for Scott; carried from 2026-12-29).** PT107 gained a third supporting cell today, again on a prediction that held by one reading and with nothing beyond BH. Under the proposal (an emerging pattern needs at least one supporting cell that rests on a corrected test or a worst-case bound) PT107 and PT15 would stay candidates. A pooled test across the readings is named for a later run.",
    "**Replication quota (for Scott; applied today as practice).** Four of ten analyses ran leads named the day before; one held narrowly (PT107), one held at its boundary (PT112 rotated), two did not carry (the business-case lead; PT111 stays direction only).",
    "**Written-answer readings on the same answers (for Scott; carried).** L20261230-02 and -05 read the same Q21–Q25 answers as many earlier cells; under the strict same-answers rule both count as robustness. The within-person McNemar frame shift (L20261230-05) is the first corrected cell for PT20 on behaviours; whether a corrected re-reading of the same answers should be able to lift 'tested' but not status is unchanged.",
    "**An equivalence margin for 'no difference' readings (for Scott; carried).** Today five 'alike' readings (L20261230-01, -03, -04, -07, -08) were read against sampling, not a margin, so they count as robustness only.",
    "**Response style as a line (for Scott; new).** PT116 reads intensity, not order: the weekly-contact group uses the top box more. SM05 (response-style check) is in the register but has no valid combination in the engine (person-level); a group-level form — top-box share minus top-two share inside one item, compared along an ordered line — would be expressible if Scott wants it registered.",
    "**Carried from earlier runs.** Register the contact role; register vendor mentions; link vendor views by lexicon id; merge PT73 into PT01; breadth of an evidence cell; __topbox fields for Q9, Q10, Q16, Q19; NODF as a register method; Fréchet bounds as a standard output; one-sided nulls on networks; subsample null as the default; same-run emergence (cooling-off); the vendor's vocabulary as an engine field; weighting with a group below 25.",
    "**Two new method candidates today.** LM39 van der Eijk's agreement A (L20261230-04) and LM40 association rules with lift between two frames of one person (L20261230-05), each with a full citation and testable prerequisites in `method_candidates.csv`. LM04, LM34 and LM37 used again; the other five analyses use register methods (BY03, CM04, DC02, CM03, DS03).",
]

# ---------------------------------------------------------------- report.md
def report():
    runs = A[A.status == "run"]
    L = [f"# Analysis lab — {DATE}", "",
         "Daily analysis lab, twenty-eighth run. Exploration only: nothing here is canon, and nothing here is a finding until Scott accepts it.", ""]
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
    L += ["## Patterns", "", "Method LM04 (meta-matrix; `outputs/L20261230-10_meta_matrix.csv` holds every evidence cell, earlier and new). A pattern is EMERGING "
          "only when supporting outputs come from at least two vantage points or lines of demarcation and rest on at least two different source questions; a "
          "cell that reads answers already behind the pattern is robustness and does not count; written answers beside structured ones are colour and never "
          "count. 'Tested' (reported, not used for status): whether any supporting or robustness cell rests on a corrected test or a worst-case bound. "
          "Statements are INFERRED.", "",
          "| Pattern | Status (previous) | Tested | Statement (INFERRED) | Supporting | Robustness today | Contrasts / limits | Why this status |", "|---|---|---|---|---|---|---|---|"]
    M = pd.read_csv(lc.OUT / "L20261230-10_meta_matrix.csv", keep_default_na=False)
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
    s9 = S("L20261230-10")
    H = ["<!DOCTYPE html>", '<html lang="en">', "<head>", '<meta charset="utf-8">', '<meta name="viewport" content="width=device-width, initial-scale=1">',
         f"<title>Decision Maker Study lab — {DATE}</title>",
         '<meta name="claude:search" content="A daily research notebook page for a survey of 319 business decision-makers about their experience with vendors and salespeople. '
         'Each section shows one analysis: a question, a chart, the result, a labelled interpretation and its limits, followed by a tally of patterns that recur across runs. '
         'Reads like a lab report or a set of research plates.">',
         '<meta name="claude:viewport-fit-sides" content="cover">',
         '<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600&family=Space+Grotesk:wght@700&display=swap" rel="stylesheet">',
         f"<style>{CSS}</style>", "</head>", "<body>"]
    H += ['<header class="band head"><div class="wrap">', f"<h1>Analysis lab — <span style=\"white-space:nowrap\">{DATE}</span></h1>",
          "<p>Ten analyses of what 319 decision-makers report, each from a different vantage point. Four ran leads named yesterday: the public sector at a third "
          "gate (it holds again, narrowly), one person's three written answers on behaviours (still direction only), vendor material by what the customer's company sells "
          "(the lead does not carry) and the doors others hold against the door the decision-maker holds (a superior's referral opens a different door). New lines: the "
          "shape of every ordered answer (there is a typical customer, except at the door); one person's best against their worst (the worst is written about putting the "
          "sale first, which the best almost never names); the plan along contact frequency (the most-met customers speak in stronger terms); the loss reasons as a map "
          "(competitor against risk, not vendor against inside); and the favourable against the emphatic cut (the order holds; intensity is what the summary hides). "
          "Exploration only: nothing here is a finding until Scott accepts it. Every number is read from a committed data file by a committed script; readings marked "
          "INFERRED are interpretation.</p>",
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
          f"<pre>accept {e(runs.iloc[0].output_id)}\nreject {e(runs.iloc[1].output_id)} — &lt;reason&gt;\naccept PT113</pre>",
          f"<p class='inf'>Source: <code>exploration/lab/runs/{DATE}/report.md</code> on branch <code>explore/lab-{DATE}</code>.</p>", "</div></main>", "</body>", "</html>"]
    (RUN / "index.html").write_text("\n".join(H) + "\n", encoding="utf-8")


if __name__ == "__main__":
    report()
    page()
