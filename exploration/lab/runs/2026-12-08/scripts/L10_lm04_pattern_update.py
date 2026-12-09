#!/usr/bin/env python3
"""L20261208-10 — LM04 conceptually ordered meta-matrix, updated: which readings now recur from another vantage point, on
other questions, after today's analyses — and which met a contrast?

Method: LM04 (method candidate, exploration/lab/method_candidates.csv), unchanged since 2026-12-04 so that status is comparable
across runs (Miles, Huberman & Saldaña 2014, ch. 7–8). Carried from L20261207-09 (commit e5d5ef3) with today's cells. Patterns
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
Benjamini–Hochberg-corrected test or a separation beyond the worst-case standard error (judgement from each cell's evidence,
INFERRED). Earlier cells are read unchanged from inputs/from_2026-12-07/L20261207-09_meta_matrix.csv (source commit in
inputs/inputs_manifest.csv). Statements are INFERRED.
Restated today (INFERRED, reported in the report and on the page): PT15's statement is widened from preparation to everything the
vendor brings (preparation; material), because today's supporting cell reads material (Q12), not preparation (Q8). The original
wording is kept in the status reason.
Writes outputs/L20261208-10_meta_matrix.csv, outputs/L20261208-10_meta_matrix.svg, outputs/L20261208-10_summary.csv and
exploration/lab/patterns.csv.
Usage: python3 -I exploration/lab/runs/2026-12-08/scripts/L10_lm04_pattern_update.py  (after L01–L09)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261208-10"
INP = "exploration/lab/runs/2026-12-08/inputs/from_2026-12-07/"
TD = "exploration/lab/runs/2026-12-08/outputs/"
PREV_META = "L20261207-09_meta_matrix.csv"
TODAY = {
    "L20261208-01": ("mirror; rotation", "scale cut-point: very important vs important, at the Case gate (valued); every non-overlapping dimension", TD + "L20261208-01_q19_importance.csv"),
    "L20261208-02": ("rotation", "every non-overlapping dimension: own need vs the salesperson's conversation", TD + "L20261208-02_q7_by_group.csv"),
    "L20261208-03": ("inversion; rotation", "the vendor's requests that get past staff vs the decision-makers asked (weighted)", TD + "L20261208-03_group_mix.csv"),
    "L20261208-04": ("mirror; translation", "credit and blame: abstract vs best vs worst (written), question by question", TD + "L20261208-04_attribution.csv"),
    "L20261208-05": ("rotation; mirror", "every non-overlapping dimension: vendor- vs customer-centred agenda (Bayesian pairs)", TD + "L20261208-05_groups.csv"),
    "L20261208-06": ("translation", "material (Vision) → building the case (Case) across groups (ecological)", TD + "L20261208-06_correlations.csv"),
    "L20261208-07": ("mirror; inversion", "structured vs written, concept by concept (Q13 ↔ best/worst behaviours)", TD + "L20261208-07_joint_display.csv"),
    "L20261208-08": ("translation; mirror", "co-occurrence structure: abstract vs best vs worst (written)", TD + "L20261208-08_frames.csv"),
    "L20261208-09": ("inversion", "one brand vs the field: vendors named most and least effective (written)", TD + "L20261208-09_vendors.csv"),
}
NEW_PATTERNS = {
    "PT21": "Where a vision becomes a plan, decision-makers call every kind of help important but few call any of it very important; the help most often very important is a way to keep proving value (measurement and reporting), the help most often important at all is a model of how the pieces fit",
    "PT22": "A vendor does not have one sales reputation: every vendor named by ten or more decision-makers is named among both the most and the least effective sales teams, and praise is more concentrated on a few names than blame",
}
RESTATED = {
    "PT15": "Where what the vendor brings is about the customer — preparation on their business, material written for them, relevant and timely — fewer decision-makers build the business case alone; where it is about the vendor, more do (groups, not people; ecological)",
}
WRITTEN_ONLY = {"PT08", "PT09", "PT14", "PT17", "PT20", "PT22"}
TESTED_PRIOR = {("PT01", "L20261204-02"), ("PT02", "S10 IS04"), ("PT02", "V01 (12-03 review)"), ("PT02", "L20261204-05"), ("PT02", "L20261204-08"),
                ("PT02", "L20261205-01"), ("PT04", "L20261204-05"), ("PT05", "V01 (12-03 review)"), ("PT07", "V01 (12-03 review)"), ("PT07", "L20261204-01"),
                ("PT07", "L20261204-08"), ("PT10", "L20261204-08"), ("PT11", "V01 (12-03 review)"), ("PT14", "L20261205-06"),
                ("PT10", "L20261206-07"), ("PT13", "L20261206-07"), ("PT02", "L20261206-07"), ("PT07", "L20261206-02"), ("PT18", "L20261206-04"), ("PT18", "L20261206-07"),
                ("PT17", "L20261206-05"), ("PT17", "L20261206-06"), ("PT08", "L20261206-06"),
                # carried from 2026-12-07 (TESTED_TODAY of L20261207-09)
                ("PT03", "L20261207-03"), ("PT14", "L20261207-05"), ("PT20", "L20261207-04")}
TESTED_TODAY = {("PT05", "L20261208-02"), ("PT21", "L20261208-01")}


def summ(oid):
    s = pd.read_csv(lc.ROOT / f"{TD}{oid}_summary.csv", keep_default_na=False, dtype=str)
    return {r.metric: (r.value, r.note) for r in s.itertuples()}


def pct(x):
    return f"{float(x) * 100:.0f}%"


def today_cells():
    C = []
    s = {i: summ(f"L20261208-{i:02d}") for i in range(1, 10)}
    g3 = pd.read_csv(lc.ROOT / TD / "L20261208-03_group_mix.csv").set_index("cohort")
    a4 = pd.read_csv(lc.ROOT / TD / "L20261208-04_attribution.csv")
    a4 = a4[a4.unit == "question"].set_index(["level", "code"])
    j7 = pd.read_csv(lc.ROOT / TD / "L20261208-07_joint_display.csv").set_index("item")
    f8 = pd.read_csv(lc.ROOT / TD / "L20261208-08_frames.csv").set_index("frame")
    c6 = pd.read_csv(lc.ROOT / TD / "L20261208-06_correlations.csv")
    cl, vp = "C-LEVEL-C-LEVEL", "C-LEVEL-VICE-PRESIDENT"

    def mix(c):
        r = g3.loc[c]
        return f"{pct(r.share_of_decision_makers)} of decision-makers → {pct(r.share_of_requests_reaching)} of requests reaching ({pct(r.reach_lo)}–{pct(r.reach_hi)})"
    # PT01 — the room organised around the vendor (Q14 already supports): robustness through every group
    C.append(("PT01", "L20261208-05", "ROBUSTNESS", "Q14", f"Q14 agenda centred on the vendor (options 1–2) above centred on the customer (4–5) in {s[5]['groups_vendor_above_customer'][0]} of "
              f"{s[5]['groups_usable'][0]} groups; all 319: {pct(s[5]['all_vendor_centred'][0])} vs {pct(s[5]['all_customer_centred'][0])}"))
    C.append(("PT01", "L20261208-07", "COLOUR", "Q13; Q22–Q25", f"Q13_1 'a conversation, not a PowerPoint' is table stakes in the survey ({pct(j7.loc['Q13_1', 'survey_table_stakes'])} vs "
              f"{pct(j7.loc['Q13_1', 'survey_differentiator'])}); its written side ('puts my needs before their sale', 'listens') is a dissatisfier: worst "
              f"{pct(j7.loc['Q13_1', 'written_worst_share'])}, best {pct(j7.loc['Q13_1', 'written_best_share'])}"))
    # PT02 — beyond Access the experience is shared (Q14 within Q2–Q20 already supporting)
    C.append(("PT02", "L20261208-05", "ROBUSTNESS", "Q14", f"Q14 (Vision): {s[5]['pairs_clear_vendor_centred'][0]} of {s[5]['pairs'][0]} within-line pairs differ clearly on the vendor-centred "
              f"agenda, about {s[5]['pairs_clear_expected_by_chance'][0]} expected by chance; {s[5]['pairs_clear_customer_centred'][0]} on the customer-centred side"))
    # PT05 — own need, not the salesperson's conversation (Q7 already supports): rotation through every group
    C.append(("PT05", "L20261208-02", "ROBUSTNESS", "Q7", f"both own-need items above 'compelling conversation with the salesperson' beyond the worst-case SE in "
              f"{s[2]['groups_both_own_above_conversation'][0]} of {s[2]['groups_usable'][0]} groups (either: {s[2]['groups_either_own_above_conversation'][0]}); the conversation "
              f"ranks last of seven in {s[2]['groups_rank_q7_7'][0].split('rank 7: ')[1]} groups; 'already looking' vs 'a business problem' separated in none"))
    # PT08 — abstract in capability nouns: contrasts from attribution and from structure
    C.append(("PT08", "L20261208-04", "CONTRASTS", "Q21 vs Q22–Q25", f"Q21 credits the salesperson ({pct(a4.loc[('Q21', 'A-SALESPERSON'), 'share'])}) as often as the vendor organisation "
              f"({pct(a4.loc[('Q21', 'A-VENDOR'), 'share'])}); the product {pct(a4.loc[('Q21', 'A-PRODUCT'), 'share'])}; attribution in Q22–Q25 follows the question's wording"))
    C.append(("PT08", "L20261208-08", "CONTRASTS", "Q21 vs Q22–Q25", f"share of behaviour mentions on 'what the vendor is or has': abstract {pct(f8.loc['differentiator', 'mentions_share_is_or_has'])}, "
              f"best {pct(f8.loc['best', 'mentions_share_is_or_has'])}, worst {pct(f8.loc['worst', 'mentions_share_is_or_has'])}; the abstract network centres on "
              f"{s[8]['top_nodes_differentiator'][0].split(';')[0]}"))
    # PT10 — C-level reachable: requests get through less often
    C.append(("PT10", "L20261208-03", "CONTRASTS", "Q5", f"C-level among requests that get past staff: {mix(cl)} — fewer than their number (model: equal requests per decision-maker)"))
    # PT11 — teaching table stakes; business problem differentiates (structured): written colour
    C.append(("PT11", "L20261208-07", "COLOUR", "Q13; Q22–Q25", f"Q13_3 business problems: survey differentiator {pct(j7.loc['Q13_3', 'survey_differentiator'])}; written satisfier (best "
              f"{pct(j7.loc['Q13_3', 'written_best_share'])}, worst {pct(j7.loc['Q13_3', 'written_worst_share'])}) = agree. Q13_8 teaches: table stakes ↔ both sides = agree"))
    # PT12 — mostly 'occasionally' (received): the valued side at Case
    C.append(("PT12", "L20261208-01", "MIRROR", "Q19", f"valued side, Case gate: 'very important' {s[1]['min_very'][0][:5]}–{s[1]['max_very'][0][:5]} for every attribute, 'somewhat' the larger share; "
              f"important at all {pct(s[1]['min_top2'][0])} or more"))
    # PT13 — vice presidents least seen (Q5 already supports)
    C.append(("PT13", "L20261208-03", "ROBUSTNESS", "Q5", f"vice presidents among requests that get past staff: {mix(vp)}"))
    # PT14 — best as 'we', worst as 'they': the actor credited and blamed does not differ
    C.append(("PT14", "L20261208-04", "CONTRASTS", "Q22–Q25", f"best vs worst separated on {s[4]['sep_best_worst'][0]} of 5 attributions; matched wording: Q22 vs Q23 "
              f"{s[4]['sep_q22_q23'][0]} (product credited more in the best), Q24 vs Q25 {s[4]['sep_q24_q25'][0]} — the same actors are credited and blamed"))
    # PT15 — widened: what the vendor brings about the customer → fewer build alone (new question Q12)
    C.append(("PT15", "L20261208-06", "SUPPORTS", "Q12; Q18", f"Q12 'fit' items run negative with building alone in {s[6]['fit_as_expected'][0]} of 4 ({s[6]['fit_rho'][0]}); 'cost' items "
              f"positive in {s[6]['cost_as_expected'][0]} of 5; within lines {s[6]['within_dimension_as_expected'][0]} as expected (ecological)"))
    C.append(("PT15", "L20261208-06", "CONTRASTS", "Q12; Q18", f"against expectation: {'; '.join(f"{r.measure_x.split('__')[0]} {r.spearman_pooled:+.2f}" for r in c6[~c6.sign_as_expected].itertuples())}"))
    # PT19 — meetings over-represent heavy takers: through requests, the tilt is small and C-level runs the other way
    C.append(("PT19", "L20261208-03", "CONTRASTS", "Q5", f"through requests that get past staff the tilt is at most {s[3]['max_representation_gap_pp'][0]} points; C-level {mix(cl)}; "
              f"Europe-headquartered not over-represented ({s[3]['region_mix'][0]})"))
    # PT20 — the worst is not the mirror of the best: structure and survey beside it
    C.append(("PT20", "L20261208-08", "ROBUSTNESS", "Q22–Q25", f"hubs differ: best {s[8]['top_nodes_best'][0]}; worst {s[8]['top_nodes_worst'][0]}"))
    C.append(("PT20", "L20261208-07", "COLOUR", "Q13; Q22–Q25", f"survey beside written: {s[7]['convergence'][0]} of 9 concepts (Kano reading); the one dissatisfier concept is table stakes in the survey"))
    # PT21 — new: valued at Case
    C.append(("PT21", "L20261208-01", "SUPPORTS", "Q19", f"very important: {s[1]['very_by_item'][0]}; important at all: {s[1]['top2_by_item'][0]}; robust pairs at 'very' "
              f"{s[1]['pairs_robust_very'][0]} ({s[1]['pairs_robust_very'][1].split(': ')[1]}); Q19_6 leads 'very' in {s[1]['groups_lead'][0].split(';')[0].split(' ')[1]} of 39 groups"))
    # PT22 — new: one brand, two reputations
    C.append(("PT22", "L20261208-09", "SUPPORTS", "Q22; Q23", f"{s[9]['vendors_contested'][0]} of {s[9]['vendors'][0]} vendors named on both sides, holding {pct(s[9]['contested_share_of_edges'][0])} "
              f"of mentions; all {s[9]['vendors_10_plus'][0]} vendors named by 10+ are on both sides; Gini most effective {s[9]['gini_most_effective'][0]}, least {s[9]['gini_least_effective'][0]}"))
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
    original = {p: statements[p][0] for p in RESTATED}
    statements.update({p: (s, statements[p][1]) for p, s in RESTATED.items()})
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
        if pid in RESTATED:
            why += f"; statement restated {lc.RUN} (was: '{original[pid]}')"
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
    runs = ["P6.S10", "Phase 5", "2026-12-03", "2026-12-04", "2026-12-05", "2026-12-06", "2026-12-07", lc.RUN]
    cols = []
    for rn in runs:
        cols += sorted(M[M.run == rn].output_id.unique())
    fig, ax = plt.subplots(figsize=(20.5, 12.6))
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
    ax.set_title(f"Patterns × outputs after six runs: {len(em)} of {len(P)} readings recur from another vantage on other questions (emerging)", loc="left", fontsize=10.5, pad=80)
    fig.text(0.01, 0.025, "S supports (own data)   R robustness (same answers, another view)   M mirror (valued side; not counted)   c colour (written beside structured; never counts)   "
             "× contrasts / limits (signal)   W withdrawn at review   · 'direction only': no supporting or robustness cell rests on a corrected test or worst-case bound (INFERRED)", fontsize=8)
    lc.footer(fig, f"{OID} · LM04 conceptually ordered meta-matrix (Miles, Huberman & Saldaña 2014) — method candidate, status rule unchanged from 2026-12-04 · earlier cells "
              "read unchanged from inputs/from_2026-12-07/ · every cell's evidence is in outputs/L20261208-10_meta_matrix.csv · statements INFERRED", y=0.008)
    lc.save(fig, f"{OID}_meta_matrix.svg")
    print(P[["pattern_id", "status", "status_previous", "tested_INFERRED", "status_reason"]].to_string())


if __name__ == "__main__":
    main()
