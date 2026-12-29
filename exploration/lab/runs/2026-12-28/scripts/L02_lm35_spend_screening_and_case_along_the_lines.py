#!/usr/bin/env python3
"""L20261228-02 — LM35 proportional-odds trend on grouped ordinal answers, used again unchanged and translated along the gates to three
questions it has not read: how much the firm concentrates spending with strategic providers (Baseline, Q2), how many meeting requests staff
screen out (Access, Q5), and how hard building the business case is (Vision, Q17). Along the vendor's ordered segment lines, does the whole
answer shift?

Lead: L20261227-02 read Agree and Vision (Q9, Q10, Q16) with LM35 and found no line beyond correction. Translation to the three other ordered
one-answer questions the engine passes as IS04 (IS04:Q2, IS04:Q5, IS04:Q17; valid_with_condition: non-overlapping groups, n >= 25).
Design (stated before results): categories ordered low -> high, orientation INFERRED and stated: Q2 reversed so that higher = more spending
with strategic providers ('No, moderately or significantly less' < 'No, somewhat less' < 'About the same' < 'Yes, somewhat more' < 'Yes,
moderately more' < 'Yes, significantly more'); Q5 as asked (0%–20% < … < 81%–100% screened out); Q17 as asked from 'Very easy, we do it all
the time' to 'We don't have the capability to do this work, we would need external help for this' (option 5 read as the hardest), 'Don't
know/Not applicable' (option 6) left out. Lines unchanged from L20261227-02: level, employees, revenue (four bands n >= 25), contact
frequency, sells to; group scores 1..k; likelihood ratio for beta = 0; BH across the 15 models; deviance against the saturated table.
Predictions fixed before results, each from an earlier reading: (P1) Q2 shifts up with contact frequency (PT18, candidate); (P2) Q5 shifts
up with level (PT10, PT13: C-level and vice-president requests screened most); (P3) Q17 shifts DOWN with level — easier toward C-level
(PT43: the top reports the better experience to the case). A prediction 'holds' when the sign matches and the model's BH-adjusted p < 0.05;
'direction only' when the sign matches without that; else 'not held'.
Rules: one item per model (R01); one non-overlapping ordered dimension per model (R06); groups n >= 25 (R05); groups, not people (R07).
Counts reconstructed round(share × base). No respondent is given a role level or stakeholder type. The study date is not used.
Writes outputs/L20261228-02_models.csv, _groups.csv, _shift.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-28/scripts/L02_lm35_spend_screening_and_case_along_the_lines.py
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

OID = "L20261228-02"
# item, gate, description, options in low -> high order
ITEMS = [("Q2", "Baseline", "spends more with strategic providers", [6, 5, 4, 3, 2, 1]),
         ("Q5", "Access", "share of meeting requests screened out by staff", [1, 2, 3, 4, 5]),
         ("Q17", "Vision", "building the business case is hard", [1, 2, 3, 4, 5])]
LINES = [("D-LEVEL", "level", lc.ORDERED["D-LEVEL"]), ("D-EMPLOYEES", "employees", lc.ORDERED["D-EMPLOYEES"]),
         ("D-REVENUE", "revenue", list(lc.ORDERED["D-REVENUE"])), ("D-CONTACTFREQ", "contact frequency", lc.ORDERED["D-CONTACTFREQ"]),
         ("D-SELLSTO", "sells to (consumers → businesses)", lc.ORDERED["D-SELLSTO"])]
PRED = {("Q2", "D-CONTACTFREQ"): ("P1", +1, "PT18"), ("Q5", "D-LEVEL"): ("P2", +1, "PT10; PT13"), ("Q17", "D-LEVEL"): ("P3", -1, "PT43")}


def main():
    gp, coh = lc.gate_profile(), lc.cohorts()
    models, grows = [], []
    for it, gate, desc, opts in ITEMS:
        for dim, lname, order in LINES:
            gs = [g for g in order if lc.usable(g, coh)]
            T = np.array([[lc.counts(gp, it, g, lc.base_n(gp, it, g), options=[o])[0] for o in opts] for g in gs], float)
            x = np.arange(1, len(gs) + 1, dtype=float)
            f = lc.po_fit(T, x)
            for k, g in enumerate(gs):
                grows.append({"item": it, "gate": gate, "line": lname, "cohort": g, "label": lc.tagged(g, coh), "score": k + 1, "n": int(T[k].sum()),
                              **{f"count_opt{o}": int(T[k, j]) for j, o in enumerate(opts)},
                              "share_top_two": round(float(T[k, -2:].sum() / T[k].sum()), 4), "mean_rank": round(float((T[k] * np.arange(1, len(opts) + 1)).sum() / T[k].sum()), 4)})
            pr = PRED.get((it, dim))
            models.append({"item": it, "gate": gate, "description": desc, "line": lname, "dimension": dim, "groups": len(gs),
                           "groups_list": "; ".join(lc.tagged(g, coh) for g in gs), "n": int(T.sum()), "categories_used": int((T.sum(0) > 0).sum()),
                           "beta": round(f["beta"], 4), "se": round(f["se"], 4), "or_per_step": round(math.exp(f["beta"]), 4),
                           "or_lo": round(math.exp(f["beta"] - 1.96 * f["se"]), 4), "or_hi": round(math.exp(f["beta"] + 1.96 * f["se"]), 4),
                           "lr": round(f["lr"], 4), "p_lr": round(f["p_lr"], 5), "deviance": round(f["dev"], 4), "df_dev": f["df_dev"], "p_fit": round(f["p_dev"], 5),
                           "prediction": f"{pr[0]} {'up' if pr[1] > 0 else 'down'} ({pr[2]})" if pr else "", "combo_id": f"IS04:{it}"})
    M = pd.DataFrame(models)
    M["p_bh"] = np.round(lc.bh(M.p_lr.values), 5)

    def verdict(r):
        if not r.prediction:
            return ""
        sign = +1 if "up" in r.prediction else -1
        if np.sign(r.beta) == sign:
            return "held" if r.p_bh < 0.05 else "direction only"
        return "not held"
    M["prediction_result"] = [verdict(r) for r in M.itertuples()]
    lc.write_csv(M, f"{OID}_models.csv")
    lc.write_csv(pd.DataFrame(grows), f"{OID}_groups.csv")

    def lst(m):
        return "; ".join(f"{r.item} {r.line} OR {r.or_per_step:.2f} (p {r.p_lr:.4f}, BH {r.p_bh:.4f})" for r in m.itertuples()) or "none"
    P = M[M.prediction != ""]
    allc = {it: [lc.counts(gp, it, lc.ALL, 319, options=[o])[0] for o in opts] for it, _, _, opts in ITEMS}
    lc.write_summary(OID, [
        ["models", len(M), "3 items × 5 ordered lines; likelihood ratio for the trend; BH across 15"],
        ["beyond_bh", int((M.p_bh < 0.05).sum()), lst(M[M.p_bh < 0.05])],
        ["p_below_05", int((M.p_lr < 0.05).sum()), lst(M[M.p_lr < 0.05])],
        ["predictions", "; ".join(f"{r.prediction}: {r.item} along {r.line} OR {r.or_per_step:.2f} [{r.or_lo:.2f}, {r.or_hi:.2f}] p {r.p_lr:.4f} BH {r.p_bh:.4f} — {r.prediction_result}" for r in P.itertuples()),
         "fixed before results; held = sign matches and BH < 0.05"],
        ["by_item", "; ".join(f"{it}: " + ", ".join(f"{r.line.split(' ')[0]} {r.or_per_step:.2f}" for r in M[M.item == it].itertuples()) for it, _, _, _ in ITEMS),
         "odds ratio per step along each line (> 1 = toward more spend with strategic providers / more screened out / harder case)"],
        ["level", "; ".join(f"{r.item} OR {r.or_per_step:.2f} [{r.or_lo:.2f}, {r.or_hi:.2f}] p {r.p_lr:.4f}" for r in M[M.dimension == 'D-LEVEL'].itertuples()), "Manager < Director < Vice president < C-level"],
        ["contact", "; ".join(f"{r.item} OR {r.or_per_step:.2f} [{r.or_lo:.2f}, {r.or_hi:.2f}] p {r.p_lr:.4f}" for r in M[M.dimension == 'D-CONTACTFREQ'].itertuples()), "quarterly–monthly < monthly–weekly < weekly+"],
        ["size", "; ".join(f"{r.item} {r.line} OR {r.or_per_step:.2f} p {r.p_lr:.4f}" for r in M[M.dimension.isin(['D-EMPLOYEES', 'D-REVENUE'])].itertuples()), "employees and revenue"],
        ["sellsto", "; ".join(f"{r.item} OR {r.or_per_step:.2f} p {r.p_lr:.4f}" for r in M[M.dimension == 'D-SELLSTO'].itertuples()), "consumers → businesses"],
        ["fit_rejected", int((M.p_fit < 0.05).sum()), "; ".join(f"{r.item} {r.line} dev {r.deviance:.1f} on {r.df_dev} (p {r.p_fit:.3f})" for r in M[M.p_fit < 0.05].itertuples()) or "none (linear proportional odds not rejected)"],
        ["all_319", "; ".join(f"{it}: " + " / ".join(str(v) for v in allc[it]) for it, _, _, _ in ITEMS), "counts low → high in the stated order, all respondents"],
        ["directions", f"up {int((M.beta > 0).sum())}; down {int((M.beta < 0).sum())}", "sign of beta across the 15 models"],
    ])

    # ---- visual: forest of odds ratios per step, one row per line, three markers per row (items); predictions flagged
    lc.setup_plot()
    fig, ax = plt.subplots(figsize=(13.5, 7))
    mk = {"Q2": ("o", lc.C1), "Q5": ("s", lc.C3), "Q17": ("D", lc.C2)}
    off = {"Q2": -0.22, "Q5": 0.0, "Q17": 0.22}
    for li, (dim, lname, _) in enumerate(LINES):
        for r in M[M.dimension == dim].itertuples():
            y = li + off[r.item]
            ax.plot([r.or_lo, r.or_hi], [y, y], color=lc.INK, lw=1)
            m, c = mk[r.item]
            ax.scatter(r.or_per_step, y, marker=m, s=70, facecolor=c if r.p_bh < 0.05 else "white", edgecolor=c, lw=1.6, zorder=3)
            tag = f" · {r.prediction.split(' ')[0]} {r.prediction_result}" if r.prediction else ""
            ax.text(max(r.or_hi, r.or_per_step) * 1.03, y, f"{r.item} {r.or_per_step:.2f} · p {r.p_lr:.3f}" + (" · BH<0.05" if r.p_bh < 0.05 else "") + tag, va="center", fontsize=7.4)
    ax.axvline(1, color=lc.MUTED, lw=0.8, ls="--")
    ax.set_yticks(range(len(LINES)))
    ax.set_yticklabels([f"{l} ({len([g for g in o if lc.usable(g, coh)])} groups)" for _, l, o in LINES], fontsize=8.5)
    ax.set_ylim(len(LINES) - 0.5, -0.6)
    ax.set_xscale("log")
    tk = [0.4, 0.5, 0.7, 1.0, 1.4, 2.0, 2.8]
    ax.xaxis.set_major_locator(matplotlib.ticker.FixedLocator(tk))
    ax.xaxis.set_minor_locator(matplotlib.ticker.NullLocator())
    ax.set_xticklabels([f"{v:g}" for v in tk])
    ax.set_xlabel("odds ratio per step along the line (proportional odds, 95% CI; > 1 = answers shift up the stated order; log scale)")
    hd = [plt.Line2D([], [], marker=mk[i][0], ls="", markerfacecolor="white", markeredgecolor=mk[i][1], markeredgewidth=1.6, label=f"{i} ({g}): {d}") for i, g, d, _ in ITEMS]
    hd.append(plt.Line2D([], [], marker="o", ls="", markerfacecolor=lc.MUTED, markeredgecolor=lc.MUTED, label="filled = beyond BH across 15"))
    ax.legend(handles=hd, fontsize=7.6, frameon=False, loc="lower left", bbox_to_anchor=(0, -0.34), ncol=2)
    ax.set_title("Translated to Baseline, Access and Vision: along the vendor's ordered segment lines, does spend with strategic providers, screening, or the difficulty of the case shift?",
                 loc="left", fontsize=10)
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    lc.footer(fig, f"{OID} · LM35 proportional-odds model for grouped ordinal counts (McCullagh 1980), used again unchanged · engine-valid IS04:Q2, IS04:Q5, IS04:Q17 · "
              "orientation stated in the script (INFERRED) · predictions P1–P3 fixed before results · counts reconstructed round(share × base) · one item and one non-overlapping "
              "line per model (R01, R06) · groups n >= 25 (R05) · groups, not people (R07)", y=0.01)
    lc.save(fig, f"{OID}_shift.svg")
    print(open(lc.OUT / f"{OID}_summary.csv").read())


if __name__ == "__main__":
    main()
