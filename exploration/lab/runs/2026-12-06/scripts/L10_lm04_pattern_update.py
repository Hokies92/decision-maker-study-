#!/usr/bin/env python3
"""L20261206-10 — LM04 conceptually ordered meta-matrix, updated: which readings now recur from another vantage point, on
other questions, after today's nine analyses?

Method: LM04 (method candidate, exploration/lab/method_candidates.csv), unchanged since 2026-12-04 so that status is comparable
across runs (Miles, Huberman & Saldaña 2014, ch. 7–8). Patterns are rows, outputs are columns; each cell holds the evidence (a
number read from the output's committed data file) and a role fixed in advance:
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
New today, reported but NOT used for status (so status stays comparable): 'tested' — whether at least one SUPPORTS or
ROBUSTNESS cell of the pattern rests on a test — a Benjamini–Hochberg-corrected test, or a separation beyond the worst-case
standard error adopted at the 2026-12-03 review — rather than on direction alone. The list of such cells (TESTED_PRIOR,
TESTED_TODAY) was made by reading each cell's evidence string; it is a judgement (INFERRED). Proposed to Scott as a rule change.
Earlier cells are read unchanged from inputs/from_2026-12-05/L20261205-10_meta_matrix.csv (source commit in
inputs/inputs_manifest.csv); today's cells read today's outputs. Statements are INFERRED.
Writes outputs/L20261206-10_meta_matrix.csv, outputs/L20261206-10_meta_matrix.svg, outputs/L20261206-10_summary.csv and
exploration/lab/patterns.csv.
Usage: python3 -I exploration/lab/runs/2026-12-06/scripts/L10_lm04_pattern_update.py  (after L01–L09)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261206-10"
INP = "exploration/lab/runs/2026-12-06/inputs/from_2026-12-05/"
TD = "exploration/lab/runs/2026-12-06/outputs/"
TODAY = {
    # id: (operation, line, data file)
    "L20261206-01": ("translation; rotation", "first meeting → follow-on; role level; function", TD + "L20261206-01_q10_distribution.csv"),
    "L20261206-02": ("identity; rotation", "vision selling taken at its word; every non-overlapping dimension", TD + "L20261206-02_q16_posteriors.csv"),
    "L20261206-03": ("inversion", "what the vendor qualifies on vs what the decision-maker discloses", TD + "L20261206-03_q20_authority.csv"),
    "L20261206-04": ("inversion", "share of wallet read from the decision-maker's side; contact frequency", TD + "L20261206-04_q2_reward.csv"),
    "L20261206-05": ("translation; mirror", "gates of remembered incidents; best vs worst; abstract vs remembered (written)", TD + "L20261206-05_gate_by_frame.csv"),
    "L20261206-06": ("inversion; mirror", "vendor tangibles vs service dimensions written; best vs worst (written)", TD + "L20261206-06_servqual_by_frame.csv"),
    "L20261206-07": ("translation", "ordered cohort lines (level, size, revenue, contact, B2C→B2B), every gate", TD + "L20261206-07_trend_tests.csv"),
    "L20261206-08": ("translation", "Agree → Case across groups (ecological)", TD + "L20261206-08_correlations.csv"),
    "L20261206-09": ("translation; identity", "typical answer along the gates", TD + "L20261206-09_evenness_by_item.csv"),
}
NEW_PATTERNS = {
    "PT15": "Where salespeople come prepared on their own products, more decision-makers build the business case alone; where they come prepared on the customer, fewer do (groups, not people; weak)",
    "PT16": "Decision-makers keep back what a vendor qualifies on: about half have a purchase limit, and most of those will not say what it is",
    "PT17": "In remembered relationships, the shared vision and the vendor's assurance mark the best; price and the business case mark the worst",
    "PT18": "The more often decision-makers meet salespeople, the more their firms concentrate spending with strategic providers (groups, not people; direction unknown)",
}
WRITTEN_ONLY = {"PT08", "PT09", "PT14", "PT17"}
# cells resting on a corrected (BH) test, by (pattern, output): used only for the 'tested' column
TESTED_PRIOR = {("PT01", "L20261204-02"), ("PT02", "S10 IS04"), ("PT02", "V01 (12-03 review)"), ("PT02", "L20261204-05"), ("PT02", "L20261204-08"),
                ("PT02", "L20261205-01"), ("PT04", "L20261204-05"), ("PT05", "V01 (12-03 review)"), ("PT07", "V01 (12-03 review)"), ("PT07", "L20261204-01"),
                ("PT07", "L20261204-08"), ("PT10", "L20261204-08"), ("PT11", "V01 (12-03 review)"), ("PT14", "L20261205-06")}


def summ(oid):
    s = pd.read_csv(lc.ROOT / f"{TD}{oid}_summary.csv", keep_default_na=False, dtype=str)
    return {r.metric: (r.value, r.note) for r in s.itertuples()}


def pct(x):
    return f"{float(x) * 100:.0f}%"


def today_cells():
    C = []
    s = {i: summ(f"L20261206-{i:02d}") for i in range(1, 10)}
    d1 = pd.read_csv(lc.ROOT / TD / "L20261206-01_q10_distribution.csv")
    d2 = pd.read_csv(lc.ROOT / TD / "L20261206-02_q16_posteriors.csv")
    t7 = pd.read_csv(lc.ROOT / TD / "L20261206-07_trend_tests.csv")
    c8 = pd.read_csv(lc.ROOT / TD / "L20261206-08_correlations.csv")

    def q10(cid, opts):
        return d1[(d1["item"] == "Q10") & (d1.cohort == cid) & d1.option.isin(opts)].share.sum()

    def q16(cid):
        return d2[(d2.cohort == cid) & (d2.measure == "frequently")].iloc[0]

    def t(field, dim):
        return t7[(t7.field == field) & (t7.dimension == dim)].iloc[0]

    vp, cl, di, mg = "C-LEVEL-VICE-PRESIDENT", "C-LEVEL-C-LEVEL", "C-LEVEL-DIRECTOR", "C-LEVEL-MANAGER"
    # PT01 — the room is organised around the vendor's products
    C.append(("PT01", "L20261206-09", "ROBUSTNESS", "Q8", f"Q8_1 'Knowledgeable about their company and products' is the one Agree item whose typical answer is 'Frequently' "
              f"(62%); on Q8_3–Q8_7 the typical answer is 'Occasionally' ({s[9]['frequency_items_modal_occasionally'][0]} of {s[9]['frequency_items_modal_occasionally'][1].split('of ')[1]})"))
    C.append(("PT01", "L20261206-06", "COLOUR", "Q21–Q25", f"tangibles (product, material, presentations) carried by {s[6]['tangibles'][0]} of coded written answers; empathy {s[6]['empathy'][0]}"))
    # PT02 — beyond Access the experience is shared
    C.append(("PT02", "L20261206-07", "ROBUSTNESS", "Q1–Q19 (binary measures)", f"ordered-line trend tests with any BH result by gate: {s[7]['gates_with_any_trend'][0]}"))
    # PT07 — geography
    fr, uk = d2[(d2.group.str.startswith("France")) & (d2.measure == "frequently")].iloc[0], d2[(d2.group.str.startswith("United Kingdom")) & (d2.measure == "frequently")].iloc[0]
    C.append(("PT07", "L20261206-02", "ROBUSTNESS", "Q16", f"Q16 'Frequently' posterior: France {pct(fr.posterior_mean)} (CrI {pct(fr.cri_lo)}–{pct(fr.cri_hi)}), "
              f"United Kingdom {pct(uk.posterior_mean)} (CrI {pct(uk.cri_lo)}–{pct(uk.cri_hi)}); the only line differing after BH in L20261204-08"))
    # PT08 — abstract vs remembered (written; same answers)
    C.append(("PT08", "L20261206-05", "ROBUSTNESS", "Q21 vs Q22–Q25", f"gate of the answer: relationship {s[5]['relationship_share'][0]}; case {s[5]['case_share'][0]} — the abstract question "
              "places vendors at Case and Vision, remembered relationships in the relationship itself"))
    C.append(("PT08", "L20261206-06", "ROBUSTNESS", "Q21 vs Q22–Q25", f"abstract vs remembered best, separated: {s[6]['abstract_vs_best_separated'][0]}"))
    # PT10 — C-level reachable
    C.append(("PT10", "L20261206-07", "ROBUSTNESS", "Q3; Q5; Q6", f"along level (manager → C-level): Q6 3+ appointments {t('Q6__cut', 'D-LEVEL').shares_in_order} (departs from trend, "
              f"BH {t('Q6__cut', 'D-LEVEL').p_bh_departure:.4f}); Q3_5 Twitter top-two {t('Q3_5__top2', 'D-LEVEL').shares_in_order} (rises, BH {t('Q3_5__top2', 'D-LEVEL').p_bh_trend:.4f})"))
    C.append(("PT10", "L20261206-01", "SUPPORTS", "Q10", f"Q10 accept follow-on 'Frequently': C-level {pct(q10(cl, [4]))} — highest of four levels (manager {pct(q10(mg, [4]))}, director "
              f"{pct(q10(di, [4]))}, VP {pct(q10(vp, [4]))}); direction only"))
    C.append(("PT10", "L20261206-01", "CONTRASTS", "Q10", f"L20261204-08 finds no level difference on Q10 after correction ({s[1]['test_level_from_L20261204-08'][1]})"))
    # PT12 — 'occasionally' (same items: robustness)
    C.append(("PT12", "L20261206-09", "ROBUSTNESS", "Q3; Q4; Q8; Q9; Q10; Q16", f"'Occasionally' is the most common answer on {s[9]['frequency_items_modal_occasionally'][0]} of 20 frequency items"))
    C.append(("PT12", "L20261206-02", "ROBUSTNESS", "Q16", f"Q16 'Occasionally' {pct(s[2]['all_occasionally_observed'][0])}; P(occasionally >= half) {s[2]['p_occasionally_at_least_half'][0]}"))
    # PT13 — vice presidents least seen
    C.append(("PT13", "L20261206-01", "SUPPORTS", "Q10", f"Q10 accept follow-on 'Frequently': VP {pct(q10(vp, [4]))}, lowest of four levels (C-level {pct(q10(cl, [4]))}); "
              f"'Never' or 'Rarely' VP {pct(q10(vp, [1, 2]))}, highest; direction only"))
    C.append(("PT13", "L20261206-01", "CONTRASTS", "Q10", f"no level difference on Q10 after correction in L20261204-08 ({s[1]['test_level_from_L20261204-08'][1]})"))
    C.append(("PT13", "L20261206-02", "SUPPORTS", "Q16", f"Q16 'Frequently' posterior: VP {pct(q16(vp).posterior_mean)} (CrI {pct(q16(vp).cri_lo)}–{pct(q16(vp).cri_hi)}), lowest of four levels "
              f"(C-level {pct(q16(cl).posterior_mean)}, director {pct(q16(di).posterior_mean)}, manager {pct(q16(mg).posterior_mean)}); level differs only before correction in L20261204-08"))
    C.append(("PT13", "L20261206-07", "ROBUSTNESS", "Q6", f"Q6 3+ appointments along level {t('Q6__cut', 'D-LEVEL').shares_in_order}: departure from trend BH {t('Q6__cut', 'D-LEVEL').p_bh_departure:.4f}, "
              f"lowest group VP — the first corrected test behind PT13; VP is lowest of the four levels on {s[7]['vp_lowest_of_four_levels'][0]} of 99 measures (descriptive)"))
    # PT15 — preparation on products travels with building the case alone (new)
    r81 = c8[c8.measure_x == "Q8_1__topbox"].iloc[0]
    neg = c8[c8.spearman_pooled < 0]
    C.append(("PT15", "L20261206-08", "SUPPORTS", "Q8; Q18", f"Spearman across 39 groups: Q8_1 own products × Q18 self-built {r81.spearman_pooled:+.2f} (within-line negative 0 of 5); "
              f"customer-side Q8_2–Q8_7 negative in {len(neg)} of 6, down to {c8.spearman_pooled.min():+.2f}; no p-value (groups overlap)"))
    C.append(("PT15", "L20261206-08", "CONTRASTS", "Q8; Q18", "customer-side coefficients are weak (|ρ| <= 0.38) and change sign between lines (revenue and B2B/B2C lines positive)"))
    # PT16 — authority withheld (new)
    C.append(("PT16", "L20261206-03", "SUPPORTS", "Q20", f"has a limit {pct(s[3]['all_has_limit'][0])}; of those, not willing to share {pct(s[3]['all_withhold_of_those_with_limit'][0])}; "
              f"by level: {s[3]['level_withhold_of_those_with_limit'][0]}"))
    # PT17 — vision and assurance mark the best, price and the case the worst (new, written)
    C.append(("PT17", "L20261206-05", "SUPPORTS", "Q22–Q25", f"best vs worst separated beyond the worst-case SE: {s[5]['best_vs_worst_separated'][0]}; ineffective at Case: {s[5]['ineffective_case'][0]}"))
    C.append(("PT17", "L20261206-06", "SUPPORTS", "Q22–Q25", f"best vs worst separated: {s[6]['best_vs_worst_separated'][0]} (assurance best {s[6]['assurance'][0].split('; ')[1]}, worst {s[6]['assurance'][0].split('; ')[2]})"))
    # PT18 — contact frequency and concentrated spend (new)
    C.append(("PT18", "L20261206-04", "SUPPORTS", "Q2", f"Q2 significantly or moderately more, by contact frequency: {s[4]['contactfreq_sig_or_mod_more'][0]} (differs after BH in L20261204-08, p_bh "
              f"{s[4]['test_contactfreq_from_L20261204-08'][1].split('p_bh ')[1].split(',')[0]})"))
    C.append(("PT18", "L20261206-07", "ROBUSTNESS", "Q2", f"Cochran–Armitage along contact frequency: {t('Q2__cut', 'D-CONTACTFREQ').shares_in_order}, z {t('Q2__cut', 'D-CONTACTFREQ').z}, "
              f"BH {t('Q2__cut', 'D-CONTACTFREQ').p_bh_trend:.4f}"))
    return C


TESTED_TODAY = {("PT10", "L20261206-07"), ("PT13", "L20261206-07"), ("PT02", "L20261206-07"), ("PT07", "L20261206-02"), ("PT18", "L20261206-04"), ("PT18", "L20261206-07"),
                ("PT17", "L20261206-05"), ("PT17", "L20261206-06"), ("PT08", "L20261206-06")}


def main():
    prev = lc.rd(INP + "L20261205-10_meta_matrix.csv")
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
    runs = ["P6.S10", "Phase 5", "2026-12-03", "2026-12-04", "2026-12-05", lc.RUN]
    cols = []
    for rn in runs:
        cols += sorted(M[M.run == rn].output_id.unique())
    fig, ax = plt.subplots(figsize=(16.5, 10.2))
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
    ax.set_title(f"Patterns × outputs after four runs: {len(em)} of {len(P)} readings recur from another vantage on other questions (emerging)", loc="left", fontsize=10.5, pad=80)
    fig.text(0.01, 0.025, "S supports (own data)   R robustness (same answers, another view)   M mirror (valued side; not counted)   c colour (written beside structured; never counts)   "
             "× contrasts / limits (signal)   W withdrawn at review   · 'direction only': no supporting or robustness cell rests on a corrected test or worst-case bound (INFERRED)", fontsize=8)
    lc.footer(fig, f"{OID} · LM04 conceptually ordered meta-matrix (Miles, Huberman & Saldaña 2014) — method candidate, status rule unchanged from 2026-12-04 · earlier cells "
              "read unchanged from inputs/from_2026-12-05/ · every cell's evidence is in outputs/L20261206-10_meta_matrix.csv · statements INFERRED", y=0.008)
    lc.save(fig, f"{OID}_meta_matrix.svg")
    print(P[["pattern_id", "status", "status_previous", "tested_INFERRED", "status_reason"]].to_string())


if __name__ == "__main__":
    main()
