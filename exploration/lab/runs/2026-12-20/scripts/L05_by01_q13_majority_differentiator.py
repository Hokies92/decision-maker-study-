#!/usr/bin/env python3
"""L20261220-05 — BY01 posterior for a share: for every meeting quality of Q13 (Vision), in every kind of decision-maker, is 'important,
and a differentiator' a majority answer, ruled out as a majority, or open?

Question. The vendor's view (identity): what sets our meeting apart is teaching — insight, new knowledge, changing the customer's mind
(lexicon L28: educating the customer; challenging the customer; thought leadership). PT11 (emerging) reads teaching as table stakes and a
focused meeting about the business problem as the differentiator, from shares in all 319 and pairs of items. Read per group against the
half line: which qualities does a majority of each kind of decision-maker call a differentiator — and is there any kind of decision-maker
for whom teaching is a majority differentiator?

Method: BY01 posterior for a share (beta-binomial; Gelman et al. 2013, ch. 2): Beta(1 + k, 1 + n − k), uniform prior, k reconstructed as
round(share × n); 95% equal-tailed interval and P(share > 0.5). Thresholds fixed before results: 'majority' when P(share > 0.5) > 0.95,
'minority' when < 0.05, otherwise 'open'. Measure: option 3 'Important, and a differentiator' (the engine's __differentiator headline).
Classes of the nine items authored before results (INFERRED): substance (Q13_2 well structured and to the point; Q13_3 my business problems;
Q13_7 what I was looking for at that point in time), teaching (Q13_4 new knowledge; Q13_5 a new way of approaching my problems; Q13_6
insights outside their products; Q13_8 changes my mind or teaches me; Q13_9 a new or better way to approach my problem), form (Q13_1 a
conversation, not a PowerPoint presentation). Engine combinations (valid.csv, checked): BY01:Q13_k__differentiator, k = 1…9. Each group is
read against the half line only (R06 not engaged); n < 25 shown only (R05); items are read side by side, never added (R01 not engaged).
Writes outputs/L20261220-05_posteriors.csv, _grid.svg, _summary.csv. No respondent is given a role level or stakeholder type.
Usage: python3 -I exploration/lab/runs/2026-12-20/scripts/L05_by01_q13_majority_differentiator.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.stats import beta  # noqa: E402

OID = "L20261220-05"
ITEMS = [f"Q13_{k}" for k in range(1, 10)]
CLASS = {"Q13_1": "form", "Q13_2": "substance", "Q13_3": "substance", "Q13_7": "substance",
         "Q13_4": "teaching", "Q13_5": "teaching", "Q13_6": "teaching", "Q13_8": "teaching", "Q13_9": "teaching"}
SHORT = {"Q13_1": "a conversation, not a PowerPoint", "Q13_2": "well structured, to the point", "Q13_3": "my business problems, not only their product",
         "Q13_4": "new knowledge about my industry", "Q13_5": "a new way of approaching my problems", "Q13_6": "insights outside their products",
         "Q13_7": "what I was looking for then", "Q13_8": "changes my mind or teaches me", "Q13_9": "a new or better way to approach my problem"}
CROSS = ["C-LEVEL-IT-VICE-PRESIDENT", "C-LEVEL-BUS-C-LEVEL"]


def main():
    valid = set(lc.rd("06_visualization/inventory/valid.csv").combo_id)
    for i in ITEMS:
        assert f"BY01:{i}__differentiator" in valid, i
    gp, coh, qm = lc.gate_profile(), lc.cohorts(), lc.question_map()
    groups = [lc.ALL] + lc.groups39(coh) + CROSS
    rows = []
    for it in ITEMS:
        for g in groups:
            n = int(coh.loc[g, "n_i"])
            s = lc.top_share(gp, it, g, [3])
            k = int(round(s * n))
            bp = lc.beta_post(k, n)
            pm = float(beta.sf(0.5, bp["A"], bp["B"]))
            rows.append({"item": it, "item_text_VERBATIM": lc.item_text(it, qm), "class_INFERRED": CLASS[it], "cohort": g, "group": lc.label(g, coh),
                         "dimension": coh.loc[g, "dimension_id"], "n": n, "usable": n >= lc.MIN_N, "k": k, "differentiator_share": round(s, 4),
                         "post_lo": round(bp["lo"], 4), "post_hi": round(bp["hi"], 4), "p_majority": round(pm, 4),
                         "reading": "majority" if pm > 0.95 else ("minority" if pm < 0.05 else "open"), "combo_id": f"BY01:{it}__differentiator"})
    B = pd.DataFrame(rows)
    lc.write_csv(B, f"{OID}_posteriors.csv")
    U = B[B.usable & (B.cohort != lc.ALL)]
    a3 = B[B.cohort == lc.ALL].set_index("item")
    out = [["groups", U.cohort.nunique(), "usable groups (n >= 25) of 11 non-overlapping dimensions; IT vice president (12) and business C-level (18) shown only"],
           ["all_319", "; ".join(f"{i} {a3.loc[i, 'differentiator_share']:.2f} {a3.loc[i, 'reading']}" for i in ITEMS), "share 'important, and a differentiator' and reading in all 319"]]
    for it in ITEMS:
        u = U[U.item == it]
        vc = u.reading.value_counts()
        out.append([f"{it}_groups", "; ".join(f"{k} {int(vc.get(k, 0))}" for k in ("majority", "open", "minority")),
                    f"{SHORT[it]} ({CLASS[it]}); range {u.differentiator_share.min():.2f}–{u.differentiator_share.max():.2f}"])
    by_cls = U.groupby("class_INFERRED").reading.value_counts().unstack(fill_value=0)
    out.append(["by_class", "; ".join(f"{c}: majority {int(by_cls.loc[c].get('majority', 0))}, open {int(by_cls.loc[c].get('open', 0))}, minority {int(by_cls.loc[c].get('minority', 0))}"
                                     for c in ("substance", "teaching", "form")), "group × item cells (39 groups × items in the class)"])
    teach_maj = U[(U.class_INFERRED == "teaching") & (U.reading == "majority")]
    out.append(["teaching_majority_groups", len(teach_maj), "; ".join(f"{lc.tagged(r.cohort, coh)} {r.item} {r.differentiator_share:.2f}" for r in teach_maj.itertuples()) or "none"])
    sub_not = U[(U.class_INFERRED == "substance") & (U.item.isin(["Q13_2", "Q13_3"])) & (U.reading != "majority")]
    out.append(["substance_not_majority", len(sub_not), "Q13_2 or Q13_3 cells not a majority: " + ("; ".join(f"{lc.tagged(r.cohort, coh)} {r.item} {r.differentiator_share:.2f} ({r.reading})" for r in sub_not.itertuples()) or "none")])
    lev = B[(B.dimension == "D-LEVEL")]
    out.append(["level_majorities", "; ".join(f"{coh.loc[g, 'label']}: " + (", ".join(lev[(lev.cohort == g) & (lev.reading == 'majority')].item) or "none") for g in lev.cohort.unique()),
                "items a majority calls a differentiator, by level"])
    lc.write_summary(OID, out)

    # ---- visual: groups × items grid; marker shape = reading (filled diamond majority, open circle open, square minority); share printed
    lc.setup_plot()
    order = sorted(ITEMS, key=lambda i: ({"substance": 0, "form": 1, "teaching": 2}[CLASS[i]], -a3.loc[i, "differentiator_share"]))
    fig, ax = plt.subplots(figsize=(14, 13.5))
    mk = {"majority": ("D", lc.INK), "open": ("o", "white"), "minority": ("s", "#bdbdbd")}
    for yi, g in enumerate(groups):
        for xi, it in enumerate(order):
            r = B[(B.item == it) & (B.cohort == g)].iloc[0]
            m, fc = mk[r.reading]
            ax.plot(xi, yi, marker=m, ms=9, mfc=fc, mec=lc.INK if r.usable else lc.MUTED, ls="none")
            ax.text(xi + 0.2, yi, f"{r.differentiator_share:.2f}", va="center", fontsize=6.6, color=lc.INK if r.usable else lc.MUTED)
    for xi, it in enumerate(order[:-1]):
        if CLASS[it] != CLASS[order[xi + 1]]:
            ax.axvline(xi + 0.62, color=lc.MUTED, lw=0.8, ls=":")
    ax.set_xticks(range(len(order)))
    ax.set_xticklabels([f"{i} · {CLASS[i]}\n{lc.short(SHORT[i], 26)}" for i in order], fontsize=7.4, rotation=35, ha="left", rotation_mode="anchor")
    ax.xaxis.tick_top()
    ax.set_yticks(range(len(groups)))
    ax.set_yticklabels([lc.tagged(g, coh, 30) + ("" if coh.loc[g, "n_i"] >= lc.MIN_N else " (shown only)") for g in groups], fontsize=7.4)
    ax.set_ylim(len(groups) - 0.5, -0.5)
    ax.set_xlim(-0.5, len(order) - 0.2)
    for sp in ax.spines.values():
        sp.set_visible(False)
    for k, (m, fc) in mk.items():
        ax.plot([], [], marker=m, mfc=fc, mec=lc.INK, ls="none", label={"majority": "majority calls it a differentiator (P > 0.95)", "open": "open",
                                                                         "minority": "a majority is ruled out (P < 0.05)"}[k])
    ax.legend(fontsize=7.8, frameon=True, framealpha=0.95, loc="lower center", bbox_to_anchor=(0.5, -0.06), ncol=3)
    ax.set_title("What sets a meeting apart (Q13, Vision): 'important, and a differentiator' against the half line, every item in every group\n"
                 "(item classes authored before results, INFERRED: substance · form · teaching)", loc="left", fontsize=10.5, pad=95)
    lc.footer(fig, f"{OID} · BY01 beta-binomial posterior, uniform prior (Gelman et al. 2013) · thresholds fixed before results · each group read against the half line, "
                   "never against another group (R06 not engaged) · n < 25 shown only (R05) · reading by marker shape, share printed in every cell", y=0.0)
    lc.save(fig, f"{OID}_grid.svg")
    print(open(lc.OUT / f"{OID}_summary.csv").read())


if __name__ == "__main__":
    main()
