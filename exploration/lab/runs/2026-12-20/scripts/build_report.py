#!/usr/bin/env python3
"""build_report.py — writes exploration/lab/runs/2026-12-20/report.md and index.html from committed files only: the catalogue
(analyses.csv), each output's summary and data files, exploration/lab/patterns.csv and method_candidates.csv. Every number in
the report and on the page is read from those files; readings are authored and tagged INFERRED. Structure carried from the
2026-12-18 run (commit c34fc19).
Usage: python3 -I exploration/lab/runs/2026-12-20/scripts/build_report.py  (after write_analyses.py and L01–L10)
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
    s = S("L20261220-01")
    res = (f"All 319 — P1 {s['P1_all_319'][0]} ({s['P1_all_319'][1]}); P2 {s['P2_all_319'][0]}; P3 (control) {s['P3_all_319'][0]}. Groups where the margins force the vendor's side "
           f"without the decision-maker's: P1 {s['P1_groups_forced'][0]} of {s['groups'][0]} ({s['P1_groups_forced'][1].split('; ')[1]}); P2 {s['P2_groups_forced'][0]} "
           f"({s['P2_groups_forced'][1].split('; ')[1]}); P3 {s['P3_groups_forced'][0]} ({s['P3_groups_forced'][1].split('; ')[1]}). Forced share across groups: P1 {s['P1_lower_range'][0]}; "
           f"P2 {s['P2_lower_range'][0]}; P3 {s['P3_lower_range'][0]}. Highest: P1 {s['P1_highest'][0]}; P2 {s['P2_highest'][0]}. Level (forced share, vendor side / customer side): "
           f"P1 {s['P1_level'][0]}; P2 {s['P2_level'][0]}. Country: P1 {s['P1_country'][0]}.")
    inf = ("The salesperson who arrives 'prepared' is prepared on the vendor's side. From the margins alone, at least about four in ten of all 319 meet salespeople who frequently "
           "know their own company and products but not frequently the decision-maker's specific business or issues — in every one of the 39 groups, and beyond sampling in most of "
           "them. The control pair (case studies against the decision-maker's role) forces almost nothing, so the bound is not an artefact of the scale. Directors and vice "
           "presidents carry the largest forced shares, C-level the smallest. Germany is the exception: there products are less often frequent and the decision-maker's business "
           "more often, and the forced share nearly vanishes (new candidate PT73; PT29 robustness; PT70 robustness).")
    return res, inf


def r02():
    s = S("L20261220-02")
    res = (f"All 319: {s['order_all_319'][0]}; robust pairs {s['robust_all_319'][0]} of 21. France: {s['order_France'][0]} ({s['order_France'][1]}); robust {s['robust_France'][0]}. "
           f"Germany: {s['order_Germany'][0]} ({s['order_Germany'][1]}); robust {s['robust_Germany'][0]} — {s['robust_Germany'][1].split(': ', 1)[1]}. United Kingdom: "
           f"{s['order_United_Kingdom'][0]} ({s['order_United_Kingdom'][1]}); robust {s['robust_United_Kingdom'][0]}. United States: {s['order_United_States'][0]} "
           f"({s['order_United_States'][1]}); robust {s['robust_United_States'][0]}. Products minus specific business: France {s['products_vs_business_France'][0]}; Germany "
           f"{s['products_vs_business_Germany'][0]} ({s['products_vs_business_Germany'][1]}); United Kingdom {s['products_vs_business_United_Kingdom'][0]}; United States "
           f"{s['products_vs_business_United_States'][0]}. Products first: {s['products_first'][0]}.")
    inf = ("Inside France, the United Kingdom and the United States the products-first habit holds: knowledge of the vendor's own company and products leads the decision-maker's "
           "specific business by a third to a half of the group, beyond the worst-case bound. Inside Germany it does not: industry knowledge leads, products come second and the "
           "decision-maker's role third, and no gap clears the bound except industry over case studies. Germany's departure at Agree is a different order of preparation, not "
           "more or less of it (PT70 and PT73 robustness).")
    return res, inf


def r03():
    s = S("L20261220-03")
    res = (f"{s['answers_read'][0]} answers ({s['answers_read'][1]}). Referral words: {s['referral'][1]}. Peers and references: {s['peers_references'][1]}. Reputation: "
           f"{s['reputation'][1]}. Trust: {s['trust'][1]}. Someone else vouches (by term): {s['someone_else_vouches'][0]} answers ({s['someone_else_vouches'][1]}). Read in context: "
           f"{s['third_party_vouches_INFERRED'][0]} — {s['third_party_vouches_INFERRED'][1].split(': ', 1)[1]}. Referral and introduction words present: {s['door_opener_words'][0]} of 6. "
           f"Q7 'please specify': {s['q7_other'][1]}.")
    inf = ("In 1,403 answers in their own words, decision-makers never write referral, referred or introduction. Someone else vouching for a vendor appears in five answers, "
           "all when they say in the abstract what sets a vendor apart — customer references, a peer group, competitors and peers using the product — and never in a remembered "
           "best or worst relationship; the four 'please specify' reasons for taking an appointment name none. Trust words appear in as many answers as all the door-opener words together and in twice as many as the answers in which "
           "a third party actually vouches — mostly as what sets a vendor apart and, among the worst, as its breach. The vendor's door-opener is not part of how decision-makers describe vendors (new candidate PT75; PT09 robustness; colour "
           "beside PT69).")
    return res, inf


def r04():
    s = S("L20261220-04")
    res = (f"Groups: {s['groups'][0]}. {s['measures'][0]} measures ({s['measures'][1]}). Trend p < 0.05 before correction: {s['p_below_05'][0]} ({s['p_below_05'][1]}). After BH: "
           f"{s['bh_below_05'][0]}. Direction only: {s['direction_only'][1]}. By gate: {s['by_gate'][0]}. Read as experience (INFERRED): after BH {s['experience_after_bh_INFERRED'][0]}; "
           f"before correction only {s['experience_direction_only_INFERRED'][0]}. Departures from a straight line: {s['departures'][0]}.")
    inf = ("Meeting salespeople more often does not change what decision-makers report. Of the measures tested from Baseline to Case, none trends beyond correction; the handful "
           "below 0.05 before correction are between two and three times what chance gives and point both ways — an IT problem and a compelling caller as reasons for a meeting, and salespeople "
           "with case studies, rise with contact; so does building the case alone, while too much material to sort through falls. The vendor's 'more touches' predicts no better "
           "experience at any gate (new candidate PT76; PT62 robustness; PT69 robustness, direction only).")
    return res, inf


def r05():
    s = S("L20261220-05")
    res = (f"All 319: {s['all_319'][0]}. By item (majority / open / minority of {s['groups'][0]} groups): " + "; ".join(f"Q13_{k} {s[f'Q13_{k}_groups'][0]} ({s[f'Q13_{k}_groups'][1]})" for k in range(1, 10))
           + f". By class: {s['by_class'][0]}. Teaching a majority differentiator: {s['teaching_majority_groups'][0]} groups. Substance not a majority: {s['substance_not_majority'][0]} cells "
           f"({s['substance_not_majority'][1].split(': ', 1)[1]}). Level: {s['level_majorities'][0]}.")
    inf = ("Teaching is a majority differentiator in no kind of decision-maker: in none of the 39 groups does any of the five teaching items reach a majority beyond doubt, and "
           "'changes my mind or teaches me' is ruled out as a majority in most of them. 'Well structured and to the point' is a majority differentiator almost everywhere and 'my "
           "business problems, not only their product' in most groups; 'a conversation, not a PowerPoint' is ruled out nearly everywhere. The exceptions to substance sit at the "
           "top: among IT C-level decision-makers a meeting about their business problems is ruled out as a majority differentiator (PT11, PT26 and PT31 robustness).")
    return res, inf


def r06():
    s = S("L20261220-06")
    res = (f"Total inertia {s['total_inertia'][0]} ({s['total_inertia'][1]}). Axes: {s['axis_shares'][0]}. Axis 1 answers: {s['axis1_answers'][0]}. Axis 1 groups: {s['axis1_groups'][0]}. "
           f"Axis 1 by dimension: {s['axis1_by_dimension'][0]}. 'Frequently' end: {s['frequently_side'][0]}; other end: {s['seldom_side'][0]}. Axis 2 answers: {s['axis2_answers'][0]}; "
           f"groups: {s['axis2_groups'][0]}; by dimension: {s['axis2_by_dimension'][0]}. Germany: {s['germany'][0]} ({s['germany'][1]}).")
    inf = ("The groups separate on what salespeople arrive with beyond what drawing from the same 319 gives, and the main axis is not more against less preparation: it runs "
           "from 'frequently knows their own company and products' (with case studies and the decision-maker's issues rarely) to 'frequently knows my specific business' and "
           "'prepared for my questions'. Geography carries it — country and region together give the largest share of the axis, Germany alone the most of any group — with "
           "North America and the United States at the product end and Germany, Europe and C-level at the decision-maker's end. The second axis rests on 'never prepared' answers "
           "in one industry group (PT73, PT70 and PT07 robustness; a third map that limits PT62).")
    return res, inf


def r07():
    s = S("L20261220-07")
    res = (f"All 319: {s['all_319'][0]}. Across {s['groups'][0]} groups: Q8_3 × Q12_5 {s['Q8_3_vs_Q12_5'][1]}; Q8_3 × Q12_6 {s['Q8_3_vs_Q12_6'][1]}; Q8_1 × Q12_4 {s['Q8_1_vs_Q12_4'][1]}; "
           f"Q8_1 × Q12_1 {s['Q8_1_vs_Q12_1'][1]}. BH < 0.05: {s['bh_below_05'][0]} of 4. Ranges: {s['ranges'][0]}.")
    inf = ("The person and the paper speak with one voice across groups: where salespeople more often arrive knowing the decision-maker's business, more decision-makers find "
           "the vendor's material relevant and written for people like them; where salespeople more often arrive knowing their own products, more find the material style over "
           "substance — three of four links beyond correction, the fourth (useless) the same way. The vendor runs sales and content as two functions; decision-makers meet one "
           "orientation in both. Groups, not people: this does not say the same decision-maker meets both (new candidate PT74).")
    return res, inf


def r08():
    s = S("L20261220-08")
    res = (f"Stability: adjusted Rand {s['stability_ari'][0]} ({s['stability_ari'][1]}). {s['patterns'][0]} patterns ({s['patterns'][1]}). Modularity {s['modularity'][0]} ({s['modularity'][1]}). "
           f"Families: {s['families'][1]}. Moved: {s['moved'][0]} ({s['moved'][1]}). New readings placed: {s['new_patterns_placed'][1]}. Bridges: {s['bridges'][0]}. Heaviest couplings: "
           f"{s['heaviest_couplings'][0]}. Tensions: {s['tensions'][0]} ({s['tensions'][1]}); most repeated: {s['tension_pairs_top'][0]}.")
    inf = ("The families hold one day on: the partition agrees closely with yesterday's and stays well beyond the fixed-margins null. One movement: the readings about what "
           "happens in the room and what salespeople arrive with (PT01, PT12, PT21, PT29, PT65) now sit in one family with the written best-and-worst readings, coupled through "
           "outputs that read both — the first sign in the network that the lab's structured and written evidence meet (a limit to PT41). The new readings join the families one "
           "would expect, and PT07 against PT02 is now the tension in four outputs (PT72 robustness).")
    return res, inf


def r09():
    s = S("L20261220-09")
    res = (f"{s['matrix'][0]} ({s['matrix'][1]}). NODF {s['nodf'][0]} ({s['nodf'][1]}); nested beyond the null: {s['nested_beyond_null'][0]}. BH cells only: NODF {s['nodf_bh'][0]} "
           f"({s['nodf_bh'][1]}). Containment in Access: {s['containment'][0]}; BH cells: {s['containment_bh'][0]}. Groups departing at Access: {s['access_groups'][0]}. Later without "
           f"Access: {s['later_without_access'][0]} ({s['later_without_access'][1].split(': ', 1)[1]}). Access only: {s['access_only'][0]}. Most departing: {s['most_departing'][0]}.")
    inf = ("Departures are not nested along the gates. The groups that depart from all 319 past Access are less often Access departers than a fixed-margins null gives — at "
           "Agree, Vision and Case alike — and eight groups depart past Access but nowhere at Access, vice presidents and managers among them. Who differs at the door (chiefly "
           "geography) is not who differs later (more often level). Read with the corrected cells only, the few later departures do sit in Access departers, so the claim rests on "
           "the uncorrected matrix (new candidate PT77; a limit to PT02; PT07 and PT39 robustness).")
    return res, inf


def r10():
    s = S("L20261220-10")
    res = (f"{s['patterns'][0]} patterns: {s['emerging'][0]} emerging ({s['emerging'][1]}), {s['candidate'][0]} candidate, {s['withdrawn'][0]} withdrawn. Status changes: "
           f"{s['status_changes'][1]}. Emerging on direction only: {s['emerging_direction_only'][1]}. Cells today: {s['cells_today'][0]} ({s['cells_today'][1]}); total "
           f"{s['cells_total'][0]} across {s['outputs'][0]} outputs. Contrasts today: {s['contrasts_today'][1]}.")
    inf = ("No pattern changes status today; five new candidates. Three readings meet limits: PT62 (the segment barely predicts the answer) meets its third map with "
           "structure — segments do differ on what salespeople arrive with, along geography — though contact frequency predicts nothing; PT41 (two separate worlds of evidence) "
           "meets a family that mixes structured and written readings; PT02 meets departures past Access that belong to other groups. New: the salesperson prepared on the "
           "vendor's side (PT73); person and paper in one voice (PT74); no one vouches in their own words (PT75); more contact, no better experience (PT76); who differs at the "
           "door is not who differs later (PT77). PT73 sits on one question (Q8) seen three ways, so it stays a candidate under the strict rule.")
    return res, inf


RESULTS = {f"L20261220-{i:02d}": f for i, f in enumerate([r01, r02, r03, r04, r05, r06, r07, r08, r09, r10], start=1)}


def svgs(row):
    return [p.strip() for p in row.outputs.split(";") if p.strip().endswith(".svg")]


READING = [
    "- **Authority.** Scott's order of 2026-12-03 (stored lab prompt). `GOVERNANCE.md` on `main` is 1.3.0; the lane rules proposed in PR #62 and PR #66 are followed where they apply: validity engine, content as data, verdicts only from @Hokies92, nothing made canon. The lab's shape (10 analyses, `exploration/lab/`, branch `explore/lab-<date>`) follows Scott's order.",
    "- **Base.** Cut from `main` (`184f203`). The 2026-12-03 to -19 runs (PR #67–#83) are not merged, so the shared files are carried forward from the 2026-12-19 branch (`25d7b68`): `exploration/lab/patterns.csv`, `method_candidates.csv`, `verdicts.csv` and `accepted/index.csv` on this branch contain everything from the earlier runs, updated. If the PRs are merged in order, this branch's versions supersede the earlier ones. Files read from earlier branches (2026-12-19 and, for L20261220-09, the IN02 cells of 2026-12-13, `d3171f1`) are snapshotted unchanged in `inputs/` with their source commit and SHA-256 (`inputs/inputs_manifest.csv`).",
    "- **Verdicts.** PR #67–#83 have no comments, reviews or review comments from @Hokies92 (GitHub REST, checked this run). `verdicts.csv` and `accepted/index.csv` stay empty; no output is accepted yet, so no accepted output is an input today. Seventeen runs (170 analyses) now wait for a verdict.",
    "- **Where to look (chosen today).** Leads named on 2026-12-19: PT68 rotated to Agree — Fréchet bounds on what salespeople arrive with (L20261220-01); PT70 — Q8 inside each country (L20261220-02) and Q8 as one map (L20261220-06); PT69 inverted — who vouches for a vendor in decision-makers' own words (L20261220-03; Q7 'please specify' holds four answers, so the reading moved to Q21–Q25); PT72 — the families re-read one day on (L20261220-08) and the PT07–PT02 tension read as a nestedness matrix (new method candidate LM26, L20261220-09). New lines: how often decision-makers meet salespeople, along every gate (L20261220-04); the teaching claim against the half line in every group (L20261220-05); the person and the paper across groups (L20261220-07).",
    "- **Changes made after seeing results (stated, exploratory).** L20261220-03: after reading the concordance, every door-opener hit was given an authored reading of whether a third party vouches for the vendor (`_hits.csv`, INFERRED); company names ('Network Systems') and the vendor's own 'recommendation' are read as no; the term classes and counts were not changed. L20261220-04: a first run cut the Q19 importance items at options 3–4 (the agreement cut); Q19's engine top two is options 1–2 (very or somewhat important), corrected before publication; and the engine's Q18 self-built measure (options 4–5), skipped in the first draft, was added. No threshold, item set, group set, class, null or pattern rule was changed after results.",
    "- **Standards carried from Scott's review of 2026-12-03:** differences between two items of one question count only beyond the worst-case standard error; no comparison of valued with received across different questions except as ranks across groups (CM04, ecological); written answers beside structured ones are colour; pattern status by the rule fixed in advance, unchanged.",
    "- **Data.** Group-level shares from `04_analytics_library/outputs/T01/gate_profile.csv`; groups from `01_instrument_reconstruction/cohorts.csv` and `cohort_dimensions.csv`; wording from `question_map.csv`; written answers from `05_open_ended/corpus.csv`; registers and the engine's lists from `06_visualization/inventory/`; earlier lab outputs from `inputs/`. Counts are reconstructed as round(share × base). No respondent is given a role level or stakeholder type. The study date is not used.",
    "- **Integrity.** `sha256sum -c 00_source/MANIFEST.sha256` passes; every script re-runs byte-identical (`scripts/run_all.py`); the diff touches only `exploration/lab/`.",
]

NEXT = [
    "PT73 (prepared on the vendor's side) rests on Q8 alone: the same bound inside Q13 — 'addresses not only their product, but my business problems' against the other qualities — or Q11 would give it a second question.",
    "PT74 (person and paper in one voice) is across groups only: read along an ordered line (level, company size) with LM06 on both Q8_3 and Q12_5 to see whether they move together inside one dimension.",
    "PT77 (who differs at the door is not who differs later): the same matrix with level and function groups only would say whether the later departures are a level story; with countries only, whether geography stops at Access.",
    "PT75 (no one vouches): Q4 asks how often a referral moves decision-makers to initiate a meeting; QL04 with Q4 beside the written trust and reference words would set the asked and the volunteered side by side (colour, by rule).",
    "Engine gaps carried: Q9, Q10, Q16 top-box fields (P20261220-02); CM04 with Q7; CM04 Q8 × Q14; Q19 top box (P20261220-03).",
    "PT02, PT15, PT23, PT42, PT43, PT48, PT54, PT57 and PT62 (carried): awaiting `accept` or `reject — <reason>`.",
]

RULE_PROPOSALS = [
    "**Same-day robustness (for Scott).** Today three outputs read Q8 (Fréchet bounds, the order inside each country, the CM01 map); the first was entered as support for PT73 and the other two as robustness, applying the strict same-answers rule within a run as well as across runs. Proposal: confirm that the rule applies within a day.",
    "**Frequency items without a yes/no measure (for Scott).** Q9, Q10 and Q16 (how often meetings are valuable, followed up, and won by the vendor who turned a vision into a path) have no top-box field, so trend and posterior methods cannot read them. Proposal: add __topbox for the SC-FREQ4 one-answer items to the data register.",
    "**Nestedness as a reading of departures (for Scott).** LM26 reads the IN02 departure matrix as a topology; it needs nothing the engine lacks. Proposal: add NODF with a fixed-margins null to the method register as a cross-question reading of IN02 outputs.",
    "**Carried from earlier runs.** Whether a broad cell over many questions blocks later support on each of them (PT62); Fréchet bounds as a standard DS07 output; Q19 top-box field; a cell's role when a new question shows the same principle; one-sided nulls on networks; counts of cells as descriptive; subsample null as the default (used again today in L06); engine gaps (CM04 with Q5, Q7; CM04 Q8 × Q14; QL04 with Q15 and Q14; IS05 and CM01 on written codes; IS03 on Q20); an emerging pattern needing at least one tested cell (still only PT15 is emerging on direction alone).",
    "**One new method candidate today.** LM26 NODF nestedness against a curveball null with gate containment (Almeida-Neto et al. 2008; Strona et al. 2014; Ulrich & Gotelli 2007), appended to `exploration/lab/method_candidates.csv` with testable prerequisites; LM04, LM06, LM23, LM24 and LM25 used again unchanged; the other four analyses use register methods (DS07, BY01, CM01, CM04).",
]

# ---------------------------------------------------------------- report.md
def report():
    runs = A[A.status == "run"]
    L = [f"# Analysis lab — {DATE}", "",
         "Daily analysis lab, eighteenth run. Exploration only: nothing here is canon, and nothing here is a finding until Scott accepts it.", ""]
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
    L += ["## Patterns", "", "Method LM04 (meta-matrix; `outputs/L20261220-10_meta_matrix.csv` holds every evidence cell, earlier and new). A pattern is EMERGING "
          "only when supporting outputs come from at least two vantage points or lines of demarcation and rest on at least two different source questions; a "
          "cell that reads answers already behind the pattern is robustness and does not count; written answers beside structured ones are colour and never "
          "count. 'Tested' (reported, not used for status): whether any supporting or robustness cell rests on a corrected test or a worst-case bound. "
          "Statements are INFERRED.", "",
          "| Pattern | Status (previous) | Tested | Statement (INFERRED) | Supporting | Robustness today | Contrasts / limits | Why this status |", "|---|---|---|---|---|---|---|---|"]
    M = pd.read_csv(lc.OUT / "L20261220-10_meta_matrix.csv", keep_default_na=False)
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
    s9 = S("L20261220-10")
    H = [f"<title>Decision Maker Study lab — {DATE}</title>",
         '<meta name="claude:search" content="A daily research notebook page for a survey of 319 business decision-makers about their experience with vendors and salespeople. '
         'Each section shows one analysis: a question, a chart, the result, a labelled interpretation and its limits, followed by a tally of patterns that recur across runs. '
         'Reads like a lab report or a set of research plates.">',
         '<meta name="claude:viewport-fit-sides" content="cover">',
         '<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600&family=Space+Grotesk:wght@700&display=swap" rel="stylesheet">',
         f"<style>{CSS}</style>"]
    H += ['<header class="band head"><div class="wrap">', f"<h1>Analysis lab — <span style=\"white-space:nowrap\">{DATE}</span></h1>",
          "<p>Ten analyses of what 319 decision-makers report, each from a different vantage point. Today the lab reads what salespeople arrive with "
          "from three sides — how many decision-makers must meet a salesperson prepared on the vendor's side and not theirs, the order of preparation inside each "
          "country, and one map of all segments — asks who vouches for a vendor in decision-makers' own words, walks contact frequency along every gate, and reads "
          "the teaching claim against the half line in every group. Holistic views: the salesperson beside the material across groups, the lab's families re-read "
          "one day on, whether departures from the whole are nested along the gates, and the pattern matrix. "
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
