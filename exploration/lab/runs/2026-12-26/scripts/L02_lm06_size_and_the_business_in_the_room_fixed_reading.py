#!/usr/bin/env python3
"""L20261226-02 — LM06 Cochran–Armitage trend, with the reading fixed in advance: as the customer's company grows,
do more decision-makers call 'addresses not only their product, but my business problems' (Q13_3) a differentiator — the reading PT94
rests on — and do the teaching items stay flat?

Lead (2026-12-25, 'where to look next'): PT94 rests on one item and on a binary reading added after the first run of L20261225-03. Today the
same binary reading is fixed before results and tested as a trend along the two ordered size lines, so the cell can count for or against
PT94 without the after-the-fact caveat. Rotation: the same item, read along employees and along revenue.
Reading fixed before results: share answering 'Important, and a differentiator' (option 3 of 3) for each Q13 item Q13_1 … Q13_9; primary
test Q13_3 along employees (named in advance); every other item × line is secondary (BH across all 18 trend tests). Lines (ordered, R06):
employees 1–4,999 (96) < 5,000–19,999 (94) < 20,000+ (129); revenue, bands with n >= 25 only (R05): $750–999.9M (31) < $1–4.9B (79) <
$5–9.9B (37) < $10B+ (117); the four smaller bands (8, 8, 15, 24) shown in the data file, never tested. Statistic: Cochran–Armitage z
(equally spaced scores) with Armitage's departure-from-trend chi-square; R15 (every expected count >= 5) checked per test. Beside it, the
Bayes factor (LM31, carried) for the largest against the smallest usable band on Q13_3, under Beta(1, 1) and Beta(½, ½).
Rules: one binary share of one item per test (R01); one non-overlapping dimension per test (R06); tested bands n >= 25 (R05); groups, not
people (R07). No respondent is given a role level or stakeholder type. The study date is not used.
Writes outputs/L20261226-02_trends.csv, _bands.csv, _trend.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-26/scripts/L02_lm06_size_and_the_business_in_the_room_fixed_reading.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261226-02"
ITEMS = [f"Q13_{i}" for i in range(1, 10)]
SHORTLAB = {"Q13_1": "conversation, not a PowerPoint", "Q13_2": "well structured, to the point", "Q13_3": "addresses my business problems, not only their product",
            "Q13_4": "new knowledge about my industry or business", "Q13_5": "teaches me a new way of approaching my problems", "Q13_6": "insights outside the scope of their products",
            "Q13_7": "what I was looking for at that point in time", "Q13_8": "changes my mind or teaches me", "Q13_9": "a new or better way to approach my problem"}
TEACH = {"Q13_4", "Q13_5", "Q13_6", "Q13_8", "Q13_9"}
LINES = {"employees": lc.ORDERED["D-EMPLOYEES"], "revenue": [c for c in lc.ORDERED["D-REVENUE"]]}
BANDLAB = {"C-EMPLOYEES-1-0000-TO-4-999-EMPLOYEES": "1–4,999", "C-EMPLOYEES-5-000-TO-19-999-EMPLOYEES": "5,000–19,999", "C-EMPLOYEES-20-000-EMPLOYEES": "20,000+",
           "C-REVENUE-LESS-THAN-50-MILLION": "<$50M", "C-REVENUE-50-MILLION-TO-99-9-MILLION": "$50–99.9M", "C-REVENUE-100-MILLION-TO-499-9-MILLION": "$100–499.9M",
           "C-REVENUE-500-MILLION-TO-749-9-MILLION": "$500–749.9M", "C-REVENUE-750-MILLION-TO-999-9-MILLION": "$750–999.9M", "C-REVENUE-1-BILLION-TO-4-9-BILLION": "$1–4.9B",
           "C-REVENUE-5-BILLION-TO-9-9-BILLION": "$5–9.9B", "C-REVENUE-10-BILLION-OR-GREATER": "$10B+"}


def main():
    gp, coh = lc.gate_profile(), lc.cohorts()
    bands, tests = [], []
    for line, cs in LINES.items():
        for it in ITEMS:
            ks, ns, used = [], [], []
            for c in cs:
                k, n = lc.k_of(gp, it, c, [3])
                ok = lc.usable(c, coh)
                lo, hi = lc.wilson(k / n, n)
                bands.append({"line": line, "item": it, "cohort": c, "band": BANDLAB[c], "n": n, "k_differentiator": k, "share": round(k / n, 4),
                              "wilson_lo": round(lo, 4), "wilson_hi": round(hi, 4), "tested": ok})
                if ok:
                    ks.append(k)
                    ns.append(n)
                    used.append(BANDLAB[c])
            r = lc.cochran_armitage(ks, ns)
            tests.append({"line": line, "item": it, "bands_tested": " < ".join(used), "z": round(r["z"], 4), "p_trend": round(r["p_trend"], 5),
                          "chi2_departure": round(r["chi2_departure"], 4), "df_departure": r["df_departure"],
                          "p_departure": round(r["p_departure"], 5) if r["p_departure"] == r["p_departure"] else "",
                          "min_expected": round(r["min_expected"], 2), "expected_ok_R15": r["expected_ok"], "direction": "up" if r["z"] > 0 else "down",
                          "share_first": round(ks[0] / ns[0], 4), "share_last": round(ks[-1] / ns[-1], 4), "primary": (line == "employees" and it == "Q13_3"),
                          "teaching_item": it in TEACH, "combo_id": f"IS03:{it}"})
    B = pd.DataFrame(bands)
    T = pd.DataFrame(tests)
    rep = T.expected_ok_R15
    T["p_bh"] = np.nan
    T.loc[rep, "p_bh"] = np.round(lc.bh(T.loc[rep, "p_trend"].values), 5)
    lc.write_csv(B, f"{OID}_bands.csv")
    lc.write_csv(T, f"{OID}_trends.csv")
    prim = T[T.primary].iloc[0]
    rv = T[(T.line == "revenue") & (T.item == "Q13_3")].iloc[0]
    bf = {}
    for line, lo_c, hi_c in [("employees", "C-EMPLOYEES-1-0000-TO-4-999-EMPLOYEES", "C-EMPLOYEES-20-000-EMPLOYEES"),
                             ("revenue", "C-REVENUE-750-MILLION-TO-999-9-MILLION", "C-REVENUE-10-BILLION-OR-GREATER")]:
        k1, n1 = lc.k_of(gp, "Q13_3", hi_c, [3])
        k2, n2 = lc.k_of(gp, "Q13_3", lo_c, [3])
        bf[line] = (lc.bf01_two_prop(k1, n1, k2, n2), lc.bf01_two_prop(k1, n1, k2, n2, 0.5, 0.5), f"{BANDLAB[hi_c]} {k1}/{n1} vs {BANDLAB[lo_c]} {k2}/{n2}")
    Tr = T[T.expected_ok_R15]
    teach = Tr[Tr.teaching_item]
    lc.write_summary(OID, [
        ["primary_q13_3_employees", f"z {prim.z:+.2f}; p {prim.p_trend:.4f}; p_BH {prim.p_bh}", f"{prim.bands_tested}: {prim.share_first:.3f} → {prim.share_last:.3f}; departure chi2 {prim.chi2_departure} (p {prim.p_departure}); R15 {prim.expected_ok_R15}"],
        ["q13_3_revenue", f"z {rv.z:+.2f}; p {rv.p_trend:.4f}; p_BH {rv.p_bh}", f"{rv.bands_tested}: {rv.share_first:.3f} → {rv.share_last:.3f}; R15 {rv.expected_ok_R15}"],
        ["bf01_q13_3", "; ".join(f"{k}: uniform {v[0]:.3f}, Jeffreys {v[1]:.3f}" for k, v in bf.items()), "; ".join(f"{k} {v[2]}" for k, v in bf.items()) + " (BF01 < 1/3 = evidence for a difference)"],
        ["tests_reported", int(rep.sum()), f"of {len(T)} (R15: every expected count >= 5)"],
        ["bh_below_05", int((Tr.p_bh.astype(float) < 0.05).sum()), "; ".join(f"{r.line} {r.item} z {r.z:+.2f}" for r in Tr[Tr.p_bh.astype(float) < 0.05].itertuples()) or "none"],
        ["p_below_05", int((Tr.p_trend < 0.05).sum()), "; ".join(f"{r.line} {r.item} z {r.z:+.2f}" for r in Tr[Tr.p_trend < 0.05].itertuples()) or "none"],
        ["teaching_items", f"up {int((teach.z > 0).sum())}; down {int((teach.z < 0).sum())}; beyond BH {int((teach.p_bh.astype(float) < 0.05).sum())}", "Q13_4, Q13_5, Q13_6, Q13_8, Q13_9 × 2 lines (reported tests)"],
        ["directions", f"up {int((Tr.z > 0).sum())}; down {int((Tr.z < 0).sum())}", "all reported tests"],
        ["q13_3_by_band", "; ".join(f"{r.band} {r.share:.2f} (n {r.n}{'' if r.tested else ', not tested'})" for r in B[B.item == "Q13_3"].itertuples()), "share 'Important, and a differentiator'"],
    ])

    # ---- visual: two panels (employees, revenue); each item a line across tested bands; Q13_3 bold with Wilson intervals; teaching items dashed
    lc.setup_plot()
    fig, axes = plt.subplots(1, 2, figsize=(15.5, 7), gridspec_kw={"width_ratios": [3, 4]})
    marks = ["o", "s", "D", "^", "v", "P", "X", "<", ">"]
    for ax, (line, cs) in zip(axes, LINES.items()):
        tested = [c for c in cs if lc.usable(c, coh)]
        x = np.arange(len(tested))
        labs = []
        for j, it in enumerate(ITEMS):
            b = B[(B.line == line) & (B.item == it) & B.tested].set_index("cohort").loc[tested]
            t = T[(T.line == line) & (T.item == it)].iloc[0]
            if it == "Q13_3":
                ax.errorbar(x, b.share, yerr=[b.share - b.wilson_lo, b.wilson_hi - b.share], color=lc.C2, lw=2.6, marker=marks[j], ms=8, capsize=4, zorder=4,
                            mec=lc.INK)
            else:
                ax.plot(x, b.share, color=lc.C1 if it in TEACH else lc.MUTED, ls="--" if it in TEACH else ":", lw=1.1, marker=marks[j], ms=5, mfc="white", mec=lc.INK)
            tag = f"{it} {SHORTLAB[it][:30]} · z {t.z:+.1f}" + ("" if t.expected_ok_R15 else " (R15: not reported)")
            labs.append([float(b.share.iloc[-1]), tag, it])
        labs.sort(key=lambda r: r[0])
        ypos = [r[0] for r in labs]
        for k in range(1, len(ypos)):          # spread labels so none overlap (min gap 0.03), positions only — values stay in the data file
            ypos[k] = max(ypos[k], ypos[k - 1] + 0.03)
        for (v, tag, it), yl in zip(labs, ypos):
            ax.plot([x[-1] + 0.03, x[-1] + 0.12], [v, yl], color=lc.GRID, lw=0.6)
            ax.text(x[-1] + 0.14, yl, tag, fontsize=7, va="center", fontweight="bold" if it == "Q13_3" else "normal")
        ax.set_xticks(x)
        ax.set_xticklabels([f"{BANDLAB[c]}\n(n {int(coh.loc[c, 'n_i'])})" for c in tested], fontsize=8)
        ax.set_xlim(-0.3, len(tested) - 1 + 2.3)
        ax.set_ylim(0, 1.0)
        ax.set_ylabel("share answering 'Important, and a differentiator'")
        skipped = [c for c in cs if not lc.usable(c, coh)]
        sub = f" — bands below 25 not tested: {', '.join(BANDLAB[c] for c in skipped)}" if skipped else ""
        ax.set_title(f"Along {line}{sub}", loc="left", fontsize=9)
    hd = [plt.Line2D([], [], color=lc.C2, lw=2.6, marker="D", mec=lc.INK, label="Q13_3 business problems (primary, Wilson 95%)"),
          plt.Line2D([], [], color=lc.C1, ls="--", marker="o", mfc="white", mec=lc.INK, label="teaching items (Q13_4, _5, _6, _8, _9)"),
          plt.Line2D([], [], color=lc.MUTED, ls=":", marker="o", mfc="white", mec=lc.INK, label="other items (Q13_1, _2, _7)")]
    axes[0].legend(handles=hd, fontsize=7.5, frameon=False, loc="lower left")
    fig.suptitle(f"As the customer grows, is the business problem in the room more often what sets a vendor apart? Primary test (employees, Q13_3): z {prim.z:+.2f}, p {prim.p_trend:.3f}",
                 x=0.01, ha="left", fontsize=11)
    fig.tight_layout(rect=(0, 0.06, 1, 0.95))
    lc.footer(fig, f"{OID} · LM06 Cochran–Armitage trend (Cochran 1954; Armitage 1955), reading fixed before results; BH across the reported tests; R15 checked · LM31 Bayes factor beside it · "
              "z labels per item · counts reconstructed from rounded shares · groups, not people (R07)", y=0.02)
    lc.save(fig, f"{OID}_trend.svg")
    print(open(lc.OUT / f"{OID}_summary.csv").read())


if __name__ == "__main__":
    main()
