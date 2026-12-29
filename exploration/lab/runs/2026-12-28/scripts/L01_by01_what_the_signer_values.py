#!/usr/bin/env python3
"""L20261228-01 — BY01 posterior for a share, mirrored across the line between what decision-makers RECEIVE and what they VALUE: PT103
found that those who authorize purchases sit on the better side of those outside the stage in about eight readings of ten from the meeting
to the case, while those who choose vendors sit even. Reflected to the valued side: does each decision stage — the signer above all — VALUE
something different from the decision-makers outside it?

Lead (2026-12-27, 'where to look next', PT103): 'mirror it — do the stage groups value different things (Q11, Q13) as well as receive
different things? Descriptive only (overlapping groups).'
Design (stated before results): 37 valued readings, one cut each, named here: Baseline Q1_1 … Q1_10 (qualities that make a vendor strategic,
share selecting); Access Q7_1 … Q7_7 (reasons for taking an appointment, share selecting); Agree Q11_1 … Q11_6 (what makes a meeting
valuable, share selecting); Vision Q13_1 … Q13_9 ('Important, and a differentiator', option 3); Case Q19_1, Q19_2, Q19_3, Q19_5, Q19_6
('Very important', option 1). 'Other' options left out. Groups: the five S5 stages (all decision-makers) and the five S6 IT stages
(business decision-makers), each set against the decision-makers outside it in the same table: counts derived within one item as table total
− group (R01: one item at a time). Posterior Beta(1 + k, 1 + n − k) (uniform prior; Gelman et al. 2013). Reading per item: posterior mean
difference stage − outside, and whether the two 95% intervals separate. Summary per stage: median absolute difference over the 37 (how far the
stage's valued profile departs from those outside it), the items it values most more and most less. Stage groups overlap (R06): no test, no
stage compared with another. No prediction is made about direction: the question is whether the valued side moves at all where the received
side did (PT103).
Rules: one item per reading (R01); overlapping groups described, never tested (R06); groups, not people (R07). No respondent is given a role
level or stakeholder type: stage groups are published table columns. The study date is not used.
Writes outputs/L20261228-01_readings.csv, _stages.csv, _valued.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-28/scripts/L01_by01_what_the_signer_values.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261228-01"
READ = ([(f"Q1_{i}", "Baseline", None, "selected") for i in range(1, 11)] + [(f"Q7_{i}", "Access", None, "selected") for i in range(1, 8)]
        + [(f"Q11_{i}", "Agree", None, "selected") for i in range(1, 7)] + [(f"Q13_{i}", "Vision", [3], "Important, and a differentiator") for i in range(1, 10)]
        + [(f"Q19_{i}", "Case", [1], "Very important") for i in (1, 2, 3, 5, 6)])
GATES = ["Baseline", "Access", "Agree", "Vision", "Case"]


def main():
    gp, coh, qm = lc.gate_profile(), lc.cohorts(), lc.question_map()
    assert len(READ) == 37
    stages = [c for c in coh.index if coh.loc[c, "dimension_id"] in ("D-STAGE", "D-STAGE-BUS")]
    rows = []
    for g in stages:
        s5 = coh.loc[g, "dimension_id"] == "D-STAGE"
        tbl = "S5 (all decision-makers)" if s5 else "S6 (business decision-makers, IT stages)"
        for it, gate, o, cut in READ:
            k1, n1 = lc.k_of(gp, it, g, o)
            ka, na = lc.k_of(gp, it, lc.ALL if s5 else "C-FUNCTION-BDM", o)
            k2, n2 = ka - k1, na - n1
            if n2 <= 0:
                continue
            a, b = lc.beta_post(k1, n1), lc.beta_post(k2, n2)
            rows.append({"table": tbl, "stage": g, "label": coh.loc[g, "label"], "item": it, "item_text": lc.item_text(it, qm), "gate": gate, "cut": cut,
                         "n_stage": n1, "k_stage": k1, "n_outside": n2, "k_outside": k2,
                         "mean_stage": round(a["mean"], 4), "lo_stage": round(a["lo"], 4), "hi_stage": round(a["hi"], 4),
                         "mean_outside": round(b["mean"], 4), "lo_outside": round(b["lo"], 4), "hi_outside": round(b["hi"], 4),
                         "difference": round(a["mean"] - b["mean"], 4), "separated": bool(a["lo"] > b["hi"] or b["lo"] > a["hi"]), "combo_id": f"BY01:{it}"})
    R = pd.DataFrame(rows)
    lc.write_csv(R, f"{OID}_readings.csv")
    S = []
    for (tbl, g, lab), d in R.groupby(["table", "stage", "label"], sort=False):
        d = d.sort_values(["difference", "item"])
        S.append({"table": tbl, "stage": g, "label": lab, "readings": len(d), "n_stage": int(d.n_stage.median()), "n_outside": int(d.n_outside.median()),
                  "median_abs_difference": round(float(d.difference.abs().median()), 4), "max_abs_difference": round(float(d.difference.abs().max()), 4),
                  "values_more": int((d.difference > 0).sum()), "separated": int(d.separated.sum()),
                  "top_more": "; ".join(f"{r.item} {r.difference:+.3f}" for r in d.iloc[::-1].head(3).itertuples()),
                  "top_less": "; ".join(f"{r.item} {r.difference:+.3f}" for r in d.head(3).itertuples()),
                  **{f"median_abs_{gt}": round(float(d[d.gate == gt].difference.abs().median()), 4) for gt in GATES}})
    S = pd.DataFrame(S)
    lc.write_csv(S, f"{OID}_stages.csv")
    s5, s6 = S[S.table.str.startswith("S5")], S[S.table.str.startswith("S6")]

    def line(df):
        return "; ".join(f"{r.label}: median abs. difference {r.median_abs_difference:.3f} (max {r.max_abs_difference:.3f}; apart {r.separated}; outside n≈{r.n_outside})" for r in df.itertuples())
    auth = s5[s5.stage == "C-STAGE-AUTHORIZING-PURCHASES"].iloc[0]
    cho = s5[s5.stage == "C-STAGE-CHOOSING-RECOMMENDING-VENDOR"].iloc[0]
    auth6 = s6[s6.stage == "C-STAGE-BUS-AUTHORIZING-PURCHASES"].iloc[0]
    lc.write_summary(OID, [
        ["readings", int(len(R)), f"37 valued readings × {len(stages)} stage groups (each against the decision-makers outside it in its own table)"],
        ["s5_profiles", line(s5), "S5, all decision-makers: how far each stage's valued profile departs from those outside it"],
        ["s6_profiles", line(s6), "S6, business decision-makers' IT stages (outside = other business decision-makers)"],
        ["authorizers", f"S5 median abs. difference {auth.median_abs_difference:.3f}, apart {auth.separated} of 37; S6 median abs. difference {auth6.median_abs_difference:.3f}, apart {auth6.separated}",
         f"values more: {auth.top_more} | values less: {auth.top_less}"],
        ["choosers", f"S5 median abs. difference {cho.median_abs_difference:.3f}, apart {cho.separated} of 37", f"values more: {cho.top_more} | values less: {cho.top_less}"],
        ["separated_total", int(R.separated.sum()), f"of {len(R)} readings, the two 95% intervals apart: " + ("; ".join(f"{r.label[:24]} {r.item} {r.difference:+.3f}" for r in R[R.separated].itertuples()) or "none")],
        ["largest_abs", "; ".join(f"{r.label[:24]} {r.item} {r.difference:+.3f}" for r in R.reindex(R.difference.abs().sort_values(ascending=False).index).head(5).itertuples()), "five largest departures of any stage from those outside it"],
        ["by_gate_s5", "; ".join(f"{gt} {np.median(R[(R.table.str.startswith('S5')) & (R.gate == gt)].difference.abs()):.3f}" for gt in GATES), "median absolute difference over the S5 stages, by gate"],
    ])

    # ---- visual: heat-strip, stages (rows) × 37 valued items (columns), signed difference as a number in every cell; shading + sign glyph
    lc.setup_plot()
    fig, ax = plt.subplots(figsize=(17, 6.6))
    items = [it for it, _, _, _ in READ]
    lim = 0.15
    for y, r in enumerate(S.itertuples()):
        d = R[R.stage == r.stage].set_index("item")
        for x, it in enumerate(items):
            if it not in d.index:
                continue
            v = float(d.loc[it, "difference"])
            sh = min(abs(v) / lim, 1.0)
            fc = (1 - 0.55 * sh, 1 - 0.35 * sh, 1 - 0.05 * sh) if v > 0 else (1 - 0.05 * sh, 1 - 0.4 * sh, 1 - 0.6 * sh)
            ax.add_patch(plt.Rectangle((x - 0.48, y - 0.45), 0.96, 0.9, facecolor=fc, edgecolor=lc.INK if d.loc[it, "separated"] else lc.GRID, lw=1.6 if d.loc[it, "separated"] else 0.4))
            ax.text(x, y, f"{v * 100:+.0f}", ha="center", va="center", fontsize=6.4)
        ax.text(len(items) - 0.2, y, f"median abs. diff. {r.median_abs_difference * 100:.1f} pts · apart {r.separated}", va="center", fontsize=7.4)
    x0 = -0.5
    for gt in GATES:
        k = sum(1 for _, g2, _, _ in READ if g2 == gt)
        ax.text(x0 + k / 2, -0.85, gt, ha="center", fontsize=8.5, fontweight="bold")
        x0 += k
        ax.axvline(x0, color=lc.INK, lw=0.6, ls=":")
    ax.axhline(len(s5) - 0.5, color=lc.INK, lw=0.8)
    ax.set_xticks(range(len(items)))
    ax.set_xticklabels(items, rotation=90, fontsize=7)
    ax.set_yticks(range(len(S)))
    ax.set_yticklabels([f"{'S5' if r.table.startswith('S5') else 'S6'} · {lc.short(r.label, 28)} (n {r.n_stage}, outside ≈{r.n_outside})" for r in S.itertuples()], fontsize=8)
    ax.set_xlim(-0.6, len(items) + 4.5)
    ax.set_ylim(len(S) - 0.5, -1.2)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.tick_params(length=0)
    ax.set_title("Mirror of PT103: does each decision stage VALUE something different from the decision-makers outside it? (cells: stage − outside, percentage points; "
                 "+ blue-ish = values more, − orange-ish = values less; heavy border = 95% intervals apart)", loc="left", fontsize=9.5)
    lc.footer(fig, f"{OID} · BY01 beta-binomial posteriors (uniform prior), descriptive · 37 valued readings named before results · stage groups overlap: no test, no stage compared "
              "with another (R06) · outside = table total − stage, within one item (R01) · Q13 'Important, and a differentiator'; Q19 'Very important'; Q1, Q7, Q11 share selecting · "
              "groups, not people (R07)", y=0.02)
    lc.save(fig, f"{OID}_valued.svg")
    print(open(lc.OUT / f"{OID}_summary.csv").read())


if __name__ == "__main__":
    main()
