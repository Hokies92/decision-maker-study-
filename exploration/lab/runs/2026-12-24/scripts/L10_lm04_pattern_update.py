#!/usr/bin/env python3
"""L20261224-10 — LM04 conceptually ordered meta-matrix, updated: which readings now recur from another vantage point, on other
questions, after today's analyses — and which met a contrast?

Method: LM04 (method candidate, exploration/lab/method_candidates.csv), unchanged since 2026-12-04 so that status is comparable
across runs (Miles, Huberman & Saldaña 2014, ch. 7–8). Carried from L20261223-10 (commit 8d21293) with today's cells. Patterns are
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
Earlier cells are read unchanged from inputs/from_2026-12-23/L20261223-10_meta_matrix.csv (source commit in inputs/inputs_manifest.csv).
Today (INFERRED): six new patterns (PT88–PT93); roles of every new cell are authored below with the evidence read from today's summary
files. Statements are INFERRED.
Writes outputs/L20261224-10_meta_matrix.csv, outputs/L20261224-10_meta_matrix.svg, outputs/L20261224-10_summary.csv and
exploration/lab/patterns.csv.
Usage: python3 -I exploration/lab/runs/2026-12-24/scripts/L10_lm04_pattern_update.py  (after L01–L09)
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261224-10"
INP = "exploration/lab/runs/2026-12-24/inputs/from_2026-12-23/"
TD = "exploration/lab/runs/2026-12-24/outputs/"
PREV_META = "L20261223-10_meta_matrix.csv"
_A = pd.read_csv(lc.RUNDIR / "analyses.csv", keep_default_na=False)
TODAY = {r.output_id: (r.operation, r.line_of_demarcation, r.outputs.split("; ")[0]) for r in _A.itertuples() if r.output_id.startswith("L") and r.output_id != OID and r.lane in ("analytical", "holistic")}
NEW_PATTERNS = {
    "PT88": "Vice presidents want the meeting every level wants: no item of what makes a meeting valuable (Q11) or what is important and a differentiator (Q13) separates them from the other levels after correction, and they put the items in much the same order — the worse experience PT39 reads is received, not wanted differently",
    "PT89": "The lab's readings of sameness are readings of silence: at a ten-point margin the published group sizes show almost no pair of kinds of decision-maker to answer alike (21 of 3,705 comparisons after correction, none from Agree to Case) and few to answer differently (14); for 99 in 100 comparisons the data cannot tell",
    "PT90": "The best contact is remembered for what they did for the decision-maker, the worst for what they were like: about a third of best-contact answers climb from attribute to consequence or value, against one in twenty worst-contact answers; for sales teams the gap does not separate",
    "PT91": "Vice presidents sit with the C-level on the budget and with directors on the choice and the signature: about nine in ten set or manage budgets, clearly more than managers and directors, while choosing and authorizing purchases are no more theirs than directors'",
    "PT92": "Better served is a ranking for a few kinds of decision-maker, not for most: one kind is at least as well served as another at every receiving indicator from the meeting to the case in about one pair in four — four times what chance gives — with C-level and European-headquartered decision-makers on top and North American, director and vice-president levels below; in the other three pairs in four, who is better served depends on the gate",
    "PT93": "The meeting is the one gate that travels with the decision-maker: those who place what sets a vendor apart in the meeting (Q21) remember their best and their worst sales team by the meeting too, about twice as often as chance gives; vision, case and the relationship after the sale do not travel from one answer to the next",
}
WRITTEN_ONLY = {"PT08", "PT09", "PT14", "PT17", "PT20", "PT22", "PT25", "PT27", "PT33", "PT38", "PT40", "PT44", "PT46", "PT50", "PT56", "PT61", "PT66", "PT67", "PT71", "PT75", "PT86", "PT90", "PT93"}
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

TESTED_TODAY = {("PT88", "L20261224-01"), ("PT11", "L20261224-01"), ("PT02", "L20261224-02"), ("PT03", "L20261224-02"), ("PT54", "L20261224-03"),
                ("PT59", "L20261224-03"), ("PT21", "L20261224-03"), ("PT89", "L20261224-04"), ("PT07", "L20261224-04"), ("PT90", "L20261224-05"),
                ("PT14", "L20261224-05"), ("PT20", "L20261224-05"), ("PT25", "L20261224-05"), ("PT30", "L20261224-07"), ("PT92", "L20261224-08"),
                ("PT43", "L20261224-08"), ("PT39", "L20261224-08"), ("PT07", "L20261224-08"), ("PT93", "L20261224-09"), ("PT50", "L20261224-09"),
                ("PT33", "L20261224-09"), ("PT38", "L20261224-09")}


def summ(oid, folder=TD):
    s = pd.read_csv(lc.ROOT / f"{folder}{oid}_summary.csv", keep_default_na=False, dtype=str)
    return {r.metric: (r.value, r.note) for r in s.itertuples()}


def today_cells():
    C = []
    s = {i: summ(f"L20261224-{i:02d}") for i in range(1, 10)}
    # L01 — IS03 + LM16: what vice presidents value (mirror of PT39 / PT13)
    C.append(("PT88", "L20261224-01", "SUPPORTS", "Q11; Q13", f"vice presidents vs the other levels: beyond BH {s[1]['bh_below_05'][0]} of {s[1]['tests'][0]}; p < 0.05 {s[1]['p_below_05'][0]} ({s[1]['p_below_05'][1]}); item orders alike (rho {s[1]['rank_agreement'][0]})"))
    C.append(("PT39", "L20261224-01", "MIRROR", "Q11; Q13", f"valued side beside what vice presidents receive: top valuable meeting {s[1]['vp_top_q11'][0]} (others {s[1]['vp_top_q11'][1].split(': ')[1]}); none beyond BH"))
    C.append(("PT11", "L20261224-01", "ROBUSTNESS", "Q13", f"for vice presidents too the business problem leads the differentiators: {s[1]['vp_top_q13'][0]}"))
    # L02 — IS04 Q17, Q18 by headquarters
    C.append(("PT07", "L20261224-02", "CONTRASTS", "Q17; Q18", f"at the case geography does not separate beyond BH ({s[2]['bh_below_05'][0]} of {s[2]['tests_reported'][0]}); closest Q18 region {s[2]['q18_region_test'][0]}"))
    C.append(("PT02", "L20261224-02", "ROBUSTNESS", "Q17; Q18", f"no headquarters difference on building the case after correction: Q17 country {s[2]['q17_country_test_b'][0]}"))
    C.append(("PT03", "L20261224-02", "ROBUSTNESS", "Q18", f"most or all of the justification done themselves, by headquarters: {s[2]['q18_by_group'][0][:150]}"))
    # L03 — IS03 identity: the persona key at the plan
    C.append(("PT54", "L20261224-03", "ROBUSTNESS", "Q19", f"the vendor's persona predictions at the plan: borne out {s[3]['borne_out'][0]}, reversed {s[3]['reversed'][0]}, direction as predicted {s[3]['direction_as_predicted'][0]} of {s[3]['tests'][0]}; largest gap {s[3]['largest_gap'][0]}"))
    C.append(("PT59", "L20261224-03", "ROBUSTNESS", "(lab evidence)", "one more identity cell (L20261224-03) that does not contrast the reading it bears on (PT54): the vendor's predictions are neither borne out nor reversed"))
    C.append(("PT21", "L20261224-03", "ROBUSTNESS", "Q19", f"few call any help very important in either function: {s[3]['very_important'][0]}"))
    # L04 — LM29 TOST
    C.append(("PT89", "L20261224-04", "SUPPORTS", "Q3–Q19 (65 items)", f"equivalent / inconclusive / different at ±0.10: {s[4]['all_10'][0]} of {s[4]['comparisons'][0]}; by gate {s[4]['by_gate_10'][0]}; unadjusted {s[4]['equivalent_unadjusted'][0]}"))
    C.append(("PT02", "L20261224-04", "CONTRASTS", "Q8–Q19", f"'largely the same' from Agree to Case is not shown: equivalent share by gate {s[4]['by_gate_10'][0]}; at ±0.15 {s[4]['by_gate_15'][0]}"))
    C.append(("PT57", "L20261224-04", "CONTRASTS", "Q3–Q19 (65 items)", f"industry pairs are not shown alike either: {s[4]['by_line_10'][0].split('; ')[-1]} (equivalent / different)"))
    C.append(("PT76", "L20261224-04", "CONTRASTS", "Q3–Q19 (65 items)", f"contact-frequency pairs: {[x for x in s[4]['by_line_10'][0].split('; ') if x.startswith('Frequency')][0]} (equivalent / different)"))
    C.append(("PT28", "L20261224-04", "CONTRASTS", "Q3–Q19 (65 items)", f"own-customer pairs: {[x for x in s[4]['by_line_10'][0].split('; ') if x.startswith('Company' + chr(39) + 's own')][0]} (equivalent / different)"))
    C.append(("PT07", "L20261224-04", "ROBUSTNESS", "Q3; Q7; Q16; Q19", f"the comparisons shown different sit mostly on the geography lines: {s[4]['different'][1][:200]}"))
    # L05 — MK02 means–end
    C.append(("PT90", "L20261224-05", "SUPPORTS", "Q22–Q25", f"person {s[5]['person_q24_vs_q25'][0]} ({s[5]['person_q24_vs_q25'][1]}); team {s[5]['team_q22_vs_q23'][0]} ({s[5]['team_q22_vs_q23'][1]})"))
    C.append(("PT14", "L20261224-05", "ROBUSTNESS", "Q22–Q25", f"climbing is a satisfier: best vs worst {s[5]['best_vs_worst'][0]} ({s[5]['best_vs_worst'][1]})"))
    C.append(("PT20", "L20261224-05", "ROBUSTNESS", "Q22–Q25", f"the worst is written in attributes: items {s[5]['items'][0][:160]}"))
    C.append(("PT25", "L20261224-05", "ROBUSTNESS", "Q22–Q25", f"team and person judged differently: best person vs best team {s[5]['best_person_vs_team'][0]} ({s[5]['best_person_vs_team'][1]})"))
    # L06 — BY02 decision stages for vice presidents
    C.append(("PT91", "L20261224-06", "SUPPORTS", "S5; S6", f"VP clearly higher: {s[6]['vp_clearly_higher'][1]}; clearly lower: {s[6]['vp_clearly_lower'][1]}; S5 by level {s[6]['s5_by_level'][0][:120]}"))
    C.append(("PT42", "L20261224-06", "ROBUSTNESS", "S5", f"authorizing is spread below the top: S5_4 VP vs others {s[6]['s5_4_vp_vs'][0]}"))
    # L07 — LM28 Mantel on reduced sets
    C.append(("PT84", "L20261224-07", "CONTRASTS", "Q1–Q19", f"the shared distances survive without complements and nesting: {s[7]['set_A'][0]}; {s[7]['set_B'][0]}"))
    C.append(("PT30", "L20261224-07", "ROBUSTNESS", "Q1–Q19", f"groups keep their relative places with built-in structure removed: median r {s[7]['full_set_20261223'][0].split('median r ')[1].split(';')[0]} (39) → {s[7]['set_B'][0].split('median r ')[1].split(';')[0]} (30)"))
    # L08 — LM30 Hasse partial order
    C.append(("PT92", "L20261224-08", "SUPPORTS", "Q8; Q9; Q12; Q14; Q18", f"comparable pairs {s[8]['comparable_pairs'][0]} ({s[8]['comparable_pairs'][1]}); null {s[8]['null'][0]} ({s[8]['null'][1]}); maximal {s[8]['maximal'][1][:120]}"))
    C.append(("PT43", "L20261224-08", "ROBUSTNESS", "Q8; Q9; Q12; Q14; Q18", f"C-level is never below another group at every gate: {s[8]['level'][0].split('; ')[0]}"))
    C.append(("PT39", "L20261224-08", "ROBUSTNESS", "Q8; Q9; Q12; Q14; Q18", f"vice presidents dominate no group: {s[8]['level'][0].split('; ')[1]}"))
    C.append(("PT07", "L20261224-08", "ROBUSTNESS", "Q8; Q9; Q12; Q14; Q18", f"above all 319 at every indicator: {s[8]['above_all_everywhere'][1]}; below: {s[8]['below_all_everywhere'][1]}"))
    # L09 — NS03 gate travel
    C.append(("PT93", "L20261224-09", "SUPPORTS", "Q21–Q25", f"{s[9]['pairs_beyond_bh'][1]}; edges beyond BH: {s[9]['edges_beyond_bh'][1]}"))
    C.append(("PT50", "L20261224-09", "ROBUSTNESS", "Q21–Q25", f"the abstract answer places the differentiator at more gates than the remembered ones: {s[9]['gate_mix'][1][:40]}; {s[9]['gate_mix'][0].split('; ')[0][:120]}"))
    C.append(("PT33", "L20261224-09", "ROBUSTNESS", "Q21–Q25", f"the question pulls its own gate: {s[9]['abstract_to_remembered'][0].split('; ')[2]}; {s[9]['between_remembered'][0].split('; ')[-1]}"))
    C.append(("PT38", "L20261224-09", "ROBUSTNESS", "Q21–Q25", f"the differentiator's gate reappears in the best team answer: {s[9]['abstract_to_remembered'][0].split('; ')[0]}"))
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
    runs = ["P6.S10", "Phase 5", "2026-12-03", "2026-12-04", "2026-12-05", "2026-12-06", "2026-12-07", "2026-12-08", "2026-12-09", "2026-12-10", "2026-12-11", "2026-12-12", "2026-12-13", "2026-12-14", "2026-12-15", "2026-12-16", "2026-12-17", "2026-12-18", "2026-12-19", "2026-12-20", "2026-12-21", "2026-12-22", "2026-12-23", lc.RUN]
    cols = []
    for rn in runs:
        cols += [c for c in sorted(M[M.run == rn].output_id.unique()) if c not in cols]
    fig, ax = plt.subplots(figsize=(45, 26))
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
    ax.set_title(f"Patterns × outputs after twenty-two runs: {len(em)} of {len(P)} readings recur from another vantage on other questions (emerging)", loc="left", fontsize=10.5, pad=80)
    fig.text(0.01, 0.025, "S supports (own data)   R robustness (same answers, another view)   M mirror (valued side; not counted)   c colour (written beside structured; never counts)   "
             "× contrasts / limits (signal)   W withdrawn at review   · 'direction only': no supporting or robustness cell rests on a corrected test or worst-case bound (INFERRED)",
             fontsize=8)
    lc.footer(fig, f"{OID} · LM04 conceptually ordered meta-matrix (Miles, Huberman & Saldaña 2014) — method candidate, status rule unchanged from 2026-12-04 · earlier cells "
              f"read unchanged from inputs/from_2026-12-23/ · every cell's evidence is in outputs/{OID}_meta_matrix.csv · statements INFERRED", y=0.008)
    lc.save(fig, f"{OID}_meta_matrix.svg")
    print(P[["pattern_id", "status", "status_previous", "tested_INFERRED", "status_reason"]].to_string())


if __name__ == "__main__":
    main()
