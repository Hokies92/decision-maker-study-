#!/usr/bin/env python3
"""L20261224-01 — IS03 two-proportion tests and LM16 ordinal dominance (Brunner–Munzel), fixed in advance: do vice presidents value a
different meeting from the other levels — the mirror of PT39 and PT13, which read what vice presidents receive?

Question (analytical; mirror). PT13 (emerging) reads vice presidents as the least-seen level; PT39 (emerging on 2026-12-23, flagged for
Scott) reads that they lean to the worse experience past the meeting. Both are about what vice presidents receive. Mirrored to the valued
side: when vice presidents say what makes a meeting valuable (Q11) and what is important and a differentiator in a meeting (Q13), do they
answer differently from the other levels? A worse experience could come from wanting something else, or from getting less of the same.
Design (stated before results; the lead named on 2026-12-23 asked for a test fixed in advance, not a map read-out):
- Groups: Vice president (n 42) against the other three combined levels pooled (Manager 74 + Director 151 + C-level 52 = 277), one
  non-overlapping dimension (R06). Counts reconstructed per group as round(share × base) and summed within one item (same question and
  answer format, R01); each other level is also shown on its own.
- Q11_1 … Q11_6 (several answers; 'Other' left out): two-proportion z test (IS03), two-sided.
- Q13_1 … Q13_9 (three ordered answers; 'Other' left out): Agresti's ordinal superiority / Cliff's delta with the Brunner–Munzel test
  (LM16, unchanged since 2026-12-12), two-sided; also the share calling it 'Important, and a differentiator'.
- Benjamini–Hochberg across all 15 tests. A difference is read only beyond BH; direction is reported for every item.
Rules: n >= 25 (R05; vice president 42); no value of Q11 is put on one axis with Q13 (two panels, R01); groups, not people (R07). No
respondent is given a role level or stakeholder type. The study date is not used.
Writes outputs/L20261224-01_tests.csv, _valued.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-24/scripts/L01_is03_lm16_what_vice_presidents_value.py
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.stats import norm  # noqa: E402

OID = "L20261224-01"
VP = "C-LEVEL-VICE-PRESIDENT"
OTHERS = ["C-LEVEL-MANAGER", "C-LEVEL-DIRECTOR", "C-LEVEL-C-LEVEL"]
SHORT = {"C-LEVEL-MANAGER": "manager", "C-LEVEL-DIRECTOR": "director", "C-LEVEL-C-LEVEL": "c_level"}
Q11 = [f"Q11_{k}" for k in range(1, 7)]
Q13 = [f"Q13_{k}" for k in range(1, 10)]


def main():
    gp, coh, qm = lc.gate_profile(), lc.cohorts(), lc.question_map()
    n = {g: int(coh.loc[g, "n_i"]) for g in [VP] + OTHERS}
    rows = []
    for it in Q11:
        k = {g: int(round(lc.sel_share(gp, it, g) * n[g])) for g in [VP] + OTHERS}
        kv, nv = k[VP], n[VP]
        ko, no = sum(k[g] for g in OTHERS), sum(n[g] for g in OTHERS)
        p1, p2 = kv / nv, ko / no
        pp = (kv + ko) / (nv + no)
        z = (p1 - p2) / math.sqrt(pp * (1 - pp) * (1 / nv + 1 / no))
        rows.append({"item": it, "question": "Q11", "test": "IS03 two-proportion z", "label_VERBATIM": lc.item_text(it, qm), "vp_share": round(p1, 4), "others_share": round(p2, 4),
                     "difference": round(p1 - p2, 4), "effect": round(2 * math.asin(math.sqrt(p1)) - 2 * math.asin(math.sqrt(p2)), 4), "effect_name": "Cohen's h",
                     "statistic": round(z, 3), "p": round(float(2 * norm.sf(abs(z))), 4),
                     **{f"share_{SHORT[g]}": round(k[g] / n[g], 4) for g in OTHERS}, "combo_id": f"IS03:{it}"})
    for it in Q13:
        cv = lc.counts(gp, it, VP, n[VP], options=[1.0, 2.0, 3.0])
        co = list(np.sum([lc.counts(gp, it, g, n[g], options=[1.0, 2.0, 3.0]) for g in OTHERS], axis=0))
        od = lc.ordinal_dominance(cv, co)
        p1, p2 = cv[2] / sum(cv), co[2] / sum(co)
        rows.append({"item": it, "question": "Q13", "test": "LM16 Brunner–Munzel", "label_VERBATIM": lc.item_text(it, qm), "vp_share": round(p1, 4), "others_share": round(p2, 4),
                     "difference": round(p1 - p2, 4), "effect": round(od["delta"], 4), "effect_name": "Cliff's delta (VP vs others)",
                     "statistic": round(od["bm_stat"], 3), "p": round(od["p"], 4),
                     **{f"share_{SHORT[g]}": round(lc.counts(gp, it, g, n[g], options=[3.0])[0] / n[g], 4) for g in OTHERS}, "combo_id": f"IS04:{it}"})
    T = pd.DataFrame(rows)
    T["p_bh"] = np.round(lc.bh(T.p.values), 4)
    lc.write_csv(T, f"{OID}_tests.csv")
    sig = T[T.p_bh < 0.05]
    raw = T[T.p < 0.05]
    q11, q13 = T[T.question == "Q11"], T[T.question == "Q13"]
    lc.write_summary(OID, [
        ["bases", f"Vice president {n[VP]}; other levels {sum(n[g] for g in OTHERS)}", "; ".join(f"{g.split('-', 2)[-1].title()} {n[g]}" for g in OTHERS)],
        ["tests", len(T), "6 IS03 (Q11) + 9 LM16 (Q13), BH across 15"],
        ["p_below_05", len(raw), "; ".join(f"{r.item} {r.difference:+.3f} (p {r.p:.3f})" for r in raw.itertuples()) or "none"],
        ["bh_below_05", len(sig), "; ".join(f"{r.item} {r.difference:+.3f}" for r in sig.itertuples()) or "none"],
        ["q11", "; ".join(f"{r.item} VP {r.vp_share:.2f} / others {r.others_share:.2f}" for r in q11.itertuples()), "share selecting (valuable meeting)"],
        ["q13", "; ".join(f"{r.item} VP {r.vp_share:.2f} / others {r.others_share:.2f} (δ {r.effect:+.2f})" for r in q13.itertuples()), "share 'Important, and a differentiator'; Cliff's delta on the 3-point answer"],
        ["vp_higher", int((T.difference > 0).sum()), f"of {len(T)} items vice presidents' share is higher (direction only)"],
        ["largest_abs_difference", f"{T.loc[T.difference.abs().idxmax(), 'item']} {T.difference.abs().max():.3f}", "VP minus other levels"],
        ["vp_top_q11", f"{q11.sort_values('vp_share', ascending=False).iloc[0]['item']} {q11.vp_share.max():.2f}", "others' top: " + f"{q11.sort_values('others_share', ascending=False).iloc[0]['item']} {q11.others_share.max():.2f}"],
        ["vp_top_q13", f"{q13.sort_values('vp_share', ascending=False).iloc[0]['item']} {q13.vp_share.max():.2f}", "others' top: " + f"{q13.sort_values('others_share', ascending=False).iloc[0]['item']} {q13.others_share.max():.2f}"],
        ["rank_agreement", round(float(pd.concat([q11, q13]).groupby("question").apply(lambda d: d.vp_share.rank().corr(d.others_share.rank(), method="spearman"), include_groups=False).mean()), 4),
         "mean Spearman rho between VP and other-level item orders within Q11 and within Q13 (descriptive)"],
    ])

    # ---- visual: two panels (Q11, Q13), dumbbell VP vs others, level markers beside; '*' beyond BH
    lc.setup_plot()
    fig, axes = plt.subplots(1, 2, figsize=(15, 6.4), gridspec_kw={"width_ratios": [6, 9]})
    mk = {"manager": ("s", "Manager"), "director": ("D", "Director"), "c_level": ("^", "C-level")}
    for ax, (q, d, ttl) in zip(axes, [("Q11", q11, "Q11 What would you consider a valuable meeting… (share selecting)"),
                                       ("Q13", q13, "Q13 …important and differentiating… (share 'Important, and a differentiator')")]):
        d = d.reset_index(drop=True)
        y = np.arange(len(d))[::-1]
        for yi, r in zip(y, d.itertuples()):
            ax.plot([r.others_share, r.vp_share], [yi, yi], color=lc.MUTED, lw=1.4, zorder=1)
            for col, (m, _) in mk.items():
                ax.scatter(getattr(r, f"share_{col}"), yi + 0.22, marker=m, s=16, facecolor="white", edgecolor=lc.MUTED, lw=0.7, zorder=2)
            ax.scatter(r.others_share, yi, marker="o", s=46, facecolor="white", edgecolor=lc.INK, lw=1.1, zorder=3)
            ax.scatter(r.vp_share, yi, marker="o", s=46, facecolor=lc.C2, edgecolor=lc.INK, lw=0.6, zorder=3)
            ax.text(1.0, yi, f"{r.difference:+.2f}" + ("*" if r.p_bh < 0.05 else "") + f"  p {r.p:.2f}", fontsize=7.5, va="center", ha="right", color=lc.INK)
        ax.set_yticks(y)
        ax.set_yticklabels([f"{r.item} {lc.short(r.label_VERBATIM, 46)}" for r in d.itertuples()], fontsize=7.6)
        ax.set_xlim(0, 1.0)
        ax.set_xlabel("share of the level")
        ax.grid(axis="x", color=lc.GRID, lw=0.5)
        ax.set_title(ttl, loc="left", fontsize=9)
    h = [plt.Line2D([], [], marker="o", ls="", markerfacecolor=lc.C2, markeredgecolor=lc.INK, label="Vice president (42)"),
         plt.Line2D([], [], marker="o", ls="", markerfacecolor="white", markeredgecolor=lc.INK, label="Other levels pooled (277)")]
    h += [plt.Line2D([], [], marker=m, ls="", markerfacecolor="white", markeredgecolor=lc.MUTED, label=l, markersize=5) for m, l in mk.values()]
    fig.legend(handles=h, loc="upper right", ncol=5, fontsize=8, frameon=False)
    fig.suptitle("Do vice presidents value a different meeting? Right-hand numbers: VP minus others (* beyond BH across 15 tests)", x=0.01, ha="left", fontsize=11)
    fig.tight_layout(rect=(0, 0.04, 1, 0.93))
    lc.footer(fig, f"{OID} · IS03 two-proportion z (Q11) and LM16 Brunner–Munzel on the 3-point answer (Q13), two-sided, BH across 15, fixed in advance · counts "
              "reconstructed as round(share × base) · Q11 and Q13 are different questions on separate panels (R01) · groups, not people (R07)", y=0.012)
    lc.save(fig, f"{OID}_valued.svg")
    print(open(lc.OUT / f"{OID}_summary.csv").read())


if __name__ == "__main__":
    main()
