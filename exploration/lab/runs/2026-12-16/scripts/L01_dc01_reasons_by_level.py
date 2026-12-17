#!/usr/bin/env python3
"""L20261216-01 — DC01 reasons (Q7, Access) by role level, read beside the purchase limit (Q20, Case) by role level — never joined.

Lead named on 2026-12-15 (PT49 beside PT42): taking part in decisions is spread down the org chart, but the authority to buy without a limit
gathers at the top. Rotated to Access: do the decision-makers who can buy alone take meetings for different reasons — their own need
(already looking, a business or IT problem) rather than the vendor's approach (a referral, a compelling conversation, timing, a past meeting)?

Method: DC01 share per reason (Payne, Bettman & Johnson 1993), each reason tested between levels with IS03 two-proportion tests
(Agresti 2013, §2.4; Wilson 1927 intervals) and Benjamini–Hochberg across all tests; within one level dimension at a time (R06);
groups n >= 25 (R05); IS03 tests reported only when every expected count >= 5 (R15). 'Other (Please specify)' (Q7_8) shown, not tested.
Q20 'No purchase limit' among substantive answers ('Dont know/Not applicable' excluded) by level, Wilson intervals, on its own axis.
The two questions are never subtracted, divided or put on one axis (R01, R11): they sit side by side, joined only by the level groups.
Reasons are grouped (before results) as the decision-maker's own need (Q7_1–Q7_3) and the vendor's approach or circumstance (Q7_4–Q7_7);
the grouping is a reading frame only — no shares are added across reasons (several-answer options overlap, R03).
Writes outputs/L20261216-01_reasons.csv, _tests.csv, _q20.csv, _reasons.svg, _summary.csv. Groups, not people (R07).
"""
import math
import sys
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.stats import norm  # noqa: E402

OID = "L20261216-01"
REASONS = [f"Q7_{i}" for i in range(1, 9)]
OWN = {"Q7_1", "Q7_2", "Q7_3"}
DIMS = {"D-LEVEL": "Level — combined", "D-LEVEL-IT": "Level — IT", "D-LEVEL-BUS": "Level — business"}
ORDER = ["C-level", "Vice president", "Director", "Manager"]


def two_prop(k1, n1, k2, n2):
    p = (k1 + k2) / (n1 + n2)
    exp_min = min(n1 * p, n1 * (1 - p), n2 * p, n2 * (1 - p))
    se = math.sqrt(p * (1 - p) * (1 / n1 + 1 / n2))
    z = (k1 / n1 - k2 / n2) / se if se > 0 else 0.0
    return z, float(2 * norm.sf(abs(z))), exp_min


