#!/usr/bin/env python3
"""L20261223-03 — EC03 transaction costs (interpretive lens) at Vision: who bears the cost of carrying the idea inside the decision-maker's
company — the vendor's 'champion', or the decision-maker who struggles to get others on board?

Question (analytical; inversion). The vendor's frame names the customer its champion, its internal advocate — the one who multithreads the
deal inside (lexicon L17), and the buying committee a map to work (L18). L17 is the one vendor belief the lab had never examined by id
(L20261222-08). Inverted to the decision-maker's side: how many find the material easy to pass on inside, and how many saw a purchase stall
because getting others on board, the widening circle, or the lack of anyone to hand it to became too much?
Design (stated before results): register EC03 (Williamson 1985), an interpretive lens that states no quantity of its own (R12) and applies
at Vision and Case (R13: all four fields are Vision in the data register). Engine combinations EC03:Q12_3__top2, EC03:Q15_4, EC03:Q15_5,
EC03:Q15_6 (valid.csv). Four panels, never added, divided or placed on one scale (R01): Q12_3 agree + strongly agree (agreement scale);
Q15_4, Q15_5, Q15_6 (separate yes/no options of the pull-back question). Within Q15 only, the union of Q15_4 and Q15_5 is bounded with
Fréchet–Hoeffding bounds (method candidate LM24, used again unchanged): at least the larger share, at most the sum (capped at 1) — the
source holds no respondent-level answers (R04), so no single figure is given. Shares with Wilson 95% intervals for all 319; ranges over the
39 groups (n >= 25, 11 non-overlapping dimensions); groups read against themselves (R06 not engaged); below 25 shown only (R05).
No respondent is given a role level or stakeholder type. The study date is not used.
Writes outputs/L20261223-03_panels.csv, _panels.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-23/scripts/L03_ec03_carrying_it_inside.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261223-03"
FIELDS = [("Q12_3", "top2", "EC03:Q12_3__top2", "L16/L17"), ("Q15_4", "sel", "EC03:Q15_4", "L18"), ("Q15_5", "sel", "EC03:Q15_5", "L17"),
          ("Q15_6", "sel", "EC03:Q15_6", "L19")]


def share(gp, it, kind, g):
    return lc.top_share(gp, it, g, [3, 4]) if kind == "top2" else lc.sel_share(gp, it, g)


def main():
    gp, coh, qm = lc.gate_profile(), lc.cohorts(), lc.question_map()
    groups = [lc.ALL] + lc.groups39(coh)
    small = [g for g in coh.index if g != lc.ALL and coh.loc[g, "dimension_id"] in lc.exclusive_dims() and not lc.usable(g, coh)]
    rows = []
    for g in groups + small:
        n = int(coh.loc[g, "n_i"])
        for it, kind, combo, lexid in FIELDS:
            s = share(gp, it, kind, g)
            lo, hi = lc.wilson(s, n)
            rows.append({"cohort": g, "label": lc.label(g, coh), "dimension": "ALL" if g == lc.ALL else coh.loc[g, "dimension_id"], "n": n,
                         "usable": g in groups, "field": it + ("__top2" if kind == "top2" else ""), "lexicon": lexid,
                         "item_text_VERBATIM": lc.item_text(it, qm) + (" (Agree + Strongly agree)" if kind == "top2" else ""),
                         "share": round(s, 4), "wilson_lo": round(lo, 4), "wilson_hi": round(hi, 4), "combo_id": combo})
    T = pd.DataFrame(rows)
    lc.write_csv(T, f"{OID}_panels.csv")
    U = T[T.usable & (T.cohort != lc.ALL)]
    A = T[T.cohort == lc.ALL].set_index("field")

    def rng(f):
        s = U[U.field == f].sort_values("share")
        return f"{s.share.iloc[0]:.3f} ({lc.tagged(s.cohort.iloc[0], coh)}) – {s.share.iloc[-1]:.3f} ({lc.tagged(s.cohort.iloc[-1], coh)})"
    a4, a5 = A.loc["Q15_4", "share"], A.loc["Q15_5", "share"]
    j_lo, j_hi = lc.frechet(a4, a5)          # joint (both) bounds; the union follows as a4 + a5 − joint
    lo, hi = a4 + a5 - j_hi, a4 + a5 - j_lo   # = max(a4, a5), min(1, a4 + a5)
    union = {}
    for g in lc.groups39(coh):
        s4 = U[(U.cohort == g) & (U.field == "Q15_4")].share.iloc[0]
        s5 = U[(U.cohort == g) & (U.field == "Q15_5")].share.iloc[0]
        union[g] = (max(s4, s5), min(1.0, s4 + s5))
    lvl = [g for g in lc.ORDERED["D-LEVEL"] if lc.usable(g, coh)]
    share_easy_below_half = int((U[U.field == "Q12_3__top2"].share < 0.5).sum())
    lc.write_summary(OID, [
        ["all_319", "; ".join(f"{f} {A.loc[f, 'share']:.3f} (Wilson {A.loc[f, 'wilson_lo']:.3f}–{A.loc[f, 'wilson_hi']:.3f})" for f in A.index), "share of all 319"],
        ["union_q15_4_5_all", f"{lo:.3f}–{hi:.3f}", "Fréchet–Hoeffding bounds on the share selecting Q15_4 or Q15_5 (LM24); no single figure without respondent data (R04)"],
        ["union_lower_bound_range", f"{min(v[0] for v in union.values()):.3f}–{max(v[0] for v in union.values()):.3f}", "lower bound across the 39 groups"],
        ["groups", len(lc.groups39(coh)), "39 groups (n >= 25) of 11 non-overlapping dimensions"],
        ["easy_share_range", rng("Q12_3__top2"), "Q12_3 agree + strongly agree across groups"],
        ["easy_below_half_groups", share_easy_below_half, "groups where fewer than half agree they can easily share material inside"],
        ["committee_range", rng("Q15_4"), "Q15_4 across groups"],
        ["internal_sale_range", rng("Q15_5"), "Q15_5 across groups"],
        ["delegate_range", rng("Q15_6"), "Q15_6 across groups"],
        ["level", "; ".join(f"{coh.loc[g, 'label']}: easy {U[(U.cohort == g) & (U.field == 'Q12_3__top2')].share.iloc[0]:.2f} / committee "
                            f"{U[(U.cohort == g) & (U.field == 'Q15_4')].share.iloc[0]:.2f} / on board {U[(U.cohort == g) & (U.field == 'Q15_5')].share.iloc[0]:.2f} / "
                            f"delegate {U[(U.cohort == g) & (U.field == 'Q15_6')].share.iloc[0]:.2f}" for g in lvl), "combined level, n >= 25"],
        ["shown_only", "; ".join(f"{lc.tagged(r.cohort, coh)} (n {r.n}) on board {r.share:.2f}" for r in T[(~T.usable) & (T.field == 'Q15_5')].itertuples()), "n < 25, never compared (R05)"],
    ])

    # ---- visual: four panels; each group a dot (marker by dimension family), all 319 with Wilson bar; no shared axis across panels
    lc.setup_plot()
    fig, axes = plt.subplots(1, 4, figsize=(15.5, 7.2), sharey=True)
    order = lc.groups39(coh)
    ys = np.arange(len(order))
    mk = {"D-FUNCTION": "o", "D-LEVEL-IT": "s", "D-LEVEL-BUS": "D", "D-LEVEL": "^", "D-REVENUE": "v", "D-EMPLOYEES": "P", "D-COUNTRY": "X",
          "D-REGION": "*", "D-CONTACTFREQ": "h", "D-SELLSTO": "<", "D-INDUSTRY7": ">"}
    for ax, (it, kind, combo, lexid) in zip(axes, FIELDS):
        f = it + ("__top2" if kind == "top2" else "")
        a = A.loc[f]
        ax.axvspan(a.wilson_lo, a.wilson_hi, color=lc.GRID, alpha=0.6, lw=0)
        ax.axvline(a.share, color=lc.INK, lw=1)
        for y, g in zip(ys, order):
            s = U[(U.cohort == g) & (U.field == f)].share.iloc[0]
            ax.scatter(s, y, marker=mk[coh.loc[g, "dimension_id"]], s=26, color=lc.C1 if kind == "top2" else lc.C2, edgecolor=lc.INK, lw=0.3)
        ax.set_title(f"{f} · {lexid}\n{lc.short(a.item_text_VERBATIM, 58)}\nall 319: {a.share:.2f}", loc="left", fontsize=8.2)
        ax.set_xlim(0, 0.8 if kind == "top2" else 0.5)
        ax.grid(axis="x", color=lc.GRID, lw=0.5)
        ax.set_xlabel("share agreeing" if kind == "top2" else "share selecting (several answers)", fontsize=8)
    axes[0].set_yticks(ys)
    axes[0].set_yticklabels([lc.tagged(g, coh) for g in order], fontsize=7)
    axes[0].invert_yaxis()
    fig.suptitle("Carrying the idea inside: passing material on (Q12_3) beside the internal reasons a purchase stalled (Q15_4–6) — four panels, four scales, never combined",
                 x=0.01, ha="left", fontsize=10.5)
    fig.tight_layout(rect=(0, 0.04, 1, 0.95))
    lc.footer(fig, f"{OID} · EC03 transaction costs lens (Williamson 1985; R12, R13) · grey band = all 319 Wilson 95% · marker shape = dimension · "
              f"Q15_4 or Q15_5, all 319: between {lo:.2f} and {hi:.2f} (Fréchet bounds, LM24) · groups, not people (R07)", y=0.015)
    lc.save(fig, f"{OID}_panels.svg")
    print(open(lc.OUT / f"{OID}_summary.csv").read())


if __name__ == "__main__":
    main()
