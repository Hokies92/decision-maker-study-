#!/usr/bin/env python3
"""L20261204-05 — DC01 reasons for not deciding, on Q15 (Vision), rotated across three lines not yet given a verdict.

Question: when an interested decision-maker walks away, does the reason change with how often they meet salespeople,
with company size, or with function (IT vs business)?
Combinations (valid.csv, status valid): DC01:Q15_1 … DC01:Q15_6 (Q15_7 'Other' and Q15_8 'Don't know' shown, not tested).
Operation: ROTATION — the same six reasons seen from three cohort lines: frequency of contact with salespeople (S10),
company employees (S8) and function (S1). None of these lines has a verdict from Scott yet.
Several answers allowed: each reason is its own yes/no share; shares are never summed or treated as a partition (R03).
Test per reason × line: chi-square of homogeneity on a groups × (cited, not cited) table, counts = round(share × n),
groups n >= 25 and non-overlapping (R05, R06), every expected count >= 5 (R15); Benjamini–Hochberg across all
reason × line tests (IS06 logic). Wilson 95% intervals per share. Payne, Bettman & Johnson (1993): recall of one
situation, not a rate of lost decisions.
Usage: python3 -I exploration/lab/runs/2026-12-04/scripts/L05_dc01_q15_rotation.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261204-05"
REASONS = [f"Q15_{i}" for i in range(1, 9)]
TESTED = [f"Q15_{i}" for i in range(1, 7)]
LINES = ["D-CONTACTFREQ", "D-EMPLOYEES", "D-FUNCTION"]
SIDE = {"Q15_1": "another vendor", "Q15_2": "value not made visible", "Q15_3": "inside: risk", "Q15_4": "inside: momentum",
        "Q15_5": "inside: others on board", "Q15_6": "inside: who would carry it out", "Q15_7": "other", "Q15_8": "don't know"}


def share(gp, item, c):
    x = gp[(gp["item"] == item) & (gp.cohort == c)]
    return float(x.share_f.iloc[0]) if len(x) else float("nan")


def main():
    gp, coh, dims, qm = lc.gate_profile(), lc.cohorts(), lc.dimensions(), lc.question_map()
    rows = []
    groups = [lc.ALL] + [c for d in LINES for c in coh.index if coh.loc[c, "dimension_id"] == d]
    for it in REASONS:
        for c in groups:
            n = int(coh.loc[c, "n_i"])
            p = share(gp, it, c)
            lo, hi = lc.wilson(p, n)
            rows.append({"item": it, "reason_VERBATIM": lc.item_text(it, qm), "reading_INFERRED": SIDE[it], "cohort": c,
                         "line": "All" if c == lc.ALL else dims.loc[coh.loc[c, "dimension_id"], "name"], "group": lc.label(c, coh, dims, short=True),
                         "n": n, "usable": n >= lc.MIN_N, "share": round(p, 4), "wilson_lo": round(lo, 4), "wilson_hi": round(hi, 4)})
    S = pd.DataFrame(rows)
    lc.write_csv(S, f"{OID}_q15_shares.csv")

    T = []
    for it in TESTED:
        for d in LINES:
            cs = [c for c in coh.index if coh.loc[c, "dimension_id"] == d and lc.usable(c, coh)]
            tab = []
            for c in cs:
                n = int(coh.loc[c, "n_i"])
                k = round(share(gp, it, c) * n)
                tab.append([k, n - k])
            res = lc.chi_test(tab)
            T.append({"item": it, "line": dims.loc[d, "name"], "groups": len(cs), **{k: (round(v, 4) if isinstance(v, float) else v) for k, v in res.items()}})
    T = pd.DataFrame(T)
    T["detectable_w_80pct_power"] = [round(lc.detectable_w(r.n, r.df), 3) for r in T.itertuples()]
    ok = T.expected_ok
    T["p_bh"] = np.nan
    T.loc[ok, "p_bh"] = lc.bh(T.loc[ok, "p"].values)
    T["p_bh"] = T.p_bh.round(4)
    T["differs_after_bh"] = T.p_bh < 0.05
    lc.write_csv(T, f"{OID}_q15_tests.csv")

    al = S[S.cohort == lc.ALL].set_index("item")
    lc.write_summary(OID, [
        ["tests", len(T), "6 reasons × 3 lines"],
        ["tests_testable", int(T.expected_ok.sum()), "R15"],
        ["tests_differ_after_bh", int(T.differs_after_bh.sum()), "; ".join(f"{r.item} by {r.line}" for r in T[T.differs_after_bh].itertuples())],
        ["smallest_p_bh", T.p_bh.min(), T.loc[T.p_bh.idxmin(), "item"] + " by " + T.loc[T.p_bh.idxmin(), "line"]],
        ["detectable_w_range", f"{T.detectable_w_80pct_power.min():.2f}–{T.detectable_w_80pct_power.max():.2f}", "effect size w (= Cramér's V here) found 80% of the time at alpha 0.05 before correction"],
        ["Q15_1_all", al.loc["Q15_1", "share"], "pursued with a different vendor"],
        ["Q15_2_all", al.loc["Q15_2", "share"], "could not envision how the value would be delivered"],
        ["inside_reasons_range_all", f"{al.loc[['Q15_3','Q15_4','Q15_5','Q15_6'], 'share'].min():.3f}–{al.loc[['Q15_3','Q15_4','Q15_5','Q15_6'], 'share'].max():.3f}", "Q15_3–Q15_6"],
    ])

    # ---- visual: small multiples, one panel per line; each reason a row; groups as markers with Wilson intervals
    lc.setup_plot()
    fig, axes = plt.subplots(1, 3, figsize=(12.4, 5.6), sharey=True)
    marks = ["o", "s", "^", "D", "v"]
    cols = [lc.C1, lc.C2, lc.C3, lc.C4, lc.C5]
    for ax, d in zip(axes, LINES):
        cs = [c for c in coh.index if coh.loc[c, "dimension_id"] == d]
        for j, c in enumerate(cs):
            sub = S[(S.cohort == c) & S["item"].isin(TESTED)].set_index("item").loc[TESTED]
            y = np.arange(len(TESTED)) + (j - (len(cs) - 1) / 2) * 0.18
            ax.errorbar(sub.share * 100, y, xerr=[(sub.share - sub.wilson_lo) * 100, (sub.wilson_hi - sub.share) * 100], fmt=marks[j],
                        color=cols[j], mfc=cols[j] if j % 2 == 0 else "white", ms=5, lw=0.9, capsize=1.5,
                        label=f"{lc.short(coh.loc[c, 'label'], 30)} (n {coh.loc[c, 'n_i']})")
        allv = S[(S.cohort == lc.ALL) & S["item"].isin(TESTED)].set_index("item").loc[TESTED].share * 100
        ax.scatter(allv, np.arange(len(TESTED)), marker="|", s=260, color=lc.INK, zorder=4, label="All respondents")
        for k, it in enumerate(TESTED):
            t = T[(T["item"] == it) & (T.line == dims.loc[d, "name"])].iloc[0]
            ax.text(71, k, ("p(BH) " + f"{t.p_bh:.2f}") if t.expected_ok else "n/t", fontsize=7, va="center", color=lc.INK if t.differs_after_bh else lc.MUTED,
                    fontweight="bold" if t.differs_after_bh else "normal")
        ax.set_xlim(0, 80)
        ax.set_title(dims.loc[d, "name"], loc="left", fontsize=9.5)
        ax.legend(loc="upper center", bbox_to_anchor=(0.45, -0.1), fontsize=7.2, frameon=False, ncol=1)
        ax.set_xlabel("% citing the reason (95% Wilson interval)", fontsize=8)
        ax.grid(axis="x", color=lc.GRID, lw=0.5)
    axes[0].set_yticks(range(len(TESTED)))
    axes[0].set_yticklabels([f"{it} · {lc.short(lc.item_text(it, qm), 40)}" for it in TESTED], fontsize=8)
    axes[0].invert_yaxis()
    nd = int(T.differs_after_bh.sum())
    fig.suptitle(f"Why an interested decision-maker walks away (Q15): {nd} of {len(T)} reason × line tests differ after correction", x=0.01, ha="left", fontsize=10.5)
    lc.footer(fig, f"{OID} · DC01 reasons for not deciding (Payne, Bettman & Johnson 1993); chi-square per reason and line, Benjamini–Hochberg over {len(T)} tests · "
              "data: 04_analytics_library/outputs/T01/gate_profile.csv; counts = round(share × n) · several answers allowed: shares never summed (R03) · "
              "groups n >= 25, non-overlapping within a line (R05, R06); lines overlap each other (R07) · n/t = not testable (R15)", y=-0.2)
    lc.save(fig, f"{OID}_q15_rotation.svg")
    print(T.to_string()); print(al[["share"]].to_string())


if __name__ == "__main__":
    main()
