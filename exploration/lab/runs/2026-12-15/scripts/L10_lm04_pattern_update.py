#!/usr/bin/env python3
"""L20261215-10 — LM04 conceptually ordered meta-matrix, updated: which readings now recur from another vantage point, on other
questions, after today's analyses — and which met a contrast?

Method: LM04 (method candidate, exploration/lab/method_candidates.csv), unchanged since 2026-12-04 so that status is comparable
across runs (Miles, Huberman & Saldaña 2014, ch. 7–8). Carried from L20261214-09 (commit 83960a2) with today's cells. Patterns are
rows, outputs are columns; each cell holds the evidence (read from the output's committed summary file) and a role fixed in advance:
    SUPPORTS    the output's own data show the pattern's direction
    ROBUSTNESS  the same answers as an earlier supporting cell, seen another way — strengthens, does not count as recurrence
    MIRROR      the valued side beside a pattern about what is received — shown, never subtracted (R01), never counted
    COLOUR      written answers beside a structured pattern, or structured beside a written one — never counts (Scott, 2026-12-03)
    CONTRASTS   a limit or the opposite; a contrast between answer forms is signal, not refutation
    WITHDRAWN   founding claim withdrawn at review
Same answers (strict, since 2026-12-05): a new cell is ROBUSTNESS, not SUPPORTS, when the items it reads already support the same
pattern in an earlier cell. Written cells name their questions as one block ('Q22–Q25'), so written-only patterns cannot count
recurrence on the same answers.
Status rule (2026-12-04, unchanged): EMERGING when SUPPORTS cells come from >= 2 outputs that differ in (operation, line of
demarcation) AND rest on >= 2 different source questions; WITHDRAWN when the founding claim was withdrawn; else CANDIDATE.
'tested' column (since 2026-12-06, reported, not used for status).
Earlier cells are read unchanged from inputs/from_2026-12-14/L20261214-09_meta_matrix.csv (source commit in inputs/inputs_manifest.csv).
One cell today re-reads an earlier output (L20261205-04, from its committed summary snapshotted in inputs/from_2026-12-05/) for the new
pattern PT48 — assembled across runs, flagged for Scott as PT23 was on 2026-12-09.
Today (INFERRED): five new candidate patterns (PT48–PT52); roles of every new cell are authored below with the evidence read from
today's summary files. Statements are INFERRED.
Writes outputs/L20261215-10_meta_matrix.csv, outputs/L20261215-10_meta_matrix.svg, outputs/L20261215-10_summary.csv and
exploration/lab/patterns.csv.
Usage: python3 -I exploration/lab/runs/2026-12-15/scripts/L10_lm04_pattern_update.py  (after L01–L09)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261215-10"
INP = "exploration/lab/runs/2026-12-15/inputs/from_2026-12-14/"
INP05 = "exploration/lab/runs/2026-12-15/inputs/from_2026-12-05/"
TD = "exploration/lab/runs/2026-12-15/outputs/"
PREV_META = "L20261214-09_meta_matrix.csv"
_A = pd.read_csv(lc.RUNDIR / "analyses.csv", keep_default_na=False)
TODAY = {r.output_id: (r.operation, r.line_of_demarcation, r.outputs.split("; ")[0]) for r in _A.itertuples() if r.output_id.startswith("L") and r.output_id != OID and r.lane in ("analytical", "holistic")}
_A05 = pd.read_csv(lc.ROOT / "exploration/lab/runs/2026-12-15/inputs/from_2026-12-05/analyses.csv", keep_default_na=False)
TODAY.update({r.output_id: (r.operation, r.line_of_demarcation, r.outputs.split("; ")[-1]) for r in _A05.itertuples() if r.output_id == "L20261205-04"})
NEW_PATTERNS = {
    "PT48": "The study's own significance flags overstate how differently kinds of decision-maker answer: about half or fewer of the publisher's flags survive minimum group size, sound expected counts and correction — on the questions and at the Target gate alike — while the lab finds almost no difference the publisher missed",
    "PT49": "Taking part in authorizing purchases is spread down the org chart; the authority to buy without a limit is not: two in three C-level decision-makers have no purchase limit, against about two in five directors and managers",
    "PT50": "Asked in the abstract, decision-makers place what sets a vendor apart along the meeting, the vision and the business case; remembering real sales teams they place it at the meeting — the case nearly vanishes from the best and the vision from the worst",
    "PT51": "The chooser and the signer are not the same people: in nearly every kind of decision-maker more choose or recommend vendors than authorize purchases, and at least one in seven of all 319 choose without signing — a vendor that finds the signer has not found everyone who chooses",
    "PT52": "The biggest gaps in the segment tables are mostly not the surprising ones: the biggest gaps sit in small groups, the departures that sampling cannot explain in large ones — mostly at Access and along headquarters geography",
}
WRITTEN_ONLY = {"PT08", "PT09", "PT14", "PT17", "PT20", "PT22", "PT25", "PT27", "PT33", "PT38", "PT40", "PT44", "PT46", "PT50"}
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
                ("PT34", "L20261214-06"), ("PT45", "L20261214-06")}
TESTED_TODAY = {("PT48", "L20261215-01"), ("PT48", "L20261205-04"), ("PT42", "L20261215-01"), ("PT43", "L20261215-02"), ("PT10", "L20261215-02"),
                ("PT13", "L20261215-02"), ("PT49", "L20261215-03"), ("PT16", "L20261215-03"), ("PT42", "L20261215-03"), ("PT50", "L20261215-04"),
                ("PT33", "L20261215-04"), ("PT46", "L20261215-05"), ("PT51", "L20261215-06"), ("PT42", "L20261215-06"), ("PT45", "L20261215-07"),
                ("PT02", "L20261215-08"), ("PT11", "L20261215-08"), ("PT52", "L20261215-09"), ("PT07", "L20261215-09"), ("PT02", "L20261215-09"),
                ("PT32", "L20261215-09")}


def summ(oid, folder=TD):
    s = pd.read_csv(lc.ROOT / f"{folder}{oid}_summary.csv", keep_default_na=False, dtype=str)
    return {r.metric: (r.value, r.note) for r in s.itertuples()}


def today_cells():
    C = []
    s = {i: summ(f"L20261215-{i:02d}") for i in range(1, 10)}
    s05 = summ("L20261205-04", INP05)
    # PT48 — new: the publisher's flags overstate differences (assembled across runs: Q items 2026-12-05, Target today)
    C.append(("PT48", "L20261205-04", "SUPPORTS", "Q2–Q20 (source flags)", f"source flags on Q items surviving n >= 25, expected >= 5 and correction: {s05['source_significant_surviving'][0]} of "
              f"{s05['source_significant_testable_in_lab_map'][0]} testable; lab differs where the source does not flag: {s05['lab_differs_source_not_significant'][0]} (re-read today from its committed summary)"))
    C.append(("PT48", "L20261215-01", "SUPPORTS", "S2; S3; S5; S6; S7; S8; S10; S11 (source flags)", f"Target: of {s[1]['source_flags'][0]} source flags, hold {s[1]['both_differ'][0]}, fail {s[1]['source_only'][0]}, "
              f"not testable {s[1]['source_flag_not_testable'][0]} ({s[1]['source_flags_on_definitional'][0]} on definitional cells); lab-only differences {s[1]['lab_only'][0]}"))
    # PT42 — Target re-read (same S5 answers) and S6 (another question); Q20 contrasts
    C.append(("PT42", "L20261215-01", "ROBUSTNESS", "S5", f"the source flags authorizing × level, which does not hold (BH p 0.149); budgets and RFP by level hold; median uncertainty coefficient for a decision stage given the group {s[1]['s5_median_u'][0]}"))
    C.append(("PT42", "L20261215-03", "SUPPORTS", "S6", f"business decision-makers in IT decisions, by business level: {s[3]['s6_tests'][1]} — authorizing IT purchases {s[3]['s6_by_business_level'][0].split('S6_4: ')[1].split('; S6_5')[0]} "
              "(business C-level, 18, shown only: below the top only)"))
    C.append(("PT42", "L20261215-03", "CONTRASTS", "Q20", f"the authority to buy without a limit does gather toward the top: no purchase limit {s[3]['no_limit_by_level'][0]}; {s[3]['q20_tests'][0].split(';')[0]}"))
    C.append(("PT42", "L20261215-06", "ROBUSTNESS", "S5", f"choosing vendors vs authorizing purchases in all 319: {s[6]['all_choose_vs_authorize'][0]}; by level {s[6]['level_choose_vs_authorize'][0]}"))
    # PT49 — new: authority without a limit at the top
    C.append(("PT49", "L20261215-03", "SUPPORTS", "Q20", f"no purchase limit by level: {s[3]['no_limit_by_level'][0]}; {s[3]['q20_tests'][0]}; those who authorize purchases (S5 group, shown only): {s[3]['authorizers_no_limit'][0]}"))
    # PT16 — purchase limit kept back (same Q20 answers)
    C.append(("PT16", "L20261215-03", "ROBUSTNESS", "Q20", f"unwilling to say among those with a limit: all {s[3]['all_no_limit'][1].split('limit ')[-1]}; by level {s[3]['unwilling_by_level'][0]}"))
    # PT43 — C-level more favourable, translated to the gates before the meeting
    C.append(("PT43", "L20261215-02", "SUPPORTS", "Q2; Q3; Q4; Q5; Q6; Q10", f"C-level: {s[2]['c_level_all'][0]}; {s[2]['c_level_more_open_items'][0]} {s[2]['c_level_more_open_items'][1]}; merged p toward more open {s[2]['c_level_more_open_p'][0]} "
              f"({s[2]['c_level_more_open_p'][1]}); control: {s[2]['control_levels'][0]}"))
    C.append(("PT43", "L20261215-02", "CONTRASTS", "Q5", "one item runs the other way: requests to the C-level are more often screened out by staff (Q5; C-level vs director and manager one-sided p 0.0001) — openness is theirs, screening is their staff's"))
    C.append(("PT10", "L20261215-02", "ROBUSTNESS", "Q3; Q4; Q5; Q6", f"C-level more open on {s[2]['c_level_more_open_items'][0]} of 42 comparisons, merged without a dependence assumption; most open: {s[2]['c_level_most_open_items'][0]}"))
    C.append(("PT13", "L20261215-02", "ROBUSTNESS", "Q6", f"lowest items toward less open: {s[2]['lowest_item_p'][0]}"))
    # PT50 — new (written): abstract vs remembered gates
    C.append(("PT50", "L20261215-04", "SUPPORTS", "Q21–Q25", f"{s[4]['abstract_vs_team'][0]}"))
    C.append(("PT33", "L20261215-04", "ROBUSTNESS", "Q21–Q25", f"the gate follows whom the question asks about: contact answers at Relationship {s[4]['contact_questions_at_relationship'][0]}; team answers at the meeting: best 0.304, worst 0.425"))
    C.append(("PT08", "L20261215-04", "ROBUSTNESS", "Q21–Q25", "abstract answers reach the vision and the case (Q21: Vision 0.20, Case 0.17); remembered team answers stay at the meeting"))
    # PT46 — credit and blame, located (same written answers)
    C.append(("PT46", "L20261215-05", "ROBUSTNESS", "Q22–Q25", f"worst team: blame on the salesperson sits at the meeting more than blame on the organisation ({s[5]['test_worst'][0]}; {s[5]['test_worst'][1]}); "
              f"worst salesperson-at-meeting behaviours {s[5]['worst_salesperson_meeting_behaviours'][0]}"))
    C.append(("PT46", "L20261215-05", "CONTRASTS", "Q22–Q25", f"best team: not distinguishable ({s[5]['test_best'][0]}); salesperson at the meeting best vs worst {s[5]['salesperson_at_meeting'][0]} — not separated; salesperson attributions in team answers are few"))
    C.append(("PT33", "L20261215-05", "ROBUSTNESS", "Q22–Q25", f"whom answers credit or blame follows the question: {s[5]['who_mix'][0][:220]}"))
    # PT51 — new: chooser vs signer
    C.append(("PT51", "L20261215-06", "SUPPORTS", "S5", f"all 319: choose {s[6]['all_choose_vs_authorize'][0]} ({s[6]['all_choose_vs_authorize'][1]}); choose without authorizing {s[6]['all_choose_not_authorize_bounds'][0]} (Fréchet); "
              f"choosing leads in {s[6]['choose_vs_authorize_robust_groups'][1].split(':')[0].split('choosing leads in ')[1]} of {s[6]['groups_read'][0]} groups, robust in {s[6]['choose_vs_authorize_robust_groups'][0]}"))
    C.append(("PT51", "L20261215-06", "CONTRASTS", "S6", "business decision-makers in IT decisions: choosing leads authorizing in direction but not beyond the worst-case bound in any group"))
    # PT45 — Target types (S5 again; other Target questions)
    C.append(("PT45", "L20261215-07", "ROBUSTNESS", "S5", f"S5 under today's design: {s[7]['s5_today'][0]}"))
    C.append(("PT45", "L20261215-07", "CONTRASTS", "S2; S3; S6; S7; S10; S11", f"other Target questions match later types beyond the null more often than chance in aggregate ({s[7]['target_vs_later_p05_total'][0]} {s[7]['target_vs_later_p05_total'][1]}) — "
              f"mostly at Access (most concordant: {s[7]['most_concordant'][0][:200]}); none after BH"))
    # PT02 / PT11 / PT36 — Q13 as one map (same Q13 answers)
    C.append(("PT02", "L20261215-08", "ROBUSTNESS", "Q13", f"the groups spread about as much as subsamples of the 319 would: total inertia {s[8]['total_inertia'][0]} vs {s[8]['total_inertia_subsample_null'][0]} ({s[8]['total_inertia_subsample_null'][1]})"))
    C.append(("PT11", "L20261215-08", "ROBUSTNESS", "Q13", f"the axis that separates groups is whether the business problem (Q13_3) and focus (Q13_2) are a differentiator or only important: {s[8]['axis1_answers'][0][:230]}"))
    C.append(("PT36", "L20261215-08", "ROBUSTNESS", "Q13", f"toward 'a differentiator': {s[8]['differentiator_side'][0]}; the other way: {s[8]['not_important_side'][0]}"))
    # PT52 — new: gap vs surprise; PT07 / PT02 / PT32 robustness
    C.append(("PT52", "L20261215-09", "SUPPORTS", "S5; Q1; Q3; Q4; Q7; Q8; Q9; Q10; Q11; Q12; Q13; Q15; Q16; Q19", f"top-5% overlap {s[9]['top5_overlap'][0]} ({s[9]['top5_overlap'][1]}); median group size, biggest gaps {s[9]['top5_gap_median_n'][0]} "
              f"vs most surprising {s[9]['top5_gap_median_n'][1].split('cells ')[-1]}; Spearman gap vs surprise {s[9]['spearman_gap_vs_surprise'][0]}"))
    C.append(("PT07", "L20261215-09", "ROBUSTNESS", "Q1; Q3; Q4; Q7; Q16; Q19", f"top-5% surprise by dimension: {s[9]['top5_surprise_by_dimension'][0]}"))
    C.append(("PT02", "L20261215-09", "ROBUSTNESS", "S5; Q1–Q19", f"top-5% surprise by gate: {s[9]['top5_surprise_by_gate'][0]}"))
    C.append(("PT32", "L20261215-09", "ROBUSTNESS", "Q7", "the two most surprising cells of the whole map are the IT problem (Q7_3) for IT and for business decision-makers (0.59 vs 0.29 against 0.44)"))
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
            why += "; assembled across runs today (one cell re-reads L20261205-04) — a reading about the publisher's tables, for Scott's eye"
        if pid == "PT42":
            why += "; the S6 cell holds below the top only (business C-level, 18, not compared), and Q20 contrasts (PT49)"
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
    runs = ["P6.S10", "Phase 5", "2026-12-03", "2026-12-04", "2026-12-05", "2026-12-06", "2026-12-07", "2026-12-08", "2026-12-09", "2026-12-10", "2026-12-11", "2026-12-12", "2026-12-13", "2026-12-14", lc.RUN]
    cols = []
    for rn in runs:
        cols += [c for c in sorted(M[M.run == rn].output_id.unique()) if c not in cols]
    fig, ax = plt.subplots(figsize=(36, 21))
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
    ax.set_title(f"Patterns × outputs after thirteen runs: {len(em)} of {len(P)} readings recur from another vantage on other questions (emerging)", loc="left", fontsize=10.5, pad=80)
    fig.text(0.01, 0.025, "S supports (own data)   R robustness (same answers, another view)   M mirror (valued side; not counted)   c colour (written beside structured; never counts)   "
             "× contrasts / limits (signal)   W withdrawn at review   · 'direction only': no supporting or robustness cell rests on a corrected test or worst-case bound (INFERRED)",
             fontsize=8)
    lc.footer(fig, f"{OID} · LM04 conceptually ordered meta-matrix (Miles, Huberman & Saldaña 2014) — method candidate, status rule unchanged from 2026-12-04 · earlier cells "
              f"read unchanged from inputs/from_2026-12-14/ · every cell's evidence is in outputs/{OID}_meta_matrix.csv · statements INFERRED", y=0.008)
    lc.save(fig, f"{OID}_meta_matrix.svg")
    print(P[["pattern_id", "status", "status_previous", "tested_INFERRED", "status_reason"]].to_string())


if __name__ == "__main__":
    main()
