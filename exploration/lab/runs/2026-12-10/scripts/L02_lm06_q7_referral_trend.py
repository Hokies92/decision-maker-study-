#!/usr/bin/env python3
"""L20261210-02 — LM06 Cochran–Armitage trend: moving up the org chart (manager → director → vice president → C-level), does
the share of decision-makers who take an appointment because it 'was made through a referral from a trusted colleague'
(Q7_4) rise or fall — and is the change a straight line or a step at the top? Q7_4 is then translated along the other
ordered lines (company size, revenue, contact frequency, who the company sells to), and set beside the other reasons of Q7
along level.

Method: LM06 (method candidate, exploration/lab/method_candidates.csv; Cochran 1954; Armitage 1955): trend chi-square on 1 df
with equally spaced scores, and the departure from trend on k−2 df (Armitage's partition). Counts reconstructed as
round(share × n) from group shares. Groups of one ordered, non-overlapping dimension (R06) with n >= 25 (R05); a test is
reported only when every expected count is >= 5 (R15). All tests of this analysis (Q7_1–Q7_7 along level; Q7_4 along four
more ordered lines) are corrected together (Benjamini–Hochberg). Engine reference: IS03:Q7_4 and BY02:Q7_1 … Q7_8 are valid
(valid.csv) for between-group comparisons of these fields; LM06 has no engine entry (candidate).
Vantage (INFERRED): PT24 rests on Q4 (initiating a meeting after a referral) alone; Q7_4 asks the other way round —
accepting an appointment because of a referral. Different question: shown beside, never differenced (R01).
Writes outputs/L20261210-02_trend_tests.csv, _q7_by_level.csv, _q7_trend.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-10/scripts/L02_lm06_q7_referral_trend.py
"""
import sys
import textwrap
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261210-02"
ITEMS = [f"Q7_{i}" for i in range(1, 8)]
FOCUS = "Q7_4"
LINES = ["D-EMPLOYEES", "D-REVENUE", "D-CONTACTFREQ", "D-SELLSTO"]


def share(gp, item, cid):
    r = gp[(gp["item"] == item) & (gp.cohort == cid)]
    return float(r.share_f.iloc[0])


