#!/usr/bin/env python3
"""L20261207-09 — LM04 conceptually ordered meta-matrix, updated: which readings now recur from another vantage point, on
other questions, after today's analyses?

Method: LM04 (method candidate, exploration/lab/method_candidates.csv), unchanged since 2026-12-04 so that status is comparable
across runs (Miles, Huberman & Saldaña 2014, ch. 7–8). Carried from L20261206-10 (commit e478f21) with today's cells. Patterns
are rows, outputs are columns; each cell holds the evidence (read from the output's committed data file) and a role fixed in
advance:
    SUPPORTS    the output's own data show the pattern's direction
    ROBUSTNESS  the same answers as an earlier supporting cell, seen another way — strengthens, does not count as recurrence
    MIRROR      the valued side beside a pattern about what is received — shown, never subtracted (R01), never counted
    COLOUR      written answers beside a structured pattern — never counts (Scott, 2026-12-03)
    CONTRASTS   a limit or the opposite; a contrast between answer forms is signal, not refutation
    WITHDRAWN   founding claim withdrawn at review
Same answers (strict, since 2026-12-05): a new cell is ROBUSTNESS, not SUPPORTS, when the items it reads already support the
same pattern in an earlier cell. Only cells on items not yet supporting the pattern can raise its count.
Status rule (2026-12-04, unchanged): EMERGING when SUPPORTS cells come from >= 2 outputs that differ in (operation, line of
demarcation) AND rest on >= 2 different source questions; WITHDRAWN when the founding claim was withdrawn; else CANDIDATE.
'tested' column (since 2026-12-06, reported, not used for status): whether at least one SUPPORTS or ROBUSTNESS cell rests on a
Benjamini–Hochberg-corrected test or a separation beyond the worst-case standard error (judgement from each cell's evidence,
INFERRED). Earlier cells are read unchanged from inputs/from_2026-12-06/L20261206-10_meta_matrix.csv (source commit in
inputs/inputs_manifest.csv). Statements are INFERRED.
Writes outputs/L20261207-09_meta_matrix.csv, outputs/L20261207-09_meta_matrix.svg, outputs/L20261207-09_summary.csv and
exploration/lab/patterns.csv.
Usage: python3 -I exploration/lab/runs/2026-12-07/scripts/L09_lm04_pattern_update.py  (after L01–L08)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261207-09"
INP = "exploration/lab/runs/2026-12-07/inputs/from_2026-12-06/"
TD = "exploration/lab/runs/2026-12-07/outputs/"
PREV_META = "L20261206-10_meta_matrix.csv"
TODAY = {
    "L20261207-01": ("identity; rotation", "the average decision-maker taken at its word; every non-overlapping dimension", TD + "L20261207-01_q6_means.csv"),
    "L20261207-02": ("inversion", "the vendor's meetings vs the decision-makers asked (size-biased)", TD + "L20261207-02_group_mix.csv"),
    "L20261207-03": ("translation; inversion", "decision-maker's work with material, Vision → Case; content delivered vs work created", TD + "L20261207-03_costs.csv"),
    "L20261207-04": ("mirror", "best ↔ worst (written): satisfiers vs dissatisfiers", TD + "L20261207-04_behaviour_classes.csv"),
    "L20261207-05": ("translation; mirror", "up the means–end ladder; abstract vs best vs worst (written)", TD + "L20261207-05_ladder.csv"),
    "L20261207-08": ("translation; rotation", "every gate × every non-overlapping dimension (principal components)", TD + "L20261207-08_pca_by_question.csv"),
}
NEW_PATTERNS = {
    "PT19": "What a vendor meets is not who decision-makers are: meetings over-represent those who take many (C-level, Europe-headquartered, weekly contact) and under-represent those who take few (vice presidents, directors, US-headquartered) (model: meetings drawn in proportion to appointments accepted)",
    "PT20": "The worst is not the mirror of the best: what wins (knowing the business, solving the problem, continuity) and what loses (putting the sale before the customer, disrespect) are mostly different behaviours",
}
WRITTEN_ONLY = {"PT08", "PT09", "PT14", "PT17", "PT20"}
TESTED_PRIOR = {("PT01", "L20261204-02"), ("PT02", "S10 IS04"), ("PT02", "V01 (12-03 review)"), ("PT02", "L20261204-05"), ("PT02", "L20261204-08"),
                ("PT02", "L20261205-01"), ("PT04", "L20261204-05"), ("PT05", "V01 (12-03 review)"), ("PT07", "V01 (12-03 review)"), ("PT07", "L20261204-01"),
                ("PT07", "L20261204-08"), ("PT10", "L20261204-08"), ("PT11", "V01 (12-03 review)"), ("PT14", "L20261205-06"),
                # carried from 2026-12-06 (TESTED_TODAY of L20261206-10)
                ("PT10", "L20261206-07"), ("PT13", "L20261206-07"), ("PT02", "L20261206-07"), ("PT07", "L20261206-02"), ("PT18", "L20261206-04"), ("PT18", "L20261206-07"),
                ("PT17", "L20261206-05"), ("PT17", "L20261206-06"), ("PT08", "L20261206-06")}
TESTED_TODAY = {("PT03", "L20261207-03"), ("PT14", "L20261207-05"), ("PT20", "L20261207-04")}


def summ(oid):
    s = pd.read_csv(lc.ROOT / f"{TD}{oid}_summary.csv", keep_default_na=False, dtype=str)
    return {r.metric: (r.value, r.note) for r in s.itertuples()}


def pct(x):
    return f"{float(x) * 100:.0f}%"


def today_cells():
    C = []
    s = {i: summ(f"L20261207-{i:02d}") for i in [1, 2, 3, 4, 5, 8]}
    m1 = pd.read_csv(lc.ROOT / TD / "L20261207-01_q6_means.csv").set_index("cohort")
    g2 = pd.read_csv(lc.ROOT / TD / "L20261207-02_group_mix.csv").set_index("cohort")
    c3 = pd.read_csv(lc.ROOT / TD / "L20261207-03_costs.csv").set_index("item")
    k4 = pd.read_csv(lc.ROOT / TD / "L20261207-04_behaviour_classes.csv").set_index("code")
    p8 = pd.read_csv(lc.ROOT / TD / "L20261207-08_pca_by_question.csv").set_index("question")

    def mi(c):
        r = m1.loc[c]
        return f"{r['mean']:.2f} ({r.boot_lo:.2f}–{r.boot_hi:.2f})"

    def mix(c):
        r = g2.loc[c]
        return f"{pct(r.share_of_decision_makers)} of decision-makers → {pct(r.share_of_appointments)} of appointments ({pct(r.appt_share_lo)}–{pct(r.appt_share_hi)})"

    cl, vp, us, de = "C-LEVEL-C-LEVEL", "C-LEVEL-VICE-PRESIDENT", "C-COUNTRY-UNITED-STATES", "C-COUNTRY-GERMANY"
    # PT01 — the room organised around the vendor: written colour
    C.append(("PT01", "L20261207-04", "COLOUR", "Q22–Q25", f"dissatisfier 'Puts my needs before their sale': worst {pct(k4.loc['B-CUSTOMER-FIRST', 'share_worst'])} vs best "
              f"{pct(k4.loc['B-CUSTOMER-FIRST', 'share_best'])} of decision-makers (beyond the worst-case SE)"))
    # PT02 — beyond Access the experience is shared
    C.append(("PT02", "L20261207-08", "ROBUSTNESS", "Q3", f"Q3 (Access) has the largest group spread of ten questions ({p8.loc['Q3', 'spread_pp']:.1f} pp); region separates groups "
              f"×{p8.loc['Q3', 'separation_ratio']:.0f} the approximate noise level"))
    C.append(("PT02", "L20261207-08", "CONTRASTS", "Q11; Q12; Q13; Q15; Q19", f"Q12 (Vision) spreads {p8.loc['Q12', 'spread_pp']:.1f} pp, close to Q3; function separates groups on "
              f"Q11, Q13, Q15, Q19 at ×{p8.loc['Q19', 'separation_ratio']:.0f}–{p8.loc['Q11', 'separation_ratio']:.0f} the approximate noise level (no test; groups share people)"))
    C.append(("PT02", "L20261207-01", "ROBUSTNESS", "Q6", f"Q6 (Access) mean appointments a week: United States {mi(us)}, Germany {mi(de)} — intervals apart"))
    # PT03 — material accepted and found wanting; the case falls to the decision-maker
    C.append(("PT03", "L20261207-03", "ROBUSTNESS", "Q12", f"Q12 agree: too much to sort {pct(c3.loc['Q12_2', 'share'])}, style over substance {pct(c3.loc['Q12_4', 'share'])} — "
              f"both beyond the worst-case SE above relevant and useful {pct(c3.loc['Q12_5', 'share'])}, written for people like me {pct(c3.loc['Q12_6', 'share'])}, "
              f"right time {pct(c3.loc['Q12_7', 'share'])}"))
    q17 = c3[c3.measure.str.startswith("Sometimes")].iloc[0]
    C.append(("PT03", "L20261207-03", "SUPPORTS", "Q17", f"Q17 developing a business case is sometimes, always or extremely challenging, or needs external help: {pct(q17.share)} "
              f"(Wilson {pct(q17.wilson_lo)}–{pct(q17.wilson_hi)}); 'very easy' {s[3]['q17_challenging'][1].split('Very easy')[1].strip(chr(39) + ' ')}"))
    C.append(("PT03", "L20261207-03", "CONTRASTS", "Q18", f"'most' overstates: Q18 most or all of the justification built themselves {pct(s[3]['q18_most_or_all_self'][0])}; "
              f"simple or limited customization {s[3]['q18_most_or_all_self'][1].split('customization ')[1]}"))
    # PT07 — geography
    C.append(("PT07", "L20261207-08", "SUPPORTS", "Q1", f"Q1 (Baseline, what makes a vendor strategic): headquarters country separates groups most, ×{p8.loc['Q1', 'separation_ratio']:.0f} "
              "the approximate noise level (principal components; no test)"))
    C.append(("PT07", "L20261207-08", "ROBUSTNESS", "Q3; Q12", f"region most separated on Q3 (×{p8.loc['Q3', 'separation_ratio']:.0f}) and Q12 (×{p8.loc['Q12', 'separation_ratio']:.0f})"))
    C.append(("PT07", "L20261207-08", "CONTRASTS", "Q7; Q11; Q13; Q15; Q19", f"function (IT vs business), not geography, separates groups most on 5 of 10 questions "
              f"({s[8]['most_separated_by_question'][0]})"))
    C.append(("PT07", "L20261207-01", "ROBUSTNESS", "Q6", f"Q6 mean appointments: United States {mi(us)}, North America {mi('C-REGION-NORTH-AMERICA')}, Europe {mi('C-REGION-EUROPE')}"))
    C.append(("PT07", "L20261207-02", "ROBUSTNESS", "Q6", f"Europe-headquartered: {mix('C-REGION-EUROPE')}"))
    # PT10 — C-level reachable
    C.append(("PT10", "L20261207-01", "ROBUSTNESS", "Q6", f"Q6 mean appointments a week, C-level {mi(cl)} — highest of four levels ({s[1]['level_means'][0]})"))
    C.append(("PT10", "L20261207-02", "ROBUSTNESS", "Q6", f"C-level: {mix(cl)}"))
    # PT13 — vice presidents least seen
    C.append(("PT13", "L20261207-01", "ROBUSTNESS", "Q6", f"Q6 mean appointments a week, vice presidents {mi(vp)} — lowest of four levels"))
    C.append(("PT13", "L20261207-02", "ROBUSTNESS", "Q6", f"vice presidents: {mix(vp)} — under-represented in meetings beyond the interval"))
    # PT14 — best as 'we', worst as 'they' (same written answers, another layer)
    C.append(("PT14", "L20261207-05", "ROBUSTNESS", "Q22–Q25", f"answers climbing from attribute to consequence or value: best {pct(s[5]['climb_best'][0])}, worst {pct(s[5]['climb_worst'][0])} "
              f"(separated beyond the worst-case SE); worst answers stay at what the vendor is"))
    # PT17 — price marks the worst (written)
    C.append(("PT17", "L20261207-04", "CONTRASTS", "Q22–Q25", f"behaviour 'Price and value for money' named on both sides alike: best {pct(k4.loc['B-PRICE', 'share_best'])}, worst "
              f"{pct(k4.loc['B-PRICE', 'share_worst'])} (not separated)"))
    # PT19 — new: meeting-weighted view
    C.append(("PT19", "L20261207-02", "SUPPORTS", "Q6", f"{pct(s[2]['low_0_1_share_of_decision_makers'][0])} accept none or one a week and are {pct(s[2]['low_0_1_share_of_appointments'][0])} of appointments "
              f"(without the largest answer {pct(s[2]['low_0_1_share_of_appointments'][1].split(': ')[1])}); over-represented: {s[2]['groups_over_represented'][0]}, "
              f"under-represented: {s[2]['groups_under_represented'][0]} of 39 groups"))
    C.append(("PT19", "L20261207-01", "ROBUSTNESS", "Q6", f"mean {s[1]['all_mean'][0]} vs median {s[1]['all_median'][0]}; mean above median in {s[1]['groups_mean_above_median'][0]} of 39 groups"))
    # PT20 — new: worst is not the mirror of the best
    C.append(("PT20", "L20261207-04", "SUPPORTS", "Q22–Q25", f"satisfiers {s[4]['satisfiers'][0]}, dissatisfiers {s[4]['dissatisfiers'][0]}, both sides {s[4]['both_sides'][0]} of 30 behaviours; "
              f"top-3 overlap best/worst {s[4]['mirror_overlap_top3'][0]}"))
    C.append(("PT20", "L20261207-05", "ROBUSTNESS", "Q22–Q25", f"climbing answers name different behaviours: best {s[5]['climbing_behaviours_best'][0]}; worst {s[5]['climbing_behaviours_worst'][0]}"))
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
    runs = ["P6.S10", "Phase 5", "2026-12-03", "2026-12-04", "2026-12-05", "2026-12-06", lc.RUN]
    cols = []
    for rn in runs:
        cols += sorted(M[M.run == rn].output_id.unique())
    fig, ax = plt.subplots(figsize=(19, 11.6))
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
    x0 = -0.5
    for rn in runs:
        k = sum(1 for c in cols if M[M.output_id == c].run.iloc[0] == rn)
        if k:
            ax.text(x0 + k / 2, len(P) + 0.05, rn if rn != lc.RUN else f"today ({rn})", ha="center", va="top", fontsize=7.5, color=lc.MUTED)
            x0 += k
            ax.axvline(x0, color=lc.INK, lw=0.5, ls=":")
    ax.set_xlim(-0.6, len(cols) + 3.4)
    ax.set_ylim(len(P) + 0.3, -0.6)
    ax.set_xticks(range(len(cols)))
    ax.set_xticklabels(cols, rotation=55, ha="left", rotation_mode="anchor", fontsize=6.5)
    ax.xaxis.tick_top()
    ax.set_yticks(range(len(P)))
    ax.set_yticklabels([f"{r.pattern_id} · {lc.short(r.statement_INFERRED, 62)}" for r in P.itertuples()], fontsize=7.4)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.tick_params(length=0)
    ax.set_title(f"Patterns × outputs after five runs: {len(em)} of {len(P)} readings recur from another vantage on other questions (emerging)", loc="left", fontsize=10.5, pad=80)
    fig.text(0.01, 0.025, "S supports (own data)   R robustness (same answers, another view)   M mirror (valued side; not counted)   c colour (written beside structured; never counts)   "
             "× contrasts / limits (signal)   W withdrawn at review   · 'direction only': no supporting or robustness cell rests on a corrected test or worst-case bound (INFERRED)", fontsize=8)
    lc.footer(fig, f"{OID} · LM04 conceptually ordered meta-matrix (Miles, Huberman & Saldaña 2014) — method candidate, status rule unchanged from 2026-12-04 · earlier cells "
              "read unchanged from inputs/from_2026-12-06/ · every cell's evidence is in outputs/L20261207-09_meta_matrix.csv · statements INFERRED", y=0.008)
    lc.save(fig, f"{OID}_meta_matrix.svg")
    print(P[["pattern_id", "status", "status_previous", "tested_INFERRED", "status_reason"]].to_string())


if __name__ == "__main__":
    main()
