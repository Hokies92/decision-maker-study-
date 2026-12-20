#!/usr/bin/env python3
"""L20261219-05 — BY01 posterior for a share: does the vendor's material reach the decision-maker at all? Getting most information from
other sources (Q12_9) and scanning it, then throwing it away (Q12_8), in every group, with the posterior probability that it is a majority.

Question. The vendor's view (identity): our content informs the customer through a long and complex sales cycle (lexicon: collateral, case
studies, data sheets, ROI calculators — the words of the Q12 stem itself). From the decision-maker's side: in which kinds of decision-maker
does a majority get most of their information elsewhere — analysts, trade press — and in which does a majority scan the vendor's material
and throw it away?

Method: BY01 posterior for a share (beta-binomial; Gelman et al. 2013, ch. 2): Beta(1 + k, 1 + n − k), uniform prior, k reconstructed as
round(share × n); 95% equal-tailed interval and P(share > 0.5). Threshold fixed before results: a group is 'majority' when
P(share > 0.5) > 0.95 and 'minority' when < 0.05; otherwise 'open'. Agreement = 'Agree' or 'Strongly agree' (options 3–4, the engine's
__top2). Engine combinations (valid.csv, checked): BY01:Q12_9__top2; BY01:Q12_8__top2. Each group is read against the 0.5 line only; no
group is compared with another (R06 not engaged); n < 25 shown only (R05). The two items are read side by side, never added (R01 not
engaged: same question, but each a separate statement).
Writes outputs/L20261219-05_posteriors.csv, _forest.svg, _summary.csv. No respondent is given a role level or stakeholder type.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.stats import beta  # noqa: E402

OID = "L20261219-05"
ITEMS = {"Q12_9": "most information from other sources", "Q12_8": "scan, then throw it in the trash"}
AGREE = [3, 4]
CROSS = ["C-LEVEL-IT-VICE-PRESIDENT", "C-LEVEL-BUS-C-LEVEL"]


def main():
    valid = set(lc.rd("06_visualization/inventory/valid.csv").combo_id)
    for i in ITEMS:
        assert f"BY01:{i}__top2" in valid, i
    gp, coh, qm = lc.gate_profile(), lc.cohorts(), lc.question_map()
    groups = [lc.ALL] + lc.groups39(coh) + CROSS
    rows = []
    for it in ITEMS:
        for g in groups:
            n = int(coh.loc[g, "n_i"])
            s = lc.top_share(gp, it, g, AGREE)
            k = int(round(s * n))
            bp = lc.beta_post(k, n)
            pm = float(beta.sf(0.5, bp["A"], bp["B"]))
            cls = "majority" if pm > 0.95 else ("minority" if pm < 0.05 else "open")
            rows.append({"item": it, "item_text_VERBATIM": lc.item_text(it, qm), "cohort": g, "group": lc.label(g, coh), "dimension": coh.loc[g, "dimension_id"],
                         "n": n, "usable": n >= lc.MIN_N, "k": k, "agree_share": round(s, 4), "post_mean": round(bp["mean"], 4), "post_lo": round(bp["lo"], 4),
                         "post_hi": round(bp["hi"], 4), "p_majority": round(pm, 4), "reading": cls, "combo_id": f"BY01:{it}__top2"})
    B = pd.DataFrame(rows)
    lc.write_csv(B, f"{OID}_posteriors.csv")
    U = B[B.usable & (B.cohort != lc.ALL)]
    out = [["groups", U.cohort.nunique(), "usable groups (n >= 25) of 11 non-overlapping dimensions; IT vice president (12) and business C-level (18) shown only"]]
    for it, lab in ITEMS.items():
        a = B[(B.item == it) & (B.cohort == lc.ALL)].iloc[0]
        u = U[U.item == it]
        vc = u.reading.value_counts()
        lev = B[(B.item == it) & (B.dimension == "D-LEVEL")]
        out += [[f"{it}_all_319", round(a.agree_share, 4), f"{lab}: 95% posterior {a.post_lo:.3f}–{a.post_hi:.3f}; P(majority) {a.p_majority:.4f} ({a.reading})"],
                [f"{it}_readings", "; ".join(f"{k} {int(vc.get(k, 0))}" for k in ("majority", "open", "minority")), f"of {len(u)} usable groups (P(share > 0.5) > 0.95 / between / < 0.05)"],
                [f"{it}_range", f"{u.agree_share.min():.3f}–{u.agree_share.max():.3f}", f"lowest {lc.tagged(u.loc[u.agree_share.idxmin(), 'cohort'], coh)}; highest {lc.tagged(u.loc[u.agree_share.idxmax(), 'cohort'], coh)}"],
                [f"{it}_minority_groups", "; ".join(f"{lc.tagged(r.cohort, coh)} {r.agree_share:.2f}" for r in u[u.reading == "minority"].itertuples()) or "none", "groups where a majority is ruled out"],
                [f"{it}_level", "; ".join(f"{r.group.split(' (')[0]} {r.agree_share:.2f} (P maj {r.p_majority:.2f})" for r in lev.itertuples()), "level"]]
    lc.write_summary(OID, out)

    # ---- visual: two forest panels against the 0.5 line
    lc.setup_plot()
    fig, axes = plt.subplots(1, 2, figsize=(15, 12.5), sharey=True)
    mk = {"majority": ("D", lc.INK), "open": ("o", "white"), "minority": ("s", lc.MUTED)}
    for ax, (it, lab) in zip(axes, ITEMS.items()):
        d = B[B.item == it].set_index("cohort").loc[groups]
        for i, (g, r) in enumerate(d.iterrows()):
            col = lc.INK if g == lc.ALL else (lc.MUTED if not r.usable else lc.C1)
            ax.plot([r.post_lo, r.post_hi], [i, i], color=col, lw=1.6)
            m, fc = mk[r.reading]
            ax.plot(r.agree_share, i, marker=m, ms=5.5, mfc=fc, mec=lc.INK, ls="none")
            ax.text(0.96, i, f"{r.agree_share:.2f} · {r.reading}", va="center", fontsize=6.8, ha="right", color=col)
        ax.axvline(0.5, color=lc.C2, ls="--", lw=1)
        ax.set_xlim(0.1, 1.0)
        ax.set_xlabel("Share agreeing (95% posterior interval); dashed line = half")
        ax.set_title(f"{it} · {lab}\n'{lc.short(lc.item_text(it, qm), 78)}'", loc="left", fontsize=9.6)
        ax.grid(axis="x", color=lc.GRID, lw=0.5)
    axes[0].set_yticks(range(len(groups)))
    axes[0].set_yticklabels([lc.tagged(g, coh, 30) + ("" if coh.loc[g, "n_i"] >= lc.MIN_N else " (shown only)") for g in groups], fontsize=7.4)
    axes[0].set_ylim(len(groups) - 0.5, -0.5)
    for k, (m, fc) in mk.items():
        axes[1].plot([], [], marker=m, mfc=fc, mec=lc.INK, ls="none", label={"majority": "majority (P > 0.95)", "open": "open", "minority": "minority (P < 0.05)"}[k])
    axes[1].legend(fontsize=7.6, frameon=True, framealpha=0.95, loc="lower left")
    fig.suptitle("Does the vendor's material reach them? Most information from elsewhere, and scan-then-trash (Q12, Vision), in every group", x=0.01, ha="left", fontsize=11)
    lc.footer(fig, f"{OID} · BY01 beta-binomial posterior, uniform prior (Gelman et al. 2013) · agreement = agree or strongly agree · thresholds fixed before results · "
                   "each group read against the half line, never against another group (R06 not engaged) · n < 25 shown only (R05) · markers and labels, not colour alone", y=0.0)
    fig.tight_layout(rect=(0, 0.02, 1, 0.95))
    lc.save(fig, f"{OID}_forest.svg")
    print(B[B.cohort == lc.ALL].to_string())


if __name__ == "__main__":
    main()
