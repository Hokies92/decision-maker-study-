#!/usr/bin/env python3
"""L20261208-01 — DC02 stated importance of attributes, at the gate where a vision becomes a plan: which help do
decision-makers call very important, and which only somewhat?

Question: Q19 'How important are the following attributes for shaping a vision into a clear program plan?' (VERBATIM; five
attributes in the engine's combination — Q19_4 is the quality-control item and Q19_7 'Other' is below n = 25).
Method: DC02 stated importance of attributes (Keeney & Raiffa 1976; register method, valid.csv). Mirror operation on the scale cut-point:
'Very important' (the priority a decision-maker would act on) reflected against 'Very or somewhat important' (what a vendor can
call 'important to customers'). The same cut-point mirror as L20261204-02 (frequency, Access → Vision), translated here to
the valued side at the Case gate; it is never set against a received result (R01; 2026-12-03 review standard).
Within one question (same stem, scale and base, R11), two items are separated only beyond the worst-case standard error for two
shares from the same people (bound_check). Rotation: the same five attributes for every usable group of every non-overlapping
dimension, described side by side (no test; groups of different dimensions share people) — the share of groups in which each
attribute's 'very important' share is the highest of the five.
Combination: DC02:Q19_1+Q19_2+Q19_3+Q19_5+Q19_6 (valid.csv).
Writes outputs/L20261208-01_q19_importance.csv, outputs/L20261208-01_pairs.csv, outputs/L20261208-01_groups.csv,
outputs/L20261208-01_q19_importance.svg, outputs/L20261208-01_summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-08/scripts/L01_dc02_q19_vision_to_plan.py
"""
import itertools
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261208-01"
ITEMS = ["Q19_1", "Q19_2", "Q19_3", "Q19_5", "Q19_6"]
SHORT = {"Q19_1": "conceptual model: how the pieces fit", "Q19_2": "process map: what our people must do",
         "Q19_3": "skills needed to execute", "Q19_5": "technical schematic of how the pieces fit",
         "Q19_6": "a way to keep adding value: reporting and measurement"}


def shares(gp, item, cid):
    q = gp[(gp["item"] == item) & (gp.cohort == cid)].dropna(subset=["o"]).set_index("o").share_f
    return {k: float(q.get(k, 0.0)) for k in [1.0, 2.0, 3.0, 4.0]}


