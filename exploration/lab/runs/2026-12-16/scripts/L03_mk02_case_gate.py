#!/usr/bin/env python3
"""L20261216-03 — MK02 satisfiers and dissatisfiers at the Case gate: what decision-makers write when what they write is about the
business case — in the abstract (Q21), remembering their best and worst (Q22–Q25), and in the 'please specify' boxes of structured
Case and Vision questions.

Lead named on 2026-12-15 (PT50: asked in the abstract decision-makers reach the case; remembering real teams they stay at the meeting).
Translated to the Case gate and mirrored: which behaviours do decision-makers name for the case in the abstract, and which of them come
back when they remember a real vendor — and are they credited (+) or found wanting (−)?

Method: MK02 (Johnston 1995; Kano et al. 1984) on the Phase 5 behaviour codes of the answers that carry a Case gate code (primary or
secondary, fixed before results). Class per behaviour from its polarity across all Case answers: satisfier (only credited), dissatisfier
(only found wanting), critical (both). Frames: abstract (Q21), best (Q22, Q24), worst (Q23, Q25), written-in beside a structured
question (Q15/Q18/Q19 'Other (Please specify)') — the last is shown, never counted against the others. Abstract vs remembered (best + worst)
for each behaviour named at least 5 times at the Case gate: Fisher's exact test on answers (Agresti 2013, §3.5), BH across behaviours.
Written answers only (R08); one coder (INFERRED). No respondent is given a role level or stakeholder type.
Writes outputs/L20261216-03_behaviours.csv, _tests.csv, _case.svg, _summary.csv.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.stats import fisher_exact  # noqa: E402

OID = "L20261216-03"
FR = {"Q21": "abstract", "Q22": "best", "Q24": "best", "Q23": "worst", "Q25": "worst", "Q15_Other": "specify", "Q18_Other": "specify", "Q19_Other": "specify"}
FRAMES = ["abstract", "best", "worst", "specify"]
FLABEL = {"abstract": "Abstract (Q21)", "best": "Best (Q22, Q24)", "worst": "Worst (Q23, Q25)", "specify": "'Please specify' (Q15/Q18/Q19)"}


def main():
    valid = set(lc.rd("06_visualization/inventory/valid.csv").combo_id)
    assert "MK02:CODE:behaviour" in valid and "MK02:CODE:gate" in valid
    codes = lc.rd("05_open_ended/codes.csv")
    frame = lc.rd("05_open_ended/coding_frame.csv").set_index("code")
    case_ans = codes[(codes.layer == "gate") & (codes.code == "G-CASE")][["answer_id", "item"]].drop_duplicates()
    case_ans = case_ans[case_ans["item"].isin(FR)]
    case_ans["frame"] = case_ans["item"].map(FR)
    base = case_ans.groupby("frame").answer_id.nunique().reindex(FRAMES, fill_value=0)
    # all written answers in Q21–Q25 with a gate code, for the share of answers that reach the Case gate
    gate_ans = codes[(codes.layer == "gate") & codes["item"].isin(["Q21", "Q22", "Q23", "Q24", "Q25"])][["answer_id", "item"]].drop_duplicates()
    gate_ans["frame"] = gate_ans["item"].map(FR)
    reach = gate_ans.groupby("frame").answer_id.nunique()
    b = codes[(codes.layer == "behaviour") & codes.answer_id.isin(case_ans.answer_id)].drop(columns=["frame"]).merge(case_ans[["answer_id", "frame"]], on="answer_id")
    rows = []
    for code, g in b.groupby("code"):
        pos, neg = int((g.polarity == "+").sum()), int((g.polarity == "-").sum())
        cls = "satisfier" if neg == 0 else ("dissatisfier" if pos == 0 else "critical")
        r = {"code": code, "label": frame.loc[code, "label"] if code in frame.index else code, "class_INFERRED": cls, "credited": pos, "found_wanting": neg,
             "answers_total": g.answer_id.nunique()}
        for f in FRAMES:
            k = g[g.frame == f].answer_id.nunique()
            r[f"{f}_answers"] = k
            r[f"{f}_share"] = round(k / base[f], 4) if base[f] else float("nan")
            r[f"{f}_credited"] = int(((g.frame == f) & (g.polarity == "+")).sum())
            r[f"{f}_wanting"] = int(((g.frame == f) & (g.polarity == "-")).sum())
        rows.append(r)
    D = pd.DataFrame(rows).sort_values(["answers_total", "code"], ascending=[False, True])
    lc.write_csv(D, f"{OID}_behaviours.csv")

    nab, nrem = int(base["abstract"]), int(base["best"] + base["worst"])
    tests = []
    for r in D[D.answers_total >= 5].itertuples():
        ka, kr = r.abstract_answers, r.best_answers + r.worst_answers
        orr, p = fisher_exact([[ka, nab - ka], [kr, nrem - kr]])
        tests.append({"code": r.code, "label": r.label, "abstract": f"{ka}/{nab}", "remembered": f"{kr}/{nrem}", "share_abstract": round(ka / nab, 4),
                      "share_remembered": round(kr / nrem, 4), "odds_ratio": round(orr, 4) if np.isfinite(orr) else float("inf"), "p_fisher": float(f"{p:.6g}")})
    T = pd.DataFrame(tests)
    T["p_bh"] = [float(f"{x:.6g}") for x in lc.bh(T.p_fisher)]
    lc.write_csv(T, f"{OID}_tests.csv")

    abstract_only = D[(D.abstract_answers > 0) & (D.best_answers + D.worst_answers == 0)]
    remembered_only = D[(D.abstract_answers == 0) & (D.best_answers + D.worst_answers > 0)]
    top_ab = D.sort_values("abstract_answers", ascending=False).head(5)
    top_w = D.sort_values("worst_answers", ascending=False).head(4)
    price = D.set_index("code").loc["B-PRICE"]
    lc.write_summary(OID, [
        ["case_answers", int(base.sum()), "; ".join(f"{FLABEL[f]} {int(base[f])}" for f in FRAMES)],
        ["share_of_answers_at_case", "; ".join(f"{f} {base[f] / reach[f]:.3f}" for f in ["abstract", "best", "worst"]), "answers with a Case gate code among answers with any gate code, Q21–Q25: " + "; ".join(f"{f} {int(reach[f])}" for f in ["abstract", "best", "worst"])],
        ["behaviours_named", len(D), f"classes: " + "; ".join(f"{k} {v}" for k, v in D.class_INFERRED.value_counts().items())],
        ["top_abstract", "; ".join(f"{r.label} {r.abstract_answers} ({r.abstract_share:.2f})" for r in top_ab.itertuples()), "answers of the abstract Case answers naming the behaviour"],
        ["top_worst", "; ".join(f"{r.label} {r.worst_answers}" for r in top_w.itertuples()), f"of {int(base['worst'])} worst Case answers"],
        ["price", f"abstract {price.abstract_answers}/{int(base['abstract'])}; best {price.best_answers}/{int(base['best'])}; worst {price.worst_answers}/{int(base['worst'])}; specify {price.specify_answers}/{int(base['specify'])}",
         f"credited {price.credited}, found wanting {price.found_wanting}"],
        ["abstract_only", len(abstract_only), "; ".join(f"{r.label} {r.abstract_answers}" for r in abstract_only.itertuples())],
        ["remembered_only", len(remembered_only), "; ".join(f"{r.label} ({'best' if r.best_answers else ''}{'/' if r.best_answers and r.worst_answers else ''}{'worst' if r.worst_answers else ''} {r.best_answers + r.worst_answers})" for r in remembered_only.itertuples())],
        ["dissatisfiers", "; ".join(D[D.class_INFERRED == "dissatisfier"].label), "only found wanting at the Case gate"],
        ["critical", "; ".join(D[D.class_INFERRED == "critical"].label), "both credited and found wanting"],
        ["tests", len(T), "; ".join(f"{r.label} {r.abstract} vs {r.remembered} (p {r.p_fisher:.3g}; BH {r.p_bh:.3g})" for r in T.itertuples())],
        ["quantifies_value", f"abstract {D.set_index('code').loc['B-QUANTIFIES-VALUE', 'abstract_answers']}; best {D.set_index('code').loc['B-QUANTIFIES-VALUE', 'best_answers']}; worst {D.set_index('code').loc['B-QUANTIFIES-VALUE', 'worst_answers']}; specify {D.set_index('code').loc['B-QUANTIFIES-VALUE', 'specify_answers']}", "the vendor's ROI work in the decision-maker's words"],
    ])

    # ---- visual: behaviours (rows) × frames (columns), circle area = answers, label = count; + / − split shown by text
    lc.setup_plot()
    show = D[D.answers_total >= 2]
    fig, ax = plt.subplots(figsize=(11, 0.36 * len(show) + 2.2))
    for yi, r in enumerate(show.itertuples()):
        for xi, f in enumerate(FRAMES):
            k = getattr(r, f"{f}_answers")
            if k:
                c, w = getattr(r, f"{f}_credited"), getattr(r, f"{f}_wanting")
                col = lc.C1 if w == 0 else (lc.C2 if c == 0 else lc.C5)
                ax.scatter(xi, yi, s=40 + 28 * k, color=col, alpha=0.85, edgecolors=lc.INK, lw=0.5, marker="o" if w == 0 else ("s" if c == 0 else "D"))
                ax.text(xi + 0.16, yi, f"{k}" + (f" (+{c}/−{w})" if c and w else ""), va="center", fontsize=7.8)
        ax.text(len(FRAMES) - 0.35, yi, r.class_INFERRED, va="center", fontsize=7.8, color=lc.MUTED)
    ax.set_xticks(range(len(FRAMES)))
    ax.set_xticklabels([f"{FLABEL[f]}\n{int(base[f])} Case answers" for f in FRAMES], fontsize=8.5)
    ax.xaxis.tick_top()
    ax.set_yticks(range(len(show)))
    ax.set_yticklabels([lc.short(r.label, 42) for r in show.itertuples()], fontsize=8.6)
    ax.set_ylim(len(show) - 0.4, -0.7)
    ax.set_xlim(-0.5, len(FRAMES) + 0.3)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.tick_params(length=0)
    ax.set_title("At the Case gate: what decision-makers write, by frame (answers naming each behaviour)", loc="left", fontsize=10.5, pad=34)
    lc.footer(fig, f"{OID} · MK02 satisfiers and dissatisfiers (Johnston 1995) on Phase 5 behaviour codes of answers carrying a Case gate code · ● credited only, ■ found wanting only, "
                   "◆ both · class from polarity across all Case answers (INFERRED; one coder) · 'please specify' answers shown beside, never counted against the others · "
                   "behaviours named once omitted from the picture (all in the data file)")
    lc.save(fig, f"{OID}_case.svg")
    print(D[["code", "class_INFERRED", "abstract_answers", "best_answers", "worst_answers", "specify_answers"]].to_string())
    print(T.to_string())


if __name__ == "__main__":
    main()
