#!/usr/bin/env python3
"""L20261207-04 — MK02 satisfiers and dissatisfiers: is the worst relationship the mirror image of the best?

Method: MK02 satisfiers and dissatisfiers from accounts (Johnston 1995; Kano et al. 1984; after Herzberg's two-factor finding
that what produces satisfaction is not simply the absence of what produces dissatisfaction). Mirror operation: one behaviour
reflected across the line best ↔ worst.
Data: Phase 5 behaviour codes (05_open_ended/codes.csv, layer 'behaviour'; one coder, INFERRED, blind-checked in Phase 5).
Unit: the respondent within a frame — 'best' = Q22 (sales teams found MOST effective) + Q24 (BEST relationships);
'worst' = Q23 (LEAST effective) + Q25 (WORST relationships). A respondent names a behaviour in a frame if any of their codable
answers in that frame carries it (codable = carries a valence code, the 748-answer base of the data register). Q21 (what
differentiates, in the abstract) is shown beside as a third column; it does not enter the classification.
Classification, fixed before the counts were read:
    dissatisfier (Kano 'must-be')    worst share > best share beyond the worst-case standard error, worst >= 3%
    satisfier (Kano 'attractive')    best share > worst share beyond the worst-case standard error, best >= 3%
    both sides (critical)            not separated, best >= 5% and worst >= 5%
    rare                             otherwise
Worst-case standard error = sd_best/√n_best + sd_worst/√n_worst (the same people write both frames; Cauchy–Schwarz bound,
the standard adopted at the 2026-12-03 review). Written answers only — no survey share on the same axis (R08). No respondent
is given a role level or stakeholder type.
Writes outputs/L20261207-04_behaviour_classes.csv, outputs/L20261207-04_mirror.svg, outputs/L20261207-04_summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-07/scripts/L04_mk02_satisfiers_dissatisfiers.py
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261207-04"
FRAME = {"Q22": "best", "Q24": "best", "Q23": "worst", "Q25": "worst", "Q21": "differentiator"}


def main():
    codes = lc.rd("05_open_ended/codes.csv")
    fr = lc.rd("05_open_ended/coding_frame.csv")
    lab = dict(zip(fr.code, fr.label))
    codes = codes[codes["item"].isin(FRAME)].copy()
    codes["f"] = codes["item"].map(FRAME)
    codable = codes[codes.layer == "valence"][["answer_id", "respid", "f"]].drop_duplicates()
    base = codable.groupby("f").respid.nunique()
    beh = codes[(codes.layer == "behaviour") & codes.answer_id.isin(codable.answer_id)]
    named = beh.groupby(["code", "f"]).respid.nunique().unstack(fill_value=0)
    rows = []
    for b in sorted(named.index):
        nb, nw, nd = int(named.loc[b].get("best", 0)), int(named.loc[b].get("worst", 0)), int(named.loc[b].get("differentiator", 0))
        pb, pw, pd_ = nb / base["best"], nw / base["worst"], nd / base["differentiator"]
        se = math.sqrt(pb * (1 - pb)) / math.sqrt(base["best"]) + math.sqrt(pw * (1 - pw)) / math.sqrt(base["worst"])
        sep = abs(pb - pw) > 1.96 * se
        if sep and pw > pb and pw >= 0.03:
            cls = "dissatisfier"
        elif sep and pb > pw and pb >= 0.03:
            cls = "satisfier"
        elif not sep and pb >= 0.05 and pw >= 0.05:
            cls = "both sides"
        else:
            cls = "rare"
        rows.append({"code": b, "behaviour": lab.get(b, b), "respondents_best": nb, "respondents_worst": nw, "respondents_differentiator": nd,
                     "share_best": round(pb, 4), "share_worst": round(pw, 4), "share_differentiator": round(pd_, 4),
                     "worst_case_se": round(se, 4), "separated": sep, "class": cls})
    K = pd.DataFrame(rows)
    K["n_best"], K["n_worst"], K["n_differentiator"] = int(base["best"]), int(base["worst"]), int(base["differentiator"])
    order = {"satisfier": 0, "both sides": 1, "dissatisfier": 2, "rare": 3}
    K = K.sort_values(["class", "share_best"], key=lambda s: s.map(order) if s.name == "class" else -s).reset_index(drop=True)
    lc.write_csv(K, f"{OID}_behaviour_classes.csv")

    def lst(c):
        k = K[K["class"] == c]
        return "; ".join(f"{r.behaviour} {r.share_best * 100:.0f}%/{r.share_worst * 100:.0f}%" for r in k.itertuples()) or "none"
    top_b = K.sort_values("share_best", ascending=False).head(3)
    top_w = K.sort_values("share_worst", ascending=False).head(3)
    lc.write_summary(OID, [
        ["n_best_respondents", int(base["best"]), "codable answers to Q22 or Q24"],
        ["n_worst_respondents", int(base["worst"]), "codable answers to Q23 or Q25"],
        ["n_differentiator_respondents", int(base["differentiator"]), "codable answers to Q21"],
        ["behaviours", len(K), ""],
        ["satisfiers", int((K["class"] == "satisfier").sum()), lst("satisfier") + " (best/worst)"],
        ["dissatisfiers", int((K["class"] == "dissatisfier").sum()), lst("dissatisfier")],
        ["both_sides", int((K["class"] == "both sides").sum()), lst("both sides")],
        ["rare", int((K["class"] == "rare").sum()), ""],
        ["top_best", "; ".join(f"{r.behaviour} {r.share_best:.3f}" for r in top_b.itertuples()), ""],
        ["top_worst", "; ".join(f"{r.behaviour} {r.share_worst:.3f}" for r in top_w.itertuples()), ""],
        ["mirror_overlap_top3", len(set(top_b.code) & set(top_w.code)), "behaviours in both the best top 3 and the worst top 3"],
    ])

    # ---- visual: dumbbell, best (left marker) vs worst (right marker), grouped by class
    lc.setup_plot()
    S = K[K["class"] != "rare"].reset_index(drop=True)
    R = K[K["class"] == "rare"]
    HEAD = {"satisfier": "SATISFIERS — named in the best, rarely in the worst", "both sides": "BOTH SIDES — named in the best and the worst alike",
            "dissatisfier": "DISSATISFIERS — named in the worst, rarely in the best"}
    ypos, heads, k = [], [], 0
    prev = None
    for _, r in S.iterrows():
        if r["class"] != prev:
            heads.append((k, HEAD[r["class"]]))
            k += 1
        ypos.append(k)
        k += 1
        prev = r["class"]
    fig, ax = plt.subplots(figsize=(10.5, 0.34 * k + 2.4))
    for (_, r), i in zip(S.iterrows(), ypos):
        ax.plot([r.share_best * 100, r.share_worst * 100], [i, i], color=lc.GRID, lw=3, zorder=1)
        ax.plot(r.share_best * 100, i, "o", color=lc.C1, ms=8, zorder=3)
        ax.plot(r.share_worst * 100, i, "s", mfc="white", mec=lc.C2, mew=2, ms=7, zorder=3)
        ax.plot(r.share_differentiator * 100, i, "|", color=lc.MUTED, ms=11, mew=1.5, zorder=2)
    for i, t in heads:
        ax.axhline(i - 0.5, color=lc.INK, lw=0.6)
        ax.text(0.3, i, t, fontsize=8, ha="left", va="center", fontweight="bold")
    ax.set_yticks(ypos)
    ax.set_yticklabels([f"{r.behaviour}" for r in S.itertuples()], fontsize=8.5)
    ax.set_ylim(k - 0.4, -0.6)
    ax.set_xlim(0, 40)
    ax.set_xlabel("% of decision-makers who name the behaviour in that frame")
    ax.plot([], [], "o", color=lc.C1, label=f"best (Q22 most effective + Q24 best; n {int(base['best'])})")
    ax.plot([], [], "s", mfc="white", mec=lc.C2, mew=2, label=f"worst (Q23 least effective + Q25 worst; n {int(base['worst'])})")
    ax.plot([], [], "|", color=lc.MUTED, ms=11, mew=1.5, label=f"in the abstract (Q21 what differentiates; n {int(base['differentiator'])}) — not classified")
    ax.legend(loc="center right", fontsize=7.8)
    ax.set_title("The worst is not the mirror of the best: what wins and what loses are largely different behaviours", loc="left", fontsize=10.5)
    lc.footer(fig, f"{OID} · MK02 satisfiers and dissatisfiers (Johnston 1995; Kano et al. 1984) on Phase 5 behaviour codes (one coder, INFERRED) · unit: respondent "
              "within a frame · separated = difference beyond 1.96 × the worst-case standard error (same people write both frames) · rare (not shown): "
              + "; ".join(R.behaviour) + " · written answers only (R08)")
    lc.save(fig, f"{OID}_mirror.svg")
    print(K.to_string())


if __name__ == "__main__":
    main()
