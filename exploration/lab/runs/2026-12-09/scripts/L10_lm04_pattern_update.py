#!/usr/bin/env python3
"""L20261209-10 — LM04 conceptually ordered meta-matrix, updated: which readings now recur from another vantage point, on
other questions, after today's analyses — and which met a contrast?

Method: LM04 (method candidate, exploration/lab/method_candidates.csv), unchanged since 2026-12-04 so that status is comparable
across runs (Miles, Huberman & Saldaña 2014, ch. 7–8). Carried from L20261208-10 (commit e46b10c) with today's cells. Patterns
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
Benjamini–Hochberg-corrected test or a separation beyond the worst-case standard error (judgement, INFERRED).
Earlier cells are read unchanged from inputs/from_2026-12-08/L20261208-10_meta_matrix.csv (source commit in inputs/inputs_manifest.csv).
New today (INFERRED): PT23 is assembled across runs — one supporting cell reads an earlier output (L20261208-02, Q7; its committed
summary is snapshotted in inputs/from_2026-12-08/) and one reads today's (L20261209-01, Q11). The cross-run assembly is stated in the
report for Scott's eye. Statements are INFERRED.
Writes outputs/L20261209-10_meta_matrix.csv, outputs/L20261209-10_meta_matrix.svg, outputs/L20261209-10_summary.csv and
exploration/lab/patterns.csv.
Usage: python3 -I exploration/lab/runs/2026-12-09/scripts/L10_lm04_pattern_update.py  (after L01–L09)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261209-10"
INP = "exploration/lab/runs/2026-12-09/inputs/from_2026-12-08/"
TD = "exploration/lab/runs/2026-12-09/outputs/"
PREV_META = "L20261208-10_meta_matrix.csv"
TODAY = {
    "L20261209-01": ("inversion; rotation", "vendor's measure (the demo) vs decision-maker's problem, in every non-overlapping dimension", TD + "L20261209-01_q11_by_group.csv"),
    "L20261209-02": ("mirror; rotation", "up vs down the org chart; inside vs outside the company — at every level and in every group", TD + "L20261209-02_q4_mirror.csv"),
    "L20261209-03": ("translation; rotation", "role level (C-level → manager); function (IT vs business)", TD + "L20261209-03_tests.csv"),
    "L20261209-04": ("mirror; rotation", "best ↔ worst at two levels of the vendor: the sales team vs the person", TD + "L20261209-04_classes.csv"),
    "L20261209-05": ("identity; rotation", "the vendor's promise taken at its word, along every non-overlapping dimension", TD + "L20261209-05_q2_pooling.csv"),
    "L20261209-06": ("translation; rotation", "gates Baseline → Case; the whole vs its usual segments (every non-overlapping dimension)", TD + "L20261209-06_segmentation_gain.csv"),
    "L20261209-07": ("rotation", "every non-overlapping dimension at once (correspondence / topology) at Case", TD + "L20261209-07_inertia.csv"),
    "L20261209-09": ("mirror", "structured vs written, concept by concept, at the Case gate", TD + "L20261209-09_joint_display.csv"),
    # an earlier output read again today for a new pattern (operation and line as catalogued on 2026-12-08)
    "L20261208-02": ("rotation", "every non-overlapping dimension: own need vs the salesperson's conversation", INP + "L20261208-02_q7_by_group.csv"),
}
NEW_PATTERNS = {
    "PT23": "What the salesperson performs ranks last with decision-makers: a compelling conversation is the least given reason for taking a meeting, and a compelling presentation or demo the least given reason for calling a meeting valuable — in nearly every group",
    "PT24": "A referral moves a decision-maker according to where it comes from — a superior's more than a subordinate's, a colleague inside the company more than one outside — except at the top, where C-level decision-makers do not separate superior and subordinate",
    "PT25": "Decision-makers judge the sales team and the person differently: the team by competence and cost (knowledge, expertise vs expensive, slow, pushy), the person by whether they understand the customer's issues or put the sale first",
}
WRITTEN_ONLY = {"PT08", "PT09", "PT14", "PT17", "PT20", "PT22", "PT25"}
TESTED_PRIOR = {("PT01", "L20261204-02"), ("PT02", "S10 IS04"), ("PT02", "V01 (12-03 review)"), ("PT02", "L20261204-05"), ("PT02", "L20261204-08"),
                ("PT02", "L20261205-01"), ("PT04", "L20261204-05"), ("PT05", "V01 (12-03 review)"), ("PT07", "V01 (12-03 review)"), ("PT07", "L20261204-01"),
                ("PT07", "L20261204-08"), ("PT10", "L20261204-08"), ("PT11", "V01 (12-03 review)"), ("PT14", "L20261205-06"),
                ("PT10", "L20261206-07"), ("PT13", "L20261206-07"), ("PT02", "L20261206-07"), ("PT07", "L20261206-02"), ("PT18", "L20261206-04"), ("PT18", "L20261206-07"),
                ("PT17", "L20261206-05"), ("PT17", "L20261206-06"), ("PT08", "L20261206-06"),
                ("PT03", "L20261207-03"), ("PT14", "L20261207-05"), ("PT20", "L20261207-04"),
                # carried from 2026-12-08 (TESTED_TODAY of L20261208-10)
                ("PT05", "L20261208-02"), ("PT21", "L20261208-01")}
TESTED_TODAY = {("PT23", "L20261209-01"), ("PT23", "L20261208-02"), ("PT24", "L20261209-02"), ("PT02", "L20261209-06")}


def summ(oid, folder=TD):
    s = pd.read_csv(lc.ROOT / f"{folder}{oid}_summary.csv", keep_default_na=False, dtype=str)
    return {r.metric: (r.value, r.note) for r in s.itertuples()}


def pct(x):
    return f"{float(x) * 100:.0f}%"


def today_cells():
    C = []
    s = {i: summ(f"L20261209-{i:02d}") for i in (1, 2, 3, 4, 5, 6, 7, 9)}
    s8 = summ("L20261208-02", INP)
    m2 = pd.read_csv(lc.ROOT / TD / "L20261209-02_q4_mirror.csv")
    a2 = m2[(m2.dimension == "ALL")].set_index(["mirror", "cut"])
    g6 = pd.read_csv(lc.ROOT / TD / "L20261209-06_segmentation_gain.csv")
    i6 = pd.read_csv(lc.ROOT / TD / "L20261209-06_consensus_by_item.csv").set_index("item")
    j9 = pd.read_csv(lc.ROOT / TD / "L20261209-09_joint_display.csv").set_index("item")
    p5 = pd.read_csv(lc.ROOT / TD / "L20261209-05_q2_pooling.csv")
    cf = p5[(p5.cut == "significantly_more") & (p5.dimension == "Frequency of contact with salespeople")]
    access_beyond = g6[g6.gain_beyond_null & (g6.gate == "Access")]
    # PT01 — the room organised around the vendor (received): the valued side of the meeting
    C.append(("PT01", "L20261209-01", "MIRROR", "Q11", f"valued side: the compelling demo is the least chosen mark of a valuable meeting ({s[1]['all_shares'][0].split('; ')[-1]}; "
              f"rank {s[1]['all_rank_demo'][0]} of 6 for all 319; last in {s[1]['groups_rank_demo'][0].split(': ')[1]} of {s[1]['groups_usable'][0]} groups)"))
    # PT02 — beyond Access the experience is shared: agreement inside segments, Case maps, a null at Access on referrals
    C.append(("PT02", "L20261209-06", "ROBUSTNESS", "Q2–Q19", f"splitting by the usual lines makes groups more of one mind than sampling alone in {s[6]['gain_beyond_null'][0]} of "
              f"{s[6]['item_dimension_pairs'][0]} item × line pairs (≈{s[6]['expected_by_chance'][0]} by chance); {len(access_beyond)} of them at Access"))
    C.append(("PT02", "L20261209-07", "ROBUSTNESS", "Q17; Q18", f"Case maps: total inertia Q17 {s[7]['Q17_total_inertia'][0]} (ratio to null median {s[7]['Q17_inertia_ratio_to_null_median'][0]}), "
              f"Q18 {s[7]['Q18_total_inertia'][0]} (ratio {s[7]['Q18_inertia_ratio_to_null_median'][0]}); neither beyond the null band"))
    C.append(("PT02", "L20261209-03", "CONTRASTS", "Q4", f"at Access, the referral answers show no group difference after correction: {s[3]['significant_bh'][0]} of {s[3]['tests'][0]} tests "
              f"(smallest p_BH {s[3]['smallest_p_bh'][0]}) — 'groups differ mainly at Access' does not hold for referrals"))
    # PT05 — own need, not the salesperson's conversation (Q7): today's Q11 is a different construct → colour-free robustness? no: different question → contrast/limit noted under PT23
    # PT11 — teaching table stakes; business problem differentiates (Q13)
    C.append(("PT11", "L20261209-01", "CONTRASTS", "Q11", f"on Q11 the business-problem items lead, but only one of two clears 'shares insights' beyond the worst-case SE ({s[1]['pt11_check'][1]})"))
    C.append(("PT11", "L20261209-06", "CONTRASTS", "Q13", f"the teaching and insight items of Q13 are where decision-makers agree least in the whole instrument "
              f"(Q13_8 {i6.loc['Q13_8', 'consensus_all']:.2f}, Q13_5 {i6.loc['Q13_5', 'consensus_all']:.2f}, Q13_4 {i6.loc['Q13_4', 'consensus_all']:.2f}; range "
              f"{s[6]['consensus_range'][0]}): 'table stakes' is the average of a divided answer"))
    # PT12 — mostly 'occasionally'
    C.append(("PT12", "L20261209-06", "ROBUSTNESS", "Q8; Q9; Q10; Q16", f"the items with the highest consensus are the 'Occasionally' items: {s[6]['highest_items'][0]}"))
    # PT17 — best: vision and assurance; worst: price and the business case (written)
    C.append(("PT17", "L20261209-04", "ROBUSTNESS", "Q22–Q25", f"team level: 'expensive' marks the least effective sales teams; {s[4]['team_only'][1]}"))
    # PT18 — contact frequency and concentration of spend (Q2 already supports)
    C.append(("PT18", "L20261209-05", "ROBUSTNESS", "Q2", f"'significantly more' with strategic providers, pooled: " + "; ".join(f"{r.group} {r.pooled_share:.2f}" for r in cf.itertuples())
              + f"; contact frequency has the largest between-group spread (τ {cf.iloc[0].tau:.3f}); level none (τ 0)"))
    # PT20 — the worst is not the mirror of the best (written)
    C.append(("PT20", "L20261209-04", "ROBUSTNESS", "Q22–Q25", f"at each level, best and worst are marked by different words; none flips sides ({s[4]['flips'][0]} flips); "
              f"held at both levels: {s[4]['holds_best'][1]} (best)"))
    # PT21 — Q19 (valued, Case): written beside it
    C.append(("PT21", "L20261209-09", "COLOUR", "Q19; Q22–Q25", f"written side: {s[9]['by_item'][0]}; proving value: {s[9]['q19_6_proving_value'][0]}"))
    # PT23 — new: what the salesperson performs ranks last (Q7 from 2026-12-08, Q11 today)
    C.append(("PT23", "L20261208-02", "SUPPORTS", "Q7", f"'a compelling conversation with the sales person' is the least chosen reason to take an appointment ({s8['all_shares'][0].split('; ')[-1]}); "
              f"last of seven in {s8['groups_rank_q7_7'][0].split('rank 7: ')[1]} of {s8['groups_usable'][0]} groups; both own-need items above it beyond the worst-case SE in "
              f"{s8['groups_both_own_above_conversation'][0]}"))
    C.append(("PT23", "L20261209-01", "SUPPORTS", "Q11", f"'The presentation or demo was compelling.' is the least chosen mark of a valuable meeting ({s[1]['all_shares'][0].split('; ')[-1]}); last of six in "
              f"{s[1]['groups_rank_demo'][0].split(': ')[1]} of {s[1]['groups_usable'][0]} groups; at least two problem items above it beyond the worst-case SE in {s[1]['groups_two_plus_above_demo'][0]}"))
    # PT24 — new: referral direction (Q4)
    ud = a2.loc[("up_down", "topbox")]
    io = a2.loc[("in_out", "topbox")]
    C.append(("PT24", "L20261209-02", "SUPPORTS", "Q4", f"'Frequently': superior {pct(ud.share_a)} vs subordinate {pct(ud.share_b)} ({s[2]['groups_up_down_topbox'][0]}); inside {pct(io.share_a)} vs "
              f"outside {pct(io.share_b)} ({s[2]['groups_in_out_topbox'][0]}); by level: {s[2]['levels_up_down_topbox'][0]}"))
    C.append(("PT24", "L20261209-03", "CONTRASTS", "Q4", f"between levels none of the differences survives correction ({s[3]['significant_bh'][0]} of {s[3]['tests'][0]}); the C-level exception rests "
              f"on the within-group view only (subordinate 'Frequently' by level: {s[3]['subordinate_by_level'][0]})"))
    # PT25 — new: team vs person (written)
    C.append(("PT25", "L20261209-04", "SUPPORTS", "Q22–Q25", f"team only: {s[4]['team_only'][1]}; person only: {s[4]['person_only'][1]} (key-or-indicative words; exploratory)"))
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
            why += "; assembled across runs today (one cell re-reads L20261208-02) — for Scott's eye"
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
    runs = ["P6.S10", "Phase 5", "2026-12-03", "2026-12-04", "2026-12-05", "2026-12-06", "2026-12-07", "2026-12-08", lc.RUN]
    cols = []
    for rn in runs:
        cols += [c for c in sorted(M[M.run == rn].output_id.unique()) if c not in cols]
    fig, ax = plt.subplots(figsize=(23, 14))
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
    ax.set_title(f"Patterns × outputs after seven runs: {len(em)} of {len(P)} readings recur from another vantage on other questions (emerging)", loc="left", fontsize=10.5, pad=80)
    fig.text(0.01, 0.025, "S supports (own data)   R robustness (same answers, another view)   M mirror (valued side; not counted)   c colour (written beside structured; never counts)   "
             "× contrasts / limits (signal)   W withdrawn at review   · 'direction only': no supporting or robustness cell rests on a corrected test or worst-case bound (INFERRED) · "
             "an earlier output re-read today sits in its own run's column", fontsize=8)
    lc.footer(fig, f"{OID} · LM04 conceptually ordered meta-matrix (Miles, Huberman & Saldaña 2014) — method candidate, status rule unchanged from 2026-12-04 · earlier cells "
              "read unchanged from inputs/from_2026-12-08/ · every cell's evidence is in outputs/L20261209-10_meta_matrix.csv · statements INFERRED", y=0.008)
    lc.save(fig, f"{OID}_meta_matrix.svg")
    print(P[["pattern_id", "status", "status_previous", "tested_INFERRED", "status_reason"]].to_string())


if __name__ == "__main__":
    main()