def main():
    valid = set(lc.rd("06_visualization/inventory/valid.csv").combo_id)
    for r in REASONS:
        assert f"DC01:{r}" in valid and f"IS03:{r}" in valid, r
    assert "IS04:Q20_PurchaseLimit" in valid
    gp, coh, qm = lc.gate_profile(), lc.cohorts(), lc.question_map()
    gpi = gp.set_index(["item", "cohort"]).sort_index()
    rows, q20 = [], []
    for dim, dname in DIMS.items():
        groups = sorted([c for c in coh.index if coh.loc[c, "dimension_id"] == dim], key=lambda c: ORDER.index(coh.loc[c, "label"]))
        for g in groups + ([lc.ALL] if dim == "D-LEVEL" else []):
            n = 319 if g == lc.ALL else int(coh.loc[g, "n_i"])
            for r in REASONS:
                q = gpi.loc[(r, g)]
                q = q if isinstance(q, pd.DataFrame) else q.to_frame().T
                s = float(q.share_f.iloc[0])
                k = int(round(s * n))
                lo, hi = lc.wilson(k / n, n)
                rows.append({"dimension": dname, "cohort": g, "group": "All 319" if g == lc.ALL else coh.loc[g, "label"], "n": n, "usable": n >= lc.MIN_N,
                             "item": r, "reason_VERBATIM": lc.item_text(r, qm), "frame_INFERRED": "own need" if r in OWN else ("other" if r == "Q7_8" else "vendor's approach or circumstance"),
                             "share": round(s, 4), "k_reconstructed": k, "wilson_lo": round(lo, 4), "wilson_hi": round(hi, 4)})
            # Q20 beside
            if True:
                t = gpi.loc[("Q20_PurchaseLimit", g)]
                t = t.dropna(subset=["o"]).set_index("o").share_f
                cnt = {o: int(round(float(t.get(float(o), 0.0)) * n)) for o in (1, 2, 3, 4)}
                sub = cnt[1] + cnt[2] + cnt[3]
                lo, hi = lc.wilson(cnt[1] / sub, sub) if sub else (float("nan"), float("nan"))
                q20.append({"dimension": dname, "cohort": g, "group": "All 319" if g == lc.ALL else coh.loc[g, "label"], "n": n, "usable": n >= lc.MIN_N,
                            "no_limit": cnt[1], "limit_willing": cnt[2], "limit_unwilling": cnt[3], "dont_know_na": cnt[4], "substantive": sub,
                            "share_no_limit": round(cnt[1] / sub, 4) if sub else float("nan"), "wilson_lo": round(lo, 4), "wilson_hi": round(hi, 4)})
    R = pd.DataFrame(rows)
    Q = pd.DataFrame(q20)
    lc.write_csv(R, f"{OID}_reasons.csv")
    lc.write_csv(Q, f"{OID}_q20.csv")

    tests = []
    for dname in DIMS.values():
        d = R[(R.dimension == dname) & (R.cohort != lc.ALL) & R.usable]
        for r in REASONS[:-1]:
            x = d[d["item"] == r]
            for a, b in combinations(x.itertuples(), 2):
                z, p, em = two_prop(a.k_reconstructed, a.n, b.k_reconstructed, b.n)
                tests.append({"dimension": dname, "item": r, "group_a": a.group, "group_b": b.group, "share_a": a.share, "share_b": b.share,
                              "diff": round(a.share - b.share, 4), "z": round(z, 3), "p": float(f"{p:.6g}"), "min_expected": round(em, 2), "r15_ok": em >= 5})
    T = pd.DataFrame(tests)
    ok = T.r15_ok
    T["p_bh"] = np.nan
    T.loc[ok, "p_bh"] = [float(f"{x:.6g}") for x in lc.bh(T.loc[ok, "p"])]
    lc.write_csv(T, f"{OID}_tests.csv")

    comb = R[(R.dimension == "Level — combined")]
    cl = comb[comb.group == "C-level"].set_index("item")
    allr = comb[comb.group == "All 319"].set_index("item")
    others = comb[comb.group.isin(["Vice president", "Director", "Manager"])]
    top_vs = "; ".join(f"{r} C-level {cl.loc[r, 'share']:.2f} vs all {allr.loc[r, 'share']:.2f}" for r in REASONS[:-1])
    sig = T[T.p_bh < 0.05].sort_values("p")
    unadj = T[T.p < 0.05].sort_values("p")
    ql = Q[Q.dimension == "Level — combined"].set_index("group")
    rank_c = {r: int((comb[(comb["item"] == r) & (comb.group != "All 319")].share.rank(ascending=False)[comb[(comb["item"] == r) & (comb.group != "All 319")].group == "C-level"]).iloc[0]) for r in REASONS[:-1]}
    lc.write_summary(OID, [
        ["tests", len(T), f"IS03 pairs within one level dimension; R15 ok in {int(ok.sum())}; Q7_8 'Other' not tested"],
        ["bh_below_05", len(sig), "; ".join(f"{r.dimension}: {r.item} {r.group_a} {r.share_a:.2f} vs {r.group_b} {r.share_b:.2f} (BH {r.p_bh:.3g})" for r in sig.itertuples()) or "none"],
        ["unadjusted_below_05", len(unadj), "; ".join(f"{r.dimension}: {r.item} {r.group_a} {r.share_a:.2f} vs {r.group_b} {r.share_b:.2f} (p {r.p:.3g}; BH {r.p_bh:.3g})" for r in unadj.head(8).itertuples()) or "none"],
        ["c_level_vs_all", top_vs, "combined level; shares of decision-makers giving each reason"],
        ["c_level_rank_among_levels", "; ".join(f"{r} {rank_c[r]}" for r in REASONS[:-1]), "1 = highest share of the four levels"],
        ["own_need_c_level_rank", "; ".join(str(rank_c[r]) for r in sorted(OWN)), "Q7_1, Q7_2, Q7_3"],
        ["vendor_approach_c_level_rank", "; ".join(str(rank_c[r]) for r in ["Q7_4", "Q7_5", "Q7_6", "Q7_7"]), "Q7_4–Q7_7"],
        ["q20_no_limit_by_level", "; ".join(f"{g} {ql.loc[g, 'share_no_limit']:.2f} ({ql.loc[g, 'wilson_lo']:.2f}–{ql.loc[g, 'wilson_hi']:.2f}, n {ql.loc[g, 'substantive']})" for g in ORDER + ["All 319"]), "share of substantive answers; beside, never joined"],
        ["it_level_q7_3", "; ".join(f"{r.group} {r.share:.2f}" for r in R[(R.dimension == 'Level — IT') & (R['item'] == 'Q7_3')].itertuples()), "the IT problem within IT (Vice president 12 shown only)"],
        ["bus_level_q7_2", "; ".join(f"{r.group} {r.share:.2f}" for r in R[(R.dimension == 'Level — business') & (R['item'] == 'Q7_2')].itertuples()), "the business problem within business (C-level 18 shown only)"],
    ])

    # ---- visual: left = Q7 reasons (rows) × combined levels (markers); right = Q20 no limit by level on its own axis
    lc.setup_plot()
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(13, 6.4), gridspec_kw={"width_ratios": [3.2, 1.3], "wspace": 0.45})
    mk = {"C-level": ("D", lc.C2), "Vice president": ("s", lc.C4), "Director": ("o", lc.C1), "Manager": ("^", lc.C3)}
    items = REASONS[:-1]
    for i, r in enumerate(items):
        a = allr.loc[r, "share"]
        ax.plot([0, 1], [i, i], color=lc.GRID, lw=0.6, zorder=0)
        ax.plot(a, i, "|", color=lc.INK, ms=16, mew=1.6, zorder=1)
        for gname, (m, c) in mk.items():
            row = comb[(comb["item"] == r) & (comb.group == gname)].iloc[0]
            ax.plot(row.share, i, m, color=c, ms=7.5, mec=lc.INK, mew=0.5, zorder=3, label=gname if i == 0 else None)
    ax.axhline(2.5, color=lc.MUTED, lw=0.8, ls="--")
    ax.text(1.0, 2.35, "the decision-maker's own need ↑", ha="right", va="top", fontsize=8, color=lc.MUTED)
    ax.text(1.0, 2.65, "the vendor's approach or circumstance ↓", ha="right", va="bottom", fontsize=8, color=lc.MUTED)
    ax.set_yticks(range(len(items)))
    ax.set_yticklabels([f"{r} · {lc.short(lc.item_text(r, qm), 58)}" for r in items], fontsize=8.6)
    ax.set_ylim(len(items) - 0.4, -0.6)
    ax.set_xlim(0, 1)
    ax.set_xlabel("Share of decision-makers giving the reason (Q7, several answers)")
    ax.legend(loc="lower right", fontsize=8, frameon=False, title="level (combined); | = all 319", title_fontsize=8)
    ax.set_title("Why decision-makers take an appointment, by level (Access)", loc="left", fontsize=10.5)
    for k, g in enumerate(ORDER):
        row = ql.loc[g]
        m, c = mk[g]
        ax2.errorbar(row.share_no_limit, k, xerr=[[row.share_no_limit - row.wilson_lo], [row.wilson_hi - row.share_no_limit]], fmt=m, color=c, mec=lc.INK, mew=0.5, ms=7.5, ecolor=lc.MUTED, capsize=3)
        ax2.text(row.wilson_hi + 0.02, k, f"{row.share_no_limit:.2f}", va="center", fontsize=8)
    ax2.axvline(ql.loc["All 319", "share_no_limit"], color=lc.INK, lw=0.8, ls=":")
    ax2.set_yticks(range(4))
    ax2.set_yticklabels(ORDER, fontsize=9)
    ax2.set_ylim(3.5, -0.5)
    ax2.set_xlim(0, 1)
    ax2.set_xlabel("'No purchase limit' (Q20, Case),\nshare of substantive answers, Wilson 95%")
    ax2.set_title("Beside it, never joined", loc="left", fontsize=10.5)
    lc.footer(fig, f"{OID} · DC01 share per reason with IS03 two-proportion tests between levels (BH over {len(T)} tests; {len(sig)} below 0.05 after correction) · "
                   "counts reconstructed as round(share × n) · Q7 options overlap (several answers), never added · Q20 on its own axis (R01, R11) · groups, not people (R07) · reasons frame INFERRED")
    lc.save(fig, f"{OID}_reasons.svg")
    print(T.sort_values("p").head(10).to_string())
    print(Q.to_string())


if __name__ == "__main__":
    main()
