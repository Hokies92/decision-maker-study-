#!/usr/bin/env python3
"""L20261221-02 — Cochran–Armitage trend (method candidate LM06, unchanged) along three ordered lines — level (manager → C-level),
company size (employees) and company revenue — for what salespeople arrive with (Q8, Agree) and what vendor material is like (Q12,
Vision): inside one ordered dimension, do the person and the paper move together?

Question (analytical; lead named on 2026-12-20). PT74 says the person and the paper speak with one voice — but only across 39 groups of
mixed dimensions (CM04, ecological). Rotated onto ordered lines: going up the org chart, or up company size or revenue, does 'knows my
specific business' rise or fall with 'relevant and useful' and 'written for people like me', and 'knows their company and products' with
'style over substance' and 'much of the material is useless'?

Method: LM06 (method candidate, unchanged since L20261210-02; Cochran 1954; Armitage 1955): trend chi-square on 1 df with equally spaced
scores along each ordered, non-overlapping dimension (R06), groups below 25 left out (R05); counts reconstructed as round(share × n).
Measures fixed before results: Q8_3, Q8_1, Q8_5 'Frequently' (top box, option 4) and Q12_5, Q12_6, Q12_4, Q12_1 agree or strongly agree
(top two, options 3–4) — the engine's headline measures. Each measure is tested on its own; R15 (every expected count >= 5); all tests
corrected together (Benjamini–Hochberg). Pairs read (fixed before results): A Q8_3 with Q12_5 and Q12_6 (the decision-maker's side);
B Q8_1 with Q12_4 and Q12_1 (the vendor's side). 'Move together' = the two trend signs agree; nothing is added, subtracted or divided
across the two questions (R01) — signs only, and along a line of groups (ecological, R07). Engine references IS03:<item> (valid.csv).
Writes outputs/L20261221-02_trends.csv, _pairs.csv, _lines.svg, _summary.csv. No respondent is given a role level or stakeholder type.
Usage: python3 -I exploration/lab/runs/2026-12-21/scripts/L02_lm06_person_and_paper_ordered.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261221-02"
DIMS = ["D-LEVEL", "D-EMPLOYEES", "D-REVENUE"]
DIMNAME = {"D-LEVEL": "level (manager → C-level)", "D-EMPLOYEES": "employees (small → large)", "D-REVENUE": "revenue (low → high)"}
MEASURES = [("Q8_3", [4], "Q8_3__topbox"), ("Q8_1", [4], "Q8_1__topbox"), ("Q8_5", [4], "Q8_5__topbox"),
            ("Q12_5", [3, 4], "Q12_5__top2"), ("Q12_6", [3, 4], "Q12_6__top2"), ("Q12_4", [3, 4], "Q12_4__top2"), ("Q12_1", [3, 4], "Q12_1__top2")]
PAIRS = [("A", "Q8_3", "Q12_5"), ("A", "Q8_3", "Q12_6"), ("B", "Q8_1", "Q12_4"), ("B", "Q8_1", "Q12_1")]
SHORT = {"Q8_3": "knows my specific business", "Q8_1": "knows their company and products", "Q8_5": "understands my issues",
         "Q12_5": "material relevant and useful", "Q12_6": "written for people like me", "Q12_4": "style over substance", "Q12_1": "much of it useless"}


def main():
    gp, coh, qm = lc.gate_profile(), lc.cohorts(), lc.question_map()
    valid = set(lc.rd("06_visualization/inventory/valid.csv").combo_id)
    rows = []
    for dim in DIMS:
        cids = [c for c in lc.ORDERED[dim] if lc.usable(c, coh)]
        n = np.array([int(coh.loc[c, "n_i"]) for c in cids])
        for item, opts, field in MEASURES:
            p = np.array([lc.top_share(gp, item, c, opts) for c in cids])
            x = np.round(p * n).astype(int)
            t = lc.cochran_armitage(x, n)
            combo = f"IS03:{item}"
            assert combo in valid, combo
            rows.append({"dimension": dim, "line": DIMNAME[dim], "field": field, "item": item, "item_text_VERBATIM": lc.item_text(item, qm),
                         "groups_low_to_high": "; ".join(coh.loc[c, "label"] for c in cids), "n": "; ".join(map(str, n)),
                         "shares": "; ".join(f"{v:.4f}" for v in p), "counts_reconstructed": "; ".join(map(str, x)), "slope_low_to_high": round(float(p[-1] - p[0]), 4),
                         "z_trend": round(t["z"], 4), "p_trend": t["p_trend"], "p_departure": t["p_departure"], "min_expected": round(t["min_expected"], 2),
                         "expected_ok_R15": t["expected_ok"], "combo_id": combo})
    T = pd.DataFrame(rows)
    ok = T.expected_ok_R15
    T["p_bh"] = np.nan
    T.loc[ok, "p_bh"] = lc.bh(T.loc[ok, "p_trend"].values)
    T["p_bh"] = T.p_bh.round(4)
    T["p_trend"] = T.p_trend.round(4)
    T["p_departure"] = T.p_departure.round(4)
    lc.write_csv(T, f"{OID}_trends.csv")
    prow = []
    for dim in DIMS:
        for side, a, b in PAIRS:
            ra = T[(T.dimension == dim) & (T["item"] == a)].iloc[0]
            rb = T[(T.dimension == dim) & (T["item"] == b)].iloc[0]
            together = bool(np.sign(ra.z_trend) == np.sign(rb.z_trend))
            prow.append({"dimension": dim, "side": side, "person_item": a, "paper_item": b, "z_person": ra.z_trend, "z_paper": rb.z_trend,
                         "p_bh_person": ra.p_bh, "p_bh_paper": rb.p_bh, "same_sign": together,
                         "either_bh_below_05": bool((ra.p_bh < 0.05) or (rb.p_bh < 0.05)), "both_p_below_05": bool((ra.p_trend < 0.05) and (rb.p_trend < 0.05)),
                         "reading": ("together" if together else "apart") + (" (both tested)" if (ra.p_bh < 0.05) and (rb.p_bh < 0.05) else
                                                                             " (one side tested)" if (ra.p_bh < 0.05) or (rb.p_bh < 0.05) else " (direction only)")})
    PR = pd.DataFrame(prow)
    lc.write_csv(PR, f"{OID}_pairs.csv")
    sig = T[T.p_bh < 0.05]
    before = T[T.p_trend < 0.05]
    rows = [["tests", int(ok.sum()), f"{len(T)} measure × line combinations; R15 met in {int(ok.sum())}"],
            ["bh_below_05", len(sig), "; ".join(f"{r.item} along {r.dimension.replace('D-', '').lower()} z {r.z_trend:+.2f} (BH {r.p_bh:.3f})" for r in sig.itertuples()) or "none"],
            ["p_below_05", len(before), "; ".join(f"{r.item} along {r.dimension.replace('D-', '').lower()} {r.shares} (z {r.z_trend:+.2f}, p {r.p_trend:.4f})" for r in before.itertuples()) or "none"],
            ["pairs_same_sign", int(PR.same_sign.sum()), f"of {len(PR)} person–paper pairs along the three lines"],
            ["pairs_tested_together", int((PR.same_sign & PR.either_bh_below_05).sum()), "pairs with the same sign and at least one member beyond BH"],
            ["pairs_both_tested", int((PR.same_sign & (PR.p_bh_person < 0.05) & (PR.p_bh_paper < 0.05)).sum()), "pairs with the same sign and both members beyond BH"]]
    for dim in DIMS:
        sub = PR[PR.dimension == dim]
        rows.append([f"pairs_{dim.replace('D-', '').lower()}", "; ".join(f"{r.person_item}×{r.paper_item} {r.reading} (z {r.z_person:+.2f} / {r.z_paper:+.2f})" for r in sub.itertuples()), DIMNAME[dim]])
        sub = T[T.dimension == dim]
        rows.append([f"shares_{dim.replace('D-', '').lower()}", "; ".join(f"{r.item} {r.shares}" for r in sub.itertuples()), f"low → high: {sub.iloc[0].groups_low_to_high}"])
    lc.write_summary(OID, rows)

    # ---- visual: small multiples — one panel per line; person measures solid, paper measures dashed; markers distinct per measure; values labelled
    lc.setup_plot()
    fig, axes = plt.subplots(2, 3, figsize=(17, 10.5), sharey="row")
    sty = {"Q8_3": (lc.C1, "o", "-"), "Q12_5": (lc.C1, "s", "--"), "Q12_6": (lc.C6, "^", "--"), "Q8_5": (lc.C3, "P", "-"),
           "Q8_1": (lc.C2, "D", "-"), "Q12_4": (lc.C2, "v", "--"), "Q12_1": (lc.C5, "X", "--")}
    for row, side_items, title in [(0, ["Q8_3", "Q8_5", "Q12_5", "Q12_6"], "A · the decision-maker's side"), (1, ["Q8_1", "Q12_4", "Q12_1"], "B · the vendor's side")]:
        for k, dim in enumerate(DIMS):
            ax = axes[row, k]
            sub = T[T.dimension == dim]
            labs = sub.iloc[0].groups_low_to_high.split("; ")
            for it in side_items:
                r = sub[sub["item"] == it].iloc[0]
                v = [float(s) for s in r.shares.split("; ")]
                c, m, ls = sty[it]
                ax.plot(range(len(v)), v, color=c, marker=m, ls=ls, lw=1.6, ms=7, mec=lc.INK,
                        label=f"{it} {SHORT[it]} (z {r.z_trend:+.1f}" + (f", BH {r.p_bh:.2f})" if r.p_bh == r.p_bh else ")"))
                ax.text(len(v) - 1 + 0.08, v[-1], it, fontsize=7.5, va="center")
            ax.set_xticks(range(len(labs)))
            ax.set_xticklabels([lc.short(x, 16) for x in labs], rotation=30, ha="right", fontsize=7.5)
            ax.set_xlim(-0.3, len(labs) - 0.3 + 0.6)
            ax.grid(axis="y", color=lc.GRID, lw=0.5)
            ax.set_title(f"{title} · along {DIMNAME[dim]}", loc="left", fontsize=9)
            ax.legend(fontsize=6.6, frameon=False, loc="upper left")
            if k == 0:
                ax.set_ylabel("Share of the group\n(Q8 'Frequently'; Q12 agree or strongly agree)")
    fig.suptitle("Do the person and the paper move together inside one ordered line? Q8 (Agree, solid) beside Q12 (Vision, dashed) — each measure tested on its own",
                 x=0.01, ha="left", fontsize=11)
    lc.footer(fig, f"{OID} · LM06 Cochran–Armitage trend (Cochran 1954; Armitage 1955), method candidate, unchanged; BH across {int(ok.sum())} tests · signs compared, nothing differenced "
                   "across questions (R01) · solid = person (Q8), dashed = paper (Q12), a distinct marker per measure, not colour alone · groups, not people (R07)", y=0.0)
    fig.tight_layout(rect=(0, 0.03, 1, 0.96))
    lc.save(fig, f"{OID}_lines.svg")
    print(open(lc.OUT / f"{OID}_summary.csv").read())


if __name__ == "__main__":
    main()
