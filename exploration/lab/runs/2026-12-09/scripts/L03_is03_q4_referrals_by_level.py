#!/usr/bin/env python3
"""L20261209-03 — IS03 two-proportion test between groups: translated up the org chart, does the referral that moves a
decision-maker change with their level — and does it change with function?

Question: Q4 'How often do you initiate a meeting after the following types of referrals?' (VERBATIM). L20261209-02 showed, item
against item inside each group, that a superior's referral moves more decision-makers than a subordinate's everywhere except at
C-level. This analysis turns the same answers the other way: item by item, between groups. It was chosen AFTER seeing
L20261209-02, so it is an exploratory follow-up, not a confirmation; every test is corrected for all the others.
Operation: translation along role level (C-level → manager); rotation to function (IT vs business decision-makers).
Tests, fixed for this script: for each Q4 item (1 colleague in the company, 2 colleague outside, 3 subordinate, 4 superior) and the
share answering 'Frequently': C-level vs vice president, director and manager (combined level, D-LEVEL), and IT vs business
(D-FUNCTION) — 16 two-proportion z-tests (pooled SE), Benjamini–Hochberg across all 16 (Benjamini & Hochberg 1995). Newcombe (1998)
hybrid score interval for each difference; Wilson (1927) interval for each share. Expected counts checked (R15: every expected cell >= 5).
Groups do not overlap within a dimension (R06); all n >= 25 (R05). Counts reconstructed as round(share × n) from the group tables.
Combinations (valid.csv, valid_with_condition R06/R05): IS03:Q4_1, IS03:Q4_2, IS03:Q4_3, IS03:Q4_4.
Writes outputs/L20261209-03_tests.csv, outputs/L20261209-03_shares.csv, outputs/L20261209-03_q4_by_level.svg, outputs/L20261209-03_summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-09/scripts/L03_is03_q4_referrals_by_level.py
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.stats import norm  # noqa: E402

OID = "L20261209-03"
ITEMS = ["Q4_1", "Q4_2", "Q4_3", "Q4_4"]
SHORT = {"Q4_1": "colleague in the company", "Q4_2": "colleague outside the company", "Q4_3": "a subordinate", "Q4_4": "a superior"}
LEVELS = ["C-LEVEL-C-LEVEL", "C-LEVEL-VICE-PRESIDENT", "C-LEVEL-DIRECTOR", "C-LEVEL-MANAGER"]
FUNCS = ["C-FUNCTION-ITDM", "C-FUNCTION-BDM"]
PAIRS = [("C-LEVEL-C-LEVEL", o) for o in LEVELS[1:]] + [tuple(FUNCS)]


def newcombe(x1, n1, x2, n2):
    p1, p2 = x1 / n1, x2 / n2
    l1, u1 = lc.wilson(p1, n1)
    l2, u2 = lc.wilson(p2, n2)
    d = p1 - p2
    return d - math.sqrt((p1 - l1) ** 2 + (u2 - p2) ** 2), d + math.sqrt((u1 - p1) ** 2 + (p2 - l2) ** 2)


def main():
    gp, coh, dims = lc.gate_profile(), lc.cohorts(), lc.dimensions()
    cnt, srows = {}, []
    for it in ITEMS:
        for c in [lc.ALL] + LEVELS + FUNCS:
            n = int(coh.loc[c, "n_i"])
            q = gp[(gp["item"] == it) & (gp.cohort == c) & (gp.o == 4.0)]
            p = float(q.share_f.iloc[0])
            x = int(round(p * n))
            lo, hi = lc.wilson(x / n, n)
            cnt[(it, c)] = (x, n)
            srows.append({"item": it, "item_text_VERBATIM": lc.item_text(it), "cohort": c, "group": lc.label(c, coh, dims), "n": n,
                          "share_frequently": round(p, 4), "x_reconstructed": x, "wilson_low": round(lo, 4), "wilson_high": round(hi, 4)})
    S = pd.DataFrame(srows)
    lc.write_csv(S, f"{OID}_shares.csv")
    trows = []
    for it in ITEMS:
        for a, b in PAIRS:
            (x1, n1), (x2, n2) = cnt[(it, a)], cnt[(it, b)]
            pp = (x1 + x2) / (n1 + n2)
            z = (x1 / n1 - x2 / n2) / math.sqrt(pp * (1 - pp) * (1 / n1 + 1 / n2))
            lo, hi = newcombe(x1, n1, x2, n2)
            emin = min(n1 * pp, n1 * (1 - pp), n2 * pp, n2 * (1 - pp))
            trows.append({"combo_id": f"IS03:{it}", "item": it, "group_a": lc.label(a, coh, dims, short=True), "group_b": lc.label(b, coh, dims, short=True),
                          "line": "level (C-level vs other)" if a in LEVELS else "function (IT vs business)",
                          "n_a": n1, "n_b": n2, "share_a": round(x1 / n1, 4), "share_b": round(x2 / n2, 4), "diff_pts": round((x1 / n1 - x2 / n2) * 100, 1),
                          "newcombe_low_pts": round(lo * 100, 1), "newcombe_high_pts": round(hi * 100, 1), "z": round(z, 3),
                          "p_two_sided": float(2 * norm.sf(abs(z))), "min_expected": round(emin, 2), "expected_ok": bool(emin >= 5)})
    T = pd.DataFrame(trows)
    T["p_bh"] = lc.bh(T.p_two_sided.values)
    T["p_two_sided"] = T.p_two_sided.round(6)
    T["p_bh"] = T.p_bh.round(6)
    T["significant_bh_05"] = (T.p_bh < 0.05) & T.expected_ok
    lc.write_csv(T, f"{OID}_tests.csv")

    sig = T[T.significant_bh_05]
    sh = S.set_index(["item", "cohort"])
    lc.write_summary(OID, [
        ["tests", len(T), "4 items × (C-level vs 3 other levels + IT vs business); Benjamini–Hochberg across all"],
        ["expected_ok", int(T.expected_ok.sum()), "tests with every expected count >= 5 (R15)"],
        ["significant_bh", len(sig), "; ".join(f"{r.item} {r.group_a} {r.share_a:.3f} vs {r.group_b} {r.share_b:.3f} (p_BH {r.p_bh:.4f})" for r in sig.itertuples()) or "none"],
        ["smallest_p_bh", f"{T.p_bh.min():.4f}", f"{T.loc[T.p_bh.idxmin(), 'item']}: {T.loc[T.p_bh.idxmin(), 'group_a']} vs {T.loc[T.p_bh.idxmin(), 'group_b']}"],
        ["subordinate_by_level", "; ".join(f"{lc.label(c, coh, dims, short=True)} {sh.loc[('Q4_3', c), 'share_frequently']:.3f}" for c in LEVELS),
         "Q4_3 'Referral from a subordinate', 'Frequently'"],
        ["superior_by_level", "; ".join(f"{lc.label(c, coh, dims, short=True)} {sh.loc[('Q4_4', c), 'share_frequently']:.3f}" for c in LEVELS),
         "Q4_4 'Referral from a superior', 'Frequently'"],
        ["subordinate_clevel_vs_manager", f"{T[(T.item == 'Q4_3') & (T.group_b == 'Manager')].iloc[0].diff_pts:+.1f} pts",
         f"Newcombe 95% {T[(T.item == 'Q4_3') & (T.group_b == 'Manager')].iloc[0].newcombe_low_pts:+.1f} to {T[(T.item == 'Q4_3') & (T.group_b == 'Manager')].iloc[0].newcombe_high_pts:+.1f}; "
         f"p_BH {T[(T.item == 'Q4_3') & (T.group_b == 'Manager')].iloc[0].p_bh:.4f}"],
        ["function_tests", "; ".join(f"{r.item} {r.diff_pts:+.1f} pts (p_BH {r.p_bh:.3f})" for r in T[T.line.str.startswith('function')].itertuples()), "IT minus business"],
    ])

    # ---- visual: four small panels (one per item), level groups with Wilson intervals, function groups below a rule
    lc.setup_plot()
    fig, axes = plt.subplots(1, 4, figsize=(15, 4.6), sharey=True)
    rows = LEVELS + FUNCS
    for ax, it in zip(axes, ITEMS):
        for k, c in enumerate(rows):
            r = sh.loc[(it, c)]
            y = k + (0.6 if c in FUNCS else 0)
            mk = "o" if c in LEVELS else "s"
            ax.plot([r.wilson_low * 100, r.wilson_high * 100], [y, y], color=lc.INK, lw=1.2)
            ax.plot(r.share_frequently * 100, y, mk, color=lc.C1 if c in LEVELS else lc.C3, ms=7, mec=lc.INK)
            ax.text(r.wilson_high * 100 + 1.5, y, f"{r.share_frequently * 100:.0f}%", va="center", fontsize=7.6)
        a = sh.loc[(it, lc.ALL)].share_frequently * 100
        ax.axvline(a, color=lc.MUTED, ls="--", lw=0.8)
        ax.text(a, -0.75, f"all {a:.0f}%", ha="center", fontsize=7, color=lc.MUTED)
        ax.axhline(3.8, color=lc.GRID, lw=0.8)
        ax.set_xlim(0, 85)
        ax.set_title(f"{it} from {SHORT[it]}", loc="left", fontsize=9.2)
        ax.grid(axis="x", color=lc.GRID, lw=0.5)
        hits = T[(T.item == it) & T.significant_bh_05]
        ax.text(0.98, 0.02, ("BH-significant: " + "; ".join(f"{r.group_a} vs {r.group_b}" for r in hits.itertuples())) if len(hits) else "no BH-significant pair",
                transform=ax.transAxes, ha="right", va="bottom", fontsize=6.8, color=lc.INK if len(hits) else lc.MUTED, wrap=True)
    axes[0].set_yticks([0, 1, 2, 3, 4.6, 5.6])
    axes[0].set_yticklabels([f"{lc.label(c, coh, dims, short=True)} (n {int(coh.loc[c, 'n_i'])})" for c in rows], fontsize=8)
    axes[0].set_ylim(6.2, -1.1)
    fig.supxlabel("% who 'Frequently' initiate a meeting after this referral (Wilson 95% interval); dashed line = all 319", fontsize=8.6)
    fig.suptitle(f"Q4 referrals, between groups: {len(sig)} of {len(T)} differences survive Benjamini–Hochberg (exploratory follow-up to L20261209-02)",
                 x=0.01, ha="left", fontsize=10.4)
    lc.footer(fig, f"{OID} · IS03 two-proportion test (pooled z); Newcombe (1998) intervals in the data file; Benjamini & Hochberg (1995) across 16 tests · level groups "
              "(combined) and function groups do not overlap within their dimension (R06); all n >= 25 · groups, not people · counts reconstructed from group shares", y=-0.02)
    fig.tight_layout(rect=(0, 0.04, 1, 0.93))
    lc.save(fig, f"{OID}_q4_by_level.svg")
    print(pd.read_csv(lc.OUT / f"{OID}_summary.csv")[["metric", "value"]].to_string())


if __name__ == "__main__":
    main()
