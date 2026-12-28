#!/usr/bin/env python3
"""L20261227-07 — LM36 incidence-based accumulation and Chao2 richness (new method candidate), on the lab's own evidence: after twenty-four
runs, is the lab still finding new readings of the customer at the rate it started — or has it reached saturation, where new vantages mostly
return readings it already holds?

Why: Scott's purpose asks for many vantages; a pattern counts only when it recurs from another one. Whether more runs keep adding readings,
or mostly re-find old ones, decides what the lab is for next (holistic lane: cross-run pattern search). Translation along the runs.
Design (stated before results): sampling units = the 24 runs 2026-12-03 … 2026-12-26 (P6.S10 and Phase 5 cells left out); evidence cells read
unchanged from inputs/from_2026-12-26/L20261226-10_meta_matrix.csv (checksum in inputs/inputs_manifest.csv). Three 'species' sets, fixed before
results: SUPPORTED — a pattern occurs in a run when the run holds a SUPPORTS cell for it; TOUCHED — any SUPPORTS, ROBUSTNESS or CONTRASTS cell;
CONTRASTED — a CONTRASTS cell. Per set: observed richness, incidence frequencies Q1 (in one run) and Q2 (in two), Chao2 bias-corrected estimate
with its log-normal 95% interval (Chao 1987; Colwell & Coddington 1994), and incidence sample coverage C = 1 − (Q1/U)·[(m−1)Q1 / ((m−1)Q1 +
2Q2)] (Chao & Jost 2012; U = total incidences). Accumulation curves: the runs in their own order and the mean of 999 random orders (seed
20261227). Beside it: new patterns per run (first_seen) and the share of each run's cells that are contrasts, first twelve runs against last
twelve (descriptive).
Rules: a reading about the lab, not about decision-makers; roles and patterns are INFERRED (authored by the lab); no survey share or written
count is combined (R01, R08). No respondent is given a role level or stakeholder type. The study date is not used.
Writes outputs/L20261227-07_runs.csv, _richness.csv, _saturation.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-27/scripts/L07_lm36_has_the_lab_saturated.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261227-07"
META = "exploration/lab/runs/2026-12-27/inputs/from_2026-12-26/L20261226-10_meta_matrix.csv"
PATS = "exploration/lab/runs/2026-12-27/inputs/from_2026-12-26/patterns.csv"
SEED, ORDERS = 20261227, 999
SETS = {"SUPPORTED": ["SUPPORTS"], "TOUCHED": ["SUPPORTS", "ROBUSTNESS", "CONTRASTS"], "CONTRASTED": ["CONTRASTS"]}


def main():
    M = lc.rd(META)
    M = M[M.run.str.startswith("2026-")]
    P = lc.rd(PATS)
    runs = sorted(M.run.unique())
    m = len(runs)
    rng = np.random.default_rng(SEED)
    rich, curves = [], {}
    for name, roles in SETS.items():
        inc = {r: set(M[(M.run == r) & M.role.isin(roles)].pattern_id) for r in runs}
        Q = pd.Series([p for r in runs for p in inc[r]]).value_counts()
        s, q1, q2, est, (lo, hi) = lc.chao2(Q.values, m)
        U = int(Q.sum())
        cov = 1 - (q1 / U) * ((m - 1) * q1 / ((m - 1) * q1 + 2 * q2)) if U else float("nan")
        obs_curve = [len(set().union(*[inc[r] for r in runs[:k + 1]])) for k in range(m)]
        rnd = np.empty((ORDERS, m))
        for o in range(ORDERS):
            order = rng.permutation(m)
            seen = set()
            for k, i in enumerate(order):
                seen |= inc[runs[i]]
                rnd[o, k] = len(seen)
        curves[name] = (obs_curve, rnd.mean(0), np.quantile(rnd, 0.025, axis=0), np.quantile(rnd, 0.975, axis=0))
        last6 = obs_curve[-1] - obs_curve[-7]
        rich.append({"set": name, "roles": "+".join(roles), "runs": m, "observed": s, "Q1": q1, "Q2": q2, "incidences": U, "chao2": round(est, 2),
                     "chao2_lo": round(lo, 2), "chao2_hi": round(hi, 2), "share_of_estimate_observed": round(s / est, 4) if est else float("nan"),
                     "coverage": round(cov, 4), "added_last_6_runs": last6, "mean_runs_per_pattern": round(U / s, 3) if s else float("nan")})
    Rch = pd.DataFrame(rich)
    lc.write_csv(Rch, f"{OID}_richness.csv")
    first = P.set_index("pattern_id").first_seen
    rows = []
    for k, r in enumerate(runs):
        c = M[M.run == r]
        rows.append({"run": r, "cells": len(c), "supports": int((c.role == "SUPPORTS").sum()), "robustness": int((c.role == "ROBUSTNESS").sum()),
                     "contrasts": int((c.role == "CONTRASTS").sum()), "share_contrasts": round((c.role == "CONTRASTS").mean(), 4),
                     "new_patterns": int((first == r).sum()), **{f"cum_{n.lower()}": curves[n][0][k] for n in SETS}})
    Rn = pd.DataFrame(rows)
    lc.write_csv(Rn, f"{OID}_runs.csv")
    h1, h2 = Rn.iloc[:12], Rn.iloc[12:]
    rc = Rch.set_index("set")
    em = P[P.status == "emerging"]
    lc.write_summary(OID, [
        ["runs", m, f"{runs[0]} to {runs[-1]}; cells {len(M)} (P6.S10 and Phase 5 left out)"],
        *[[f"{n.lower()}", f"observed {int(rc.loc[n, 'observed'])}; Chao2 {rc.loc[n, 'chao2']:.1f} [{rc.loc[n, 'chao2_lo']:.1f}, {rc.loc[n, 'chao2_hi']:.1f}]",
           f"Q1 {int(rc.loc[n, 'Q1'])}, Q2 {int(rc.loc[n, 'Q2'])}; coverage {rc.loc[n, 'coverage']:.3f}; observed/estimate {rc.loc[n, 'share_of_estimate_observed']:.2f}; added in the last six runs {int(rc.loc[n, 'added_last_6_runs'])}"] for n in SETS],
        ["new_patterns_halves", f"first twelve runs {int(h1.new_patterns.sum())}; last twelve {int(h2.new_patterns.sum())}", "new patterns by first_seen (2026-12-03 includes the founding set)"],
        ["new_per_run_last6", "; ".join(f"{r.run[5:]} {r.new_patterns}" for r in Rn.tail(6).itertuples()), "new patterns in each of the last six runs"],
        ["contrast_share_halves", f"first twelve {h1.contrasts.sum() / h1.cells.sum():.3f}; last twelve {h2.contrasts.sum() / h2.cells.sum():.3f}", "share of each half's cells that are contrasts"],
        ["supports_per_run_halves", f"first twelve {h1.supports.mean():.1f}; last twelve {h2.supports.mean():.1f}", "mean SUPPORTS cells per run"],
        ["robustness_per_run_halves", f"first twelve {h1.robustness.mean():.1f}; last twelve {h2.robustness.mean():.1f}", "mean ROBUSTNESS cells per run"],
        ["emerging_after_12_26", len(em), "; ".join(em.pattern_id)],
    ])

    # ---- visual: accumulation curves with random-order band and the Chao2 estimate; new patterns per run below
    lc.setup_plot()
    fig, (ax, bx) = plt.subplots(2, 1, figsize=(13, 9), gridspec_kw={"height_ratios": [2.2, 1]}, sharex=True)
    x = np.arange(1, m + 1)
    sty = {"TOUCHED": (lc.C1, "o", "-"), "SUPPORTED": (lc.C2, "s", "--"), "CONTRASTED": (lc.C3, "^", ":")}
    for n, (obs, mean, lo, hi) in curves.items():
        c, mk, ls = sty[n]
        ax.fill_between(x, lo, hi, color=c, alpha=0.12, lw=0)
        ax.plot(x, obs, color=c, marker=mk, ms=4, ls=ls, lw=1.4, label=f"{n.lower()}: observed in run order")
        ax.plot(x, mean, color=c, lw=0.8, ls="-", alpha=0.7)
        r = rc.loc[n]
        ax.errorbar(m + 1.2 + list(SETS).index(n) * 0.5, r.chao2, yerr=[[r.chao2 - r.chao2_lo], [r.chao2_hi - r.chao2]], fmt=mk, color=c, capsize=3, mfc="white")
        ax.text(m + 1.45 + list(SETS).index(n) * 0.5, r.chao2, f"Chao2 {r.chao2:.0f}", fontsize=7.2, va="center")
    ax.set_ylabel("distinct patterns found so far")
    ax.legend(fontsize=8, frameon=False, loc="upper left")
    ax.set_title("Accumulation over runs (shaded: 95% of 999 random run orders; bars at right: Chao2 estimate of the total with 95% interval)", loc="left", fontsize=9)
    bx.bar(x, Rn.new_patterns, color="white", edgecolor=lc.INK, hatch="//")
    for k, v in enumerate(Rn.new_patterns):
        bx.text(k + 1, v + 0.3, str(v), ha="center", fontsize=7)
    bx2 = bx.twinx()
    bx2.plot(x, Rn.share_contrasts, color=lc.C2, marker="D", ms=3.5, lw=1)
    bx2.set_ylabel("share of the run's cells that are contrasts (◆)", fontsize=8)
    bx2.spines["right"].set_visible(True)
    bx.set_ylabel("new patterns (bars)")
    bx.set_xticks(x)
    bx.set_xticklabels([r[5:] for r in runs], rotation=60, fontsize=7.5)
    bx.set_xlabel("run (2026-MM-DD)")
    fig.suptitle("Has the lab saturated? Distinct readings found as runs accumulate, against an estimate of how many the same vantages would eventually find",
                 x=0.01, ha="left", fontsize=11.5)
    fig.tight_layout(rect=(0, 0.04, 1, 0.95))
    lc.footer(fig, f"{OID} · LM36 incidence-based accumulation and Chao2 (Chao 1987; Colwell & Coddington 1994; Chao & Jost 2012), new method candidate · runs as sampling units, "
              "patterns as species · cells read unchanged from the 2026-12-26 meta-matrix · a reading about the lab, not about decision-makers · patterns INFERRED", y=0.01)
    lc.save(fig, f"{OID}_saturation.svg")
    print(open(lc.OUT / f"{OID}_summary.csv").read())


if __name__ == "__main__":
    main()
