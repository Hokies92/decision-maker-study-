#!/usr/bin/env python3
"""L20261217-10 — LM04 conceptually ordered meta-matrix, updated: which readings now recur from another vantage point, on other
questions, after today's analyses — and which met a contrast?

Method: LM04 (method candidate, exploration/lab/method_candidates.csv), unchanged since 2026-12-04 so that status is comparable
across runs (Miles, Huberman & Saldaña 2014, ch. 7–8). Carried from L20261216-10 (commit b5473f4) with today's cells. Patterns are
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
Earlier cells are read unchanged from inputs/from_2026-12-16/L20261216-10_meta_matrix.csv (source commit in inputs/inputs_manifest.csv).
Today (INFERRED): four new patterns (PT60–PT63); roles of every new cell are authored below with the evidence read from today's summary
files. Statements are INFERRED.
Writes outputs/L20261217-10_meta_matrix.csv, outputs/L20261217-10_meta_matrix.svg, outputs/L20261217-10_summary.csv and
exploration/lab/patterns.csv.
Usage: python3 -I exploration/lab/runs/2026-12-17/scripts/L10_lm04_pattern_update.py  (after L01–L09)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261217-10"
INP = "exploration/lab/runs/2026-12-17/inputs/from_2026-12-16/"
TD = "exploration/lab/runs/2026-12-17/outputs/"
PREV_META = "L20261216-10_meta_matrix.csv"
_A = pd.read_csv(lc.RUNDIR / "analyses.csv", keep_default_na=False)
TODAY = {r.output_id: (r.operation, r.line_of_demarcation, r.outputs.split("; ")[0]) for r in _A.itertuples() if r.output_id.startswith("L") and r.output_id != OID and r.lane in ("analytical", "holistic")}
NEW_PATTERNS = {
    "PT60": "The questionnaire is silent where decision-makers are loudest at the Case gate: no structured question asks about price, the behaviour they name most there, while the things it does ask about the case — who builds it, sharing the material, a way to keep proving value — are what decision-makers barely write about",
    "PT61": "For decision-makers price is tied to what is delivered, not to the vendor's case: price and value for money is a hub of what they write, named with keeping promises and product quality well beyond chance, almost never with quantified value or proof",
    "PT62": "Knowing a decision-maker's segment barely tells a vendor what they will say: inside the vendor's segments answers are about as spread out as in random groups of the same size, and the segments do not form types by why decisions stall",
    "PT63": "The lab's evidence links questions the design did not: most of the weight of the patterns' links joins questions the instrument never linked, mostly across a gate — the heaviest joins what salespeople arrive with (Q8, Agree) to what sets a meeting apart (Q13, Vision)",
}
WRITTEN_ONLY = {"PT08", "PT09", "PT14", "PT17", "PT20", "PT22", "PT25", "PT27", "PT33", "PT38", "PT40", "PT44", "PT46", "PT50", "PT56", "PT61"}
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
                ("PT59", "L20261216-09")}

TESTED_TODAY = {("PT24", "L20261217-01"), ("PT18", "L20261217-02"), ("PT02", "L20261217-02"), ("PT57", "L20261217-02"), ("PT28", "L20261217-02"),
                ("PT02", "L20261217-04"), ("PT54", "L20261217-04"), ("PT62", "L20261217-05"), ("PT02", "L20261217-05"), ("PT07", "L20261217-05"),
                ("PT61", "L20261217-06"), ("PT10", "L20261217-08"), ("PT43", "L20261217-08"), ("PT55", "L20261217-08"), ("PT13", "L20261217-08"),
                ("PT62", "L20261217-09"), ("PT37", "L20261217-09"), ("PT04", "L20261217-09")}


def summ(oid, folder=TD):
    s = pd.read_csv(lc.ROOT / f"{folder}{oid}_summary.csv", keep_default_na=False, dtype=str)
    return {r.metric: (r.value, r.note) for r in s.itertuples()}


def today_cells():
    C = []
    s = {i: summ(f"L20261217-{i:02d}") for i in range(1, 10)}
    # L01 — referral up vs down the org chart (Q4), every group
    C.append(("PT24", "L20261217-01", "ROBUSTNESS", "Q4", f"superior above subordinate ('Frequently') in {s[1]['superior_higher_topbox'][0]} of {s[1]['groups_read'][0]} groups; beyond the worst-case bound in "
              f"{s[1]['robust_topbox'][0]} (top two {s[1]['robust_top2'][0]}); subordinate robustly higher: {s[1]['robust_subordinate_higher'][0]}; by level: {s[1]['level_topbox'][0]} (gap {s[1]['level_gap'][0]})"))
    # L02 — Q2 by segment (BY02)
    C.append(("PT18", "L20261217-02", "ROBUSTNESS", "Q2", f"'significantly more' by contact frequency: {s[2]['contactfreq'][0]}; decisive pairs: {s[2]['decisive_pairs'][0][:260]}"))
    C.append(("PT02", "L20261217-02", "ROBUSTNESS", "Q2", f"Baseline: {s[2]['decisive'][0]} of {s[2]['pairs'][0]} within-dimension pairs decisive ({s[2]['decisive'][1]}); by key: {s[2]['by_dimension'][0][:220]}"))
    C.append(("PT57", "L20261217-02", "ROBUSTNESS", "Q2", f"by industry no pair decisive on Q2 (by key: {s[2]['by_dimension'][0].split('Industry')[1].split(';')[0].strip(' —')})"))
    C.append(("PT28", "L20261217-02", "CONTRASTS", "Q2", f"one decisive pair by whom the company sells to: {'; '.join(x for x in s[2]['decisive_pairs'][0].split('; ') if 'Mostly businesses' in x)} (all five: {s[2]['sellsto'][0]})"))
    # L03 — joint display at the Case gate
    C.append(("PT60", "L20261217-03", "SUPPORTS", "Q12; Q18; Q19; Q21–Q25", f"price (no structured item): {s[3]['D_written'][1][:160]}; asked in the survey: Q18 self-built {s[3]['A_structured'][0]}, Q12_3 {s[3]['B_structured'][0]}, "
              f"Q19_6 {s[3]['C_structured'][0]}; written about: quantifies value {s[3]['A_written'][0]} answers, helps sell internally {s[3]['B_written'][0]}, the vendor's case words {s[3]['C_written'][0]}; judgements: {s[3]['judgements'][0]}"))
    C.append(("PT56", "L20261217-03", "ROBUSTNESS", "Q21–Q25", f"price named in {s[3]['D_written'][0]} answers ({s[3]['D_written'][1][:200]}); quantifies the value {s[3]['A_written'][0]}"))
    # L04 — Q11 by level
    C.append(("PT02", "L20261217-04", "ROBUSTNESS", "Q11", f"what makes a meeting valuable by level: BH < 0.05 {s[4]['bh_below_05'][0]} of {s[4]['tests'][1].split('R15 ok in ')[1].split(';')[0]}; unadjusted {s[4]['unadjusted_below_05'][0]} (chance {s[4]['expected_by_chance'][0]})"))
    C.append(("PT54", "L20261217-04", "ROBUSTNESS", "Q11", f"level, within combined, IT and business, separates no Q11 option after BH ({s[4]['bh_below_05'][0]})"))
    C.append(("PT23", "L20261217-04", "ROBUSTNESS", "Q11", f"the demo ranks last overall ({s[4]['all_319_rank'][0]}) and at every level: {s[4]['demo_q11_6_by_level'][0]}"))
    # L05 — entropy inside segments
    C.append(("PT62", "L20261217-05", "SUPPORTS", "Q2; Q3; Q4; Q5; Q6; Q8; Q9; Q10; Q12; Q13; Q14; Q16; Q17; Q18; Q19; Q20",
              f"segment × question cells more uniform than random groups: {s[5]['more_uniform'][0]} of {s[5]['cells'][0]} ({s[5]['more_uniform'][1]}); more spread out: {s[5]['more_diverse'][0]} ({s[5]['more_diverse'][1]}); BH: {s[5]['bh_uniform_below_05'][0]}"))
    C.append(("PT02", "L20261217-05", "ROBUSTNESS", "Q2–Q20", f"by gate: {s[5]['by_gate'][0]}"))
    C.append(("PT07", "L20261217-05", "ROBUSTNESS", "Q2–Q20", f"by key: {s[5]['by_dimension'][0][:300]}"))
    C.append(("PT54", "L20261217-05", "ROBUSTNESS", "Q2–Q20", f"function: {s[5]['by_dimension'][0].split(';')[0]}; levels: {'; '.join(s[5]['by_dimension'][0].split('; ')[1:4])}"))
    C.append(("PT57", "L20261217-05", "ROBUSTNESS", "Q2–Q20", f"industry: {s[5]['by_dimension'][0].split('; ')[-1]}"))
    # L06 — price in the written network
    C.append(("PT61", "L20261217-06", "SUPPORTS", "Q21–Q25", f"price answers {s[6]['price_answers'][0]}; strength rank {s[6]['price_strength_rank'][0]}, betweenness rank {s[6]['price_betweenness_rank'][0]}; beyond chance (BH): {s[6]['price_co_bh'][1]}; "
              f"with the vendor's case work: {s[6]['price_with_case_work'][0]}"))
    C.append(("PT56", "L20261217-06", "ROBUSTNESS", "Q21–Q25", f"price named with quantified value, proof or help selling inside: {s[6]['price_with_case_work'][0]}"))
    # L07 — design vs evidence
    C.append(("PT63", "L20261217-07", "SUPPORTS", "(lab evidence through 2026-12-16)", f"edge overlap {s[7]['edge_overlap'][0]} ({s[7]['edge_overlap'][1]}); evidence-only links {s[7]['evidence_only_links'][0]} ({s[7]['evidence_only_links'][1]}); "
              f"heaviest (emerging weight): {s[7]['evidence_only_top_emerging'][0]}"))
    C.append(("PT34", "L20261217-07", "CONTRASTS", "(lab evidence through 2026-12-16)", f"the lab's pattern links mostly cross the gates: {s[7]['evidence_only_links'][1]}; designed meaning links walked {s[7]['meaning_links_walked'][0]} of 8"))
    # L08 — level × gate divergence
    C.append(("PT10", "L20261217-08", "ROBUSTNESS", "Q3; Q5; Q6", f"the C-level departs from all 319 most at Access: {s[8]['c_level_by_gate'][0]}"))
    C.append(("PT43", "L20261217-08", "ROBUSTNESS", "Q2–Q20", f"the C-level is the level that departs most: {s[8]['combined_by_level'][0]}; published cross: {s[8]['cross_levels'][0].split(';')[0]}"))
    C.append(("PT13", "L20261217-08", "CONTRASTS", "Q3; Q4; Q5; Q6", f"at Access the vice president departs from all 319 no more than a random group: {s[8]['vp_by_gate'][0].split(';')[1].strip()}"))
    C.append(("PT55", "L20261217-08", "ROBUSTNESS", "Q19", f"at the Case gate the vice president has the highest median divergence ratio of the levels: Case{s[8]['most_divergent_by_gate'][0].split('; Case')[1]}"))
    # L09 — clustering on Q15
    C.append(("PT62", "L20261217-09", "SUPPORTS", "Q15", f"best k {s[9]['best_k'][0]} ({s[9]['best_k'][1][:40]}); null {s[9]['null_best_silhouette'][0]} ({s[9]['null_best_silhouette'][1]}); clusters: {s[9]['cluster_sizes'][0]}"))
    C.append(("PT37", "L20261217-09", "ROBUSTNESS", "Q15", f"groups per cluster: {s[9]['cluster_sizes'][0]}; all 319: {s[9]['all_319'][0]}"))
    C.append(("PT04", "L20261217-09", "CONTRASTS", "Q15", f"the only split (not beyond the null): {s[9]['smallest_cluster'][0]} — {s[9]['smallest_cluster'][1]}"))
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
        if pid == "PT60":
            why += "; structured beside written, joined by concept only — the price row has no structured item"
        if pid == "PT62":
            why += "; both supporting outputs are from one run (2026-12-17), an entropy test and a clustering on different questions — for Scott's eye"
        if pid == "PT63":
            why += "; a reading about the lab's own evidence and the instrument's design, not about decision-makers"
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
    runs = ["P6.S10", "Phase 5", "2026-12-03", "2026-12-04", "2026-12-05", "2026-12-06", "2026-12-07", "2026-12-08", "2026-12-09", "2026-12-10", "2026-12-11", "2026-12-12", "2026-12-13", "2026-12-14", "2026-12-15", "2026-12-16", lc.RUN]
    cols = []
    for rn in runs:
        cols += [c for c in sorted(M[M.run == rn].output_id.unique()) if c not in cols]
    fig, ax = plt.subplots(figsize=(42, 25))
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
    ax.set_title(f"Patterns × outputs after fifteen runs: {len(em)} of {len(P)} readings recur from another vantage on other questions (emerging)", loc="left", fontsize=10.5, pad=80)
    fig.text(0.01, 0.025, "S supports (own data)   R robustness (same answers, another view)   M mirror (valued side; not counted)   c colour (written beside structured; never counts)   "
             "× contrasts / limits (signal)   W withdrawn at review   · 'direction only': no supporting or robustness cell rests on a corrected test or worst-case bound (INFERRED)",
             fontsize=8)
    lc.footer(fig, f"{OID} · LM04 conceptually ordered meta-matrix (Miles, Huberman & Saldaña 2014) — method candidate, status rule unchanged from 2026-12-04 · earlier cells "
              f"read unchanged from inputs/from_2026-12-16/ · every cell's evidence is in outputs/{OID}_meta_matrix.csv · statements INFERRED", y=0.008)
    lc.save(fig, f"{OID}_meta_matrix.svg")
    print(P[["pattern_id", "status", "status_previous", "tested_INFERRED", "status_reason"]].to_string())


if __name__ == "__main__":
    main()