def main():
    gp = lc.gate_profile()
    coh = lc.cohorts()
    dims = lc.dimensions()
    qm = lc.question_map()
    tests, byl = [], []

    def run(item, dim):
        cids = [c for c in lc.ORDERED[dim] if lc.usable(c, coh)]
        n = np.array([int(coh.loc[c, "n_i"]) for c in cids])
        p = np.array([share(gp, item, c) for c in cids])
        x = np.round(p * n).astype(int)
        t = lc.cochran_armitage(x, n)
        tests.append({"item": item, "item_text_VERBATIM": lc.item_text(item, qm), "dimension": dim, "dimension_name": dims.loc[dim, "name"],
                      "groups_low_to_high": "; ".join(lc.label(c, coh, short=True) for c in cids), "n": "; ".join(map(str, n)),
                      "shares": "; ".join(f"{v:.4f}" for v in p), "counts_reconstructed": "; ".join(map(str, x)), "z_trend": round(t["z"], 4),
                      "chi2_trend": round(t["chi2_trend"], 4), "p_trend": t["p_trend"], "chi2_departure": round(t["chi2_departure"], 4),
                      "df_departure": t["df_departure"], "p_departure": t["p_departure"], "min_expected": round(t["min_expected"], 2),
                      "expected_ok_R15": t["expected_ok"], "groups_dropped_below_25": "; ".join(lc.label(c, coh, short=True) for c in lc.ORDERED[dim] if not lc.usable(c, coh)) or "none",
                      "combo_id": f"IS03:{item}"})
        return cids, n, p

    for it in ITEMS:
        cids, n, p = run(it, "D-LEVEL")
        for c, k, v in zip(cids, n, p):
            byl.append({"item": it, "item_text_VERBATIM": lc.item_text(it, qm), "cohort": c, "level": lc.label(c, coh, short=True), "n": int(k), "share": round(v, 4),
                        "wilson_lo": round(lc.wilson(v, k)[0], 4), "wilson_hi": round(lc.wilson(v, k)[1], 4)})
    for d in LINES:
        run(FOCUS, d)
    T = pd.DataFrame(tests)
    ok = T.expected_ok_R15.values
    T["p_trend_bh"] = np.nan
    T.loc[ok, "p_trend_bh"] = lc.bh(T.loc[ok, "p_trend"].values)
    T["p_departure_bh"] = np.nan
    dep_ok = ok & (T.df_departure > 0)
    T.loc[dep_ok, "p_departure_bh"] = lc.bh(T.loc[dep_ok, "p_departure"].values)
    T["trend_significant_bh"] = T.p_trend_bh < 0.05
    T["departure_significant_bh"] = T.p_departure_bh < 0.05
    lc.write_csv(T, f"{OID}_trend_tests.csv")
    B = pd.DataFrame(byl)
    lc.write_csv(B, f"{OID}_q7_by_level.csv")

    f = T[(T["item"] == FOCUS) & (T.dimension == "D-LEVEL")].iloc[0]
    lev = T[T.dimension == "D-LEVEL"]
    oth = T[(T["item"] == FOCUS) & (T.dimension != "D-LEVEL")]
    fb = B[B["item"] == FOCUS]
    lc.write_summary(OID, [
        ["q7_4_by_level", "; ".join(f"{r.level} {r.share:.3f}" for r in fb.itertuples()), "manager → director → vice president → C-level; share choosing Q7_4"],
        ["q7_4_level_trend", f"z {f.z_trend:.2f}; p {f.p_trend:.4f}; p_BH {f.p_trend_bh:.4f}", f"departure from trend chi2 {f.chi2_departure:.2f} on {f.df_departure} df, p {f.p_departure:.3f}; min expected {f.min_expected}"],
        ["q7_4_c_level_vs_manager", f"{fb.share.iloc[-1]:.3f} vs {fb.share.iloc[0]:.3f}", f"Wilson 95%: C-level {fb.wilson_lo.iloc[-1]:.3f}–{fb.wilson_hi.iloc[-1]:.3f}; manager {fb.wilson_lo.iloc[0]:.3f}–{fb.wilson_hi.iloc[0]:.3f}"],
        ["tests", len(T), f"{int(ok.sum())} with every expected count >= 5 (R15); corrected together (Benjamini–Hochberg)"],
        ["level_trends_significant_bh", int(lev.trend_significant_bh.sum()), "; ".join(f"{r.item} z {r.z_trend:.2f} p_BH {r.p_trend_bh:.4f}" for r in lev[lev.trend_significant_bh].itertuples()) or "none"],
        ["level_trends_all", "; ".join(f"{r.item} z {r.z_trend:+.2f}" for r in lev.itertuples()), "sign = direction up the org chart (+ = more at higher levels)"],
        ["departures_significant_bh", int(T.departure_significant_bh.sum()), "; ".join(f"{r.item} along {r.dimension_name}" for r in T[T.departure_significant_bh].itertuples()) or "none"],
        ["q7_4_other_lines", "; ".join(f"{r.dimension_name}: z {r.z_trend:+.2f}, p_BH {r.p_trend_bh:.3f}" for r in oth.itertuples()), "Q7_4 along the other ordered lines"],
        ["smallest_p_bh", f"{np.nanmin(T.p_trend_bh):.4f}", T.loc[T.p_trend_bh.idxmin(), "item"] + " along " + T.loc[T.p_trend_bh.idxmin(), "dimension_name"]],
    ])

    # ---- visual: Q7 items along level (small multiples, Wilson intervals); focus panel highlighted
    lc.setup_plot()
    fig, axes = plt.subplots(1, len(ITEMS), figsize=(16, 5.2), sharey=True, gridspec_kw={"wspace": 0.25})
    levels = fb.level.tolist()
    for ax, it in zip(axes, ITEMS):
        b = B[B["item"] == it]
        xs = np.arange(len(b))
        foc = it == FOCUS
        ax.errorbar(xs, b.share, yerr=[b.share - b.wilson_lo, b.wilson_hi - b.share], fmt="o-" if foc else "s--", color=lc.C1 if foc else lc.MUTED,
                    ms=6 if foc else 4.5, lw=1.8 if foc else 1, capsize=2, mfc=lc.C1 if foc else "white")
        for xi, v in zip(xs, b.share):
            ax.text(xi, v + 0.035, f"{v * 100:.0f}", ha="center", fontsize=7.5, color=lc.INK)
        t = T[(T["item"] == it) & (T.dimension == "D-LEVEL")].iloc[0]
        star = "trend survives BH" if t.trend_significant_bh else "no trend after BH"
        ax.set_title(f"{'▶ ' if foc else ''}{it}\n" + textwrap.fill(lc.item_text(it, qm), 24) + f"\nz {t.z_trend:+.2f} · {star}", fontsize=7.2, loc="left",
                     fontweight="bold" if foc else "normal")
        ax.set_xticks(xs)
        ax.set_xticklabels([lv.replace("Vice president", "VP") for lv in levels], rotation=45, ha="right", fontsize=7.5)
        ax.grid(axis="y", color=lc.GRID, lw=0.6)
        ax.set_ylim(0, 0.95)
    axes[0].set_ylabel("Share choosing the reason (Wilson 95%)")
    fig.suptitle("Q7 'For what reasons do you to take an appointment?' (VERBATIM) — each reason from manager to C-level", x=0.01, ha="left", fontsize=10.5, y=1.16)
    lc.footer(fig, f"{OID} · LM06 Cochran–Armitage trend with Armitage's partition (method candidate) · data outputs/{OID}_trend_tests.csv, outputs/{OID}_q7_by_level.csv · counts "
              f"reconstructed as round(share × n); {len(T)} tests corrected together (Benjamini–Hochberg); every expected count >= 5 (R15) · several answers: shares do not add to 100% · "
              "groups, not people · numbers on points are percentages · readings INFERRED")
    lc.save(fig, f"{OID}_q7_trend.svg")
    print(T[["item", "dimension", "shares", "z_trend", "p_trend_bh", "p_departure", "expected_ok_R15"]].to_string())


if __name__ == "__main__":
    main()
