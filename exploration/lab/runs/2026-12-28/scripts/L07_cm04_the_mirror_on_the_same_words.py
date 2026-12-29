#!/usr/bin/env python3
"""L20261228-07 — CM04 correlation of two measures across groups, as a MIRROR and as a REPLICATION NAMED IN ADVANCE (the replication quota
proposed from PT105): PT35 holds that what is common stops setting a vendor apart — in groups whose salespeople more often arrive knowing the
business, fewer call a meeting about their business problems a differentiator. Reflected across the line between what decision-makers
RECEIVE and what they VALUE, on pairs where the two sides use the same words or the same concept: where more receive it, do fewer value it?

Design (stated before results): four concept-matched pairs, each one engine-valid CM04 combination (valid.csv), named here with its role:
  M1 (primary, identical wording) Q12_7 'The information is what I was looking for at that point in time.' agree or strongly agree (vendor
     material, received) ↔ Q13_7 the same words, 'Important, and a differentiator' (valued);
  M2 Q8_5 'Understands my issues and where they can help' 'Frequently' (received) ↔ Q11_3 'The sales person clearly shows they understand my
     business issues…' selected as a valuable meeting (valued);
  M3 Q8_4 'Can relate to my role and responsibilities in the organization' 'Frequently' (received) ↔ Q11_5 'It's clear that the sales person
     understands my role and my problems.' selected (valued);
  M4 (anchor, the answers behind PT35) Q8_3 'Knowledgeable about my specific business' 'Frequently' ↔ Q13_3 'Addresses not only their product,
     but my business problems.' 'Important, and a differentiator' — robustness only, never counted as replication.
Concept matching is the lab's (INFERRED). Values per group from 04_analytics_library/outputs/T02/summary_measures.csv (Q11 shares selecting
from the gate profile). r = Pearson across the 39 groups (n >= 25). Null: each measure's 39 values permuted within its own dimension
(restricted; groups of different dimensions share respondents), 9,999 seeded draws (seed 20261228); prediction fixed before results from
PT35: r < 0, one-sided p; BH across M1–M3. Beside it, descriptive: r inside each dimension with >= 3 groups (how often the sign holds within
one segment line). Disclosure: the four pairs are among the 701 pairs of yesterday's co-movement network (L20261227-09_pairs.csv); that file
was not read for these pairs before this design was fixed.
Rules: ecological — links describe groups, not people (R07, the CM04 condition); one share per measure, never combined or differenced (R01);
groups n >= 25 (R05). No respondent is given a role level or stakeholder type. The study date is not used.
Writes outputs/L20261228-07_pairs.csv, _within.csv, _mirror.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-28/scripts/L07_cm04_the_mirror_on_the_same_words.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261228-07"
SEED, DRAWS = 20261228, 9999
PAIRS = [("M1", "primary (identical wording)", "Q12_7__top2", "Q13_7__differentiator", "CM04:Q12_7__top2+Q13_7__differentiator",
          "material is what I was looking for (agree)", "the same, a differentiator"),
         ("M2", "replication", "Q8_5__topbox", "Q11_3", "CM04:Q11_3+Q8_5__topbox", "understands my issues (frequently)", "shows they understand my business issues (valuable)"),
         ("M3", "replication", "Q8_4__topbox", "Q11_5", "CM04:Q11_5+Q8_4__topbox", "can relate to my role (frequently)", "understands my role and problems (valuable)"),
         ("M4", "anchor (answers behind PT35; robustness)", "Q8_3__topbox", "Q13_3__differentiator", "CM04:Q8_3__topbox+Q13_3__differentiator",
          "knows my specific business (frequently)", "addresses my business problems, a differentiator")]


def main():
    gp, coh = lc.gate_profile(), lc.cohorts()
    valid = set(lc.rd("06_visualization/inventory/valid.csv").combo_id)
    groups = lc.groups39(coh)
    sm = lc.rd("04_analytics_library/outputs/T02/summary_measures.csv")
    smi = sm.set_index(["measure", "cohort"]).value
    fields = sorted({f for p in PAIRS for f in p[2:4]})
    X = pd.DataFrame([[float(smi[(f, g)]) if (f, g) in smi.index else lc.sel_share(gp, f, g) for f in fields] for g in groups], index=groups, columns=fields)
    dims = np.array([coh.loc[g, "dimension_id"] for g in groups])
    blocks = [np.where(dims == d)[0] for d in dict.fromkeys(dims)]
    rng = np.random.default_rng(SEED)
    obs = {p[0]: float(np.corrcoef(X[p[2]], X[p[3]])[0, 1]) for p in PAIRS}
    le = {p[0]: 0 for p in PAIRS}
    two = {p[0]: 0 for p in PAIRS}
    nulls = {p[0]: [] for p in PAIRS}
    V = X.values
    fi = {f: i for i, f in enumerate(fields)}
    for _ in range(DRAWS):
        Z = V.copy()
        for c in range(Z.shape[1]):
            for b in blocks:
                Z[b, c] = V[rng.permutation(b), c]
        for p in PAIRS:
            r = float(np.corrcoef(Z[:, fi[p[2]]], Z[:, fi[p[3]]])[0, 1])
            nulls[p[0]].append(r)
            le[p[0]] += r <= obs[p[0]] + 1e-12
            two[p[0]] += abs(r) >= abs(obs[p[0]]) - 1e-12
    rows = []
    for p in PAIRS:
        assert p[4] in valid, p[4]
        nl = np.array(nulls[p[0]])
        rows.append({"pair": p[0], "role": p[1], "received": p[2], "valued": p[3], "received_label": p[5], "valued_label": p[6], "groups": len(groups),
                     "r": round(obs[p[0]], 4), "null_lo95": round(float(np.quantile(nl, 0.025)), 4), "null_hi95": round(float(np.quantile(nl, 0.975)), 4),
                     "p_one_sided_negative": round((1 + le[p[0]]) / (DRAWS + 1), 5), "p_two_sided": round((1 + two[p[0]]) / (DRAWS + 1), 5),
                     "received_all319": round(float(smi[(p[2], lc.ALL)]) if (p[2], lc.ALL) in smi.index else lc.sel_share(gp, p[2], lc.ALL), 4),
                     "valued_all319": round(float(smi[(p[3], lc.ALL)]) if (p[3], lc.ALL) in smi.index else lc.sel_share(gp, p[3], lc.ALL), 4), "combo_id": p[4]})
    R = pd.DataFrame(rows)
    rep = R.pair.isin(["M1", "M2", "M3"])
    R["p_bh"] = np.nan
    R.loc[rep, "p_bh"] = np.round(lc.bh(R.loc[rep, "p_one_sided_negative"].values), 5)
    R["prediction"] = ["held" if (r.pair != "M4" and r.r < 0 and r.p_bh < 0.05) else ("direction only" if r.r < 0 else "not held") if r.pair != "M4" else
                       ("anchor negative" if r.r < 0 else "anchor not negative") for r in R.itertuples()]
    lc.write_csv(R, f"{OID}_pairs.csv")
    W = []
    for d in dict.fromkeys(dims):
        gs = [g for g, dd in zip(groups, dims) if dd == d]
        if len(gs) < 3:
            continue
        for p in PAIRS:
            W.append({"dimension": d, "groups": len(gs), "pair": p[0], "r_within": round(float(np.corrcoef(X.loc[gs, p[2]], X.loc[gs, p[3]])[0, 1]), 4)})
    W = pd.DataFrame(W)
    lc.write_csv(W, f"{OID}_within.csv")
    lc.write_summary(OID, [
        ["pairs", "; ".join(f"{r.pair} r {r.r:+.3f} (one-sided p {r.p_one_sided_negative:.4f}" + (f", BH {r.p_bh:.4f}" if r.pair != 'M4' else "") + f"; null 95% {r.null_lo95:+.2f} to {r.null_hi95:+.2f}) — {r.prediction}" for r in R.itertuples()),
         "r across the 39 groups; prediction from PT35: r < 0"],
        ["primary", f"M1 r {R.iloc[0].r:+.3f}; one-sided p {R.iloc[0].p_one_sided_negative:.4f}; BH {R.iloc[0].p_bh:.4f}", f"identical wording, received ↔ valued — {R.iloc[0].prediction}"],
        ["replications_held", int((R.prediction == "held").sum()), "of M1–M3 (sign negative and BH < 0.05)"],
        ["negative_direction", int(((R.r < 0) & rep).sum()), "of M1–M3 with r < 0"],
        ["within_sign", "; ".join(f"{p}: negative in {int((W[W.pair == p].r_within < 0).sum())} of {int((W.pair == p).sum())} lines" for p in ["M1", "M2", "M3", "M4"]),
         "r inside each segment line with >= 3 groups (descriptive)"],
        ["all_319", "; ".join(f"{r.pair} received {r.received_all319:.3f} / valued {r.valued_all319:.3f}" for r in R.itertuples()), "each share on its own question; never differenced (R01)"],
    ])

    # ---- visual: four scatter panels, groups as points (marker = segment line), r and band in each title
    lc.setup_plot()
    fig, axs = plt.subplots(2, 2, figsize=(14, 11))
    dmark = {d: m for d, m in zip(dict.fromkeys(dims), ["o", "s", "D", "^", "v", "P", "X", "<", ">", "*", "d"])}
    for ax, p, r in zip(axs.ravel(), PAIRS, R.itertuples()):
        for g, d in zip(groups, dims):
            ax.scatter(X.loc[g, p[2]], X.loc[g, p[3]], marker=dmark[d], s=40, facecolor="white", edgecolor=lc.C1 if p[0] != "M4" else lc.MUTED, lw=0.9)
        b, a = np.polyfit(X[p[2]], X[p[3]], 1)
        xs = np.linspace(X[p[2]].min(), X[p[2]].max(), 10)
        ax.plot(xs, a + b * xs, color=lc.INK, lw=1, ls="--")
        ax.set_xlabel(f"received: {p[5]} ({p[2]})", fontsize=8)
        ax.set_ylabel(f"valued: {p[6]} ({p[3]})", fontsize=8)
        ax.set_title(f"{p[0]} · {p[1]}\nr {r.r:+.2f} across 39 groups (shuffle band {r.null_lo95:+.2f} to {r.null_hi95:+.2f}); one-sided p {r.p_one_sided_negative:.3f} — {r.prediction}",
                     loc="left", fontsize=8.6)
    hd = [plt.Line2D([], [], marker=dmark[d], ls="", markerfacecolor="white", markeredgecolor=lc.INK, label=lc.DIM_TAG.get(d, d)) for d in dmark]
    fig.legend(handles=hd, loc="lower center", ncol=11, fontsize=7.6, frameon=False, bbox_to_anchor=(0.5, 0.025))
    fig.suptitle("The mirror on the same words: across kinds of decision-maker, where more receive it, do fewer value it? (replication of PT35 named in advance)", x=0.01, ha="left", fontsize=11.5)
    fig.tight_layout(rect=(0, 0.06, 1, 0.95))
    lc.footer(fig, f"{OID} · CM04 correlation across groups (Robinson 1950; ecological, R07) · pairs and prediction (r < 0, from PT35) fixed before results; M4 anchor = robustness · "
              "restricted permutation null within each segment line, 9,999 draws, BH across M1–M3 · each share on its own question, never differenced (R01) · groups, not people", y=0.012)
    lc.save(fig, f"{OID}_mirror.svg")
    print(open(lc.OUT / f"{OID}_summary.csv").read())


if __name__ == "__main__":
    main()
