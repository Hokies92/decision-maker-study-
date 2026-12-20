#!/usr/bin/env python3
"""L20261219-01 — Fréchet bounds (new method candidate LM24): the smallest share of decision-makers who must hold two opposite views of
vendor material at once (Q12, Vision), in every group — a mirror of one item across its opposite.

Question. The vendor reads 'relevant and useful' as the verdict on its content and 'much is useless' as someone else's problem. The same
people answered both. Without knowing any one person's pair of answers, how many decision-makers must — from the margins alone — agree
that the material is useless AND that it is relevant and useful; that they scan it and throw it away AND that it is what they were
looking for; that it is style over substance AND written for people like them?

Method (new candidate LM24, exploration/lab/method_candidates.csv): Fréchet–Hoeffding bounds on the joint share of two yes/no answers of
the same people (Fréchet 1951; Hoeffding 1940), read as partial identification (Manski 2003): max(0, a + b − 1) <= P(both) <= min(a, b).
The lower bound is what the margins force; nothing is assumed about how answers go together within a person (R04: respondent-level
answers do not exist). Sampling: a conservative lower bound uses each margin's one-sided 97.5% Wilson lower limit (Bonferroni: joint
coverage at least 95%). The product a × b (what independence would give) is shown as a reference only, never as an estimate.
Pairs and agreement (fixed before results): agreement = 'Agree' or 'Strongly agree' (options 3–4, the engine's __top2 for Q12).
    P1  Q12_1 'Much of the material is useless.'                         × Q12_5 'The materials provided are relevant and useful to me.'
    P2  Q12_8 'I usually scan the information then throw it in the trash.' × Q12_7 'The information is what I was looking for at that point in time.'
    P3  Q12_4 'The material is more focused on style than substance.'     × Q12_6 'The content feels like it's written for people like me.'
Engine combinations (valid.csv, checked): DS07:Q12_1__top2+Q12_5__top2; DS07:Q12_7__top2+Q12_8__top2; DS07:Q12_4__top2+Q12_6__top2 — two
items of one question, same scale, same base, same people (R01, R11 not engaged). Groups: all 319, the 39 usable groups (n >= 25) of the
11 non-overlapping dimensions, and the published function × level cross shown only (n < 25, R05). Each group is read against itself;
no group is compared with another (R06 not engaged). No respondent is given a role level or stakeholder type.
Writes outputs/L20261219-01_bounds.csv, _bounds.svg, _summary.csv.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261219-01"
AGREE = [3, 4]
PAIRS = [("P1", "Q12_1", "Q12_5", "useless", "relevant and useful"),
         ("P2", "Q12_8", "Q12_7", "scan, then trash", "what I was looking for"),
         ("P3", "Q12_4", "Q12_6", "style over substance", "written for people like me")]
CROSS = ["C-LEVEL-IT-VICE-PRESIDENT", "C-LEVEL-BUS-C-LEVEL"]


def main():
    valid = set(lc.rd("06_visualization/inventory/valid.csv").combo_id)
    combos = []
    for _, a, b, _, _ in PAIRS:
        c1, c2 = f"DS07:{a}__top2+{b}__top2", f"DS07:{b}__top2+{a}__top2"
        c = c1 if c1 in valid else c2
        assert c in valid, (a, b)
        combos.append(c)
    gp, coh, qm = lc.gate_profile(), lc.cohorts(), lc.question_map()
    groups = [lc.ALL] + lc.groups39(coh) + CROSS
    rows = []
    for (pid, a, b, la, lb), combo in zip(PAIRS, combos):
        for g in groups:
            n = int(coh.loc[g, "n_i"])
            pa, pb = lc.top_share(gp, a, g, AGREE), lc.top_share(gp, b, g, AGREE)
            lo, hi = lc.frechet(pa, pb)
            wa, wb = lc.wilson(pa, n)[0], lc.wilson(pb, n)[0]
            rows.append({"pair": pid, "negative_item": a, "negative_text_VERBATIM": lc.item_text(a, qm), "positive_item": b, "positive_text_VERBATIM": lc.item_text(b, qm),
                         "cohort": g, "group": lc.label(g, coh), "dimension": coh.loc[g, "dimension_id"], "n": n, "usable": n >= lc.MIN_N,
                         "agree_negative": round(pa, 4), "agree_positive": round(pb, 4), "both_lower_bound": round(lo, 4), "both_upper_bound": round(hi, 4),
                         "both_lower_conservative": round(max(0.0, wa + wb - 1.0), 4), "independence_reference": round(pa * pb, 4), "combo_id": combo})
    B = pd.DataFrame(rows)
    lc.write_csv(B, f"{OID}_bounds.csv")
    U = B[B.usable & (B.cohort != lc.ALL)]
    out = [["groups", U.cohort.nunique(), "usable groups (n >= 25) of 11 non-overlapping dimensions; IT vice president (12) and business C-level (18) shown only"]]
    for pid, a, b, la, lb in PAIRS:
        a3 = B[(B.pair == pid) & (B.cohort == lc.ALL)].iloc[0]
        u = U[U.pair == pid]
        top = u.sort_values("both_lower_bound", ascending=False).head(3)
        lev = B[(B.pair == pid) & (B.dimension == "D-LEVEL")]
        out += [[f"{pid}_all_319", f"{la} {a3.agree_negative:.3f}; {lb} {a3.agree_positive:.3f}; both at least {a3.both_lower_bound:.3f} (conservative {a3.both_lower_conservative:.3f}); at most {a3.both_upper_bound:.3f}",
                 f"{a} × {b}; independence reference {a3.independence_reference:.3f}"],
                [f"{pid}_groups_forced", int((u.both_lower_bound > 0).sum()), f"of {len(u)} groups where the margins force some decision-makers to hold both views; conservative bound above 0 in {int((u.both_lower_conservative > 0).sum())}"],
                [f"{pid}_lower_range", f"{u.both_lower_bound.min():.3f}–{u.both_lower_bound.max():.3f}", "lower bound across the usable groups"],
                [f"{pid}_highest", "; ".join(f"{lc.tagged(r.cohort, coh)} {r.both_lower_bound:.2f}" for r in top.itertuples()), "three groups with the highest forced share"],
                [f"{pid}_level", "; ".join(f"{coh.loc[r.cohort, 'label']} {r.both_lower_bound:.2f} ({r.agree_negative:.2f}/{r.agree_positive:.2f})" for r in lev.itertuples()), "level: forced share (negative / positive agreement)"]]
    lc.write_summary(OID, out)

    # ---- visual: one panel per pair; each group a bar from the forced (lower) to the largest possible (upper) share holding both views
    lc.setup_plot()
    order = [lc.ALL] + lc.groups39(coh) + CROSS
    fig, axes = plt.subplots(1, 3, figsize=(17, 12.5), sharey=True)
    for ax, (pid, a, b, la, lb) in zip(axes, PAIRS):
        d = B[B.pair == pid].set_index("cohort").loc[order]
        for i, (g, r) in enumerate(d.iterrows()):
            col = lc.INK if g == lc.ALL else (lc.MUTED if not r.usable else lc.C1)
            ax.plot([r.both_lower_bound, r.both_upper_bound], [i, i], color=col, lw=1.4, alpha=0.55)
            ax.plot(r.both_lower_bound, i, "|", color=col, ms=11, mew=2.4)
            ax.plot(r.both_lower_conservative, i, marker=">", color=lc.C2, ms=4.5, ls="none")
            ax.plot(r.independence_reference, i, marker="o", mfc="white", mec=lc.MUTED, ms=4, ls="none")
            ax.text(r.both_upper_bound + 0.01, i, f"{r.both_lower_bound:.2f}", va="center", fontsize=6.6, color=col)
        ax.set_xlim(0, 1.0)
        ax.axvline(0, color=lc.INK, lw=0.6)
        ax.set_title(f"{pid} · agree '{la}' ({a})\n  and '{lb}' ({b})", loc="left", fontsize=9.6)
        ax.set_xlabel("Share of the group holding both views\n(| forced by the margins … largest possible)")
        ax.grid(axis="x", color=lc.GRID, lw=0.5)
    axes[0].set_yticks(range(len(order)))
    axes[0].set_yticklabels([lc.tagged(g, coh, 30) + ("" if coh.loc[g, "n_i"] >= lc.MIN_N else " (shown only)") for g in order], fontsize=7.4)
    axes[0].set_ylim(len(order) - 0.5, -0.5)
    axes[2].plot([], [], "|", color=lc.C1, ms=10, mew=2.4, label="forced share (Fréchet lower bound)")
    axes[2].plot([], [], ">", color=lc.C2, ms=5, label="conservative forced share (Wilson 97.5% margins)")
    axes[2].plot([], [], "o", mfc="white", mec=lc.MUTED, ms=4, label="if the two answers were independent (reference only)")
    h, l = axes[2].get_legend_handles_labels()
    fig.legend(h, l, fontsize=8, frameon=False, loc="lower center", ncol=3, bbox_to_anchor=(0.5, 0.025))
    fig.suptitle("Vendor material (Q12, Vision): how many decision-makers must hold two opposite views at once — from the margins alone", x=0.01, ha="left", fontsize=11)
    lc.footer(fig, f"{OID} · Fréchet–Hoeffding bounds (Fréchet 1951; Hoeffding 1940; Manski 2003) — method candidate LM24 · agreement = agree or strongly agree · "
                   "nothing assumed about how answers go together within a person (R04) · each group read against itself, never compared (R06 not engaged) · "
                   "n < 25 shown only (R05) · numbers printed beside every bar", y=0.0)
    fig.tight_layout(rect=(0, 0.05, 1, 0.95))
    lc.save(fig, f"{OID}_bounds.svg")
    print(B[B.cohort == lc.ALL].to_string())
    print(U.groupby("pair").both_lower_bound.describe())


if __name__ == "__main__":
    main()
