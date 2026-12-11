#!/usr/bin/env python3
"""L20261210-05 — QL02 critical incident technique on one behaviour, teaching: when decision-makers recall their best and their
worst vendors, does 'being taught' appear as an effective incident (insight, a new idea, changing their mind) or as an
ineffective one (being condescended to, not listened to, not respected)? Abstract criteria (Q21) are set beside the
remembered incidents (Q22–Q25).

Method: QL02 Critical incident technique (Flanagan 1954): effective vs ineffective incidents of a behaviour, read from the
Phase 5 codes (05_open_ended/codes.csv; coding frame 05_open_ended/coding_frame.csv). Engine combinations
QL02:CODE:behaviour and QL02:CODE:lexicon (valid.csv). The teaching family (authored, INFERRED for Scott):
    effective   B-INSIGHT (+) 'Brings insight and ideas'; L13 'Being taught something'
    ineffective B-INSIGHT (−); L28 'Being condescended to'; B-RESPECT (−) 'Treats me with respect'; B-LISTENS (−) 'Listens'
Unit: respondents with at least one codable answer in the frame (lab_common.written_frames: differentiator Q21; best Q22+Q24;
worst Q23+Q25), and answers. Best and worst are written partly by the same people: shares are compared only beyond the
worst-case SE (lab_common.frame_sep). Written answers only (R08); no survey share on these axes; the Q13 teaching items are
named in the report as colour, by concept only. No respondent is given a role level or stakeholder type.
Quotes: up to two per side, the shortest codable answers carrying the code (VERBATIM from 05_open_ended/corpus.csv; names kept
as in the corpus, D5-4).
Writes outputs/L20261210-05_incidents.csv, _quotes.csv, _teaching.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-10/scripts/L05_ql02_teaching_incidents.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261210-05"
FAMILY = [  # (code, polarity, side, label)
    ("B-INSIGHT", "+", "effective", "Brings insight and ideas (+)"),
    ("L13", "", "effective", "Being taught something"),
    ("B-INSIGHT", "-", "ineffective", "Brings insight and ideas (−)"),
    ("L28", "", "ineffective", "Being condescended to"),
    ("B-RESPECT", "-", "ineffective", "Treats me with respect (−)"),
    ("B-LISTENS", "-", "ineffective", "Listens (−)"),
]
FRAMES = ["differentiator", "best", "worst"]


def main():
    codes, base, codable = lc.written_frames()
    corpus = lc.rd("05_open_ended/corpus.csv").set_index("answer_id")
    rows = []
    for code, pol, side, lab in FAMILY:
        c = codes[(codes.code == code) & (codes.polarity == pol)]
        for f in FRAMES:
            cf = c[c.f == f]
            rows.append({"code": code, "polarity": pol or "none", "side_INFERRED": side, "label": lab, "frame": f,
                         "respondents": cf.respid.nunique(), "answers": cf.answer_id.nunique(), "base_respondents": int(base[f]),
                         "share_of_base": round(cf.respid.nunique() / int(base[f]), 4), "items": "; ".join(sorted(cf["item"].unique())) or "—",
                         "combo_id": "QL02:CODE:lexicon" if code.startswith("L") else "QL02:CODE:behaviour"})
    D = pd.DataFrame(rows)
    # family totals per frame (a respondent counted once per side)
    tot = []
    for side in ["effective", "ineffective"]:
        keys = [(c, p) for c, p, s, _ in FAMILY if s == side]
        m = np.zeros(len(codes), bool)
        for c, p in keys:
            m |= ((codes.code == c) & (codes.polarity == p)).values
        sub = codes[m]
        for f in FRAMES:
            k = sub[sub.f == f].respid.nunique()
            tot.append({"code": "FAMILY", "polarity": "", "side_INFERRED": side, "label": f"any {side} teaching incident", "frame": f, "respondents": k,
                        "answers": sub[sub.f == f].answer_id.nunique(), "base_respondents": int(base[f]), "share_of_base": round(k / int(base[f]), 4),
                        "items": "; ".join(sorted(sub[sub.f == f]["item"].unique())) or "—", "combo_id": "QL02:CODE:behaviour; QL02:CODE:lexicon"})
    D = pd.concat([D, pd.DataFrame(tot)], ignore_index=True)
    lc.write_csv(D, f"{OID}_incidents.csv")

    q = []
    for code, pol, side, lab in FAMILY:
        c = codes[(codes.code == code) & (codes.polarity == pol)].drop_duplicates("answer_id")
        c = c.assign(nw=c.answer_id.map(lambda a: int(corpus.loc[a, "n_words"]))).sort_values(["nw", "answer_id"])
        for r in c.head(2).itertuples():
            q.append({"code": code, "polarity": pol or "none", "label": lab, "answer_id": r.answer_id, "respid": r.respid, "item": r.item, "frame": r.f,
                      "text_VERBATIM": corpus.loc[r.answer_id, "text"].strip()})
    Q = pd.DataFrame(q)
    lc.write_csv(Q, f"{OID}_quotes.csv")

    T = D[D.code == "FAMILY"].set_index(["side_INFERRED", "frame"])
    eb, ew = T.loc[("effective", "best")], T.loc[("effective", "worst")]
    ib, iw = T.loc[("ineffective", "best")], T.loc[("ineffective", "worst")]
    e_sep = lc.frame_sep(eb.respondents, eb.base_respondents, ew.respondents, ew.base_respondents)
    i_sep = lc.frame_sep(iw.respondents, iw.base_respondents, ib.respondents, ib.base_respondents)
    by = D[D.code != "FAMILY"]
    lc.write_summary(OID, [
        ["base_respondents", "; ".join(f"{f} {int(base[f])}" for f in FRAMES), "respondents with at least one codable answer in the frame"],
        ["effective_by_frame", "; ".join(f"{f} {int(T.loc[('effective', f), 'respondents'])} ({T.loc[('effective', f), 'share_of_base'] * 100:.1f}%)" for f in FRAMES), "respondents with any effective teaching incident"],
        ["ineffective_by_frame", "; ".join(f"{f} {int(T.loc[('ineffective', f), 'respondents'])} ({T.loc[('ineffective', f), 'share_of_base'] * 100:.1f}%)" for f in FRAMES), "respondents with any ineffective teaching incident"],
        ["effective_best_vs_worst", f"{e_sep[0]:.3f} vs {e_sep[1]:.3f}", f"worst-case SE {e_sep[2]:.3f}; separated beyond 1.96 × SE: {e_sep[3]}"],
        ["ineffective_worst_vs_best", f"{i_sep[0]:.3f} vs {i_sep[1]:.3f}", f"worst-case SE {i_sep[2]:.3f}; separated beyond 1.96 × SE: {i_sep[3]}"],
        ["codes_best", "; ".join(f"{r.label} {r.respondents}" for r in by[by.frame == "best"].itertuples()), "respondents"],
        ["codes_worst", "; ".join(f"{r.label} {r.respondents}" for r in by[by.frame == "worst"].itertuples()), "respondents"],
        ["codes_differentiator", "; ".join(f"{r.label} {r.respondents}" for r in by[by.frame == "differentiator"].itertuples()), "respondents"],
        ["l28_items", by[(by.code == "L28") & (by.frame == "worst")]["items"].iloc[0], "where 'being condescended to' is written among the worst"],
        ["quotes", len(Q), "shortest answers carrying each code (VERBATIM), in outputs/" + f"{OID}_quotes.csv"],
    ])

    # ---- visual: per code, respondents by frame (three markers), effective above, ineffective below; numbers = respondents
    lc.setup_plot()
    fig, ax = plt.subplots(figsize=(12.5, 5.8))
    labels = [lab for _, _, _, lab in FAMILY] + ["any effective teaching incident", "any ineffective teaching incident"]
    keys = [(c, p or "none") for c, p, _, _ in FAMILY] + [("FAMILY", "e"), ("FAMILY", "i")]
    mk = {"differentiator": ("s", lc.MUTED, "Q21 what differentiates (abstract)"), "best": ("o", lc.C3, "best: Q22 + Q24"), "worst": ("X", lc.C2, "worst: Q23 + Q25")}
    ys = np.arange(len(labels))[::-1]
    for yi, (code, pol), lab in zip(ys, keys, labels):
        if code == "FAMILY":
            sub = D[(D.code == "FAMILY") & (D.side_INFERRED == ("effective" if pol == "e" else "ineffective"))]
        else:
            sub = D[(D.code == code) & (D.polarity == pol)]
        for k, f in enumerate(FRAMES):
            r = sub[sub.frame == f].iloc[0]
            m, col, _ = mk[f]
            ax.scatter(r.share_of_base, yi + (k - 1) * 0.22, marker=m, s=46, color=col, edgecolor=lc.INK, lw=0.5, zorder=3)
            ax.text(r.share_of_base + 0.003, yi + (k - 1) * 0.22, f"{int(r.respondents)}", va="center", fontsize=7.5)
    ax.axhline(ys[1] - 0.5, color=lc.INK, lw=0.6)
    ax.axhline(ys[5] - 0.5, color=lc.INK, lw=0.6)
    ax.set_yticks(ys)
    ax.set_yticklabels([("◆ " if "any" in lab else "") + lab for lab in labels], fontsize=8.8)
    ax.text(-0.003, ys[0] + 0.55, "EFFECTIVE (INFERRED)", fontsize=8, ha="right", color=lc.C3, fontweight="bold")
    ax.text(-0.003, ys[2] + 0.62, "INEFFECTIVE (INFERRED)", fontsize=8, ha="right", color=lc.C2, fontweight="bold")
    for f in FRAMES:
        m, col, lab = mk[f]
        ax.scatter([], [], marker=m, color=col, edgecolor=lc.INK, lw=0.5, label=lab)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.11), ncol=3, fontsize=8, frameon=False)
    ax.set_xlim(-0.01, D.share_of_base.max() + 0.03)
    ax.set_xlabel("Share of respondents with a codable answer in the frame (numbers on points = respondents)")
    ax.grid(axis="x", color=lc.GRID, lw=0.6)
    ax.set_title("Teaching, recalled: as insight among the best, as condescension and disrespect among the worst — written answers Q21–Q25", loc="left", fontsize=10)
    lc.footer(fig, f"{OID} · QL02 critical incident technique (Flanagan 1954) on Phase 5 codes · data outputs/{OID}_incidents.csv, quotes outputs/{OID}_quotes.csv · family of codes authored, "
              "INFERRED · bases: respondents with a codable answer in each frame; best and worst written partly by the same people (compared only beyond the worst-case SE) · written "
              "answers only (R08) · small counts: read as direction · readings INFERRED", y=-0.07)
    lc.save(fig, f"{OID}_teaching.svg")
    print(D.to_string())
    print(Q[["code", "answer_id", "text_VERBATIM"]].to_string())


if __name__ == "__main__":
    main()
