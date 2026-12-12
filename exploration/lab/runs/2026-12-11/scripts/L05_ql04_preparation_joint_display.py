#!/usr/bin/env python3
"""L20261211-05 — QL04 joint display of survey and written results: preparation. What salespeople arrive with (the survey, Q8,
Agree gate) set beside what decision-makers credit in their best vendor relationships and blame in their worst (the written
accounts, Q22–Q25), concept by concept — never on one axis, never subtracted (R08).

Survey (VERBATIM): Q8 'When you meet with a vendor sales person, in general how often are they prepared for the meeting with you in
the following ways?' — share 'Frequently', all 319 (Q8_1 … Q8_7).
Written: Phase 5 behaviour codes (coding frame v1.2, INFERRED) on Q22/Q24 (best) and Q23/Q25 (worst), and Q21 (differentiator).
Unit: respondents with at least one codable answer in the frame (lab_common.written_frames). Best side counts the code with
polarity '+'; worst side the code with polarity '−'; differentiator any polarity.
Concepts (authored, INFERRED, for Scott) — survey item(s) ↔ behaviour code(s):
  K1 the vendor's own products       Q8_1                ↔ B-PRODUCT-EXPERTISE
  K2 the customer's business         Q8_2, Q8_3, Q8_4    ↔ B-KNOWS-BUSINESS
  K3 the customer's issues and help   Q8_5                ↔ B-SOLVES-PROBLEMS; B-LISTENS
  K4 ready for the customer's questions Q8_6             ↔ B-PREPARED
  K5 evidence from others             Q8_7                ↔ B-PROVEN
Method: QL04 Joint display of survey and written results (Fetters, Curry & Creswell 2013; Guetterman, Fetters & Creswell 2015).
Engine combinations QL04:CODE:behaviour+Q8_1__topbox … +Q8_7__topbox (valid_with_condition: R12 interpretation only). Within the
survey, items of one question are compared by the worst-case SE (bound_check); within the written accounts, best against worst by
the worst-case SE for two frames written partly by the same people (frame_sep). Survey shares and written shares are different
units on different questions: they sit in separate panels and are never compared numerically (R01, R08). Quotes VERBATIM from
05_open_ended/corpus.csv (the shortest codable answer carrying the code; names as in the corpus, D5-4). No respondent is given a
level or stakeholder type, and no respondent's survey answers are joined to their text (none exist).
Writes outputs/L20261211-05_joint.csv, _quotes.csv, _joint.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-11/scripts/L05_ql04_preparation_joint_display.py
"""
import sys
import textwrap
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261211-05"
CONCEPTS = [("K1", "the vendor's own products", ["Q8_1"], ["B-PRODUCT-EXPERTISE"]),
            ("K2", "the customer's business", ["Q8_2", "Q8_3", "Q8_4"], ["B-KNOWS-BUSINESS"]),
            ("K3", "the customer's issues and where to help", ["Q8_5"], ["B-SOLVES-PROBLEMS", "B-LISTENS"]),
            ("K4", "ready for the customer's questions", ["Q8_6"], ["B-PREPARED"]),
            ("K5", "evidence from others (cases)", ["Q8_7"], ["B-PROVEN"])]
FRAMES = ["differentiator", "best", "worst"]


