#!/usr/bin/env python3
"""L20261218-01 — DS07 mirror across the company boundary: a referral from a colleague in the company (Q4_1) beside a referral from a
colleague outside the company (Q4_2), inside every group of decision-makers (Access); with the order of all four referral sources.

Question. The vendor's door-opening playbook trades on outside proof: the reference customer, the peer at another firm, the network
(lexicon L07 'warm intro; referral'). Reflected across the company boundary: how often does a decision-maker initiate a meeting after
a colleague inside their own company refers the vendor, against a colleague outside it — in every kind of decision-maker? And which of
the four referral sources leads in each group?

Lead named on 2026-12-17 (report, 'Where to look next'): PT24 beside Q4_1 / Q4_2, reflected the same way in every group as L20261217-01
did for Q4_3 / Q4_4. L20261209-02 read Q4_1 / Q4_2 for all 319 and the levels only.

Method: DS07 difference between two items of the same question (engine combinations DS07:Q4_1__topbox+Q4_2__topbox,
DS07:Q4_1__top2+Q4_2__top2 and, for the order of the four sources, every DS07 topbox pair of Q4_1–Q4_4 — all checked in valid.csv):
same stem, same scale, same base, same people (R01 and R11 not engaged). A difference is called robust only when it exceeds 1.96 × the
worst-case standard error for two shares answered by the same people (Cauchy–Schwarz bound; standard of Scott's review of 2026-12-03;
lc.bound_check). Each group is read against itself, never against another group (R06 not engaged); groups below n = 25 are shown,
never read (R05). Groups: All 319, the 39 usable groups of the 11 non-overlapping dimensions, and the published function × level cross.
Interpretive lens (stated, no quantity of its own — R12): EC02 search costs at Access (Stigler 1961) — a referral is search the
decision-maker lets someone else do; whose search they trust is the reading.
Fixed before results: cut 'Frequently' (top box) as the headline, top two as the second cut; the four-source order on top box.
Writes outputs/L20261218-01_pairs.csv, _order.csv, _mirror.svg, _summary.csv. Groups, not people (R07). No respondent is given a role
level or stakeholder type.
"""
import itertools
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261218-01"
CUTS = {"topbox": ([4], "Frequently"), "top2": ([3, 4], "Occasionally or frequently")}
SRC = {"Q4_1": "colleague in the company", "Q4_2": "colleague outside the company", "Q4_3": "subordinate", "Q4_4": "superior"}
LEVEL_ORDER = ["C-level", "Vice president", "Director", "Manager"]


