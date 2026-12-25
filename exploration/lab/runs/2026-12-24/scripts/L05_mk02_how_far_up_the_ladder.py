#!/usr/bin/env python3
"""L20261224-05 — MK02 satisfiers and dissatisfiers on the means–end layer: when decision-makers remember their best and their worst
vendor, do they say why it mattered — what it did for them (consequence) or the end they care about (value) — or only what the vendor or
salesperson was like (attribute)? Mirrored across best and worst, and rotated from the sales team to the person.

Question (analytical; mirror, with a rotation). The vendor describes itself in attributes — capabilities, products, people (lexicon L03
'differentiation'); a value proposition is meant to climb from attribute to consequence to value (Gutman 1982). On 2026-12-07
(L20261207-05) a content analysis read the ladder by frame; here the same layer is read with MK02 and the worst-case bound standard of
Scott's 2026-12-03 review, and split by whom the decision-maker was asked about: the sales team (Q22 best, Q23 worst) and the person who
carries the relationship (Q24 best, Q25 worst).
Design (stated before results): engine combination MK02:CODE:meansend (valid.csv). Codable answers (a valence code, the 748-answer
base). An answer 'climbs' when it carries M-CONSEQUENCE or M-VALUE (Phase 5 codes, INFERRED; every codable answer carries M-ATTRIBUTE).
Unit: respondents per frame (best = Q22 + Q24; worst = Q23 + Q25; differentiator Q21 shown beside), and answers per question for the
team and person split. Best against worst separated only beyond 1.96 × the worst-case standard error (frame_sep; frames share
respondents). Class (Kano-style, MK02): climbing is a satisfier if separated toward best, a dissatisfier if toward worst.
Rules: written answers only, no survey share on an axis (R08); codes INFERRED; no respondent is given a role level or stakeholder type.
The study date is not used.
Writes outputs/L20261224-05_ladder.csv, _ladder.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-24/scripts/L05_mk02_how_far_up_the_ladder.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261224-05"
UP = {"M-CONSEQUENCE", "M-VALUE"}


def main():
    codes, base, codable = lc.written_frames()
    M = codes[codes.layer == "meansend"]
    up_ans = set(M[M.code.isin(UP)].answer_id)
    val_ans = set(M[M.code == "M-VALUE"].answer_id)
    cod = codable.copy()
    cod["item"] = cod.answer_id.str.split("-").str[0]
    cod["up"] = cod.answer_id.isin(up_ans)
    cod["value"] = cod.answer_id.isin(val_ans)
    rows = []
    # frames (respondents)
    for f in ["best", "worst", "differentiator"]:
        d = cod[cod.f == f]
        rows.append({"unit": "respondents", "slice": f"frame:{f}", "base": int(d.respid.nunique()), "climbs": int(d[d.up].respid.nunique()),
                     "reaches_value": int(d[d.value].respid.nunique())})
    # questions (answers)
    for it in ["Q21", "Q22", "Q23", "Q24", "Q25"]:
        d = cod[cod["item"] == it]
        rows.append({"unit": "answers", "slice": f"item:{it}", "base": len(d), "climbs": int(d.up.sum()), "reaches_value": int(d.value.sum())})
    T = pd.DataFrame(rows)
    T["share_climbs"] = (T.climbs / T.base).round(4)
    T["share_value"] = (T.reaches_value / T.base).round(4)
    T["combo_id"] = "MK02:CODE:meansend"
    lc.write_csv(T, f"{OID}_ladder.csv")
    t = T.set_index("slice")

    def sep(a, b):
        p1, p2, se, s = lc.frame_sep(int(t.loc[a, "climbs"]), int(t.loc[a, "base"]), int(t.loc[b, "climbs"]), int(t.loc[b, "base"]))
        return p1, p2, se, s
    fb = sep("frame:best", "frame:worst")
    team = sep("item:Q22", "item:Q23")
    person = sep("item:Q24", "item:Q25")
    best_rot = sep("item:Q24", "item:Q22")
    worst_rot = sep("item:Q23", "item:Q25")
    cls = "satisfier" if fb[3] and fb[0] > fb[1] else "dissatisfier" if fb[3] else "not separated"
    lc.write_summary(OID, [
        ["bases", f"best {int(t.loc['frame:best', 'base'])}; worst {int(t.loc['frame:worst', 'base'])}; differentiator {int(t.loc['frame:differentiator', 'base'])}",
         "respondents with a codable answer in the frame"],
        ["frames", "; ".join(f"{s.split(':')[1]} {t.loc[s, 'share_climbs']:.3f} ({int(t.loc[s, 'climbs'])})" for s in ["frame:best", "frame:worst", "frame:differentiator"]),
         "share of respondents with an answer that climbs to consequence or value"],
        ["best_vs_worst", f"{fb[0]:.3f} vs {fb[1]:.3f}", f"worst-case SE {fb[2]:.4f}; separated {fb[3]}; class {cls}"],
        ["team_q22_vs_q23", f"{team[0]:.3f} vs {team[1]:.3f}", f"worst-case SE {team[2]:.4f}; separated {team[3]}"],
        ["person_q24_vs_q25", f"{person[0]:.3f} vs {person[1]:.3f}", f"worst-case SE {person[2]:.4f}; separated {person[3]}"],
        ["best_person_vs_team", f"{best_rot[0]:.3f} vs {best_rot[1]:.3f}", f"Q24 vs Q22; worst-case SE {best_rot[2]:.4f}; separated {best_rot[3]}"],
        ["worst_team_vs_person", f"{worst_rot[0]:.3f} vs {worst_rot[1]:.3f}", f"Q23 vs Q25; worst-case SE {worst_rot[2]:.4f}; separated {worst_rot[3]}"],
        ["items", "; ".join(f"{s.split(':')[1]} {t.loc[s, 'share_climbs']:.3f} ({int(t.loc[s, 'climbs'])} of {int(t.loc[s, 'base'])})" for s in T.slice if s.startswith("item:")),
         "share of codable answers that climb"],
        ["value_rung", "; ".join(f"{s.split(':')[1]} {int(t.loc[s, 'reaches_value'])}" for s in T.slice if s.startswith("item:")), "answers reaching M-VALUE"],
        ["ratio_best_worst", round(fb[0] / fb[1], 3) if fb[1] else float("nan"), "best share ÷ worst share (descriptive, same layer and unit)"],
    ])

    # ---- visual: (left) frames; (right) the four remembered questions, team vs person, best vs worst
    lc.setup_plot()
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(13.5, 5.8), gridspec_kw={"width_ratios": [1, 1.4]})
    fr = ["frame:best", "frame:worst", "frame:differentiator"]
    cols = [lc.C3, lc.C2, lc.MUTED]
    hat = ["", "//", ".."]
    for i, s in enumerate(fr):
        v = float(t.loc[s, "share_climbs"])
        vv = float(t.loc[s, "share_value"])
        ax.bar(i, v, color=cols[i], hatch=hat[i], edgecolor=lc.INK, lw=0.6)
        ax.bar(i, vv, color="white", edgecolor=lc.INK, lw=0.6, width=0.45)
        ax.text(i, v + 0.01, f"{v:.2f}\n({int(t.loc[s, 'climbs'])} of {int(t.loc[s, 'base'])})", ha="center", fontsize=8)
    ax.set_xticks(range(3))
    ax.set_xticklabels(["best\n(Q22 + Q24)", "worst\n(Q23 + Q25)", "what differentiates\n(Q21, abstract)"], fontsize=8.5)
    ax.set_ylabel("share of respondents whose answer says why it mattered")
    ax.set_ylim(0, max(T.share_climbs) + 0.12)
    ax.set_title(f"Best vs worst: {'separated' if fb[3] else 'not separated'} beyond the worst-case bound (white inset = reaches value)", loc="left", fontsize=9)
    items = [("Q22", "team · best"), ("Q23", "team · worst"), ("Q24", "person · best"), ("Q25", "person · worst")]
    for i, (it, lab) in enumerate(items):
        s = f"item:{it}"
        v = float(t.loc[s, "share_climbs"])
        best = "best" in lab
        bx.bar(i + (0.25 if i > 1 else 0), v, color=lc.C3 if best else lc.C2, hatch="" if best else "//", edgecolor=lc.INK, lw=0.6)
        bx.text(i + (0.25 if i > 1 else 0), v + 0.01, f"{v:.2f}\n({int(t.loc[s, 'climbs'])} of {int(t.loc[s, 'base'])})", ha="center", fontsize=8)
    bx.set_xticks([0, 1, 2.25, 3.25])
    bx.set_xticklabels([f"{it}\n{lab}" for it, lab in items], fontsize=8.5)
    bx.set_ylim(0, max(T.share_climbs) + 0.12)
    bx.set_ylabel("share of codable answers that climb")
    bx.set_title(f"Team: {'separated' if team[3] else 'not separated'} · person: {'separated' if person[3] else 'not separated'} (worst-case bound)", loc="left", fontsize=9)
    fig.suptitle("Do decision-makers say why it mattered? Answers that climb from what the vendor was like to what it did for them", x=0.01, ha="left", fontsize=11)
    fig.tight_layout(rect=(0, 0.05, 1, 0.94))
    lc.footer(fig, f"{OID} · MK02 satisfiers and dissatisfiers (Johnston 1995; Kano et al. 1984) on the means–end layer (Gutman 1982), Phase 5 codes INFERRED · worst-case bound "
              "for frames sharing respondents · written answers only (R08) · no level or stakeholder on any respondent", y=0.012)
    lc.save(fig, f"{OID}_ladder.svg")
    print(open(lc.OUT / f"{OID}_summary.csv").read())


if __name__ == "__main__":
    main()