def main():
    gp, coh, dims, qm = lc.gate_profile(), lc.cohorts(), lc.dimensions(), lc.question_map()
    N = int(coh.loc[lc.ALL, "n_i"])
    rows = []
    for it in ITEMS:
        s = shares(gp, it, lc.ALL)
        very, top2 = s[1.0], s[1.0] + s[2.0]
        lo, hi = lc.wilson(very, N)
        lo2, hi2 = lc.wilson(top2, N)
        rows.append({"item": it, "item_text_VERBATIM": lc.item_text(it, qm), "short_label": SHORT[it], "n": N,
                     "very_important": round(very, 4), "very_lo": round(lo, 4), "very_hi": round(hi, 4),
                     "somewhat_important": round(s[2.0], 4), "somewhat_unimportant": round(s[3.0], 4), "not_at_all_important": round(s[4.0], 4),
                     "very_or_somewhat": round(top2, 4), "top2_lo": round(lo2, 4), "top2_hi": round(hi2, 4),
                     "very_share_of_important": round(very / top2, 4) if top2 else float("nan")})
    T = pd.DataFrame(rows).sort_values("very_important", ascending=False).reset_index(drop=True)
    T["rank_very"] = np.arange(1, len(T) + 1)
    T["rank_top2"] = T.very_or_somewhat.rank(ascending=False, method="min").astype(int)
    lc.write_csv(T, f"{OID}_q19_importance.csv")

    prs = []
    for a, b in itertools.combinations(T["item"], 2):
        ra, rb = T.set_index("item").loc[a], T.set_index("item").loc[b]
        for cut, col in [("very important", "very_important"), ("very or somewhat", "very_or_somewhat")]:
            d, se, rob = lc.bound_check(ra[col], rb[col], N)
            prs.append({"item_a": a, "item_b": b, "cut": cut, "share_a": ra[col], "share_b": rb[col], "difference_abs": round(d, 4),
                        "worst_case_se": round(se, 4), "robust_beyond_1_96_se": rob})
    PR = pd.DataFrame(prs)
    lc.write_csv(PR, f"{OID}_pairs.csv")

    grows = []
    for d in lc.exclusive_dims():
        for c in coh.index[coh.dimension_id == d]:
            n = int(coh.loc[c, "n_i"])
            r = {"dimension": d, "dimension_name": dims.loc[d, "name"], "cohort": c, "group": lc.label(c, coh, dims, short=True), "n": n, "usable": n >= lc.MIN_N}
            v = {it: shares(gp, it, c)[1.0] for it in ITEMS}
            for it in ITEMS:
                r[f"{it}_very"] = round(v[it], 4)
            r["highest_very"] = max(v, key=v.get)
            r["max_very"] = round(max(v.values()), 4)
            grows.append(r)
    G = pd.DataFrame(grows)
    lc.write_csv(G, f"{OID}_groups.csv")
    Gu = G[G.usable]
    lead = Gu.highest_very.value_counts()
    under_half = int((Gu.max_very < 0.5).sum())

    top = T.iloc[0]
    bot = T.iloc[-1]
    rv = PR[(PR.cut == "very important") & PR.robust_beyond_1_96_se]
    rt = PR[(PR.cut == "very or somewhat") & PR.robust_beyond_1_96_se]
    lc.write_summary(OID, [
        ["n", N, "all respondents"],
        ["very_by_item", "; ".join(f"{r.item} {r.very_important:.3f}" for r in T.itertuples()), "share 'Very important', highest first"],
        ["top2_by_item", "; ".join(f"{r.item} {r.very_or_somewhat:.3f}" for r in T.itertuples()), "share 'Very' or 'Somewhat important'"],
        ["max_very", top.very_important, f"{top['item']} '{top.item_text_VERBATIM}'"],
        ["min_very", bot.very_important, f"{bot['item']} '{bot.item_text_VERBATIM}'"],
        ["min_top2", T.very_or_somewhat.min(), "every attribute is at least somewhat important to at least this share"],
        ["very_share_of_important_range", f"{T.very_share_of_important.min():.4f} to {T.very_share_of_important.max():.4f}", "of those calling it important, the share calling it very important"],
        ["pairs_robust_very", len(rv), "of 10 pairs, 'Very important' separated beyond the worst-case SE: " + ("; ".join(f"{r.item_a}>{r.item_b}" if r.share_a > r.share_b else f"{r.item_b}>{r.item_a}" for r in rv.itertuples()) or "none")],
        ["pairs_robust_top2", len(rt), "of 10 pairs, 'Very or somewhat' separated beyond the worst-case SE"],
        ["rank_change", int((T.rank_very != T.rank_top2).sum()), "attributes whose rank differs between the two cut-points"],
        ["groups_usable", len(Gu), "n >= 25, non-overlapping dimensions"],
        ["groups_lead", "; ".join(f"{k} {v}" for k, v in lead.items()), "attribute with the highest 'Very important' share, number of groups"],
        ["groups_max_very_below_half", under_half, "groups in which no attribute is 'Very important' to half"],
    ])

    # ---- visual: stacked bars per attribute (hatched for 'somewhat'), labels on every segment; right panel: group leaders
    lc.setup_plot()
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(13, 5.6), gridspec_kw={"width_ratios": [2.1, 1]})
    y = np.arange(len(T))
    ax.barh(y, T.very_important * 100, color=lc.C1, label="Very important")
    ax.barh(y, T.somewhat_important * 100, left=T.very_important * 100, color="white", ec=lc.C1, hatch="///", label="Somewhat important")
    ax.barh(y, (T.somewhat_unimportant + T.not_at_all_important) * 100, left=T.very_or_somewhat * 100, color="#e6e6e6", ec=lc.MUTED, label="Unimportant (somewhat or at all)")
    for i, r in enumerate(T.itertuples()):
        ax.errorbar(r.very_important * 100, i, xerr=[[(r.very_important - r.very_lo) * 100], [(r.very_hi - r.very_important) * 100]], color=lc.INK, capsize=3, lw=1)
        ax.text(r.very_important * 100 / 2, i, f"{r.very_important * 100:.0f}%", ha="center", va="center", color="white", fontsize=9, fontweight="bold")
        ax.text(r.very_important * 100 + r.somewhat_important * 100 / 2 + 3, i - 0.28, f"{r.somewhat_important * 100:.0f}%", ha="center", va="center", fontsize=8.5,
                bbox=dict(fc="white", ec="none", pad=0.6))
        ax.text(101, i, f"{r.very_or_somewhat * 100:.0f}% important", va="center", fontsize=8.5)
    ax.set_yticks(y)
    ax.set_yticklabels([f"{r.item} {lc.short(r.short_label, 40)}" for r in T.itertuples()], fontsize=9)
    ax.invert_yaxis()
    ax.set_xlim(0, 125)
    ax.set_xlabel("% of all 319 (bar: 'Very important' with Wilson 95% interval)")
    ax.legend(loc="lower center", bbox_to_anchor=(0.45, -0.32), ncol=3, frameon=False, fontsize=8.5)
    ax.set_title("Q19 'How important are the following attributes for shaping a vision into a clear program plan?'", loc="left", fontsize=9.5)
    lab = [lead.get(it, 0) for it in T["item"]]
    ax2.barh(y, lab, color="white", ec=lc.C3, hatch="xx")
    for i, v in enumerate(lab):
        ax2.text(v + 0.3, i, str(v), va="center", fontsize=9)
    ax2.set_yticks(y)
    ax2.set_yticklabels([r.item for r in T.itertuples()])
    ax2.invert_yaxis()
    ax2.set_xlabel(f"groups (of {len(Gu)} usable) in which this is\nthe attribute most often 'Very important'")
    ax2.set_xlim(0, max(lab) + 4)
    fig.suptitle(f"Every attribute is important to {T.very_or_somewhat.min() * 100:.0f}% or more; none is 'very important' to more than {T.very_important.max() * 100:.0f}% — "
                 f"{len(rv)} of 10 pairs separate at 'very', {len(rt)} at 'important'", x=0.01, ha="left", fontsize=10.5)
    lc.footer(fig, f"{OID} · DC02 stated importance (Keeney & Raiffa 1976) · one question, one base: pairs compared only beyond the worst-case SE for two shares from the "
              "same people · groups described side by side, never tested (they share people across dimensions) · valued side only: never set against a received "
              "result (R01) · Q19_4 (quality control) and Q19_7 (Other, n < 25) excluded", y=0.0)
    fig.tight_layout(rect=(0, 0.04, 1, 0.93))
    lc.save(fig, f"{OID}_q19_importance.svg")
    print(pd.read_csv(lc.OUT / f"{OID}_summary.csv").to_string())


if __name__ == "__main__":
    main()