def main():
    gp = lc.gate_profile()
    qm = lc.question_map()
    codes, base, codable = lc.written_frames()
    corpus = lc.rd("05_open_ended/corpus.csv").set_index("answer_id")
    q8 = {f"Q8_{i}": float(gp[(gp["item"] == f"Q8_{i}") & (gp.cohort == lc.ALL) & (gp.o == 4.0)].share_f.iloc[0]) for i in range(1, 8)}
    rows, quotes = [], []
    for kid, klab, items, kc in CONCEPTS:
        m = codes.code.isin(kc)
        for f in FRAMES:
            pol = {"best": ["+"], "worst": ["-"], "differentiator": ["+", "-", ""]}[f]
            sub = codes[m & (codes.f == f) & codes.polarity.isin(pol)]
            k = sub.respid.nunique()
            rows.append({"concept": kid, "concept_INFERRED": klab, "survey_items": "; ".join(items), "codes": "; ".join(kc), "source": "written", "frame": f,
                         "polarity_counted": "/".join(p or "none" for p in pol), "respondents": k, "base_respondents": int(base[f]),
                         "share": round(k / int(base[f]), 4), "survey_item": "", "survey_share_frequently": "",
                         "combo_id": "; ".join(f"QL04:CODE:behaviour+{i}__topbox" for i in items)})
        for it in items:
            rows.append({"concept": kid, "concept_INFERRED": klab, "survey_items": "; ".join(items), "codes": "; ".join(kc), "source": "survey", "frame": "received (Q8, all 319)",
                         "polarity_counted": "", "respondents": "", "base_respondents": 319, "share": round(q8[it], 4), "survey_item": it,
                         "survey_share_frequently": round(q8[it], 4), "combo_id": f"QL04:CODE:behaviour+{it}__topbox"})
        for f, pol in (("best", "+"), ("worst", "-")):
            c = codes[m & (codes.f == f) & (codes.polarity == pol)].drop_duplicates("answer_id")
            c = c.assign(nw=c.answer_id.map(lambda a: int(corpus.loc[a, "n_words"]))).sort_values(["nw", "answer_id"])
            c = c[c.nw >= 4]
            for r in c.head(1).itertuples():
                quotes.append({"concept": kid, "frame": f, "code": r.code, "polarity": pol, "answer_id": r.answer_id, "respid": r.respid, "item": r.item,
                               "text_VERBATIM": corpus.loc[r.answer_id, "text"].strip()})
    D = pd.DataFrame(rows)
    lc.write_csv(D, f"{OID}_joint.csv")
    Q = pd.DataFrame(quotes)
    lc.write_csv(Q, f"{OID}_quotes.csv")

    W = D[D.source == "written"].set_index(["concept", "frame"])
    seps = {}
    for kid, *_ in CONCEPTS:
        b, w = W.loc[(kid, "best")], W.loc[(kid, "worst")]
        seps[kid] = lc.frame_sep(int(b.respondents), int(b.base_respondents), int(w.respondents), int(w.base_respondents))
    s81 = [lc.bound_check(q8["Q8_1"], q8[i], 319) for i in ("Q8_2", "Q8_3", "Q8_4", "Q8_5", "Q8_6", "Q8_7")]
    best_order = sorted(CONCEPTS, key=lambda c: -W.loc[(c[0], "best"), "share"])
    worst_order = sorted(CONCEPTS, key=lambda c: -W.loc[(c[0], "worst"), "share"])
    lc.write_summary(OID, [
        ["bases", "; ".join(f"{f} {int(base[f])}" for f in FRAMES), "respondents with at least one codable answer in the frame"],
        ["survey_q8_frequently", "; ".join(f"{k} {v:.3f}" for k, v in sorted(q8.items(), key=lambda x: -x[1])), "share 'Frequently', all 319, high to low"],
        ["survey_q8_1_above_others_separated", sum(int(s[2]) for s in s81), "of 6 other Q8 items, Q8_1 above beyond the worst-case SE"],
        ["written_best_plus", "; ".join(f"{c[0]} {W.loc[(c[0], 'best'), 'share']:.3f}" for c in best_order), "share of best-frame respondents crediting the concept, high to low"],
        ["written_worst_minus", "; ".join(f"{c[0]} {W.loc[(c[0], 'worst'), 'share']:.3f}" for c in worst_order), "share of worst-frame respondents blaming its absence or failure, high to low"],
        ["written_differentiator", "; ".join(f"{c[0]} {W.loc[(c[0], 'differentiator'), 'share']:.3f}" for c in CONCEPTS), "share of Q21 respondents naming the concept (any polarity)"],
        ["best_vs_worst_separated", "; ".join(f"{k} {'yes' if v[3] else 'no'} ({v[0]:.3f} vs {v[1]:.3f})" for k, v in seps.items()), "best + vs worst −, beyond the worst-case SE for two frames"],
        ["k2_best_over_k1_best", f"K2 {W.loc[('K2', 'best'), 'share']:.3f} vs K1 {W.loc[('K1', 'best'), 'share']:.3f}", "within the best frame (shown, not tested)"],
        ["concepts_INFERRED", "; ".join(f"{k}: {'/'.join(i)} ↔ {'/'.join(c)}" for k, _, i, c in CONCEPTS), "authored concept links, for Scott"],
    ])

    # ---- visual: three panels — survey (received), written (best + / worst −), quotes
    lc.setup_plot()
    fig = plt.figure(figsize=(18, 9.6))
    gs = fig.add_gridspec(1, 3, width_ratios=[1.05, 1, 1.55], wspace=0.08)
    a1, a2, a3 = fig.add_subplot(gs[0]), fig.add_subplot(gs[1]), fig.add_subplot(gs[2])
    fig.subplots_adjust(top=0.84, left=0.2)
    # rows: one per survey item, grouped by concept, concept label on the left
    ylab, ypos, yk = [], [], {}
    yv = 0
    for kid, klab, items, kc in CONCEPTS:
        start = yv
        for it in items:
            ylab.append(f"{kid} · {it} {lc.short(lc.item_text(it, qm), 44)}")
            ypos.append(yv)
            yv += 1
        yk[kid] = (start + yv - 1) / 2
        yv += 0.7
    ypos = np.array(ypos)
    items_all = [i for c in CONCEPTS for i in c[2]]
    vals = [q8[i] for i in items_all]
    a1.barh(ypos, vals, height=0.62, color=[lc.C2 if i == "Q8_1" else lc.C1 for i in items_all], edgecolor=lc.INK, lw=0.4,
            hatch=None)
    for yy, v, i in zip(ypos, vals, items_all):
        a1.text(v + 0.01, yy, f"{v * 100:.0f}%", va="center", fontsize=8)
    a1.set_yticks(ypos)
    a1.set_yticklabels(ylab, fontsize=8)
    a1.set_xlim(0, 0.85)
    a1.invert_yaxis()
    a1.set_xlabel("Survey: share 'Frequently' (all 319)")
    a1.set_title("RECEIVED — Q8, how salespeople arrive\n(survey, share of 319)", loc="left", fontsize=10)
    a1.grid(axis="x", color=lc.GRID, lw=0.5)
    # written panel: one row per concept at its centre
    ky = np.array([yk[c[0]] for c in CONCEPTS])
    bv = np.array([W.loc[(c[0], "best"), "share"] for c in CONCEPTS])
    wv = np.array([W.loc[(c[0], "worst"), "share"] for c in CONCEPTS])
    dv = np.array([W.loc[(c[0], "differentiator"), "share"] for c in CONCEPTS])
    for yy, b, w in zip(ky, bv, wv):
        a2.plot([w, b], [yy, yy], color=lc.GRID, lw=3, zorder=1)
    a2.scatter(bv, ky, marker="^", s=60, color=lc.C3, zorder=3, label="best (Q22/Q24), credited (+)")
    a2.scatter(wv, ky, marker="v", s=60, color=lc.C4, zorder=3, label="worst (Q23/Q25), blamed (−)")
    a2.scatter(dv, ky + 0.35, marker="o", s=30, facecolor="white", edgecolor=lc.MUTED, zorder=3, label="differentiator (Q21), any")
    for (kid, *_), yy, b, w in zip(CONCEPTS, ky, bv, wv):
        sp = seps[kid]
        a2.text(max(b, w) + 0.012, yy - 0.22, f"best {b * 100:.0f}% · worst {w * 100:.0f}%{' *' if sp[3] else ''}", fontsize=7.8, va="center")
    a2.set_ylim(a1.get_ylim())
    a2.set_yticks([])
    a2.set_xlim(0, 0.52)
    a2.set_xlabel("Written: share of respondents with a codable answer in the frame")
    a2.set_title("REMEMBERED — credited in best, blamed in worst\n(written; * best vs worst beyond worst-case SE)", loc="left", fontsize=10)
    a2.legend(loc="lower right", fontsize=7.8, frameon=True, framealpha=0.95)
    a2.grid(axis="x", color=lc.GRID, lw=0.5)
    # quotes panel
    a3.set_xlim(0, 1)
    a3.set_ylim(a1.get_ylim())
    a3.axis("off")
    a3.set_title("   In their words (VERBATIM,\n   shortest codable answer)", loc="left", fontsize=10)
    Qi = Q.set_index(["concept", "frame"])
    for kid, *_ in CONCEPTS:
        yy = yk[kid]
        for f, dy, mk in (("best", -0.42, "▲ best: "), ("worst", 0.42, "▼ worst: ")):
            if (kid, f) in Qi.index:
                r = Qi.loc[(kid, f)]
                t = lc.short(" ".join(str(r.text_VERBATIM).split()), 150)
                a3.text(0.03, yy + dy, textwrap.fill(f"{mk}“{t}” ({r['item']}, respid {r.respid})", 92), fontsize=7.4, va="center",
                        color=lc.INK if f == "best" else "#5a2a4a")
            else:
                a3.text(0.03, yy + dy, f"{mk}(no codable answer carries it)", fontsize=7.4, va="center", color=lc.MUTED)
    fig.text(0.01, 0.955, "Preparation, seen twice: what salespeople arrive with (survey) beside what decision-makers credit and blame in the relationships they remember "
             "(written) — joined by concept only", fontsize=11, ha="left")
    fig.text(0.01, 0.92, "Concepts (INFERRED): " + " · ".join(f"{k} {lab}" for k, lab, _, _ in CONCEPTS), fontsize=8.6, ha="left", color=lc.MUTED)
    lc.footer(fig, f"{OID} · QL04 joint display (Fetters, Curry & Creswell 2013) · data outputs/{OID}_joint.csv, outputs/{OID}_quotes.csv · survey shares (people, Q8) and "
              "written shares (respondents with codable answers, Q21–Q25) are different units on different questions: separate panels, never compared (R01, R08) · "
              "concept links and codes INFERRED · no respondent's survey answers are joined to their text", y=0.04)
    lc.save(fig, f"{OID}_joint.svg")
    print(D[D.source == "written"][["concept", "frame", "respondents", "base_respondents", "share"]].to_string())
    print(seps)
    print(Q[["concept", "frame", "text_VERBATIM"]].to_string())


if __name__ == "__main__":
    main()
