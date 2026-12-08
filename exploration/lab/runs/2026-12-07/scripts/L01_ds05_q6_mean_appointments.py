#!/usr/bin/env python3
"""L20261207-01 — DS05 mean score: how many vendor appointments does 'the average decision-maker' accept in a week, and how
much does that average say about the typical one?

Method: DS05 mean score (Stevens 1946; Jamieson 2004). valid.csv passes DS05 only on Q6, the one count question in the
instrument (scale SC-APPTS-OBSERVED, values 0–80 as written). Identity operation: the vendor's habit of planning on an
average customer, taken at its word — then rotated across every non-overlapping dimension.
Counts per value are reconstructed as round(share × n) from 04_analytics_library/outputs/T01/gate_profile.csv. For each group
(n >= 25, R05): mean, standard deviation, 95% interval for the mean (percentile bootstrap, 10,000 resamples of the group's own
reconstructed answers, fixed seed — the distribution is skewed, so no normal interval), median, the mean without the single
largest answer (robustness: one decision-maker wrote 80), and the share accepting none or one. Groups are described side by
side, not tested against each other (no test method run here). No respondent is given a role level or stakeholder type.
Writes outputs/L20261207-01_q6_means.csv, outputs/L20261207-01_q6_distribution.csv, outputs/L20261207-01_q6_means.svg and
outputs/L20261207-01_summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-07/scripts/L01_ds05_q6_mean_appointments.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261207-01"
B = 10000


def values_for(gp, cid, n):
    q = gp[(gp["item"] == "Q6") & (gp.cohort == cid)].dropna(subset=["o"]).sort_values("o")
    vals = q.option_label.astype(float).to_numpy()
    cnt = np.array([int(round(float(s) * n)) for s in q.share_f])
    return vals, cnt, q


def main():
    gp, coh, dims = lc.gate_profile(), lc.cohorts(), lc.dimensions()
    rng = np.random.default_rng(20261207)
    groups = [lc.ALL] + [c for d in lc.exclusive_dims() for c in coh.index[coh.dimension_id == d]]
    rows, dist = [], []
    for cid in groups:
        n = int(coh.loc[cid, "n_i"])
        vals, cnt, q = values_for(gp, cid, n)
        if not len(q):
            continue
        for v, c, s in zip(vals, cnt, q.share_f):
            dist.append({"cohort": cid, "group": lc.label(cid, coh, dims), "dimension": coh.loc[cid, "dimension_id"], "n": n, "value": int(v),
                         "share": float(s), "count_reconstructed": int(c)})
        x = np.repeat(vals, cnt)
        rec = {"cohort": cid, "group": lc.label(cid, coh, dims, short=True), "dimension": coh.loc[cid, "dimension_id"],
               "dimension_name": "All respondents" if cid == lc.ALL else dims.loc[coh.loc[cid, "dimension_id"], "name"], "n": n,
               "n_reconstructed": int(cnt.sum()), "usable": n >= lc.MIN_N}
        if n >= lc.MIN_N and len(x):
            bs = rng.choice(x, size=(B, len(x)), replace=True).mean(axis=1)
            top = x.max()
            x_wo = np.delete(x, np.argmax(x))
            rec.update({"mean": x.mean(), "sd": x.std(ddof=1), "boot_lo": float(np.percentile(bs, 2.5)), "boot_hi": float(np.percentile(bs, 97.5)),
                        "median": float(np.median(x)), "max": float(top), "mean_without_largest": x_wo.mean(),
                        "share_0_or_1": float((x <= 1).mean()), "share_5_plus": float((x >= 5).mean())})
        rows.append(rec)
    M = pd.DataFrame(rows)
    D = pd.DataFrame(dist)
    for c in ["mean", "sd", "boot_lo", "boot_hi", "mean_without_largest", "share_0_or_1", "share_5_plus"]:
        M[c] = M[c].round(4)
    lc.write_csv(M, f"{OID}_q6_means.csv")
    lc.write_csv(D, f"{OID}_q6_distribution.csv")

    a = M[M.cohort == lc.ALL].iloc[0]
    u = M[(M.cohort != lc.ALL) & M.usable]
    hi, lo = u.loc[u["mean"].idxmax()], u.loc[u["mean"].idxmin()]
    mo = D[D.cohort == lc.ALL].sort_values("share").iloc[-1]
    lvl = u[u.dimension == "D-LEVEL"].set_index("group")
    lc.write_summary(OID, [
        ["all_mean", a["mean"], f"95% bootstrap interval {a.boot_lo:.2f}–{a.boot_hi:.2f}; n {a.n} (reconstructed {a.n_reconstructed})"],
        ["all_median", a["median"], "half accept this many or fewer"],
        ["all_mode", int(mo.value), f"share {mo.share:.4f}"],
        ["all_mean_without_largest", a.mean_without_largest, f"largest single answer {int(a['max'])} appointments a week"],
        ["all_share_0_or_1", a.share_0_or_1, "accept none or one a week"],
        ["all_share_5_plus", a.share_5_plus, "accept five or more a week"],
        ["groups_usable", len(u), "n >= 25, every non-overlapping tabulated dimension"],
        ["groups_median_1_or_2", int(u["median"].isin([1, 2]).sum()), f"of {len(u)}"],
        ["groups_mean_above_median", int((u["mean"] > u["median"]).sum()), f"of {len(u)}"],
        ["groups_interval_note", "", "a group's interval is set against the all-respondent mean it is part of: description, not a test"],
        ["highest_mean", hi["mean"], f"{hi.group} ({hi.dimension_name}), interval {hi.boot_lo:.2f}–{hi.boot_hi:.2f}, median {hi['median']:g}"],
        ["lowest_mean", lo["mean"], f"{lo.group} ({lo.dimension_name}), interval {lo.boot_lo:.2f}–{lo.boot_hi:.2f}, median {lo['median']:g}"],
        ["level_means", "; ".join(f"{g} {lvl.loc[g, 'mean']:.2f}" for g in ["Manager", "Director", "Vice president", "C-level"]),
         "; ".join(f"{g} {lvl.loc[g, 'boot_lo']:.2f}–{lvl.loc[g, 'boot_hi']:.2f}" for g in ["Manager", "Director", "Vice president", "C-level"])],
        ["groups_interval_excludes_all_mean", int(((u.boot_lo > a["mean"]) | (u.boot_hi < a["mean"])).sum()),
         "; ".join(f"{r.group} ({r.dimension_name})" for r in u[(u.boot_lo > a["mean"]) | (u.boot_hi < a["mean"])].itertuples()) or "none"],
    ])

    # ---- visual: one row per usable group, bootstrap interval, mean (filled) and median (open), grouped by dimension
    lc.setup_plot()
    order = [lc.ALL] + [c for d in lc.exclusive_dims() for c in coh.index[coh.dimension_id == d] if c in set(u.cohort)]
    P = M.set_index("cohort").loc[order].reset_index()
    fig, ax = plt.subplots(figsize=(10, 0.27 * len(P) + 1.6))
    y = np.arange(len(P))
    ax.hlines(y, P.boot_lo, P.boot_hi, color=lc.C1, lw=2)
    ax.plot(P["mean"], y, "o", color=lc.C1, ms=6, label="mean (95% bootstrap interval)")
    ax.plot(P["median"], y, "D", mfc="white", mec=lc.C2, ms=6, mew=1.5, label="median")
    ax.axvline(a["mean"], color=lc.INK, lw=0.8, ls="--")
    ax.text(a["mean"], -1.1, f"all: mean {a['mean']:.2f}", ha="center", fontsize=8)
    ax.set_yticks(y)
    ax.set_yticklabels([f"{r.group} (n {r.n})" if r.cohort != lc.ALL else f"All respondents (n {r.n})" for r in P.itertuples()], fontsize=7.6)
    xmax = float(P.boot_hi.max()) + 0.4
    prev = None
    for yi, r in zip(y, P.itertuples()):
        if r.dimension != prev and r.cohort != lc.ALL:
            ax.axhline(yi - 0.5, color=lc.GRID, lw=0.8)
            ax.text(xmax - 0.05, yi - 0.25, r.dimension_name, fontsize=7, color=lc.MUTED, ha="right", va="center")
        prev = r.dimension
    ax.set_ylim(len(P) - 0.4, -1.6)
    ax.set_xlim(0, xmax)
    ax.set_xlabel("Vendor sales appointments accepted in a typical week (Q6)")
    ax.legend(loc="lower right", fontsize=8, frameon=True)
    ax.set_title(f"'The average decision-maker' accepts {a['mean']:.1f} appointments a week; the typical one accepts {a['median']:g} "
                 f"({a.share_0_or_1 * 100:.0f}% accept none or one)", loc="left", fontsize=10)
    lc.footer(fig, f"{OID} · DS05 mean (Stevens 1946; Jamieson 2004) on Q6 'In a typical week, how many vendor sales person appointments do you accept?' (VERBATIM) · "
              "counts reconstructed as round(share × n) from T01 gate_profile · interval: percentile bootstrap, 10,000 resamples · groups n >= 25 of every "
              f"non-overlapping dimension, described side by side, not tested · one answer of {int(a['max'])} lifts the all-respondent mean to "
              f"{a['mean']:.2f} (without it {a.mean_without_largest:.2f})")
    lc.save(fig, f"{OID}_q6_means.svg")
    print(M[["group", "n", "mean", "boot_lo", "boot_hi", "median", "share_0_or_1"]].to_string())


if __name__ == "__main__":
    main()
