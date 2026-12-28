#!/usr/bin/env python3
"""L20261227-03 — BY01 posterior for a share, read from the vendor's own vantage (identity): the vendor maps the buying committee and
aims at the economic buyer. Do the decision-makers in each decision stage — and above all those who authorize purchases — receive a better
experience from the meeting to the case than the decision-makers outside that stage?

Lead (2026-12-26, 'where to look next', PT96): which level carries the worse experience moves with function; 'read the same curves for the
decision stages (S5) as overlapping groups, descriptively'. Rotation of the persona key from title to decision role, taken as the vendor
takes it (identity: the buying-committee map, lexicon L18 buying committee; L22 economic buyer).
Design (stated before results): the 42 receiving readings of L20261225-07 / L20261226-01, unchanged (21 items Agree → Case, two cut-points
each, oriented so higher = the better experience; orientation INFERRED, carried; read from inputs/from_2026-12-26/L20261226-01_specs.csv).
Groups: the five decision stages of S5 (D-STAGE: setting or managing budgets 255, requirements definition 226, choosing / recommending vendors
256, authorizing purchases 207, RFP management 148) and, beside them, the five IT stages business decision-makers take part in (S6, D-STAGE-BUS,
74–96). Each stage group is set against the decision-makers outside it in the same table: counts derived within one item as all − group
(R01: one item at a time). Posterior Beta(1 + k, 1 + n − k) for both (uniform prior; Gelman et al. 2013); reading = whether the stage group's
posterior mean is on the better side and whether the two 95% intervals separate. Stage groups overlap (one person sits in several), so no test
is made (R06) and no stage is compared with another; the derived 'outside' groups are small for the largest stages (63–171). Prediction from
the vendor's map (stated before results): those who authorize purchases sit on the better side in most readings.
Rules: one item per reading (R01); overlapping groups described, never tested (R06); groups, not people (R07). No respondent is given a role
level or stakeholder type: stage groups are published table columns. The study date is not used.
Writes outputs/L20261227-03_readings.csv, _stages.csv, _committee.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-27/scripts/L03_by01_the_buying_committee_key.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261227-03"
SPECS = "exploration/lab/runs/2026-12-27/inputs/from_2026-12-26/L20261226-01_specs.csv"
CUTOPTS = {  # cut label (carried, VERBATIM from the 2026-12-26 specification file) -> options, per item family (orientation INFERRED, carried)
    "Frequently": [4], "Frequently or occasionally": [3, 4], "Agree or strongly agree": [3, 4], "Strongly agree": [4],
    "Disagree or strongly disagree (item against the material)": [1, 2], "Strongly disagree (item against the material)": [1],
    "options 3–5": [3, 4, 5], "options 4–5": [4, 5], "options 1–3": [1, 2, 3], "options 1–2": [1, 2]}


def main():
    gp, coh = lc.gate_profile(), lc.cohorts()
    sp = lc.rd(SPECS)
    reads = list(dict.fromkeys(zip(sp["item"], sp.gate, sp.cut)))
    assert len(reads) == 42, len(reads)
    stages = [c for c in coh.index if coh.loc[c, "dimension_id"] in ("D-STAGE", "D-STAGE-BUS")]
    rows = []
    for g in stages:
        tbl = "S5 (all decision-makers)" if coh.loc[g, "dimension_id"] == "D-STAGE" else "S6 (business decision-makers, IT stages)"
        for it, gate, cut in reads:
            o = CUTOPTS[cut]
            k1, n1 = lc.k_of(gp, it, g, o)
            if coh.loc[g, "dimension_id"] == "D-STAGE":
                ka, na = lc.k_of(gp, it, lc.ALL, o)
            else:
                ka, na = lc.k_of(gp, it, "C-FUNCTION-BDM", o)
            k2, n2 = ka - k1, na - n1
            if n2 <= 0:
                continue
            a, b = lc.beta_post(k1, n1), lc.beta_post(k2, n2)
            rows.append({"table": tbl, "stage": g, "label": coh.loc[g, "label"], "item": it, "gate": gate, "cut": cut, "n_stage": n1, "k_stage": k1,
                         "n_outside": n2, "k_outside": k2, "mean_stage": round(a["mean"], 4), "lo_stage": round(a["lo"], 4), "hi_stage": round(a["hi"], 4),
                         "mean_outside": round(b["mean"], 4), "lo_outside": round(b["lo"], 4), "hi_outside": round(b["hi"], 4),
                         "difference": round(a["mean"] - b["mean"], 4), "better_side": a["mean"] > b["mean"],
                         "separated": bool(a["lo"] > b["hi"] or b["lo"] > a["hi"]), "combo_id": f"BY01:{it}"})
    R = pd.DataFrame(rows)
    lc.write_csv(R, f"{OID}_readings.csv")
    S = (R.groupby(["table", "stage", "label"], sort=False)
         .agg(readings=("item", "size"), n_stage=("n_stage", "median"), n_outside=("n_outside", "median"), better=("better_side", "sum"),
              median_difference=("difference", "median"), separated_better=("separated", lambda s: int((s & R.loc[s.index, "better_side"]).sum())),
              separated_worse=("separated", lambda s: int((s & ~R.loc[s.index, "better_side"]).sum())))
         .reset_index())
    S["share_better"] = (S.better / S.readings).round(3)
    lc.write_csv(S, f"{OID}_stages.csv")
    s5, s6 = S[S.table.str.startswith("S5")], S[S.table.str.startswith("S6")]
    auth = s5[s5.stage == "C-STAGE-AUTHORIZING-PURCHASES"].iloc[0]
    auth6 = s6[s6.stage == "C-STAGE-BUS-AUTHORIZING-PURCHASES"].iloc[0]

    def line(df):
        return "; ".join(f"{r.label} better in {r.share_better:.2f} (median {r.median_difference:+.3f}; intervals apart: better {r.separated_better} / worse {r.separated_worse}; outside n≈{int(r.n_outside)})"
                         for r in df.itertuples())
    by_gate = R[R.table.str.startswith("S5")].groupby(["label", "gate"], sort=False).better_side.mean().unstack()
    lc.write_summary(OID, [
        ["readings", int(len(R)), f"42 readings × {len(stages)} stage groups (each against the decision-makers outside it in its own table)"],
        ["s5_stages", line(s5), "S5, all decision-makers: share of 42 readings on the better side"],
        ["s6_stages", line(s6), "S6, business decision-makers' IT stages (outside = other business decision-makers)"],
        ["authorizers", f"S5 better in {auth.share_better:.2f}; S6 better in {auth6.share_better:.2f}", f"prediction from the vendor's map: better side in most readings — {'held' if auth.share_better > 0.5 and auth6.share_better > 0.5 else 'not held'}"],
        ["separated_total", f"better {int(S.separated_better.sum())}; worse {int(S.separated_worse.sum())}", f"of {len(R)} readings, the two 95% intervals apart"],
        ["by_gate_s5", "; ".join(f"{lab}: " + ", ".join(f"{gt} {v:.2f}" for gt, v in by_gate.loc[lab].items()) for lab in by_gate.index), "share of readings on the better side, by gate"],
        ["best_and_worst_reading_authorizers", "; ".join(f"{r.item} {r.cut[:22]} {r.difference:+.3f}" for r in R[R.stage == 'C-STAGE-AUTHORIZING-PURCHASES'].sort_values(['difference', 'item']).iloc[[0, 1, -2, -1]].itertuples()), "two most negative, two most positive"],
    ])

    # ---- visual: per stage group, the 42 differences as a strip, median marked; two tables stacked
    lc.setup_plot()
    fig, ax = plt.subplots(figsize=(13, 7.2))
    order = list(S.itertuples())
    gm = {"Agree": "o", "Vision": "s", "Case": "D"}
    for y, r in enumerate(order):
        d = R[R.stage == r.stage]
        jit = (np.arange(len(d)) % 7 - 3) * 0.045
        for (gt, m) in gm.items():
            dd = d[d.gate == gt]
            ax.scatter(dd.difference, y + jit[: len(d)][d.gate.values == gt], marker=m, s=18, facecolor="white", edgecolor=lc.C1 if r.table.startswith("S5") else lc.C2, lw=0.8)
        ax.plot([r.median_difference] * 2, [y - 0.32, y + 0.32], color=lc.INK, lw=2.2)
        ax.text(0.205, y, f"better in {r.better}/{r.readings} · apart {r.separated_better}↑ {r.separated_worse}↓", va="center", fontsize=7.6)
    ax.axvline(0, color=lc.MUTED, lw=0.8, ls="--")
    ax.axhline(len(s5) - 0.5, color=lc.INK, lw=0.6, ls=":")
    ax.set_yticks(range(len(order)))
    ax.set_yticklabels([f"{'S5' if r.table.startswith('S5') else 'S6'} · {lc.short(r.label, 30)} (n {int(r.n_stage)}, outside ≈{int(r.n_outside)})" for r in order], fontsize=8)
    ax.set_ylim(len(order) - 0.5, -0.6)
    ax.set_xlim(-0.2, 0.33)
    ax.set_xlabel("posterior mean share: stage group − decision-makers outside it (42 receiving readings; > 0 = the stage group is better served)")
    hd = [plt.Line2D([], [], marker=m, ls="", markerfacecolor="white", markeredgecolor=lc.INK, label=gt) for gt, m in gm.items()]
    hd.append(plt.Line2D([], [], color=lc.INK, lw=2.2, label="median of 42"))
    ax.legend(handles=hd, fontsize=7.6, frameon=False, loc="lower left", ncol=4, bbox_to_anchor=(0, -0.2))
    ax.set_title("The vendor's buying-committee map: are those who authorize purchases — or any decision stage — better served from the meeting to the case than those outside it?",
                 loc="left", fontsize=10)
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    lc.footer(fig, f"{OID} · BY01 beta-binomial posteriors (uniform prior), descriptive · stage groups overlap: no test, no stage compared with another (R06) · outside = table total − "
              "stage, within one item (R01) · 42 readings and orientation carried from L20261226-01 (INFERRED) · groups, not people (R07)", y=0.01)
    lc.save(fig, f"{OID}_committee.svg")
    print(open(lc.OUT / f"{OID}_summary.csv").read())


if __name__ == "__main__":
    main()
