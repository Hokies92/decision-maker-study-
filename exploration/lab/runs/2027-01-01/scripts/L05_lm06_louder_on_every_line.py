#!/usr/bin/env python3
"""L20270101-05 — LM06 Cochran–Armitage test for trend, used again, on a group-level response-style reading: among decision-makers who answer
on the favourable side of an item, does the share choosing the strongest category rise along an ordered line — and is that 'louder' answer a
property of contact frequency (PT116) or of every line the vendor segments by?

Why (holistic; rotation): PT116 (emerging) reads the customers a vendor meets most as louder, not different. The 2026-12-31 rule-change list
carried a proposal: 'a group-level response-style check (top box minus top two inside one item, along an ordered line) would make the reading
a register method rather than an assembly of DS03 outputs.' SM05 (the register's response-style check; Baumgartner & Steenkamp 2001) needs each
person's answers and cannot run here. The group-level reading that can run, stated before results: inside one item, the strongest category's
share of the favourable half — top box / top two (R01: a ratio inside one item and one format, never across items) — tested for a linear trend
along each ordered line with the Cochran–Armitage test on x = top-box count, n = top-two count per group (the conditional trend: whether the
favourable answers get more emphatic, whatever the size of the favourable half). If PT116 belongs to contact, contact should carry more
positive conditional trends than the other lines; if it is a style of some kinds of respondents, other lines carry it too.
Design (stated before results): every item with a DS03 combination and at least three substantive options: Q3_1–6, Q4_1–4, Q8_1–7, Q9, Q10
(Never → Frequently), Q12_1–9 (Strongly disagree → Strongly agree), Q13_1–9 ('Important, and a differentiator' of 'important'), Q16, Q19_1,
_2, _3, _5, _6 ('Very important' of 'very or somewhat important'; the scale is descending). Lines (groups that do not overlap inside each,
R06; groups n >= 25 only, R05): level (4), company employees (3), company revenue (the four bands with n >= 25), contact frequency (3), what
the company sells to (5, consumers → businesses). Counts reconstructed round(share × base). R15: where an expected count is below 5, the exact
conditional trend test replaces the asymptotic p for lines of up to four groups; a five-group line below R15 is shown, not tested. BH across
every reported test.
Prediction (fixed today, before results): P1 contact frequency carries more positive conditional trends beyond BH than any other line.
Rules: inside one item only (R01); groups, not people (R07): a rising conditional share says the favourable answers of a group are more
emphatic, not that any person answers in a style. No respondent is given a role level or stakeholder type. The study date is not used.
Writes outputs/L20270101-05_tests.csv, _lines.csv, _style.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2027-01-01/scripts/L05_lm06_louder_on_every_line.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20270101-05"
F4 = ([4], [3, 4])
ITEMS = ([(f"Q3_{i}", "Q3", F4) for i in range(1, 7)] + [(f"Q4_{i}", "Q4", F4) for i in range(1, 5)] + [(f"Q8_{i}", "Q8", F4) for i in range(1, 8)]
         + [("Q9", "Q9", F4), ("Q10", "Q10", F4)] + [(f"Q12_{i}", "Q12", F4) for i in range(1, 10)] + [(f"Q13_{i}", "Q13", ([3], [2, 3])) for i in range(1, 10)]
         + [("Q16", "Q16", F4)] + [(f"Q19_{i}", "Q19", ([1], [1, 2])) for i in (1, 2, 3, 5, 6)])
LINES = {"level": "D-LEVEL", "employees": "D-EMPLOYEES", "revenue": "D-REVENUE", "contact": "D-CONTACTFREQ", "sells to": "D-SELLSTO"}


def main():
    gp, coh, qm = lc.gate_profile(), lc.cohorts(), lc.question_map()
    valid = set(lc.rd("06_visualization/inventory/valid.csv").combo_id)
    rows = []
    for ln, d in LINES.items():
        groups = [g for g in lc.ORDERED[d] if lc.usable(g, coh)]
        for it, q, (top, top2) in ITEMS:
            assert f"DS03:{it}" in valid, it
            kt = [lc.k_of(gp, it, g, top)[0] for g in groups]
            k2 = [lc.k_of(gp, it, g, top2)[0] for g in groups]
            if min(k2) == 0:
                continue
            t = lc.cochran_armitage(kt, k2)
            method = "asymptotic"
            p = t["p_trend"]
            if not t["expected_ok"]:
                if len(groups) <= 4:
                    p, method = lc.exact_trend(kt, k2), "exact (R15)"
                else:
                    p, method = float("nan"), "not tested (R15, five groups)"
            rows.append({"line": ln, "item": it, "question": q, "groups": len(groups), "label": lc.item_text(it, qm),
                         "conditional_shares": " → ".join(f"{a / b:.2f}" for a, b in zip(kt, k2)), "favourable_shares": " → ".join(
                             f"{b / lc.base_n(gp, it, g):.2f}" for b, g in zip(k2, groups)),
                         "first": round(kt[0] / k2[0], 4), "last": round(kt[-1] / k2[-1], 4), "z": round(t["z"], 4), "p": round(p, 6) if p == p else np.nan,
                         "p_method": method, "expected_ok": t["expected_ok"], "combo_id": f"DS03:{it}"})
    T = pd.DataFrame(rows)
    rep = T.p.notna()
    T["p_bh"] = np.nan
    T.loc[rep, "p_bh"] = np.round(lc.bh(T.loc[rep, "p"].values), 6)
    T["beyond_bh"] = T.p_bh < 0.05
    lc.write_csv(T, f"{OID}_tests.csv")
    L = (T.groupby("line", sort=False).agg(tests=("item", "size"), reported=("p", lambda s: int(s.notna().sum())), z_positive=("z", lambda s: int((s > 0).sum())),
                                           positive_beyond_bh=("z", lambda s: 0), negative_beyond_bh=("z", lambda s: 0), median_z=("z", "median")).reset_index())
    for i, r in L.iterrows():
        s = T[T.line == r.line]
        L.loc[i, "positive_beyond_bh"] = int((s.beyond_bh & (s.z > 0)).sum())
        L.loc[i, "negative_beyond_bh"] = int((s.beyond_bh & (s.z < 0)).sum())
    L["median_z"] = L.median_z.round(3)
    lc.write_csv(L, f"{OID}_lines.csv")
    Li = L.set_index("line")
    others = Li.drop("contact")
    p1 = "held" if Li.loc["contact", "positive_beyond_bh"] > others.positive_beyond_bh.max() else "not held"
    bb = T[T.beyond_bh].sort_values("p_bh")
    lc.write_summary(OID, [
        ["tests", f"{int(rep.sum())} reported of {len(T)}", f"{len(ITEMS)} items × 5 lines; not tested: {int((~rep).sum())} (R15 on the five-group line)"],
        ["by_line", "; ".join(f"{r.line}: z > 0 {r.z_positive}/{r.tests}, beyond BH + {r.positive_beyond_bh} / − {r.negative_beyond_bh} (median z {r.median_z:+.2f})" for r in L.itertuples()),
         "conditional trend of top box among top two, per line"],
        ["p1_contact_most", p1, f"P1 (fixed today): positive beyond BH — contact {Li.loc['contact', 'positive_beyond_bh']}; " + "; ".join(f"{k} {v}" for k, v in others.positive_beyond_bh.items())],
        ["beyond_bh", f"{len(bb)} of {int(rep.sum())}", "; ".join(f"{r.line} {r.item} {r.conditional_shares} (z {r.z:+.2f}, BH {r.p_bh:.4f})" for r in bb.itertuples()) or "none"],
        ["by_question_contact", "; ".join(f"{q}: z > 0 {int((s.z > 0).sum())}/{len(s)}" for q, s in T[T.line == "contact"].groupby("question", sort=False)), "contact line, per question"],
        ["exact", f"{int((T.p_method == 'exact (R15)').sum())}", "tests where the exact conditional trend test replaced the asymptotic one (R15)"],
    ])

    # ---- visual: z per item (rows) × line (columns) as a signed glyph grid; beyond-BH cells outlined and starred
    lc.setup_plot()
    items = [it for it, _, _ in ITEMS]
    lines = list(LINES)
    fig, ax = plt.subplots(figsize=(10.5, 12))
    for xi, ln in enumerate(lines):
        for yi, it in enumerate(items):
            r = T[(T.line == ln) & (T["item"] == it)]
            if not len(r):
                continue
            r = r.iloc[0]
            z = r.z
            size = min(abs(z), 4) / 4
            fc = lc.C2 if z > 0 else lc.C1
            if r.p_method.startswith("not tested"):
                ax.text(xi - 0.15, yi, "n/t", ha="center", va="center", fontsize=6.5, color=lc.MUTED)
                continue
            ax.add_patch(plt.Rectangle((xi - 0.15 - 0.25 * size - 0.02, yi - 0.36), 0.5 * size + 0.04, 0.72, color=fc, alpha=0.85 if r.beyond_bh else 0.35,
                                       ec=lc.INK if r.beyond_bh else "none", lw=1.2))
            ax.text(xi + 0.16, yi, f"{'+' if z > 0 else '−'}{abs(z):.1f}" + (" *" if r.beyond_bh else ""), va="center", fontsize=6.8,
                    fontweight="bold" if r.beyond_bh else "normal", color=lc.INK)
    ax.set_xticks(range(len(lines)))
    ax.set_xticklabels([f"{ln}\n(+{Li.loc[ln, 'positive_beyond_bh']} / −{Li.loc[ln, 'negative_beyond_bh']} beyond BH)" for ln in lines], fontsize=8)
    ax.xaxis.tick_top()
    ax.set_yticks(range(len(items)))
    ax.set_yticklabels([f"{it} {lc.short(lc.item_text(it, qm), 34)}" for it in items], fontsize=7)
    ax.set_xlim(-0.6, len(lines) - 0.3)
    ax.set_ylim(len(items) - 0.5, -0.6)
    for b in [6, 10, 17, 19, 28, 37, 38]:
        ax.axhline(b - 0.5, color=lc.MUTED, lw=0.5, ls=":")
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.tick_params(length=0)
    zp = ", ".join(f"{k} {v}" for k, v in others.z_positive.items())
    nbb = int(L.positive_beyond_bh.sum() + L.negative_beyond_bh.sum())
    ax.set_title(f"More emphatic further along the line? Items leaning up: contact {Li.loc['contact', 'z_positive']} of 43, {zp} · beyond BH: {nbb}",
                 loc="left", fontsize=10, pad=40)
    lc.footer(fig, f"{OID} · LM06 Cochran–Armitage on top box among top two (inside one item, R01) along each ordered line, low → high · bar width = |z| (capped at 4); "
              "filled with outline and * = beyond BH across all reported tests; orange = rises along the line, blue = falls (sign also printed) · n/t = not tested "
              "(R15, five groups) · groups, not people (R07) · readings INFERRED", y=0.0)
    lc.save(fig, f"{OID}_style.svg")


if __name__ == "__main__":
    main()
