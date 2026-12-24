#!/usr/bin/env python3
"""L20261223-01 — LM06 Cochran–Armitage trend along company size, revenue and whom the company sells to: as the decision-maker's company
grows (and turns from selling to consumers to selling to businesses), do purchases stall more often because the agreement network widens
(Q15_4), the internal sale fails (Q15_5), the purchase becomes too risky (Q15_3) or nobody is there to carry it out (Q15_6)?

Question (analytical; translation along an ordered line). The vendor's account plan assumes that bigger customers mean bigger buying
committees, more stakeholders to map and more risk to handle (lexicon L18, L17, L21, L19). PT85 (2026-12-22) found these beliefs never
examined by an output supporting an emerging pattern. Read along three ordered company lines, item by item.
Design (stated before results): method candidate LM06 (Cochran 1954; Armitage 1955), used again with its prerequisites unchanged: a
binary share (one several-answer option of Q15) across ordered, non-overlapping groups (R06), each group n >= 25 (R05: revenue bands below
25 shown only); counts reconstructed as round(share × base); trend z (1 df) and departure from trend (k − 2 df); a trend is reported only
when every expected count >= 5 (R15, applied as to a chi-square); BH across all trends run (3 lines × 6 options). Each option's group
comparison is the engine-valid combination IS03:Q15_k (valid_with_condition: R06, R05). Q15_7 (other) and Q15_8 (don't know) are not read.
Options of Q15 are separate yes/no answers of the same people: never added or differenced across options (R01, R03).
No respondent is given a role level or stakeholder type. The study date is not used.
Writes outputs/L20261223-01_trends.csv, _trends.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-23/scripts/L01_lm06_stall_reasons_along_size.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261223-01"
ITEMS = ["Q15_1", "Q15_2", "Q15_3", "Q15_4", "Q15_5", "Q15_6"]
LEX = {"Q15_1": "L24", "Q15_2": "L15", "Q15_3": "L21", "Q15_4": "L18", "Q15_5": "L17", "Q15_6": "L19"}
LINES = {"D-EMPLOYEES": "Company employees", "D-REVENUE": "Company revenue", "D-SELLSTO": "Sells to (consumers → businesses)"}


def main():
    gp, coh, qm = lc.gate_profile(), lc.cohorts(), lc.question_map()
    rows = []
    for d, dname in LINES.items():
        groups = [g for g in lc.ORDERED[d] if lc.usable(g, coh)]
        shown = [g for g in lc.ORDERED[d] if not lc.usable(g, coh)]
        for it in ITEMS:
            n = np.array([int(round(float(gp[(gp["item"] == it) & (gp.cohort == g)].base.iloc[0]))) for g in groups])
            sh = np.array([lc.sel_share(gp, it, g) for g in groups])
            x = np.round(sh * n)
            t = lc.cochran_armitage(x, n)
            rows.append({"line": d, "line_name": dname, "item": it, "lexicon": LEX[it], "item_text_VERBATIM": lc.item_text(it, qm),
                         "groups": "; ".join(groups), "n": "; ".join(str(v) for v in n), "shares": "; ".join(f"{v:.4f}" for v in sh),
                         "first_share": round(float(sh[0]), 4), "last_share": round(float(sh[-1]), 4),
                         "z": round(t["z"], 4), "p_trend": round(t["p_trend"], 6), "chi2_departure": round(t["chi2_departure"], 4),
                         "p_departure": round(t["p_departure"], 6) if t["df_departure"] > 0 else "", "min_expected": round(t["min_expected"], 2),
                         "expected_ok": t["expected_ok"],
                         "shown_only": "; ".join(f"{coh.loc[g, 'label']} (n {coh.loc[g, 'n_i']}) {lc.sel_share(gp, it, g):.2f}" for g in shown),
                         "combo_ref": f"IS03:{it}"})
    T = pd.DataFrame(rows)
    ok = T.expected_ok.values
    adj = iter(np.round(lc.bh(T.loc[ok, "p_trend"].astype(float).values), 6))
    T["p_bh"] = [str(next(adj)) if o else "" for o in ok]
    lc.write_csv(T, f"{OID}_trends.csv")

    run = T[T.expected_ok]
    sig = run[run.p_bh.astype(float) < 0.05]
    raw = run[run.p_trend < 0.05]
    allsh = {it: lc.sel_share(gp, it, lc.ALL) for it in ITEMS}

    def lst(df):
        return "; ".join(f"{r.item} ({r.lexicon}) along {r.line_name.split(' (')[0].lower()} {r.first_share:.2f}→{r.last_share:.2f} z {r.z:+.2f}" for r in df.itertuples()) or "none"
    up = run[run.z > 0]
    lc.write_summary(OID, [
        ["all_319", "; ".join(f"{it} {allsh[it]:.3f}" for it in ITEMS), "share of all 319 selecting each reason (several answers)"],
        ["trends_run", len(run), f"of {len(T)} (R15 expected >= 5); lines: employees 3 bands, revenue 4 bands n >= 25, sells-to 5 bands"],
        ["not_run_r15", len(T) - len(run), "; ".join(f"{r.item} {r.line} (min expected {r.min_expected})" for r in T[~T.expected_ok].itertuples()) or "none"],
        ["p_below_05", len(raw), lst(raw)],
        ["bh_below_05", len(sig), lst(sig)],
        ["rising_with_line", len(up), f"of {len(run)} trends run, direction only (z > 0: share rises along the line)"],
        ["committee_L18", "; ".join(f"{r.line_name.split(' (')[0]}: {r.shares} (z {r.z:+.2f}, p {r.p_trend:.3f})" for r in run[run.item == 'Q15_4'].itertuples()), "Q15_4 by ordered band"],
        ["internal_sale_L17", "; ".join(f"{r.line_name.split(' (')[0]}: {r.shares} (z {r.z:+.2f}, p {r.p_trend:.3f})" for r in run[run.item == 'Q15_5'].itertuples()), "Q15_5 by ordered band"],
        ["risk_L21", "; ".join(f"{r.line_name.split(' (')[0]}: {r.shares} (z {r.z:+.2f}, p {r.p_trend:.3f})" for r in run[run.item == 'Q15_3'].itertuples()), "Q15_3 by ordered band"],
        ["implementation_L19", "; ".join(f"{r.line_name.split(' (')[0]}: {r.shares} (z {r.z:+.2f}, p {r.p_trend:.3f})" for r in run[run.item == 'Q15_6'].itertuples()), "Q15_6 by ordered band"],
        ["departure_below_05", int((pd.to_numeric(run.p_departure, errors="coerce") < 0.05).sum()), "; ".join(f"{r.item} {r.line}" for r in run[pd.to_numeric(run.p_departure, errors='coerce') < 0.05].itertuples()) or "none"],
        ["shown_only", "revenue below $750 million (4 bands, n 8–24)", "shown, never compared (R05)"],
    ])

    # ---- visual: 3 lines × 6 reasons, small multiples; markers + labels (not colour alone)
    lc.setup_plot()
    fig, axes = plt.subplots(3, 6, figsize=(17, 8.6), sharey=True)
    for i, (d, dname) in enumerate(LINES.items()):
        for j, it in enumerate(ITEMS):
            ax = axes[i, j]
            r = T[(T.line == d) & (T.item == it)].iloc[0]
            sh = [float(v) for v in r.shares.split("; ")]
            xs = np.arange(len(sh))
            ax.axhline(allsh[it], color=lc.MUTED, lw=0.8, ls=":")
            ax.plot(xs, sh, color=lc.C1, lw=1.6, marker="o", ms=5)
            for xx, s in zip(xs, sh):
                ax.text(xx, s + 0.025, f"{s:.2f}", ha="center", fontsize=7)
            tag = (f"z {r.z:+.2f}, p {r.p_trend:.3f}" + (f", BH {float(r.p_bh):.3f}" if r.p_bh != "" else "")) if r.expected_ok else "not tested (R15)"
            ax.set_title(("" if i else f"{it} · {LEX[it]}\n{lc.short(r.item_text_VERBATIM, 34)}\n") + tag, fontsize=7.6, loc="left")
            ax.set_xticks(xs)
            lab = [lc.short(coh.loc[g, "label"].replace(" employees", "").replace("$", "$"), 11) for g in r.groups.split("; ")]
            ax.set_xticklabels(lab, rotation=40, ha="right", fontsize=6.5)
            ax.set_ylim(0, 0.62)
            ax.grid(axis="y", color=lc.GRID, lw=0.5)
            if j == 0:
                ax.set_ylabel(f"{dname}\nshare selecting", fontsize=8)
    fig.suptitle("Why purchases stall, along company size, revenue and whom the company sells to (Q15, several answers; dotted line = all 319)",
                 x=0.01, ha="left", fontsize=11)
    fig.tight_layout(rect=(0, 0.03, 1, 0.97))
    lc.footer(fig, f"{OID} · LM06 Cochran–Armitage trend (Cochran 1954; Armitage 1955), BH across trends run · counts = round(share × base) · revenue bands "
              "below n = 25 not drawn (R05) · options are separate yes/no answers, never added or differenced (R01) · groups, not people (R07)", y=0.012)
    lc.save(fig, f"{OID}_trends.svg")
    print(T[["line", "item", "shares", "z", "p_trend", "p_bh", "expected_ok"]].to_string())


if __name__ == "__main__":
    main()
