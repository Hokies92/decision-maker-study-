#!/usr/bin/env python3
"""L20261211-06 — LM13 (new method candidate) Goodman–Kruskal tau on answer-level codes with a within-respondent permutation
null: how much does the question a decision-maker was asked shape what their written answer is about?

A vendor learns about customers by asking — win/loss reviews, 'why did you choose us?'. The study asked five ways: in the abstract
(Q21 'What most differentiates a vendor/supplier from their competition?'), about the most and least effective sales teams
(Q22, Q23), and about the primary contact in the best and worst relationships (Q24, Q25). For each coding layer, tau(code | question)
is the share of the error in guessing an answer's primary code that knowing the question removes (Goodman & Kruskal 1954).
Predictors: (a) the question (Q21–Q25, five categories); among Q22–Q25 only: (b) best vs worst; (c) sales team vs person.
Layers (Phase 5 primary codes, INFERRED): valence (the calibration: best/worst should predict it), SERVQUAL dimension, attribution,
gate, behaviour; and the highest means-end rung an answer reaches (attribute < consequence < value; its primary code is always the
attribute, so the primary would carry no information).
Unit: codable answers (lab_common.written_frames; 709 answers to Q21–Q25 from the respondents who wrote them). Answers of one person
are not independent, so the null shuffles question labels among each respondent's own answers (2,000 seeded draws): the test asks
whether the question matters within the same people. A free shuffle across all answers is reported beside it. BH across all cells.
Why a new method (LM13): LM12 (2026-12-10) is defined on group tables of structured fields (its prerequisites 1 and 6); here the
table is answers × codes from written text, which needs a clustered null. Stays within written answers only (R08); no survey share
is touched; no respondent is given a level or stakeholder type.
Writes outputs/L20261211-06_tau.csv, _tables.csv, _tau.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-11/scripts/L06_lm13_question_shapes_answer.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261211-06"
SIMS = 2000
LAYERS = ["valence", "servqual", "attribution", "gate", "meansend", "behaviour"]
LAYER_LABEL = {"valence": "valence (calibration)", "servqual": "SERVQUAL dimension", "attribution": "who is credited or blamed", "gate": "gate described",
               "meansend": "highest means-end rung", "behaviour": "behaviour (30 codes)"}
PRED = {"question": ("Q21–Q25: the question asked (5)", None), "best_worst": ("best vs worst (Q22–Q25)", {"Q22": "best", "Q24": "best", "Q23": "worst", "Q25": "worst"}),
        "team_person": ("sales team vs person (Q22–Q25)", {"Q22": "team", "Q23": "team", "Q24": "person", "Q25": "person"})}
COMBO = {"valence": "MK02:CODE:valence", "servqual": "MK03:CODE:servqual", "attribution": "QL01:CODE:attribution", "gate": "QL02:CODE:gate",
         "meansend": "QL01:CODE:meansend", "behaviour": "QL02:CODE:behaviour"}


def gk_tau(x, y, kx=None, ky=None):
    """tau(y | x) for integer-coded label arrays (Goodman & Kruskal 1954)."""
    kx = int(x.max()) + 1 if kx is None else kx
    ky = int(y.max()) + 1 if ky is None else ky
    T = np.bincount(x * ky + y, minlength=kx * ky).reshape(kx, ky).astype(float)
    T = T[T.sum(1) > 0]
    N = T.sum()
    cj = T.sum(0)
    ri = T.sum(1)
    e0 = N - (cj ** 2).sum() / N
    e1 = N - ((T ** 2).sum(1) / ri).sum()
    return float((e0 - e1) / e0) if e0 > 0 else float("nan")


def shuffle_within(x, gid, base_order, rng):
    """Permute labels among each respondent's own answers: sort by respondent, random order inside each respondent."""
    order = np.lexsort((rng.random(len(x)), gid))
    out = np.empty_like(x)
    out[base_order] = x[order]
    return out


