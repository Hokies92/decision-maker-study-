#!/usr/bin/env python3
"""L20261227-02 — LM35 proportional-odds (cumulative logit) trend on grouped ordinal answers (new method candidate): along each ordered line
of the vendor's segments, do meetings more often live up to expectations (Q9), are follow-on meetings more often accepted (Q10), and is the
vendor who turned a vision into a path more often chosen (Q16) — read on the whole four-point scale, not one box?

Lead (engine gap carried since 2026-12-10, P20261226-03): Q9, Q10 and Q16 have no top-box field, so no engine combination reads a trend on
them; every earlier reading cut the scale at one box. The IS04 combinations on Q9, Q10 and Q16 are valid (one item, non-overlapping groups,
n >= 25); a proportional-odds model uses the full ordered answer of each group and asks one question per line: does the whole distribution
shift along the line? Translation Agree (Q9, Q10) → Vision (Q16), the same lines read at each gate side by side (never subtracted).
Design (stated before results): categories Never < Rarely < Occasionally < Frequently (options 1–4); counts reconstructed as round(share ×
base) per group; ordered lines with every group n >= 25: level (Manager < Director < Vice president < C-level), employees (3 bands), revenue
(the four bands n >= 25: $750–999.9M < $1–4.9B < $5–9.9B < $10B+), contact frequency (quarterly–monthly < monthly–weekly < weekly+), sells
to (exclusively consumers < … < exclusively businesses); group scores 1..k. Model: logit P(Y <= j) = theta_j − beta·x (McCullagh 1980); beta
> 0 = answers shift toward 'Frequently' along the line. Test: likelihood ratio for beta = 0 (1 df); BH across the 15 models; goodness of fit
= deviance against the saturated table (tests linearity and proportional odds together). Never is rare (about 1%): stated, not merged.
Rules: one item per model (R01); one non-overlapping ordered dimension per model (R06); groups n >= 25 (R05); groups, not people (R07): the
model describes how group distributions shift, not how any person answers. No respondent is given a role level or stakeholder type.
The study date is not used.
Writes outputs/L20261227-02_models.csv, _groups.csv, _shift.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-27/scripts/L02_lm35_proportional_odds_along_the_ordered_lines.py
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import matplotlib.ticker  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261227-02"
ITEMS = [("Q9", "Agree", "meetings valuable, live up to expectations"), ("Q10", "Agree", "accepts follow-on meetings"),
         ("Q16", "Vision", "chooses the vendor who turned a vision into a path")]
LINES = [("D-LEVEL", "level", lc.ORDERED["D-LEVEL"]), ("D-EMPLOYEES", "employees", lc.ORDERED["D-EMPLOYEES"]),
         ("D-REVENUE", "revenue", [c for c in lc.ORDERED["D-REVENUE"]]), ("D-CONTACTFREQ", "contact frequency", lc.ORDERED["D-CONTACTFREQ"]),
         ("D-SELLSTO", "sells to (consumers → businesses)", lc.ORDERED["D-SELLSTO"])]
CATS = ["Never", "Rarely", "Occasionally", "Frequently"]


def main():
    gp, coh = lc.gate_profile(), lc.cohorts()
    models, grows = [], []
    for it, gate, desc in ITEMS:
        for dim, lname, order in LINES:
            gs = [g for g in order if lc.usable(g, coh)]
            T = np.array([lc.counts(gp, it, g, lc.base_n(gp, it, g), options=[1, 2, 3, 4]) for g in gs], float)
            x = np.arange(1, len(gs) + 1, dtype=float)
            f = lc.po_fit(T, x)
            for k, g in enumerate(gs):
                grows.append({"item": it, "gate": gate, "line": lname, "cohort": g, "label": lc.tagged(g, coh), "score": k + 1, "n": int(T[k].sum()),
                              **{f"count_{c}": int(T[k, j]) for j, c in enumerate(CATS)},
                              "share_frequently": round(T[k, 3] / T[k].sum(), 4), "mean_score": round(float((T[k] * np.arange(1, 5)).sum() / T[k].sum()), 4),
                              "fitted_frequently": round(float(f["fitted"][k, -1] / T[k].sum()), 4)})
            models.append({"item": it, "gate": gate, "description": desc, "line": lname, "dimension": dim, "groups": len(gs),
                           "groups_list": "; ".join(lc.tagged(g, coh) for g in gs), "n": int(T.sum()), "beta": round(f["beta"], 4), "se": round(f["se"], 4),
                           "or_per_step": round(math.exp(f["beta"]), 4), "or_lo": round(math.exp(f["beta"] - 1.96 * f["se"]), 4),
                           "or_hi": round(math.exp(f["beta"] + 1.96 * f["se"]), 4), "lr": round(f["lr"], 4), "p_lr": round(f["p_lr"], 5),
                           "deviance": round(f["dev"], 4), "df_dev": f["df_dev"], "p_fit": round(f["p_dev"], 5), "combo_id": f"IS04:{it}"})
    M = pd.DataFrame(models)
    M["p_bh"] = np.round(lc.bh(M.p_lr.values), 5)
    lc.write_csv(M, f"{OID}_models.csv")
    Gr = pd.DataFrame(grows)
    lc.write_csv(Gr, f"{OID}_groups.csv")

    def lst(m):
        return "; ".join(f"{r.item} {r.line} OR {r.or_per_step:.2f} (p {r.p_lr:.3f}, BH {r.p_bh:.3f})" for r in m.itertuples()) or "none"
    allc = {it: lc.counts(gp, it, lc.ALL, 319, options=[1, 2, 3, 4]) for it, _, _ in ITEMS}
    lc.write_summary(OID, [
        ["models", len(M), "3 items × 5 ordered lines; likelihood ratio for the trend; BH across 15"],
        ["beyond_bh", int((M.p_bh < 0.05).sum()), lst(M[M.p_bh < 0.05])],
        ["p_below_05", int((M.p_lr < 0.05).sum()), lst(M[M.p_lr < 0.05])],
        ["by_item", "; ".join(f"{it}: " + ", ".join(f"{r.line.split(' ')[0]} {r.or_per_step:.2f}" for r in M[M.item == it].itertuples()) for it, _, _ in ITEMS), "odds ratio per step along each line (>1 = toward 'Frequently')"],
        ["level", "; ".join(f"{r.item} OR {r.or_per_step:.2f} [{r.or_lo:.2f}, {r.or_hi:.2f}] p {r.p_lr:.3f}" for r in M[M.dimension == 'D-LEVEL'].itertuples()), "Manager < Director < Vice president < C-level"],
        ["contact", "; ".join(f"{r.item} OR {r.or_per_step:.2f} [{r.or_lo:.2f}, {r.or_hi:.2f}] p {r.p_lr:.3f}" for r in M[M.dimension == 'D-CONTACTFREQ'].itertuples()), "quarterly–monthly < monthly–weekly < weekly+"],
        ["size", "; ".join(f"{r.item} {r.line} OR {r.or_per_step:.2f} p {r.p_lr:.3f}" for r in M[M.dimension.isin(['D-EMPLOYEES', 'D-REVENUE'])].itertuples()), "employees and revenue"],
        ["sellsto", "; ".join(f"{r.item} OR {r.or_per_step:.2f} p {r.p_lr:.3f}" for r in M[M.dimension == 'D-SELLSTO'].itertuples()), "consumers → businesses"],
        ["fit_rejected", int((M.p_fit < 0.05).sum()), "; ".join(f"{r.item} {r.line} dev {r.deviance:.1f} on {r.df_dev} (p {r.p_fit:.3f})" for r in M[M.p_fit < 0.05].itertuples()) or "none (linear proportional odds not rejected)"],
        ["all_319", "; ".join(f"{it}: " + " / ".join(str(v) for v in allc[it]) for it, _, _ in ITEMS), "counts Never / Rarely / Occasionally / Frequently, all respondents"],
        ["directions", f"up {int((M.beta > 0).sum())}; down {int((M.beta < 0).sum())}", "sign of beta across the 15 models"],
    ])

    # ---- visual: forest of odds ratios per step, one row per line, three markers per row (items)
    lc.setup_plot()
    fig, ax = plt.subplots(figsize=(13, 6.8))
    mk = {"Q9": ("o", lc.C1), "Q10": ("s", lc.C3), "Q16": ("D", lc.C2)}
    off = {"Q9": -0.22, "Q10": 0.0, "Q16": 0.22}
    for li, (dim, lname, _) in enumerate(LINES):
        for r in M[M.dimension == dim].itertuples():
            y = li + off[r.item]
            ax.plot([r.or_lo, r.or_hi], [y, y], color=lc.INK, lw=1)
            m, c = mk[r.item]
            ax.scatter(r.or_per_step, y, marker=m, s=70, facecolor=c if r.p_bh < 0.05 else "white", edgecolor=c, lw=1.6, zorder=3)
            ax.text(max(r.or_hi, r.or_per_step) + 0.03, y, f"{r.item} {r.or_per_step:.2f} · p {r.p_lr:.3f}" + (" · BH<0.05" if r.p_bh < 0.05 else ""), va="center", fontsize=7.4)
    ax.axvline(1, color=lc.MUTED, lw=0.8, ls="--")
    ax.set_yticks(range(len(LINES)))
    ax.set_yticklabels([f"{l} ({len([g for g in o if lc.usable(g, coh)])} groups)" for _, l, o in LINES], fontsize=8.5)
    ax.set_ylim(len(LINES) - 0.5, -0.6)
    ax.set_xscale("log")
    tk = [0.5, 0.7, 1.0, 1.4, 2.0, 2.8]
    ax.xaxis.set_major_locator(matplotlib.ticker.FixedLocator(tk))
    ax.xaxis.set_minor_locator(matplotlib.ticker.NullLocator())
    ax.set_xticklabels([f"{v:g}" for v in tk])
    ax.set_xlabel("odds ratio per step along the line (proportional odds, 95% CI; > 1 = answers shift toward 'Frequently'; log scale)")
    hd = [plt.Line2D([], [], marker=mk[i][0], ls="", markerfacecolor="white", markeredgecolor=mk[i][1], markeredgewidth=1.6, label=f"{i} ({g}): {d}") for i, g, d in ITEMS]
    hd.append(plt.Line2D([], [], marker="o", ls="", markerfacecolor=lc.MUTED, markeredgecolor=lc.MUTED, label="filled = beyond BH across 15"))
    ax.legend(handles=hd, fontsize=7.6, frameon=False, loc="lower left", bbox_to_anchor=(0, -0.34), ncol=2)
    ax.set_title("Along the vendor's ordered segment lines, does the whole answer shift — meetings worth it and accepted again (Agree), the vision-led vendor chosen (Vision)?",
                 loc="left", fontsize=10)
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    lc.footer(fig, f"{OID} · LM35 proportional-odds model for grouped ordinal counts (McCullagh 1980), new method candidate · engine-valid IS04:Q9, IS04:Q10, IS04:Q16 · "
              "counts reconstructed round(share × base) · one item and one non-overlapping line per model (R01, R06) · groups n >= 25 (R05) · groups, not people (R07)", y=0.01)
    lc.save(fig, f"{OID}_shift.svg")
    print(open(lc.OUT / f"{OID}_summary.csv").read())


if __name__ == "__main__":
    main()
