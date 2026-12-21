#!/usr/bin/env python3
"""L20261220-01 — Fréchet bounds (method candidate LM24, unchanged from L20261219-01) on Q8 (Agree): the smallest share of decision-makers
whose salespeople frequently arrive knowing the vendor's side — its company and products, its case studies — but NOT frequently knowing the
decision-maker's side — their specific business, their issues, their role. An inversion of one question across the table.

Question (lead of 2026-12-19, PT68 rotated to Agree). Yesterday the margins forced one decision-maker in six to hold two opposite verdicts on
vendor material. Rotated to what salespeople arrive with: the vendor counts 'knows our products' and 'knows the customer' as one skill
('prepared'). From the margins alone, how many decision-makers must meet salespeople who frequently know their own side and not frequently
the decision-maker's — in every kind of decision-maker?

Method (LM24; Fréchet 1951; Hoeffding 1940; Manski 2003). For a vendor-side item A and a customer-side item B of the same question, same
people, cut at 'Frequently' (option 4, the engine's __topbox headline for Q8): P(A and not B) lies between max(0, a − b) and
min(a, 1 − b). The lower bound is what the margins force; nothing is assumed about how answers go together within a person (R04). Sampling:
a conservative lower bound uses the one-sided 97.5% Wilson lower limit of a and upper limit of b (Bonferroni: joint coverage at least 95%).
The independence product a × (1 − b) is a reference only. Pairs (fixed before results):
    P1  Q8_1 'Knowledgeable about their company and products'        × not Q8_3 'Knowledgeable about my specific business'
    P2  Q8_1 'Knowledgeable about their company and products'        × not Q8_5 'Understands my issues and where they can help'
    P3  Q8_7 'Has relevant examples or case studies to share with me' × not Q8_4 'Can relate to my role and responsibilities in the organization'
Engine combinations (valid.csv, checked): DS07:Q8_1__topbox+Q8_3__topbox; DS07:Q8_1__topbox+Q8_5__topbox; DS07:Q8_4__topbox+Q8_7__topbox —
two items of one question, same scale, same base (R01, R11 not engaged). Groups: all 319, the 39 usable groups (n >= 25) of the 11
non-overlapping dimensions, and the published function × level cross shown only (n < 25, R05). Each group is read against itself (R06 not
engaged). No respondent is given a role level or stakeholder type.
Writes outputs/L20261220-01_bounds.csv, _bounds.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-20/scripts/L01_lm24_knows_their_side.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261220-01"
FREQ = [4]
PAIRS = [("P1", "Q8_1", "Q8_3", "their company and products", "my specific business"),
         ("P2", "Q8_1", "Q8_5", "their company and products", "my issues and where they can help"),
         ("P3", "Q8_7", "Q8_4", "case studies to share", "my role and responsibilities")]
CROSS = ["C-LEVEL-IT-VICE-PRESIDENT", "C-LEVEL-BUS-C-LEVEL"]


def main():
    valid = set(lc.rd("06_visualization/inventory/valid.csv").combo_id)
    combos = []
    for _, a, b, _, _ in PAIRS:
        c1, c2 = f"DS07:{a}__topbox+{b}__topbox", f"DS07:{b}__topbox+{a}__topbox"
        c = c1 if c1 in valid else c2
        assert c in valid, (a, b)
        combos.append(c)
    gp, coh, qm = lc.gate_profile(), lc.cohorts(), lc.question_map()
    groups = [lc.ALL] + lc.groups39(coh) + CROSS
    rows = []
    for (pid, a, b, la, lb), combo in zip(PAIRS, combos):
        for g in groups:
            n = int(coh.loc[g, "n_i"])
            pa, pb = lc.top_share(gp, a, g, FREQ), lc.top_share(gp, b, g, FREQ)
            lo, hi = lc.frechet(pa, 1.0 - pb)
            wa_lo, wb_hi = lc.wilson(pa, n, z=1.96)[0], lc.wilson(pb, n, z=1.96)[1]
            rows.append({"pair": pid, "vendor_side_item": a, "vendor_side_text_VERBATIM": lc.item_text(a, qm), "customer_side_item": b,
                         "customer_side_text_VERBATIM": lc.item_text(b, qm), "cohort": g, "group": lc.label(g, coh), "dimension": coh.loc[g, "dimension_id"],
                         "n": n, "usable": n >= lc.MIN_N, "frequently_vendor_side": round(pa, 4), "frequently_customer_side": round(pb, 4),
                         "gap_vendor_minus_customer": round(pa - pb, 4), "forced_lower_bound": round(lo, 4), "largest_possible": round(hi, 4),
                         "forced_lower_conservative": round(max(0.0, wa_lo - wb_hi), 4), "independence_reference": round(pa * (1 - pb), 4),
                         "both_frequently_lower_bound": round(lc.frechet(pa, pb)[0], 4), "combo_id": combo})
    B = pd.DataFrame(rows)
    lc.write_csv(B, f"{OID}_bounds.csv")
    U = B[B.usable & (B.cohort != lc.ALL)]
    out = [["groups", U.cohort.nunique(), "usable groups (n >= 25) of 11 non-overlapping dimensions; IT vice president (12) and business C-level (18) shown only"]]
    for pid, a, b, la, lb in PAIRS:
        a3 = B[(B.pair == pid) & (B.cohort == lc.ALL)].iloc[0]
        u = U[U.pair == pid]
        top = u.sort_values(["forced_lower_bound", "cohort"], ascending=[False, True]).head(3)
        rev = u[u.gap_vendor_minus_customer < 0]
        lev = B[(B.pair == pid) & (B.dimension == "D-LEVEL")]
        ctry = B[(B.pair == pid) & (B.dimension == "D-COUNTRY") & B.usable]
        out += [[f"{pid}_all_319", f"frequently {la} {a3.frequently_vendor_side:.3f}; frequently {lb} {a3.frequently_customer_side:.3f}; the first without the second at least "
                 f"{a3.forced_lower_bound:.3f} (conservative {a3.forced_lower_conservative:.3f}); at most {a3.largest_possible:.3f}",
                 f"{a} and not {b}; independence reference {a3.independence_reference:.3f}"],
                [f"{pid}_groups_forced", int((u.forced_lower_bound > 0).sum()), f"of {len(u)} groups where the margins force some decision-makers to meet the vendor's side without their own; "
                 f"conservative bound above 0 in {int((u.forced_lower_conservative > 0).sum())}"],
                [f"{pid}_lower_range", f"{u.forced_lower_bound.min():.3f}–{u.forced_lower_bound.max():.3f}", "forced share across the usable groups"],
                [f"{pid}_highest", "; ".join(f"{lc.tagged(r.cohort, coh)} {r.forced_lower_bound:.2f}" for r in top.itertuples()), "three groups with the highest forced share"],
                [f"{pid}_reversed", len(rev), "groups where the customer side is frequent more often than the vendor side: " + ("; ".join(f"{lc.tagged(r.cohort, coh)} {r.gap_vendor_minus_customer:+.2f}" for r in rev.itertuples()) or "none")],
                [f"{pid}_level", "; ".join(f"{coh.loc[r.cohort, 'label']} {r.forced_lower_bound:.2f} ({r.frequently_vendor_side:.2f}/{r.frequently_customer_side:.2f})" for r in lev.itertuples()),
                 "level: forced share (vendor side / customer side frequently)"],
                [f"{pid}_country", "; ".join(f"{coh.loc[r.cohort, 'label']} {r.forced_lower_bound:.2f} ({r.frequently_vendor_side:.2f}/{r.frequently_customer_side:.2f})" for r in ctry.itertuples()),
                 "country (n >= 25): forced share (vendor side / customer side frequently)"]]
    lc.write_summary(OID, out)

    # ---- visual: one panel per pair; each group a bar from the forced (lower) to the largest possible share; number printed on every bar
    lc.setup_plot()
    fig, axes = plt.subplots(1, 3, figsize=(17, 12.5), sharey=True)
    for ax, (pid, a, b, la, lb) in zip(axes, PAIRS):
        d = B[B.pair == pid].set_index("cohort").loc[groups]
        for i, (g, r) in enumerate(d.iterrows()):
            col = lc.INK if g == lc.ALL else (lc.MUTED if not r.usable else lc.C1)
            ax.plot([r.forced_lower_bound, r.largest_possible], [i, i], color=col, lw=1.4, alpha=0.55)
            ax.plot(r.forced_lower_bound, i, "|", color=col, ms=11, mew=2.4)
            ax.plot(r.forced_lower_conservative, i, marker=">", color=lc.C2, ms=4.5, ls="none")
            ax.plot(r.independence_reference, i, marker="o", mfc="white", mec=lc.MUTED, ms=4, ls="none")
            ax.text(r.largest_possible + 0.01, i, f"{r.forced_lower_bound:.2f}", va="center", fontsize=6.6, color=col)
        ax.set_xlim(0, 1.0)
        ax.axvline(0, color=lc.INK, lw=0.6)
        ax.set_title(f"{pid} · frequently '{la}' ({a})\n  but not frequently '{lb}' ({b})", loc="left", fontsize=9.6)
        ax.set_xlabel("Share of the group: vendor's side known, decision-maker's not\n(| forced by the margins … largest possible)")
        ax.grid(axis="x", color=lc.GRID, lw=0.5)
    axes[0].set_yticks(range(len(groups)))
    axes[0].set_yticklabels([lc.tagged(g, coh, 30) + ("" if coh.loc[g, "n_i"] >= lc.MIN_N else " (shown only)") for g in groups], fontsize=7.4)
    axes[0].set_ylim(len(groups) - 0.5, -0.5)
    axes[2].plot([], [], "|", color=lc.C1, ms=10, mew=2.4, label="forced share (Fréchet lower bound)")
    axes[2].plot([], [], ">", color=lc.C2, ms=5, label="conservative forced share (Wilson 97.5% margins)")
    axes[2].plot([], [], "o", mfc="white", mec=lc.MUTED, ms=4, label="if the two answers were independent (reference only)")
    h, l = axes[2].get_legend_handles_labels()
    fig.legend(h, l, fontsize=8, frameon=False, loc="lower center", ncol=3, bbox_to_anchor=(0.5, 0.025))
    fig.suptitle("What salespeople arrive with (Q8, Agree): how many decision-makers must meet salespeople who frequently know the vendor's side but not theirs — from the margins alone",
                 x=0.01, ha="left", fontsize=11)
    lc.footer(fig, f"{OID} · Fréchet–Hoeffding bounds (Fréchet 1951; Hoeffding 1940; Manski 2003) — method candidate LM24, unchanged · 'frequently' = option 4 (engine __topbox) · "
                   "nothing assumed about how answers go together within a person (R04) · each group read against itself, never compared (R06 not engaged) · "
                   "n < 25 shown only (R05) · numbers printed beside every bar", y=0.0)
    fig.tight_layout(rect=(0, 0.05, 1, 0.95))
    lc.save(fig, f"{OID}_bounds.svg")
    print(B[B.cohort == lc.ALL].to_string())
    print(U.groupby("pair").forced_lower_bound.describe())


if __name__ == "__main__":
    main()