def main():
    codes, base, codable = lc.written_frames()
    prim = codes[(codes.primary == "True") & codes.layer.isin(LAYERS)]
    A = prim.pivot_table(index=["answer_id", "respid", "item"], columns="layer", values="code", aggfunc="first").reset_index()
    # means-end: the primary code is always the attribute rung, so the layer is read as the HIGHEST rung an answer reaches
    rank = {"M-ATTRIBUTE": 1, "M-CONSEQUENCE": 2, "M-VALUE": 3}
    me = codes[codes.layer == "meansend"].assign(r=lambda d: d.code.map(rank)).groupby("answer_id").r.max().map({v: k for k, v in rank.items()})
    A["meansend"] = A.answer_id.map(me)
    A = A[A["item"].isin(["Q21", "Q22", "Q23", "Q24", "Q25"])].sort_values("answer_id").reset_index(drop=True)
    rows, tabs = [], []
    seed = 20261211
    for pk, (plab, mp) in PRED.items():
        S0 = A if mp is None else A[A["item"].isin(mp)].reset_index(drop=True)
        for lay in LAYERS:
            S = S0[S0[lay].notna()].reset_index(drop=True)  # an answer without a primary code in the layer is left out of that layer only
            x = S["item"].values if mp is None else S["item"].map(mp).values
            xi = pd.factorize(x, sort=True)[0]
            gid = pd.factorize(S.respid.values, sort=True)[0]
            base_order = np.argsort(gid, kind="stable")
            groups = [np.array(ix) for ix in S.groupby("respid").indices.values()]
            y = S[lay].values
            yi = pd.factorize(y, sort=True)[0]
            kx, ky = int(xi.max()) + 1, int(yi.max()) + 1
            tau = gk_tau(xi, yi, kx, ky)
            rng = np.random.default_rng(seed)
            seed += 1
            null_w = np.array([gk_tau(shuffle_within(xi, gid, base_order, rng), yi, kx, ky) for _ in range(SIMS)])
            null_f = np.array([gk_tau(rng.permutation(xi), yi, kx, ky) for _ in range(SIMS)])
            rows.append({"predictor": pk, "predictor_label": plab, "layer": lay, "layer_label": LAYER_LABEL[lay], "answers": len(S),
                         "respondents": S.respid.nunique(), "respondents_with_2plus": int(sum(len(g) > 1 for g in groups)), "categories_x": len(set(x)),
                         "categories_y": len(set(y)), "tau": round(tau, 5), "null_within_median": round(float(np.median(null_w)), 5),
                         "null_within_p95": round(float(np.quantile(null_w, 0.95)), 5), "p_within": (1 + int((null_w >= tau).sum())) / (SIMS + 1),
                         "null_free_median": round(float(np.median(null_f)), 5), "p_free": (1 + int((null_f >= tau).sum())) / (SIMS + 1),
                         "combo_id": COMBO[lay]})
            ct = pd.crosstab(pd.Series(x, name="x"), pd.Series(y, name="code"))
            for xv in ct.index:
                for c in ct.columns:
                    tabs.append({"predictor": pk, "layer": lay, "x": xv, "code": c, "answers": int(ct.loc[xv, c]),
                                 "share_of_x": round(float(ct.loc[xv, c] / ct.loc[xv].sum()), 4)})
    D = pd.DataFrame(rows)
    D["p_within_bh"] = lc.bh(D.p_within.values).round(5)
    D["p_free_bh"] = lc.bh(D.p_free.values).round(5)
    D["beyond_within_null_bh"] = D.p_within_bh < 0.05
    D["p_within"] = D.p_within.round(5)
    D["p_free"] = D.p_free.round(5)
    lc.write_csv(D, f"{OID}_tau.csv")
    Tb = pd.DataFrame(tabs)
    lc.write_csv(Tb, f"{OID}_tables.csv")

    q = D[D.predictor == "question"].set_index("layer")
    bw = D[D.predictor == "best_worst"].set_index("layer")
    tp = D[D.predictor == "team_person"].set_index("layer")
    sub = Tb[(Tb.predictor == "team_person") & (Tb.layer == "attribution")].pivot(index="code", columns="x", values="share_of_x")
    sq = Tb[(Tb.predictor == "question") & (Tb.layer == "meansend")].pivot(index="code", columns="x", values="share_of_x")
    sg = Tb[(Tb.predictor == "question") & (Tb.layer == "gate")].pivot(index="code", columns="x", values="share_of_x").fillna(0)
    lc.write_summary(OID, [
        ["answers", int(q.answers.iloc[0]), f"codable answers to Q21–Q25 from {int(q.respondents.iloc[0])} respondents; {int(q.respondents_with_2plus.iloc[0])} wrote 2 or more"],
        ["tau_question", "; ".join(f"{l} {q.loc[l, 'tau']:.3f}" for l in LAYERS), "tau(code | Q21–Q25)"],
        ["tau_best_worst", "; ".join(f"{l} {bw.loc[l, 'tau']:.3f}" for l in LAYERS), "tau(code | best vs worst), Q22–Q25"],
        ["tau_team_person", "; ".join(f"{l} {tp.loc[l, 'tau']:.3f}" for l in LAYERS), "tau(code | team vs person), Q22–Q25"],
        ["beyond_within_null_bh", int(D.beyond_within_null_bh.sum()), "; ".join(f"{r.layer} | {r.predictor} τ {r.tau:.3f}" for r in D[D.beyond_within_null_bh].itertuples())],
        ["not_beyond_within_null_bh", int((~D.beyond_within_null_bh).sum()), "; ".join(f"{r.layer} | {r.predictor} τ {r.tau:.3f} (p_BH {r.p_within_bh:.3f})" for r in D[~D.beyond_within_null_bh].itertuples())],
        ["largest_non_valence", f"{D[D.layer != 'valence'].sort_values('tau').iloc[-1].layer} | {D[D.layer != 'valence'].sort_values('tau').iloc[-1].predictor}",
         f"τ {D[D.layer != 'valence'].tau.max():.3f}"],
        ["attribution_by_team_person", "; ".join(f"{c}: team {sub.loc[c, 'team']:.3f}, person {sub.loc[c, 'person']:.3f}" for c in sub.index), "share of answers, primary attribution"],
        ["meansend_by_question", "; ".join(f"{x}: " + ", ".join(f"{c.replace('M-', '').lower()} {sq.loc[c, x]:.2f}" for c in sq.index) for x in sq.columns), "share of answers by the highest means-end rung reached"],
        ["gate_by_question", "; ".join(f"{x}: agree {sg.loc['G-AGREE', x]:.2f}, vision {sg.loc['G-VISION', x]:.2f}, case {sg.loc['G-CASE', x]:.2f}, "
                                       f"relationship {sg.loc['G-RELATIONSHIP', x]:.2f}, none {sg.loc['G-NONE', x]:.2f}" for x in sg.columns), "share of answers, primary gate"],
        ["sims", SIMS, "seeded draws per cell (within-respondent and free shuffles)"],
    ])

    # ---- visual: tau by layer × predictor (grouped dots with the within-null 95th percentile as a tick)
    lc.setup_plot()
    fig, ax = plt.subplots(figsize=(12.5, 6.4))
    fig.subplots_adjust(top=0.84)
    y = np.arange(len(LAYERS))[::-1]
    for (pk, (plab, _)), dy, mk, col in zip(PRED.items(), (0.22, 0.0, -0.22), ("o", "D", "s"), (lc.C1, lc.C2, lc.C3)):
        d = D[D.predictor == pk].set_index("layer").loc[LAYERS]
        ax.scatter(d.tau, y + dy, marker=mk, s=50, color=col, zorder=3, label=plab)
        ax.scatter(d.null_within_p95, y + dy, marker="|", s=160, color=lc.INK, zorder=2)
        for yi, (lay, r) in zip(y, d.iterrows()):
            ax.text(max(r.tau, r.null_within_p95) * 1.12 + 0.0008, yi + dy, f"{r.tau * 100:.1f}%{' ●' if r.beyond_within_null_bh else ''}", va="center", fontsize=7.6)
    ax.scatter([], [], marker="|", s=160, color=lc.INK, label="95th percentile of the within-respondent null")
    ax.set_yticks(y)
    ax.set_yticklabels([LAYER_LABEL[l] for l in LAYERS], fontsize=9)
    ax.set_xscale("symlog", linthresh=0.02)
    ax.set_xlim(0, 1.0)
    ax.set_xticks([0, 0.01, 0.02, 0.05, 0.1, 0.2, 0.5, 1.0])
    ax.set_xticklabels(["0", "1%", "2%", "5%", "10%", "20%", "50%", "100%"])
    ax.set_xlabel("Goodman–Kruskal τ: share of the error in guessing an answer's code removed by knowing the question (● beyond the null after BH)")
    ax.grid(axis="x", color=lc.GRID, lw=0.5)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.14), ncol=2, fontsize=8, frameon=False)
    fig.text(0.01, 0.95, "Does the question shape the answer? Written answers to Q21 (differentiator), Q22/Q23 (most / least effective sales teams), "
             "Q24/Q25 (best / worst primary contact)", fontsize=10.5, ha="left")
    fig.text(0.01, 0.905, "Each code layer of the Phase 5 frame (primary code per answer); valence is the calibration — the frame is built to predict it", fontsize=8.8,
             ha="left", color=lc.MUTED)
    lc.footer(fig, f"{OID} · LM13 Goodman–Kruskal τ on answer-level codes with a within-respondent permutation null (Goodman & Kruskal 1954; Good 2005) · "
              f"data outputs/{OID}_tau.csv, outputs/{OID}_tables.csv · {SIMS} seeded draws per cell; BH over {len(D)} cells · written answers only (R08) · codes INFERRED · "
              "no respondent is given a level or stakeholder type", y=-0.1)
    lc.save(fig, f"{OID}_tau.svg")
    print(D[["predictor", "layer", "tau", "null_within_p95", "p_within_bh", "p_free_bh"]].to_string())
    print(sub)
    print(sq)


if __name__ == "__main__":
    main()
