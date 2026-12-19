#!/usr/bin/env python3
"""L20261218-03 — DS04 median category of Q17 (how hard it is to develop the business case) inside every group, with the margin by
which each median would move (Vision gate, translated toward Case).

Question. The vendor's view of the business case is a deliverable it hands over (lexicon L20 'business case; ROI calculator; value
engineering'). From the decision-maker's side the question is their own effort: how hard is it, in their company, to develop a business
case that justifies a purchase — and is it hard for everyone, or only for some kinds of decision-maker?

Method: DS04 median category (engine combination DS04:Q17, checked in valid.csv; Stevens 1946 — ordinal: a median, never a mean).
Q17 options 1–5 are ordered from 'Very easy, we do it all the time' to 'We don't have the capability to do this work, we would need
external help for this' (VERBATIM); option 6 'Don't know/Not applicable' is non-substantive and left out of the median (its share is
reported). Shares are renormalised over options 1–5 within each group before the median is taken. Descriptive only: no test between
groups (R06 not engaged); n < 25 shown only (R05).
Margin (fixed before results): the median category is the first whose cumulative share reaches 0.5; the margin is the distance of the
cumulative share at the category below the median from 0.5 (how many share points would have to move down for the median to drop) and
of the cumulative share at the median from 0.5 (how many would have to move up for it to rise) — the smaller of the two is reported.
Interpretive lens (stated, no quantity of its own — R12; R13: Vision and Case): EC03 transaction costs (Williamson 1985) — the effort
of building the case is a cost the decision-maker bears to complete the purchase.
Groups: All 319, the 39 usable groups of the 11 non-overlapping dimensions, and the published function × level cross.
Writes outputs/L20261218-03_medians.csv, _medians.svg, _summary.csv. Groups, not people (R07). No respondent is given a role level or
stakeholder type.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261218-03"
SUBST = [1, 2, 3, 4, 5]
SHORT = {1: "very easy", 2: "sometimes challenging", 3: "always challenging", 4: "extremely challenging, done before", 5: "no capability, need help"}


def main():
    valid = set(lc.rd("06_visualization/inventory/valid.csv").combo_id)
    assert "DS04:Q17" in valid and "EC03:Q17" in valid
    gp, coh = lc.gate_profile(), lc.cohorts()
    q = gp[gp["item"] == "Q17"].dropna(subset=["o"])
    labels = q.drop_duplicates("o").set_index("o").option_label.to_dict()
    groups = [lc.ALL] + lc.groups39(coh)
    for d in ("D-LEVEL-IT", "D-LEVEL-BUS"):
        groups += [c for c in coh.index if coh.loc[c, "dimension_id"] == d and c not in groups]
    T = q.pivot_table(index="cohort", columns="o", values="share_f", aggfunc="first").reindex(index=groups).fillna(0.0)
    rows = []
    for g in groups:
        n = 319 if g == lc.ALL else int(coh.loc[g, "n_i"])
        s = np.array([T.loc[g, float(k)] for k in SUBST])
        dk = float(T.loc[g, 6.0]) if 6.0 in T.columns else 0.0
        p = s / s.sum()
        cum = np.cumsum(p)
        med = int(np.argmax(cum >= 0.5 - 1e-12)) + 1
        below = cum[med - 2] if med > 1 else 0.0
        margin_down = 0.5 - below
        margin_up = cum[med - 1] - 0.5
        rows.append({"cohort": g, "group": "All 319" if g == lc.ALL else coh.loc[g, "label"], "dimension": "All" if g == lc.ALL else coh.loc[g, "dimension_id"],
                     "n": n, "usable": n >= lc.MIN_N, **{f"p{k}": round(float(p[k - 1]), 4) for k in SUBST}, "dont_know_share": round(dk, 4),
                     "median_category": med, "median_label_VERBATIM": labels[float(med)], "cum_below_median": round(float(below), 4),
                     "cum_at_median": round(float(cum[med - 1]), 4), "margin_to_move": round(float(min(margin_down, margin_up)), 4),
                     "nearer_move": "down" if margin_down < margin_up else "up",
                     "always_or_harder_3to5": round(float(p[2:].sum()), 4), "combo_id": "DS04:Q17"})
    R = pd.DataFrame(rows)
    lc.write_csv(R, f"{OID}_medians.csv")
    U = R[R.usable]
    a = R[R.cohort == lc.ALL].iloc[0]
    meds = U.median_category.value_counts().sort_index()
    other = U[U.median_category != a.median_category]
    near = U.sort_values("margin_to_move").head(5)
    lev = U[U.dimension == "D-LEVEL"].set_index("group")

    def tg(c):
        return "All 319" if c == lc.ALL else lc.tagged(c, coh)

    lc.write_summary(OID, [
        ["all_319", f"median {a.median_category} '{a.median_label_VERBATIM}'", f"cumulative {a.cum_below_median:.3f} below, {a.cum_at_median:.3f} at the median; margin {a.margin_to_move:.3f} ({a.nearer_move}); "
         f"'Don't know/Not applicable' {a.dont_know_share:.3f} left out"],
        ["all_319_distribution", "; ".join(f"{k} {SHORT[k]} {a[f'p{k}']:.3f}" for k in SUBST), "renormalised over options 1–5"],
        ["all_319_always_or_harder", f"{a.always_or_harder_3to5:.3f}", "options 3–5: always challenging, extremely challenging, or no capability"],
        ["groups_read", len(U), "usable groups incl. All 319 and the function × level cross"],
        ["median_counts", "; ".join(f"{k} ({SHORT[k]}) {v}" for k, v in meds.items()), f"of {len(U)} usable groups"],
        ["groups_off_the_all_median", len(other), "; ".join(f"{tg(r.cohort)} median {r.median_category} (margin {r.margin_to_move:.3f})" for r in other.itertuples()) or "none"],
        ["closest_to_moving", "; ".join(f"{tg(r.cohort)} {r.margin_to_move:.3f} {r.nearer_move}" for r in near.itertuples()), "smallest margins (share points that would move the median)"],
        ["always_or_harder_range", f"{U.always_or_harder_3to5.min():.2f}–{U.always_or_harder_3to5.max():.2f}",
         f"lowest {tg(U.loc[U.always_or_harder_3to5.idxmin(), 'cohort'])}; highest {tg(U.loc[U.always_or_harder_3to5.idxmax(), 'cohort'])}"],
        ["very_easy_range", f"{U.p1.min():.2f}–{U.p1.max():.2f}", f"'Very easy, we do it all the time': lowest {tg(U.loc[U.p1.idxmin(), 'cohort'])}; highest {tg(U.loc[U.p1.idxmax(), 'cohort'])}"],
        ["level", "; ".join(f"{g} median {lev.loc[g, 'median_category']} (3–5 {lev.loc[g, 'always_or_harder_3to5']:.2f}; very easy {lev.loc[g, 'p1']:.2f})" for g in ["C-level", "Vice president", "Director", "Manager"]), "combined level"],
    ])

    # ---- visual: 100% stacked bars (options 1–5, hatched, labelled), median marked with a black notch and its number
    lc.setup_plot()
    order = ["All"] + list(lc.exclusive_dims()) + ["D-LEVEL-IT", "D-LEVEL-BUS"]
    R["k"] = R.dimension.map({d: i for i, d in enumerate(order)})
    show = R.sort_values("k", kind="stable").reset_index(drop=True)
    cols = ["#f7f7f7", "#d1e5f0", "#92c5de", "#4393c3", "#2166ac"]
    hatches = ["", "..", "//", "xx", "\\\\"]
    fig, ax = plt.subplots(figsize=(11, 0.27 * len(show) + 2.2))
    for i, r in show.iterrows():
        left = 0.0
        for k in SUBST:
            w = r[f"p{k}"]
            ax.barh(i, w, left=left, color=cols[k - 1] if r.usable else "#ffffff", hatch=hatches[k - 1], edgecolor=lc.MUTED if r.usable else lc.GRID, lw=0.4,
                    label=f"{k} {labels[float(k)][:58]}" if i == 0 else None)
            left += w
        ax.plot([r.cum_below_median, r.cum_below_median], [i - 0.42, i + 0.42], color=lc.INK, lw=1.6)
        ax.text(1.01, i, f"median {r.median_category}  (margin {r.margin_to_move:.2f})", va="center", fontsize=7, color=lc.INK if r.usable else lc.MUTED)
    ax.axvline(0.5, color=lc.C2, lw=0.9, ls="--")
    prev = None
    for i, r in show.iterrows():
        if r.dimension != prev and i:
            ax.axhline(i - 0.5, color=lc.GRID, lw=0.6)
        prev = r.dimension
    ax.set_yticks(range(len(show)))
    ax.set_yticklabels([("All 319" if r.cohort == lc.ALL else lc.tagged(r.cohort, coh, 30)) + (f" ({r.n})" if r.usable else f" ({r.n}, shown only)") for r in show.itertuples()], fontsize=7.6)
    ax.set_ylim(len(show) - 0.4, -0.6)
    ax.set_xlim(0, 1.0)
    ax.set_xlabel("Share of the group (options 1–5, renormalised; 'Don't know/Not applicable' left out) — dashed line at 0.5")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.045 - 1.0 / len(show)), ncol=2, fontsize=7.2, frameon=False)
    ax.set_title("How hard is it to develop a business case that justifies a purchase? (Q17) — median inside every group", loc="left", fontsize=10.5)
    lc.footer(fig, f"{OID} · DS04 median category (ordinal; no mean) · black notch = where the median category starts · margin = share points that would move the median · "
                   "grey outline = n < 25, shown only (R05) · groups, not people (R07) · lens EC03 transaction costs, interpretive only (R12)", y=-0.075)
    lc.save(fig, f"{OID}_medians.svg")
    print(R[["group", "n", "median_category", "margin_to_move", "always_or_harder_3to5", "p1"]].to_string())


if __name__ == "__main__":
    main()
