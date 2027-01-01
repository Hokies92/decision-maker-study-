#!/usr/bin/env python3
"""L20261231-07 — LM42 Kaplan–Meier product-limit estimate with the log-rank test (new method candidate), on the lab's own evidence: how many
times can a reading about the customer be looked at again before it meets a limit — and do readings of what decision-makers wrote survive
longer than readings of what they ticked?

Why this vantage (holistic, cross-run): every earlier run counted how often a pattern is supported. A reading that is never contradicted may
be true, or may never have been looked at from a vantage that could contradict it (PT59: the vendor's own vantage never finds a limit; PT105:
the lab re-reads rather than finds again). Survival analysis turns the meta-matrix into exposure and events: each further cell on a pattern is
a look; the first CONTRASTS cell is the event; patterns never contrasted by 2026-12-30 are censored.
Design (stated before results): the 2026-12-30 meta-matrix (inputs/from_2026-12-30/, checksummed), every pattern except the withdrawn one.
Cells ordered by run, then output id (earlier non-dated cells — P6.S10, Phase 5 — first). Time = number of looks (cells that are not
contrasts) before the first contrast; censored at the pattern's total looks. Second clock (stated before results): days from the pattern's
first cell to its first contrast, censored at 2026-12-30. Written-only pattern (rule fixed before results): every supporting cell reads Q21–Q25
only. Kaplan–Meier by group; log-rank (Mantel–Cox) between written-only and structured patterns.
Prediction (fixed before results, today): P1 structured patterns meet a contrast after fewer looks than written-only ones (log-rank p < 0.05
with the structured curve below). Patterns share cells and questions, so the log-rank p is approximate (units are not independent) —
reported, not used for any pattern's status.
Rules: reads only the lab's committed evidence; statements about patterns stay INFERRED; nothing here changes a pattern's status (the LM04
rule is unchanged). No respondent is given a role level or stakeholder type. The study date is not used.
Writes outputs/L20261231-07_patterns.csv, _km.csv, _survival.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-31/scripts/L07_lm42_how_long_a_reading_survives.py
"""
import re
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.stats import chi2  # noqa: E402

OID = "L20261231-07"
INP = "exploration/lab/runs/2026-12-31/inputs/from_2026-12-30/"
END = date(2026, 12, 30)
PRE = {"P6.S10": 0, "Phase 5": 0}


def as_date(s):
    return date.fromisoformat(s) if re.match(r"^\d{4}-\d{2}-\d{2}$", s) else date(2026, 12, 3)


def written_cell(q):
    nums = [int(x) for x in re.findall(r"Q(\d+)", q)]
    return bool(nums) and all(21 <= x <= 25 for x in nums)


def km(times, events):
    t = np.asarray(times, float)
    e = np.asarray(events, bool)
    out, s = [], 1.0
    for u in np.unique(t):
        at_risk = int((t >= u).sum())
        d = int(((t == u) & e).sum())
        if d:
            s *= 1 - d / at_risk
        out.append((u, at_risk, d, s))
    return out


def logrank(t, e, g):
    t, e, g = np.asarray(t, float), np.asarray(e, bool), np.asarray(g, bool)
    O1 = E1 = V = 0.0
    for u in np.unique(t[e]):
        r = t >= u
        n, n1 = r.sum(), (r & g).sum()
        d = ((t == u) & e).sum()
        d1 = ((t == u) & e & g).sum()
        O1 += d1
        E1 += d * n1 / n
        if n > 1:
            V += d * (n1 / n) * (1 - n1 / n) * (n - d) / (n - 1)
    x = (O1 - E1) ** 2 / V if V > 0 else float("nan")
    return O1, E1, x, float(chi2.sf(x, 1)) if V > 0 else float("nan")


def median_surv(curve):
    for u, _, _, s in curve:
        if s <= 0.5:
            return u
    return float("nan")


