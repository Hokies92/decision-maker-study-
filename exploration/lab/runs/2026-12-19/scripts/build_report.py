#!/usr/bin/env python3
"""build_report.py — writes exploration/lab/runs/2026-12-19/report.md and index.html from committed files only: the catalogue
(analyses.csv), each output's summary and data files, exploration/lab/patterns.csv and method_candidates.csv. Every number in
the report and on the page is read from those files; readings are authored and tagged INFERRED. Structure carried from the
2026-12-18 run (commit c34fc19).
Usage: python3 -I exploration/lab/runs/2026-12-19/scripts/build_report.py  (after write_analyses.py and L01–L10)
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
    s = S("L20261219-01")
    res = (f"All 319 — P1 {s['P1_all_319'][0]} ({s['P1_all_319'][1]}); P2 {s['P2_all_319'][0]}; P3 {s['P3_all_319'][0]}. Groups where the margins force some decision-makers to "
           f"hold both views: P1 {s['P1_groups_forced'][0]} of {s['groups'][0]} (conservative bound above 0 in {s['P1_groups_forced'][1].split('in ')[-1]}); P2 {s['P2_groups_forced'][0]} "
           f"(conservative {s['P2_groups_forced'][1].split('in ')[-1]}); P3 {s['P3_groups_forced'][0]} (conservative {s['P3_groups_forced'][1].split('in ')[-1]}). Forced share across groups: "
           f"P1 {s['P1_lower_range'][0]}; P2 {s['P2_lower_range'][0]}; P3 {s['P3_lower_range'][0]}. Highest: P1 {s['P1_highest'][0]}; P3 {s['P3_highest'][0]}. "
           f"Level (forced share, negative / positive agreement): P1 {s['P1_level'][0]}; P3 {s['P3_level'][0]}.")
    inf = ("The opposite verdicts on vendor material are not two camps. Even without any person's pair of answers, the margins force at least one decision-maker in six "
           "to call much of the material useless and call it relevant and useful, and one in four to call it style over substance and written for people like them — "
           "in nearly every kind of decision-maker; beyond sampling in all 319 for both pairs, and in 23 of 39 groups for the style-and-substance pair. The vendor reads 'relevant' as the "
           "verdict and 'useless' as someone else's; the same person says both — of different pieces, or of the same piece on different days. The vice presidents are "
           "the exception: so few find material written for them that the forced share nearly vanishes (PT03 robustness — 'at the same time' is now 'in the same person'; "
           "new candidate PT68).")
    return res, inf


def r02():
    s = S("L20261219-02")
    res = (f"All 319: {s['all_319'][0]}. Q7_4 referral: range {s['Q7_4_range'][0]} ({s['Q7_4_range'][1]}); clear pairs {s['Q7_4_clear_pairs'][0]} {s['Q7_4_clear_pairs'][1]}; "
           f"leaders {s['Q7_4_leaders'][0]}: {s['Q7_4_leaders'][1]}; level {s['Q7_4_level'][0]}. Q7_7 compelling caller: range {s['Q7_7_range'][0]} ({s['Q7_7_range'][1]}); "
           f"clear pairs {s['Q7_7_clear_pairs'][0]} {s['Q7_7_clear_pairs'][1]}; leaders {s['Q7_7_leaders'][0]}: {s['Q7_7_leaders'][1]}; level {s['Q7_7_level'][0]}.")
    inf = ("The two door-openers a vendor can produce are a minority reason in every kind of decision-maker: a trusted colleague's referral for between about one in five and "
           "two in five, a compelling caller for between one in ten and three in ten — against more than half for a business problem they already have. Where they do "
           "differ, the referral follows the business side and Europe (business decision-makers, Germany and the United Kingdom above France and the United States) and the "
           "compelling caller follows how often decision-makers meet salespeople at all. The few clear pairs are more than chance would give for the referral, about "
           "what chance would give for the caller. Q7 cannot say whether the colleague sits inside or outside the company, so PT64 is not tested here (new candidate PT69; "
           "PT05 robustness; PT07 support on Q7).")
    return res, inf


def r03():
    s = S("L20261219-03")
    res = (f"{s['cells'][0]} cells ({s['cells'][1]}); below 0.05: {s['below_05'][0]} ({s['below_05'][1]}). By group: {s['by_group'][0]}. Most divergent country by gate: "
           f"{s['most_divergent_country_by_gate'][0]}. Germany: {s['gate_Germany'][0]}. France: {s['gate_France'][0]}. United Kingdom: {s['gate_United_Kingdom'][0]}. "
           f"United States: {s['gate_United_States'][0]}. Cells surviving BH by gate: {s['bh_by_gate'][0]}. Lab patterns naming geography: {s['geo_patterns'][0]}.")
    inf = ("Geography is not one difference. Three of the four countries depart most at Access — how they are reached — and Access holds most of the departures "
           "that survive correction. Past Access each country departs at its own gate: Germany most at Agree, where five of the seven items on what salespeople arrive "
           "with are below 0.05 (one survives correction); France at Agree and Vision — how often meetings are valuable, and how often it chooses the vendor who turned "
           "a vision into a path, the most divergent cell of the run outside Access; the United States has the highest median ratio at Case. Germany's lean toward "
           "aligned goals on Q1 (L20261218-07) does not show on Baseline's one other question. A vendor that localises its outreach and keeps the rest of its motion "
           "global has localised the gate the countries share and missed the ones they do not (new candidate PT70; PT07 robustness; a limit to PT02's 'Agree to Case largely the same').")
    return res, inf


def r04():
    s = S("L20261219-04")
    res = (f"{s['answers_read'][0]} answers ({s['answers_read'][1]}). Self, plural: {s['self_plural'][1]}. Self, singular: {s['self_singular'][1]}. Vendor's word for them: "
           f"{s['vendor_word'][1]}. What they call theirs: {s['owned_top10'][0]} ({s['owned_words'][0]} different words). Answers naming themselves in their own words per "
           f"answer using a vendor's word for them: {s['ratio_self_to_vendor_word'][0]}.")
    inf = ("Decision-makers seldom write the vendor's names for them — customer, client, buyer, prospect, user — and when they do, 'customer' is mostly the vendor's "
           "customer service or a customer representative. They write about themselves in their own words six times as often, and what they call theirs is, first and "
           "by far, their business, then their needs, their company, their problems, their industry. The vendor's 'customer' is a role in its funnel; the decision-maker's "
           "'our business' is the thing they want the vendor to understand. Self-words are densest in what differentiates and in the best relationships, thinnest in the "
           "worst (new candidate PT71; PT66 mirror; PT14 robustness).")
    return res, inf


def r05():
    s = S("L20261219-05")
    res = (f"Q12_9 most information from other sources: all 319 {s['Q12_9_all_319'][0]} ({s['Q12_9_all_319'][1].split(': ')[1]}); groups {s['Q12_9_readings'][0]}; range "
           f"{s['Q12_9_range'][0]} ({s['Q12_9_range'][1]}); level {s['Q12_9_level'][0]}. Q12_8 scan, then throw it in the trash: all 319 {s['Q12_8_all_319'][0]} "
           f"({s['Q12_8_all_319'][1].split(': ')[1]}); groups {s['Q12_8_readings'][0]}; range {s['Q12_8_range'][0]} ({s['Q12_8_range'][1]}); level {s['Q12_8_level'][0]}.")
    inf = ("The material a vendor produces for a long sales cycle mostly does not inform the decision-maker. In all 319 a majority — beyond reasonable doubt — gets most "
           "of their information from analysts and the trade press, and a majority scans the material and throws it away. In no kind of decision-maker can a majority be "
           "ruled out on either statement; in the rest the question is how large the majority is. Vice presidents lean furthest on both (PT68 new candidate with "
           "L20261219-01; PT03 robustness; PT39 robustness, direction only).")
    return res, inf


def r06():
    s = S("L20261219-06")
    res = (f"All 319: {s['all_319'][0]}. Across {s['groups'][0]} groups: Q12_5 × Q19_6 {s['top2_Q12_5_vs_Q19_6'][1]}; Q12_5 × Q19_1 {s['top2_Q12_5_vs_Q19_1'][1]}; Q12_1 × Q19_6 "
           f"{s['top2_Q12_1_vs_Q19_6'][1]}; Q12_1 × Q19_1 {s['top2_Q12_1_vs_Q19_1'][1]}. BH < 0.05: {s['bh_below_05'][0]} of 4; p < 0.05 before correction: {s['p_below_05'][0]}. "
           f"Ranges: {s['ranges'][0]}.")
    inf = ("At Case the groups show no link either way: where more decision-makers find vendor material relevant, or useless, neither more nor fewer call a way to keep "
           "proving value or a conceptual model important for the plan. Yesterday's shape — what is scarce is valued — does not carry from the meeting to the material and "
           "the plan, at least on the measure the engine allows: almost everyone calls both kinds of help important, which leaves little to rank (a limit to PT35; "
           "the discriminating 'very important' measure is not in the engine, P20261219-02).")
    return res, inf


def r07():
    s = S("L20261219-07")
    res = (f"{s['groups'][0]} groups. Variation: {s['variance_axes'][0]}; subsample null for axis 1: median {s['null_axis1'][0]} ({s['null_axis1'][1]}). Axis 1, negative end: "
           f"{s['axis1_negative_end_items'][0]}; positive end: {s['axis1_positive_end_items'][0]}; class means {s['axis1_class_mean_loading'][0]}. Groups at the negative end: "
           f"{s['axis1_negative_groups'][0]}; positive end: {s['axis1_positive_groups'][0]}. Axis-1 spread by dimension: {s['axis1_spread_by_dimension'][0]}. Axis 2: {s['axis2_items'][0]}.")
    inf = ("Segments do differ on why they take a meeting, beyond what drawing groups from the same 319 gives — and the line is the decision-maker's own problem, not the "
           "vendor's door-openers. Axis 1 runs from 'an IT problem I currently have' (IT decision-makers, France, Europe, IT managers) to 'already looking', 'a business "
           "problem' and 'met this vendor before' (business decision-makers, the United States, North America). The referral and the compelling caller sit near the "
           "centre: they set no segment apart. Function separates most, then geography (PT32 robustness; PT69 robustness; a second limit to PT62, after Q1).")
    return res, inf


def r08():
    s = S("L20261219-08")
    res = (f"{s['groups'][0]} groups. Q12: best k {s['Q12_best_k'][0]} ({s['Q12_best_k'][1]}); null {s['Q12_null'][0]} ({s['Q12_null'][1]}); clusters {s['Q12_cluster_sizes'][0]}; "
           f"smallest: {s['Q12_smallest_cluster'][0]} — {s['Q12_smallest_cluster'][1]}. Q19: best k {s['Q19_best_k'][0]} ({s['Q19_best_k'][1]}); null {s['Q19_null'][0]} ({s['Q19_null'][1]}); "
           f"clusters {s['Q19_cluster_sizes'][0]}; smallest: {s['Q19_smallest_cluster'][0]} — {s['Q19_smallest_cluster'][1]}. Agreement of the two partitions: adjusted Rand "
           f"{s['ari_q12_q19'][0]} ({s['ari_q12_q19'][1]}).")
    inf = ("There are no types by vendor material or by the help that shapes the plan: on neither question does the best clustering beat groups drawn from the same 319. "
           "What does recur is who stands apart: the vice presidents form the smallest cluster on both — material less often what they were looking for or written for "
           "people like them, and most kinds of planning help less often important — direction only. A vendor that builds one content kit per persona is answering "
           "differences the decision-makers do not show, except at the vice-president level (PT62 robustness; PT39 and PT55 robustness).")
    return res, inf


def r09():
    s = S("L20261219-09")
    res = (f"{s['patterns'][0]} patterns ({s['patterns'][1]}). Modularity {s['modularity'][0]} ({s['modularity'][1]}). Families: {s['families'][1]}. Members: {s['family_members'][0]}. "
           f"Bridges: {s['bridges'][0]}. Heaviest couplings: {s['heaviest_couplings'][0]}. Tensions: {s['tensions'][0]} ({s['tensions'][1]}); most repeated: {s['tension_pairs_top'][0]}.")
    inf = ("The lab's 67 readings are not 67 observations: they form about seven families, more tightly than a random reshuffle of the same evidence. Read from above, "
           "the families are one account told from several sides — who can be reached and by what (family 1, geography and level), what happens in the room (family 3), "
           "the case and the stall, where segments stop predicting (family 5), the written best and worst (family 2), the vendor's vocabulary and the lab's own lens "
           "(family 4), and who holds authority (family 6). PT02 is the bridge between them, and the most repeated tension is PT07 against PT02: geography separates "
           "groups, yet the experience past Access is largely shared — today's country-by-gate run (L20261219-03) is the first to name where that tension sits "
           "(new candidate PT72; PT41 robustness).")
    return res, inf


def r10():
    s = S("L20261219-10")
    res = (f"{s['patterns'][0]} patterns: {s['emerging'][0]} emerging ({s['emerging'][1]}), {s['candidate'][0]} candidate, {s['withdrawn'][0]} withdrawn. Status changes: "
           f"{s['status_changes'][1]}. Emerging on direction only: {s['emerging_direction_only'][1]}. Cells today: {s['cells_today'][0]} ({s['cells_today'][1]}); total "
           f"{s['cells_total'][0]} across {s['outputs'][0]} outputs. Contrasts today: {s['contrasts_today'][1]}.")
    inf = ("No pattern changes status today; five new candidates. Two emerging readings meet limits: PT35 (what is common stops setting a vendor apart) finds no "
           "scarce-is-valued shape at Case, and PT62 (the segment barely predicts the answer) meets its second map with structure — segments differ on why they take a "
           "meeting, as on what makes a vendor strategic — while the Q12 and Q19 clusterings agree with it (robustness under the strict rule). PT02 is limited past "
           "Access by country-specific gates. New: material bypassed more than rejected, and judged both ways by the same people (PT68); the vendor's door-openers a "
           "minority reason everywhere (PT69); each country departs at its own gate (PT70); decision-makers' own words for themselves (PT71); and the lab's readings as "
           "families (PT72).")
    return res, inf


RESULTS = {f"L20261219-{i:02d}": f for i, f in enumerate([r01, r02, r03, r04, r05, r06, r07, r08, r09, r10], start=1)}


def svgs(row):
    return [p.strip() for p in row.outputs.split(";") if p.strip().endswith(".svg")]


READING = [
    "- **Authority.** Scott's order of 2026-12-03 (stored lab prompt). `GOVERNANCE.md` on `main` is 1.3.0; the lane rules proposed in PR #62 and PR #66 are followed where they apply: validity engine, content as data, verdicts only from @Hokies92, nothing made canon. The lab's shape (10 analyses, `exploration/lab/`, branch `explore/lab-<date>`) follows Scott's order.",
    "- **Base.** Cut from `main` (`184f203`). The 2026-12-03 to -18 runs (PR #67–#82) are not merged, so the shared files are carried forward from the 2026-12-18 branch (`c34fc19`): `exploration/lab/patterns.csv`, `method_candidates.csv`, `verdicts.csv` and `accepted/index.csv` on this branch contain everything from the earlier runs, updated. If the PRs are merged in order, this branch's versions supersede the earlier ones. Files read from earlier branches are snapshotted unchanged in `inputs/` with their source commit and SHA-256 (`inputs/inputs_manifest.csv`).",
    "- **Verdicts.** PR #67–#82 have no comments, reviews or review comments from @Hokies92 (GitHub REST, checked this run). `verdicts.csv` and `accepted/index.csv` stay empty; no output is accepted yet, so no accepted output is an input today. Sixteen runs (160 analyses) now wait for a verdict.",
    "- **Where to look (chosen today).** Leads named on 2026-12-18: PT66 mirrored — the decision-maker's own words for themselves (L20261219-04); PT64 rotated to Q7 (L20261219-02) — the cross-group version with Q4 is not expressible (P20261219-04); PT65 beside PT07 — every country along the gates (L20261219-03); PT35 mirrored at Case — Q12 × Q19 across groups (L20261219-06). Vendor material (Q12, Vision) read from three new vantages: both opposite verdicts at once (new method candidate LM24, L20261219-01), whether it reaches the decision-maker at all (L20261219-05), and types with the plan help of Q19 (L20261219-08). Why meetings happen mapped across all groups (L20261219-07). The lab's own readings read as one network (new method candidate LM25, L20261219-09).",
    "- **Changes made after seeing results (stated, exploratory).** L20261219-06: a first draft also correlated Q12 with 'very important' alone on Q19; the engine has no Q19 top-box field, so those four correlations were withdrawn before publication and are not reported (proposal P20261219-02). L20261219-02: the chance expectation of 'clear' pairs (5% of 57) was added to the summary after the first run. L20261219-03: the count of BH cells by gate was added to the summary after the first run. L20261219-09: the network drawing was changed from a force layout to one circle per family after the first render (illegible); no number changed. L20261219-10: one cell (PT62 from L20261219-08) was entered as support in the first pass and changed to robustness under the strict same-answers rule (L20261217-05 had already read Q12 and Q19); evidence texts were corrected where a summary note had been split at the wrong place (PT07, PT66). No threshold, item set, group set, class, null or pattern rule was changed after results.",
    "- **Standards carried from Scott's review of 2026-12-03:** differences between two items of one question count only beyond the worst-case standard error; no comparison of valued with received across different questions except as ranks across groups (CM04, ecological); written answers beside structured ones are colour; pattern status by the rule fixed in advance, unchanged.",
    "- **Data.** Group-level shares from `04_analytics_library/outputs/T01/gate_profile.csv`; groups from `01_instrument_reconstruction/cohorts.csv` and `cohort_dimensions.csv`; wording from `question_map.csv`; written answers from `05_open_ended/corpus.csv`; registers and the engine's lists from `06_visualization/inventory/`; earlier lab outputs from `inputs/`. Counts are reconstructed as round(share × base). No respondent is given a role level or stakeholder type. The study date is not used.",
    "- **Integrity.** `sha256sum -c 00_source/MANIFEST.sha256` passes; every script re-runs byte-identical (`scripts/run_all.py`); the diff touches only `exploration/lab/`.",
]

NEXT = [
    "PT68 (material judged both ways by the same people): the same bound on Q8 or Q13 pairs that read as opposites (what salespeople arrive with; what sets a meeting apart) would show whether holding both verdicts is particular to material.",
    "PT70 (each country departs at its own gate): Germany at Agree rests on Q8 — what salespeople arrive with — so DS07 inside Germany on Q8 items would say which arrival sets Germany apart.",
    "PT69 (door-openers a minority reason): Q7_4 says 'trusted colleague' without saying where the colleague sits; the written 'please specify' answers to Q7 (Q7_Other) could be read with LM23 for referral words.",
    "PT72 (families): the most repeated tension is PT07 against PT02 — a joint reading of family 1 with today's country-by-gate cells could split PT02 into 'shared past Access' and the named country exceptions.",
    "Engine gaps carried: Q19 top-box field (P20261219-02); CM04 with any Q7 item (P20261219-04); CM04 Q8 × Q14 (P20261219-05); QL04 with Q15.",
    "PT02, PT15, PT23, PT42, PT43, PT48, PT54, PT57 and PT62 (carried): awaiting `accept` or `reject — <reason>`.",
]

RULE_PROPOSALS = [
    "**Same answers inside one broad cell (for Scott).** L20261217-05 supports PT62 with entropy on 16 questions at once; under the strict same-answers rule any later cell on one of those questions is robustness. Today's Q12/Q19 clustering was entered as robustness; yesterday's Q17/Q18 clustering (L20261218-09) was entered as support under the same circumstances. PT62's status does not depend on it (it rests on L20261217-05 and L20261217-09 as well). Proposal: say whether a broad cell over many questions blocks later support on each of them, and correct L20261218-09's role if so.",
    "**Fréchet bounds as a standard reading of opposite items (for Scott).** LM24 needs nothing the engine lacks: every DS07 pair inside one question can carry a forced joint share. Proposal: add 'forced joint share' as an output of DS07 in the method register, so opposite statements are read as one person's two verdicts before they are read as two camps.",
    "**Measures the engine does not cut (for Scott).** The Q19 importance items have a top-two field only, which sits near its ceiling in most groups (0.74–1.00). Proposal: add a top-box field for importance scales to the data register so ranks across groups carry information.",
    "**Carried from earlier runs.** A cell's role when a new question shows the same principle; one-sided nulls on networks; written threads named by item in networks; silent rows in joint displays; counts of cells as descriptive; exact nulls with few groups; subsample null as the default (used again today in L07, L08); engine gaps (CM04 with Q5; CM04 Q8 × Q14; QL04 with Q15 and Q14; IS05 and CM01 on written codes; IS03 on Q20); an emerging pattern needing at least one tested cell (still only PT15 is emerging on direction alone).",
    "**Two new method candidates today.** LM24 Fréchet–Hoeffding bounds (Fréchet 1951; Hoeffding 1940; Manski 2003) and LM25 bibliographic coupling with modularity communities against a curveball null (Kessler 1963; Clauset, Newman & Moore 2004; Strona et al. 2014), appended to `exploration/lab/method_candidates.csv` with testable prerequisites; LM23 and LM04 used again unchanged; the other six analyses use register methods (BY02, IN02, BY01, CM04, CM03, CM02).",
]

# ---------------------------------------------------------------- report.md
def report():
    runs = A[A.status == "run"]
    L = [f"# Analysis lab — {DATE}", "",
         "Daily analysis lab, seventeenth run. Exploration only: nothing here is canon, and nothing here is a finding until Scott accepts it.", ""]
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
    L += ["## Patterns", "", "Method LM04 (meta-matrix; `outputs/L20261219-10_meta_matrix.csv` holds every evidence cell, earlier and new). A pattern is EMERGING "
          "only when supporting outputs come from at least two vantage points or lines of demarcation and rest on at least two different source questions; a "
          "cell that reads answers already behind the pattern is robustness and does not count; written answers beside structured ones are colour and never "
          "count. 'Tested' (reported, not used for status): whether any supporting or robustness cell rests on a corrected test or a worst-case bound. "
          "Statements are INFERRED.", "",
          "| Pattern | Status (previous) | Tested | Statement (INFERRED) | Supporting | Robustness today | Contrasts / limits | Why this status |", "|---|---|---|---|---|---|---|---|"]
    M = pd.read_csv(lc.OUT / "L20261219-10_meta_matrix.csv", keep_default_na=False)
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
    s9 = S("L20261219-10")
    H = [f"<title>Decision Maker Study lab — {DATE}</title>",
         '<meta name="claude:search" content="A daily research notebook page for a survey of 319 business decision-makers about their experience with vendors and salespeople. '
         'Each section shows one analysis: a question, a chart, the result, a labelled interpretation and its limits, followed by a tally of patterns that recur across runs. '
         'Reads like a lab report or a set of research plates.">',
         '<meta name="claude:viewport-fit-sides" content="cover">',
         '<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600&family=Space+Grotesk:wght@700&display=swap" rel="stylesheet">',
         f"<style>{CSS}</style>"]
    H += ['<header class="band head"><div class="wrap">', f"<h1>Analysis lab — <span style=\"white-space:nowrap\">{DATE}</span></h1>",
          "<p>Ten analyses of what 319 decision-makers report, each from a different vantage point. Today the lab reads vendor material from three sides — "
          "how many decision-makers must hold opposite verdicts on it at once, whether it reaches them at all, and whether segments form types by it — "
          "rotates the referral to the reasons for taking a meeting, walks each headquarters country along the gates, and mirrors the vendor's word "
          "'customer' with the decision-maker's own words for themselves. Holistic views: material beside the help that shapes the plan across groups, "
          "the map of why meetings happen, types from Vision to Case, the lab's readings as families, and the pattern matrix. "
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
