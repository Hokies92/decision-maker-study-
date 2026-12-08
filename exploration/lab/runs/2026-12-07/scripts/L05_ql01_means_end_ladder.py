#!/usr/bin/env python3
"""L20261207-05 — QL01 qualitative content analysis, means–end layer: how far up the ladder from 'what the vendor has' to
'what it did for us' do decision-makers write — in the abstract, about their best, and about their worst?

Method: QL01 qualitative content analysis (Mayring 2014), deductive category application, on the Phase 5 means–end layer
(05_open_ended/codes.csv, layer 'meansend'; one coder, INFERRED, blind-checked in Phase 5). The layer follows means–end chain
theory (Gutman 1982; Reynolds & Gutman 1988): an ATTRIBUTE (what the vendor or salesperson is or has), a CONSEQUENCE (what it
did for the decision-maker), a VALUE (the end it served). Every codable answer carries an attribute; some climb to a consequence
or a value (the coding frame's definitions are quoted on the visual).
Translation operation along a vertical line — up the ladder — and mirror across frames: Q21 (what differentiates, abstract),
best (Q22 + Q24) and worst (Q23 + Q25). Unit: the codable answer (carries a valence code; base 748 in the data register).
Shares with Wilson intervals; two frames are called different only beyond the worst-case standard error (the same people write
the frames; standard adopted at the 2026-12-03 review). Also: which behaviours the climbing answers name, and who the answer
credits (attribution layer) — counts, no test. Written answers only (R08). No respondent is given a role level or stakeholder
type.
Writes outputs/L20261207-05_ladder.csv, outputs/L20261207-05_climbers.csv, outputs/L20261207-05_ladder.svg,
outputs/L20261207-05_summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-07/scripts/L05_ql01_means_end_ladder.py
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261207-05"
FRAME = {"Q21": "differentiator", "Q22": "best", "Q24": "best", "Q23": "worst", "Q25": "worst"}
FR_ORDER = ["differentiator", "best", "worst"]
FR_LABEL = {"differentiator": "Q21 what differentiates (abstract)", "best": "Q22 + Q24 best", "worst": "Q23 + Q25 worst"}
TICK = {"differentiator": "Q21 what\ndifferentiates\n(abstract)", "best": "Q22 + Q24\nbest", "worst": "Q23 + Q25\nworst"}


def sep(p1, n1, p2, n2):
    se = math.sqrt(p1 * (1 - p1)) / math.sqrt(n1) + math.sqrt(p2 * (1 - p2)) / math.sqrt(n2)
    return se, abs(p1 - p2) > 1.96 * se


def main():
    codes = lc.rd("05_open_ended/codes.csv")
    fr = lc.rd("05_open_ended/coding_frame.csv")
    defs = dict(zip(fr.code, fr.definition))
    labs = dict(zip(fr.code, fr.label))
    codes = codes[codes["item"].isin(FRAME)].copy()
    codes["f"] = codes["item"].map(FRAME)
    ans = codes[codes.layer == "valence"][["answer_id", "f"]].drop_duplicates().set_index("answer_id")
    me = codes[(codes.layer == "meansend") & codes.answer_id.isin(ans.index)]
    has = me.groupby("answer_id").code.apply(set)
    ans["attribute"] = [("M-ATTRIBUTE" in has.get(a, set())) for a in ans.index]
    ans["consequence"] = [("M-CONSEQUENCE" in has.get(a, set())) for a in ans.index]
    ans["value"] = [("M-VALUE" in has.get(a, set())) for a in ans.index]
    ans["rung"] = np.where(ans.value, "value", np.where(ans.consequence, "consequence", np.where(ans.attribute, "attribute only", "none")))
    rows = []
    for f in FR_ORDER:
        a = ans[ans.f == f]
        n = len(a)
        for meas, m in [("climbs to a consequence or value", a.consequence | a.value), ("reaches a value", a.value), ("attribute only", ~(a.consequence | a.value))]:
            p = m.mean()
            lo, hi = lc.wilson(p, n)
            rows.append({"frame": f, "frame_label": FR_LABEL[f], "measure": meas, "answers": int(m.sum()), "n_answers": n, "share": round(p, 4),
                         "wilson_lo": round(lo, 4), "wilson_hi": round(hi, 4)})
    L = pd.DataFrame(rows)
    lc.write_csv(L, f"{OID}_ladder.csv")
    climb = L[L.measure == "climbs to a consequence or value"].set_index("frame")
    tests = {}
    for x, y in [("best", "worst"), ("differentiator", "best"), ("differentiator", "worst")]:
        se, s = sep(climb.loc[x, "share"], climb.loc[x, "n_answers"], climb.loc[y, "share"], climb.loc[y, "n_answers"])
        tests[(x, y)] = (round(se, 4), s)

    # what the climbing answers are about: behaviours and attribution, by frame (counts of answers)
    up = ans[ans.consequence | ans.value].index
    beh = codes[(codes.layer == "behaviour") & codes.answer_id.isin(up)]
    att = codes[(codes.layer == "attribution") & codes.answer_id.isin(ans.index) & (codes.primary == "True")]
    cl = []
    for f in FR_ORDER:
        b = beh[beh.f == f].code.value_counts()
        for code, k in b.items():
            cl.append({"frame": f, "layer": "behaviour", "code": code, "label": labs.get(code, code), "climbing_answers": int(k),
                       "n_climbing": int(len(ans[(ans.f == f) & (ans.consequence | ans.value)]))})
        for grp, sub in [("climbing", att[(att.f == f) & att.answer_id.isin(up)]), ("attribute only", att[(att.f == f) & ~att.answer_id.isin(up)])]:
            for code, k in sub.code.value_counts().items():
                cl.append({"frame": f, "layer": f"attribution ({grp})", "code": code, "label": labs.get(code, code), "climbing_answers": int(k),
                           "n_climbing": int(len(sub))})
    CL = pd.DataFrame(cl)
    lc.write_csv(CL, f"{OID}_climbers.csv")

    def topb(f, k=3):
        x = CL[(CL.frame == f) & (CL.layer == "behaviour")].sort_values(["climbing_answers", "code"], ascending=[False, True]).head(k)
        return "; ".join(f"{r.label} {r.climbing_answers}" for r in x.itertuples())

    def own(f):
        x = CL[(CL.frame == f) & (CL.layer == "attribution (climbing)")].set_index("code")
        n = x.n_climbing.iloc[0] if len(x) else 0
        s = x.climbing_answers.get("A-SALESPERSON", 0)
        return f"{s} of {n}"

    lc.write_summary(OID, [
        ["climb_differentiator", climb.loc["differentiator", "share"], f"{climb.loc['differentiator', 'answers']} of {climb.loc['differentiator', 'n_answers']} answers; Wilson {climb.loc['differentiator', 'wilson_lo']:.3f}–{climb.loc['differentiator', 'wilson_hi']:.3f}"],
        ["climb_best", climb.loc["best", "share"], f"{climb.loc['best', 'answers']} of {climb.loc['best', 'n_answers']}; Wilson {climb.loc['best', 'wilson_lo']:.3f}–{climb.loc['best', 'wilson_hi']:.3f}"],
        ["climb_worst", climb.loc["worst", "share"], f"{climb.loc['worst', 'answers']} of {climb.loc['worst', 'n_answers']}; Wilson {climb.loc['worst', 'wilson_lo']:.3f}–{climb.loc['worst', 'wilson_hi']:.3f}"],
        ["value_answers", int(L[L.measure == "reaches a value"].answers.sum()), "; ".join(f"{r.frame} {r.answers}" for r in L[L.measure == "reaches a value"].itertuples())],
        ["best_vs_worst_separated", tests[("best", "worst")][1], f"worst-case SE {tests[('best', 'worst')][0]}"],
        ["differentiator_vs_best_separated", tests[("differentiator", "best")][1], f"worst-case SE {tests[('differentiator', 'best')][0]}"],
        ["differentiator_vs_worst_separated", tests[("differentiator", "worst")][1], f"worst-case SE {tests[('differentiator', 'worst')][0]}"],
        ["climbing_behaviours_best", topb("best"), "answers that climb, by behaviour code"],
        ["climbing_behaviours_differentiator", topb("differentiator"), ""],
        ["climbing_behaviours_worst", topb("worst"), ""],
        ["climbing_credit_salesperson", "; ".join(f"{f} {own(f)}" for f in FR_ORDER), "primary attribution = the salesperson or sales team, among climbing answers"],
    ])

    # ---- visual: a ladder per frame: stacked rungs (attribute only / consequence / value), hatched by rung
    lc.setup_plot()
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(12, 5.6), gridspec_kw={"width_ratios": [1.1, 1], "wspace": 0.45})
    x = np.arange(len(FR_ORDER))
    sty = {"attribute only": ("white", lc.MUTED, ""), "consequence": (lc.C1, lc.C1, ""), "value": (lc.C3, lc.C3, "xx")}
    for i, f in enumerate(FR_ORDER):
        a = ans[ans.f == f]
        n = len(a)
        bottom = 0
        for rung in ["attribute only", "consequence", "value"]:
            k = int((a.rung == rung).sum())
            fc, ec, h = sty[rung]
            ax.bar(i, k / n * 100, bottom=bottom, color=fc, ec=ec, hatch=h, width=0.6)
            if k and rung != "value":
                ax.text(i, bottom + k / n * 50, f"{rung}\n{k / n * 100:.0f}% ({k})", ha="center", va="center", fontsize=7.6,
                        color="white" if rung == "consequence" else lc.INK)
            elif k:
                ax.annotate(f"value {k / n * 100:.0f}% ({k})", (i + 0.3, bottom + k / n * 50), (i + 0.33, 104), fontsize=7.3, ha="left",
                            arrowprops={"arrowstyle": "-", "color": lc.MUTED, "lw": 0.6})
            bottom += k / n * 100
        r = climb.loc[f]
        ax.errorbar(i + 0.38, r.share * 100, yerr=[[r.share * 100 - r.wilson_lo * 100], [r.wilson_hi * 100 - r.share * 100]], fmt="none", ecolor=lc.INK, capsize=3)
    ax.set_xticks(x)
    ax.set_xticklabels([f"{TICK[f]}\n(n {int(climb.loc[f, 'n_answers'])} answers)" for f in FR_ORDER], fontsize=8)
    ax.set_ylabel("% of codable answers, by highest rung reached")
    ax.set_ylim(0, 110)
    ax.set_title("(a) How high answers climb (bracket: Wilson 95% for 'climbs')", loc="left", fontsize=9.5)
    # (b) behaviours named by answers that climb, best vs differentiator vs worst
    top = (CL[CL.layer == "behaviour"].groupby("code").climbing_answers.sum().sort_values(ascending=False).head(10).index)
    yy = np.arange(len(top))
    for j, (f, mk, col) in enumerate([("differentiator", "|", lc.MUTED), ("best", "o", lc.C1), ("worst", "s", lc.C2)]):
        sub = CL[(CL.frame == f) & (CL.layer == "behaviour")].set_index("code")
        vals = [int(sub.climbing_answers.get(c, 0)) for c in top]
        bx.barh(yy + (j - 1) * 0.26, vals, height=0.24, color=col if f != "worst" else "white", ec=col, hatch="////" if f == "worst" else "",
                label=FR_LABEL[f])
    bx.set_yticks(yy)
    bx.set_yticklabels([labs.get(c, c) for c in top], fontsize=8)
    bx.invert_yaxis()
    bx.set_xlabel("answers that climb past the attribute (count)")
    bx.legend(fontsize=7.5, loc="lower right")
    bx.set_title("(b) What the climbing answers are about", loc="left", fontsize=9.5)
    fig.suptitle("Decision-makers write about what a vendor did for them mainly when it went well; the worst stays at what the vendor is",
                 x=0.01, ha="left", fontsize=10.5, y=1.0)
    lc.footer(fig, f"{OID} · QL01 qualitative content analysis (Mayring 2014) on the Phase 5 means–end layer (Gutman 1982; one coder, INFERRED) · Attribute: "
              f"'{lc.short(defs.get('M-ATTRIBUTE', ''), 70)}' · Consequence: '{lc.short(defs.get('M-CONSEQUENCE', ''), 70)}' · Value: "
              f"'{lc.short(defs.get('M-VALUE', ''), 60)}' · frames differ only beyond the worst-case SE (same people) · written answers only (R08)", y=-0.02)
    lc.save(fig, f"{OID}_ladder.svg")
    print(L.to_string())
    print(tests)


if __name__ == "__main__":
    main()
