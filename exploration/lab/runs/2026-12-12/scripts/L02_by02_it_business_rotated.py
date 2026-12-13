#!/usr/bin/env python3
"""L20261212-02 — BY02 Probability one group's share exceeds another's: PT32 rotated. On 2026-12-11 the IT problem opened the door
only to IT decision-makers while the business problem opened it to both (Q7, Access). Turned to other questions: do IT decision-makers
also want the meeting to be about the business (Q11, Q13), and do salespeople arrive prepared for them as product people (Q8)?

Method: BY02 (method_register.csv): independent Beta(1 + k, 1 + n − k) posteriors (uniform prior) for the ITDM and BDM shares,
P(ITDM share > BDM share) by numerical integration (Gelman et al. 2013, ch. 2–3), with the posterior median difference and 95% interval
by seeded Monte Carlo (200,000 draws). Engine combinations (valid.csv): BY02:Q7_2, BY02:Q7_3 (yesterday's pair, reference),
BY02:Q11_1, BY02:Q11_3, BY02:Q13_3, BY02:Q8_1, BY02:Q8_3. Q13_3 is read at 'Important, and a differentiator', Q8 at 'Frequently'.
Rotation within levels: Director (IT 70, business 81) and Manager (IT 44, business 30); Vice president (IT 12) and C-level (business 18)
are below n = 25 and are not compared (R05). Groups do not overlap (R06). Items of different questions are never set against each other
(R01): each row compares the same item between two groups. Probabilities near 0.5 read as 'no direction'; a reading needs P >= 0.975
or <= 0.025 (stated in advance). No respondent is given a level or stakeholder type.
Writes outputs/L20261212-02_posteriors.csv, _forest.svg, _summary.csv.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261212-02"
ITEMS = [("Q7_2", None, "chosen", "Access"), ("Q7_3", None, "chosen", "Access"), ("Q11_1", None, "chosen", "Agree"), ("Q11_3", None, "chosen", "Agree"),
         ("Q13_3", 3.0, "Important, and a differentiator", "Vision"), ("Q8_3", 4.0, "Frequently", "Agree"), ("Q8_1", 4.0, "Frequently", "Agree")]
PAIRS = [("All levels", "C-FUNCTION-ITDM", "C-FUNCTION-BDM"), ("Director", "C-LEVEL-IT-DIRECTOR", "C-LEVEL-BUS-DIRECTOR"),
         ("Manager", "C-LEVEL-IT-MANAGER", "C-LEVEL-BUS-MANAGER")]
DRAWS = 200000


def share(gp, item, cohort, opt):
    q = gp[(gp["item"] == item) & (gp.cohort == cohort)]
    if opt is not None:
        q = q[q.o == opt]
    return float(q.share_f.iloc[0])


def main():
    gp, coh = lc.gate_profile(), lc.cohorts()
    rng = np.random.default_rng(20261212)
    rows = []
    for it, opt, cut, gate in ITEMS:
        for lev, a, b in PAIRS:
            na, nb = int(coh.loc[a, "n_i"]), int(coh.loc[b, "n_i"])
            sa, sb = share(gp, it, a, opt), share(gp, it, b, opt)
            ka, kb = int(round(sa * na)), int(round(sb * nb))
            pgt = lc.beta_gt(ka, na, kb, nb)
            d = rng.beta(1 + ka, 1 + na - ka, DRAWS) - rng.beta(1 + kb, 1 + nb - kb, DRAWS)
            rows.append({"item": it, "gate": gate, "cut": cut, "wording_VERBATIM": lc.item_text(it), "level": lev, "it_group": a, "business_group": b,
                         "n_it": na, "n_business": nb, "share_it": round(sa, 4), "share_business": round(sb, 4), "k_it": ka, "k_business": kb,
                         "p_it_gt_business": round(pgt, 4), "diff_median": round(float(np.median(d)), 4), "diff_lo95": round(float(np.quantile(d, 0.025)), 4),
                         "diff_hi95": round(float(np.quantile(d, 0.975)), 4),
                         "reading": "IT higher" if pgt >= 0.975 else "business higher" if pgt <= 0.025 else "no direction"})
    P = pd.DataFrame(rows)
    lc.write_csv(P, f"{OID}_posteriors.csv")
    f = P[P.level == "All levels"].set_index("item")
    lv = P[P.level != "All levels"]
    lc.write_summary(OID, [
        ["comparisons", len(P), "7 items × 3 IT–business pairs (all levels; Director; Manager)"],
        ["function_readings", "; ".join(f"{i} {f.loc[i, 'reading']} (P {f.loc[i, 'p_it_gt_business']:.3f})" for i in f.index), "P(ITDM share > BDM share), all levels"],
        ["function_shares", "; ".join(f"{i} ITDM {f.loc[i, 'share_it']:.3f} / BDM {f.loc[i, 'share_business']:.3f}" for i in f.index), ""],
        ["business_items_no_direction", int((f.loc[["Q7_2", "Q11_1", "Q11_3", "Q13_3"], "reading"] == "no direction").sum()), "of 4 items about the business (Q7_2, Q11_1, Q11_3, Q13_3)"],
        ["q8_items", f"Q8_3 {f.loc['Q8_3', 'reading']} (P {f.loc['Q8_3', 'p_it_gt_business']:.3f}); Q8_1 {f.loc['Q8_1', 'reading']} (P {f.loc['Q8_1', 'p_it_gt_business']:.3f})", "preparation received, by function"],
        ["within_levels", "; ".join(f"{r.level} {r.item} {r.reading} (P {r.p_it_gt_business:.3f})" for r in lv.itertuples() if r.reading != "no direction") or "none beyond the stated threshold",
         "Director and Manager pairs; Vice president IT (12) and C-level business (18) not compared (R05)"],
        ["q7_3_function", f"{f.loc['Q7_3', 'diff_median']:+.3f} ({f.loc['Q7_3', 'diff_lo95']:+.3f} to {f.loc['Q7_3', 'diff_hi95']:+.3f})", "ITDM minus BDM, posterior median and 95% interval (reference: yesterday's finding)"],
    ])

    lc.setup_plot()
    fig, ax = plt.subplots(figsize=(11.5, 7.6))
    y = 0
    ticks, labs = [], []
    mk = {"All levels": ("o", lc.C1), "Director": ("s", "white"), "Manager": ("^", "white")}
    for it, _, cut, gate in ITEMS:
        for lev in ["All levels", "Director", "Manager"]:
            r = P[(P.item == it) & (P.level == lev)].iloc[0]
            m, fc = mk[lev]
            ax.plot([r.diff_lo95, r.diff_hi95], [y, y], color=lc.INK, lw=1.2 if lev == "All levels" else 0.8)
            ax.scatter([r.diff_median], [y], marker=m, s=60 if lev == "All levels" else 40, facecolor=fc, edgecolor=lc.INK, zorder=3)
            ax.text(0.47, y, f"P(IT > business) {r.p_it_gt_business:.3f}", va="center", fontsize=7.5, color=lc.INK if r.reading != "no direction" else lc.MUTED,
                    fontweight="bold" if r.reading != "no direction" else "normal")
            ticks.append(y)
            labs.append(f"{it} · {lev}" if lev != "All levels" else f"{it} ({gate}) · ITDM {r.share_it:.0%} vs BDM {r.share_business:.0%}")
            y += 1
        y += 0.6
    ax.axvline(0, color=lc.INK, lw=0.8)
    ax.set_yticks(ticks)
    ax.set_yticklabels(labs, fontsize=8)
    ax.invert_yaxis()
    ax.set_xlim(-0.55, 0.75)
    ax.set_xlabel("IT decision-makers' share minus business decision-makers' share, same item (posterior median and 95% interval)")
    ax.grid(axis="x", color=lc.GRID, lw=0.5)
    it_hi = ", ".join(f.index[f.reading == "IT higher"]) or "none"
    bu_hi = ", ".join(f.index[f.reading == "business higher"]) or "none"
    ax.set_title(f"The IT line, rotated to seven items (all levels): IT higher on {it_hi}; business higher on {bu_hi}; the rest show no direction",
                 loc="left", fontsize=10)
    fig.text(0.01, 0.005, "● all levels (ITDM 160 vs BDM 159)   ■ Director (70 vs 81)   ▲ Manager (44 vs 30)   bold = P >= 0.975 or <= 0.025 (threshold stated in advance)",
             fontsize=8)
    lc.footer(fig, f"{OID} · BY02 beta-binomial posteriors (uniform prior) · each row is one item compared between two non-overlapping groups (R06); items of different "
              f"questions never compared (R01) · Q13_3 at 'differentiator', Q8 at 'Frequently' · data: outputs/{OID}_posteriors.csv", y=-0.03)
    lc.save(fig, f"{OID}_forest.svg")


if __name__ == "__main__":
    main()
