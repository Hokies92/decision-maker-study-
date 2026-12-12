#!/usr/bin/env python3
"""L20261211-10 — LM04 conceptually ordered meta-matrix, updated: which readings now recur from another vantage point, on other
questions, after today's analyses — and which met a contrast?

Method: LM04 (method candidate, exploration/lab/method_candidates.csv), unchanged since 2026-12-04 so that status is comparable
across runs (Miles, Huberman & Saldaña 2014, ch. 7–8). Carried from L20261210-10 (commit 5991ef0) with today's cells. Patterns are
rows, outputs are columns; each cell holds the evidence (read from the output's committed data file) and a role fixed in advance:
    SUPPORTS    the output's own data show the pattern's direction
    ROBUSTNESS  the same answers as an earlier supporting cell, seen another way — strengthens, does not count as recurrence
    MIRROR      the valued side beside a pattern about what is received — shown, never subtracted (R01), never counted
    COLOUR      written answers beside a structured pattern, or structured beside a written one — never counts (Scott, 2026-12-03)
    CONTRASTS   a limit or the opposite; a contrast between answer forms is signal, not refutation
    WITHDRAWN   founding claim withdrawn at review
Same answers (strict, since 2026-12-05): a new cell is ROBUSTNESS, not SUPPORTS, when the items it reads already support the same
pattern in an earlier cell (including earlier cells that span the whole instrument, e.g. L20261204-08 on every one-answer and grid
item Q2–Q20). Only cells on items not yet supporting the pattern can raise its count.
Status rule (2026-12-04, unchanged): EMERGING when SUPPORTS cells come from >= 2 outputs that differ in (operation, line of
demarcation) AND rest on >= 2 different source questions; WITHDRAWN when the founding claim was withdrawn; else CANDIDATE.
'tested' column (since 2026-12-06, reported, not used for status): whether at least one SUPPORTS or ROBUSTNESS cell rests on a
Benjamini–Hochberg-corrected test, a null band or a separation beyond the worst-case standard error (judgement, INFERRED).
Earlier cells are read unchanged from inputs/from_2026-12-10/L20261210-10_meta_matrix.csv (source commit in inputs/inputs_manifest.csv).
Today (INFERRED): five new candidate patterns (PT30–PT34); roles of every new cell are authored below with the evidence read from
today's summary files. Statements are INFERRED.
Writes outputs/L20261211-10_meta_matrix.csv, outputs/L20261211-10_meta_matrix.svg, outputs/L20261211-10_summary.csv and
exploration/lab/patterns.csv.
Usage: python3 -I exploration/lab/runs/2026-12-11/scripts/L10_lm04_pattern_update.py  (after L01–L09)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261211-10"
INP = "exploration/lab/runs/2026-12-11/inputs/from_2026-12-10/"
TD = "exploration/lab/runs/2026-12-11/outputs/"
PREV_META = "L20261210-10_meta_matrix.csv"
TODAY = {
    "L20261211-01": ("mirror; translation", "wanted (Vision, Q13 valued) vs brought (Agree, Q8 received), in every group", TD + "L20261211-01_intervals.csv"),
    "L20261211-02": ("inversion; rotation", "the vendor's wording (teaches, changes my mind, insights) vs the decision-maker's wording (my problem, a new way), within Q13 and within Q11",
                     TD + "L20261211-02_pairs_by_group.csv"),
    "L20261211-03": ("translation; rotation", "the ladder of the business case at Case (median rung), every non-overlapping dimension", TD + "L20261211-03_q18_ladder.csv"),
    "L20261211-04": ("mirror; inversion", "stakeholder type: IT vs business decision-makers on the IT problem vs the business problem (Access)", TD + "L20261211-04_tests.csv"),
    "L20261211-05": ("mirror", "structured vs written: preparation received (Q8) beside credited in the best and blamed in the worst (Q22–Q25)", TD + "L20261211-05_joint.csv"),
    "L20261211-06": ("rotation", "the question asked: abstract vs remembered; best vs worst; sales team vs person (written)", TD + "L20261211-06_tau.csv"),
    "L20261211-07": ("rotation", "every non-overlapping dimension mapped on the salesperson's agenda (Q14), against a subsample null", TD + "L20261211-07_rows.csv"),
    "L20261211-08": ("translation; rotation", "the same groups' map, gate to gate (Baseline → Case), 17 questions", TD + "L20261211-08_pairs.csv"),
    "L20261211-09": ("inversion", "the designer's links vs the answers' links vs the lab's links (thread networks)", TD + "L20261211-09_comparison.csv"),
}
NEW_PATTERNS = {
    "PT30": "Groups keep their places along the gates: the small differences between kinds of decision-maker at first contact line up with those at Agree, Vision and Case — one arrangement seen again and again, not a new one at each gate (whether it comes from the segment or from who happens to be in it is unknown)",
    "PT31": "Teaching is valued when it starts from the decision-maker's problem and discounted when it sets out to change their mind: 'teaches me a new way of approaching my problems' sets a vendor apart about as often as 'a new or better way to approach my problem', while 'changes my mind or teaches me' trails, and sharing unconsidered insights trails showing they understand the business",
    "PT32": "The business problem opens the door to every decision-maker; the IT problem opens it only to IT: IT decision-makers take a meeting for a business problem about as often as for an IT problem, business decision-makers seldom for an IT problem",
    "PT33": "What decision-makers say depends on whom you ask about, not on whether it went well: asked about a sales team they talk about the first meeting and the vendor; asked about their contact, about the running relationship and the salesperson; best or worst changes the verdict and how far they go toward what it did for us, hardly the subject",
    "PT34": "The lab, like the questionnaire, joins questions by gate; the decision-makers' answers do not: where groups keep their places, Access binds to Agree and Vision across the gate lines",
}
WRITTEN_ONLY = {"PT08", "PT09", "PT14", "PT17", "PT20", "PT22", "PT25", "PT27", "PT33"}
TESTED_PRIOR = {("PT01", "L20261204-02"), ("PT02", "S10 IS04"), ("PT02", "V01 (12-03 review)"), ("PT02", "L20261204-05"), ("PT02", "L20261204-08"),
                ("PT02", "L20261205-01"), ("PT04", "L20261204-05"), ("PT05", "V01 (12-03 review)"), ("PT07", "V01 (12-03 review)"), ("PT07", "L20261204-01"),
                ("PT07", "L20261204-08"), ("PT10", "L20261204-08"), ("PT11", "V01 (12-03 review)"), ("PT14", "L20261205-06"),
                ("PT10", "L20261206-07"), ("PT13", "L20261206-07"), ("PT02", "L20261206-07"), ("PT07", "L20261206-02"), ("PT18", "L20261206-04"), ("PT18", "L20261206-07"),
                ("PT17", "L20261206-05"), ("PT17", "L20261206-06"), ("PT08", "L20261206-06"),
                ("PT03", "L20261207-03"), ("PT14", "L20261207-05"), ("PT20", "L20261207-04"),
                ("PT05", "L20261208-02"), ("PT21", "L20261208-01"),
                ("PT23", "L20261209-01"), ("PT23", "L20261208-02"), ("PT24", "L20261209-02"), ("PT02", "L20261209-06"),
                # carried from 2026-12-10 (TESTED_TODAY of L20261210-10)
                ("PT02", "L20261210-07"), ("PT02", "L20261210-03"), ("PT02", "L20261210-08"), ("PT02", "L20261210-09"), ("PT07", "L20261210-07"),
                ("PT07", "L20261210-09"), ("PT01", "L20261210-04"), ("PT26", "L20261210-01"), ("PT27", "L20261210-05"), ("PT28", "L20261210-03"),
                ("PT29", "L20261210-04"), ("PT25", "L20261210-06"), ("PT11", "L20261210-01")}
TESTED_TODAY = {("PT29", "L20261211-01"), ("PT01", "L20261211-01"), ("PT11", "L20261211-02"), ("PT02", "L20261211-07"), ("PT30", "L20261211-08"),
                ("PT30", "L20261211-09"), ("PT32", "L20261211-04"), ("PT33", "L20261211-06"), ("PT05", "L20261211-04")}


def summ(oid, folder=TD):
    s = pd.read_csv(lc.ROOT / f"{folder}{oid}_summary.csv", keep_default_na=False, dtype=str)
    return {r.metric: (r.value, r.note) for r in s.itertuples()}


def today_cells():
    C = []
    s = {i: summ(f"L20261211-{i:02d}") for i in range(1, 10)}
    # PT01 — the room organised around the vendor
    C.append(("PT01", "L20261211-01", "ROBUSTNESS", "Q8", f"Q8 'Frequently' (all 319): {s[1]['all_q8_frequently'][0]}; Q8_1 above Q8_3 beyond the worst-case SE in "
              f"{s[1]['groups_q8_1_above_q8_3_separated'][0]} of {s[1]['groups_usable'][0]} groups, above Q8_5 in {s[1]['groups_q8_1_above_q8_5_separated'][0]}"))
    C.append(("PT01", "L20261211-07", "ROBUSTNESS", "Q14", f"options 1–2 (products / prepared pitch) are more than half in {s[7]['groups_pitch_majority'][0]} of {s[7]['groups'][0]} groups "
              f"(range {s[7]['pitch_1_2_range'][0]}); all 319: {s[7]['all_q14'][0]}"))
    C.append(("PT01", "L20261211-05", "COLOUR", "Q8; Q22–Q25", f"written: product knowledge credited by {s[5]['written_best_plus'][0].split('K1 ')[1].split(';')[0]} of best-frame respondents and blamed "
              f"by {s[5]['written_worst_minus'][0].split('K1 ')[1].split(';')[0]} of worst — what salespeople bring most is rarely what is missing"))
    # PT02 — experience largely shared; differences mainly at Access, mainly by geography
    C.append(("PT02", "L20261211-07", "ROBUSTNESS", "Q14", f"group spread on Q14 within the subsample null ({s[7]['total_inertia_vs_subsample_null'][0]} of its median; {s[7]['total_inertia_vs_subsample_null'][1][:70]})"))
    C.append(("PT02", "L20261211-03", "ROBUSTNESS", "Q18", f"median rung 3 in {s[3]['median_rung_by_group'][0].split('rung 3: ')[1]} of {s[3]['groups_usable'][0]} groups; the exceptions (rung 2) are fragile: {s[3]['groups_median_not_3'][0][:160]}"))
    C.append(("PT02", "L20261211-04", "CONTRASTS", "Q7", f"the largest single group difference the lab has measured sits at Access along function, not geography: Q7_3 'an IT problem' ITDM vs BDM "
              f"{s[4]['function_q7_3'][0]} ({s[4]['function_q7_3'][1]}; {s[4]['q7_3_function_effect'][0]})"))
    C.append(("PT02", "L20261211-08", "CONTRASTS", "Q1–Q19 (17 questions)", f"the differences that exist are not confined to Access: groups keep their places between {s[8]['concordant_bh_2axes'][0]} of "
              f"{s[8]['pairs'][0]} question pairs, Access maps included ({s[8]['top_pairs_excess'][0].split('; ')[0]}; {s[8]['top_pairs_excess'][0].split('; ')[2]})"))
    # PT03 — material accepted and found wanting; most build the case themselves
    C.append(("PT03", "L20261211-03", "CONTRASTS", "Q18", f"the typical decision-maker stands on rung 3 — {s[3]['all_median_rung'][1][:110]}; {s[3]['all_self_built_4_5'][0]} do most or all of it "
              "themselves: 'found wanting' holds; 'most build it themselves' holds only if customisation counts"))
    # PT05 — own need over the salesperson's conversation
    C.append(("PT05", "L20261211-04", "ROBUSTNESS", "Q7", f"Q7_7 'compelling conversation' is the least chosen reason in both function groups; the decision-maker's own problem leads "
              f"(ITDM: {s[4]['itdm_q7_2_q7_3'][0]}; BDM: {s[4]['bdm_q7_2_q7_3'][0]})"))
    # PT07 — geography the line along which groups differ most
    C.append(("PT07", "L20261211-04", "CONTRASTS", "Q7", f"one field where function, not geography, carries the difference: Q7_3 by function {s[4]['q7_3_function_effect'][0]} — above the largest "
              "tau by any line on 2026-12-10 (0.079, Q16 by headquarters country); Q7 several-answer items were outside that analysis"))
    # PT11 — teaching table stakes; business problem sets apart
    C.append(("PT11", "L20261211-02", "SUPPORTS", "Q11", f"Q11 (valuable meeting): {s[2]['P6_all'][0]} ({s[2]['P6_all'][1].split('; ', 1)[1]}); outcome higher in "
              f"{s[2]['P6_groups'][0].split(';')[0].replace('outcome higher ', '')} of {s[2]['groups_usable'][0]} groups"))
    C.append(("PT11", "L20261211-02", "CONTRASTS", "Q13", f"teaching phrased about the decision-maker's problems is a differentiator as often as its outcome wording: {s[2]['P3_all'][0]} "
              f"({s[2]['P3_all'][1].split('; ', 1)[1]}); it is 'changes my mind or teaches me' that trails ({s[2]['P1_all'][0]})"))
    # PT17 — best/worst by vision, assurance vs price and case (written)
    C.append(("PT17", "L20261211-06", "CONTRASTS", "Q22–Q25", f"knowing best vs worst removes {float(s[6]['tau_best_worst'][0].split('gate ')[1].split(';')[0]) * 100:.1f}% of the error in "
              "guessing an answer's gate (not beyond the within-respondent null after BH) — the gate written about barely differs between best and worst"))
    # PT20 — the worst is not the mirror of the best (written)
    C.append(("PT20", "L20261211-06", "CONTRASTS", "Q22–Q25", f"knowing best vs worst removes {float(s[6]['tau_best_worst'][0].split('behaviour ')[1]) * 100:.1f}% of the error in guessing "
              "an answer's behaviour code (polarity aside): mostly the same behaviours, written with opposite signs"))
    C.append(("PT20", "L20261211-05", "CONTRASTS", "Q22–Q25", f"knowing the customer's business is the concept most credited in the best ({s[5]['written_best_plus'][0].split(';')[0]}) and most blamed in "
              f"the worst ({s[5]['written_worst_minus'][0].split(';')[0]}) — a mirror"))
    # PT25 — team judged by competence and cost, person by understanding (written)
    C.append(("PT25", "L20261211-06", "CONTRASTS", "Q22–Q25", f"team vs person changes who is credited (τ {s[6]['tau_team_person'][0].split('attribution ')[1].split(';')[0]}) and the gate "
              f"(τ {s[6]['tau_team_person'][0].split('gate ')[1].split(';')[0]}), hardly the behaviour (τ {s[6]['tau_team_person'][0].split('behaviour ')[1]}) or service dimension"))
    # PT27 — teaching cuts both ways (written) — survey beside it
    C.append(("PT27", "L20261211-02", "COLOUR", "Q13; Q11", f"survey: 'teaches me a new way of approaching my problems' {s[2]['P3_all'][0].split(' vs ')[0]} vs 'changes my mind or teaches me' "
              f"{s[2]['P1_all'][0].split(' vs ')[0]} as a differentiator — the survey, too, separates teaching about my problem from changing my mind"))
    # PT29 — what can be shown in the sale is wanted and least received (two questions side by side)
    C.append(("PT29", "L20261211-01", "SUPPORTS", "Q13; Q8", f"Q13_3 'addresses … my business problems' is a differentiator for {s[1]['all_q13_3_differentiator'][0]} of all 319 "
              f"({s[1]['all_q13_3_differentiator'][1][:22]}), second of nine and not separated from the first; lower bound >= 0.5 in {s[1]['groups_q13_3_lower_bound_ge_0.5'][0]} groups; "
              f"Q8_3 'Frequently' upper bound <= 0.5 in {s[1]['groups_q8_3_upper_bound_le_0.5'][0]} of {s[1]['groups_usable'][0]} (no arithmetic across Q13 and Q8)"))
    C.append(("PT29", "L20261211-05", "COLOUR", "Q8; Q22–Q25", f"written: the customer's business is credited in the best by {s[5]['written_best_plus'][0].split(';')[0].split(' ')[1]} and blamed in the worst by "
              f"{s[5]['written_worst_minus'][0].split(';')[0].split(' ')[1]}; the vendor's products {s[5]['written_best_plus'][0].split('K1 ')[1].split(';')[0]} and "
              f"{s[5]['written_worst_minus'][0].split('K1 ')[1].split(';')[0]}"))
    # PT30 — new: groups keep their places along the gates
    C.append(("PT30", "L20261211-08", "SUPPORTS", "Q1–Q19 (17 questions)", f"Procrustes concordance beyond the within-dimension null after BH in {s[8]['concordant_bh_2axes'][0]} of {s[8]['pairs'][0]} pairs "
              f"({s[8]['concordant_bh_2axes'][1].split('; ', 1)[1]}); {s[8]['same_gate_vs_cross_gate_excess'][0]}; Spearman of excess with gate distance {s[8]['excess_vs_gate_distance_spearman'][0]}"))
    C.append(("PT30", "L20261211-09", "ROBUSTNESS", "Q1–Q19 (17 questions)", f"the same pairs as a network: {s[9]['communities_ANSWERS'][0]}"))
    # PT31 — new: teaching from their problem vs changing their mind
    C.append(("PT31", "L20261211-02", "SUPPORTS", "Q13; Q11", f"{s[2]['P3_all'][0]} ({s[2]['P3_groups'][0]}); {s[2]['P1_all'][0]} ({s[2]['P1_groups'][0]}); {s[2]['P6_all'][0]} "
              f"(separated for all 319)"))
    # PT32 — new: business problem opens every door, IT problem only IT's
    C.append(("PT32", "L20261211-04", "SUPPORTS", "Q7", f"ITDM: {s[4]['itdm_q7_2_q7_3'][0]} ({s[4]['itdm_q7_2_q7_3'][1]}); BDM: {s[4]['bdm_q7_2_q7_3'][0]} ({s[4]['bdm_q7_2_q7_3'][1]}); "
              f"Q7_3 by function {s[4]['function_q7_3'][1]}; Q7_2 by function {s[4]['function_q7_2'][1]}; within levels: {s[4]['level_pairs'][0][:200]}"))
    # PT33 — new: whom you ask about shapes the answer (written)
    C.append(("PT33", "L20261211-06", "SUPPORTS", "Q21–Q25", f"τ(attribution | team vs person) {s[6]['tau_team_person'][0].split('attribution ')[1].split(';')[0]}, τ(gate | team vs person) "
              f"{s[6]['tau_team_person'][0].split('gate ')[1].split(';')[0]}; τ(… | best vs worst): attribution {s[6]['tau_best_worst'][0].split('attribution ')[1].split(';')[0]}, gate "
              f"{s[6]['tau_best_worst'][0].split('gate ')[1].split(';')[0]}, behaviour {s[6]['tau_best_worst'][0].split('behaviour ')[1]}, highest means-end rung "
              f"{s[6]['tau_best_worst'][0].split('meansend ')[1].split(';')[0]}"))
    # PT34 — new: the lab joins by gate, the answers do not
    C.append(("PT34", "L20261211-09", "SUPPORTS", "Q1–Q25 (networks)", f"partition agreement with the gates: {s[9]['partition_agreement'][0].split('; ')[2]}; {s[9]['partition_agreement'][0].split('; ')[5]}; "
              f"{s[9]['partition_agreement'][0].split('; ')[4]}; answers' links in neither the design nor the readings: {s[9]['answers_links_neither_design_nor_readings'][0]}"))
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
            why += "; rests on one day's group maps (L20261211-08), read twice"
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
    runs = ["P6.S10", "Phase 5", "2026-12-03", "2026-12-04", "2026-12-05", "2026-12-06", "2026-12-07", "2026-12-08", "2026-12-09", "2026-12-10", lc.RUN]
    cols = []
    for rn in runs:
        cols += [c for c in sorted(M[M.run == rn].output_id.unique()) if c not in cols]
    fig, ax = plt.subplots(figsize=(28, 16.5))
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
    ax.set_title(f"Patterns × outputs after nine runs: {len(em)} of {len(P)} readings recur from another vantage on other questions (emerging)", loc="left", fontsize=10.5, pad=80)
    fig.text(0.01, 0.025, "S supports (own data)   R robustness (same answers, another view)   M mirror (valued side; not counted)   c colour (written beside structured; never counts)   "
             "× contrasts / limits (signal)   W withdrawn at review   · 'direction only': no supporting or robustness cell rests on a corrected test or worst-case bound (INFERRED)",
             fontsize=8)
    lc.footer(fig, f"{OID} · LM04 conceptually ordered meta-matrix (Miles, Huberman & Saldaña 2014) — method candidate, status rule unchanged from 2026-12-04 · earlier cells "
              f"read unchanged from inputs/from_2026-12-10/ · every cell's evidence is in outputs/{OID}_meta_matrix.csv · statements INFERRED", y=0.008)
    lc.save(fig, f"{OID}_meta_matrix.svg")
    print(P[["pattern_id", "status", "status_previous", "tested_INFERRED", "status_reason"]].to_string())


if __name__ == "__main__":
    main()
