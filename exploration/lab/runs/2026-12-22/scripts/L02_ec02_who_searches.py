#!/usr/bin/env python3
"""L20261222-02 — EC02 search costs (interpretive lens; Stigler 1961): at the Access gate, who does the searching — the vendor
prospecting for the customer, or the decision-maker who was already looking and screens the rest out?

Question (analytical; lead named on 2026-12-21: PT79, the information gap runs both ways — add the decision-maker's other held-back
resource, access). The vendor's frame is prospecting: the salesperson finds the customer and earns the meeting (lexicon L05/L07).
Stigler's lens asks who bears the cost of search. Three measured sides, each read inside its own question (R01): how many of the
requests to meet are screened out before they reach the decision-maker (Q5, one answer, banded percentage); how many appointments a
week the decision-maker accepts (Q6, banded); and why an appointment is taken (Q7, several answers) — because the decision-maker was
already looking for the product (Q7_1, their own search), because the vendor addressed a problem they have now (Q7_2 business,
Q7_3 IT), or because of a compelling conversation with the salesperson who scheduled it (Q7_7, the vendor's prospecting).
Method: EC02 search costs (register; Stigler, G. J. (1961). The economics of information. JPE 69(3), 213–225) — a lens that states no
quantity of its own (R12): every number is a measured share. Combinations EC02:Q5, EC02:Q6_bucketed, EC02:Q7_1, EC02:Q7_2, EC02:Q7_3,
EC02:Q7_7 (valid.csv, valid_with_condition R12). Within Q7 only: Q7_1 against Q7_7 read as robust only beyond 1.96 × the worst-case
standard error for two shares of the same people (Scott's review standard, lab_common.bound_check). Q5 median band from the group's
cumulative distribution; 'most requests screened' = options 3–5 (41% or more), with Wilson intervals. Groups: all 319 and the 39
(n >= 25) of 11 non-overlapping dimensions, each read against itself, never tested against another (R06 not engaged); the published
function × level cross groups below 25 shown only (R05). Q5, Q6 and Q7 are shown as separate panels, never added or divided (R01).
Writes outputs/L20261222-02_sides.csv, _search.svg, _summary.csv. No respondent is given a role level or stakeholder type.
Usage: python3 -I exploration/lab/runs/2026-12-22/scripts/L02_ec02_who_searches.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261222-02"
COMBOS = ["EC02:Q5", "EC02:Q6_bucketed", "EC02:Q7_1", "EC02:Q7_2", "EC02:Q7_3", "EC02:Q7_7"]
Q5_BANDS = ["0%-20%", "21%-40%", "41%-60%", "61%-80%", "81%-100%"]


def q5_median(sh):
    c = np.cumsum(sh)
    return Q5_BANDS[int(np.argmax(c >= 0.5))]


def main():
    valid = set(lc.rd("06_visualization/inventory/valid.csv").combo_id)
    assert all(c in valid for c in COMBOS)
    gp, coh, qm = lc.gate_profile(), lc.cohorts(), lc.question_map()
    groups = [lc.ALL] + lc.groups39(coh)
    shown = [c for c in coh.index if coh.loc[c, "dimension_id"] in ("D-LEVEL-IT", "D-LEVEL-BUS") and not lc.usable(c, coh)]
    rows = []
    for g in groups + shown:
        n = int(coh.loc[g, "n_i"])
        q5 = gp[(gp["item"] == "Q5") & (gp.cohort == g)].dropna(subset=["o"]).sort_values("o").share_f.values
        q6 = lc.top_share(gp, "Q6_bucketed", g, [1])
        s7 = {k: lc.sel_share(gp, f"Q7_{k}", g) for k in (1, 2, 3, 7)}
        most = float(q5[2:].sum())
        lo, hi = lc.wilson(most, n)
        d, se, rob = lc.bound_check(s7[1], s7[7], n)
        r = {"cohort": g, "group": lc.label(g, coh), "dimension": coh.loc[g, "dimension_id"], "n": n, "usable": lc.usable(g, coh),
             "q5_shares": "; ".join(f"{v:.4f}" for v in q5), "q5_median_band": q5_median(q5), "q5_most_screened_41plus": round(most, 4),
             "q5_most_lo": round(lo, 4), "q5_most_hi": round(hi, 4), "q6_one_to_five": round(q6, 4),
             "q7_1_already_looking": round(s7[1], 4), "q7_2_business_problem": round(s7[2], 4), "q7_3_it_problem": round(s7[3], 4),
             "q7_7_salesperson_conversation": round(s7[7], 4), "q7_1_minus_q7_7": round(s7[1] - s7[7], 4), "worst_case_se": round(se, 4),
             "own_search_ahead_robust": bool(rob and s7[1] > s7[7] and lc.usable(g, coh)),
             "conversation_ahead": bool(s7[7] > s7[1]), "combo_ids": "; ".join(COMBOS)}
        for k in (1, 7):
            a, b = lc.wilson(s7[k], n)
            r[f"q7_{k}_lo"], r[f"q7_{k}_hi"] = round(a, 4), round(b, 4)
        rows.append(r)
    D = pd.DataFrame(rows)
    D["wording_VERBATIM"] = ("Q5 'In your best estimate, what percentage of the requests to meet with you are screened out by a staff member or administrative staff member?' | "
                             f"Q6 '{qm[qm.item_id == 'Q6'].stem.iloc[0]}' | Q7 '{qm[qm.item_id == 'Q7_1'].stem.iloc[0]}' 1 '{lc.item_text('Q7_1', qm)}' 2 '{lc.item_text('Q7_2', qm)}' "
                             f"3 '{lc.item_text('Q7_3', qm)}' 7 '{lc.item_text('Q7_7', qm)}'")
    lc.write_csv(D, f"{OID}_sides.csv")
    U = D[D.usable & (D.cohort != lc.ALL)]
    a = D[D.cohort == lc.ALL].iloc[0]
    lvl = D[D.dimension == "D-LEVEL"]
    cf = D[D.dimension == "D-CONTACTFREQ"]
    lc.write_summary(OID, [
        ["screened_all_319", f"median band {a.q5_median_band}; 41% or more screened {a.q5_most_screened_41plus:.3f} (Wilson {a.q5_most_lo:.3f}–{a.q5_most_hi:.3f})",
         f"Q5 shares 0–20 / 21–40 / 41–60 / 61–80 / 81–100: {a.q5_shares}"],
        ["accept_one_to_five_all_319", f"{a.q6_one_to_five:.3f}", "Q6: one to five appointments a week"],
        ["reasons_all_319", f"already looking {a.q7_1_already_looking:.3f}; business problem {a.q7_2_business_problem:.3f}; IT problem {a.q7_3_it_problem:.3f}; "
                            f"salesperson's conversation {a.q7_7_salesperson_conversation:.3f}", "Q7 share selecting"],
        ["own_search_vs_conversation_all", f"{a.q7_1_minus_q7_7:+.3f}", f"Q7_1 minus Q7_7 (worst-case SE {a.worst_case_se:.3f}; robust {bool(abs(a.q7_1_minus_q7_7) > 1.96 * a.worst_case_se)})"],
        ["groups", len(U), "groups (n >= 25) in the 11 non-overlapping dimensions"],
        ["own_search_ahead_groups", int(U.own_search_ahead_robust.sum()), f"of {len(U)} groups: already looking ahead of the salesperson's conversation beyond the worst-case bound; reversed in {int(U.conversation_ahead.sum())}"],
        ["median_band_by_group", "; ".join(f"{k} {v}" for k, v in U.q5_median_band.value_counts().reindex(Q5_BANDS).dropna().astype(int).items()), "groups by their Q5 median band"],
        ["most_screened_range", f"{U.q5_most_screened_41plus.min():.3f}–{U.q5_most_screened_41plus.max():.3f}", "41% or more of requests screened out, across groups"],
        ["conversation_range", f"{U.q7_7_salesperson_conversation.min():.3f}–{U.q7_7_salesperson_conversation.max():.3f}", "Q7_7 across groups"],
        ["looking_range", f"{U.q7_1_already_looking.min():.3f}–{U.q7_1_already_looking.max():.3f}", "Q7_1 across groups"],
        ["level", "; ".join(f"{coh.loc[r.cohort, 'label']} screened 41%+ {r.q5_most_screened_41plus:.2f} / looking {r.q7_1_already_looking:.2f} / conversation {r.q7_7_salesperson_conversation:.2f}" for r in lvl.itertuples()), ""],
        ["contact_frequency", "; ".join(f"{lc.short(coh.loc[r.cohort, 'label'], 30)} screened 41%+ {r.q5_most_screened_41plus:.2f} / looking {r.q7_1_already_looking:.2f} / conversation {r.q7_7_salesperson_conversation:.2f}" for r in cf.itertuples()), ""],
        ["most_screened_groups", "; ".join(f"{lc.tagged(r.cohort, coh)} {r.q5_most_screened_41plus:.2f}" for r in U.sort_values(['q5_most_screened_41plus', 'cohort'], ascending=[False, True]).head(4).itertuples()), ""],
        ["shown_only", "; ".join(f"{lc.tagged(r.cohort, coh)} (n {r.n}) screened 41%+ {r.q5_most_screened_41plus:.2f}, looking {r.q7_1_already_looking:.2f}" for r in D[~D.usable].itertuples()), "below 25: shown, not compared (R05)"],
    ])

    # ---- visual: three side-by-side panels sharing the group axis — Q5 screened 41%+, Q7_1 vs Q7_7 dumbbell, Q6 1–5 a week
    lc.setup_plot()
    P = pd.concat([D[D.cohort == lc.ALL], U.sort_values(["q7_1_minus_q7_7", "cohort"], ascending=[True, True]), D[~D.usable]])
    fig, (a1, a2, a3) = plt.subplots(1, 3, figsize=(15, 15), sharey=True, gridspec_kw={"width_ratios": [1, 1.6, 0.8]})
    y = np.arange(len(P))
    a1.barh(y, P.q5_most_screened_41plus, color=lc.C4, hatch="//", edgecolor=lc.INK, lw=0.4)
    a1.errorbar(P.q5_most_screened_41plus, y, xerr=[P.q5_most_screened_41plus - P.q5_most_lo, P.q5_most_hi - P.q5_most_screened_41plus], fmt="none", ecolor=lc.INK, lw=0.7)
    for yi, v in enumerate(P.q5_most_screened_41plus):
        a1.text(0.98, yi, f"{v:.2f}", va="center", ha="right", fontsize=6.8)
    a1.set_xlim(0, 1)
    a1.set_title("Q5: 41% or more of requests\nto meet screened out by staff", loc="left", fontsize=8.8)
    for yi, r in enumerate(P.itertuples()):
        a2.plot([r.q7_7_salesperson_conversation, r.q7_1_already_looking], [yi, yi], color=lc.INK if r.own_search_ahead_robust else lc.MUTED, lw=1.0 if r.own_search_ahead_robust else 0.6)
    a2.plot(P.q7_7_salesperson_conversation, y, "o", color="white", mec=lc.INK, ms=6, label="Q7_7 compelling conversation with the salesperson who scheduled it")
    a2.plot(P.q7_1_already_looking, y, "D", color=lc.C1, mec=lc.INK, ms=6, label="Q7_1 I was already actively looking for the product")
    for yi, r in enumerate(P.itertuples()):
        a2.text(1.0, yi, f"{r.q7_1_minus_q7_7:+.2f}", va="center", ha="right", fontsize=6.8)
    a2.set_xlim(0, 1.02)
    a2.axvline(0.5, color=lc.GRID, lw=0.8, ls="--")
    a2.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), frameon=False, fontsize=7.6)
    a2.set_title("Q7: why an appointment is taken (share selecting); dark line = own search ahead beyond the worst-case bound", loc="left", fontsize=8.4, pad=30)
    a3.barh(y, P.q6_one_to_five, color="#e0e0e0", edgecolor=lc.INK, lw=0.4)
    for yi, v in enumerate(P.q6_one_to_five):
        a3.text(0.02, yi, f"{v:.2f}", va="center", fontsize=6.8)
    a3.set_xlim(0, 1)
    a3.set_title("Q6: accepts one to five\nappointments a week", loc="left", fontsize=8.8)
    a1.set_yticks(y)
    a1.set_yticklabels([lc.tagged(c, coh, 30) + ("" if u else " (shown only)") for c, u in zip(P.cohort, P.usable)], fontsize=7.3)
    a1.set_ylim(len(P) - 0.4, -0.8)
    for ax in (a1, a2, a3):
        ax.grid(axis="x", color=lc.GRID, lw=0.4)
        ax.set_xlabel("Share of the group")
    fig.suptitle(f"Who does the searching at the door? All 319: {a.q7_1_already_looking:.2f} take an appointment because they were already looking, "
                 f"{a.q7_7_salesperson_conversation:.2f} because of the salesperson's conversation; {a.q5_most_screened_41plus:.2f} have 41% or more of requests screened out",
                 x=0.01, ha="left", fontsize=10)
    lc.footer(fig, f"{OID} · EC02 search costs (Stigler 1961; register lens, R12: states no quantity of its own) · {', '.join(COMBOS)} · three questions in three panels, never "
                   "added or divided (R01) · Q7_1 vs Q7_7 within one question against the worst-case bound · groups sorted by Q7_1 minus Q7_7 · values printed; hatch and marker "
                   "shape, not colour alone · groups, not people (R07)", y=0.03)
    fig.tight_layout(rect=(0, 0.04, 1, 0.97))
    lc.save(fig, f"{OID}_search.svg")
    print(pd.read_csv(lc.OUT / f"{OID}_summary.csv")[["metric", "value"]].to_string())


if __name__ == "__main__":
    main()