def main():
    M = lc.rd(INP + "L20261230-10_meta_matrix.csv")
    P = lc.rd(INP + "patterns.csv").set_index("pattern_id")
    M["order_key"] = M.run.map(lambda r: "0000" if r in PRE else r) + "|" + M.output_id
    rows = []
    for pid, m in M.groupby("pattern_id"):
        if (m.role == "WITHDRAWN").any():
            continue
        m = m.sort_values("order_key")
        looks = 0
        first_c = None
        for r in m.itertuples():
            if r.role == "CONTRASTS":
                first_c = r
                break
            looks += 1
        total_looks = int((m.role != "CONTRASTS").sum())
        sup = m[m.role == "SUPPORTS"]
        written = len(sup) > 0 and all(written_cell(q) for q in sup.questions)
        start = as_date(P.loc[pid, "first_seen"]) if pid in P.index else as_date(m.run.iloc[0])
        if first_c is not None:
            days = (as_date(first_c.run) - start).days
        else:
            days = (END - start).days
        rows.append({"pattern_id": pid, "status_2026_12_30": P.loc[pid, "status"] if pid in P.index else "", "written_only": written, "first_seen": start.isoformat(),
                     "looks_to_event_or_censor": looks if first_c is not None else total_looks, "event": first_c is not None,
                     "first_contrast_output": first_c.output_id if first_c is not None else "", "days_to_event_or_censor": max(days, 0),
                     "total_cells": len(m), "contrasts": int((m.role == "CONTRASTS").sum())})
    D = pd.DataFrame(rows)
    lc.write_csv(D, f"{OID}_patterns.csv")
    kmrows = []
    curves = {}
    for clock in ("looks_to_event_or_censor", "days_to_event_or_censor"):
        for grp, sel in (("all", D.index == D.index), ("structured", ~D.written_only), ("written only", D.written_only)):
            s = D[sel]
            c = km(s[clock], s.event)
            curves[(clock, grp)] = c
            for u, n, d, sv in c:
                kmrows.append({"clock": clock.split("_")[0], "group": grp, "time": int(u), "at_risk": n, "events": d, "survival": round(sv, 4)})
    K = pd.DataFrame(kmrows)
    lc.write_csv(K, f"{OID}_km.csv")
    O1, E1, x, p = logrank(D.looks_to_event_or_censor, D.event, ~D.written_only)
    Od, Ed, xd, pd_ = logrank(D.days_to_event_or_censor, D.event, ~D.written_only)
    ms = median_surv(curves[("looks_to_event_or_censor", "structured")])
    mw = median_surv(curves[("looks_to_event_or_censor", "written only")])
    ma = median_surv(curves[("looks_to_event_or_censor", "all")])
    held = (p < 0.05) and (O1 > E1)
    st, wr = D[~D.written_only], D[D.written_only]
    em = D[D.status_2026_12_30 == "emerging"]
    lc.write_summary(OID, [
        ["patterns", len(D), f"structured {len(st)}; written only {len(wr)} (withdrawn PT06 left out)"],
        ["contrasted", f"{int(D.event.sum())} of {len(D)}", f"structured {int(st.event.sum())} of {len(st)}; written only {int(wr.event.sum())} of {len(wr)}"],
        ["median_looks", f"all {ma:g}; structured {ms:g}; written only {mw:g}", "Kaplan–Meier median number of looks before the first contrast (nan = not reached)"],
        ["logrank_looks", f"structured O {O1:.0f} vs E {E1:.1f}; chi2 {x:.2f}; p {p:.4f}", "Mantel–Cox, structured vs written only, clock = looks (approximate: patterns share cells)"],
        ["logrank_days", f"structured O {Od:.0f} vs E {Ed:.1f}; chi2 {xd:.2f}; p {pd_:.4f}", "second clock, days from first cell (stated before results)"],
        ["p1_structured_sooner", "held" if held else ("direction only" if O1 > E1 else "not held"), f"P1 (fixed today): structured patterns meet a contrast after fewer looks — log-rank p {p:.4f}"],
        ["never_contrasted_many_looks", "; ".join(f"{r.pattern_id} ({r.looks_to_event_or_censor} looks)" for r in D[~D.event].sort_values("looks_to_event_or_censor", ascending=False).head(6).itertuples()), "the most-looked-at patterns still without a contrast"],
        ["emerging_contrasted", f"{int(em.event.sum())} of {len(em)}", "emerging patterns (status on 2026-12-30) that have met at least one contrast"],
        ["survival_at_5_looks", "; ".join(f"{g}: {next((sv for u, _, _, sv in reversed(curves[('looks_to_event_or_censor', g)]) if u <= 5), 1.0):.2f}" for g in ("all", "structured", "written only")), "share still uncontrasted after five looks (Kaplan–Meier)"],
    ])

    # ---- visual: step curves on both clocks, censoring ticks, line styles differ (not colour alone)
    lc.setup_plot()
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.6))
    sty = {"structured": ("-", lc.C1), "written only": ("--", lc.C2), "all": (":", lc.INK)}
    for ax, clock, xl in zip(axes, ("looks_to_event_or_censor", "days_to_event_or_censor"), ("looks (further cells on the pattern) before the first contrast", "days from the pattern's first cell")):
        for grp in ("structured", "written only", "all"):
            c = curves[(clock, grp)]
            xs, ys = [0], [1.0]
            for u, _, _, sv in c:
                xs += [u, u]
                ys += [ys[-1], sv]
            ls, col = sty[grp]
            n = len(D) if grp == "all" else (len(st) if grp == "structured" else len(wr))
            ax.plot(xs, ys, ls=ls, color=col, lw=1.6, label=f"{grp} (n {n})")
            sel = (D.index == D.index) if grp == "all" else (~D.written_only if grp == "structured" else D.written_only)
            cens = D[sel & ~D.event][clock]
            for cv in cens:
                sv = [s for u, _, _, s in c if u <= cv]
                ax.plot([cv], [sv[-1] if sv else 1.0], marker="|", color=col, ms=7)
        ax.set_ylim(0, 1.03)
        ax.set_xlabel(xl)
        ax.grid(color=lc.GRID, lw=0.5)
    axes[0].set_ylabel("share of patterns not yet contrasted")
    axes[0].legend(frameon=False, fontsize=8)
    axes[0].set_title(f"By looks · log-rank p {p:.3f}", loc="left", fontsize=9.5)
    axes[1].set_title(f"By days · log-rank p {pd_:.3f}", loc="left", fontsize=9.5)
    fig.suptitle(f"How long a reading survives: {int(D.event.sum())} of {len(D)} patterns have met a contrast; median looks before the first — structured {ms:g}, written only {mw:g}",
                 x=0.01, ha="left", fontsize=10.5)
    lc.footer(fig, f"{OID} · LM42 Kaplan–Meier product-limit with the Mantel–Cox log-rank (new method candidate) · the lab's meta-matrix through 2026-12-30 (inputs/, checksummed) · "
              "ticks = censored (never contrasted) · patterns share cells, so p is approximate · about the lab's evidence, not about decision-makers · readings INFERRED", y=-0.02)
    lc.save(fig, f"{OID}_survival.svg")


if __name__ == "__main__":
    main()
