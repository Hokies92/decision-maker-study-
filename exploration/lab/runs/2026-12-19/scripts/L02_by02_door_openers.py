#!/usr/bin/env python3
"""L20261219-02 — BY02 probability that one group's share exceeds another's: the two door-openers a vendor can produce — a referral from a
trusted colleague (Q7_4) and a compelling conversation with the salesperson who set the meeting (Q7_7) — as reasons decision-makers give
for taking an appointment, inside every segment key (rotation of PT64 from Q4 to Q7, Access).

Question (lead of 2026-12-18, PT64). On Q4 the referral from outside the company is the one that least often makes a decision-maker
initiate a meeting. Rotated to the reasons for taking an appointment (Q7): the vendor can arrange a referral or train a compelling caller.
For which kinds of decision-maker is either one a reason more often than for their peers — is there a segment where the vendor's own
door-openers work?

Method: BY02 (Gelman et al. 2013, ch. 2–3): independent Beta(1 + k, 1 + n − k) posteriors for each group's share (uniform prior; k
reconstructed as round(share × n)); for every pair of usable groups inside one non-overlapping dimension, P(share_i > share_j) by numerical
integration (lc.beta_gt); for every dimension, the posterior probability that each group's share is the highest (20,000 seeded Monte Carlo
draws). Thresholds fixed before results: a pair is 'clear' when P > 0.975 or < 0.025; a group 'leads' its dimension when P(highest) > 0.9.
Engine combinations (valid.csv, checked): BY02:Q7_4; BY02:Q7_7 — valid with condition R06 (non-overlapping groups only: pairs only inside
one dimension) and R05 (n >= 25). Several answers (Q7): each reason is its own yes/no share; the two reasons are never added or set against
each other here (R03). Q7_2 'The vendor addressed a business problem that I currently have.' is shown for all 319 as the reference reason.
No respondent is given a role level or stakeholder type. Groups of different dimensions share respondents (R07).
Writes outputs/L20261219-02_groups.csv, _pairs.csv, _forest.svg, _summary.csv.
"""
import itertools
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261219-02"
ITEMS = {"Q7_4": "referral from a trusted colleague", "Q7_7": "compelling conversation with the salesperson"}
DRAWS = 20000
SEED = 20261219


