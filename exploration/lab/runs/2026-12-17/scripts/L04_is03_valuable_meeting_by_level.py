#!/usr/bin/env python3
"""L20261217-04 — IS03 what makes a meeting valuable (Q11, Agree) by role level: translation from why decision-makers meet (Q7, Access).

Question (lead of 2026-12-16, PT53). Yesterday the reasons to take a meeting did not differ by level after correction (L20261216-01).
Translated one gate along, Access → Agree, with the same design: does the verdict on what makes a meeting valuable differ by level —
does the top judge a meeting by different things than the people below it?

Method: DS02 share selecting each option, IS03 two-proportion tests between level groups (Agresti 2013, §2.4; Wilson 1927 intervals),
Benjamini–Hochberg across all tests (Benjamini & Hochberg 1995); within one level dimension at a time (R06): combined level, IT levels,
business levels; groups n >= 25 (R05); tests reported only when every expected count >= 5 (R15). Engine combinations IS03:Q11_1 … Q11_6
and DS02:Q11_1 … Q11_7 (valid.csv, checked). Q11_7 'Other (Please specify)' shown, not tested. Several answers: options overlap and are
never added (R03). Design carried unchanged from L20261216-01 (commit b5473f4) so the two gates are read the same way; the reading frame
(the decision-maker's business: Q11_1–Q11_5; the vendor's show: Q11_6) is authored before results and adds no shares.
Writes outputs/L20261217-04_shares.csv, _tests.csv, _levels.svg, _summary.csv. Groups, not people (R07).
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

OID = "L20261217-04"
ITEMS = [f"Q11_{i}" for i in range(1, 8)]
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
    for it in ITEMS:
        assert f"DS02:{it}" in valid, it
        if it != "Q11_7":
            assert f"IS03:{it}" in valid, it
    gp, coh, qm = lc.gate_profile(), lc.cohorts(), lc.question_map()
    sh = gp[gp["item"].isin(ITEMS)].set_index(["item", "cohort"]).share_f
    rows = []
    for dim, dname in DIMS.items():
        groups = sorted([c for c in coh.index if coh.loc[c, "dimension_id"] == dim], key=lambda c: ORDER.index(coh.loc[c, "label"]))
        for g in groups + ([lc.ALL] if dim == "D-LEVEL" else []):
            n = 319 if g == lc.ALL else int(coh.loc[g, "n_i"])
            for it in ITEMS:
                s = float(sh.loc[(it, g)])
                k = int(round(s * n))
                lo, hi = lc.wilson(k / n, n)
                rows.append({"dimension": dname, "cohort": g, "group": "All 319" if g == lc.ALL else coh.loc[g, "label"], "n": n, "usable": n >= lc.MIN_N,
                             "item": it, "option_VERBATIM": lc.item_text(it, qm),
                             "frame_INFERRED": "the vendor's show" if it == "Q11_6" else ("other" if it == "Q11_7" else "the decision-maker's business"),
                             "share": round(s, 4), "k_reconstructed": k, "wilson_lo": round(lo, 4), "wilson_hi": round(hi, 4)})
    R = pd.DataFrame(rows)
    lc.write_csv(R, f"{OID}_shares.csv")
    tests = []
    for dname in DIMS.values():
        d = R[(R.dimension == dname) & (R.cohort != lc.ALL) & R.usable]
        for it in ITEMS[:-1]:
            x = d[d["item"] == it]
            for a, b in combinations(x.itertuples(), 2):
                z, p, em = two_prop(a.k_reconstructed, a.n, b.k_reconstructed, b.n)
                tests.append({"dimension": dname, "item": it, "group_a": a.group, "group_b": b.group, "share_a": a.share, "share_b": b.share,
                              "diff": round(a.share - b.share, 4), "z": round(z, 3), "p": float(f"{p:.6g}"), "min_expected": round(em, 2), "r15_ok": em >= 5,
                              "combo_id": f"IS03:{it}"})
    T = pd.DataFrame(tests)
    ok = T.r15_ok
    T["p_bh"] = np.nan
    T.loc[ok, "p_bh"] = [float(f"{x:.6g}") for x in lc.bh(T.loc[ok, "p"])]
    lc.write_csv(T, f"{OID}_tests.csv")
    comb = R[R.dimension == "Level — combined"]
    allr = comb[comb.group == "All 319"].set_index("item")
    sig = T[T.p_bh < 0.05].sort_values("p")
    unadj = T[T.p < 0.05].sort_values("p")
    lv = comb[comb.group != "All 319"]
    rank_all = allr.loc[ITEMS[:-1], "share"].rank(ascending=False).astype(int)
    tops = {g: lv[(lv.group == g) & (lv["item"] != "Q11_7")].sort_values("share", ascending=False).iloc[0] for g in ORDER}
    lc.write_summary(OID, [
        ["tests", len(T), f"IS03 pairs within one level dimension; R15 ok in {int(ok.sum())}; Q11_7 'Other' not tested"],
        ["bh_below_05", len(sig), "; ".join(f"{r.dimension}: {r.item} {r.group_a} {r.share_a:.2f} vs {r.group_b} {r.share_b:.2f} (BH {r.p_bh:.3g})" for r in sig.itertuples()) or "none"],
        ["unadjusted_below_05", len(unadj), "; ".join(f"{r.dimension}: {r.item} {r.group_a} {r.share_a:.2f} vs {r.group_b} {r.share_b:.2f} (p {r.p:.3g}; BH {r.p_bh:.3g})" for r in unadj.head(8).itertuples()) or "none"],
        ["expected_by_chance", round(0.05 * int(ok.sum()), 1), "unadjusted p < 0.05 expected if no level differed"],
        ["all_319", "; ".join(f"{it} {allr.loc[it, 'share']:.2f}" for it in ITEMS), "share selecting each option (several answers)"],
        ["all_319_rank", "; ".join(f"{it} {rank_all[it]}" for it in ITEMS[:-1]), "1 = most selected"],
        ["top_option_by_level", "; ".join(f"{g} {tops[g]['item']} {tops[g]['share']:.2f}" for g in ORDER), "combined level"],
        ["demo_q11_6_by_level", "; ".join(f"{g} {lv[(lv.group == g) & (lv['item'] == 'Q11_6')].share.iloc[0]:.2f}" for g in ORDER), "'The presentation or demo was compelling.'"],
        ["business_problem_q11_1_by_level", "; ".join(f"{g} {lv[(lv.group == g) & (lv['item'] == 'Q11_1')].share.iloc[0]:.2f}" for g in ORDER), "'The meeting helps me think about how to solve a business problem'"],
    ])

    lc.setup_plot()
    fig, ax = plt.subplots(figsize=(11.5, 5.8))
    mk = {"C-level": ("D", lc.C2), "Vice president": ("s", lc.C4), "Director": ("o", lc.C1), "Manager": ("^", lc.C3)}
    items = ITEMS[:-1]
    for i, it in enumerate(items):
        ax.plot([0, 1], [i, i], color=lc.GRID, lw=0.6, zorder=0)
        ax.plot(allr.loc[it, "share"], i, "|", color=lc.INK, ms=16, mew=1.6, zorder=1)
        for gname, (m, c) in mk.items():
            row = comb[(comb["item"] == it) & (comb.group == gname)].iloc[0]
            ax.plot(row.share, i, m, color=c, ms=7.5, mec=lc.INK, mew=0.5, zorder=3, label=gname if i == 0 else None)
    ax.axhline(4.5, color=lc.MUTED, lw=0.8, ls="--")
    ax.text(1.0, 4.4, "the decision-maker's business ↑", ha="right", va="bottom", fontsize=8, color=lc.MUTED)
    ax.text(1.0, 4.6, "the vendor's show ↓", ha="right", va="top", fontsize=8, color=lc.MUTED)
    ax.set_yticks(range(len(items)))
    ax.set_yticklabels([f"{it} · {lc.short(lc.item_text(it, qm), 62)}" for it in items], fontsize=8.6)
    ax.set_ylim(len(items) - 0.4, -0.6)
    ax.set_xlim(0, 1)
    ax.set_xlabel("Share of decision-makers selecting the option (Q11, several answers)")
    ax.legend(loc="lower left", fontsize=8, frameon=False, title="level (combined); | = all 319", title_fontsize=8)
    ax.set_title(f"What makes a meeting valuable, by level (Agree): {len(sig)} of {int(ok.sum())} level contrasts survive correction", loc="left", fontsize=10.5)
    lc.footer(fig, f"{OID} · DS02 shares with IS03 two-proportion tests between levels (combined, IT, business; BH over {int(ok.sum())} tests) · counts reconstructed as round(share × n) · "
                   "options overlap (several answers), never added · design as L20261216-01 (Q7) · groups, not people (R07) · reading frame INFERRED")
    lc.save(fig, f"{OID}_levels.svg")
    print(T.sort_values("p").head(10).to_string())


if __name__ == "__main__":
    main()