def main():
    valid = set(lc.rd("06_visualization/inventory/valid.csv").combo_id)
    for c in CUTS:
        assert f"DS07:Q4_1__{c}+Q4_2__{c}" in valid, c
    for a, b in itertools.combinations(SRC, 2):
        assert f"DS07:{a}__topbox+{b}__topbox" in valid, (a, b)
    gp, coh = lc.gate_profile(), lc.cohorts()
    groups = [lc.ALL] + lc.groups39(coh)
    for d in ("D-LEVEL-IT", "D-LEVEL-BUS"):
        groups += [c for c in coh.index if coh.loc[c, "dimension_id"] == d and c not in groups]
    gpi = gp.dropna(subset=["o"]).set_index(["item", "cohort", "o"]).share_f

    def share(item, g, opts):
        return sum(float(gpi.get((item, g, float(o)), 0.0)) for o in opts)

    rows, orows = [], []
    for g in groups:
        n = 319 if g == lc.ALL else int(coh.loc[g, "n_i"])
        dim = "All" if g == lc.ALL else coh.loc[g, "dimension_id"]
        lab = "All 319" if g == lc.ALL else coh.loc[g, "label"]
        for cut, (opts, cname) in CUTS.items():
            a, b = share("Q4_1", g, opts), share("Q4_2", g, opts)
            diff, se, robust = lc.bound_check(a, b, n)
            rows.append({"cohort": g, "group": lab, "dimension": dim, "n": n, "usable": n >= lc.MIN_N, "cut": cut, "cut_label": cname,
                         "inside_Q4_1": round(a, 4), "outside_Q4_2": round(b, 4), "inside_minus_outside": round(a - b, 4), "worst_case_se": round(se, 4),
                         "robust_1_96": bool(robust and n >= lc.MIN_N), "direction": "inside" if a > b else ("outside" if b > a else "equal"),
                         "combo_id": f"DS07:Q4_1__{cut}+Q4_2__{cut}"})
        sh = {k: share(k, g, [4]) for k in SRC}
        rank = sorted(SRC, key=lambda k: (-sh[k], k))
        lead, second = rank[0], rank[1]
        _, se_l, rob_l = lc.bound_check(sh[lead], sh[second], n)
        orows.append({"cohort": g, "group": lab, "dimension": dim, "n": n, "usable": n >= lc.MIN_N,
                      **{f"{k}_{SRC[k].split()[-1] if k != 'Q4_2' else 'outside'}": round(sh[k], 4) for k in SRC},
                      "order_topbox": " > ".join(SRC[k] for k in rank), "leader": SRC[lead], "lead_over_second": round(sh[lead] - sh[second], 4),
                      "lead_robust_1_96": bool(rob_l and n >= lc.MIN_N), "combo_id": f"DS07:{min(lead, second)}__topbox+{max(lead, second)}__topbox"})
    R = pd.DataFrame(rows)
    O = pd.DataFrame(orows)
    lc.write_csv(R, f"{OID}_pairs.csv")
    lc.write_csv(O, f"{OID}_order.csv")

    tb = R[(R.cut == "topbox") & R.usable]
    t2 = R[(R.cut == "top2") & R.usable]
    allr = R[(R.cohort == lc.ALL)].set_index("cut")
    lev = tb[tb.dimension == "D-LEVEL"].set_index("group")
    rob_tb, rob_t2 = tb[tb.robust_1_96], t2[t2.robust_1_96]
    Ou = O[O.usable]
    leaders = Ou.leader.value_counts()
    lev_o = Ou[Ou.dimension == "D-LEVEL"].set_index("group")

    def tg(c):
        return "All 319" if c == lc.ALL else lc.tagged(c, coh)

    lc.write_summary(OID, [
        ["all_319", f"inside {allr.loc['topbox', 'inside_Q4_1']:.3f} vs outside {allr.loc['topbox', 'outside_Q4_2']:.3f}",
         f"'Frequently'; worst-case SE {allr.loc['topbox', 'worst_case_se']:.3f}; robust {bool(allr.loc['topbox', 'robust_1_96'])}; occasionally or frequently: "
         f"{allr.loc['top2', 'inside_Q4_1']:.3f} vs {allr.loc['top2', 'outside_Q4_2']:.3f} (robust {bool(allr.loc['top2', 'robust_1_96'])})"],
        ["groups_read", len(tb), "usable groups (n >= 25) incl. the function × level cross; All 319 included"],
        ["inside_higher_topbox", int((tb.direction == "inside").sum()), f"of {len(tb)}; outside higher {int((tb.direction == 'outside').sum())}; equal {int((tb.direction == 'equal').sum())}"],
        ["inside_higher_top2", int((t2.direction == "inside").sum()), f"of {len(t2)}; outside higher {int((t2.direction == 'outside').sum())}"],
        ["robust_topbox", len(rob_tb), "; ".join(f"{tg(r.cohort)} {r.inside_Q4_1:.2f}/{r.outside_Q4_2:.2f}" for r in rob_tb.itertuples()) or "none"],
        ["robust_top2", len(rob_t2), "; ".join(f"{tg(r.cohort)} {r.inside_Q4_1:.2f}/{r.outside_Q4_2:.2f}" for r in rob_t2.itertuples()) or "none"],
        ["robust_outside_higher", int((rob_tb.direction == "outside").sum() + (rob_t2.direction == "outside").sum()), "robust cells (either cut) where the outside colleague's referral leads"],
        ["level_topbox", "; ".join(f"{g} {lev.loc[g, 'inside_Q4_1']:.2f}/{lev.loc[g, 'outside_Q4_2']:.2f}" for g in LEVEL_ORDER), "inside / outside, 'Frequently', combined level"],
        ["largest_gap_topbox", "; ".join(f"{tg(r.cohort)} {r.inside_minus_outside:+.2f}" for r in tb.reindex(tb.inside_minus_outside.abs().sort_values(ascending=False).index).head(5).itertuples()),
         "largest |inside − outside|"],
        ["leader_counts", "; ".join(f"{k} {v}" for k, v in leaders.items()), f"which of the four sources is most often 'Frequently' in each of {len(Ou)} usable groups (incl. All 319)"],
        ["leader_robust", int(Ou.lead_robust_1_96.sum()), "groups where the leading source is ahead of the second beyond the worst-case bound: "
         + ("; ".join(f"{tg(r.cohort)} ({r.leader})" for r in Ou[Ou.lead_robust_1_96].itertuples()) or "none")],
        ["order_all_319", O.set_index("cohort").loc[lc.ALL, "order_topbox"], "top box, all 319"],
        ["order_by_level", "; ".join(f"{g}: {lev_o.loc[g, 'order_topbox']}" for g in LEVEL_ORDER), "combined level"],
        ["outside_last", int(Ou.order_topbox.str.endswith("colleague outside the company").sum()),
         f"of {len(Ou)} usable groups where the colleague outside the company ranks last of four; second-last in "
         f"{int(Ou.order_topbox.str.split(' > ').str[2].eq('colleague outside the company').sum())}"],
        ["not_superior_led","; ".join(f"{tg(r.cohort)} ({r.leader})" for r in Ou[Ou.leader != "superior"].itertuples()) or "none", "usable groups whose leading source is not the superior"],
    ])

    # ---- visual: one row per group, four markers (inside ●, outside ○, subordinate ◇, superior ▲) on 'Frequently'; inside/outside robust '*'
    lc.setup_plot()
    show = O.merge(R[R.cut == "topbox"][["cohort", "robust_1_96"]], on="cohort")
    order = ["All"] + list(lc.exclusive_dims()) + ["D-LEVEL-IT", "D-LEVEL-BUS"]
    show["k"] = show.dimension.map({d: i for i, d in enumerate(order)})
    show = show.sort_values(["k"], kind="stable").reset_index(drop=True)
    cols = [c for c in show.columns if c.startswith("Q4_")]
    sty = {"Q4_1": ("o", lc.C1, lc.C1, "colleague in the company (Q4_1)"), "Q4_2": ("o", "white", lc.C1, "colleague outside the company (Q4_2)"),
           "Q4_3": ("D", "white", lc.MUTED, "subordinate (Q4_3)"), "Q4_4": ("^", lc.C2, lc.INK, "superior (Q4_4)")}
    fig, ax = plt.subplots(figsize=(10.5, 0.27 * len(show) + 1.9))
    for i, r in show.iterrows():
        a, b = r[cols[0]], r[cols[1]]
        ax.plot([a, b], [i, i], color=lc.MUTED if r.usable else lc.GRID, lw=1.4, zorder=1)
        for c in cols:
            k = c[:4]
            m, fc, ec, lab = sty[k]
            ax.plot(r[c], i, m, mfc=fc if r.usable else "white", mec=ec if r.usable else lc.GRID, mew=1.2, ms=6.2 if m != "D" else 5, zorder=3,
                    label=lab if i == 0 else None)
        if r.robust_1_96:
            ax.text(max(a, b) + 0.015, i, "*", va="center", fontsize=11, fontweight="bold")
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
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.9 / len(show) - 0.02), ncol=4, fontsize=8, frameon=False)
    ax.set_title("Inside or outside the company: whose referral makes a decision-maker initiate a meeting (Access)", loc="left", fontsize=10.5)
    lc.footer(fig, f"{OID} · DS07 within each group (same people): line joins inside ● and outside ○; * = inside vs outside beyond 1.96 × worst-case SE · "
                   "grey = n < 25, shown only (R05) · groups, not people (R07) · lens EC02 search costs, interpretive only (R12)", y=-0.035)
    lc.save(fig, f"{OID}_mirror.svg")
    print(O[["group", "n", "order_topbox", "lead_robust_1_96"]].to_string())
    print(R[R.cut == "topbox"][["group", "inside_Q4_1", "outside_Q4_2", "robust_1_96"]].to_string())


if __name__ == "__main__":
    main()
