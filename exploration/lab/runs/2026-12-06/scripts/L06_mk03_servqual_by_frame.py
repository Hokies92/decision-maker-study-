#!/usr/bin/env python3
"""L20261206-06 — MK03 SERVQUAL dimensions: which service dimensions do decision-makers write about when they name what sets a
vendor apart in the abstract (Q21), and when they recall their best and worst sales teams and relationships (Q22–Q25)?

Question: a product-centric vendor competes on what can be shown — the product, the demo, the material (SERVQUAL 'tangibles').
Which of the five service dimensions do decision-makers actually write about, and does the profile change between the abstract
question and remembered relationships, and between best and worst?
Method: MK03 SERVQUAL dimensions (Parasuraman, Zeithaml & Berry 1988) as a lens on the Phase 5 'servqual' codes
(05_open_ended/codes.csv; INFERRED in source; agreement checked in P5.S06). Unit: answer. For each frame — 'differentiator'
(Q21), 'best' (Q22, Q24), 'worst' (Q23, Q25) — the share of coded answers carrying each dimension (an answer may carry two;
shares are not summed), Wilson 95% intervals. Two mirrors are called separated only beyond 1.96 × the worst-case standard error
(sd_a/√n_a + sd_b/√n_b, valid whatever the dependence — the same people answer every frame): best vs worst, and abstract
(Q21) vs remembered best. Written answers only (R08); no respondent is given a role level or stakeholder type.
Operation: inversion (the vendor's tangible offer against the dimensions decision-makers write about) and mirror (best vs worst;
abstract vs remembered).
Combination: MK03:CODE:servqual (valid.csv).
Writes outputs/L20261206-06_servqual_by_frame.csv, outputs/L20261206-06_servqual_profile.svg, outputs/L20261206-06_summary.csv.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261206-06"
DIMS = ["S-TANGIBLES", "S-RELIABILITY", "S-RESPONSIVENESS", "S-ASSURANCE", "S-EMPATHY", "S-NONE"]
FRAMES = [("differentiator", "Q21 what differentiates (abstract)"), ("best", "Q22 + Q24 best"), ("worst", "Q23 + Q25 worst")]


def sep(a, na, b, nb):
    se = math.sqrt(a * (1 - a)) / math.sqrt(na) + math.sqrt(b * (1 - b)) / math.sqrt(nb)
    return round((a - b) * 100, 1), round(se * 100, 2), bool(abs(a - b) > 1.96 * se)


def main():
    c = lc.rd("05_open_ended/codes.csv")
    fr = lc.rd("05_open_ended/coding_frame.csv").set_index("code")
    s = c[(c.layer == "servqual") & c.frame.isin([f for f, _ in FRAMES])]
    rows = []
    for f, flab in FRAMES:
        x = s[s.frame == f]
        n = x.answer_id.nunique()
        for d in DIMS:
            k = x[x.code == d].answer_id.nunique()
            lo, hi = lc.wilson(k / n, n)
            rows.append({"frame": f, "frame_label": flab, "dimension_code": d, "dimension": fr.loc[d, "label"], "definition_from_frame": fr.loc[d, "definition"],
                         "answers": k, "coded_answers": n, "share": round(k / n, 4), "wilson_lo": round(lo, 4), "wilson_hi": round(hi, 4)})
    D = pd.DataFrame(rows)
    for d in DIMS:
        g = {f: D[(D.frame == f) & (D.dimension_code == d)].iloc[0] for f, _ in FRAMES}
        bw = sep(g["best"].share, g["best"].coded_answers, g["worst"].share, g["worst"].coded_answers)
        ab = sep(g["differentiator"].share, g["differentiator"].coded_answers, g["best"].share, g["best"].coded_answers)
        D.loc[D.dimension_code == d, "best_minus_worst_pts"] = bw[0]
        D.loc[D.dimension_code == d, "best_vs_worst_separated"] = bw[2]
        D.loc[D.dimension_code == d, "abstract_minus_best_pts"] = ab[0]
        D.loc[D.dimension_code == d, "abstract_vs_best_separated"] = ab[2]
    lc.write_csv(D, f"{OID}_servqual_by_frame.csv")

    def v(f, d):
        return D[(D.frame == f) & (D.dimension_code == d)].iloc[0]

    one = D[D.frame == "best"]
    lc.write_summary(OID, [
        ["coded_answers", "; ".join(f"{f} {v(f, 'S-EMPATHY').coded_answers}" for f, _ in FRAMES), "answers coded on the SERVQUAL layer"],
        ["empathy", "; ".join(f"{f} {v(f, 'S-EMPATHY').share:.4f}" for f, _ in FRAMES), "caring, individualised attention"],
        ["assurance", "; ".join(f"{f} {v(f, 'S-ASSURANCE').share:.4f}" for f, _ in FRAMES), "knowledge and courtesy; trust"],
        ["responsiveness", "; ".join(f"{f} {v(f, 'S-RESPONSIVENESS').share:.4f}" for f, _ in FRAMES), ""],
        ["reliability", "; ".join(f"{f} {v(f, 'S-RELIABILITY').share:.4f}" for f, _ in FRAMES), ""],
        ["tangibles", "; ".join(f"{f} {v(f, 'S-TANGIBLES').share:.4f}" for f, _ in FRAMES), "materials, presentations, the product"],
        ["none", "; ".join(f"{f} {v(f, 'S-NONE').share:.4f}" for f, _ in FRAMES), ""],
        ["best_vs_worst_separated", "; ".join(f"{r.dimension} {r.best_minus_worst_pts:+} pts" for r in one[one.best_vs_worst_separated].itertuples()) or "none",
         "beyond 1.96 × worst-case SE"],
        ["abstract_vs_best_separated", "; ".join(f"{r.dimension} {r.abstract_minus_best_pts:+} pts" for r in one[one.abstract_vs_best_separated].itertuples()) or "none",
         "Q21 minus best; beyond 1.96 × worst-case SE"],
        ["top_dimension_every_frame", "; ".join(f"{f} {D[D.frame == f].sort_values('share', ascending=False).iloc[0].dimension}" for f, _ in FRAMES), ""],
    ])

    # ---- visual: dimension rows, three frames as marked dots with intervals
    lc.setup_plot()
    fig, ax = plt.subplots(figsize=(11.6, 5.0))
    sty = {"differentiator": ("D", lc.MUTED, "white", 0.22), "best": ("o", lc.C1, lc.C1, 0.0), "worst": ("s", lc.C2, "white", -0.22)}
    order = DIMS[::-1]
    for f, flab in FRAMES:
        m, col, fc, dy = sty[f]
        for yi, d in enumerate(order):
            r = v(f, d)
            ax.plot([r.wilson_lo * 100, r.wilson_hi * 100], [yi + dy, yi + dy], color=col, lw=1.2)
            ax.plot(r.share * 100, yi + dy, m, color=col, mfc=fc, ms=6.5, label=f"{flab} (n {r.coded_answers})" if yi == 0 else None)
            ax.text(r.wilson_hi * 100 + 0.8, yi + dy, f"{r.share * 100:.0f}", fontsize=7.2, va="center", color=col)
    for yi, d in enumerate(order):
        r = v("best", d)
        marks = []
        if r.best_vs_worst_separated:
            marks.append("best ≠ worst")
        if r.abstract_vs_best_separated:
            marks.append("abstract ≠ best")
        if marks:
            ax.text(76, yi, "  ·  ".join(marks), fontsize=7.4, va="center", fontweight="bold")
    ax.set_yticks(range(len(order)))
    ax.set_yticklabels([v("best", d).dimension for d in order], fontsize=9)
    ax.set_xlim(0, 96)
    ax.grid(axis="x", color=lc.GRID, lw=0.6)
    ax.set_xlabel("Share of coded answers carrying the dimension (%), Wilson 95% — an answer may carry two")
    ax.legend(loc="upper right", fontsize=8, frameon=True, framealpha=0.95)
    ax.set_title(f"Decision-makers write about empathy ({v('best', 'S-EMPATHY').share * 100:.0f}% of best, {v('worst', 'S-EMPATHY').share * 100:.0f}% of worst answers) "
                 f"and almost never about tangibles ({v('best', 'S-TANGIBLES').share * 100:.0f}% / {v('worst', 'S-TANGIBLES').share * 100:.0f}%)", loc="left", fontsize=10.2)
    lc.footer(fig, f"{OID} · MK03 SERVQUAL dimensions (Parasuraman, Zeithaml & Berry 1988) on Phase 5 codes (INFERRED in source; P5.S06 agreement) · unit: answer · "
              "separated only beyond 1.96 × worst-case SE (same people answer every frame) · written answers only (R08) · the lens is not the SERVQUAL scale", y=-0.02)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    lc.save(fig, f"{OID}_servqual_profile.svg")
    print(pd.read_csv(lc.OUT / f"{OID}_summary.csv").to_string())


if __name__ == "__main__":
    main()
