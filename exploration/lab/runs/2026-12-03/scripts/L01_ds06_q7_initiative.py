#!/usr/bin/env python3
"""L20261203-01 — DS06 rank items within one question, on Q7 (Access): why decision-makers take an appointment.

Combination: DS06:Q7_1+Q7_2+Q7_3+Q7_4+Q7_5+Q7_6+Q7_7+Q7_8 (valid.csv, status valid).
Operation: INVERSION. The vendor's vocabulary for this moment (asymmetry_lexicon L08, L09: 'intent signal', 'meeting set',
'qualified lead') puts the salesperson's action at the centre. Here each reason is read from the decision-maker's side:
who holds the initiative when the meeting is granted — the decision-maker's own state, or the salesperson's action.
The initiative classification of each reason is INFERRED (stated in the data file, one line each).
Groups: all respondents, plus function and combined level (non-overlapping within each dimension; n >= 25 only).
Unit: share of people choosing the reason (several answers allowed; shares do not add to 100%, R03 respected — no partition).
Usage: python3 -I exploration/lab/runs/2026-12-03/scripts/L01_ds06_q7_initiative.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261203-01"
ITEMS = ["Q7_1", "Q7_2", "Q7_3", "Q7_4", "Q7_5", "Q7_6", "Q7_7"]  # Q7_8 'Other' left out of the ranking (open category)
# INFERRED: who holds the initiative in each reason, read from the item wording (VERBATIM labels in question_map.csv)
INITIATIVE = {
    "Q7_1": ("decision-maker's state", "already looking: the need existed before the vendor arrived"),
    "Q7_2": ("salesperson's action", "the vendor addressed a problem the decision-maker has"),
    "Q7_3": ("salesperson's action", "the vendor addressed a problem the decision-maker has"),
    "Q7_4": ("third party", "a trusted colleague made the introduction"),
    "Q7_5": ("decision-maker's state", "timing: the decision-maker's calendar and moment"),
    "Q7_6": ("history", "a prior meeting with the vendor"),
    "Q7_7": ("salesperson's action", "a compelling conversation with the person who scheduled it"),
}
GROUPS = [lc.ALL, "C-FUNCTION-ITDM", "C-FUNCTION-BDM", "C-LEVEL-C-LEVEL", "C-LEVEL-VICE-PRESIDENT", "C-LEVEL-DIRECTOR", "C-LEVEL-MANAGER"]


def main():
    gp, coh, dims = lc.gate_profile(), lc.cohorts(), lc.dimensions()
    qm = lc.rd("01_instrument_reconstruction/question_map.csv").set_index("item_id")
    rows = []
    for c in GROUPS:
        for it in ITEMS:
            r = gp[(gp["item"] == it) & (gp.cohort == c)].iloc[0]
            rows.append({"cohort": c, "group": lc.label(c, coh, dims), "n": int(coh.loc[c, "n_i"]), "usable": lc.usable(c, coh),
                         "item": it, "label_verbatim": qm.loc[it, "item_label"], "share": round(float(r.share_f), 4),
                         "initiative_INFERRED": INITIATIVE[it][0], "initiative_reason": INITIATIVE[it][1]})
    D = pd.DataFrame(rows)
    D["rank_in_group"] = D.groupby("cohort").share.rank(ascending=False, method="min").astype(int)
    D = D.sort_values(["cohort", "rank_in_group", "item"]).reset_index(drop=True)
    lc.write_csv(D, f"{OID}_q7_ranks.csv")

    # ---- visual: all respondents, ranked; hatching marks the salesperson's-action reasons (not colour alone)
    lc.setup_plot()
    A = D[D.cohort == lc.ALL].sort_values("share")
    fig, ax = plt.subplots(figsize=(9, 4.8))
    for i, r in enumerate(A.itertuples()):
        sp = r.initiative_INFERRED == "salesperson's action"
        ax.barh(i, r.share * 100, color=lc.C2 if sp else lc.C1, hatch="///" if sp else None, edgecolor=lc.INK, linewidth=0.6)
        ax.text(r.share * 100 + 1, i, f"{r.share:.0%}  · rank {r.rank_in_group}", va="center", fontsize=9)
    lab = [f"{r.label_verbatim[:62]}{'…' if len(r.label_verbatim) > 62 else ''}" for r in A.itertuples()]
    ax.set_yticks(range(len(A)), lab, fontsize=8.5)
    ax.set_xlim(0, 85)
    ax.set_xlabel("Share of all 319 respondents choosing the reason (several answers allowed)")
    ax.set_title("Why decision-makers take an appointment (Q7, Access) — read from their side", loc="left", fontsize=11)
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(facecolor=lc.C1, edgecolor=lc.INK, label="decision-maker's state, third party or history"),
                       Patch(facecolor=lc.C2, edgecolor=lc.INK, hatch="///", label="salesperson's action (INFERRED)")],
              loc="lower right", fontsize=8, frameon=False)
    lc.footer(fig, f"{OID} · DS06 rank items within one question (Agresti 2013) · data: 04_analytics_library/outputs/T01/gate_profile.csv · "
              "unit: share of people · group-level only · initiative labels INFERRED · 'Other' (Q7_8) not ranked")
    lc.save(fig, f"{OID}_q7_ranks.svg")
    print(OID, A.sort_values("share", ascending=False)[["item", "share"]].values.tolist())


if __name__ == "__main__":
    main()
