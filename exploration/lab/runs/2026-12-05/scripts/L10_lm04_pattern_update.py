#!/usr/bin/env python3
"""L20261205-10 — LM04 conceptually ordered meta-matrix, updated: which readings now recur from another vantage point, on
other questions, after today's nine analyses?

Method: LM04 (method candidate, exploration/lab/method_candidates.csv), unchanged from 2026-12-04 so that status is
comparable across runs (Miles, Huberman & Saldaña 2014, ch. 7–8). Patterns are rows, outputs are columns; each cell holds the
evidence itself (a number read from the output's committed data file) and a role fixed in advance:
    SUPPORTS    the output's own data show the pattern's direction
    ROBUSTNESS  the same answers as an earlier supporting cell, seen another way — strengthens, does not count as recurrence
    MIRROR      the valued side beside a pattern about what is received — shown, never subtracted (R01), never counted
    COLOUR      written answers beside a structured pattern — never counts (Scott, 2026-12-03)
    CONTRASTS   a limit or the opposite; a contrast between answer forms is signal, not refutation
    WITHDRAWN   founding claim withdrawn at review
Same answers (applied strictly from today): a new cell is ROBUSTNESS, not SUPPORTS, when the items it reads already support the
same pattern in an earlier cell (e.g. the Q3 answers behind PT10 were clustered on 2026-12-04; mapping them again is another
view of the same answers). Only cells on items not yet supporting the pattern can raise its count.
Status rule (2026-12-04, unchanged): EMERGING when SUPPORTS cells come from >= 2 outputs that differ in (operation, line of
demarcation) AND rest on >= 2 different source questions; WITHDRAWN when the founding claim was withdrawn; else CANDIDATE.
Earlier cells are read unchanged from inputs/from_2026-12-04/L20261204-10_meta_matrix.csv (source commit in
inputs/inputs_manifest.csv); today's cells read today's outputs. Statements are INFERRED.
Writes outputs/L20261205-10_meta_matrix.csv, outputs/L20261205-10_meta_matrix.svg, outputs/L20261205-10_summary.csv and
exploration/lab/patterns.csv.
Usage: python3 -I exploration/lab/runs/2026-12-05/scripts/L10_lm04_pattern_update.py  (after L01–L09)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261205-10"
INP = "exploration/lab/runs/2026-12-05/inputs/from_2026-12-04/"
TD = "exploration/lab/runs/2026-12-05/outputs/"
TODAY = {
    # id: (operation, line, data file)
    "L20261205-01": ("identity; rotation", "stakeholder type: IT vs business (Baseline)", TD + "L20261205-01_q1_shares.csv"),
    "L20261205-02": ("mirror", "structured list vs written-in words", TD + "L20261205-02_written_in.csv"),
    "L20261205-03": ("inversion", "role level; function: seen vs screened", TD + "L20261205-03_screened_and_seen.csv"),
    "L20261205-04": ("mirror", "source analyst's flags vs corrected tests", TD + "L20261205-04_flags_vs_corrected.csv"),
    "L20261205-05": ("inversion", "vendor search vocabulary vs decision-maker experience (Access)", TD + "L20261205-05_access_routes.csv"),
    "L20261205-06": ("inversion; mirror", "best vs worst (written): who acts", TD + "L20261205-06_pronoun_rates.csv"),
    "L20261205-07": ("rotation", "every non-overlapping dimension at Access (correspondence map)", TD + "L20261205-07_rows.csv"),
    "L20261205-08": ("translation; rotation", "between-group vs within-group variety, Access → Vision", TD + "L20261205-08_variety.csv"),
}
NEW_PATTERNS = {
    "PT13": "Vice presidents are the least-seen level: their requests are screened out about as often as C-level decision-makers', but they accept the fewest appointments",
    "PT14": "Decision-makers write their best relationships as something done together ('we', 'our') and their worst as something the vendor does ('they')",
}
WRITTEN_ONLY = {"PT08", "PT09", "PT14"}


def summ(oid):
    s = pd.read_csv(lc.ROOT / f"{TD}{oid}_summary.csv", keep_default_na=False, dtype=str)
    return {r.metric: (r.value, r.note) for r in s.itertuples()}


def v(oid, m):
    return summ(oid)[m][0]


def pct(x):
    return f"{float(x) * 100:.0f}%"


def today_cells():
    C = []
    s1, s3, s4, s5, s6, s7, s8 = (summ(f"L20261205-0{i}") for i in (1, 3, 4, 5, 6, 7, 8))
    d3 = pd.read_csv(lc.ROOT / TD / "L20261205-03_screened_and_seen.csv", keep_default_na=False)

    def g3(c, m):
        return float(d3[(d3.cohort == c) & (d3.measure == m)].share.iloc[0])
    # PT01 — the room is organised around the vendor (received); Q1 is the valued side
    C.append(("PT01", "L20261205-01", "MIRROR", "Q1", f"what makes a vendor strategic: '{s1['top_option'][1]}' {pct(s1['top_share'][0])}, "
              f"'{s1['second_option'][1]}' {pct(s1['second_share'][0])} — the two leading qualities are about the decision-maker's business and result"))
    # PT02 — beyond Access the experience is shared; differences sit at Access
    C.append(("PT02", "L20261205-08", "ROBUSTNESS", "Q8; Q9; Q10; Q12; Q13; Q14; Q16; Q17",
              f"share of answer variety between groups: Agree/Vision median {s8['lens_median_share_between_pct'][0]}% (90th pct {s8['lens_p90_share_between_pct'][0]}%), "
              f"Access {s8['reference_median_share_between_pct'][0]}%; {s8['lens_cells_above_5pct'][0]} of {s8['cells_lens'][0]} Agree/Vision cells above 5%"))
    C.append(("PT02", "L20261205-04", "ROBUSTNESS", "Q2–Q20 (source flags)",
              f"source-flagged differences surviving correction by gate: {s4['survival_by_gate'][0]}"))
    C.append(("PT02", "L20261205-01", "SUPPORTS", "Q1",
              f"Baseline: IT vs business differ on {s1['function_differs_bh'][0]} of 10 strategic qualities after BH; order agreement Kendall τ {s1['kendall_tau_itdm_bdm'][0]}"))
    # PT05 — initiative with the decision-maker's own need (same Q7 answers as L20261203-01: robustness)
    C.append(("PT05", "L20261205-05", "ROBUSTNESS", "Q7", f"search-cost reading of the same answers: already looking {pct(s5['q7_already_looking'][0])}, business problem "
              f"{pct(s5['q7_business_problem'][0])}, compelling conversation {pct(s5['q7_compelling_conversation'][0])}"))
    # PT07 — geography
    C.append(("PT07", "L20261205-07", "ROBUSTNESS", "Q3", f"Access map axis 1 ({pct(s7['axis1_share'][0])} of inertia) runs from {s7['axis1_positive_groups'][0]} "
              f"to {s7['axis1_negative_groups'][0]}"))
    C.append(("PT07", "L20261205-04", "ROBUSTNESS", "Q2–Q20 (source flags)", f"lines whose source flags survive most: {s4['survival_by_line'][0].split('; ')[5]}; "
              f"{s4['survival_by_line'][0].split('; ')[6]}"))
    C.append(("PT07", "L20261205-08", "ROBUSTNESS", "Q8–Q17", f"line with the most between-group variety at Agree/Vision: {s8['top_line_lens'][0]} ({s8['top_line_lens'][1]})"))
    # PT10 — C-level reachable
    C.append(("PT10", "L20261205-07", "ROBUSTNESS", "Q3", f"C-level groups at the open-to-every-channel end of the Access map: {s7['clevel_groups_axis1'][0]} "
              f"(axis 1 positive answers: {s7['axis1_positive_answers'][0]})"))
    C.append(("PT10", "L20261205-03", "ROBUSTNESS", "Q5; Q6", f"C-level: {pct(s3['clevel_q5_over_40pct'][0])} have more than 40% of requests screened, yet "
              f"{pct(s3['clevel_q6_three_or_more'][0])} accept 3+ appointments a week (all: {pct(s3['all_q5_over_40pct'][0])}, {pct(s3['all_q6_three_or_more'][0])})"))
    # PT04 — stalls inside the decision-maker's company; the write-ins add price
    C.append(("PT04", "L20261205-02", "COLOUR", "Q15 (written-in)", f"{v('L20261205-02', 'q15_other_price_words')} of {v('L20261205-02', 'q15_other_answers')} Q15 write-ins name price or "
              "budget, a reason the list does not offer"))
    # PT13 — vice presidents least seen (new)
    C.append(("PT13", "L20261205-03", "SUPPORTS", "Q5; Q6", f"vice presidents: {pct(g3('C-LEVEL-VICE-PRESIDENT', 'q5_over_40pct_screened'))} >40% screened "
              f"(C-level {pct(g3('C-LEVEL-C-LEVEL', 'q5_over_40pct_screened'))}); 3+ appointments a week {pct(g3('C-LEVEL-VICE-PRESIDENT', 'q6_three_or_more'))} "
              f"(C-level {pct(g3('C-LEVEL-C-LEVEL', 'q6_three_or_more'))}, directors {pct(g3('C-LEVEL-DIRECTOR', 'q6_three_or_more'))})"))
    # PT14 — we vs they (new, written)
    C.append(("PT14", "L20261205-06", "SUPPORTS", "Q22–Q25", f"'we/us/our' {s6['own_side_per_1000_best'][0]} per 1,000 words in best vs {s6['own_side_per_1000_worst'][0]} in worst "
              f"(leans {s6['own_side_leans_to'][0]}, {s6['own_side_leans_to'][1]}); 'they/he/she' {s6['vendor_side_per_1000_best'][0]} vs {s6['vendor_side_per_1000_worst'][0]} "
              f"(leans {s6['vendor_side_leans_to'][0]})"))
    C.append(("PT14", "L20261205-06", "CONTRASTS", "Q22–Q25", f"share of answers naming the vendor side at all hardly differs: best {pct(s6['share_best_answers_naming_vendor_side'][0])}, "
              f"worst {pct(s6['share_worst_answers_naming_vendor_side'][0])} — the difference is in density, not in who mentions the vendor"))
    return C


def main():
    prev = lc.rd(INP + "L20261204-10_meta_matrix.csv")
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
        rows.append({"pattern_id": pid, "statement_INFERRED": stmt, "status": status, "status_reason": why, "status_2026_12_04": prev_status,
                     "output_ids_supporting": "; ".join(sup.output_id), "output_ids_robustness": "; ".join(m[m.role == "ROBUSTNESS"].output_id),
                     "output_ids_contrasting": "; ".join(m[m.role == "CONTRASTS"].output_id), "output_ids_colour": "; ".join(m[m.role == "COLOUR"].output_id),
                     "output_ids_mirror": "; ".join(m[m.role == "MIRROR"].output_id),
                     "lines_vantages_holding": " | ".join(f"{op}: {ln}" for op, ln in sorted(vantages)),
                     "source_questions": "; ".join(sorted(qs)), "first_seen": first, "last_seen": max(runs) if runs else first,
                     "new_cells_today": int((m.run == lc.RUN).sum())})
    P = pd.DataFrame(rows)
    P.to_csv(lc.ROOT / "exploration/lab/patterns.csv", index=False, lineterminator="\n")
    changed = P[(P.status != P.status_2026_12_04)]
    lc.write_summary(OID, [
        ["patterns", len(P), ""],
        ["emerging", int((P.status == "emerging").sum()), "; ".join(P[P.status == "emerging"].pattern_id)],
        ["candidate", int((P.status == "candidate").sum()), "; ".join(P[P.status == "candidate"].pattern_id)],
        ["withdrawn", int((P.status == "withdrawn").sum()), "; ".join(P[P.status == "withdrawn"].pattern_id)],
        ["status_changes", len(changed), "; ".join(f"{r.pattern_id} {r.status_2026_12_04} → {r.status}" for r in changed.itertuples()) or "none"],
        ["cells_total", len(M), "; ".join(f"{k} {v}" for k, v in M.role.value_counts().items())],
        ["cells_today", len(new), "; ".join(f"{k} {v}" for k, v in new.role.value_counts().items())],
        ["patterns_touched_today", new.pattern_id.nunique(), "; ".join(sorted(new.pattern_id.unique()))],
        ["outputs", M.output_id.nunique(), f"across: {', '.join(sorted(M.run.unique()))}"],
    ])

    # ---- visual: patterns × runs, one glyph per cell (letters, not colour alone)
    lc.setup_plot()
    runs = ["P6.S10", "Phase 5", "2026-12-03", "2026-12-04", lc.RUN]
    cols = []
    for rn in runs:
        cols += sorted(M[M.run == rn].output_id.unique())
    fig, ax = plt.subplots(figsize=(14.5, 8.6))
    sty = {"SUPPORTS": ("S", lc.C1, "white"), "ROBUSTNESS": ("R", "#9ecae1", lc.INK), "COLOUR": ("c", "#f0f0f0", lc.INK), "MIRROR": ("M", "#c7e9c0", lc.INK),
           "CONTRASTS": ("×", "#fdd0a2", lc.INK), "WITHDRAWN": ("W", "#bdbdbd", lc.INK)}
    for yi, r in enumerate(P.itertuples()):
        for xi, o in enumerate(cols):
            m = M[(M.pattern_id == r.pattern_id) & (M.output_id == o)]
            for k, cell in enumerate(m.itertuples()):
                ch, fc, tc = sty[cell.role]
                w = 1 / len(m)
                ax.add_patch(plt.Rectangle((xi - 0.45 + k * 0.9 * w, yi - 0.4), 0.9 * w, 0.8, color=fc, ec=lc.MUTED, lw=0.4))
                ax.text(xi - 0.45 + (k + 0.5) * 0.9 * w, yi, ch, ha="center", va="center", fontsize=7.5, color=tc, fontweight="bold")
        tag = r.status.upper() + ("" if r.status == r.status_2026_12_04 else f" (was {r.status_2026_12_04})")
        ax.text(len(cols) - 0.2, yi, tag, va="center", fontsize=7.8, fontweight="bold" if r.status == "emerging" else "normal",
                color=lc.INK if r.status != "withdrawn" else lc.MUTED)
    x0 = -0.5
    for rn in runs:
        k = sum(1 for c in cols if M[M.output_id == c].run.iloc[0] == rn)
        if k:
            ax.text(x0 + k / 2, len(P) + 0.05, rn if rn != lc.RUN else f"today ({rn})", ha="center", va="top", fontsize=7.5, color=lc.MUTED)
            x0 += k
            ax.axvline(x0, color=lc.INK, lw=0.5, ls=":")
    ax.set_xlim(-0.6, len(cols) + 2.2)
    ax.set_ylim(len(P) + 0.3, -0.6)
    ax.set_xticks(range(len(cols)))
    ax.set_xticklabels(cols, rotation=55, ha="left", rotation_mode="anchor", fontsize=6.8)
    ax.xaxis.tick_top()
    ax.set_yticks(range(len(P)))
    ax.set_yticklabels([f"{r.pattern_id} · {lc.short(r.statement_INFERRED, 60)}" for r in P.itertuples()], fontsize=7.6)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.tick_params(length=0)
    ne = int((P.status == "emerging").sum())
    ax.set_title(f"Patterns × outputs after three runs: {ne} of {len(P)} readings recur from another vantage on other questions (emerging)", loc="left", fontsize=10.5, pad=80)
    fig.text(0.01, 0.025, "S supports (own data)   R robustness (same answers, another view)   M mirror (valued side; not counted)   c colour (written beside structured; never counts)   "
             "× contrasts / limits (signal)   W withdrawn at review", fontsize=8)
    lc.footer(fig, f"{OID} · LM04 conceptually ordered meta-matrix (Miles, Huberman & Saldaña 2014) — method candidate, rule unchanged from 2026-12-04 · earlier cells "
              "read unchanged from inputs/from_2026-12-04/ · every cell's evidence is in outputs/L20261205-10_meta_matrix.csv · statements INFERRED", y=0.008)
    lc.save(fig, f"{OID}_meta_matrix.svg")
    print(P[["pattern_id", "status", "status_2026_12_04", "status_reason"]].to_string())


if __name__ == "__main__":
    main()
