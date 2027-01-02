#!/usr/bin/env python3
"""L20270101-10 — LM04 conceptually ordered meta-matrix, updated: which readings now recur from another vantage point, on other
questions, after today's analyses — and which met a contrast?

Method: LM04 (method candidate, exploration/lab/method_candidates.csv), unchanged since 2026-12-04 so that status is comparable
across runs (Miles, Huberman & Saldaña 2014, ch. 7–8). Carried from L20261231-10 (commit 58ede7e) with today's cells. Patterns are
rows, outputs are columns; each cell holds the evidence (read from the output's committed summary file) and a role fixed in advance:
    SUPPORTS    the output's own data show the pattern's direction
    ROBUSTNESS  the same answers as an earlier supporting cell, seen another way — strengthens, does not count as recurrence
    MIRROR      the valued side beside a pattern about what is received — shown, never subtracted (R01), never counted
    COLOUR      written answers beside a structured pattern, or structured beside a written one — never counts (Scott, 2026-12-03)
    CONTRASTS   a limit or the opposite; a contrast between answer forms is signal, not refutation
    WITHDRAWN   founding claim withdrawn at review
Same answers (strict, since 2026-12-05): a new cell is ROBUSTNESS, not SUPPORTS, when the items it reads already support the same
pattern in an earlier cell (today: also when an earlier cell of today's run reads them; and, conservatively, when a broad earlier cell
such as 'Q2–Q20' covers them — the open question carried for Scott). Written cells name their questions as one block ('Q21–Q25' or
'Q22–Q25'); 'please specify' answers are written beside the structured options and are COLOUR by rule.
Status rule (2026-12-04, unchanged): EMERGING when SUPPORTS cells come from >= 2 outputs that differ in (operation, line of
demarcation) AND rest on >= 2 different source questions; WITHDRAWN when the founding claim was withdrawn; else CANDIDATE.
'tested' column (since 2026-12-06, reported, not used for status).
Earlier cells are read unchanged from inputs/from_2026-12-31/L20261231-10_meta_matrix.csv (source commit in inputs/inputs_manifest.csv).
Today (INFERRED): three new patterns (PT121–PT123); roles of every new cell are authored below with the evidence read from today's summary
files. Statements are INFERRED.
Writes outputs/L20270101-10_meta_matrix.csv, outputs/L20270101-10_meta_matrix.svg, outputs/L20270101-10_summary.csv and
exploration/lab/patterns.csv.
Usage: python3 -I exploration/lab/runs/2027-01-01/scripts/L10_lm04_pattern_update.py  (after L01–L09)
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20270101-10"
INP = "exploration/lab/runs/2027-01-01/inputs/from_2026-12-31/"
TD = "exploration/lab/runs/2027-01-01/outputs/"
PREV_META = "L20261231-10_meta_matrix.csv"
_A = pd.read_csv(lc.RUNDIR / "analyses.csv", keep_default_na=False)
TODAY = {r.output_id: (r.operation, r.line_of_demarcation, r.outputs.split("; ")[0]) for r in _A.itertuples() if r.output_id.startswith("L") and r.output_id != OID and r.lane in ("analytical", "holistic")}
NEW_PATTERNS = {
    "PT121": "The decision-makers a vendor meets weekly are the ones who answer the channels vendors use least: along contact frequency LinkedIn and Twitter open beyond correction on the favourable half, not only at the top of the scale — at the door the most-met customer is more reachable, not only louder, and contact and reachability may be one fact seen twice (groups, not people)",
    "PT122": "The lab's predictions of sameness hold far more often than its predictions of difference — 12 of 17 against 8 of 27 over four runs — and nine of the ten sameness predictions that held by a test failing to reject held, against three of seven that needed an amount of agreement shown: 'alike' is what the lab's tests find when they cannot find anything (about the lab's evidence, not about decision-makers)",
    "PT123": "Along the vendor's deal-size key the door narrows: decision-makers in larger companies answer fewer channels — Twitter beyond correction, the phone and an outside colleague's referral before it, eight of eleven door items leaning toward 'never' — while the share of requests their staff screen out does not rise (groups, not people)",
}
WRITTEN_ONLY = {"PT08", "PT09", "PT14", "PT17", "PT20", "PT22", "PT25", "PT27", "PT33", "PT38", "PT40", "PT44", "PT46", "PT50", "PT56", "PT61", "PT66", "PT67", "PT71", "PT75", "PT86", "PT90", "PT93", "PT98", "PT104", "PT106", "PT111", "PT113", "PT119"}
TESTED_PRIOR = {("PT01", "L20261204-02"), ("PT02", "S10 IS04"), ("PT02", "V01 (12-03 review)"), ("PT02", "L20261204-05"), ("PT02", "L20261204-08"),
                ("PT02", "L20261205-01"), ("PT04", "L20261204-05"), ("PT05", "V01 (12-03 review)"), ("PT07", "V01 (12-03 review)"), ("PT07", "L20261204-01"),
                ("PT07", "L20261204-08"), ("PT10", "L20261204-08"), ("PT11", "V01 (12-03 review)"), ("PT14", "L20261205-06"),
                ("PT10", "L20261206-07"), ("PT13", "L20261206-07"), ("PT02", "L20261206-07"), ("PT07", "L20261206-02"), ("PT18", "L20261206-04"), ("PT18", "L20261206-07"),
                ("PT17", "L20261206-05"), ("PT17", "L20261206-06"), ("PT08", "L20261206-06"),
                ("PT03", "L20261207-03"), ("PT14", "L20261207-05"), ("PT20", "L20261207-04"),
                ("PT05", "L20261208-02"), ("PT21", "L20261208-01"),
                ("PT23", "L20261209-01"), ("PT23", "L20261208-02"), ("PT24", "L20261209-02"), ("PT02", "L20261209-06"),
                ("PT02", "L20261210-07"), ("PT02", "L20261210-03"), ("PT02", "L20261210-08"), ("PT02", "L20261210-09"), ("PT07", "L20261210-07"),
                ("PT07", "L20261210-09"), ("PT01", "L20261210-04"), ("PT26", "L20261210-01"), ("PT27", "L20261210-05"), ("PT28", "L20261210-03"),
                ("PT29", "L20261210-04"), ("PT25", "L20261210-06"), ("PT11", "L20261210-01"),
                # carried from 2026-12-11 (TESTED_TODAY of L20261211-10)
                ("PT29", "L20261211-01"), ("PT01", "L20261211-01"), ("PT11", "L20261211-02"), ("PT02", "L20261211-07"), ("PT30", "L20261211-08"),
                ("PT30", "L20261211-09"), ("PT32", "L20261211-04"), ("PT33", "L20261211-06"), ("PT05", "L20261211-04"),
                # carried from 2026-12-12 (TESTED_TODAY of L20261212-10)
                ("PT35", "L20261212-01"), ("PT36", "L20261212-02"), ("PT32", "L20261212-02"), ("PT10", "L20261212-03"),
                ("PT13", "L20261212-03"), ("PT37", "L20261212-04"), ("PT16", "L20261212-05"), ("PT02", "L20261212-05"), ("PT30", "L20261212-07"),
                ("PT07", "L20261212-07"), ("PT34", "L20261212-07"), ("PT38", "L20261212-08"), ("PT02", "L20261212-09"), ("PT07", "L20261212-09"),
                # carried from 2026-12-13 (TESTED_TODAY of L20261213-10)
                ("PT35", "L20261213-01"), ("PT36", "L20261213-02"), ("PT02", "L20261213-02"), ("PT02", "L20261213-03"), ("PT39", "L20261213-03"),
                ("PT01", "L20261213-04"), ("PT40", "L20261213-05"), ("PT09", "L20261213-05"), ("PT02", "L20261213-06"), ("PT07", "L20261213-06"),
                ("PT02", "L20261213-07"), ("PT07", "L20261213-07"), ("PT32", "L20261213-07"), ("PT41", "L20261213-08"), ("PT34", "L20261213-08"),
                ("PT02", "L20261213-09"), ("PT07", "L20261213-09"),
                # carried from 2026-12-14 (TESTED_TODAY of L20261214-09)
                ("PT42", "L20261214-01"), ("PT43", "L20261214-03"), ("PT12", "L20261214-04"), ("PT01", "L20261214-04"), ("PT29", "L20261214-04"),
                ("PT25", "L20261214-05"), ("PT20", "L20261214-05"), ("PT44", "L20261214-05"), ("PT44", "L20261214-07"), ("PT30", "L20261214-06"),
                ("PT34", "L20261214-06"), ("PT45", "L20261214-06"),
                # carried from 2026-12-15 (TESTED_TODAY of L20261215-10)
                ("PT48", "L20261215-01"), ("PT48", "L20261205-04"), ("PT42", "L20261215-01"), ("PT43", "L20261215-02"), ("PT10", "L20261215-02"),
                ("PT13", "L20261215-02"), ("PT49", "L20261215-03"), ("PT16", "L20261215-03"), ("PT42", "L20261215-03"), ("PT50", "L20261215-04"),
                ("PT33", "L20261215-04"), ("PT46", "L20261215-05"), ("PT51", "L20261215-06"), ("PT42", "L20261215-06"), ("PT45", "L20261215-07"),
                ("PT02", "L20261215-08"), ("PT11", "L20261215-08"), ("PT52", "L20261215-09"), ("PT07", "L20261215-09"), ("PT02", "L20261215-09"),
                ("PT32", "L20261215-09"),
                # carried from 2026-12-16 (TESTED_TODAY of L20261216-10)
                ("PT53", "L20261216-01"), ("PT32", "L20261216-01"), ("PT54", "L20261216-02"), ("PT32", "L20261216-02"), ("PT02", "L20261216-02"),
                ("PT53", "L20261216-02"), ("PT56", "L20261216-03"), ("PT17", "L20261216-03"), ("PT20", "L20261216-03"), ("PT50", "L20261216-03"),
                ("PT57", "L20261216-05"), ("PT02", "L20261216-05"), ("PT07", "L20261216-05"), ("PT58", "L20261216-06"), ("PT02", "L20261216-06"),
                ("PT59", "L20261216-09"),
                # carried from 2026-12-17 (TESTED_TODAY of L20261217-10)
                ("PT24", "L20261217-01"), ("PT18", "L20261217-02"), ("PT02", "L20261217-02"), ("PT57", "L20261217-02"), ("PT28", "L20261217-02"),
                ("PT02", "L20261217-04"), ("PT54", "L20261217-04"), ("PT62", "L20261217-05"), ("PT02", "L20261217-05"), ("PT07", "L20261217-05"),
                ("PT61", "L20261217-06"), ("PT10", "L20261217-08"), ("PT43", "L20261217-08"), ("PT55", "L20261217-08"), ("PT13", "L20261217-08"),
                ("PT62", "L20261217-09"), ("PT37", "L20261217-09"), ("PT04", "L20261217-09"),
                # carried from 2026-12-18 (TESTED_TODAY of L20261218-10)
                ("PT24", "L20261218-01"), ("PT64", "L20261218-01"), ("PT29", "L20261218-02"), ("PT65", "L20261218-02"),
                ("PT13", "L20261218-04"), ("PT58", "L20261218-04"), ("PT02", "L20261218-04"), ("PT35", "L20261218-06"), ("PT01", "L20261218-06"),
                ("PT07", "L20261218-07"), ("PT62", "L20261218-07"), ("PT65", "L20261218-07"), ("PT44", "L20261218-08"), ("PT67", "L20261218-08"),
                ("PT62", "L20261218-09"), ("PT43", "L20261218-09"),
                # carried from 2026-12-19 (TESTED_TODAY of L20261219-10)
                ("PT03", "L20261219-01"), ("PT68", "L20261219-01"), ("PT69", "L20261219-02"), ("PT07", "L20261219-02"), ("PT05", "L20261219-02"),
                ("PT70", "L20261219-03"), ("PT07", "L20261219-03"), ("PT02", "L20261219-03"), ("PT03", "L20261219-05"), ("PT68", "L20261219-05"),
                ("PT39", "L20261219-05"), ("PT35", "L20261219-06"), ("PT32", "L20261219-07"), ("PT62", "L20261219-07"), ("PT07", "L20261219-07"),
                ("PT69", "L20261219-07"), ("PT62", "L20261219-08"), ("PT39", "L20261219-08"), ("PT55", "L20261219-08"), ("PT72", "L20261219-09"),
                ("PT41", "L20261219-09"),
                # carried from 2026-12-20 (TESTED_TODAY of L20261220-10)
                ("PT73", "L20261220-01"), ("PT29", "L20261220-01"), ("PT70", "L20261220-01"), ("PT73", "L20261220-02"), ("PT70", "L20261220-02"),
                ("PT76", "L20261220-04"), ("PT62", "L20261220-04"), ("PT69", "L20261220-04"), ("PT11", "L20261220-05"), ("PT26", "L20261220-05"),
                ("PT31", "L20261220-05"), ("PT73", "L20261220-06"), ("PT70", "L20261220-06"), ("PT07", "L20261220-06"), ("PT74", "L20261220-07"),
                ("PT72", "L20261220-08"), ("PT77", "L20261220-09"), ("PT07", "L20261220-09"), ("PT39", "L20261220-09")}
TESTED_PRIOR |= {("PT73", "L20261221-01"), ("PT01", "L20261221-01"), ("PT78", "L20261221-02"), ("PT73", "L20261221-02"), ("PT77", "L20261221-06"),
                 ("PT07", "L20261221-06"), ("PT80", "L20261221-06"), ("PT43", "L20261221-07"), ("PT39", "L20261221-07"), ("PT81", "L20261221-07"),
                 ("PT59", "L20261221-09")}  # carried from 2026-12-21 (TESTED_TODAY of L20261221-10)

TESTED_PRIOR |= {("PT81", "L20261222-01"), ("PT05", "L20261222-02"), ("PT69", "L20261222-02"), ("PT23", "L20261222-04")}  # carried from 2026-12-22 (TESTED_TODAY of L20261222-10)

TESTED_PRIOR |= {("PT02", "L20261223-01"), ("PT04", "L20261223-01"), ("PT27", "L20261223-02"), ("PT20", "L20261223-02"), ("PT44", "L20261223-02"),
                 ("PT86", "L20261223-02"), ("PT02", "L20261223-05"), ("PT16", "L20261223-05"), ("PT02", "L20261223-06"), ("PT07", "L20261223-06"),
                 ("PT20", "L20261223-07"), ("PT44", "L20261223-07"), ("PT30", "L20261223-08"), ("PT34", "L20261223-08"), ("PT84", "L20261223-08")}  # carried from 2026-12-23 (TESTED_TODAY of L20261223-10)

TESTED_PRIOR |= {("PT88", "L20261224-01"), ("PT11", "L20261224-01"), ("PT02", "L20261224-02"), ("PT03", "L20261224-02"), ("PT54", "L20261224-03"),
                ("PT59", "L20261224-03"), ("PT21", "L20261224-03"), ("PT89", "L20261224-04"), ("PT07", "L20261224-04"), ("PT90", "L20261224-05"),
                ("PT14", "L20261224-05"), ("PT20", "L20261224-05"), ("PT25", "L20261224-05"), ("PT30", "L20261224-07"), ("PT92", "L20261224-08"),
                ("PT43", "L20261224-08"), ("PT39", "L20261224-08"), ("PT07", "L20261224-08"), ("PT93", "L20261224-09"), ("PT50", "L20261224-09"),
                ("PT33", "L20261224-09"), ("PT38", "L20261224-09")}  # carried from 2026-12-24 (TESTED_TODAY of L20261224-10)

TESTED_PRIOR |= {("PT39", "L20261225-01"), ("PT88", "L20261225-01"), ("PT02", "L20261225-02"), ("PT07", "L20261225-02"), ("PT62", "L20261225-03"),
                ("PT11", "L20261225-03"), ("PT94", "L20261225-03"), ("PT59", "L20261225-03"), ("PT29", "L20261225-04"), ("PT73", "L20261225-04"),
                ("PT01", "L20261225-04"), ("PT23", "L20261225-04"), ("PT36", "L20261225-04"), ("PT93", "L20261225-05"), ("PT77", "L20261225-06"),
                ("PT39", "L20261225-07"), ("PT43", "L20261225-07"), ("PT95", "L20261225-07"), ("PT59", "L20261225-08"), ("PT41", "L20261225-09")}  # carried from 2026-12-25 (TESTED_TODAY of L20261225-10)

TESTED_PRIOR |= {("PT95", "L20261226-01"), ("PT43", "L20261226-01"), ("PT96", "L20261226-01"), ("PT94", "L20261226-02"), ("PT11", "L20261226-03"),
                ("PT26", "L20261226-03"), ("PT62", "L20261226-03"), ("PT97", "L20261226-04"), ("PT29", "L20261226-04"), ("PT23", "L20261226-04"),
                ("PT73", "L20261226-04"), ("PT99", "L20261226-06"), ("PT92", "L20261226-06"), ("PT10", "L20261226-06"), ("PT62", "L20261226-07"),
                ("PT02", "L20261226-07"), ("PT100", "L20261226-08")}  # carried from 2026-12-26 (TESTED_TODAY of L20261226-10)

TESTED_PRIOR |= {("PT101", "L20261227-01"), ("PT29", "L20261227-01"), ("PT62", "L20261227-02"), ("PT81", "L20261227-02"), ("PT62", "L20261227-04"),
                ("PT104", "L20261227-05"), ("PT20", "L20261227-05"), ("PT44", "L20261227-05"), ("PT99", "L20261227-06"), ("PT92", "L20261227-06"),
                ("PT102", "L20261227-09"), ("PT99", "L20261227-09"), ("PT74", "L20261227-09"), ("PT35", "L20261227-09")}  # carried from 2026-12-27 (TESTED_TODAY of L20261227-10)

TESTED_PRIOR |= {("PT18", "L20261228-02"), ("PT13", "L20261228-02"), ("PT10", "L20261228-02"), ("PT62", "L20261228-02"), ("PT99", "L20261228-03"),
                ("PT106", "L20261228-04"), ("PT25", "L20261228-04"), ("PT17", "L20261228-04"), ("PT62", "L20261228-06"), ("PT35", "L20261228-07"),
                ("PT72", "L20261228-08")}  # carried from 2026-12-28 (TESTED_TODAY of L20261228-10)

TESTED_PRIOR |= {("PT62", "L20261229-01"), ("PT02", "L20261229-01"), ("PT109", "L20261229-02"), ("PT23", "L20261229-02"), ("PT73", "L20261229-02"),
                ("PT05", "L20261229-02"), ("PT21", "L20261229-02"), ("PT62", "L20261229-05"), ("PT99", "L20261229-07"), ("PT112", "L20261229-07"),
                ("PT62", "L20261229-08"), ("PT01", "L20261229-08"), ("PT13", "L20261229-09"), ("PT10", "L20261229-09"), ("PT79", "L20261229-09")}  # carried from 2026-12-29 (TESTED_TODAY of L20261229-10)

TESTED_PRIOR |= {("PT62", "L20261230-01"), ("PT02", "L20261230-01"), ("PT62", "L20261230-03"), ("PT62", "L20261230-04"),
                ("PT20", "L20261230-05"), ("PT104", "L20261230-05"), ("PT112", "L20261230-06"), ("PT115", "L20261230-06"), ("PT76", "L20261230-07"),
                ("PT62", "L20261230-08"), ("PT21", "L20261230-09"), ("PT117", "L20261230-09")}  # carried from 2026-12-30 (TESTED_TODAY of L20261230-10)

TESTED_PRIOR |= {("PT116", "L20261231-04"), ("PT81", "L20261231-04"), ("PT02", "L20261231-05"), ("PT07", "L20261231-05"),
                ("PT62", "L20261231-05"), ("PT114", "L20261231-05"), ("PT119", "L20261231-06"), ("PT24", "L20261231-03"), ("PT10", "L20261231-03")}  # carried from 2026-12-31 (TESTED_TODAY of L20261231-10)

TESTED_TODAY = {("PT121", "L20270101-01"), ("PT118", "L20270101-02"), ("PT122", "L20270101-06"), ("PT89", "L20270101-06"), ("PT28", "L20270101-07"),
                ("PT89", "L20270101-07"), ("PT78", "L20270101-08"), ("PT123", "L20270101-08"), ("PT62", "L20270101-08"), ("PT28", "L20270101-09")}


def summ(oid, folder=TD):
    s = pd.read_csv(lc.ROOT / f"{folder}{oid}_summary.csv", keep_default_na=False, dtype=str)
    return {r.metric: (r.value, r.note) for r in s.itertuples()}


def today_cells():
    C = []
    s = {i: summ(f"L20270101-{i:02d}") for i in range(1, 10)}
    # L01 — DS03 top box vs top two along contact, translated to the door (named in advance on 2026-12-31)
    C.append(("PT116", "L20270101-01", "CONTRASTS", "Q3; Q4", f"at the door the rule held (P1 {s[1]['p1_q3'][1].split(' — ')[1]}; P2 {s[1]['p2_q4'][1].split(' — ')[1]}) but the favourable half rises too, beyond BH: {s[1]['beyond_bh'][1]}"))
    C.append(("PT81", "L20270101-01", "CONTRASTS", "Q3; Q4", f"not at both ends at the door: {s[1]['bottom_box'][0]}"))
    C.append(("PT121", "L20270101-01", "SUPPORTS", "Q3", f"{s[1]['beyond_bh'][1]}; top two weekly-highest {s[1]['grids'][0].split('; ')[1].split(': ')[1]}"))
    # L02 — LM16 middle against ends, level (replication on the whole answer) and size (rotation named in advance on 2026-12-31)
    C.append(("PT118", "L20270101-02", "CONTRASTS", "Q4", f"tested on the whole answer the middle's door is direction only: {s[2]['p1_level_middle'][1].split(': ', 1)[1]}"))
    C.append(("PT118", "L20270101-02", "ROBUSTNESS", "Q4", f"no peak along company size (named in advance): {s[2]['p2_size_no_peak'][1].split(': ', 1)[1]}"))
    # L03 — QL02 centrality on the SERVQUAL layer (named in advance on 2026-12-31)
    C.append(("PT119", "L20270101-03", "ROBUSTNESS", "Q22–Q25", f"on the service lens reliability is named more than it is the centre of the best: {s[3]['p1_reliability_best'][1].split(': ', 1)[1]}"))
    # L04 — IS04 public sector on the purchase limit (named in advance on 2026-12-31)
    C.append(("PT107", "L20270101-04", "CONTRASTS", "Q20", f"translated to the purchase limit: {s[4]['p1_public_more_limits'][1].split(': ', 1)[1]}"))
    C.append(("PT16", "L20270101-04", "ROBUSTNESS", "Q20", f"keeps it back: {s[4]['keeps_back'][0]}"))
    # L05 — LM06 conditional intensity (top box among top two) along five ordered lines
    C.append(("PT116", "L20270101-05", "ROBUSTNESS", "Q3; Q4; Q8; Q9; Q10; Q12; Q13; Q16; Q19", f"favourable answers more emphatic along contact in direction: {s[5]['by_line'][0].split('; ')[3]} — the most of five lines"))
    C.append(("PT116", "L20270101-05", "CONTRASTS", "Q3; Q4; Q8; Q9; Q10; Q12; Q13; Q16; Q19", f"no conditional trend beyond BH on any line ({s[5]['beyond_bh'][0]}): {s[5]['p1_contact_most'][1].split(': ', 1)[1]}"))
    # L06 — LM44 prediction audit (cross-run)
    C.append(("PT122", "L20270101-06", "SUPPORTS", "(lab evidence)", f"{s[6]['p1_sameness_holds_more'][1].split(': ', 1)[1]}; {s[6]['sameness_by_test'][0]}"))
    C.append(("PT89", "L20270101-06", "SUPPORTS", "(lab evidence)", f"sameness predictions held by non-rejection, rarely by an amount shown: {s[6]['sameness_by_test'][0]}"))
    # L07 — IS03 + TOST, insiders on what differentiates (inversion rotated from the door)
    C.append(("PT28", "L20270101-07", "ROBUSTNESS", "Q13", f"on what differentiates no difference beyond BH: {s[7]['classes'][0]}; insiders lower in 2 of 9 (P1 {s[7]['p1_insiders_discount'][0]})"))
    C.append(("PT28", "L20270101-07", "CONTRASTS", "Q13", "'almost exactly' not shown where it matters: every reading shown alike within ten points is 'important at all' (near the ceiling); none of the nine 'a differentiator' readings"))
    C.append(("PT89", "L20270101-07", "ROBUSTNESS", "Q13", f"equivalence shown near the ceiling only: {s[7]['classes'][0]} (median 90% half-width {s[7]['ci_halfwidth'][0].split(' ')[1]})"))
    # L08 — LM43 Jonckheere–Terpstra along revenue, Baseline → Case
    C.append(("PT78", "L20270101-08", "ROBUSTNESS", "Q8", "along revenue (whole answer) salespeople arrive knowing their own company and products more often in larger companies: Q8_1 z +3.61 (BH 0.0078)"))
    C.append(("PT78", "L20270101-08", "MIRROR", "Q13", "valued side: larger companies more often call 'addresses not only their product, but my business problems' a differentiator (Q13_3 z +3.42, BH 0.0099) — shown beside, never subtracted"))
    C.append(("PT123", "L20270101-08", "SUPPORTS", "Q3; Q4", f"{s[8]['by_gate'][0].split('; ')[1]}; below 0.05: Q3_5 Twitter z −3.59 (BH 0.0078), Q3_1 phone z −2.10, Q4_2 outside referral z −2.03; Q5 screening {s[8]['p1_q5_rises'][0]} (z +0.94)"))
    C.append(("PT62", "L20270101-08", "ROBUSTNESS", "Q2; Q3; Q4; Q5; Q8; Q9; Q10; Q12; Q13; Q14; Q16; Q17; Q18; Q19", f"revenue moves {s[8]['beyond_bh'][0]} answers beyond BH; median |tau| {s[8]['median_abs_tau'][0]}"))
    # L09 — BY03 across the five sells-to groups, Q7 → Q15
    C.append(("PT28", "L20270101-09", "ROBUSTNESS", "Q7; Q15", f"door and exit alike along sells-to: beyond BH {s[9]['beyond_bh'][0]}; tau > 0 {s[9]['tau_positive'][0]}; P1 (the salesperson's craft discounted) {s[9]['p1_q7_7_exclusively_businesses'][0]}"))
    return C


def main():
    prev = lc.rd(INP + PREV_META)
    pats_prev = lc.rd(INP + "patterns.csv").set_index("pattern_id")
    new = pd.DataFrame(today_cells(), columns=["pattern_id", "output_id", "role", "questions", "evidence"])
    new["run"] = lc.RUN
    new["operation"] = new.output_id.map(lambda o: TODAY[o][0])
    new["line_of_demarcation"] = new.output_id.map(lambda o: TODAY[o][1])
    new["data_file"] = new.output_id.map(lambda o: TODAY[o][2])
    M = pd.concat([prev, new], ignore_index=True)
    lc.write_csv(M, f"{OID}_meta_matrix.csv")

    statements = {p: (pats_prev.loc[p, "statement_INFERRED"], pats_prev.loc[p, "first_seen"]) for p in pats_prev.index}
    statements.update({p: (s, lc.RUN) for p, s in NEW_PATTERNS.items()})
    tested = TESTED_PRIOR | TESTED_TODAY
    rows = []
    for pid, (stmt, first) in statements.items():
        m = M[M.pattern_id == pid]
        sup = m[m.role == "SUPPORTS"]
        vantages = {(r.operation, r.line_of_demarcation) for r in sup.itertuples()}
        qs = {q.strip() for r in sup.itertuples() for q in r.questions.split(";")}
        if (m.role == "WITHDRAWN").any():
            status, why = "withdrawn", "founding claim withdrawn at the 2026-12-03 review"
        elif len(sup) >= 2 and len(vantages) >= 2 and len(qs) >= 2:
            status, why = "emerging", f"{len(sup)} supporting outputs, {len(vantages)} vantages, {len(qs)} source questions"
        else:
            status = "candidate"
            why = (f"{len(sup)} supporting output(s), {len(vantages)} vantage(s), {len(qs)} source question(s)"
                   + ("; every supporting output reads the same written answers" if pid in WRITTEN_ONLY else ""))
        if pid == "PT23":
            why += "; assembled across runs on 2026-12-09 (one cell re-reads L20261208-02) — for Scott's eye"
        if pid in ("PT30", "PT34"):
            why += "; rests on one day's group maps (L20261211-08), read again by L20261212-07"
        if pid == "PT35":
            why += "; three CM04 outputs across groups: two on Q8 × Q13 (2026-12-12, -13) and, from 2026-12-18, Q11 × Q14 (valued beside received, mirrored: what is scarce is valued) — all ecological (R07); limited on 2026-12-19 at Case (Q12 × Q19: no correlation across groups) — for Scott's eye"
        if pid in ("PT41", "PT47"):
            why += "; a reading about the lab's own evidence, not about decision-makers"
        if pid == "PT43":
            why += "; rests on the same reconstructed counts as PT39 and PT13, read with each level as the focal group; the Access cell re-reads PT10's answers (Q3, Q4, Q6) — for Scott's eye"
        if pid == "PT48":
            why += "; assembled across runs on 2026-12-15 (one cell re-reads L20261205-04) — a reading about the publisher's tables, for Scott's eye"
        if pid == "PT42":
            why += "; the S6 cell holds below the top only (business C-level, 18, not compared), and Q20 contrasts (PT49)"
        if pid == "PT54":
            why += "; both supporting outputs are from one run (2026-12-16), a stratified test and a map of the same published cross groups — for Scott's eye"
        if pid == "PT57":
            why += "; assembled across runs on 2026-12-17 (one cell re-reads L20261215-09) — for Scott's eye"
        if pid == "PT59":
            why += "; a reading about the lab's own evidence, not about decision-makers (roles authored by the lab)"
        if pid == "PT60":
            why += "; structured beside written, joined by concept only — the price row has no structured item"
        if pid == "PT62":
            why += "; supported on 2026-12-17 (entropy, clustering on Q15) and 2026-12-18 (clustering on Q17, Q18); contrasted on 2026-12-18 by the Q1 map, on 2026-12-19 by the Q7 map on 2026-12-20 by the Q8 map and on 2026-12-21 by the Q12 map (segments do differ on what makes a vendor strategic, on why they take a meeting, on what salespeople arrive with and on what they make of vendor material); the 2026-12-19 clustering on Q12 and Q19 and the 2026-12-20 contact-frequency trends are robustness under the strict same-answers rule — for Scott's eye"
        if pid == "PT63":
            why += "; a reading about the lab's own evidence and the instrument's design, not about decision-makers"
        if pid == "PT68":
            why += "; both supporting outputs read Q12 on 2026-12-19 (Fréchet bounds and beta posteriors): one source question"
        if pid == "PT73":
            why += ("; Q8 (Fréchet bounds, 2026-12-20) and, translated to the agenda, Q14 (DS01, 2026-12-21); Q14 already supports PT01 (S10 IN01) — PT73 and PT01 now rest on the "
                    "same two questions: for Scott's eye (merge proposed)")
        if pid == "PT74":
            why += "; one output, two source questions read across groups (CM04, ecological, R07); limited on 2026-12-21: inside ordered lines (level, size, revenue) the two do not move together beyond chance"
        if pid == "PT75":
            why += "; term classes fixed before reading; the third-party reading of each hit authored after the concordance (INFERRED)"
        if pid == "PT76":
            why += "; one output over 70 measures (Cochran–Armitage, BH); the contact-frequency groups are three of the 39; limited on 2026-12-21: choosing the vendor who turned a vision into a path (Q16) rises with contact (DS03, Wilson rule, not a trend test)"
        if pid == "PT77":
            why += "; one output reading the IN02 cells of L20261213-09 as a matrix (NODF against a fixed-margins null)"
        if pid == "PT78":
            why += "; one output (Cochran–Armitage along size and revenue, BH); the same Q8 answers support PT73 — PT78 adds the direction along company size"
        if pid == "PT79":
            why += "; two interpretive lenses (EC01 on 2026-12-21, EC02 on 2026-12-22; R12): measured shares side by side, nothing joined within a person (R04)"
        if pid == "PT80":
            why += "; one output re-reading the IN02 cells of L20261213-09 by family (the same cells as PT77)"
        if pid == "PT81":
            why += ("; first two supporting outputs from one run (2026-12-21: a descriptive step on Q16 that clears the Wilson rule only just, and an axis of the Q12 map carried by the "
                    "weekly group — assembled after seeing both results)")
        if pid == "PT59":
            why += "; re-read on 2026-12-21 (LM22, cells through 2026-12-20): the direction holds beyond BH, but one identity cell now contrasts — 'never' becomes 'rarely'"
        if pid == "PT69":
            why += "; rests on Q7 only (BY02 and the CM03 map of the same answers)"
        if pid == "PT70":
            why += "; one output (IN02 by gate); the regions repeat the countries' answers"
        if pid == "PT71":
            why += "; word counts by exact token, no test; terms fixed before reading"
        if pid == "PT72":
            why += "; a reading about the lab's own evidence, not about decision-makers; re-read on 2026-12-20 with the cells through 2026-12-19 (robustness)"
        if pid == "PT64":
            why += "; rests on the same Q4 answers as PT24, read for the order of all four sources"
        if pid == "PT65":
            why += "; classes of the Q1 qualities authored before results (INFERRED); the Q1 map shows where segments lean toward the vendor's positioning"
        if pid == "PT66":
            why += "; word counts by exact token, no test; meanings read from concordance lines (INFERRED)"
        if pid == "PT67":
            why += "; one concept (L03) carries most of the network; links are not beyond the relabelled null either way"
        if pid == "PT79":
            why += ("; the 2026-12-22 cell reads access held back (Q5), not information — the lead was named on 2026-12-21 before results ('the decision-maker's other held-back resource'); "
                    "whether access belongs in the reading is for Scott's eye (cooling-off proposal applies)")
        if pid == "PT81":
            why += "; the 2026-12-22 consensus reading adds items beyond BH outside Q12 and Q16 (Q3_5, Q13_5, Q17, Q19_5)"
        if pid == "PT82":
            why += "; one output (Bayesian surprise is a weighting, not a test); S5 is the Target gate, so part of the reading sits at the door"
        if pid == "PT83":
            why += "; one output, no test (counts far below R15); S5 'Don't know' was a screen-out and is left out of the reading"
        if pid == "PT84":
            why += "; one output: Ward k = 3 (k = 4 robustness) per question, ARI per pair; contrasts PT45's distance decay"
        if pid == "PT85":
            why += "; a reading about the lab's own evidence, not about decision-makers; links by lexicon id only"
        if pid == "PT39":
            why += ("; the 2026-12-23 supporting cell is a correspondence map (CM01, descriptive null) whose level read-out was added after the first run; the Q10 and Q16 "
                    "answers already support PT13 (vice presidents least seen) — emergence assembled after seeing the map, for Scott's eye (cooling-off proposal applies); "
                    "contrasted the same day on the internal sale (L20261223-03)")
        if pid == "PT86":
            why += "; one output on lexicon codes (MK02, worst-case bound); codes INFERRED; L25 is partly built into the person questions (Q24, Q25 ask who the primary contact is)"
        if pid == "PT87":
            why += "; one output (EC03 lens, shares only); the same Q15 answers read for vice presidents on 2026-12-22 (L20261222-05, robustness of PT80); vice president n 42"
        if pid == "PT84":
            why += "; contrasted on 2026-12-23: distances between groups are alike across most question pairs (Mantel, restricted null) — structure partly built in by overlapping groups and complements"
        if pid == "PT88":
            why += "; one output (IS03 and LM16, BH, fixed in advance): a null read as 'no difference shown' — L20261224-04 shows such nulls rarely amount to equivalence"
        if pid == "PT89":
            why += "; a reading about the lab's own evidence and the published bases, not about decision-makers; TOST margin ±0.10 fixed in advance"
        if pid == "PT90":
            why += "; one output on means–end codes (MK02, worst-case bound); codes INFERRED; the same layer was read by frame on 2026-12-07 (L20261207-05, robustness of PT14)"
        if pid == "PT91":
            why += "; one output (BY02 posteriors, no correction across 27 comparisons); the S5 answers already support PT42; business vice presidents n 30"
        if pid == "PT92":
            why += "; one output (product order, restricted permutation null); the orientation of the five indicators is INFERRED; the same answers support PT43, PT39 and PT07"
        if pid == "PT93":
            why += "; one output on gate codes (NS03, within-question permutation null, BH); codes INFERRED; one link (Q21 × Q22) beyond correction"
        if pid == "PT02":
            why += "; limited on 2026-12-24 (L20261224-04): no Agree–Case comparison is shown equivalent within ten points — 'largely the same' reads as 'not shown different'"
        if pid == "PT84":
            why += "; contrasted again on 2026-12-24: the shared distances survive with complements and nested groups removed (median r 0.23 → 0.20)"
        if pid == "PT94":
            why += "; one output; rests on a binary reading added after the first run (R15 left the three-answer tables mostly unreported) and on one item (Q13_3) beyond BH on the revenue line — exploratory, for Scott's eye"
        if pid == "PT95":
            why += "; one output (specification curve, 42 readings × comparators; BH within focal level, none beyond); no joint test (R04); the same answers support PT39 and PT43"
        if pid == "PT89":
            why += "; contrasted on 2026-12-25 (L20261225-02): read with Bayes factors instead of a margin, about six in ten comparisons show moderate evidence for one common share under a uniform prior (seven in ten under Jeffreys), strong evidence in 24 — 'silence' holds for strong evidence and for the ten-point margin, not for every way of asking"
        if pid == "PT92":
            why += "; contrasted on 2026-12-25 (L20261225-06): with the door indicators added the order collapses to chance (8 of 741 comparable), and the door order alone is not beyond chance"
        if pid == "PT41":
            why += "; re-read on 2026-12-25 (NS02, readings through 2026-12-24): the two worlds hold (structured | written); among the structured questions the joins now lean slightly to the gates (exploratory)"
        if pid == "PT39":
            why += "; 2026-12-25: at the meeting too (Q8, 7 of 7 lower, direction only) and in 37 of 42 readings of the specification curve (none beyond BH)"
        if pid == "PT96":
            why += "; one output (specification curve inside function, BH within focal level: IT C-level better beyond BH, IT directors worse beyond BH in 2 of 126); the same answers support PT39, PT43 and PT95 — sibling patterns, for Scott's eye; business C-level (18) and IT vice presidents (12) not compared"
        if pid == "PT97":
            why += "; one output (worst-case bound inside each question); the classes rest on which items the asymmetry lexicon cites (INFERRED, authored in P1.S10a), not on a test; 'unnamed' mixes the vendor's side (Q8_1) and the customer's (Q11_3, Q13_2)"
        if pid == "PT98":
            why += "; one output on 76 'please specify' answers (39 codable), no test; codes INFERRED (Phase 5); stem citations counted as offered after the first run"
        if pid == "PT99":
            why += "; one output (product order, restricted permutation null); the agreement with the later order was added after the first run (the fixed door × later reading left one pair comparable) — exploratory, for Scott's eye; the same Q3 answers support PT10 and PT58, the later answers PT92"
        if pid == "PT100":
            why += "; a reading about the lab's own evidence and the instrument's design, not about decision-makers (curveball null, BH)"
        if pid == "PT95":
            why += "; 2026-12-26: rotated into each function the middle holds in 4 of 6 predictions — business vice presidents and IT directors worse, business managers and IT C-level better; business directors and IT managers not (PT96)"
        if pid == "PT94":
            why += "; 2026-12-26: with the reading fixed in advance the business problem in the room rises along revenue beyond BH and along employees before correction (primary p 0.011, BH 0.10); robustness on the same Q13 answers, so status unchanged"
        if pid == "PT77":
            why += "; contrasted on 2026-12-26 (L20261226-06, exploratory): read by channel, the groups above at the door are the groups above from the meeting to the case"
        if pid == "PT62":
            why += "; 2026-12-26: three more readings that segments answer as the average does (compositions, rankings, typical answers), one exception along revenue (Q13_3)"
        if pid == "PT97":
            why += "; contrasted on 2026-12-27 (L20261227-01): at Baseline and Access the vendor names the top items (value proposition; intent / in-market) — the silence begins at the meeting (PT101)"
        if pid == "PT101":
            why += "; both supporting outputs from one run (2026-12-27): a worst-case-bound reading on Q1, Q7, Q19 and a stratified permutation over every ranked question (overall S cancels, p 0.71; the 39-of-39 split is descriptive) — same-run emergence, cooling-off proposal applies; the meeting answers (Q8, Q11, Q13) also support PT97 — sibling patterns, for Scott's eye; lexicon citations INFERRED"
        if pid == "PT102":
            why += "; one output (CM04 across groups, ecological, restricted null, BH): describes groups, not people (R07); communities follow neither gate nor side (ARI near 0)"
        if pid == "PT103":
            why += "; one output, descriptive only (stage groups overlap, R06: no test); 'outside' groups derived within one item; medians about +0.02; involvement in more stages may explain part of it"
        if pid == "PT104":
            why += "; one output on behaviour codes (QL02, within-person swap null, BH within pair); codes INFERRED; the same layer was read by frame on 2026-12-03 and 2026-12-12 (PT20, PT44)"
        if pid == "PT105":
            why += "; a reading about the lab's own evidence, not about decision-makers (runs as sampling units; patterns authored by the lab)"
        if pid == "PT99":
            why += "; 2026-12-27: with the reading fixed in advance the channels order agrees with the later order beyond BH (44 of 47 pairs), and so does a second door indicator, appointments accepted (Q6) — the later answers are the same as on 2026-12-26; emergence rests on the new door indicator, for Scott's eye"
        if pid == "PT77":
            why += "; contrasted again on 2026-12-27 with the reading fixed in advance (L20261227-06): by channel and by appointments accepted, the groups above at the door are above later"
        if pid == "PT76":
            why += "; limited on 2026-12-27 (L20261227-02): read on the whole four-point scale, follow-ons (Q10) and the vision-led vendor (Q16) shift up with contact before correction (BH 0.06–0.09)"
        if pid == "PT43":
            why += "; 2026-12-27: C-level material carries the case (Q18 composition), but C-level do not more often choose the vision-led vendor (Q16, proportional odds down, linear fit rejected)"
        if pid == "PT62":
            why += "; 2026-12-27: four more readings that segments answer as the average does (proportional odds, compositions, attention ranks, valued answers isolated in the co-movement network)"
        if pid == "PT106":
            why += "; one output on SERVQUAL codes (MK03, within-person swap null, BH across 12): assurance beyond BH for the team only; empathy in the worst is direction only; codes INFERRED; the same written answers support PT20, PT25, PT44, PT104"
        if pid == "PT107":
            why += "; one output (BY03, DerSimonian–Laird, no industry beyond BH); public sector n 26, at the minimum group size; groups, not people (R07) — for Scott's eye"
        if pid == "PT108":
            why += "; one output (Lorenz on Q6, multinomial bootstrap; with and without the single answer of 80, named in advance); the same Q6 answers support PT19, PT10 and PT13 — a sibling of PT19, for Scott's eye"
        if pid == "PT99":
            why += "; contrasted on 2026-12-28 (L20261228-03): the replication named in advance on two doors the pattern had not read failed — neither referrals (Q4) nor screening (Q5) orders the groups as the later answers do (0 of 12 readings beyond BH)"
        if pid == "PT35":
            why += "; 2026-12-28: replication named in advance (CM04, received ↔ valued on the same words): all three pairs negative, none beyond BH (identical wording r −0.30, BH 0.058); the role pair does not move"
        if pid == "PT62":
            why += "; 2026-12-28: three more 'alike' readings (decision stages valued, industries received, the purchase limit) and one limit: spend with strategic providers along contact and screening along level shift beyond BH (LM35)"
        if pid == "PT72":
            why += "; re-read on 2026-12-28 (LM25, through 2026-12-27): families still beyond the null (12), but only partly the families of 2026-12-20 (ARI 0.39)"
        if pid == "PT103":
            why += "; mirrored on 2026-12-28 (L20261228-01): on the valued side no stage departs from those outside it — the signer least of all (median 3.5 points)"
        if pid == "PT18":
            why += "; 2026-12-28: fixed in advance and read on the whole scale (LM35), spend with strategic providers rises with contact beyond BH — robustness on the same Q2 answers"
        if pid == "PT107":
            why += "; 2026-12-29 (L20261229-01, replication named in advance, translated to the door): the prediction held narrowly — public sector harder to reach in 5 of 9 readings with spread beyond sampling, none beyond BH; the strong form ('every reading') does not carry to the door and the public sector's raw shares sit near the mean (10 of 22 on the easier side) — emergence rests on a narrow, uncorrected reading: for Scott's eye (cooling-off proposal applies)"
        if pid == "PT109":
            why += "; one output (LM38 rank confidence sets, Holm, worst-case bound for same-people shares, new method candidate); a reading about how far the answers settle an order; the last places re-read answers behind PT23"
        if pid == "PT110":
            why += "; one output (LM07, between-group part of the size bias only; within-group association unknown, R04); predictions P1 and P2 fixed in advance both failed — the move runs along region, not contact frequency; the same Q6 answers support PT19, PT108"
        if pid == "PT111":
            why += "; one output (LM37 configural frequency analysis, new method candidate): no type beyond BH across 40 — the reading rests on one configuration before correction (assurance named in all three, 11 vs 4.1) and on the absence of the coherent win/loss case; codes INFERRED"
        if pid == "PT112":
            why += "; one output (LM30, restricted null, BH across 13), the split fixed in advance on 2026-12-28 — S1 and S2 held, S3 (the doors disagree) did not; rests on the answers behind PT99 and its failed replication — a sibling of PT99, for Scott's eye"
        if pid == "PT106":
            why += "; contrasted on 2026-12-29 (L20261229-06): with the abstract answer and the worst in view, 'assurance credited only' is not a type (24 vs 29.1)"
        if pid == "PT08":
            why += "; contrasted on 2026-12-29 (L20261229-06): 'said only' is not a type in any service dimension; for assurance it is rarer than chance before correction"
        if pid == "PT04":
            why += "; limited on 2026-12-29: the two leading reasons a purchase was pulled back are the vendor's side (another vendor, value not envisioned; L20261229-02) and one internal reason differs by region (North America more often could not get others on board; L20261229-04, about chance level)"
        if pid == "PT07":
            why += "; 2026-12-29: region moves the calendar's picture most (L20261229-03, robustness); on the map of screening the levels spread further than the countries (L20261229-09, contrast)"
        if pid == "PT62":
            why += "; 2026-12-29: six more 'alike' readings (industries at the door, the calendar's picture, loss reasons, the case, agenda types) and one limit: segments differ on screening beyond the subsample null (L20261229-09)"
        if pid == "PT99":
            why += "; 2026-12-29 (L20261229-07): with the split fixed in advance, the decision-maker's doors order the groups as the later answers do (43 of 44 pairs, BH) — robustness on the same Q3 and Q6 answers; see PT112"
        if pid == "PT107":
            why += "; 2026-12-30 (L20261230-01, replication named in advance at a third gate, Baseline): the prediction held narrowly again — public sector below the mean in 3 of 4 readings with spread beyond sampling, none beyond BH (the clearest: spending more with strategic providers, public 0.50 raw against a mean of 0.79); vendor material carries the case less for the public sector (Q18, before correction, robustness) — three gates now, all on narrow uncorrected readings: for Scott's eye"
        if pid == "PT111":
            why += "; 2026-12-30: rotated to behaviours (CFA, direction only: knowing the business named in all three 6 vs 3.6) and to best → worst rules (diagonal median lift 1.91 vs 1.09, none beyond BH) — robustness on the same written answers, so status unchanged"
        if pid == "PT113":
            why += "; one output (LM37 margins on behaviour codes, descriptive shares of the same 119 people); codes INFERRED; the same written answers support PT20, PT104 and PT08 — a sibling reading for Scott's eye"
        if pid == "PT114":
            why += "; one output (LM39 van der Eijk agreement, new method candidate): describes the shape of each answer inside all 319, not a group difference; bootstrap intervals are wide at the low end (Q5 0.25–0.49)"
        if pid == "PT115":
            why += "; one output (CM04 across groups, restricted null, BH across 24 — one negative pair beyond BH, superior × email); describes groups, not people (R07); named in advance from PT112, prediction held only at its boundary (5 of 24)"
        if pid == "PT116":
            why += "; one output (DC02, Cochran–Armitage, nothing beyond BH; one item before correction); the direction holds on the top box only (five of five against the monthly group, four of five against the quarterly) — a response-style reading (SM05 family), for Scott's eye"
        if pid == "PT117":
            why += "; one output (DS03 with Kendall tau-b and the worst-case bound); a reading about how far the vendor's favourable summary keeps the decision-maker's order; group-level orders vary more (Q12, Q19 medians 0.64, 0.20)"
        if pid == "PT20":
            why += "; 2026-12-30: inside the same person (exact McNemar, BH) six of ten behaviours shift between best and worst — putting the sale first 4:36, continuity 26:2, solving the problem 23:2 — robustness on the same written answers"
        if pid == "PT99":
            why += "; contrasted on 2026-12-30 (L20261230-06): across groups a superior's referral runs against the direct channels (median ρ −0.29; email −0.46 beyond BH) while a subordinate's runs with them (+0.46) — one trait for channels, not for referrals"
        if pid == "PT21":
            why += "; 2026-12-30: the plan is the one grid whose leader changes with the cut (DS03, robustness), but measurement is not first in the quarterly contact group (process map 0.39 vs 0.37, not robust; contrast)"
        if pid == "PT04":
            why += "; contrasted on 2026-12-30 (L20261230-08): the main line between the kinds of decision-maker runs from 'a different vendor' to 'too risky', not between the vendor's side and the inside, and it is not beyond sampling (p 0.07)"
        if pid == "PT62":
            why += "; 2026-12-30: five more 'alike' readings (industries at Baseline, vendor material as a composition, the shape of 48 answers in 39 groups — no cell beyond BH, fewer than chance before correction — the plan along contact, the reasons for pulling back)"
        if pid == "PT02":
            why += "; 2026-12-30: industries spread beyond sampling in 4 of 12 Baseline readings (door 9 of 22; room 16 of 42) — robustness; agreement inside all 319 is lowest on screening but not lowest at Access by gate median (contrast, a different question)"
        if pid == "PT107":
            why += "; 2026-12-31 (L20261231-01, pooled test named on 2026-12-30): across the 29 readings with spread, lower in 24 (the room 16 of 16), but with the dependence respected the pooled p is 0.67 (Vovk–Wang, the fixed decision) — not shown beyond chance when pooled; Bonferroni across 29 gives 0.016, carried by one reading (spending more with strategic providers); Fisher 0.0001 and the sign test 0.0003 assume independent readings and are not the decision — for Scott's eye"
        if pid == "PT113":
            why += "; contrasted on 2026-12-31 (L20261231-02, rotation named in advance): across five coding layers the abstract answer is nearer the best in one (behaviours, not beyond BH) and nearer the worst on SERVQUAL (Δ −0.17) — the reading holds for the leading behaviours' margins only"
        if pid == "PT115":
            why += "; contrasted on 2026-12-31 (L20261231-03, named in advance): along level the superior's referral is an inverted U (manager 0.39, director 0.51, vice president 0.52, C-level 0.40), not the lower levels' door — see PT118"
        if pid == "PT116":
            why += "; 2026-12-31: translated to the meeting and the material (L20261231-04, named in advance: top box weekly-highest on 5 of 7 and 8 of 9 items against 1 and 2 at the top two; three top-box trends beyond BH, two by the exact test under R15) and rotated to four several-answer questions (L20261231-08: no settled reversal; breadth higher in 4 of 4, none beyond the worst-case bound)"
        if pid == "PT118":
            why += "; one output (LM06 along the combined level line, named in advance as PT115's lead; the Q4_4 curvature is read from shares, departure from trend not tested beyond BH); the same Q4 answers support PT24"
        if pid == "PT119":
            why += "; one output (QL02 read by centrality, exact Poisson-binomial null, BH across 29): 'centre' is the Phase 5 primary code, a coder's judgement (INFERRED) — if coders listed outcomes after the behaviour that produced them, part of the reading is a coding convention; for Scott's eye"
        if pid == "PT120":
            why += "; one output (LM42 Kaplan–Meier, new method candidate; log-rank p 0.02 on looks, 0.01 on days — approximate, patterns share cells); a reading about the lab's own evidence, not about decision-makers; a sibling of PT105"
        if pid == "PT62":
            why += "; 2026-12-31: at most 7.6% of the spread of the six least-agreed answers lies between segments (92% of cells under 5%), but 18 of 66 item × dimension cells exceed sampling after correction — screening and the two least-used channels by level and geography (L20261231-05)"
        if pid == "PT28":
            why += "; 2026-12-31 (L20261231-09, inverted to the door): no difference beyond BH on 17 readings, but equivalence within ten points shown on only 4 (two near zero, two matched) — 'almost exactly' is not shown"
        if pid == "PT20":
            why += "; limited on 2026-12-31 (L20261231-06): solving the problem is named in the best but is seldom its centre (4 vs 12.8, BH)"
        if pid == "PT104":
            why += "; limited on 2026-12-31 (L20261231-06): putting the sale first is the centre of the worst at about the chance rate (15 vs 13.8)"
        if pid == "PT116":
            why += "; 2027-01-01: translated to the door (L20270101-01, named in advance): the count rule held (top box weekly-highest 6 of 6 and 3 of 4 against 5 and 2), but on the channels the favourable half rises too (LinkedIn, Twitter beyond BH) — at the door the most-met customer is more reachable, not only louder (PT121); read as a group-level response style on 43 items and five lines (L20270101-05) the favourable answers get more emphatic along contact in 35 of 43, more than along any other line, but in none beyond BH"
        if pid == "PT81":
            why += "; contrasted on 2027-01-01 (L20270101-01): at the door the weekly group is not at both ends — 'never' is highest for it on 2 of 6 channels and 2 of 4 referrals"
        if pid == "PT118":
            why += "; contrasted on 2027-01-01 (L20270101-02): tested on the whole answer the middle (directors and vice presidents) is above the ends in direction only (delta +0.10, Brunner–Munzel p 0.09, BH 0.72; departure from a linear trend p 0.13); along company size no peak (named in advance; delta −0.02, p 0.72)"
        if pid == "PT119":
            why += "; 2027-01-01 (L20270101-03, named in advance): on the SERVQUAL lens reliability is the centre of 3 of the 9 multi-dimension best accounts that name it against 4.3 expected (ratio 0.69, not beyond BH) — robustness, direction only"
        if pid == "PT107":
            why += "; contrasted on 2027-01-01 (L20270101-04, named in advance): the budget line does not extend to the purchase limit — public sector 0.54 with a limit against 0.52 in the other five industries (one-sided Fisher p 0.51)"
        if pid == "PT16":
            why += "; 2027-01-01: in the public sector 13 of the 14 with a limit keep it back (others 0.85) — robustness"
        if pid == "PT121":
            why += "; one output (DS03 along contact, BH across 20, exact trend test where R15 applies); those who meet salespeople weekly may be the ones who answer them — reverse direction not excluded"
        if pid == "PT122":
            why += "; one output (LM44, new method candidate; Fisher p 0.013 on 44 verdict rows that share runs and data — descriptive); kinds authored after the rows were seen; a reading about the lab's own evidence, not about decision-makers"
        if pid == "PT89":
            why += "; 2027-01-01: supported from a second vantage — the lab's own prediction record (L20270101-06): sameness predictions held by non-rejection 9 of 10, by an amount of agreement shown 3 of 7; and on what differentiates (L20270101-07) equivalence is shown only near the ceiling; emerging by the fixed rule, but the second supporting source is the lab's own record, not decision-makers — for Scott's eye"
        if pid == "PT123":
            why += "; one output (LM43 Jonckheere–Terpstra, new method candidate; BH across 48 items); one door item beyond BH; the bands below n = 25 (under $750 million) not tested"
        if pid == "PT78":
            why += "; 2027-01-01 (L20270101-08): along revenue on the whole answer Q8_1 rises beyond BH (robustness); on the valued side, larger companies more often call addressing their business problems a differentiator (Q13_3, BH; mirror, not counted)"
        if pid == "PT28":
            why += "; 2027-01-01: on what differentiates (L20270101-07) and on why a meeting is taken or a purchase pulled back (L20270101-09) no difference beyond BH — robustness; but none of the nine differentiator readings is shown alike within ten points (contrast)"
        if pid == "PT62":
            why += "; 2027-01-01: along revenue 3 of 48 answers move beyond BH (median |tau| 0.038; L20270101-08) — robustness"
        runs = [r for r in m.run if r[:2] == "20"]
        prev_status = pats_prev.loc[pid, "status"] if pid in pats_prev.index else "new"
        has_test = any((pid, o) in tested for o in m[m.role.isin(["SUPPORTS", "ROBUSTNESS"])].output_id)
        rows.append({"pattern_id": pid, "statement_INFERRED": stmt, "status": status, "status_reason": why, "status_previous": prev_status,
                     "tested_INFERRED": "yes" if has_test else "direction only",
                     "output_ids_supporting": "; ".join(sup.output_id), "output_ids_robustness": "; ".join(m[m.role == "ROBUSTNESS"].output_id),
                     "output_ids_contrasting": "; ".join(m[m.role == "CONTRASTS"].output_id), "output_ids_colour": "; ".join(m[m.role == "COLOUR"].output_id),
                     "output_ids_mirror": "; ".join(m[m.role == "MIRROR"].output_id),
                     "lines_vantages_holding": " | ".join(f"{op}: {ln}" for op, ln in sorted(vantages)),
                     "source_questions": "; ".join(sorted(qs)), "first_seen": first, "last_seen": max(runs) if runs else first,
                     "new_cells_today": int((m.run == lc.RUN).sum())})
    P = pd.DataFrame(rows)
    P.to_csv(lc.ROOT / "exploration/lab/patterns.csv", index=False, lineterminator="\n")
    changed = P[(P.status != P.status_previous)]
    em = P[P.status == "emerging"]
    lc.write_summary(OID, [
        ["patterns", len(P), ""],
        ["emerging", len(em), "; ".join(em.pattern_id)],
        ["candidate", int((P.status == "candidate").sum()), "; ".join(P[P.status == "candidate"].pattern_id)],
        ["withdrawn", int((P.status == "withdrawn").sum()), "; ".join(P[P.status == "withdrawn"].pattern_id)],
        ["status_changes", len(changed), "; ".join(f"{r.pattern_id} {r.status_previous} → {r.status}" for r in changed.itertuples()) or "none"],
        ["emerging_direction_only", int((em.tested_INFERRED == "direction only").sum()), "; ".join(em[em.tested_INFERRED == "direction only"].pattern_id) or "none"],
        ["cells_total", len(M), "; ".join(f"{k} {v}" for k, v in M.role.value_counts().items())],
        ["cells_today", len(new), "; ".join(f"{k} {v}" for k, v in new.role.value_counts().items())],
        ["patterns_touched_today", new.pattern_id.nunique(), "; ".join(sorted(new.pattern_id.unique()))],
        ["contrasts_today", int((new.role == "CONTRASTS").sum()), "; ".join(f"{r.pattern_id} ({r.output_id})" for r in new[new.role == "CONTRASTS"].itertuples())],
        ["outputs", M.output_id.nunique(), f"across: {', '.join(sorted(M.run.unique()))}"],
    ])

    # ---- visual: patterns × outputs, one glyph per cell (letters, not colour alone)
    lc.setup_plot()
    runs = ["P6.S10", "Phase 5", "2026-12-03", "2026-12-04", "2026-12-05", "2026-12-06", "2026-12-07", "2026-12-08", "2026-12-09", "2026-12-10", "2026-12-11", "2026-12-12", "2026-12-13", "2026-12-14", "2026-12-15", "2026-12-16", "2026-12-17", "2026-12-18", "2026-12-19", "2026-12-20", "2026-12-21", "2026-12-22", "2026-12-23", "2026-12-24", "2026-12-25", "2026-12-26", "2026-12-27", "2026-12-28", "2026-12-29", "2026-12-30", "2026-12-31", lc.RUN]
    cols = []
    for rn in runs:
        cols += [c for c in sorted(M[M.run == rn].output_id.unique()) if c not in cols]
    fig, ax = plt.subplots(figsize=(max(47, 8 + 0.16 * len(cols)), max(27, 1.5 + 0.235 * len(P))))
    sty = {"SUPPORTS": ("S", lc.C1, "white"), "ROBUSTNESS": ("R", "#9ecae1", lc.INK), "COLOUR": ("c", "#f0f0f0", lc.INK), "MIRROR": ("M", "#c7e9c0", lc.INK),
           "CONTRASTS": ("×", "#fdd0a2", lc.INK), "WITHDRAWN": ("W", "#bdbdbd", lc.INK)}
    for yi, r in enumerate(P.itertuples()):
        for xi, o in enumerate(cols):
            m = M[(M.pattern_id == r.pattern_id) & (M.output_id == o)]
            for k, cell in enumerate(m.itertuples()):
                ch, fc, tc = sty[cell.role]
                w = 1 / len(m)
                ax.add_patch(plt.Rectangle((xi - 0.45 + k * 0.9 * w, yi - 0.4), 0.9 * w, 0.8, color=fc, ec=lc.MUTED, lw=0.4))
                ax.text(xi - 0.45 + (k + 0.5) * 0.9 * w, yi, ch, ha="center", va="center", fontsize=7, color=tc, fontweight="bold")
        tag = r.status.upper() + ("" if r.status == r.status_previous else f" (was {r.status_previous})") + (" · direction only" if r.tested_INFERRED != "yes" and r.status != "withdrawn" else "")
        ax.text(len(cols) - 0.2, yi, tag, va="center", fontsize=7.6, fontweight="bold" if r.status == "emerging" else "normal",
                color=lc.INK if r.status != "withdrawn" else lc.MUTED)
    first_run = {c: M[M.output_id == c].run.iloc[0] for c in cols}
    x0 = -0.5
    for rn in runs:
        k = sum(1 for c in cols if first_run[c] == rn)
        if k:
            ax.text(x0 + k / 2, len(P) + 0.05, rn if rn != lc.RUN else f"today ({rn})", ha="center", va="top", fontsize=7.5, color=lc.MUTED)
            x0 += k
            ax.axvline(x0, color=lc.INK, lw=0.5, ls=":")
    ax.set_xlim(-0.6, len(cols) + 3.6)
    ax.set_ylim(len(P) + 0.3, -0.6)
    ax.set_xticks(range(len(cols)))
    ax.set_xticklabels(cols, rotation=55, ha="left", rotation_mode="anchor", fontsize=6.4)
    ax.xaxis.tick_top()
    ax.set_yticks(range(len(P)))
    ax.set_yticklabels([f"{r.pattern_id} · {lc.short(r.statement_INFERRED, 62)}" for r in P.itertuples()], fontsize=7.4)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.tick_params(length=0)
    ax.set_title(f"Patterns × outputs after thirty runs: {len(em)} of {len(P)} readings recur from another vantage on other questions (emerging)", loc="left", fontsize=10.5, pad=80)
    fig.text(0.01, 0.025, "S supports (own data)   R robustness (same answers, another view)   M mirror (valued side; not counted)   c colour (written beside structured; never counts)   "
             "× contrasts / limits (signal)   W withdrawn at review   · 'direction only': no supporting or robustness cell rests on a corrected test or worst-case bound (INFERRED)",
             fontsize=8)
    lc.footer(fig, f"{OID} · LM04 conceptually ordered meta-matrix (Miles, Huberman & Saldaña 2014) — method candidate, status rule unchanged from 2026-12-04 · earlier cells "
              f"read unchanged from inputs/from_2026-12-31/ · every cell's evidence is in outputs/{OID}_meta_matrix.csv · statements INFERRED", y=0.008)
    lc.save(fig, f"{OID}_meta_matrix.svg")
    print(P[["pattern_id", "status", "status_previous", "tested_INFERRED", "status_reason"]].to_string())


if __name__ == "__main__":
    main()