def main():
    valid = set(lc.rd("06_visualization/inventory/valid.csv").combo_id)
    for i in ITEMS:
        assert f"BY02:{i}" in valid, i
    gp, coh, qm = lc.gate_profile(), lc.cohorts(), lc.question_map()
    sh = gp[gp["item"].isin(list(ITEMS) + ["Q7_2"])].groupby(["item", "cohort"]).share_f.max()
    groups = lc.groups39(coh)
    dims = list(dict.fromkeys(coh.loc[g, "dimension_id"] for g in groups))
    rng = np.random.default_rng(SEED)
    grows, prows = [], []
    for it in ITEMS:
        for d in dims:
            gs = [g for g in groups if coh.loc[g, "dimension_id"] == d]
            ks = {g: int(round(float(sh.loc[(it, g)]) * int(coh.loc[g, "n_i"]))) for g in gs}
            ns = {g: int(coh.loc[g, "n_i"]) for g in gs}
            draws = np.column_stack([rng.beta(1 + ks[g], 1 + ns[g] - ks[g], DRAWS) for g in gs])
            ph = np.bincount(draws.argmax(1), minlength=len(gs)) / DRAWS
            for j, g in enumerate(gs):
                bp = lc.beta_post(ks[g], ns[g])
                grows.append({"item": it, "item_text_VERBATIM": lc.item_text(it, qm), "dimension": d, "cohort": g, "group": coh.loc[g, "label"], "n": ns[g], "k": ks[g],
                              "share": round(float(sh.loc[(it, g)]), 4), "post_mean": round(bp["mean"], 4), "post_lo": round(bp["lo"], 4), "post_hi": round(bp["hi"], 4),
                              "p_highest_in_dimension": round(float(ph[j]), 4), "combo_id": f"BY02:{it}"})
            for g1, g2 in itertools.combinations(gs, 2):
                p = lc.beta_gt(ks[g1], ns[g1], ks[g2], ns[g2])
                prows.append({"item": it, "dimension": d, "group_1": coh.loc[g1, "label"], "group_2": coh.loc[g2, "label"], "share_1": round(ks[g1] / ns[g1], 4),
                              "share_2": round(ks[g2] / ns[g2], 4), "p_1_gt_2": round(p, 4), "clear": p > 0.975 or p < 0.025, "cohort_1": g1, "cohort_2": g2})
    G = pd.DataFrame(grows)
    P = pd.DataFrame(prows)
    lc.write_csv(G, f"{OID}_groups.csv")
    lc.write_csv(P, f"{OID}_pairs.csv")
    a = {i: float(sh.loc[(i, lc.ALL)]) for i in list(ITEMS) + ["Q7_2"]}
    out = [["all_319", f"Q7_4 referral {a['Q7_4']:.3f}; Q7_7 compelling conversation {a['Q7_7']:.3f}; reference Q7_2 business problem {a['Q7_2']:.3f}", "share giving each reason (several answers)"],
           ["groups", len(groups), f"usable groups in {len(dims)} non-overlapping dimensions; pairs only inside a dimension (R06)"]]
    for it in ITEMS:
        p = P[P.item == it]
        g = G[G.item == it]
        lead = g[g.p_highest_in_dimension > 0.9]
        cl = p[p.clear]
        lev = g[g.dimension == "D-LEVEL"]
        out += [[f"{it}_range", f"{g.share.min():.3f}–{g.share.max():.3f}", f"lowest {lc.tagged(g.loc[g.share.idxmin(), 'cohort'], coh)}; highest {lc.tagged(g.loc[g.share.idxmax(), 'cohort'], coh)}"],
                [f"{it}_clear_pairs", int(cl.shape[0]), f"of {len(p)} within-dimension pairs with P > 0.975 or < 0.025 (about {0.05 * len(p):.1f} expected if no group differed): " + ("; ".join(
                    f"{(r.group_1 if r.p_1_gt_2 > 0.5 else r.group_2)} > {(r.group_2 if r.p_1_gt_2 > 0.5 else r.group_1)} ({lc.DIM_TAG.get(r.dimension, r.dimension)}; P {max(r.p_1_gt_2, 1 - r.p_1_gt_2):.3f})" for r in cl.itertuples()) or "none")],
                [f"{it}_leaders", int(len(lead)), "; ".join(f"{lc.tagged(r.cohort, coh)} {r.share:.2f} (P highest {r.p_highest_in_dimension:.2f})" for r in lead.itertuples()) or "no group leads its dimension with P(highest) > 0.9"],
                [f"{it}_level", "; ".join(f"{r.group} {r.share:.2f} [{r.post_lo:.2f}–{r.post_hi:.2f}]" for r in lev.itertuples()), "level: share and 95% posterior interval"]]
    lc.write_summary(OID, out)

    # ---- visual: two forest panels; groups by dimension; posterior interval, observed share; P(highest) printed
    lc.setup_plot()
    fig, axes = plt.subplots(1, 2, figsize=(15.5, 12.5), sharey=True)
    order = groups
    for ax, (it, lab) in zip(axes, ITEMS.items()):
        g = G[G.item == it].set_index("cohort").loc[order]
        for i, (c, r) in enumerate(g.iterrows()):
            strong = r.p_highest_in_dimension > 0.9
            ax.plot([r.post_lo, r.post_hi], [i, i], color=lc.C1 if it == "Q7_4" else lc.C2, lw=2.2 if strong else 1.2)
            ax.plot(r.share, i, marker="D" if strong else "o", ms=5.5, mfc="white" if not strong else lc.INK, mec=lc.INK, ls="none")
            ax.text(0.71, i, f"{r.share:.2f} · P(top) {r.p_highest_in_dimension:.2f}", va="center", fontsize=6.8, color=lc.INK if strong else lc.MUTED)
        ax.axvline(a[it], color=lc.INK, ls="--", lw=0.8)
        ax.text(a[it], -1.2, f"all 319 {a[it]:.2f}", ha="center", fontsize=7.5)
        prev = None
        for i, c in enumerate(order):
            d = coh.loc[c, "dimension_id"]
            if prev is not None and d != prev:
                ax.axhline(i - 0.5, color=lc.GRID, lw=0.7)
            prev = d
        ax.set_xlim(0, 0.9)
        ax.set_xlabel("Share giving the reason (95% posterior interval, uniform prior)")
        ax.set_title(f"{it} · {lab}\n'{lc.short(lc.item_text(it, qm), 70)}'", loc="left", fontsize=9.6)
        ax.grid(axis="x", color=lc.GRID, lw=0.5)
    axes[0].set_yticks(range(len(order)))
    axes[0].set_yticklabels([lc.tagged(c, coh, 30) for c in order], fontsize=7.4)
    axes[0].set_ylim(len(order) - 0.5, -2)
    fig.suptitle("The vendor's own door-openers (Q7, Access): who takes an appointment for a colleague's referral, or for a compelling caller?", x=0.01, ha="left", fontsize=11)
    lc.footer(fig, f"{OID} · BY02 beta-binomial posteriors (Gelman et al. 2013) · P(top) = posterior probability the group's share is the highest in its dimension "
                   f"({DRAWS:,} seeded draws); diamond and bold line = P(top) > 0.9 (fixed before results) · pairs only inside a dimension (R06) · several answers, never added (R03) · "
                   "groups, not people (R07)", y=0.0)
    fig.tight_layout(rect=(0, 0.02, 1, 0.95))
    lc.save(fig, f"{OID}_forest.svg")
    print(G.sort_values(["item", "share"]).to_string())


if __name__ == "__main__":
    main()
