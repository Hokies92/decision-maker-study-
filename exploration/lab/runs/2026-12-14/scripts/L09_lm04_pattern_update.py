#!/usr/bin/env python3
"""L20261214-09 — LM04 conceptually ordered meta-matrix, updated: which readings now recur from another vantage point, on other
questions, after today's analyses — and which met a contrast?

Method: LM04 (method candidate, exploration/lab/method_candidates.csv), unchanged since 2026-12-04 so that status is comparable
across runs (Miles, Huberman & Saldaña 2014, ch. 7–8). Carried from L20261213-10 (commit d3171f1) with today's cells. Patterns are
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
Earlier cells are read unchanged from inputs/from_2026-12-13/L20261213-10_meta_matrix.csv (source commit in inputs/inputs_manifest.csv).
Today (INFERRED): six new candidate patterns (PT42–PT47); roles of every new cell are authored below with the evidence read from
today's summary files. Statements are INFERRED.
Writes outputs/L20261214-09_meta_matrix.csv, outputs/L20261214-09_meta_matrix.svg, outputs/L20261214-09_summary.csv and
exploration/lab/patterns.csv.
Usage: python3 -I exploration/lab/runs/2026-12-14/scripts/L09_lm04_pattern_update.py  (after L01–L08)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261214-09"
INP = "exploration/lab/runs/2026-12-14/inputs/from_2026-12-13/"
TD = "exploration/lab/runs/2026-12-14/outputs/"
PREV_META = "L20261213-10_meta_matrix.csv"
_A = pd.read_csv(lc.RUNDIR / "analyses.csv", keep_default_na=False)
TODAY = {r.output_id: (r.operation, r.line_of_demarcation, r.outputs.split("; ")[0]) for r in _A.itertuples() if r.output_id.startswith("L") and r.output_id != OID and r.lane in ("analytical", "holistic")}
NEW_PATTERNS = {
    "PT42": "Signing authority is not at the top: of the decision-makers who authorize purchases, about four in five sit below C-level; choosing vendors and defining requirements are spread evenly from manager to C-level; only budgets and the RFP gather toward the top",
    "PT43": "C-level decision-makers report the better experience from the meeting to the case: against every other level they lean to the worse experience on few items, while every other level leans worse against someone — the 'vice-president problem' may be the top's advantage seen from below",
    "PT44": "The person who carries the relationship wins by continuity and by bringing the vendor's organisation to the customer — working their own company on the customer's behalf, a concept the lexicon records as a gap — while the sales team wins by insight, product and partnership",
    "PT45": "Who decision-makers are does not sort them the way their experience does: the types formed by the decisions they take part in (Target) match no later question's types, while the types at Access, Agree and Vision match each other — and the further apart two questions sit along the gates, the less their types match",
    "PT46": "Credit and blame land on different shoulders: putting the customer's needs before the sale and being prepared are credited to the vendor organisation when they go well and blamed on the salesperson when they go badly",
    "PT47": "The lab looks where the vendor's vocabulary points, not where decision-makers write: its most-examined concept (who the right people are) is one decision-makers never write about, while the two they write about most (what makes a vendor worth it; who carries the relationship) were examined by a handful of outputs",
}
WRITTEN_ONLY = {"PT08", "PT09", "PT14", "PT17", "PT20", "PT22", "PT25", "PT27", "PT33", "PT38", "PT40", "PT44", "PT46"}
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
                ("PT02", "L20261213-09"), ("PT07", "L20261213-09")}
TESTED_TODAY = {("PT42", "L20261214-01"), ("PT43", "L20261214-03"), ("PT12", "L20261214-04"), ("PT01", "L20261214-04"), ("PT29", "L20261214-04"),
                ("PT25", "L20261214-05"), ("PT20", "L20261214-05"), ("PT44", "L20261214-05"), ("PT44", "L20261214-07"), ("PT30", "L20261214-06"),
                ("PT34", "L20261214-06"), ("PT45", "L20261214-06")}


def summ(oid, folder=TD):
    s = pd.read_csv(lc.ROOT / f"{folder}{oid}_summary.csv", keep_default_na=False, dtype=str)
    return {r.metric: (r.value, r.note) for r in s.itertuples()}


def today_cells():
    C = []
    s = {i: summ(f"L20261214-{i:02d}") for i in range(1, 9)}
    # PT42 — new: authority not at the top (Target)
    C.append(("PT42", "L20261214-01", "SUPPORTS", "S5", f"authorizers by level {s[1]['authorizers_by_level'][0]} (of {s[1]['authorizers'][0]}); C-level share {s[1]['authorizers_c_level_share'][0]} "
              f"({s[1]['authorizers_c_level_share'][1]}); choosing by level {s[1]['choosing_by_level'][0]}; requirements {s[1]['requirements_by_level'][0]}; budgets {s[1]['budgets_by_level'][0]}"))
    # PT35 — rotated from 'sets apart' to 'valuable': a limit
    C.append(("PT35", "L20261214-02", "CONTRASTS", "Q8; Q11", f"rotated to what makes a meeting valuable, the tilt is negative in direction but holds on neither pair: Q11_3 × Q8_5 {s[2]['issues'][0]} ({s[2]['issues'][1].split(';')[0]}); "
              f"Q11_5 × Q8_4 {s[2]['role'][0]} ({s[2]['role'][1].split(';')[0]}) — scarcity bears on what sets a vendor apart, not (detectably) on what makes a meeting worth it"))
    # PT39 — vice presidents lean worse: merged without a dependence assumption
    C.append(("PT39", "L20261214-03", "CONTRASTS", "Q8; Q9; Q12; Q14; Q17; Q18", f"vice presidents {s[3]['vp_all'][0]}; merged ({s[3]['vp_all'][1]}); smallest valid merger {s[3]['vp_valid_merged_p'][0]} "
              f"({s[3]['vp_valid_merged_p'][1]}); control: {s[3]['control_levels'][0]}; IT: {s[3]['control_it'][0]} — the lean is not particular to vice presidents"))
    # PT43 — new: C-level reports the better experience
    C.append(("PT43", "L20261214-03", "SUPPORTS", "Q8; Q9; Q12; Q14; Q17; Q18", f"each level as focal group, comparisons leaning worse: {s[3]['control_levels'][0]}; within IT: {s[3]['control_it'][0]}"))
    # PT12 — 'occasionally' (posterior threshold on the same answers)
    C.append(("PT12", "L20261214-04", "ROBUSTNESS", "Q3; Q4; Q8; Q9; Q10; Q16", f"'Occasionally' credibly the largest answer (P >= 0.975) for {s[4]['all_319_received_credibly_modal'][0]} of 8 received items and "
              f"{s[4]['all_319_done_credibly_modal'][0]} of 12 done by decision-makers (all 319); groups, received: {s[4]['groups_received'][0]}"))
    C.append(("PT12", "L20261214-04", "CONTRASTS", "Q3; Q8", f"not every frequency answer is 'occasionally': 'Frequently' is the largest for {s[4]['frequently_modal_all_319'][0]} — the salesperson's own products (Q8_1) and the decision-maker's response to phone and email"))
    # PT01 / PT29 — own products frequent, the customer's business occasional (same Q8 answers)
    C.append(("PT01", "L20261214-04", "ROBUSTNESS", "Q8", f"Q8_1 (their own company and products) is the only received item where 'Frequently' is credibly the largest answer; every customer-side Q8 item is credibly 'Occasionally' in all 319 except Q8_2 (unsettled)"))
    C.append(("PT29", "L20261214-04", "ROBUSTNESS", "Q8", f"own products 'Frequently' modal ({s[4]['frequently_modal_all_319'][0].split(';')[0]}); the customer's business, role, issues: 'Occasionally' modal ({s[4]['all_319_received'][0]})"))
    # PT25 — team vs person judged differently (same written answers)
    C.append(("PT25", "L20261214-05", "ROBUSTNESS", "Q22–Q25", f"team satisfiers: {s[5]['team_satisfiers'][1]}; person satisfiers: {s[5]['person_satisfiers'][1]}; {s[5]['moved'][0]} of {s[5]['non_rare_behaviours'][0]} non-rare behaviours change class"))
    C.append(("PT25", "L20261214-05", "CONTRASTS", "Q22–Q25", f"putting the sale first is a dissatisfier for the team and the person alike (team: {s[5]['team_dissatisfiers'][1]}; person: {s[5]['person_dissatisfiers'][1]})"))
    # PT20 — worst not the mirror of the best (same written answers)
    C.append(("PT20", "L20261214-05", "ROBUSTNESS", "Q22–Q25", f"within team and within person: no behaviour is a satisfier on one side and a dissatisfier on the other ({s[5]['opposite_class'][0]}); satisfiers and dissatisfiers are different behaviours"))
    # PT44 — new: the person wins by continuity and by bringing the vendor's organisation
    C.append(("PT44", "L20261214-05", "SUPPORTS", "Q22–Q25", f"person satisfiers: {s[5]['person_satisfiers'][1]}; team satisfiers: {s[5]['team_satisfiers'][1]}"))
    C.append(("PT44", "L20261214-07", "SUPPORTS", "Q22–Q25", f"in the best, 'brings the vendor's organisation' is pinned on the salesperson (holds after BH; {s[7]['ties_holding_bh'][1].split(';')[0]}) and continuity too; best ties: {s[7]['best_ties'][0][:240]}"))
    # PT46 — new: credit vs blame land on different shoulders
    C.append(("PT46", "L20261214-07", "SUPPORTS", "Q22–Q25", f"behaviours that change side best → worst ({s[7]['side_flips'][0]}): {s[7]['side_flips'][1]}; best vs worst sides Spearman {s[7]['side_correlation'][0]}"))
    # PT30 / PT34 / PT45 — types along the gates
    C.append(("PT30", "L20261214-06", "ROBUSTNESS", "Q1–Q19 (17 questions)", f"as types rather than maps: {s[6]['p_below_05_k3'][0]} of {s[6]['pairs'][0]} question pairs share types beyond the null ({s[6]['p_below_05_k3'][1]}); {s[6]['concordant_bh_k3'][0]} after BH; by gate distance {s[6]['by_gate_distance'][0]}"))
    C.append(("PT34", "L20261214-06", "ROBUSTNESS", "Q1–Q19 (17 questions)", f"the concordant core joins Access (Q3, Q4, Q5) with Agree (Q7, Q8, Q10, Q11) and Vision (Q12): {s[6]['concordant_bh_k3'][1]}"))
    C.append(("PT34", "L20261214-06", "CONTRASTS", "Q1–Q19 (17 questions)", f"but the answers do follow the gate order loosely: shared types fade with distance along the gates ({s[6]['by_gate_distance'][0]})"))
    C.append(("PT45", "L20261214-06", "SUPPORTS", "S5; Q1–Q19", f"Target (S5) types match later types in {s[6]['target_s5_pairs'][0]} pairs ({s[6]['target_s5_pairs'][1]}); by gate distance {s[6]['by_gate_distance'][0]}"))
    # PT09 — the vendor's reaching vocabulary absent from what decision-makers write (same lexicon codes as 'P5 lexicon pass 2')
    C.append(("PT09", "L20261214-08", "ROBUSTNESS", "Q21–Q25", "written answers coded to the Access concepts: being screened (L06) 0, introductions (L07) 0, the moment of need (L08) 5, meeting granted (L09) 2, being contacted (L05) 7 (outputs/L20261214-08_concepts.csv)"))
    # PT41 / PT47 — the lab's evidence and attention
    C.append(("PT47", "L20261214-08", "SUPPORTS", "Q21–Q25 (lexicon codes); lab catalogue", f"lab attention vs written attention Spearman {s[8]['spearman_written_vs_lab'][0]}; top lab: {s[8]['top_lab_attention'][0]}; top written: {s[8]['top_written_attention'][0]}"))
    C.append(("PT41", "L20261214-08", "ROBUSTNESS", "Q1–Q25 (networks)", f"the lab's attention follows the vendor vocabulary rather than the written answers (Spearman {s[8]['spearman_written_vs_lab'][0]}); never examined before today: {s[8]['never_examined_before_today'][1]}"))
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
            why += "; rests on the same reconstructed counts as PT39 and PT13, read with each level as the focal group"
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
    runs = ["P6.S10", "Phase 5", "2026-12-03", "2026-12-04", "2026-12-05", "2026-12-06", "2026-12-07", "2026-12-08", "2026-12-09", "2026-12-10", "2026-12-11", "2026-12-12", "2026-12-13", lc.RUN]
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
    ax.set_title(f"Patterns × outputs after twelve runs: {len(em)} of {len(P)} readings recur from another vantage on other questions (emerging)", loc="left", fontsize=10.5, pad=80)
    fig.text(0.01, 0.025, "S supports (own data)   R robustness (same answers, another view)   M mirror (valued side; not counted)   c colour (written beside structured; never counts)   "
             "× contrasts / limits (signal)   W withdrawn at review   · 'direction only': no supporting or robustness cell rests on a corrected test or worst-case bound (INFERRED)",
             fontsize=8)
    lc.footer(fig, f"{OID} · LM04 conceptually ordered meta-matrix (Miles, Huberman & Saldaña 2014) — method candidate, status rule unchanged from 2026-12-04 · earlier cells "
              f"read unchanged from inputs/from_2026-12-13/ · every cell's evidence is in outputs/{OID}_meta_matrix.csv · statements INFERRED", y=0.008)
    lc.save(fig, f"{OID}_meta_matrix.svg")
    print(P[["pattern_id", "status", "status_previous", "tested_INFERRED", "status_reason"]].to_string())


if __name__ == "__main__":
    main()
