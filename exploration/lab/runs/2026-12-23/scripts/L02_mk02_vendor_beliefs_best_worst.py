#!/usr/bin/env python3
"""L20261223-02 — MK02 satisfiers and dissatisfiers on the lexicon layer: when decision-makers write about their best and worst sales teams
and relationships (Q22–Q25), which of the vendor's own beliefs (lexicon L01–L28) do they write into the best account, which into the worst —
and which never appear?

Question (analytical; inversion and mirror). Earlier MK02 runs classified behaviours (L20261207-04, L20261214-05, L20261216-03). Inverted:
the vendor's vocabulary as the object. PT85 (2026-12-22) found six vendor beliefs — the buying committee (L18), the implementation handoff
(L19), risk (L21), the account manager (L25), win/loss (L26) and internal advocacy (L27) — never examined by an output that supports an
emerging pattern. Here every lexicon code the Phase 5 coders assigned is read across the best / worst line.
Design (stated before results): engine combination MK02:CODE:lexicon (valid.csv, valid). Unit: respondents (a respondent counts once per
frame when any of their codable answers in that frame carries the code); base per frame = respondents with at least one codable answer in
the frame (lab_common.written_frames, as since 2026-12-08). Best = Q22 + Q24; worst = Q23 + Q25; Q21 (what differentiates, asked in the
abstract) shown beside, not classified. Classification (Kano-style, Johnston 1995 as in the register's MK02): satisfier when the best share
exceeds the worst share beyond 1.96 × the worst-case standard error (frame_sep, the 2026-12-03 standard); dissatisfier when the worst share
exceeds the best share beyond it; critical (both) when present in both frames and not separated; rare when fewer than 5 respondents across
best and worst (shown, not classified). L25 is also read inside the person questions (Q24 best vs Q25 worst).
Rules: written answers only; no survey share is placed on the axis (R08); codes are INFERRED (Phase 5, Claude-coded); no respondent is given
a role level or stakeholder type.
Writes outputs/L20261223-02_lexicon.csv, _lexicon.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-23/scripts/L02_mk02_vendor_beliefs_best_worst.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261223-02"
PT85 = ["L18", "L19", "L21", "L25", "L26", "L27"]


def main():
    codes, base, codable = lc.written_frames()
    lex = lc.lexicon()
    L = codes[codes.layer == "lexicon"]
    rows = []
    for e in lex.index:
        m = L[L.code == e]
        k = {f: m[m.f == f].respid.nunique() for f in ("best", "worst", "differentiator")}
        a = {f: m[m.f == f].answer_id.nunique() for f in ("best", "worst", "differentiator")}
        p1, p2, se, sep = lc.frame_sep(k["best"], base["best"], k["worst"], base["worst"])
        if k["best"] + k["worst"] < 5:
            cls = "rare"
        elif sep and p1 > p2:
            cls = "satisfier"
        elif sep and p2 > p1:
            cls = "dissatisfier"
        elif k["best"] and k["worst"]:
            cls = "critical (both)"
        else:
            cls = "one frame only, not separated"
        rows.append({"entry_id": e, "concept": lex.loc[e, "concept"], "vendor_term": lex.loc[e, "vendor_term"], "gate_group": lex.loc[e, "group"],
                     "resp_best": k["best"], "resp_worst": k["worst"], "resp_differentiator": k["differentiator"],
                     "answers_best": a["best"], "answers_worst": a["worst"], "answers_differentiator": a["differentiator"],
                     "share_best": round(p1, 4), "share_worst": round(p2, 4),
                     "share_differentiator": round(k["differentiator"] / base["differentiator"], 4),
                     "worst_case_se": round(se, 4), "separated": bool(sep), "class_INFERRED": cls, "pt85_belief": e in PT85,
                     "combo_id": "MK02:CODE:lexicon"})
    T = pd.DataFrame(rows)
    lc.write_csv(T, f"{OID}_lexicon.csv")

    # L25 inside the person questions (Q24 best vs Q25 worst)
    c24 = codable[codable.answer_id.str.startswith("Q24")].respid.nunique()
    c25 = codable[codable.answer_id.str.startswith("Q25")].respid.nunique()
    m25 = L[L.code == "L25"]
    k24, k25 = m25[m25["item"] == "Q24"].respid.nunique(), m25[m25["item"] == "Q25"].respid.nunique()
    q1, q2, qse, qsep = lc.frame_sep(k24, c24, k25, c25)
    never = T[(T.resp_best + T.resp_worst + T.resp_differentiator) == 0]

    def lst(df):
        return "; ".join(f"{r.entry_id} {lc.short(r.concept, 34)} {r.share_best:.3f}/{r.share_worst:.3f}" for r in df.itertuples()) or "none"
    lc.write_summary(OID, [
        ["bases", f"best {base['best']}; worst {base['worst']}; differentiator {base['differentiator']}", "respondents with at least one codable answer in the frame"],
        ["satisfiers", int((T.class_INFERRED == "satisfier").sum()), lst(T[T.class_INFERRED == "satisfier"])],
        ["dissatisfiers", int((T.class_INFERRED == "dissatisfier").sum()), lst(T[T.class_INFERRED == "dissatisfier"])],
        ["critical_both", int((T.class_INFERRED == "critical (both)").sum()), lst(T[T.class_INFERRED == "critical (both)"])],
        ["rare", int((T.class_INFERRED == "rare").sum()), "; ".join(f"{r.entry_id} ({r.resp_best}/{r.resp_worst})" for r in T[T.class_INFERRED == "rare"].itertuples())],
        ["never_written", len(never), "; ".join(f"{r.entry_id} {r.concept}" for r in never.itertuples()) or "none"],
        ["pt85_beliefs", "; ".join(f"{r.entry_id} {r.class_INFERRED} ({r.resp_best} best / {r.resp_worst} worst / {r.resp_differentiator} differentiator)" for r in T[T.pt85_belief].itertuples()),
         "the six beliefs PT85 named"],
        ["L25_person", f"Q24 best {q1:.3f} ({k24} of {c24}) vs Q25 worst {q2:.3f} ({k25} of {c25})", f"worst-case SE {qse:.4f}; separated {qsep}"],
        ["most_written", "; ".join(f"{r.entry_id} {r.resp_best + r.resp_worst + r.resp_differentiator}" for r in T.assign(t=T.resp_best + T.resp_worst + T.resp_differentiator).sort_values(['t', 'entry_id'], ascending=[False, True]).head(5).itertuples()),
         "respondents across the three frames"],
    ])

    # ---- visual: dumbbell best vs worst per lexicon entry (written at least once), class letter at right; differentiator as open square
    lc.setup_plot()
    V = T[(T.resp_best + T.resp_worst + T.resp_differentiator) > 0].sort_values(["share_best", "entry_id"], ascending=[True, True]).reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(11.5, 0.36 * len(V) + 2.2))
    cl = {"satisfier": "S", "dissatisfier": "D", "critical (both)": "C", "rare": "r", "one frame only, not separated": "1"}
    for i, r in V.iterrows():
        ax.plot([r.share_best, r.share_worst], [i, i], color=lc.GRID, lw=2.4, zorder=1)
        ax.scatter(r.share_best, i, marker="o", s=46, color=lc.C1, zorder=3)
        ax.scatter(r.share_worst, i, marker="X", s=52, color=lc.C2, zorder=3)
        ax.scatter(r.share_differentiator, i, marker="s", s=30, facecolor="none", edgecolor=lc.INK, zorder=2)
        ax.text(1.06, i, f"{cl[r.class_INFERRED]}  {r.resp_best}/{r.resp_worst}/{r.resp_differentiator}", va="center", fontsize=8, clip_on=False,
                fontweight="bold" if r.entry_id in PT85 else "normal")
    ax.set_yticks(range(len(V)))
    ax.set_yticklabels([f"{r.entry_id}{' *' if r.pt85_belief else ''} · {lc.short(r.concept + ' (' + r.vendor_term.split(';')[0] + ')', 54)}" for r in V.itertuples()], fontsize=8)
    ax.set_xlim(-0.01, 1.03)
    ax.set_xlabel("share of respondents whose codable answers in the frame carry the vendor belief")
    ax.grid(axis="x", color=lc.GRID, lw=0.5)
    ax.scatter([], [], marker="o", color=lc.C1, label=f"best (Q22 + Q24; base {base['best']})")
    ax.scatter([], [], marker="X", color=lc.C2, label=f"worst (Q23 + Q25; base {base['worst']})")
    ax.scatter([], [], marker="s", facecolor="none", edgecolor=lc.INK, label=f"what differentiates, abstract (Q21; base {base['differentiator']})")
    ax.legend(loc="upper right", bbox_to_anchor=(0.99, 0.93), fontsize=8, frameon=True)
    ax.text(1.06, len(V) - 0.3, "class  best/worst/Q21", fontsize=8, color=lc.MUTED, clip_on=False)
    ax.set_title("The vendor's own beliefs in decision-makers' best and worst accounts (written answers, lexicon codes)", loc="left", fontsize=11)
    lc.footer(fig, f"{OID} · MK02 satisfiers / dissatisfiers (Johnston 1995) on CODE:lexicon · S satisfier, D dissatisfier (beyond 1.96 × worst-case SE), "
              "C present in both, not separated; r rare (< 5 respondents); 1 one frame only · * belief named by PT85 · lexicon entries never coded are omitted "
              f"({', '.join(never.entry_id) or 'none'}) · codes INFERRED (Phase 5) · written answers only (R08)", y=0.0)
    lc.save(fig, f"{OID}_lexicon.svg")
    print(T[["entry_id", "resp_best", "resp_worst", "resp_differentiator", "share_best", "share_worst", "class_INFERRED"]].to_string())
    print(k24, c24, k25, c25)


if __name__ == "__main__":
    main()
