#!/usr/bin/env python3
"""L20261224-06 — BY02 probability that one group's share exceeds another's: where do vice presidents sit in the decision — in the stages
of the decision they are involved in (S5, all 319) and, for business decision-makers, in the stages of IT decisions (S6)?

Question (analytical; inversion). The vendor's map puts a senior 'economic buyer' who signs at the top of a buying committee (lexicon
L22 'economic buyer', L18 'buying committee'). PT87 (2026-12-23) reads that the internal sale is not the vice president's obstacle; the
lead named that day asked whether vice presidents are the level that decides — which stages they hold, against the other levels. Inverted:
the decision-makers' own account of the stages they take part in, read for vice presidents against every other level.
Design (stated before results): engine combinations BY02:S5_1 … S5_5 and BY02:S6_1 … S6_6 (valid.csv). Groups of one non-overlapping
dimension (R06): combined level for S5 (Manager 74, Director 151, Vice president 42, C-level 52); business level for S6 (Manager 30,
Director 81, Vice president 30; C-level 18 shown only, R05). Beta(1 + k, 1 + n − k) posteriors (uniform prior); P(vice president's share
> the other level's) by numerical integration; 'clear' when >= 0.95 or <= 0.05 (fixed in advance, as in the BY02 runs since 2026-12-03).
'Don't know' options left out. Counts reconstructed as round(share × n).
Rules: one option per comparison, options never added (R01, R03); n >= 25 (R05); groups, not people (R07). No respondent is given a role
level or stakeholder type. The study date is not used.
Writes outputs/L20261224-06_stages.csv, _stages.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-24/scripts/L06_by02_where_vice_presidents_sit_in_the_decision.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261224-06"
S5 = ([f"S5_{k}" for k in range(1, 6)], ["C-LEVEL-MANAGER", "C-LEVEL-DIRECTOR", "C-LEVEL-VICE-PRESIDENT", "C-LEVEL-C-LEVEL"], "C-LEVEL-VICE-PRESIDENT")
S6 = ([f"S6_{k}" for k in range(1, 7)], ["C-LEVEL-BUS-MANAGER", "C-LEVEL-BUS-DIRECTOR", "C-LEVEL-BUS-VICE-PRESIDENT", "C-LEVEL-BUS-C-LEVEL"], "C-LEVEL-BUS-VICE-PRESIDENT")


def main():
    gp, coh, qm = lc.gate_profile(), lc.cohorts(), lc.question_map()
    rows = []
    for items, groups, vp in [S5, S6]:
        nv = int(coh.loc[vp, "n_i"])
        for it in items:
            kv = int(round(lc.sel_share(gp, it, vp) * nv))
            for g in groups:
                n = int(coh.loc[g, "n_i"])
                k = int(round(lc.sel_share(gp, it, g) * n))
                post = lc.beta_post(k, n)
                r = {"item": it, "label_VERBATIM": lc.item_text(it, qm), "cohort": g, "level": coh.loc[g, "label"], "n": n, "count": k, "share": round(k / n, 4),
                     "post_mean": round(post["mean"], 4), "post_lo": round(post["lo"], 4), "post_hi": round(post["hi"], 4), "shown_only": n < lc.MIN_N,
                     "p_vp_greater": "", "clear": "", "combo_id": f"BY02:{it}"}
                if g != vp and n >= lc.MIN_N:
                    pg = lc.beta_gt(kv, nv, k, n)
                    r["p_vp_greater"] = round(pg, 4)
                    r["clear"] = "VP higher" if pg >= 0.95 else "VP lower" if pg <= 0.05 else "not clear"
                rows.append(r)
    T = pd.DataFrame(rows)
    lc.write_csv(T, f"{OID}_stages.csv")
    C = T[T.clear != ""]

    def lv(items, groups):
        return "; ".join(f"{it} " + "/".join(f"{T[(T['item'] == it) & (T.cohort == g)].share.iloc[0]:.2f}" for g in groups) for it in items)
    out = [["bases", "S5: Manager 74, Director 151, Vice president 42, C-level 52; S6 (business only): Manager 30, Director 81, Vice president 30, C-level 18 (shown only)", ""],
           ["comparisons", len(C), "vice president against each other level n >= 25, per stage"],
           ["vp_clearly_higher", int((C.clear == "VP higher").sum()), "; ".join(f"{r.item} vs {r.level} (P {r.p_vp_greater:.3f})" for r in C[C.clear == "VP higher"].itertuples()) or "none"],
           ["vp_clearly_lower", int((C.clear == "VP lower").sum()), "; ".join(f"{r.item} vs {r.level} (P {r.p_vp_greater:.3f})" for r in C[C.clear == "VP lower"].itertuples()) or "none"],
           ["s5_by_level", lv(S5[0], S5[1]), "Manager / Director / VP / C-level"],
           ["s6_by_level", lv(S6[0], S6[1]), "business Manager / Director / VP / C-level (C-level n 18 shown only)"]]
    for it in ["S5_3", "S5_4", "S6_3", "S6_4", "S6_6"]:
        d = C[C["item"] == it]
        out.append([f"{it.lower()}_vp_vs", "; ".join(f"{r.level} P {r.p_vp_greater:.3f}" for r in d.itertuples()), lc.item_text(it, qm)])
    vp4 = T[(T["item"] == "S5_4") & (T.cohort == S5[2])].iloc[0]
    vp3 = T[(T["item"] == "S5_3") & (T.cohort == S5[2])].iloc[0]
    out.append(["vp_choose_and_authorize", f"choose {vp3.share:.2f} (95% {vp3.post_lo:.2f}–{vp3.post_hi:.2f}); authorize {vp4.share:.2f} (95% {vp4.post_lo:.2f}–{vp4.post_hi:.2f})",
                "vice presidents, S5 (all 319 base)"])
    lc.write_summary(OID, out)

    # ---- visual: two panels; per stage a row of four level markers with 95% intervals; VP filled
    lc.setup_plot()
    fig, axes = plt.subplots(1, 2, figsize=(15, 6.2), gridspec_kw={"width_ratios": [5, 6]})
    mk = {"Manager": "s", "Director": "D", "Vice president": "o", "C-level": "^"}
    for ax, (items, groups, vp), ttl in [(axes[0], S5, "S5 Stages of decision-making involved in (all 319; combined level)"),
                                         (axes[1], S6, "S6 Stages of IT decision-making (business decision-makers; business level)")]:
        for yi, it in enumerate(items[::-1]):
            for j, g in enumerate(groups):
                r = T[(T["item"] == it) & (T.cohort == g)].iloc[0]
                off = (j - 1.5) * 0.17
                ax.plot([r.post_lo, r.post_hi], [yi + off, yi + off], color=lc.MUTED, lw=1)
                ax.scatter(r.share, yi + off, marker=mk[r.level], s=40, facecolor=lc.C2 if g == vp else "white", edgecolor=lc.INK, lw=0.8,
                           alpha=0.5 if r.shown_only else 1.0, label=(r.level + (" (n 18, shown only)" if r.shown_only else "")) if yi == 0 else None, zorder=3)
            d = C[C["item"] == it]
            flag = ", ".join(f"{'↑' if r.clear == 'VP higher' else '↓'} {r.level}" for r in d.itertuples() if r.clear != "not clear")
            if flag:
                ax.text(1.0, yi, "VP clearly " + flag, fontsize=7, va="center", ha="right", transform=ax.get_yaxis_transform())
        ax.set_yticks(range(len(items)))
        ax.set_yticklabels([f"{it} {lc.short(lc.item_text(it, qm).replace('Business Decision Maker - ', ''), 40)}" for it in items[::-1]], fontsize=8)
        ax.set_xlim(0, 1.0)
        ax.set_xlabel("share involved (marker) with 95% posterior interval")
        ax.grid(axis="x", color=lc.GRID, lw=0.5)
        ax.set_title(ttl, loc="left", fontsize=9)
        ax.legend(fontsize=7.5, frameon=False, loc="lower left")
    fig.suptitle("Where do vice presidents sit in the decision? Filled = vice president; arrows = P(VP higher) >= 0.95 (↑) or <= 0.05 (↓)", x=0.01, ha="left", fontsize=11)
    fig.tight_layout(rect=(0, 0.04, 1, 0.94))
    lc.footer(fig, f"{OID} · BY02 probability one group's share exceeds another's (Beta–binomial, uniform prior; Gelman et al. 2013) · options never added (R03) · "
              "counts reconstructed · C-level business n 18 shown only (R05) · groups, not people (R07)", y=0.012)
    lc.save(fig, f"{OID}_stages.svg")
    print(open(lc.OUT / f"{OID}_summary.csv").read())


if __name__ == "__main__":
    main()
