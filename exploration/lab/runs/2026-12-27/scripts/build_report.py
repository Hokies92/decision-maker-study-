#!/usr/bin/env python3
"""build_report.py — writes exploration/lab/runs/2026-12-27/report.md and index.html from committed files only: the catalogue
(analyses.csv), each output's summary and data files, exploration/lab/patterns.csv and method_candidates.csv. Every number in
the report and on the page is read from those files; readings are authored and tagged INFERRED. Structure carried from the
2026-12-26 run (commit 54854e8).
Usage: python3 -I exploration/lab/runs/2026-12-27/scripts/build_report.py  (after write_analyses.py and L01–L10)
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
    s = S("L20261227-01")
    res = (f"Classes (rule fixed before results): {s['classes'][0]}; vendor terms {s['named_terms'][0]}. Top item of each question: {s['top_items'][0]}. Robust named × unnamed pairs: "
           f"{s['robust_pairs'][0]} (total {s['robust_total'][0]}, {s['robust_total'][1]}). Class means: {s['class_means'][0]}. Prediction from PT97: {s['prediction'][0]}. "
           f"Groups whose top item is named: {s['groups_top_named'][0]} (top items: {s['groups_top_items'][0]}).")
    inf = ("Translated along the gates, the vendor's vocabulary is not silent everywhere. At Baseline its words for value proposition and differentiation cover the two "
           "qualities decision-makers choose most as making a vendor strategic ('understand our business, culture, and how to help us execute'; 'focus on helping us realize "
           "an end result'), above every unnamed quality in all 15 robust pairs; at Access its intent / in-market words cover the most given reason for taking a meeting "
           "('already actively looking'), though named and unnamed reasons split evenly; at Case the help called very important most often (a way to keep proving value, with "
           "measurement) has no vendor word. Across the 39 groups the top item is named at Baseline in 36, at Access in 32, at Case in 1. PT97's silence begins at the meeting, "
           "not at the door (a contrast on PT97; PT101 new; PT29 robustness).")
    return res, inf


def r02():
    s = S("L20261227-02")
    res = (f"Models: {s['models'][0]} ({s['models'][1]}). Beyond BH: {s['beyond_bh'][0]} ({s['beyond_bh'][1]}); p < 0.05: {s['p_below_05'][0]} ({s['p_below_05'][1]}). Odds ratio per step: "
           f"{s['by_item'][0]}. Level: {s['level'][0]}. Contact: {s['contact'][0]}. Size: {s['size'][0]}. Sells to: {s['sellsto'][0]}. Fit rejected: {s['fit_rejected'][0]} "
           f"({s['fit_rejected'][1]}). All 319 (Never / Rarely / Occasionally / Frequently): {s['all_319'][0]}. Directions: {s['directions'][0]}.")
    inf = ("Read on the whole scale, the vendor's ordered segment keys move little: no line shifts any of the three answers beyond correction. The direction worth noting is "
           "contact: the more often decision-makers meet salespeople, the more often they accept follow-on meetings and choose the vendor who turned a vision into a path "
           "(about 1.4–1.5 times the odds per step, before correction; BH 0.06–0.09), while whether meetings live up to expectations does not move. Along level the vision-led "
           "vendor is chosen less often toward the top, and not along a straight line — the middle levels differ. Seniority, size and revenue do not sort whether a meeting is "
           "worth it (PT62, PT81 robustness; limits on PT76 and PT43).")
    return res, inf


def r03():
    s = S("L20261227-03")
    res = (f"Readings: {s['readings'][0]} ({s['readings'][1]}). S5: {s['s5_stages'][0]}. S6: {s['s6_stages'][0]}. Authorizers: {s['authorizers'][0]} ({s['authorizers'][1]}). Intervals apart: "
           f"{s['separated_total'][0]} ({s['separated_total'][1]}). By gate (S5): {s['by_gate_s5'][0]}. Authorizers' extremes: {s['best_and_worst_reading_authorizers'][0]}.")
    inf = ("Taken from the vendor's own map, the signer is served a little better: decision-makers who authorize purchases sit on the better side of those who do not in "
           "about eight readings of ten (0.83 in S5; 0.74 among business decision-makers' IT stages), by about two points at the median, almost never with the intervals apart. "
           "The decision-maker who chooses or recommends vendors does not share it: even with the rest in S5 (0.50) and slightly below among business decision-makers (0.45); "
           "those who set IT strategy are below (0.29). The vendor's process appears to reach the person who signs, not the person who decides which vendor gets signed "
           "(PT103 new, direction only; PT59: the identity vantage again finds no limit to the reading it bears on).")
    return res, inf


def r04():
    s = S("L20261227-04")
    res = (f"All 319 — agenda: {s['all319_q14'][0]} ({s['all319_q14'][1]}); case: {s['all319_q18'][0]} ({s['all319_q18'][1]}). Cells: {s['cells'][0]}; distance p < 0.05 {s['distance_p05'][0]} "
           f"({s['distance_p05'][1]}); beyond BH {s['distance_bh'][0]}. Toward the customer: range {s['toward_customer_range'][0]} ({s['toward_customer_range'][1]}); more than all 319: "
           f"{s['toward_customer_up'][0]}; less: {s['toward_customer_down'][0]}. Pitch over product: up {s['pitch_up'][0]}; down {s['pitch_down'][0]}. Material carries the case: more "
           f"{s['case_up'][0]}; less {s['case_down'][0]}. Level: {s['level_balances'][0]}.")
    inf = ("Read whole, the agenda leans to the vendor for every kind of decision-maker: the balance toward the customer's challenges is negative in all 39 groups (all 319 −1.5: "
           "the two customer-centred options weigh about a quarter of the three vendor-centred ones in geometric mean), and no group's agenda departs from all 319 beyond "
           "chance; the keyword pitch outweighs the product dump for all 319 and no group departs from that. The case is where kinds of decision-maker differ: C-level "
           "decision-makers get material that carries the case far more than everyone (+1.8 against +0.7), the public sector less. Who the decision-maker is changes what "
           "the material does for them at the case, not what the meeting is about (PT01, PT62, PT43, PT03 robustness).")
    return res, inf


def r05():
    s = S("L20261227-05")
    res = (f"Respondents: {s['respondents'][0]}. Total separation: {s['total_separation'][0]}. Codes for half: {s['codes_for_half'][0]}; for four-fifths: {s['codes_for_four_fifths'][0]}. "
           f"Gini: {s['gini'][0]}. Top three: {s['top3_share'][0]}. Sales team: {s['vital_team'][0]}. Contact: {s['vital_contact'][0]}. Beyond BH: {s['beyond_bh'][0]}; in both pairs: "
           f"{s['both_pairs'][0]}.")
    inf = ("Comparing their own best with their own worst, decision-makers separate them about twice as much as swapping the labels would. One behaviour does it on both "
           "counts: putting the sale before the decision-maker's needs marks the worst sales team and the worst contact, beyond correction. For the person who carries the "
           "relationship the separation is concentrated — four-fifths of it in 10 behaviours where chance gives 14 — led by not putting the sale first, continuity and a long "
           "relationship, and bringing the vendor's organisation. For the sales team it is spread as chance spreads it: insight, solving the problem and product quality mark "
           "the best, but no short list carries it. For a contact, a few changes would separate worst from best; for a team, the one common lever is not putting the sale first "
           "(PT104 new; PT20, PT44 robustness).")
    return res, inf


def r06():
    s = S("L20261227-06")
    res = (f"Primary (named in advance): {s['primary'][0]} ({s['primary'][1]}). Channels: {s['channels_each'][0]}. Appointments: {s['appointments_each'][0]}. Beyond BH: {s['beyond_bh'][0]} "
           f"of 12; p < 0.05 {s['p_below_05'][0]}. Agreement shares: {s['concordant_share'][0]}. Most appointments: {s['appointments_top'][0]}; fewest: {s['appointments_bottom'][0]}.")
    inf = ("With the reading fixed in advance, PT99 holds and widens. The channels order agrees with the meeting-to-case order in 44 of the 47 group pairs ordered by both "
           "(chance: about even), and with four of the five later indicators one at a time, all beyond correction; the exception is the agenda, which does not follow the door. "
           "A second door indicator, appointments accepted (two or more a week), agrees as strongly (185 of 197 pairs). The kinds of decision-maker who are easier to reach and "
           "who take more meetings — Germany, weekly contact, C-level — are the ones salespeople more often arrive prepared for and whose material fits; finance and insurance, "
           "business vice presidents and North America take the fewest. Outreach and meetings find the customers who are already better served — except on the agenda, which "
           "leans to the vendor for everyone (PT99 emerging; a contrast on PT77; PT92, PT10 robustness).")
    return res, inf


def r07():
    s = S("L20261227-07")
    res = (f"Runs: {s['runs'][0]} ({s['runs'][1]}). Supported: {s['supported'][0]} ({s['supported'][1]}). Touched: {s['touched'][0]} ({s['touched'][1]}). Contrasted: {s['contrasted'][0]} "
           f"({s['contrasted'][1]}). New patterns: {s['new_patterns_halves'][0]}; last six runs {s['new_per_run_last6'][0]}. Contrast share: {s['contrast_share_halves'][0]}. SUPPORTS per run: "
           f"{s['supports_per_run_halves'][0]}; ROBUSTNESS per run: {s['robustness_per_run_halves'][0]}.")
    inf = ("The lab is not converging on a few readings; it is re-reading. Of the 98 readings that ever had support, 80 rest on a single run, so the estimate of what the same "
           "vantages would eventually support is about 330 (interval 217–556) and coverage of supported readings is 0.37. Nearly every pattern is touched again (coverage 0.95) — "
           "but by robustness, not by new support: support per run is flat (5.8 → 6.0 cells), re-reading of answers already behind a pattern doubled (8.1 → 17.2) and contrasts "
           "became rarer (21% → 14% of cells), while new patterns arrive at the same pace (47, then 53). Emergence needs a reading re-found from a new vantage on new answers, "
           "and the lab increasingly re-finds with the same answers (PT105 new; a reading about the lab, not about decision-makers).")
    return res, inf


def r08():
    s = S("L20261227-08")
    res = (f"Total: {s['total'][0]} ({s['total'][1]}). By question: {s['by_question'][0]}; uninformative: {s['uninformative'][0]}. By gate: {s['by_gate'][0]}. Top items: {s['top_items'][0]}. "
           f"Groups: {s['groups_sign'][0]}; {s['groups_split'][0]}. Extremes: {s['groups_extremes'][0]}.")
    inf = ("Over every ranked question at once, the vendor's attention and the customer's priorities cancel out (S −6 of 71 pairs, p 0.71) — because they split by gate. At "
           "Baseline the items the vendor names rank higher (+16 of 16), at Access evenly, and from the meeting to the case lower (Agree −11 of 21, Vision −7 of 18, Case −4 of "
           "4). The split holds in every one of the 39 kinds of decision-maker: positive at Baseline and Access in all 39, negative from the meeting to the case in all 39. The "
           "most chosen item carries a vendor word at Baseline and Access, and from the meeting on only where every option has one (why an interest stalled). The vendor's words "
           "reach the customer up to the door (PT101; PT97 robustness from the meeting on; PT62 robustness).")
    return res, inf


def r09():
    s = S("L20261227-09")
    res = (f"{s['nodes_pairs'][0]} ({s['nodes_pairs'][1]}). Beyond BH: {s['beyond_bh'][0]} ({s['beyond_bh'][1]}). Positive edges inside one gate {s['within_gate'][0]} ({s['within_gate'][1]}); "
           f"inside one side {s['within_side'][0]} ({s['within_side'][1]}). Communities: {s['communities'][1]}. ARI: {s['ari'][0]} ({s['ari'][1]}). Hubs: {s['hubs'][0]}. Isolates "
           f"({s['isolates'][0]}): {s['isolates'][1]}. Strongest: {s['strongest'][0]}.")
    inf = ("Across kinds of decision-maker the answers do not move by gate or by side: communities match neither (ARI about zero), and links fall inside one gate as often as "
           "chance. They move along one connected core instead: responding to outreach, salespeople arriving prepared for the questions asked and with relevant examples, "
           "knowing the industry and the business, and material that is relevant and written for people like me rise and fall together (hubs: prepared with examples, prepared "
           "for questions, relevant material, letter / mail). What decision-makers value floats free: every Q11 and Q19 item and six of nine Q13 items link to nothing. Of the "
           "valued answers that move, a meeting about my business problems as a differentiator moves against the core (−0.70 with phone response): where salespeople reach and "
           "prepare more, the business problem sets them apart less (PT102 new; PT99, PT74, PT35, PT62, PT34 robustness; ecological — groups, not people).")
    return res, inf


def r10():
    s = S("L20261227-10")
    res = (f"{s['patterns'][0]} patterns: {s['emerging'][0]} emerging ({s['emerging'][1]}), {s['candidate'][0]} candidate, {s['withdrawn'][0]} withdrawn. Status changes: "
           f"{s['status_changes'][1]}. Emerging on direction only: {s['emerging_direction_only'][0]} ({s['emerging_direction_only'][1]}). Cells: {s['cells_total'][0]} "
           f"({s['cells_total'][1]}); today {s['cells_today'][0]} ({s['cells_today'][1]}); patterns touched {s['patterns_touched_today'][0]}. Contrasts today: {s['contrasts_today'][1]}.")
    inf = ("Two readings now recur from another vantage. PT99 (reachability travels) emerges: with the reading fixed in advance, two different door indicators — channels and "
           "appointments accepted — line up with the order from the meeting to the case. PT101 emerges the day it is named: the vendor's vocabulary names what decision-makers "
           "choose at Baseline and Access and falls silent from the meeting on — by worst-case bound on three questions, by ranks over all nine, in every group. Both are "
           "flagged for Scott's eye (PT101: same-run emergence and a sibling of PT97; PT99: the later answers are the ones read on 2026-12-26). Four new candidates: the signer "
           "served and the chooser not (PT103), one behaviour on both counts and a few for the person (PT104), one connected core of reach and preparation that valued answers "
           "float free of (PT102), and the lab finding most support once (PT105).")
    return res, inf


RESULTS = {f"L20261227-{i:02d}": f for i, f in enumerate([r01, r02, r03, r04, r05, r06, r07, r08, r09, r10], start=1)}


def svgs(row):
    return [p.strip() for p in row.outputs.split(";") if p.strip().endswith(".svg")]


READING = [
    "- **Authority.** Scott's order of 2026-12-03 (stored lab prompt). `GOVERNANCE.md` on `main` is 1.3.0; the lane rules proposed in PR #62 and PR #66 are followed where they apply: validity engine, content as data, verdicts only from @Hokies92, nothing made canon. The lab's shape (10 analyses, `exploration/lab/`, branch `explore/lab-<date>`) follows Scott's order.",
    "- **Base.** Cut from `main` (`184f203`). The 2026-12-03 to -26 runs (PR #67–#90) are not merged, so the shared files are carried forward from the 2026-12-26 branch (`54854e8`): `exploration/lab/patterns.csv`, `method_candidates.csv`, `verdicts.csv` and `accepted/index.csv` on this branch contain everything from the earlier runs, updated. If the PRs are merged in order, this branch's versions supersede the earlier ones. Files read from the 2026-12-26 branch (patterns, meta-matrix, catalogue, the 42-reading specification and the door files) are snapshotted unchanged in `inputs/` with their source commit and SHA-256 (`inputs/inputs_manifest.csv`).",
    "- **Verdicts.** PR #67–#90 have no comments, reviews or review comments from @Hokies92 (GitHub REST, checked this run). `verdicts.csv` and `accepted/index.csv` stay empty; no output is accepted yet, so no accepted output is an input today. Twenty-four runs (240 analyses) now wait for a verdict.",
    "- **Where to look (chosen today).** Leads named on 2026-12-26: PT97 from a third vantage (L20261227-01, translation; L20261227-08, inversion over every ranked question); PT99 with the reading fixed in advance and Q6 as the door (L20261227-06); PT96 rotated to decision stages (L20261227-03, identity) — and along size inside function, not expressible (P20261227-02); the Q10 / Q16 engine gap read on the whole scale (L20261227-02, new method LM35). New lines: the agenda and the case as whole compositions (L20261227-04), how few behaviours separate best from worst inside each person (L20261227-05), whether the lab has saturated (L20261227-07, new method LM36), and the answers as one co-movement network (L20261227-09). Not taken: Q7 reordering by segment (read with LM17 on 2026-12-13); PT98 beside PT60 (waits for Scott's ruling on written beside structured).",
    "- **Changes made after seeing results (stated, exploratory).** L20261227-01: the summary's top-item text printed an object instead of the item after the first run; fixed (no number changed). L20261227-06: the docstring said 11 readings where the twelve named readings were run; the text was corrected, nothing else. L20261227-10: an index in one evidence string was fixed. L20261227-09: measures with no positive link were first counted as one-member communities (27); after the first run they are left out of the community list and drawn as unlinked (5 communities; modularity and ARI unchanged). Label and tick fixes only on L20261227-01, -02 and -08. The statements of PT101–PT105, and the choice to record L20261227-01 on Q19 as support for PT101 rather than for PT97, were written after seeing results. No threshold, item set, group set, prior, null or pattern rule was changed after results.",
    "- **Standards carried from Scott's review of 2026-12-03:** differences between two items of one question count only beyond the worst-case standard error (L20261227-01); many tests corrected together (BH: L20261227-02, -04, -05, -06, -09); written answers compared only within the same person and never with survey shares (L20261227-05); pattern status by the rule fixed in advance, unchanged.",
    "- **Data.** Group-level shares from `04_analytics_library/outputs/T01/gate_profile.csv` and `T02/summary_measures.csv`; groups from `01_instrument_reconstruction/cohorts.csv` and `cohort_dimensions.csv`; wording from `question_map.csv`; vendor vocabulary from `asymmetry_lexicon.csv`; written codes from `05_open_ended/codes.csv` and `coding_frame.csv`; registers and the engine's lists from `06_visualization/inventory/`; earlier lab outputs from `inputs/`. Counts are reconstructed as round(share × base). No respondent is given a role level or stakeholder type. The study date is not used.",
    "- **Integrity.** `sha256sum -c 00_source/MANIFEST.sha256` passes; every script re-runs byte-identical (`scripts/run_all.py`); the diff touches only `exploration/lab/`.",
]

NEXT = [
    "PT101 rests on which items the asymmetry lexicon cites (authored by the lab in P1.S10a). It would stand on firmer ground if Scott confirmed the citations or the gap names (`gap_name_by_scott`); until then a vocabulary the lab did not author — the vendor terms decision-makers themselves use in Q21–Q25 — could classify the same items (colour only by rule).",
    "PT103 (signer served, chooser not): mirror it — do the stage groups value different things (Q11, Q13) as well as receive different things? Descriptive only (overlapping groups).",
    "PT104: the person's few behaviours — is the contact who wins by continuity an account manager? Needs the contact-role field (P20261227-01). The same within-person separation can be read on the means–end layer.",
    "PT102: one connected core of reach and preparation. Fixed in advance: the core's hubs (Q8_6, Q8_7) as a two-indicator order against the door (LM30), and whether the core holds inside each function (D-LEVEL-IT, D-LEVEL-BUS).",
    "PT105 (for Scott): the lab increasingly re-reads the same answers. A standing share of each run given to replications with the reading fixed in advance, on new answers, would test readings rather than multiply them.",
    "L20261227-02: contact frequency moves follow-ons and the vision-led vendor before correction — repeat with BY02 on Q16 by contact with the cut fixed in advance, once a top-box field exists (P20261227-03).",
    "Engine gaps carried: contact roles (P20261227-01); level × size cross tables (P20261227-02); Q9, Q10, Q16, Q19 top-box fields (P20261227-03).",
]

RULE_PROPOSALS = [
    "**An equivalence margin for 'no difference' readings (for Scott; carried).** Today four more 'segments answer alike' readings (L20261227-02, -04, -08, -09) were read against sampling nulls, not against a margin, so they count as robustness only. Proposal unchanged: a cell reading sameness may be SUPPORTS only if it shows equivalence within a margin Scott sets.",
    "**Same-run emergence (for Scott; carried, now live).** PT101 emerged on the day it was named, from two of today's outputs. Under the cooling-off proposal it would stay a candidate until a later run supports it from a third vantage. Nothing changes until Scott merges a fix/ branch.",
    "**Readings added after the first run (carried; applied today).** PT99's agreement, added after the first run on 2026-12-26, was repeated today with the reading fixed in advance; it held, and its emergence rests on the new door indicator (Q6).",
    "**Sibling patterns on the same answers (for Scott; carried).** PT101 reads the meeting answers behind PT97; PT102 reads the answers behind PT99 and PT74; PT103 the 42 readings behind PT39, PT43, PT95 and PT96. Under the proposal of 2026-12-23 each would count as robustness of the older patterns rather than as a new pattern's support.",
    "**The vendor's vocabulary as a classification (for Scott; carried).** L20261227-01 and -08 used the asymmetry lexicon's citations as classes. If Scott confirms the citations, lexicon-based classes could be fixed in the engine as a field.",
    "**Replication quota (for Scott; new, from PT105).** A fixed share of each run (for example two of ten analyses) reserved for replications named in advance on answers not yet behind the pattern.",
    "**Register the contact role (for Scott; carried from 2026-12-08).** Add `05_open_ended/index/contact_roles.csv` as a data-register field so IS05 (paired best / worst) and MK02 can run on it.",
    "**Carried from earlier runs.** Link vendor views by lexicon id; merge PT73 into PT01; breadth of an evidence cell and whether a broad cell blocks later support on each question; __topbox fields for Q9, Q10, Q16, Q19; NODF as a register method; Fréchet bounds as a standard output; one-sided nulls on networks; subsample null as the default; an emerging pattern needing at least one tested cell (PT15, PT79 still direction only).",
    "**Two new method candidates today: LM35 proportional-odds model for grouped ordinal counts** (L20261227-02) **and LM36 incidence-based accumulation and Chao2 richness** (L20261227-07), each with citation and testable prerequisites in `method_candidates.csv`. LM04, LM30 and LM34 used again unchanged (LM30 with the reading fixed in advance and Q6 as a second door; LM34 on the agenda and the case); the other five analyses use register methods (DS07, BY01, QL02, DS06, CM04). Three proposals not run (contact roles not registered; no level × size cross tables; no top-box fields for Q10 and Q16).",
]

# ---------------------------------------------------------------- report.md
def report():
    runs = A[A.status == "run"]
    L = [f"# Analysis lab — {DATE}", "",
         "Daily analysis lab, twenty-fifth run. Exploration only: nothing here is canon, and nothing here is a finding until Scott accepts it.", ""]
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
    L += ["## Patterns", "", "Method LM04 (meta-matrix; `outputs/L20261227-10_meta_matrix.csv` holds every evidence cell, earlier and new). A pattern is EMERGING "
          "only when supporting outputs come from at least two vantage points or lines of demarcation and rest on at least two different source questions; a "
          "cell that reads answers already behind the pattern is robustness and does not count; written answers beside structured ones are colour and never "
          "count. 'Tested' (reported, not used for status): whether any supporting or robustness cell rests on a corrected test or a worst-case bound. "
          "Statements are INFERRED.", "",
          "| Pattern | Status (previous) | Tested | Statement (INFERRED) | Supporting | Robustness today | Contrasts / limits | Why this status |", "|---|---|---|---|---|---|---|---|"]
    M = pd.read_csv(lc.OUT / "L20261227-10_meta_matrix.csv", keep_default_na=False)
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
    s9 = S("L20261227-10")
    H = ["<!DOCTYPE html>", '<html lang="en">', "<head>", '<meta charset="utf-8">', '<meta name="viewport" content="width=device-width, initial-scale=1">',
         f"<title>Decision Maker Study lab — {DATE}</title>",
         '<meta name="claude:search" content="A daily research notebook page for a survey of 319 business decision-makers about their experience with vendors and salespeople. '
         'Each section shows one analysis: a question, a chart, the result, a labelled interpretation and its limits, followed by a tally of patterns that recur across runs. '
         'Reads like a lab report or a set of research plates.">',
         '<meta name="claude:viewport-fit-sides" content="cover">',
         '<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600&family=Space+Grotesk:wght@700&display=swap" rel="stylesheet">',
         f"<style>{CSS}</style>", "</head>", "<body>"]
    H += ['<header class="band head"><div class="wrap">', f"<h1>Analysis lab — <span style=\"white-space:nowrap\">{DATE}</span></h1>",
          "<p>Ten analyses of what 319 decision-makers report, each from a different vantage point. Today the lab follows the vendor's vocabulary along the gates and "
          "finds it names what decision-makers choose at the door and falls silent from the meeting on; repeats 'reachability travels' with the reading fixed in advance; "
          "reads the meeting-worth-it and vision-led-vendor answers on their whole scale; takes the vendor's buying-committee map at its word; reads the agenda and the case "
          "as whole compositions; and counts how few behaviours separate each decision-maker's best from their worst. Holistic views: the vendor's attention against the "
          "customer's priorities over every ranked question, the answers as one co-movement network, whether the lab itself has saturated, and the pattern matrix. "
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
          f"<pre>accept {e(runs.iloc[0].output_id)}\nreject {e(runs.iloc[1].output_id)} — &lt;reason&gt;\naccept PT35</pre>",
          f"<p class='inf'>Source: <code>exploration/lab/runs/{DATE}/report.md</code> on branch <code>explore/lab-{DATE}</code>.</p>", "</div></main>", "</body>", "</html>"]
    (RUN / "index.html").write_text("\n".join(H) + "\n", encoding="utf-8")


if __name__ == "__main__":
    report()
    page()
