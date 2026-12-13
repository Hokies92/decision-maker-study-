#!/usr/bin/env python3
"""L20261212-10 — LM04 conceptually ordered meta-matrix, updated: which readings now recur from another vantage point, on other
questions, after today's analyses — and which met a contrast?

Method: LM04 (method candidate, exploration/lab/method_candidates.csv), unchanged since 2026-12-04 so that status is comparable
across runs (Miles, Huberman & Saldaña 2014, ch. 7–8). Carried from L20261211-10 (commit fcd6e76) with today's cells. Patterns are
rows, outputs are columns; each cell holds the evidence (read from the output's committed data file) and a role fixed in advance:
    SUPPORTS    the output's own data show the pattern's direction
    ROBUSTNESS  the same answers as an earlier supporting cell, seen another way — strengthens, does not count as recurrence
    MIRROR      the valued side beside a pattern about what is received — shown, never subtracted (R01), never counted
    COLOUR      written answers beside a structured pattern, or structured beside a written one — never counts (Scott, 2026-12-03)
    CONTRASTS   a limit or the opposite; a contrast between answer forms is signal, not refutation
    WITHDRAWN   founding claim withdrawn at review
Same answers (strict, since 2026-12-05): a new cell is ROBUSTNESS, not SUPPORTS, when the items it reads already support the same
pattern in an earlier cell (including earlier cells that span the whole instrument). Only cells on items not yet supporting the
pattern can raise its count.
Status rule (2026-12-04, unchanged): EMERGING when SUPPORTS cells come from >= 2 outputs that differ in (operation, line of
demarcation) AND rest on >= 2 different source questions; WITHDRAWN when the founding claim was withdrawn; else CANDIDATE.
'tested' column (since 2026-12-06, reported, not used for status): whether at least one SUPPORTS or ROBUSTNESS cell rests on a
Benjamini–Hochberg-corrected test, a null band, a posterior threshold or a separation beyond the worst-case standard error (INFERRED).
Earlier cells are read unchanged from inputs/from_2026-12-11/L20261211-10_meta_matrix.csv (source commit in inputs/inputs_manifest.csv).
Today (INFERRED): four new candidate patterns (PT35–PT38); roles of every new cell are authored below with the evidence read from
today's summary files. Statements are INFERRED.
Writes outputs/L20261212-10_meta_matrix.csv, outputs/L20261212-10_meta_matrix.svg, outputs/L20261212-10_summary.csv and
exploration/lab/patterns.csv.
Usage: python3 -I exploration/lab/runs/2026-12-12/scripts/L10_lm04_pattern_update.py  (after L01–L09)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261212-10"
INP = "exploration/lab/runs/2026-12-12/inputs/from_2026-12-11/"
TD = "exploration/lab/runs/2026-12-12/outputs/"
PREV_META = "L20261211-10_meta_matrix.csv"
TODAY = {
    "L20261212-01": ("mirror; rotation", "brought (Q8, Agree) beside valued (Q13, Vision) across the 39 groups (ecological)", TD + "L20261212-01_groups.csv"),
    "L20261212-02": ("rotation", "stakeholder type (IT vs business), rotated from Access (Q7) to Agree (Q8, Q11) and Vision (Q13)", TD + "L20261212-02_posteriors.csv"),
    "L20261212-03": ("translation", "role level, along the gates Access → Agree → Vision (ordinal dominance)", TD + "L20261212-03_pairs.csv"),
    "L20261212-04": ("inversion", "the vendor's win/loss category (lost to competitor) vs the decision-maker's reasons (Q15), every group", TD + "L20261212-04_bounds.csv"),
    "L20261212-05": ("identity; rotation", "the vendor's qualification on authority taken at its word: purchase limits by every non-overlapping dimension", TD + "L20261212-05_tests.csv"),
    "L20261212-06": ("mirror", "best vs worst vs abstract (written), at equal amounts said", TD + "L20261212-06_diversity.csv"),
    "L20261212-07": ("translation; rotation", "one joint map of the groups across all gates (Baseline → Case); which line sets it", TD + "L20261212-07_contributions.csv"),
    "L20261212-08": ("mirror", "said (Q21, abstract) vs remembered (Q22–Q25), person by person (written)", TD + "L20261212-08_match.csv"),
    "L20261212-09": ("inversion; translation", "the vendor's segment map vs the variety of answers within segments, Agree → Vision, against two nulls", TD + "L20261212-09_cells.csv"),
}
NEW_PATTERNS = {
    "PT35": "What is common stops setting a vendor apart: in groups whose salespeople more often arrive knowing the business, fewer decision-makers call a meeting about their business problems a differentiator — while in groups whose salespeople more often arrive knowing their products, more do (groups, not people; ecological)",
    "PT36": "Business decision-makers hold the meeting to their business more than IT decision-makers do: being shown that the salesperson understands their business, and a meeting about their business problems, count for more with them — although IT decision-makers take meetings for a business problem about as often",
    "PT37": "'Lost to a competitor' is at most part of the story: nearly as many decision-makers who walked away could not envision how the value would be delivered as went to another vendor — in every group, never separated — and at least four in ten gave a reason other than a competitor",
    "PT38": "What a decision-maker says differentiates a vendor reappears, for nearly half, in what they credit in their best relationship, and for a third in what was missing in their worst — well above chance, yet not for most: asking what matters recovers part of what is remembered",
}
WRITTEN_ONLY = {"PT08", "PT09", "PT14", "PT17", "PT20", "PT22", "PT25", "PT27", "PT33", "PT38"}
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
                ("PT30", "L20261211-09"), ("PT32", "L20261211-04"), ("PT33", "L20261211-06"), ("PT05", "L20261211-04")}
TESTED_TODAY = {("PT35", "L20261212-01"), ("PT36", "L20261212-02"), ("PT32", "L20261212-02"), ("PT10", "L20261212-03"),
                ("PT13", "L20261212-03"), ("PT37", "L20261212-04"), ("PT16", "L20261212-05"), ("PT02", "L20261212-05"), ("PT30", "L20261212-07"),
                ("PT07", "L20261212-07"), ("PT34", "L20261212-07"), ("PT38", "L20261212-08"), ("PT02", "L20261212-09"), ("PT07", "L20261212-09")}


def summ(oid, folder=TD):
    s = pd.read_csv(lc.ROOT / f"{folder}{oid}_summary.csv", keep_default_na=False, dtype=str)
    return {r.metric: (r.value, r.note) for r in s.itertuples()}


def today_cells():
    C = []
    s = {i: summ(f"L20261212-{i:02d}") for i in range(1, 10)}
    # PT02 — experience largely shared from Agree to Case; differences mainly at Access, mainly by geography
    C.append(("PT02", "L20261212-02", "CONTRASTS", "Q8; Q11; Q13", f"function separates groups at Agree and Vision, not only at Access: {s[2]['function_readings'][0]}"))
    C.append(("PT02", "L20261212-03", "CONTRASTS", "Q9; Q16", f"level separates groups at Agree and Vision after BH: {'; '.join(x for x in s[3]['holding_after_bh'][1].split('; ') if x.startswith(('Q9', 'Q16')))}"))
    C.append(("PT02", "L20261212-07", "CONTRASTS", "Q1–Q19 (17 questions)", f"the shared axis is carried by Agree and Vision questions as much as by Access: {s[7]['axis1_by_question_top5'][0]}"))
    C.append(("PT02", "L20261212-05", "ROBUSTNESS", "Q20", f"purchase limits at Case: no dimension differs after BH ({s[5]['tests_A'][0]})"))
    C.append(("PT02", "L20261212-09", "ROBUSTNESS", "Q8; Q9; Q10; Q12; Q13; Q14; Q16; Q17", f"median {s[9]['median_within_share'][0]} of answer variety lies within groups; above the subsample null's 95th: "
              f"{s[9]['above_p95'][0].split(';')[0]} of {s[9]['cells'][0]} cells (16.5 by chance); after BH {s[9]['holding_after_bh'][0].split(';')[0]}"))
    # PT04 — stalls inside the company
    C.append(("PT04", "L20261212-04", "CONTRASTS", "Q15", f"the largest reason after 'a different vendor' is 'could not envision how the value would be delivered' in "
              f"{s[4]['groups_largest_other_q15_2'][0]} of {s[4]['groups_usable'][0]} groups; inside-the-company reasons follow ({s[4]['all_319_shares'][0]})"))
    # PT06 — withdrawn (praise plural, blame singular) — today at equal amounts said
    C.append(("PT06", "L20261212-06", "CONTRASTS", "Q22–Q25", f"at equal mentions ({s[6]['rarefied_to'][0]}), best minus worst: {s[6]['best_minus_worst_rarefied'][0]}; intervals overlap at every order "
              f"({s[6]['best_vs_worst_separated'][0]}) — consistent with the withdrawal"))
    # PT07 — geography the line along which groups differ most
    C.append(("PT07", "L20261212-07", "ROBUSTNESS", "Q1–Q19 (17 questions)", f"region and country groups carry {s[7]['axis1_by_dimension'][0].split('; ')[0].split(' ')[-3]} and "
              f"{s[7]['axis1_by_dimension'][0].split('; ')[1].split(' ')[-3]} of the joint axis 1 ({s[7]['axis1_ends'][0]})"))
    C.append(("PT07", "L20261212-09", "ROBUSTNESS", "Q8; Q9; Q10; Q12; Q13; Q14; Q16; Q17", f"country leads the excess variety over the subsample null: {s[9]['by_dimension_top3'][0].split('; ')[0]}"))
    C.append(("PT07", "L20261212-07", "CONTRASTS", "Q1–Q19 (17 questions)", f"the arrangement does not need geography: {s[7]['without_geography'][0]} ({s[7]['without_geography'][1].split('; ')[2]})"))
    # PT10 — C-level more reachable, though more screened
    C.append(("PT10", "L20261212-03", "SUPPORTS", "Q5", f"Q5 (screened out): C-level {s[3]['clevel_q5'][0]} (ordinal dominance, positive = more screened; vs Director and Manager hold after BH)"))
    C.append(("PT10", "L20261212-03", "ROBUSTNESS", "Q6", f"Q6 (appointments): C-level {s[3]['clevel_q6'][0]} (all three hold after BH)"))
    # PT13 — vice presidents least seen
    C.append(("PT13", "L20261212-03", "ROBUSTNESS", "Q5; Q6; Q10; Q16", f"vice presidents lower on {s[3]['vp_lower_in'][0]} level comparisons ({s[3]['vp_by_item'][0]})"))
    # PT16 — purchase limits kept back
    C.append(("PT16", "L20261212-05", "ROBUSTNESS", "Q20", f"{s[5]['all_319'][0]}; of those with a limit {s[5]['all_not_willing_given_limit'][0]} will not say; by level "
              f"{s[5]['level_not_willing'][0]}; no line separates having a limit after BH"))
    # PT30 — groups keep their places
    C.append(("PT30", "L20261212-07", "ROBUSTNESS", "Q1–Q19 (17 questions)", f"one joint map: axis 1 holds {s[7]['axis1_share'][0]} of the variation ({s[7]['axis1_share'][1]})"))
    # PT32 — business problem opens every door; IT problem only IT
    C.append(("PT32", "L20261212-02", "ROBUSTNESS", "Q7", f"{s[2]['q7_3_function'][0]} on Q7_3 (ITDM minus BDM, 95% interval); within Director and Manager the IT problem again separates IT"))
    C.append(("PT32", "L20261212-02", "CONTRASTS", "Q11; Q13", f"past the door the business weighs more with business decision-makers: Q11_3 and Q13_3 'business higher' ({s[2]['function_shares'][0].split('; ')[3]}; {s[2]['function_shares'][0].split('; ')[4]})"))
    # PT34 — the answers join across gate lines
    C.append(("PT34", "L20261212-07", "ROBUSTNESS", "Q1–Q19 (17 questions)", f"the joint axis draws on Access, Agree and Vision together: {s[7]['axis1_by_question_top5'][0]}; least: {s[7]['axis1_by_question_bottom3'][0]}"))
    # PT08 — abstract vs remembered vocabularies (written)
    C.append(("PT08", "L20261212-08", "CONTRASTS", "Q21–Q25", f"person by person the abstract reappears in the remembered account above chance (best {s[8]['same_code_best'][0]}, worst {s[8]['same_code_worst'][0]})"))
    # PT35 — new: what is common stops setting apart
    C.append(("PT35", "L20261212-01", "SUPPORTS", "Q8; Q13", f"Q8_3 × Q13_3 Spearman {s[1]['rho_q8_3_q13_3'][0]} ({s[1]['rho_q8_3_q13_3'][1].split('; ')[1]}; p {s[1]['p_q8_3_q13_3'][0]}); "
              f"Q8_1 × Q13_3 {s[1]['rho_q8_1_q13_3'][0]} (p {s[1]['p_q8_1_q13_3'][0]}); negative within {s[1]['dimensions_negative'][0]} dimensions"))
    # PT36 — new: business decision-makers hold the meeting to their business
    C.append(("PT36", "L20261212-02", "SUPPORTS", "Q11; Q13", f"{s[2]['function_readings'][0]}"))
    # PT37 — new: lost to competitor at most part of the story
    C.append(("PT37", "L20261212-04", "SUPPORTS", "Q15", f"all 319: {s[4]['all_q15_1_vs_q15_2'][0]} ({s[4]['all_q15_1_vs_q15_2'][1]}); separated in {s[4]['groups_q15_1_separated_above_q15_2'][0]} of "
              f"{s[4]['groups_usable'][0]} groups; at least {s[4]['all_some_other_reason_lower'][0]} gave another reason (Fréchet)"))
    C.append(("PT37", "L20261212-04", "COLOUR", "Q15_Other", f"written 'other' reasons: {s[4]['written_other'][0]}"))
    # PT38 — new: said vs remembered, person by person (written)
    C.append(("PT38", "L20261212-08", "SUPPORTS", "Q21–Q25", f"same code in best {s[8]['same_code_best'][0]} ({s[8]['same_code_best'][1]}); in worst {s[8]['same_code_worst'][0]} ({s[8]['same_code_worst'][1]})"))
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
            why += "; two questions but one output (one cross-group correlation)"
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
    runs = ["P6.S10", "Phase 5", "2026-12-03", "2026-12-04", "2026-12-05", "2026-12-06", "2026-12-07", "2026-12-08", "2026-12-09", "2026-12-10", "2026-12-11", lc.RUN]
    cols = []
    for rn in runs:
        cols += [c for c in sorted(M[M.run == rn].output_id.unique()) if c not in cols]
    fig, ax = plt.subplots(figsize=(30, 17.5))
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
    ax.set_title(f"Patterns × outputs after ten runs: {len(em)} of {len(P)} readings recur from another vantage on other questions (emerging)", loc="left", fontsize=10.5, pad=80)
    fig.text(0.01, 0.025, "S supports (own data)   R robustness (same answers, another view)   M mirror (valued side; not counted)   c colour (written beside structured; never counts)   "
             "× contrasts / limits (signal)   W withdrawn at review   · 'direction only': no supporting or robustness cell rests on a corrected test or worst-case bound (INFERRED)",
             fontsize=8)
    lc.footer(fig, f"{OID} · LM04 conceptually ordered meta-matrix (Miles, Huberman & Saldaña 2014) — method candidate, status rule unchanged from 2026-12-04 · earlier cells "
              f"read unchanged from inputs/from_2026-12-11/ · every cell's evidence is in outputs/{OID}_meta_matrix.csv · statements INFERRED", y=0.008)
    lc.save(fig, f"{OID}_meta_matrix.svg")
    print(P[["pattern_id", "status", "status_previous", "tested_INFERRED", "status_reason"]].to_string())


if __name__ == "__main__":
    main()
