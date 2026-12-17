#!/usr/bin/env python3
"""L20261216-10 — LM04 conceptually ordered meta-matrix, updated: which readings now recur from another vantage point, on other
questions, after today's analyses — and which met a contrast?

Method: LM04 (method candidate, exploration/lab/method_candidates.csv), unchanged since 2026-12-04 so that status is comparable
across runs (Miles, Huberman & Saldaña 2014, ch. 7–8). Carried from L20261215-10 (commit 3019015) with today's cells. Patterns are
rows, outputs are columns; each cell holds the evidence (read from the output's committed summary file) and a role fixed in advance:
    SUPPORTS    the output's own data show the pattern's direction
    ROBUSTNESS  the same answers as an earlier supporting cell, seen another way — strengthens, does not count as recurrence
    MIRROR      the valued side beside a pattern about what is received — shown, never subtracted (R01), never counted
    COLOUR      written answers beside a structured pattern, or structured beside a written one — never counts (Scott, 2026-12-03)
    CONTRASTS   a limit or the opposite; a contrast between answer forms is signal, not refutation
    WITHDRAWN   founding claim withdrawn at review
Same answers (strict, since 2026-12-05): a new cell is ROBUSTNESS, not SUPPORTS, when the items it reads already support the same
pattern in an earlier cell. Written cells name their questions as one block ('Q21–Q25'), so written-only patterns cannot count
recurrence on the same answers.
Status rule (2026-12-04, unchanged): EMERGING when SUPPORTS cells come from >= 2 outputs that differ in (operation, line of
demarcation) AND rest on >= 2 different source questions; WITHDRAWN when the founding claim was withdrawn; else CANDIDATE.
'tested' column (since 2026-12-06, reported, not used for status).
Earlier cells are read unchanged from inputs/from_2026-12-15/L20261215-10_meta_matrix.csv (source commit in inputs/inputs_manifest.csv).
One cell today re-reads an earlier output (L20261215-09, from its committed summary snapshotted in inputs/from_2026-12-15/) for the new
pattern PT57 — assembled across runs, flagged for Scott as PT23 (2026-12-09) and PT48 (2026-12-15) were.
Today (INFERRED): seven new patterns (PT53–PT59); roles of every new cell are authored below with the evidence read from today's summary
files. Statements are INFERRED.
Writes outputs/L20261216-10_meta_matrix.csv, outputs/L20261216-10_meta_matrix.svg, outputs/L20261216-10_summary.csv and
exploration/lab/patterns.csv.
Usage: python3 -I exploration/lab/runs/2026-12-16/scripts/L10_lm04_pattern_update.py  (after L01–L09)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261216-10"
INP = "exploration/lab/runs/2026-12-16/inputs/from_2026-12-15/"
TD = "exploration/lab/runs/2026-12-16/outputs/"
PREV_META = "L20261215-10_meta_matrix.csv"
_A = pd.read_csv(lc.RUNDIR / "analyses.csv", keep_default_na=False)
TODAY = {r.output_id: (r.operation, r.line_of_demarcation, r.outputs.split("; ")[0]) for r in _A.itertuples() if r.output_id.startswith("L") and r.output_id != OID and r.lane in ("analytical", "holistic")}
_A15 = pd.read_csv(lc.ROOT / (INP + "analyses.csv"), keep_default_na=False)
TODAY.update({r.output_id: (r.operation, r.line_of_demarcation, r.outputs.split("; ")[0]) for r in _A15.itertuples() if r.output_id == "L20261215-09"})
NEW_PATTERNS = {
    "PT53": "Being able to buy alone does not change why decision-makers take a meeting: at every level their own need (already looking, a business problem) leads and a compelling conversation trails, and no level differs from another after correction — the top's apparent lean to the IT problem is the IT share of the top",
    "PT54": "The vendor's two persona keys separate almost nothing once each is read inside the other: among decision-makers of the same level, IT and business differ only on the IT problem; among decision-makers of the same function, directors and managers differ on nothing; and no question sorts the published function × level groups by function or by level beyond chance",
    "PT55": "At the Case gate, vice presidents set the one axis along which kinds of decision-maker separate on the help that turns a vision into a plan: they most often call recommended skills, a technical schematic and a way to keep proving value unimportant",
    "PT56": "At the business case decision-makers write about price: price and value for money is named in three of four abstract Case answers and in most remembered ones, while the vendor's case work (quantifying value, the business case, ROI) is named rarely — and what loses a vendor at the case is putting the sale before the customer, which they name only when remembering their worst",
    "PT57": "The vertical does not separate what decision-makers report: by industry no answer from Baseline to Case differs beyond chance after correction, and industry groups are among the least surprising departures from the whole — fewer than any other key of the vendor's map, against headquarters region, which separates many",
    "PT58": "Large companies' decision-makers are harder to reach by outreach — they respond less to the phone, Twitter and letters — but not because more of their requests are screened out by staff: the closed door is the decision-maker's own answer, not a gatekeeper",
    "PT59": "The vendor's own vantage never finds a limit: across the lab's evidence, no cell produced from the identity vantage contrasts the reading it bears on (0 of 24), against about one in four for cells from the other operations — and turning the view (rotation) yields fewer confirmations",
}
WRITTEN_ONLY = {"PT08", "PT09", "PT14", "PT17", "PT20", "PT22", "PT25", "PT27", "PT33", "PT38", "PT40", "PT44", "PT46", "PT50", "PT56"}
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
                ("PT32", "L20261215-09")}

TESTED_TODAY = {("PT53", "L20261216-01"), ("PT32", "L20261216-01"), ("PT54", "L20261216-02"), ("PT32", "L20261216-02"), ("PT02", "L20261216-02"),
                ("PT53", "L20261216-02"), ("PT56", "L20261216-03"), ("PT17", "L20261216-03"), ("PT20", "L20261216-03"), ("PT50", "L20261216-03"),
                ("PT57", "L20261216-05"), ("PT02", "L20261216-05"), ("PT07", "L20261216-05"), ("PT58", "L20261216-06"), ("PT02", "L20261216-06"),
                ("PT59", "L20261216-09")}


def summ(oid, folder=TD):
    s = pd.read_csv(lc.ROOT / f"{folder}{oid}_summary.csv", keep_default_na=False, dtype=str)
    return {r.metric: (r.value, r.note) for r in s.itertuples()}


def today_cells():
    C = []
    s = {i: summ(f"L20261216-{i:02d}") for i in range(1, 10)}
    s15 = summ("L20261215-09", INP)
    # PT53 — new: reasons for taking a meeting do not change with level (Q7), Q20 beside
    C.append(("PT53", "L20261216-01", "SUPPORTS", "Q7", f"IS03 between levels, {s[1]['tests'][0]} tests: BH < 0.05 {s[1]['bh_below_05'][0]}; C-level vs all: {s[1]['c_level_vs_all'][0]}; "
              f"C-level rank among the four levels: {s[1]['c_level_rank_among_levels'][0]}"))
    C.append(("PT53", "L20261216-02", "ROBUSTNESS", "Q7", f"the IT problem is the one field where function separates within level ({s[2]['function_mh_bh'][1]}); C-level is {s[2]['composition_c_level_it_share'][0]} IT "
              f"({s[2]['composition_c_level_it_share'][1]}); within IT: {s[1]['it_level_q7_3'][0]}"))
    C.append(("PT49", "L20261216-01", "ROBUSTNESS", "Q20", f"no purchase limit by level (beside Q7, never joined): {s[1]['q20_no_limit_by_level'][0]}"))
    C.append(("PT32", "L20261216-01", "ROBUSTNESS", "Q7", f"the IT problem by level within IT: {s[1]['it_level_q7_3'][0]}; the business problem by level within business: {s[1]['bus_level_q7_2'][0]}"))
    # PT54 — new: function and level separate almost nothing when read inside each other (L02 stratified tests; L08 topology)
    C.append(("PT54", "L20261216-02", "SUPPORTS", "S5; Q1; Q3; Q4; Q7; Q8; Q9; Q10; Q11; Q12; Q13; Q15; Q16; Q19",
              f"function within level: {s[2]['function_mh_bh'][0]} of {s[2]['function_fields_tested'][0]} fields after BH ({s[2]['function_mh_bh'][1]}); level within function: "
              f"{s[2]['level_mh_bh'][0]} of {s[2]['level_fields_tested'][0]}; confounding (>10% change, same people): function {s[2]['function_change_in_estimate_over_10pct'][0]}, level {s[2]['level_change_in_estimate_over_10pct'][0]}"))
    C.append(("PT54", "L20261216-08", "SUPPORTS", "S5; S7; S10; S11; Q1; Q2; Q3; Q4; Q5; Q6; Q7; Q8; Q9; Q10; Q11; Q12; Q13; Q14; Q15; Q16; Q17; Q18; Q19",
              f"median R² function {s[8]['median_r2'][0]} (chance 0.2 / 0.4); above chance: {s[8]['above_chance'][0]} of {s[8]['sets'][0]}; at the floor of the exact null: function "
              f"{s[8]['function_at_floor'][0]}, level {s[8]['level_at_floor'][0]}; joint map: {s[8]['joint_map'][1]}"))
    C.append(("PT54", "L20261216-02", "CONTRASTS", "Q4; Q11", f"strata disagree (unadjusted Breslow–Day): {s[2]['level_heterogeneity_unadjusted'][1][:260]}"))
    C.append(("PT32", "L20261216-02", "ROBUSTNESS", "Q7", f"IT vs business on the IT problem holds within director and manager: {s[2]['function_mh_bh'][1]}"))
    C.append(("PT02", "L20261216-02", "ROBUSTNESS", "S5; Q1–Q19", f"function and level, each read inside the other, separate {s[2]['function_mh_bh'][0]} and {s[2]['level_mh_bh'][0]} fields after BH"))
    C.append(("PT36", "L20261216-02", "CONTRASTS", "Q11; Q13", f"within level, IT vs business does not separate on Q11 or Q13 after BH; Q11_5 and Q11_1 run opposite ways in directors and managers: {s[2]['function_heterogeneity_unadjusted'][1][:240]}"))
    # PT56 — new (written): price at the Case gate
    C.append(("PT56", "L20261216-03", "SUPPORTS", "Q21–Q25", f"Case answers: {s[3]['case_answers'][1]}; price {s[3]['price'][0]} ({s[3]['price'][1]}); quantifies the value {s[3]['quantifies_value'][0]}; "
              f"remembered only: {s[3]['remembered_only'][1]}"))
    C.append(("PT56", "L20261216-04", "SUPPORTS", "Q21–Q25", f"keywords of Case answers: {s[4]['keywords_case'][1][:200]}; not definitional: {s[4]['keywords_not_definitional'][1].split(' (')[0]}; "
              f"vendor's Case words: {s[4]['vendor_terms_found'][1]}"))
    C.append(("PT17", "L20261216-03", "ROBUSTNESS", "Q22–Q25", f"at the Case gate price is critical (credited and found wanting): {s[3]['price'][0]}; top worst: {s[3]['top_worst'][0]}"))
    C.append(("PT20", "L20261216-03", "ROBUSTNESS", "Q22–Q25", f"dissatisfiers at the Case gate: {s[3]['dissatisfiers'][0]} (only found wanting)"))
    C.append(("PT50", "L20261216-03", "ROBUSTNESS", "Q21–Q25", f"share of answers at the Case gate: {s[3]['share_of_answers_at_case'][0]}"))
    C.append(("PT08", "L20261216-03", "ROBUSTNESS", "Q21–Q25", f"named for the case only in the abstract: {s[3]['abstract_only'][1][:200]}"))
    C.append(("PT40", "L20261216-04", "ROBUSTNESS", "Q21–Q25", f"the vendor's Case vocabulary searched ({s[4]['vendor_terms_searched'][0]} terms): found {s[4]['vendor_terms_found'][1]}"))
    # PT57 — new: the vertical does not separate (assembled across runs with the 2026-12-15 surprise map)
    C.append(("PT57", "L20261216-05", "SUPPORTS", "Q2; Q3; Q4; Q5; Q6; Q8; Q9; Q10; Q12; Q13; Q14; Q16; Q17; Q18; Q19; Q20",
              f"{s[5]['industry_tested'][1]}; calibration: {s[5]['headquarters_tested'][1].split('; median')[0]} (region); {s[5]['level_tested'][1].split('; median')[0]} (level)"))
    C.append(("PT57", "L20261215-09", "SUPPORTS", "S5; Q1; Q3; Q4; Q7; Q8; Q9; Q10; Q11; Q12; Q13; Q15; Q16; Q19",
              f"top-5% surprise cells by dimension: {s15['top5_surprise_by_dimension'][0]} (re-read today from its committed summary)"))
    C.append(("PT02", "L20261216-05", "ROBUSTNESS", "Q2–Q20", f"by industry: {s[5]['industry_bh'][0]} after BH; by function {s[5]['function_tested'][1].split('BH < 0.05: ')[1].split(';')[0]}, by level {s[5]['level_tested'][1].split('BH < 0.05: ')[1].split(';')[0]}"))
    C.append(("PT07", "L20261216-05", "ROBUSTNESS", "Q2–Q20", f"headquarters region separates {s[5]['headquarters_tested'][1].split('BH < 0.05: ')[1].split(';')[0]} items after BH, industry {s[5]['industry_bh'][0]}"))
    # PT58 — new: large companies harder to reach by outreach, not by screening
    C.append(("PT58", "L20261216-06", "SUPPORTS", "Q3; Q5", f"BH < 0.05: {s[6]['bh_below_05'][1][:300]}; screening (Q5), smallest vs largest: {s[6]['q5_screening_extremes'][0]}"))
    C.append(("PT02", "L20261216-06", "ROBUSTNESS", "Q3", f"company size separates at Access: {s[6]['bh_below_05'][0]} of {s[6]['tests'][0]} pairs after BH, all on responding to contact"))
    C.append(("PT07", "L20261216-06", "CONTRASTS", "Q3", "at Access, company size also separates decision-makers (phone by employees; Twitter and letters by revenue) — geography is not the only line"))
    # PT55 — new: vice presidents and Q19 (Case); mirrors of the vice-president patterns
    C.append(("PT55", "L20261216-07", "SUPPORTS", "Q19", f"axis 1 groups: {s[7]['axis1_groups'][0][:220]}; answers: {s[7]['axis1_answers'][0][:220]}"))
    C.append(("PT55", "L20261216-08", "ROBUSTNESS", "Q19", f"on the joint map of the function × level groups the business vice president stands apart: {s[8]['joint_coords'][0]}"))
    C.append(("PT39", "L20261216-07", "MIRROR", "Q19", f"the valued side: vice presidents furthest toward 'unimportant' on the help that turns a vision into a plan ({s[7]['not_important_side'][0][:120]})"))
    C.append(("PT13", "L20261216-07", "MIRROR", "Q19", "the valued side at Case: vice presidents (combined and business) carry the largest contributions to the axis of Q19"))
    C.append(("PT02", "L20261216-07", "CONTRASTS", "Q19", f"at the Case gate the groups spread a little more than subsamples of the 319: {s[7]['total_inertia'][0]} vs {s[7]['total_inertia_subsample_null'][0]} ({s[7]['total_inertia_subsample_null'][1]})"))
    C.append(("PT43", "L20261216-08", "ROBUSTNESS", "Q1–Q19", f"the IT C-level stands furthest from every other cross group on the joint map: {s[8]['joint_coords'][0].split(';')[0]}"))
    C.append(("PT39", "L20261216-08", "ROBUSTNESS", "Q12; Q14; Q17; Q18", f"the business vice president stands apart on the other axis: {s[8]['joint_coords'][0].split('; ')[3]}"))
    # PT59 — new: the lab's identity vantage never contrasts (reading about the lab's own evidence)
    C.append(("PT59", "L20261216-09", "SUPPORTS", "(lab evidence through 2026-12-15)", f"{s[9]['contrasts_by_operation'][0][:300]}; supports: {s[9]['supports_by_operation'][0][:200]}"))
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
            why += "; both supporting outputs are CM04 across groups on Q8 × Q13 (other Q8 items on 2026-12-13) — same two questions, for Scott's eye"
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
            why += "; assembled across runs today (one cell re-reads L20261215-09) — for Scott's eye"
        if pid == "PT59":
            why += "; a reading about the lab's own evidence, not about decision-makers (roles authored by the lab)"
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
    runs = ["P6.S10", "Phase 5", "2026-12-03", "2026-12-04", "2026-12-05", "2026-12-06", "2026-12-07", "2026-12-08", "2026-12-09", "2026-12-10", "2026-12-11", "2026-12-12", "2026-12-13", "2026-12-14", "2026-12-15", lc.RUN]
    cols = []
    for rn in runs:
        cols += [c for c in sorted(M[M.run == rn].output_id.unique()) if c not in cols]
    fig, ax = plt.subplots(figsize=(40, 24))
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
    ax.set_title(f"Patterns × outputs after fourteen runs: {len(em)} of {len(P)} readings recur from another vantage on other questions (emerging)", loc="left", fontsize=10.5, pad=80)
    fig.text(0.01, 0.025, "S supports (own data)   R robustness (same answers, another view)   M mirror (valued side; not counted)   c colour (written beside structured; never counts)   "
             "× contrasts / limits (signal)   W withdrawn at review   · 'direction only': no supporting or robustness cell rests on a corrected test or worst-case bound (INFERRED)",
             fontsize=8)
    lc.footer(fig, f"{OID} · LM04 conceptually ordered meta-matrix (Miles, Huberman & Saldaña 2014) — method candidate, status rule unchanged from 2026-12-04 · earlier cells "
              f"read unchanged from inputs/from_2026-12-15/ · every cell's evidence is in outputs/{OID}_meta_matrix.csv · statements INFERRED", y=0.008)
    lc.save(fig, f"{OID}_meta_matrix.svg")
    print(P[["pattern_id", "status", "status_previous", "tested_INFERRED", "status_reason"]].to_string())


if __name__ == "__main__":
    main()
