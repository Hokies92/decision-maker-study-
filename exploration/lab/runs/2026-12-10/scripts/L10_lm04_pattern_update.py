#!/usr/bin/env python3
"""L20261210-10 — LM04 conceptually ordered meta-matrix, updated: which readings now recur from another vantage point, on
other questions, after today's analyses — and which met a contrast?

Method: LM04 (method candidate, exploration/lab/method_candidates.csv), unchanged since 2026-12-04 so that status is comparable
across runs (Miles, Huberman & Saldaña 2014, ch. 7–8). Carried from L20261209-10 (commit a7a86ef) with today's cells. Patterns
are rows, outputs are columns; each cell holds the evidence (read from the output's committed data file) and a role fixed in
advance:
    SUPPORTS    the output's own data show the pattern's direction
    ROBUSTNESS  the same answers as an earlier supporting cell, seen another way — strengthens, does not count as recurrence
    MIRROR      the valued side beside a pattern about what is received — shown, never subtracted (R01), never counted
    COLOUR      written answers beside a structured pattern, or structured beside a written one — never counts (Scott, 2026-12-03)
    CONTRASTS   a limit or the opposite; a contrast between answer forms is signal, not refutation
    WITHDRAWN   founding claim withdrawn at review
Same answers (strict, since 2026-12-05): a new cell is ROBUSTNESS, not SUPPORTS, when the items it reads already support the
same pattern in an earlier cell. Only cells on items not yet supporting the pattern can raise its count.
Status rule (2026-12-04, unchanged): EMERGING when SUPPORTS cells come from >= 2 outputs that differ in (operation, line of
demarcation) AND rest on >= 2 different source questions; WITHDRAWN when the founding claim was withdrawn; else CANDIDATE.
'tested' column (since 2026-12-06, reported, not used for status): whether at least one SUPPORTS or ROBUSTNESS cell rests on a
Benjamini–Hochberg-corrected test, a null band or a separation beyond the worst-case standard error (judgement, INFERRED).
Earlier cells are read unchanged from inputs/from_2026-12-09/L20261209-10_meta_matrix.csv (source commit in inputs/inputs_manifest.csv).
Today (INFERRED): four new candidate patterns (PT26–PT29); every new cell for PT02 reads items that already support it except
L20261210-08 on Q11 (SUPPORTS, Q11 only). Statements are INFERRED.
Writes outputs/L20261210-10_meta_matrix.csv, outputs/L20261210-10_meta_matrix.svg, outputs/L20261210-10_summary.csv and
exploration/lab/patterns.csv.
Usage: python3 -I exploration/lab/runs/2026-12-10/scripts/L10_lm04_pattern_update.py  (after L01–L09)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261210-10"
INP = "exploration/lab/runs/2026-12-10/inputs/from_2026-12-09/"
TD = "exploration/lab/runs/2026-12-10/outputs/"
PREV_META = "L20261209-10_meta_matrix.csv"
TODAY = {
    "L20261210-01": ("inversion; mirror; rotation", "the performance refused (conversation, not PowerPoint) vs substance; differentiator vs important; every non-overlapping dimension", TD + "L20261210-01_q13_by_group.csv"),
    "L20261210-02": ("translation", "role level (manager → C-level) and the other ordered lines, on accepting an appointment", TD + "L20261210-02_trend_tests.csv"),
    "L20261210-03": ("inversion; rotation", "decision-makers whose companies sell to businesses (vendors themselves) vs those selling to consumers; against every other line", TD + "L20261210-03_divergence.csv"),
    "L20261210-04": ("mirror; inversion", "what can be shown in the sale vs what shows only in the relationship (Baseline) beside what salespeople arrive prepared with (Agree)", TD + "L20261210-04_q1_signals.csv"),
    "L20261210-05": ("mirror", "best ↔ worst ↔ abstract (written): one behaviour, teaching, as effective vs ineffective incident", TD + "L20261210-05_incidents.csv"),
    "L20261210-06": ("rotation; mirror", "the vendor's sales team vs the person, best vs worst (written; SERVQUAL)", TD + "L20261210-06_servqual.csv"),
    "L20261210-07": ("inversion; translation", "the vendor's segment (persona) vs the decision-maker's answer, every field × every non-overlapping dimension, gates Baseline → Case", TD + "L20261210-07_tau.csv"),
    "L20261210-08": ("translation; rotation", "types by what is valued: Baseline (Q1) → Agree (Q11), clustering vs noise", TD + "L20261210-08_clusters.csv"),
    "L20261210-09": ("rotation; inversion", "the whole sample's order vs each segment's order, every within-question item pair", TD + "L20261210-09_pairs.csv"),
    # an earlier output re-read today as context (operation and line as catalogued on 2026-12-09)
    "L20261209-01": ("inversion; rotation", "vendor's measure (the demo) vs decision-maker's problem, in every non-overlapping dimension", INP + "L20261209-01_summary.csv"),
}
NEW_PATTERNS = {
    "PT26": "The form of the meeting does not set a vendor apart either way: neither the performance (a compelling demo or conversation) nor its refusal ('a conversation, not a PowerPoint presentation') — what sets a vendor apart is substance: well structured and to the point, about the business problem",
    "PT27": "Teaching cuts both ways: decision-makers recall it as insight and new ideas among their best vendors, and as condescension, not listening and disrespect among their worst",
    "PT28": "Decision-makers whose own companies sell to businesses — vendors themselves — answer about vendors almost exactly as everyone else does",
    "PT29": "What a salesperson could show in the sale is what decision-makers most want, and what salespeople least often arrive with: understanding of the business leads what makes a vendor strategic, while preparation on the customer's own business trails preparation on the vendor's own products (two questions, side by side, never compared)",
}
WRITTEN_ONLY = {"PT08", "PT09", "PT14", "PT17", "PT20", "PT22", "PT25", "PT27"}
TESTED_PRIOR = {("PT01", "L20261204-02"), ("PT02", "S10 IS04"), ("PT02", "V01 (12-03 review)"), ("PT02", "L20261204-05"), ("PT02", "L20261204-08"),
                ("PT02", "L20261205-01"), ("PT04", "L20261204-05"), ("PT05", "V01 (12-03 review)"), ("PT07", "V01 (12-03 review)"), ("PT07", "L20261204-01"),
                ("PT07", "L20261204-08"), ("PT10", "L20261204-08"), ("PT11", "V01 (12-03 review)"), ("PT14", "L20261205-06"),
                ("PT10", "L20261206-07"), ("PT13", "L20261206-07"), ("PT02", "L20261206-07"), ("PT07", "L20261206-02"), ("PT18", "L20261206-04"), ("PT18", "L20261206-07"),
                ("PT17", "L20261206-05"), ("PT17", "L20261206-06"), ("PT08", "L20261206-06"),
                ("PT03", "L20261207-03"), ("PT14", "L20261207-05"), ("PT20", "L20261207-04"),
                ("PT05", "L20261208-02"), ("PT21", "L20261208-01"),
                # carried from 2026-12-09 (TESTED_TODAY of L20261209-10)
                ("PT23", "L20261209-01"), ("PT23", "L20261208-02"), ("PT24", "L20261209-02"), ("PT02", "L20261209-06")}
TESTED_TODAY = {("PT02", "L20261210-07"), ("PT02", "L20261210-03"), ("PT02", "L20261210-08"), ("PT02", "L20261210-09"), ("PT07", "L20261210-07"),
                ("PT07", "L20261210-09"), ("PT01", "L20261210-04"), ("PT26", "L20261210-01"), ("PT27", "L20261210-05"), ("PT28", "L20261210-03"),
                ("PT29", "L20261210-04"), ("PT25", "L20261210-06"), ("PT11", "L20261210-01")}


def summ(oid, folder=TD):
    s = pd.read_csv(lc.ROOT / f"{folder}{oid}_summary.csv", keep_default_na=False, dtype=str)
    return {r.metric: (r.value, r.note) for r in s.itertuples()}


def today_cells():
    C = []
    s = {i: summ(f"L20261210-{i:02d}") for i in range(1, 10)}
    # PT01 — the room organised around the vendor (received): Q8 again, beside Q1
    C.append(("PT01", "L20261210-04", "ROBUSTNESS", "Q8", f"Q8 'Frequently' (all 319): {s[4]['received_all'][0]}; Q8_1 first of the three in {s[4]['received_ref_first_groups'][0]} of "
              f"{s[4]['groups_usable'][0]} groups and above both customer items beyond the worst-case SE in {s[4]['received_ref_above_both_separated'][0]}"))
    # PT02 — the experience is largely shared; differences mainly at Access, mainly by geography
    C.append(("PT02", "L20261210-07", "ROBUSTNESS", "Q2–Q20", f"knowing the segment removes a median {float(s[7]['tau_median_all'][0]) * 100:.1f}% of the error in guessing an answer "
              f"(max {float(s[7]['tau_max'][0]) * 100:.1f}%, {s[7]['tau_max'][1]}); beyond the null after BH in {s[7]['beyond_null_bh'][0]} of {s[7]['cells'][0].split(' ')[0]} cells; {s[7]['by_gate'][0]}"))
    C.append(("PT02", "L20261210-03", "ROBUSTNESS", "Q2–Q20", f"group × item divergence beyond the null p95 by gate: {s[3]['beyond_p95_by_gate_all_lines'][0]}; geography alone: {s[3]['beyond_p95_by_gate_geography'][0]}"))
    C.append(("PT02", "L20261210-09", "ROBUSTNESS", "Q1; Q3; Q4; Q7; Q8; Q11; Q12; Q13; Q15; Q19", f"of {s[9]['pairs_ordered_all'][0]} item orders the whole sample holds, {s[9]['ordered_pairs_with_robust_reversal'][0]} are reversed "
              f"by any segment beyond the worst-case SE ({s[9]['robust_reversals'][0]} of {s[9]['looks'][0]} looks)"))
    C.append(("PT02", "L20261210-08", "SUPPORTS", "Q11", f"valuable-meeting profiles (Q11): best k {s[8]['Q11_best_k'][0]}, {s[8]['Q11_best_k'][1]}; clusters {s[8]['Q11_cluster_sizes'][0]}"))
    C.append(("PT02", "L20261210-08", "ROBUSTNESS", "Q1", f"strategic-provider profiles (Q1): best k {s[8]['Q1_best_k'][0]}, {s[8]['Q1_best_k'][1]}; clusters {s[8]['Q1_cluster_sizes'][0]}"))
    C.append(("PT02", "L20261210-04", "ROBUSTNESS", "Q1", f"Q1_3 or Q1_2 is the most-chosen strategic quality in {s[4]['groups_q1_3_or_q1_2_lead'][0]} of {s[4]['groups_usable'][0]} groups ({s[4]['leader_by_group'][0]})"))
    C.append(("PT02", "L20261210-01", "ROBUSTNESS", "Q13", f"Q13 most-often differentiator by group: {s[1]['leader_topbox_by_group'][0]} (of {s[1]['groups_usable'][0]})"))
    # PT07 — geography is the line along which groups differ most
    C.append(("PT07", "L20261210-07", "ROBUSTNESS", "Q2–Q20", f"median tau by line: {s[7]['by_dimension_median'][0].split('; ')[0]} highest; {s[7]['beyond_null_bh'][1][:160]}"))
    C.append(("PT07", "L20261210-03", "ROBUSTNESS", "Q2–Q20", f"line rank by share of cells beyond the null p95: {'; '.join(s[3]['lines_by_share_beyond_p95'][0].split('; ')[:3])}"))
    C.append(("PT07", "L20261210-09", "ROBUSTNESS", "Q1", f"the only robust reversals of a whole-sample order: {s[9]['reversals_list'][0]}"))
    C.append(("PT07", "L20261210-08", "ROBUSTNESS", "Q1", f"the one group outside the main Q1 cluster: {s[8]['Q1_small_cluster_profile'][0]}"))
    # PT11 — teaching table stakes; business problem sets apart (Q13 again)
    C.append(("PT11", "L20261210-01", "ROBUSTNESS", "Q13", f"differentiator shares (all 319): {s[1]['all_topbox'][0]}"))
    C.append(("PT11", "L20261210-05", "COLOUR", "Q21–Q25", f"written: effective teaching incidents best {s[5]['effective_by_frame'][0].split('; ')[1]}, worst {s[5]['effective_by_frame'][0].split('; ')[2]}; "
              f"ineffective worst {s[5]['ineffective_by_frame'][0].split('; ')[2]}"))
    # PT20 — the worst is not the mirror of the best (written)
    C.append(("PT20", "L20261210-05", "ROBUSTNESS", "Q22–Q25", f"teaching appears as different behaviours on each side: best {s[5]['codes_best'][0][:120]}; worst {s[5]['codes_worst'][0][:140]}"))
    C.append(("PT20", "L20261210-06", "CONTRASTS", "Q22–Q25", f"at the level of service dimensions the two sides share one language: empathy leads in every frame ({s[6]['leading_dimension'][0]}); separated: {s[6]['separated_contrasts'][1]}"))
    # PT23 — what the salesperson performs ranks last
    C.append(("PT23", "L20261210-01", "CONTRASTS", "Q13", f"the item that refuses the performance also ranks last as a differentiator: Q13_1 rank {s[1]['focus_all_rank_topbox'][0]} of 9 ({s[1]['focus_all_rank_topbox'][1]}); "
              f"by group {s[1]['focus_rank_topbox_by_group'][0]}"))
    # PT24 — referral direction; C-level exception
    C.append(("PT24", "L20261210-02", "CONTRASTS", "Q7", f"on accepting an appointment through a trusted colleague's referral (Q7_4), level runs {s[2]['q7_4_by_level'][0]} — a rise toward C-level ({s[2]['q7_4_level_trend'][0]}), "
              "no step at the top; the C-level exception is not visible from this side"))
    # PT25 — team vs person (written)
    C.append(("PT25", "L20261210-06", "ROBUSTNESS", "Q22–Q25", f"SERVQUAL: {s[6]['separated_contrasts'][1]} (beyond the worst-case SE); {s[6]['level_contrasts_separated'][0]} level and {s[6]['frame_contrasts_separated'][0]} frame contrasts separated of {s[6]['contrasts'][0]}"))
    # PT26 — new: form of the meeting does not differentiate either way
    C.append(("PT26", "L20261210-01", "SUPPORTS", "Q13", f"Q13_1 'conversation, not a PowerPoint' is last of nine as a differentiator for all 319 ({s[1]['focus_all_rank_topbox'][1]}) and in "
              f"{s[1]['focus_rank_topbox_by_group'][0].split('rank 9: ')[1]} of {s[1]['groups_usable'][0]} groups; most often a differentiator: {s[1]['leader_topbox_by_group'][0]}"))
    C.append(("PT26", "L20261209-01", "COLOUR", "Q11", "(earlier output, re-read as context only) the compelling demo is the least chosen mark of a valuable meeting — the performance side of the same claim, already behind PT23"))
    # PT27 — new: teaching cuts both ways (written)
    C.append(("PT27", "L20261210-05", "SUPPORTS", "Q22–Q25", f"effective teaching incidents: {s[5]['effective_best_vs_worst'][0]} best vs worst ({s[5]['effective_best_vs_worst'][1]}); ineffective: {s[5]['ineffective_worst_vs_best'][0]} worst vs best "
              f"({s[5]['ineffective_worst_vs_best'][1]})"))
    C.append(("PT27", "L20261210-01", "COLOUR", "Q13", f"survey beside it: 'Changes my mind or teaches me' (Q13_8) is second-last as a differentiator and last as important at all ({s[1]['all_top2'][0].split('; ')[-1]})"))
    # PT28 — new: vendors on the receiving end
    C.append(("PT28", "L20261210-03", "SUPPORTS", "Q2–Q20", f"sells-to groups beyond the null p95 on {s[3]['sellsto_beyond_null_p95'][0]} of {s[3]['sellsto_cells'][0]} item cells ({s[3]['sellsto_beyond_null_p95'][1]}); BH: {s[3]['sellsto_significant_bh'][0]}; "
              f"line rank {s[3]['sellsto_line_rank'][0]}; by group {s[3]['sellsto_by_group'][0]}"))
    C.append(("PT28", "L20261210-07", "CONTRASTS", "Q3", f"one exception: {s[7]['beyond_null_bh'][1].split('; ')[1]} (beyond the null after BH)"))
    # PT29 — new: what can be shown in the sale is wanted and least received (two questions side by side)
    C.append(("PT29", "L20261210-04", "SUPPORTS", "Q1; Q8", f"Q1 (Baseline): {s[4]['all_q1'][0].split('; ')[0]} first ({s[4]['all_q1_classes'][0].split('; ')[0]}); Q8 (Agree): {s[4]['received_all'][0]}; "
              f"Q8_1 above both customer items beyond the worst-case SE in {s[4]['received_ref_above_both_separated'][0]} of {s[4]['groups_usable'][0]} groups (no arithmetic across Q1 and Q8)"))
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
        if pid in pats_prev.index and isinstance(pats_prev.loc[pid, "status_reason"], str) and "statement restated" in pats_prev.loc[pid, "status_reason"]:
            why += "; " + pats_prev.loc[pid, "status_reason"].split("; ", 1)[1] if "; statement restated" in pats_prev.loc[pid, "status_reason"] else ""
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
        ["outputs", M.output_id.nunique(), f"across: {', '.join(sorted(M.run.unique()))}"],
    ])

    # ---- visual: patterns × outputs, one glyph per cell (letters, not colour alone)
    lc.setup_plot()
    runs = ["P6.S10", "Phase 5", "2026-12-03", "2026-12-04", "2026-12-05", "2026-12-06", "2026-12-07", "2026-12-08", "2026-12-09", lc.RUN]
    cols = []
    for rn in runs:
        cols += [c for c in sorted(M[M.run == rn].output_id.unique()) if c not in cols]
    fig, ax = plt.subplots(figsize=(26, 15))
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
    ax.set_title(f"Patterns × outputs after eight runs: {len(em)} of {len(P)} readings recur from another vantage on other questions (emerging)", loc="left", fontsize=10.5, pad=80)
    fig.text(0.01, 0.025, "S supports (own data)   R robustness (same answers, another view)   M mirror (valued side; not counted)   c colour (written beside structured; never counts)   "
             "× contrasts / limits (signal)   W withdrawn at review   · 'direction only': no supporting or robustness cell rests on a corrected test or worst-case bound (INFERRED) · "
             "an earlier output re-read today sits in its own run's column", fontsize=8)
    lc.footer(fig, f"{OID} · LM04 conceptually ordered meta-matrix (Miles, Huberman & Saldaña 2014) — method candidate, status rule unchanged from 2026-12-04 · earlier cells "
              "read unchanged from inputs/from_2026-12-09/ · every cell's evidence is in outputs/L20261210-10_meta_matrix.csv · statements INFERRED", y=0.008)
    lc.save(fig, f"{OID}_meta_matrix.svg")
    print(P[["pattern_id", "status", "status_previous", "tested_INFERRED", "status_reason"]].to_string())


if __name__ == "__main__":
    main()
