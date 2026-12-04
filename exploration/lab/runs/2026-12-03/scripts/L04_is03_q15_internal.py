#!/usr/bin/env python3
"""L20261203-04 — IS03 two-proportion test between groups, on Q15_5 (Vision): 'I struggled to get others on board
internally' as a reason a decision-maker pulled back from a purchase.

Combination: IS03:Q15_5 (valid.csv, valid_with_condition: R06 non-overlapping groups; R05 n >= 25).
Operation: TRANSLATION along role level. The vendor's term for this moment is 'champion; internal advocate;
multithreading' (lexicon L17); its gap is 'the decision-maker selling internally on the vendor's behalf'. The test moves
along the level line from the top (C-level) to the manager tier and asks whether the internal struggle changes.
One pre-specified test: C-level vs Manager (combined level dimension D-LEVEL; both n >= 25). Other levels are shown with
Wilson 95% intervals (Wilson 1927) and not tested. Difference interval: Newcombe (1998) hybrid score method.
Counts are reconstructed as round(share × n). Expected counts checked (R15: every expected cell >= 5).
Usage: python3 -I exploration/lab/runs/2026-12-03/scripts/L04_is03_q15_internal.py
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.stats import norm  # noqa: E402

OID = "L20261203-04"
ITEM = "Q15_5"
LEVELS = ["C-LEVEL-C-LEVEL", "C-LEVEL-VICE-PRESIDENT", "C-LEVEL-DIRECTOR", "C-LEVEL-MANAGER"]
TEST = ("C-LEVEL-C-LEVEL", "C-LEVEL-MANAGER")


def wilson(x, n, z=1.959964):
    p = x / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h


def main():
    gp, coh, dims = lc.gate_profile(), lc.cohorts(), lc.dimensions()
    s = gp[gp["item"] == ITEM].set_index("cohort").share_f
    rows, cnt = [], {}
    for c in [lc.ALL] + LEVELS:
        n = int(coh.loc[c, "n_i"])
        x = int(round(float(s[c]) * n))
        lo, hi = wilson(x, n)
        cnt[c] = (x, n)
        rows.append({"row": "group", "cohort": c, "group": lc.label(c, coh, dims), "n": n, "x_reconstructed": x, "share": round(float(s[c]), 4),
                     "wilson_low": round(lo, 4), "wilson_high": round(hi, 4), "z": "", "p_two_sided": "", "diff_pts": "", "newcombe_low_pts": "",
                     "newcombe_high_pts": "", "min_expected": ""})
    (x1, n1), (x2, n2) = cnt[TEST[0]], cnt[TEST[1]]
    p1, p2 = x1 / n1, x2 / n2
    pp = (x1 + x2) / (n1 + n2)
    z = (p1 - p2) / math.sqrt(pp * (1 - pp) * (1 / n1 + 1 / n2))
    pv = 2 * (1 - norm.cdf(abs(z)))
    l1, u1 = wilson(x1, n1)
    l2, u2 = wilson(x2, n2)
    d = p1 - p2
    lo = d - math.sqrt((p1 - l1) ** 2 + (u2 - p2) ** 2)
    hi = d + math.sqrt((u1 - p1) ** 2 + (p2 - l2) ** 2)
    exp_min = min(n1 * pp, n1 * (1 - pp), n2 * pp, n2 * (1 - pp))
    rows.append({"row": "test", "cohort": f"{TEST[0]} vs {TEST[1]}", "group": "C-level vs Manager (Level — combined)", "n": n1 + n2,
                 "x_reconstructed": x1 + x2, "share": "", "wilson_low": "", "wilson_high": "", "z": round(z, 3), "p_two_sided": round(pv, 4),
                 "diff_pts": round(d * 100, 1), "newcombe_low_pts": round(lo * 100, 1), "newcombe_high_pts": round(hi * 100, 1),
                 "min_expected": round(exp_min, 2)})
    D = pd.DataFrame(rows)
    lc.write_csv(D, f"{OID}_q15_5_by_level.csv")

    lc.setup_plot()
    G = D[D.row == "group"].reset_index(drop=True)
    T = D[D.row == "test"].iloc[0]
    fig, ax = plt.subplots(figsize=(8.4, 3.8))
    for i, r in G.iterrows():
        y = len(G) - 1 - i
        ax.plot([r.wilson_low * 100, r.wilson_high * 100], [y, y], color=lc.INK, lw=1.4)
        ax.plot(r.share * 100, y, marker="D" if i == 0 else "o", ms=8, color=lc.C2 if i == 0 else lc.C1, mec=lc.INK)
        ax.text(r.wilson_high * 100 + 1, y, f"{r.share:.0%} (n = {r.n})", va="center", fontsize=8.5)
    ax.set_yticks(range(len(G)), list(G.group[::-1]), fontsize=8.5)
    ax.set_xlim(0, 70)

    ax.set_title("Pulling back because of the inside of one's own company — by role level (Q15, Vision)", loc="left", fontsize=11)
    ax.set_xlabel("Share citing 'I struggled to get others on board internally' (Q15_5), % with Wilson 95% interval\n\n"
                  f"Pre-specified test, C-level vs Manager: difference {T.diff_pts:+.1f} pts (95% CI {T.newcombe_low_pts:+.1f} to {T.newcombe_high_pts:+.1f}); "
                  f"z = {T.z:.2f}, p = {T.p_two_sided:.3f}")
    lc.footer(fig, f"{OID} · IS03 two-proportion test; Newcombe (1998) interval; Wilson (1927) · data: 04_analytics_library/outputs/T01/gate_profile.csv · "
              "level groups do not overlap (R06); all n ≥ 25 · group-level only; no respondent is given a level", y=-0.16)
    lc.save(fig, f"{OID}_q15_5_by_level.svg")
    print(OID, D.to_dict("records"))


if __name__ == "__main__":
    main()
