#!/usr/bin/env python3
"""L20261222-01 — LM11 ordinal consensus (Tastle & Wierman 2007) along contact frequency: do decision-makers who meet salespeople
weekly answer from the ends of the scale on every ordinal question, or only on vendor material and the vendor who built the path?

Question (analytical; lead named on 2026-12-21: PT81 rests on one descriptive step (Q16) and one map axis (Q12)). Rotated onto every
ordinal item asked of all 319, Baseline to Case: is the weekly group less of one mind (lower consensus, more weight at the ends) than
those who meet salespeople quarterly to monthly — item by item?
Method: LM11 (method candidate, exploration/lab/method_candidates.csv; used again with its prerequisites unchanged). Consensus
Cns = 1 + sum p_i log2(1 - |X_i - mu| / d) on the substantive options only (01_instrument_reconstruction/response_scales.csv,
n_substantive; non-substantive options dropped and the rest renormalised). Items: every field the data register marks ordinal, answer
format one or grid, base 319, gate Baseline to Case, kind item (Q19_4, the quality-control item, excluded). Groups: the three contact
frequency groups (D-CONTACTFREQ, non-overlapping, all n >= 25; R05, R06). Statistic fixed before results: delta = Cns(weekly) -
Cns(quarterly to monthly), within one item only (R01). Null: both groups redrawn from their pooled distribution at their own n
(multinomial, 2,000 draws, seed 20261222); two-sided p = share of null |delta| >= observed |delta|; Benjamini–Hochberg across items.
Beside it (descriptive): the share at the two end categories in each group, and the sign of delta across items.
Data: 04_analytics_library/outputs/T01/gate_profile.csv; 06_visualization/inventory/data_register.csv. Groups, not people (R07);
no role level or stakeholder type on any respondent.
Writes outputs/L20261222-01_consensus.csv, _consensus.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-22/scripts/L01_lm11_consensus_along_contact.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261222-01"
SEED = 20261222
GATES = ["Baseline", "Access", "Agree", "Vision", "Case"]
LOW, MID, WEEK = lc.ORDERED["D-CONTACTFREQ"]
DRAWS = 2000


def key(s):
    return s.str.replace(r"(\d+)", lambda m: m.group(1).zfill(3), regex=True)


def main():
    rng = np.random.default_rng(SEED)
    gp, coh = lc.gate_profile(), lc.cohorts()
    reg = lc.rd("06_visualization/inventory/data_register.csv")
    f = reg[(reg.level == "ordinal") & (reg.kind == "item") & (reg.base_all == "319") & reg.gate.isin(GATES)
            & reg.answer_format.isin(["one", "grid"]) & (reg.field != "Q19_4")].copy()
    f["go"] = f.gate.map({g: i for i, g in enumerate(GATES)})
    f = f.sort_values(["go", "field"], key=lambda s: s if s.name == "go" else key(s))
    n = {g: int(coh.loc[g, "n_i"]) for g in (LOW, MID, WEEK)}
    rows = []
    for r in f.itertuples():
        P = {g: lc.substantive(gp, r.field, g)[0] for g in (LOW, MID, WEEK, lc.ALL)}
        labels = lc.substantive(gp, r.field, lc.ALL)[1]
        c = {g: lc.tastle_wierman(P[g]) for g in P}
        delta = c[WEEK] - c[LOW]
        pool = (P[LOW] * n[LOW] + P[WEEK] * n[WEEK]) / (n[LOW] + n[WEEK])
        null = np.array([lc.tastle_wierman(rng.multinomial(n[WEEK], pool)) - lc.tastle_wierman(rng.multinomial(n[LOW], pool)) for _ in range(DRAWS)])
        p = float((np.abs(null) >= abs(delta) - 1e-12).mean())
        ends = {g: float(P[g][0] + P[g][-1]) for g in P}
        rows.append({"item": r.field, "gate": r.gate, "scale_id": r.scale_id, "categories": len(labels), "item_text_VERBATIM": lc.item_text(r.field),
                     "categories_VERBATIM": " | ".join(labels), "combo_ref": f"IS04:{r.field}",
                     "cns_all": round(c[lc.ALL], 4), "cns_quarterly_monthly": round(c[LOW], 4), "cns_monthly_weekly": round(c[MID], 4),
                     "cns_weekly": round(c[WEEK], 4), "delta_weekly_minus_low": round(delta, 4), "null_low": round(float(np.percentile(null, 2.5)), 4),
                     "null_high": round(float(np.percentile(null, 97.5)), 4), "p_two_sided": round(p, 4),
                     "ends_quarterly_monthly": round(ends[LOW], 4), "ends_weekly": round(ends[WEEK], 4), "ends_all": round(ends[lc.ALL], 4),
                     "n_low": n[LOW], "n_mid": n[MID], "n_weekly": n[WEEK]})
    D = pd.DataFrame(rows)
    D["p_bh"] = np.round(lc.bh(D.p_two_sided.values), 4)
    D["monotone_down"] = (D.cns_quarterly_monthly > D.cns_monthly_weekly) & (D.cns_monthly_weekly > D.cns_weekly)
    lc.write_csv(D, f"{OID}_consensus.csv")

    lower = D[D.delta_weekly_minus_low < 0]
    sig = D[D.p_bh < 0.05]
    raw = D[D.p_two_sided < 0.05]
    by_q = D.assign(q=D["item"].str.split("_").str[0]).groupby("q", sort=False).delta_weekly_minus_low.agg(lambda s: f"{(s < 0).sum()}/{len(s)}")
    more_ends = D[D.ends_weekly > D.ends_quarterly_monthly]
    lc.write_summary(OID, [
        ["items", len(D), "ordinal items asked of all 319 (one-answer and grid), Baseline to Case (Q19_4 excluded)"],
        ["groups", f"quarterly to monthly {n[LOW]}; monthly to weekly {n[MID]}; weekly {n[WEEK]}", "D-CONTACTFREQ, non-overlapping"],
        ["weekly_less_consensus", len(lower), f"items of {len(D)} where the weekly group is less of one mind than the quarterly-to-monthly group (direction only)"],
        ["monotone_down", int(D.monotone_down.sum()), "items where consensus falls at each step of contact frequency (direction only)"],
        ["weekly_more_at_ends", len(more_ends), f"items of {len(D)} where the weekly group puts more weight on the two end categories"],
        ["p_below_05", "; ".join(f"{r.item} {r.delta_weekly_minus_low:+.3f} (p {r.p_two_sided:.3f})" for r in raw.itertuples()) or "none", "before correction"],
        ["bh_below_05", len(sig), "; ".join(f"{r.item} {r.delta_weekly_minus_low:+.3f} (BH {r.p_bh:.3f})" for r in sig.itertuples()) or "none"],
        ["expected_by_chance", f"{len(D) * 0.05:.1f}", "items expected below p 0.05 by chance alone"],
        ["by_question", "; ".join(f"{k} {v}" for k, v in by_q.items()), "weekly lower / items in the question"],
        ["median_delta", f"{D.delta_weekly_minus_low.median():+.4f}", "consensus points, across items (direction only)"],
        ["largest_drops", "; ".join(f"{r.item} {r.cns_quarterly_monthly:.2f}→{r.cns_weekly:.2f}" for r in D.nsmallest(5, 'delta_weekly_minus_low').itertuples()), "quarterly-to-monthly → weekly"],
        ["largest_rises", "; ".join(f"{r.item} {r.cns_quarterly_monthly:.2f}→{r.cns_weekly:.2f}" for r in D.nlargest(3, 'delta_weekly_minus_low').itertuples()), "quarterly-to-monthly → weekly"],
    ])

    # ---- visual: one row per item, three consensus markers (one per contact group) on a shared axis, null band around the low group
    lc.setup_plot()
    fig, ax = plt.subplots(figsize=(12, 15))
    y = np.arange(len(D))
    for i, r in enumerate(D.itertuples()):
        ax.plot([r.cns_quarterly_monthly + r.null_low, r.cns_quarterly_monthly + r.null_high], [i, i], color=lc.GRID, lw=6, solid_capstyle="butt", zorder=1)
        ax.plot([r.cns_quarterly_monthly, r.cns_weekly], [i, i], color=lc.INK, lw=0.8, zorder=2)
        ax.plot(r.cns_quarterly_monthly, i, "o", color="white", mec=lc.INK, ms=6.5, zorder=3)
        ax.plot(r.cns_monthly_weekly, i, "s", color=lc.C6, mec=lc.INK, ms=5, zorder=3)
        ax.plot(r.cns_weekly, i, "D", color=lc.C2, mec=lc.INK, ms=6, zorder=4)
        tag = " *" if r.p_bh < 0.05 else (" ·" if r.p_two_sided < 0.05 else "")
        ax.text(1.005, i, f"{r.delta_weekly_minus_low:+.2f}{tag}", va="center", fontsize=7)
    prev = None
    for i, r in enumerate(D.itertuples()):
        if r.gate != prev:
            ax.axhline(i - 0.5, color=lc.GRID, lw=0.8)
            ax.text(0.205, i - 0.1, r.gate.upper(), fontsize=8, fontweight="bold", va="top")
            prev = r.gate
    ax.set_yticks(y)
    ax.set_yticklabels([f"{r.item} {lc.short(r.item_text_VERBATIM, 42)}" for r in D.itertuples()], fontsize=7.2)
    ax.invert_yaxis()
    ax.set_xlim(0.2, 1.08)
    ax.set_xlabel("Consensus (Tastle–Wierman; 1 = one shared answer, 0 = split between the two ends)")
    ax.grid(axis="x", color=lc.GRID, lw=0.5)
    from matplotlib.lines import Line2D
    ax.legend(handles=[Line2D([], [], marker="o", ls="", mfc="white", mec=lc.INK, label=f"Quarterly to monthly (n {n[LOW]})"),
                       Line2D([], [], marker="s", ls="", mfc=lc.C6, mec=lc.INK, label=f"Monthly to weekly (n {n[MID]})"),
                       Line2D([], [], marker="D", ls="", mfc=lc.C2, mec=lc.INK, label=f"Weekly or more (n {n[WEEK]})"),
                       Line2D([], [], color=lc.GRID, lw=6, label="Null band for weekly (95%, pooled redraw)")],
              loc="lower center", bbox_to_anchor=(0.45, 1.0), ncol=2, frameon=False, fontsize=8)
    ax.set_title(f"Does weekly contact with salespeople split decision-makers' answers? Weekly less of one mind on {len(lower)} of {len(D)} items; "
                 f"beyond BH on {len(sig)}\nNumbers at right: consensus weekly minus quarterly-to-monthly (* BH < 0.05; · p < 0.05 before correction)",
                 loc="left", fontsize=9.6, pad=44)
    lc.footer(fig, f"{OID} · LM11 ordinal consensus (Tastle & Wierman 2007; method candidate) · substantive options only · null: both groups redrawn from their pooled "
                   f"distribution at their own n, {DRAWS} draws, seed {SEED}; BH across items · consensus compared within one item only (R01) · marker shapes, not colour "
                   "alone · groups, not people (R07)", y=0.02)
    lc.save(fig, f"{OID}_consensus.svg")
    print(pd.read_csv(lc.OUT / f"{OID}_summary.csv")[["metric", "value"]].to_string())


if __name__ == "__main__":
    main()
