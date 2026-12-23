#!/usr/bin/env python3
"""L20261222-06 — SM02 non-substantive answer share: from Target to Case, how often do decision-makers say they do not know — about
their own decision stages, why a purchase stalled, how a business case gets built, what the vendor material does for it, their own
purchase limit?

Question (analytical; inversion). The vendor's frame treats the customer as uncertain: the salesperson 'educates' and 'qualifies'
because the customer does not yet know what they need, how they buy or what they can spend (lexicon L11 account research, L20 business
case). The survey offered a way out on five questions — 'Don't know / Not applicable'. Translated along the gates: on each question,
how many decision-makers take it, in every kind of decision-maker? Beside it, how many write in 'Other' instead of the options offered.
Method: SM02 non-substantive answer share (register; Groves, R. M., et al. (2009). Survey Methodology (2nd ed.). Wiley). Combinations
SM02:S5_6, SM02:Q15_8, SM02:Q17, SM02:Q18, SM02:Q20_PurchaseLimit (Don't know / NA) and SM02:Q1_11, SM02:Q7_8, SM02:Q11_7, SM02:Q15_7
(Other, please specify) — valid.csv. Non-substantive options read from 01_instrument_reconstruction/response_scales.csv
(non_substantive_labels). Each question is its own share on its own base (319); nothing is added across questions (R01): the five
'don't know' shares are panels side by side. Wilson 95% intervals (all 319); per group the share and whether it is zero; groups:
the 39 (n >= 25) of 11 non-overlapping dimensions, read against themselves (R06 not engaged); no test (counts are too small for R15:
a test would need expected counts of 5 in every cell).
Writes outputs/L20261222-06_shares.csv, _dont_know.svg, _summary.csv. No respondent is given a role level or stakeholder type.
Usage: python3 -I exploration/lab/runs/2026-12-22/scripts/L06_sm02_what_decision_makers_do_not_know.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261222-06"
# (field read, option code or None for a several-answer item, combo, gate, kind, short label)
DK = [("S5_6", None, "SM02:S5_6", "Target", "don't know", "their own decision stages (S5; screened out)"),
      ("Q15_8", None, "SM02:Q15_8", "Vision", "don't know", "why a purchase they were interested in stalled (Q15)"),
      ("Q17", 6, "SM02:Q17", "Vision", "don't know", "how a business case gets developed (Q17)"),
      ("Q18", 7, "SM02:Q18", "Case", "don't know", "how well vendor material helps build the case (Q18)"),
      ("Q20_PurchaseLimit", 4, "SM02:Q20_PurchaseLimit", "Case", "don't know", "their own purchase limit (Q20)")]
OTHER = [("Q1_11", None, "SM02:Q1_11", "Baseline", "other", "Q1 qualities of a strategic provider"),
         ("Q7_8", None, "SM02:Q7_8", "Access", "other", "Q7 reasons to take an appointment"),
         ("Q11_7", None, "SM02:Q11_7", "Agree", "other", "Q11 a valuable meeting"),
         ("Q15_7", None, "SM02:Q15_7", "Vision", "other", "Q15 reasons a purchase stalled"),
         ("Q18", 6, "SM02:Q18", "Case", "other", "Q18 vendor material and the case")]


def main():
    valid = set(lc.rd("06_visualization/inventory/valid.csv").combo_id)
    assert all(c in valid for _, _, c, _, _, _ in DK + OTHER)
    gp, coh, qm = lc.gate_profile(), lc.cohorts(), lc.question_map()
    groups = [lc.ALL] + lc.groups39(coh)
    rows = []
    for field, opt, combo, gate, kind, lab in DK + OTHER:
        if opt is None:
            olab = lc.item_text(field, qm)
        else:
            q = gp[(gp["item"] == field) & (gp.cohort == lc.ALL) & (gp.o == float(opt))]
            olab = q.option_label.iloc[0]
        for g in groups:
            n = int(coh.loc[g, "n_i"])
            s = lc.sel_share(gp, field, g) if opt is None else lc.top_share(gp, field, g, [opt])
            lo, hi = lc.wilson(s, n)
            rows.append({"field": field, "option": "" if opt is None else opt, "option_label_VERBATIM": olab, "kind": kind, "about": lab, "gate": gate, "combo_id": combo,
                         "cohort": g, "group": lc.label(g, coh), "dimension": coh.loc[g, "dimension_id"], "n": n, "share": round(s, 4),
                         "count_reconstructed": int(round(s * n)), "wilson_lo": round(lo, 4), "wilson_hi": round(hi, 4), "zero": bool(round(s * n) == 0)})
    D = pd.DataFrame(rows)
    lc.write_csv(D, f"{OID}_shares.csv")
    A = D[D.cohort == lc.ALL]
    G = D[D.cohort != lc.ALL]

    def all_line(kind):
        x = A[A.kind == kind]
        return "; ".join(f"{r.field}{'' if r.option == '' else ' opt ' + str(r.option)} {r.share:.3f} ({r.count_reconstructed} people; Wilson {r.wilson_lo:.3f}–{r.wilson_hi:.3f})" for r in x.itertuples())

    def zeros(kind):
        x = G[G.kind == kind]
        return "; ".join(f"{f} {int(v.zero.sum())}/{len(v)}" for f, v in x.groupby("field", sort=False))
    dk = A[A.kind == "don't know"]
    top = G[G.kind == "don't know"].sort_values(["share", "cohort"], ascending=[False, True]).head(5)
    lc.write_summary(OID, [
        ["dont_know_all_319", all_line("don't know"), "Don't know / Not applicable, all 319, by question (Target → Case)"],
        ["dont_know_max_all", f"{dk.share.max():.3f}", f"the highest of the five 'don't know' shares (all 319): {dk.sort_values('share').field.iloc[-1]}"],
        ["dont_know_below_5pct", int((dk.share < 0.05).sum()), "of 5 questions where fewer than one in twenty of all 319 say they do not know"],
        ["groups_with_zero_dont_know", zeros("don't know"), "groups (of 39) where nobody chose 'don't know', by question"],
        ["highest_group_dont_know", "; ".join(f"{r.field} {lc.tagged(r.cohort, coh, 26)} {r.share:.2f} ({r.count_reconstructed} of {r.n})" for r in top.itertuples()), "the highest group shares (counts are small)"],
        ["s5_6_screen_out", "0 by design", "01_instrument_reconstruction/skip_logic.md R03: S5 'Don't know/Not applicable' terminated the interview — the floor, not a finding"],
        ["other_all_319", all_line("other"), "Other (please specify), all 319"],
        ["groups_with_zero_other", zeros("other"), "groups (of 39) where nobody wrote in 'Other'"],
    ])

    # ---- visual: two panels; left: 'don't know' by question (all 319 dot + Wilson bar, group shares as small ticks); right: 'Other'
    lc.setup_plot()
    fig, axes = plt.subplots(1, 2, figsize=(14, 5.8), gridspec_kw={"width_ratios": [1.15, 1]})
    for ax, kind, spec, title in ((axes[0], "don't know", DK, "'Don't know / Not applicable' — what decision-makers say they do not know"),
                                  (axes[1], "other", OTHER, "'Other (please specify)' — answers outside the options offered")):
        for i, (field, opt, combo, gate, _, lab) in enumerate(spec):
            a = A[(A.field == field) & (A.kind == kind)].iloc[0]
            g = G[(G.field == field) & (G.kind == kind)]
            ax.plot(g.share, np.full(len(g), i) + np.linspace(-0.18, 0.18, len(g)), "|", color=lc.MUTED, ms=6, alpha=0.8)
            ax.plot([a.wilson_lo, a.wilson_hi], [i, i], color=lc.INK, lw=2)
            ax.plot(a.share, i, "D", color=lc.C2 if kind == "don't know" else lc.C1, mec=lc.INK, ms=8, zorder=3)
            ax.text(max(a.wilson_hi, g.share.max()) + 0.006, i, f"{a.share:.3f} ({a.count_reconstructed} of 319)", va="center", fontsize=7.6)
        ax.set_yticks(range(len(spec)))
        ax.set_yticklabels([f"{gate.upper()} · {lc.short(lab, 46)}" for _, _, _, gate, _, lab in spec], fontsize=7.6)
        ax.invert_yaxis()
        ax.set_xlim(0, 0.2)
        ax.set_xticks([0, 0.05, 0.1, 0.15, 0.2])
        ax.set_xlabel("Share of the group (◆ all 319 with Wilson 95%; | each of the 39 groups)")
        ax.grid(axis="x", color=lc.GRID, lw=0.5)
        ax.set_title(title, loc="left", fontsize=9)
    fig.suptitle("Do decision-makers know their own process? Non-substantive answers, Target → Case", x=0.01, ha="left", fontsize=10.5)
    lc.footer(fig, f"{OID} · SM02 non-substantive answer share (Groves et al. 2009) · each question its own share on base 319, never added across questions (R01) · no test "
                   "(expected counts far below 5, R15) · groups of 11 non-overlapping dimensions, n >= 25 · marker shape and printed values, not colour alone · groups, not people (R07)",
              y=0.02)
    fig.tight_layout(rect=(0, 0.05, 1, 0.95))
    lc.save(fig, f"{OID}_dont_know.svg")
    print(pd.read_csv(lc.OUT / f"{OID}_summary.csv")[["metric", "value"]].to_string())


if __name__ == "__main__":
    main()
