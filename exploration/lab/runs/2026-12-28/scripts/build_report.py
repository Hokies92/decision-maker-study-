#!/usr/bin/env python3
"""build_report.py — writes exploration/lab/runs/2026-12-28/report.md and index.html from committed files only: the catalogue
(analyses.csv), each output's summary and data files, exploration/lab/patterns.csv and method_candidates.csv. Every number in
the report and on the page is read from those files; readings are authored and tagged INFERRED. Structure carried from the
2026-12-27 run (commit 16eae0d).
Usage: python3 -I exploration/lab/runs/2026-12-28/scripts/build_report.py  (after write_analyses.py and L01–L10)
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
    s = S("L20261228-01")
    res = (f"Readings: {s['readings'][0]} ({s['readings'][1]}). S5: {s['s5_profiles'][0]}. S6: {s['s6_profiles'][0]}. Authorizers: {s['authorizers'][0]} ({s['authorizers'][1]}). "
           f"Choosers: {s['choosers'][0]} ({s['choosers'][1]}). Intervals apart: {s['separated_total'][0]} ({s['separated_total'][1]}). Largest departures: {s['largest_abs'][0]}. "
           f"By gate (S5, median absolute difference): {s['by_gate_s5'][0]}.")
    inf = ("Mirrored to the valued side, the buying committee wants the same things. No decision stage's valued profile departs far from the decision-makers outside it "
           "(medians three to six points over 37 items; 3 of 370 readings with intervals apart, two of them in one small S6 group). The signer — the stage PT103 found better "
           "served — departs least of all: those who authorize purchases value what everyone values. The vendor's map gives each role its own case; on what they value the "
           "roles are one audience, and what differs between them is what they receive (PT103 mirror; PT62 robustness).")
    return res, inf


def r02():
    s = S("L20261228-02")
    res = (f"Models: {s['models'][0]} ({s['models'][1]}). Beyond BH: {s['beyond_bh'][0]} ({s['beyond_bh'][1]}); p < 0.05: {s['p_below_05'][0]}. Predictions: {s['predictions'][0]}. "
           f"Odds ratio per step: {s['by_item'][0]}. Fit rejected: {s['fit_rejected'][0]} ({s['fit_rejected'][1]}). All 319 (low → high): {s['all_319'][0]}. Directions: {s['directions'][0]}.")
    inf = ("Two of the three predictions fixed in advance hold on the whole scale, beyond correction. Firms of decision-makers who meet salespeople more often concentrate "
           "more spending with strategic providers (about 1.8 times the odds per step of contact) — PT18, read once on 2026-12-06, now with a corrected test; and the higher "
           "the level, the more of the decision-maker's meeting requests staff screen out (about 1.4 per step; the linear form is rejected — the shift is not even along the "
           "line). The third holds in direction only: the business case is easier toward C-level (0.78 per step, BH 0.10). Size, revenue and what the company sells to move "
           "none of the three. The vendor's tiering does not sort these answers; contact and seniority do, one each (PT18, PT10, PT13 robustness; PT43 robustness, direction "
           "only; a limit on PT62).")
    return res, inf


def r03():
    s = S("L20261228-03")
    res = (f"Primary (named in advance): {s['primary'][0]} ({s['primary'][1]}). Referrals: {s['referrals_each'][0]}. Screening: {s['screening_each'][0]}. Beyond BH: {s['beyond_bh'][0]} "
           f"({s['beyond_bh'][1]}); p < 0.05: {s['p_below_05'][0]} {s['p_below_05'][1]}. Least screened: {s['screening_top'][0]}; most screened: {s['screening_bottom'][0]}.")
    inf = ("The replication named in advance fails. On two doors PT99 had not read, the kinds of decision-maker easiest to reach are not the ones better served later: the "
           "referral order agrees with the meeting-to-case order in 13 of 29 comparable pairs, the screening order in 77 of 197 — both at chance, none of 12 readings near "
           "correction. The least-screened groups include managers and utilities; the most screened include C-level and vice presidents, who sit at opposite ends of the "
           "later order. 'Reachability travels' holds for answering a salesperson's call (Q3) and taking appointments (Q6), not for acting on a referral or getting past staff — "
           "the door is not one trait (contrast on PT99; robustness of PT77).")
    return res, inf


def r04():
    s = S("L20261228-04")
    res = (f"Respondents: {s['respondents'][0]}. Sales team: {s['team'][0]}. Contact: {s['contact'][0]}. Beyond BH: {s['beyond_bh'][0]} ({s['beyond_bh'][1]}). Same direction for team and contact: "
           f"{s['same_sign_both'][0]}. Opposite: {s['opposite_sign'][0]}. Q21 (abstract, descriptive): {s['q21_abstract'][0]}.")
    inf = ("Inside the same person, the best sales team is spoken of in assurance — knowledge, expertise, confidence in what they say — nearly three times as often as the worst "
           "(the one separation beyond correction). Empathy, the dimension decision-makers name most, is named at least as often about the worst as about the best, for the team "
           "and for the contact (direction only): being understood is noticed mainly when it is missing. For the contact, responsiveness leans to the best (not beyond chance). The vendor's "
           "'relationship' language is the language of the complaint; competence is the language of the praise (PT106 new; PT25, PT17 robustness).")
    return res, inf


def r05():
    s = S("L20261228-05")
    res = (f"Readings: {s['readings'][0]} ({s['readings'][1]}). Tau > 0: {s['tau_positive'][0]} ({s['tau_positive'][1]}); tau = 0: {s['tau_zero'][0]}. Prediction: {s['prediction'][0]} "
           f"({s['prediction'][1]}). Heterogeneity: {s['heterogeneity'][0]} ({s['heterogeneity'][1]}). Ranges: {s['ranges'][0]}. Industries: {s['industries'][0]}. By gate: {s['by_gate_tau_positive'][0]}.")
    inf = ("The vendor's vertical key does not sort the experience. In 26 of the 42 receiving readings the six industries spread no more than sampling gives, and no "
           "reading survives correction; after pooling the median gap between the highest and lowest industry is zero. Half of what spread there is sits at the meeting "
           "(preparation on my industry, my business, my role). One industry stands apart in direction: the public sector is below the pooled mean in every one of the 16 "
           "readings where industries differ, and on the better side in 7 of 42 raw — at the minimum group size (n 26), for Scott's eye (PT107 new; PT62, PT02 robustness).")
    return res, inf


def r06():
    s = S("L20261228-06")
    res = (f"All 319: {s['all_319'][0]} ({s['all_319'][1]}). Has a limit: {s['has_limit_all'][0]} ({s['has_limit_all'][1]}). Keeps it back: {s['keeps_back_all'][0]} ({s['keeps_back_all'][1]}). "
           f"Tests (has a limit): {s['tests_A'][0]}. Tests (keeps it back): {s['tests_B'][0]}. Reported: {s['reported'][0]}. Beyond BH: {s['beyond_bh'][0]}. Range of keeping it back: "
           f"{s['keeps_back_range'][0]} ({s['keeps_back_range'][1]}). Groups where most tell: {s['groups_majority_tell'][0]} ({s['groups_majority_tell'][1]}). Level: has a limit {s['level_has_limit'][0]}; "
           f"keeps it back {s['level_keeps_back'][0]}.")
    inf = ("The vendor's qualification question is one the customer has already answered for itself: of those with a purchase limit, about six in seven will not say it, "
           "and in none of the 39 kinds of decision-maker do most of them tell (the lowest share keeping it back is about three in four). No segment line separates who "
           "keeps it back beyond correction; having a limit at all leans toward the lower levels (C-level about one in three) before correction. Asking for the budget figure "
           "asks for what nearly everyone keeps back, whoever they are (PT16, PT49, PT62 robustness).")
    return res, inf


def r07():
    s = S("L20261228-07")
    res = (f"Pairs: {s['pairs'][0]}. Primary: {s['primary'][0]} ({s['primary'][1]}). Replications held: {s['replications_held'][0]} ({s['replications_held'][1]}); negative in direction: "
           f"{s['negative_direction'][0]} ({s['negative_direction'][1]}). Inside each line: {s['within_sign'][0]}. All 319: {s['all_319'][0]}.")
    inf = ("The replication named in advance holds in direction and not at the threshold. On the one item asked in identical words as received and as valued — 'the "
           "information is what I was looking for at that point in time' — the groups whose vendor material more often is, less often call it a differentiator (r −0.30; BH "
           "0.058), and the same for being shown that the salesperson understands their business issues (r −0.32; BH 0.058); being able to relate to their role does not "
           "mirror at all. The anchor on the answers behind PT35 is the strongest (r −0.48). What is received and what is valued move against each other across groups, as PT35 "
           "says — weakly, and not for every concept (PT35: one support on new answers, direction only; one limit).")
    return res, inf


def r08():
    s = S("L20261228-08")
    res = (f"Stability: ARI {s['stability_ari'][0]} ({s['stability_ari'][1]}); moved {s['moved'][0]}. New readings placed: {s['new_patterns_placed'][0]}. Patterns: {s['patterns'][0]} ({s['patterns'][1]}). "
           f"Modularity: {s['modularity'][0]} ({s['modularity'][1]}). Families: {s['families'][0]} ({s['families'][1]}). Bridges: {s['bridges'][0]}. Heaviest couplings: {s['heaviest_couplings'][0]}. "
           f"Tensions: {s['tensions'][0]} ({s['tensions'][1]}); most repeated: {s['tension_pairs_top'][0]}.")
    inf = ("Eight runs on, the lab's readings still form families well beyond the fixed-margins null, but different ones: only part of the 2026-12-20 structure survives "
           "(ARI 0.39), and about half the readings present both days changed companions. Read today the largest families are, in the lab's words: what decision-makers "
           "write about their best and worst (22 readings, none emerging); the room organised around the vendor (20, eight emerging); level and reach (19, seven emerging); "
           "segments and geography (13, five emerging); authority and the case (9). PT02 (the experience largely the same) is still the bridge, and PT07 (geography) against "
           "PT02 still the most repeated tension. The families are stable enough to judge together, not stable enough to name as fixed (PT72 robustness and a limit; PT41 robustness).")
    return res, inf


def r09():
    s = S("L20261228-09")
    res = (f"All 319: {s['all_319'][0]} ({s['all_319'][1]}). Top 10%: {s['top10'][0]} ({s['top10'][1]}). Top 20%: {s['top20'][0]} ({s['top20'][1]}). Top half: {s['top50'][0]} ({s['top50'][1]}). "
           f"Gini: {s['gini'][0]} ({s['gini'][1]}). One or none: {s['one_or_none'][0]} ({s['one_or_none'][1]}). Groups, top 20%: {s['groups_top20_range'][0]} ({s['groups_top20_range'][1]}); "
           f"without 80: {s['groups_top20_without_80'][0]} ({s['groups_top20_without_80'][1]}); at least 40% in {s['groups_above_40pct'][0]} ({s['groups_above_40pct'][1]}). Mean per group: "
           f"{s['groups_mean_range'][0]} ({s['groups_mean_range'][1]}).")
    inf = ("Counted the vendor's way — by meetings — the week belongs to a few: the fifth of decision-makers who accept the most take more than half of all appointments "
           "(54–58%), while the near half who accept one or none take about one in seven. That is not a segment: inside every one of the 39 kinds of decision-maker the top "
           "fifth take at least 44% of the group's appointments. What a vendor hears in its meetings is the voice of the decision-makers who take the most meetings, in every "
           "segment it sells to (PT108 new; PT19, PT10 robustness).")
    return res, inf


def r10():
    s = S("L20261228-10")
    res = (f"{s['patterns'][0]} patterns: {s['emerging'][0]} emerging ({s['emerging'][1]}), {s['candidate'][0]} candidate, {s['withdrawn'][0]} withdrawn. Status changes: "
           f"{s['status_changes'][1]}. Emerging on direction only: {s['emerging_direction_only'][0]} ({s['emerging_direction_only'][1]}). Cells: {s['cells_total'][0]} "
           f"({s['cells_total'][1]}); today {s['cells_today'][0]} ({s['cells_today'][1]}); patterns touched {s['patterns_touched_today'][0]}. Contrasts today: {s['contrasts_today'][1]}.")
    inf = ("No status changes beyond three new candidates. The two replications named in advance came back differently: PT99 failed on two new doors (referrals, "
           "screening) — it stays emerging on its earlier support, now with a fixed-in-advance contrast beside it; PT35 held in direction on the identical-wording pair "
           "and not at the threshold. Today's cells are mostly robustness (19 of 28), as PT105 predicted: the run re-read answers already behind patterns, now with corrected "
           "tests (PT18, PT10, PT13 on the whole scale). New candidates: competence praised and empathy missed (PT106), the public sector served worse where industries "
           "differ (PT107), and a vendor's week of meetings held by a fifth of decision-makers (PT108).")
    return res, inf


RESULTS = {f"L20261228-{i:02d}": f for i, f in enumerate([r01, r02, r03, r04, r05, r06, r07, r08, r09, r10], start=1)}


def svgs(row):
    return [p.strip() for p in row.outputs.split(";") if p.strip().endswith(".svg")]


READING = [
    "- **Authority.** Scott's order of 2026-12-03 (stored lab prompt). `GOVERNANCE.md` on `main` is 1.3.0; the lane rules proposed in PR #62 and PR #66 are followed where they apply: validity engine, content as data, verdicts only from @Hokies92, nothing made canon. The lab's shape (10 analyses, `exploration/lab/`, branch `explore/lab-<date>`) follows Scott's order.",
    "- **Base.** Cut from `main` (`184f203`). The 2026-12-03 to -27 runs (PR #67–#91) are not merged, so the shared files are carried forward from the 2026-12-27 branch (`16eae0d`): `exploration/lab/patterns.csv`, `method_candidates.csv`, `verdicts.csv` and `accepted/index.csv` on this branch contain everything from the earlier runs, updated. If the PRs are merged in order, this branch's versions supersede the earlier ones. Files read from earlier run branches (patterns, meta-matrix, catalogue, the 42-reading specification and the families of 2026-12-20) are snapshotted unchanged in `inputs/` with their source commit and SHA-256 (`inputs/inputs_manifest.csv`).",
    "- **Verdicts.** PR #67–#91 have no comments, reviews or review comments from @Hokies92 (GitHub REST, checked this run). `verdicts.csv` and `accepted/index.csv` stay empty; no output is accepted yet, so no accepted output is an input today. Twenty-five runs (250 analyses) now wait for a verdict.",
    "- **Replication quota, applied as practice (rule still for Scott).** PT105 (2026-12-27) found that the lab finds readings once and then re-reads them. Today two of ten analyses are replications named in advance on answers not yet behind the pattern: PT99 on two door indicators it had not read (L20261228-03) and PT35 on received ↔ valued pairs in the same words (L20261228-07). The rule itself changes nothing until Scott merges a fix/ branch.",
    "- **Where to look (chosen today).** Leads named on 2026-12-27: PT103 mirrored to the valued side (L20261228-01); PT105's replication quota (L20261228-03, -07); the person's few behaviours read on another coding layer (L20261228-04, SERVQUAL in place of means–end, which the coded layer supports more directly). New lines: LM35 translated to Baseline, Access and Vision with predictions fixed in advance (L20261228-02); industry, the vendor's vertical key, never read on the 42 receiving readings (L20261228-05); the purchase limit along every line, by inversion of the vendor's qualification (L20261228-06); the vendor's calendar as a Lorenz curve (L20261228-09); the families of readings eight runs on (L20261228-08). Not taken: PT102's core inside each function (four groups per function — too few for an order); BY02 on Q16 by contact (no top-box field, P20261227-03 carried).",
    "- **Changes made after seeing results (stated, exploratory).** L20261228-05: the per-industry summary first counted only 'above the pooled mean' (where tau = 0 every industry equals the mean); after the first run 'below' and the raw side were added — no threshold changed. L20261228-02: two unused placeholder lines removed (no number changed). L20261228-03: the carried docstring was trimmed after a copy error (code unchanged). L20261228-10: evidence strings for L02 were re-read from the models file after the first run split a label wrongly (no role changed). L20261228-01: '|d|' in the summary text was written out as 'abs. difference' so the report table renders (no number changed). The statements of PT106–PT108, and the role of each of today's cells, were written after seeing results. No threshold, item set, group set, prior, null, prediction or pattern rule was changed after results.",
    "- **Standards carried from Scott's review of 2026-12-03:** many tests corrected together (BH: L20261228-02, -03, -04, -05, -06, -07); written answers compared only within the same person and never with survey shares (L20261228-04); predictions and readings named before results (L20261228-02, -03, -05, -07); pattern status by the rule fixed in advance, unchanged.",
    "- **Data.** Group-level shares from `04_analytics_library/outputs/T01/gate_profile.csv` and `T02/summary_measures.csv`; groups from `01_instrument_reconstruction/cohorts.csv` and `cohort_dimensions.csv`; wording from `question_map.csv`; vendor vocabulary from `asymmetry_lexicon.csv`; written codes from `05_open_ended/codes.csv` and `coding_frame.csv`; registers and the engine's lists from `06_visualization/inventory/`; earlier lab outputs from `inputs/`. Counts are reconstructed as round(share × base). No respondent is given a role level or stakeholder type. The study date is not used.",
    "- **Integrity.** `sha256sum -c 00_source/MANIFEST.sha256` passes; every script re-runs byte-identical (`scripts/run_all.py`); the diff touches only `exploration/lab/`.",
]

NEXT = [
    "PT99 after a failed replication: reachability travels across answering (Q3) and appointments (Q6), not across referrals (Q4) or screening (Q5). Fixed in advance for a later run: is the split between doors the decision-maker controls (answering, accepting) and doors others control (a referrer, staff)? Readable with LM30 on Q3 + Q6 against Q4 + Q5 as two orders.",
    "PT106 (competence praised, empathy missed): rotate to Q21 within person — do those who name empathy as what differentiates (abstract) name assurance in their best? Within-person, written only.",
    "PT107 (public sector): the reading rests on 26 people. Rotation inside function needs an industry × function table (P20261228-02). Meanwhile: is the public sector also apart at Access (Q3, Q4, Q6) — descriptive, BY03 unchanged.",
    "PT108 (the calendar): which answers are typical of the decision-makers who take most meetings? Not expressible at person level (R04); at group level, a CM04 pairing of appointments with the meeting living up to expectations waits for engine fields (P20261228-03).",
    "PT35: the identical-wording pair held in direction at r −0.30. No other item is asked in identical words on both sides (question map: Q12_7 and Q13_7 only), so the next vantage is time-of-need concepts across gates (Q7_1 already looking ↔ Q12_7) — CM04 if the engine pairs them.",
    "L20261228-02: spend with strategic providers rises with contact beyond correction. Translation to the case: does the business case get easier with contact (Q17 along contact OR 1.17, n.s.)? Fixed in advance for a later run with BY02 once a binary Q17 field exists.",
    "Engine gaps carried: contact roles (P20261228-01); industry × function cross tables (P20261228-02); Q9, Q10, Q16, Q19 top-box fields and a binned Q6 field (P20261228-03).",
]

RULE_PROPOSALS = [
    "**Replication quota (for Scott; applied today as practice).** Two of ten analyses ran as replications named in advance on answers not yet behind the pattern. Result: one failed outright (PT99 on Q4, Q5), one held in direction only (PT35). Proposal: make this a standing share of each run, and record a failed named replication as a CONTRASTS cell that is shown beside the pattern's status (as today) — or, stricter, that blocks a pattern's emergence until a later replication holds.",
    "**An equivalence margin for 'no difference' readings (for Scott; carried).** Today three more 'segments answer alike' readings (L20261228-01, -05, -06) were read against sampling, not a margin, so they count as robustness only. Proposal unchanged.",
    "**Same-run emergence (for Scott; carried).** PT101 emerged the day it was named (2026-12-27); nothing today changes it. Under the cooling-off proposal it would stay a candidate until a later run supports it from a third vantage.",
    "**Sibling patterns on the same answers (for Scott; carried).** PT108 reads the Q6 answers behind PT19, PT10 and PT13; PT106 the written answers behind PT20, PT25, PT44 and PT104. Under the proposal of 2026-12-23 each would count as robustness of the older patterns rather than as a new pattern's support.",
    "**Register the contact role (for Scott; carried from 2026-12-08).** Add `05_open_ended/index/contact_roles.csv` as a data-register field so IS05 (paired best / worst) and MK02 can run on it.",
    "**Carried from earlier runs.** Link vendor views by lexicon id; merge PT73 into PT01; breadth of an evidence cell; __topbox fields for Q9, Q10, Q16, Q19; NODF as a register method; Fréchet bounds as a standard output; one-sided nulls on networks; subsample null as the default; an emerging pattern needing at least one tested cell (PT15, PT79 still direction only); the vendor's vocabulary as an engine field.",
    "**No new method candidate today.** LM04, LM25, LM30 and LM35 used again unchanged (LM30 and LM35 on answers they had not read); the other six analyses use register methods (BY01, MK03, BY03, IS04, CM04, DS05). Three proposals not run (contact roles not registered; no industry × function table; no binary fields for Q9 or Q6).",
]

# ---------------------------------------------------------------- report.md
def report():
    runs = A[A.status == "run"]
    L = [f"# Analysis lab — {DATE}", "",
         "Daily analysis lab, twenty-sixth run. Exploration only: nothing here is canon, and nothing here is a finding until Scott accepts it.", ""]
    if URL:
        L += [f"**Published page (private until shared):** {URL}", ""]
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
    L += ["## Patterns", "", "Method LM04 (meta-matrix; `outputs/L20261228-10_meta_matrix.csv` holds every evidence cell, earlier and new). A pattern is EMERGING "
          "only when supporting outputs come from at least two vantage points or lines of demarcation and rest on at least two different source questions; a "
          "cell that reads answers already behind the pattern is robustness and does not count; written answers beside structured ones are colour and never "
          "count. 'Tested' (reported, not used for status): whether any supporting or robustness cell rests on a corrected test or a worst-case bound. "
          "Statements are INFERRED.", "",
          "| Pattern | Status (previous) | Tested | Statement (INFERRED) | Supporting | Robustness today | Contrasts / limits | Why this status |", "|---|---|---|---|---|---|---|---|"]
    M = pd.read_csv(lc.OUT / "L20261228-10_meta_matrix.csv", keep_default_na=False)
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
    s9 = S("L20261228-10")
    H = ["<!DOCTYPE html>", '<html lang="en">', "<head>", '<meta charset="utf-8">', '<meta name="viewport" content="width=device-width, initial-scale=1">',
         f"<title>Decision Maker Study lab — {DATE}</title>",
         '<meta name="claude:search" content="A daily research notebook page for a survey of 319 business decision-makers about their experience with vendors and salespeople. '
         'Each section shows one analysis: a question, a chart, the result, a labelled interpretation and its limits, followed by a tally of patterns that recur across runs. '
         'Reads like a lab report or a set of research plates.">',
         '<meta name="claude:viewport-fit-sides" content="cover">',
         '<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600&family=Space+Grotesk:wght@700&display=swap" rel="stylesheet">',
         f"<style>{CSS}</style>", "</head>", "<body>"]
    H += ['<header class="band head"><div class="wrap">', f"<h1>Analysis lab — <span style=\"white-space:nowrap\">{DATE}</span></h1>",
          "<p>Ten analyses of what 319 decision-makers report, each from a different vantage point. Today two analyses are replications named in advance: 'reachability "
          "travels' fails on two doors it had not read (referrals, screening), and 'what is common stops setting a vendor apart' holds in direction on the one item asked in "
          "identical words as received and as valued. Analytical views: the buying committee read on what it values (the signer values what everyone values); spend, "
          "screening and the case along the vendor's ordered tiers; the best and worst sales team in service language (competence praised, empathy missed); the vendor's "
          "vertical key (industries barely differ — except the public sector, in direction); who keeps the purchase limit back (nearly everyone); and the vendor's calendar "
          "(a fifth of decision-makers take more than half the meetings, in every segment). Holistic views: the families of the lab's readings eight runs on, and the "
          "pattern matrix. Exploration only: nothing here is a finding until Scott accepts it. Every number is read from a committed data file by a committed script; "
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
          f"<pre>accept {e(runs.iloc[0].output_id)}\nreject {e(runs.iloc[1].output_id)} — &lt;reason&gt;\naccept PT35</pre>",
          f"<p class='inf'>Source: <code>exploration/lab/runs/{DATE}/report.md</code> on branch <code>explore/lab-{DATE}</code>.</p>", "</div></main>", "</body>", "</html>"]
    (RUN / "index.html").write_text("\n".join(H) + "\n", encoding="utf-8")


if __name__ == "__main__":
    report()
    page()
