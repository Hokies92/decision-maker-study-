#!/usr/bin/env python3
"""L20261210-06 — MK03 SERVQUAL dimensions, rotated to the two levels of the vendor: when decision-makers write about the sales
TEAMS they find most and least effective (Q22, Q23) and about the PERSON who carries their best and worst relationships (Q24,
Q25), which service dimensions do they write in — reliability, responsiveness, assurance, empathy, tangibles — and does the
profile change with the level, or only with best vs worst?

Method: MK03 SERVQUAL dimensions (Parasuraman, Zeithaml & Berry 1988), used as a lens on written codes, not as the SERVQUAL
scale. Engine combination MK03:CODE:servqual (valid.csv). Codes from 05_open_ended/codes.csv (layer servqual,
Phase 5, consistency-checked in P5.S06). Unit: respondents with a codable answer to the item (an answer carrying a valence code),
share writing each dimension (a respondent can write several). Comparisons: team vs person within best (Q22 vs Q24) and within
worst (Q23 vs Q25), and best vs worst within each level; the same people answer several of these questions, so two shares are
called separated only beyond the worst-case SE (lab_common.frame_sep). Written answers only (R08). No respondent is given a
role level or stakeholder type. Rotation of L20261209-04 (keyness, same four questions) through another method: robustness,
not a new source.
Writes outputs/L20261210-06_servqual.csv, _contrasts.csv, _servqual.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-10/scripts/L06_mk03_servqual_team_vs_person.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261210-06"
ITEMS = {"Q22": ("team", "best"), "Q23": ("team", "worst"), "Q24": ("person", "best"), "Q25": ("person", "worst")}
DIMS = ["S-RELIABILITY", "S-RESPONSIVENESS", "S-ASSURANCE", "S-EMPATHY", "S-TANGIBLES"]
LAB = {"S-RELIABILITY": "Reliability", "S-RESPONSIVENESS": "Responsiveness", "S-ASSURANCE": "Assurance", "S-EMPATHY": "Empathy", "S-TANGIBLES": "Tangibles"}
PAIRS = [("Q22", "Q24", "best: team vs person"), ("Q23", "Q25", "worst: team vs person"), ("Q22", "Q23", "team: best vs worst"), ("Q24", "Q25", "person: best vs worst")]


def main():
    c = lc.rd("05_open_ended/codes.csv")
    c = c[c["item"].isin(ITEMS)]
    base = c[c.layer == "valence"].groupby("item").respid.nunique()
    codable = set(c[c.layer == "valence"].answer_id)
    s = c[(c.layer == "servqual") & c.answer_id.isin(codable)]
    rows = []
    for it, (lvl, fr) in ITEMS.items():
        for d in DIMS:
            k = s[(s["item"] == it) & (s.code == d)].respid.nunique()
            rows.append({"item": it, "level": lvl, "frame": fr, "dimension": d, "dimension_label": LAB[d], "respondents": k, "base_respondents": int(base[it]),
                         "share": round(k / int(base[it]), 4), "combo_id": "MK03:CODE:servqual"})
    D = pd.DataFrame(rows)
    lc.write_csv(D, f"{OID}_servqual.csv")
    X = D.set_index(["item", "dimension"])
    con = []
    for a, b, name in PAIRS:
        for d in DIMS:
            ra, rb = X.loc[(a, d)], X.loc[(b, d)]
            p1, p2, se, sep = lc.frame_sep(ra.respondents, ra.base_respondents, rb.respondents, rb.base_respondents)
            con.append({"contrast": name, "item_a": a, "item_b": b, "dimension": LAB[d], "share_a": round(p1, 4), "share_b": round(p2, 4),
                        "difference_pts": round((p1 - p2) * 100, 1), "worst_case_se_pts": round(se * 100, 1), "separated": sep})
    C = pd.DataFrame(con)
    lc.write_csv(C, f"{OID}_contrasts.csv")
    sep = C[C.separated]
    lead = D.loc[D.groupby("item").share.idxmax()]
    lc.write_summary(OID, [
        ["bases", "; ".join(f"{i} {int(base[i])}" for i in ITEMS), "respondents with a codable answer"],
        ["profile_Q22_team_best", "; ".join(f"{LAB[d]} {X.loc[('Q22', d), 'share'] * 100:.0f}%" for d in DIMS), ""],
        ["profile_Q23_team_worst", "; ".join(f"{LAB[d]} {X.loc[('Q23', d), 'share'] * 100:.0f}%" for d in DIMS), ""],
        ["profile_Q24_person_best", "; ".join(f"{LAB[d]} {X.loc[('Q24', d), 'share'] * 100:.0f}%" for d in DIMS), ""],
        ["profile_Q25_person_worst", "; ".join(f"{LAB[d]} {X.loc[('Q25', d), 'share'] * 100:.0f}%" for d in DIMS), ""],
        ["leading_dimension", "; ".join(f"{r.item} {r.dimension_label}" for r in lead.itertuples()), "most-written dimension per question"],
        ["separated_contrasts", len(sep), "; ".join(f"{r.contrast}: {r.dimension} {r.share_a * 100:.0f}% vs {r.share_b * 100:.0f}%" for r in sep.itertuples()) or "none"],
        ["contrasts", len(C), "4 contrasts × 5 dimensions; worst-case SE"],
        ["level_contrasts_separated", int(sep.contrast.str.contains("team vs person").sum()), "team vs person, within best or within worst"],
        ["frame_contrasts_separated", int(sep.contrast.str.contains("best vs worst").sum()), "best vs worst, within team or within person"],
    ])

    # ---- visual: small multiples per dimension: four bars (team best/worst, person best/worst), hatching for worst
    lc.setup_plot()
    fig, axes = plt.subplots(1, len(DIMS), figsize=(14, 4.8), sharey=True)
    order = ["Q22", "Q23", "Q24", "Q25"]
    names = ["team · best (Q22)", "team · worst (Q23)", "person · best (Q24)", "person · worst (Q25)"]
    for ax, d in zip(axes, DIMS):
        v = [X.loc[(i, d), "share"] for i in order]
        cols = [lc.C1, lc.C1, lc.C3, lc.C3]
        hat = [None, "////", None, "////"]
        for k, (vv, col, h) in enumerate(zip(v, cols, hat)):
            ax.bar(k, vv, color=col if h is None else "white", edgecolor=col, hatch=h, lw=1.2)
            ax.text(k, vv + 0.01, f"{vv * 100:.0f}", ha="center", fontsize=8)
        for a, b, name in PAIRS:
            r = C[(C.contrast == name) & (C.dimension == LAB[d])].iloc[0]
            if r.separated:
                x1, x2 = order.index(a), order.index(b)
                top = max(v) + 0.07 + (0.05 if "vs person" in name else 0)
                ax.plot([x1, x1, x2, x2], [top - 0.015, top, top, top - 0.015], color=lc.INK, lw=0.8)
                ax.text((x1 + x2) / 2, top + 0.005, "separated", ha="center", fontsize=6.5)
        ax.set_title(LAB[d], fontsize=10, loc="left")
        ax.set_xticks(range(4))
        ax.set_xticklabels(names, rotation=50, ha="right", fontsize=7.5)
        ax.grid(axis="y", color=lc.GRID, lw=0.6)
        ax.set_ylim(0, 0.85)
    axes[0].set_ylabel("Share of respondents with a codable answer")
    fig.suptitle("Service dimensions decision-makers write in — the vendor's sales team vs the person, best vs worst (solid = best, hatched = worst; numbers are %)",
                 x=0.01, ha="left", fontsize=10.2, y=1.03)
    lc.footer(fig, f"{OID} · MK03 SERVQUAL dimensions (Parasuraman, Zeithaml & Berry 1988) as a lens on Phase 5 codes · data outputs/{OID}_servqual.csv, outputs/{OID}_contrasts.csv · "
              "'separated' = beyond 1.96 × the worst-case SE (the same people answer several questions) · written answers only (R08) · readings INFERRED", y=-0.18)
    lc.save(fig, f"{OID}_servqual.svg")
    print(D.pivot(index="dimension_label", columns="item", values="share"))
    print(sep.to_string())


if __name__ == "__main__":
    main()
