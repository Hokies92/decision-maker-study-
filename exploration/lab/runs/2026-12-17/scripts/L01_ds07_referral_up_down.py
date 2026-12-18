#!/usr/bin/env python3
"""L20261217-01 — DS07 mirror across the org chart: a referral from a subordinate (Q4_3) beside a referral from a superior (Q4_4),
inside every group of decision-makers (Access).

Question. The vendor's door-opening playbook runs top-down: get the executive, and the executive sends you down (lexicon L07
'warm intro; referral'). Reflected across the org chart: how often does a decision-maker initiate a meeting after a referral from
someone who reports to them, against one from someone they report to — and does that flip as one moves up the levels?

Method: DS07 difference between two items of the same question (engine combinations DS07:Q4_3__topbox+Q4_4__topbox and
DS07:Q4_3__top2+Q4_4__top2, checked in valid.csv): same stem, same scale, same base, same people (R01 and R11 not engaged). A difference
is called robust only when it exceeds 1.96 × the worst-case standard error for two shares answered by the same people
(Cauchy–Schwarz bound; the standard adopted at Scott's review of 2026-12-03; lc.bound_check). Shares are not compared between groups
here — each group is read against itself (R06 not engaged); groups below n = 25 are shown, never read (R05).
Groups: the 39 usable groups of the 11 non-overlapping dimensions, plus the published function × level cross (D-LEVEL-IT, D-LEVEL-BUS).
Interpretive lens (stated, no quantity of its own — R12): EC02 search costs at Access (Stigler 1961) — a referral is a search cost the
decision-maker pays someone else to bear; whose search they trust is the reading.
Writes outputs/L20261217-01_pairs.csv, _mirror.svg, _summary.csv. Groups, not people (R07). No respondent is given a role level or
stakeholder type.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261217-01"
CUTS = {"topbox": ([4], "Frequently"), "top2": ([3, 4], "Occasionally or frequently")}
LEVEL_ORDER = ["C-level", "Vice president", "Director", "Manager"]


def main():
    valid = set(lc.rd("06_visualization/inventory/valid.csv").combo_id)
    for c in CUTS:
        assert f"DS07:Q4_3__{c}+Q4_4__{c}" in valid, c
    gp, coh, qm = lc.gate_profile(), lc.cohorts(), lc.question_map()
    groups = [lc.ALL] + lc.groups39(coh)
    for d in ("D-LEVEL-IT", "D-LEVEL-BUS"):
        groups += [c for c in coh.index if coh.loc[c, "dimension_id"] == d and c not in groups]
    gpi = gp.dropna(subset=["o"]).set_index(["item", "cohort", "o"]).share_f
    rows = []
    for g in groups:
        n = 319 if g == lc.ALL else int(coh.loc[g, "n_i"])
        dim = "All" if g == lc.ALL else coh.loc[g, "dimension_id"]
        for cut, (opts, cname) in CUTS.items():
            a = sum(float(gpi.get(("Q4_3", g, float(o)), 0.0)) for o in opts)
            b = sum(float(gpi.get(("Q4_4", g, float(o)), 0.0)) for o in opts)
            diff, se, robust = lc.bound_check(a, b, n)
            rows.append({"cohort": g, "group": "All 319" if g == lc.ALL else coh.loc[g, "label"], "dimension": dim, "n": n, "usable": n >= lc.MIN_N,
                         "cut": cut, "cut_label": cname, "subordinate_Q4_3": round(a, 4), "superior_Q4_4": round(b, 4),
                         "superior_minus_subordinate": round(b - a, 4), "worst_case_se": round(se, 4), "robust_1_96": bool(robust and n >= lc.MIN_N),
                         "direction": "superior" if b > a else ("subordinate" if a > b else "equal"),
                         "combo_id": f"DS07:Q4_3__{cut}+Q4_4__{cut}"})
    R = pd.DataFrame(rows)
    lc.write_csv(R, f"{OID}_pairs.csv")

    tb = R[(R.cut == "topbox") & R.usable]
    t2 = R[(R.cut == "top2") & R.usable]
    allr = R[(R.cohort == lc.ALL)].set_index("cut")
    lev = tb[tb.dimension == "D-LEVEL"].set_index("group")
    levit = R[(R.cut == "topbox") & (R.dimension == "D-LEVEL-IT")].set_index("group")
    levbus = R[(R.cut == "topbox") & (R.dimension == "D-LEVEL-BUS")].set_index("group")
    rob_tb = tb[tb.robust_1_96]
    rob_t2 = t2[t2.robust_1_96]
    lc.write_summary(OID, [
        ["all_319", f"subordinate {allr.loc['topbox', 'subordinate_Q4_3']:.3f} vs superior {allr.loc['topbox', 'superior_Q4_4']:.3f}",
         f"'Frequently'; worst-case SE {allr.loc['topbox', 'worst_case_se']:.3f}; robust {bool(allr.loc['topbox', 'robust_1_96'])}; occasionally or frequently: "
         f"{allr.loc['top2', 'subordinate_Q4_3']:.3f} vs {allr.loc['top2', 'superior_Q4_4']:.3f} (robust {bool(allr.loc['top2', 'robust_1_96'])})"],
        ["groups_read", len(tb), "usable groups (n >= 25) incl. the function × level cross; All 319 included"],
        ["superior_higher_topbox", int((tb.direction == "superior").sum()), f"of {len(tb)}; subordinate higher {int((tb.direction == 'subordinate').sum())}"],
        ["robust_topbox", len(rob_tb), "; ".join(f"{lc.tagged(r.cohort, coh) if r.cohort != lc.ALL else 'All 319'} {r.subordinate_Q4_3:.2f}/{r.superior_Q4_4:.2f}" for r in rob_tb.itertuples()) or "none"],
        ["robust_top2", len(rob_t2), "; ".join(f"{lc.tagged(r.cohort, coh) if r.cohort != lc.ALL else 'All 319'} {r.subordinate_Q4_3:.2f}/{r.superior_Q4_4:.2f}" for r in rob_t2.itertuples()) or "none"],
        ["robust_subordinate_higher", int((rob_tb.direction == "subordinate").sum() + (rob_t2.direction == "subordinate").sum()), "robust cells (either cut) where the subordinate's referral leads"],
        ["level_topbox", "; ".join(f"{g} {lev.loc[g, 'subordinate_Q4_3']:.2f}/{lev.loc[g, 'superior_Q4_4']:.2f}" for g in LEVEL_ORDER), "subordinate / superior, 'Frequently', combined level"],
        ["level_gap", "; ".join(f"{g} {lev.loc[g, 'superior_minus_subordinate']:+.2f}" for g in LEVEL_ORDER), "superior − subordinate within each level (same people)"],
        ["it_level_topbox", "; ".join(f"{g} {r.subordinate_Q4_3:.2f}/{r.superior_Q4_4:.2f}{'' if r.usable else ' (shown only)'}" for g, r in levit.iterrows()), "IT decision-makers by level"],
        ["bus_level_topbox", "; ".join(f"{g} {r.subordinate_Q4_3:.2f}/{r.superior_Q4_4:.2f}{'' if r.usable else ' (shown only)'}" for g, r in levbus.iterrows()), "business decision-makers by level"],
        ["largest_gap_topbox", "; ".join(f"{lc.tagged(r.cohort, coh) if r.cohort != lc.ALL else 'All 319'} {r.superior_minus_subordinate:+.2f}" for r in tb.reindex(tb.superior_minus_subordinate.abs().sort_values(ascending=False).index).head(5).itertuples()), "largest |superior − subordinate|"],
    ])

    # ---- visual: one row per group, subordinate (open circle) and superior (filled triangle) on 'Frequently'; robust marked with '*'
    lc.setup_plot()
    show = R[R.cut == "topbox"].copy()
    order = ["All"] + [d for d in lc.exclusive_dims()] + ["D-LEVEL-IT", "D-LEVEL-BUS"]
    show["k"] = show.dimension.map({d: i for i, d in enumerate(order)})
    show = show.sort_values(["k"], kind="stable").reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(10.5, 0.27 * len(show) + 1.8))
    for i, r in show.iterrows():
        a, b = r.subordinate_Q4_3, r.superior_Q4_4
        ax.plot([a, b], [i, i], color=lc.MUTED if r.usable else lc.GRID, lw=1.2, zorder=1)
        ax.plot(a, i, "o", mfc="white", mec=lc.C1 if r.usable else lc.GRID, mew=1.4, ms=6.5, zorder=3, label="referral from a subordinate (Q4_3)" if i == 0 else None)
        ax.plot(b, i, "^", color=lc.C2 if r.usable else lc.GRID, mec=lc.INK if r.usable else lc.GRID, mew=0.4, ms=7, zorder=3, label="referral from a superior (Q4_4)" if i == 0 else None)
        if r.robust_1_96:
            ax.text(max(a, b) + 0.015, i, "*", va="center", fontsize=11, fontweight="bold")
    ax.axvline(show.loc[0, "subordinate_Q4_3"], color=lc.C1, lw=0.6, ls=":")
    ax.axvline(show.loc[0, "superior_Q4_4"], color=lc.C2, lw=0.6, ls=":")
    prev = None
    for i, r in show.iterrows():
        if r.dimension != prev and i:
            ax.axhline(i - 0.5, color=lc.GRID, lw=0.6)
        prev = r.dimension
    ax.set_yticks(range(len(show)))
    ax.set_yticklabels([("All 319" if r.cohort == lc.ALL else lc.tagged(r.cohort, coh, 30)) + (f" ({r.n})" if r.usable else f" ({r.n}, shown only)") for r in show.itertuples()], fontsize=7.6)
    ax.set_ylim(len(show) - 0.4, -0.6)
    ax.set_xlim(0, 0.8)
    ax.set_xlabel("Share who initiate a meeting 'Frequently' after the referral (Q4, same people, same scale)")
    ax.legend(loc="lower right", fontsize=8, frameon=True, framealpha=0.95)
    ax.set_title("Up or down the org chart: whose referral makes a decision-maker initiate a meeting (Access)", loc="left", fontsize=10.5)
    lc.footer(fig, f"{OID} · DS07 within each group (same people): * = difference beyond 1.96 × worst-case SE (Cauchy–Schwarz bound) · grey = n < 25, shown only (R05) · "
                   "dotted lines = all 319 · counts are shares of each group · groups, not people (R07) · lens EC02 search costs, interpretive only (R12)")
    lc.save(fig, f"{OID}_mirror.svg")
    print(R[R.cut == "topbox"][["group", "dimension", "n", "subordinate_Q4_3", "superior_Q4_4", "robust_1_96"]].to_string())


if __name__ == "__main__":
    main()
