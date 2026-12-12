#!/usr/bin/env python3
"""L20261211-08 — LM14 (new method candidate) Procrustes concordance of group maps between questions (PROTEST) with a restricted
permutation null: does a segment keep its place on the map from gate to gate — or does each gate redraw the map?

A vendor builds one segment map (personas, tiers, verticals) and uses it from first contact to the business case. Here every
question gets its own map of the 39 published groups (n >= 25, 11 non-overlapping dimensions): each group's deviation from the
all-319 answer profile, scaled by sqrt(n) so sampling noise is of comparable size in every group, reduced to its first two principal
axes (the CM03 step; engine combinations CM03:<question items> in valid.csv). Two maps are compared by the symmetric Procrustes
correlation r (Gower 1971; Jackson 1995): rotation and reflection free, 0 = unrelated arrangements, 1 = the same arrangement.
Null: groups are relabelled only within their own dimension (restricted permutation; Anderson & ter Braak 2003), 999 seeded draws
per pair, which keeps each dimension's partition structure (e.g. IT and business groups always lie opposite each other around all
319) and breaks only which segment sits where. BH across all pairs. Robustness: the same with three axes.
Rules: no value of one question is subtracted from, ratioed with or put on one axis with another's (R01): only the arrangement of the
groups is compared, as CM04 compares two measures across groups. Groups share respondents across dimensions and the same people
answer both questions, so a concordant pair says groups keep their places — whether from the segment or from who happens to be in
it is unknown (R07, ecological). No respondent is given a level or stakeholder type.
Writes outputs/L20261211-08_pairs.csv, _maps.csv, _protest.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-11/scripts/L08_lm14_protest_gate_maps.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.stats import spearmanr  # noqa: E402

OID = "L20261211-08"
PERMS = 999
GATE_IX = {"Baseline": 0, "Access": 1, "Agree": 2, "Vision": 3, "Case": 4}
QUESTIONS = ["Q1", "Q2", "Q3", "Q4", "Q7", "Q8", "Q9", "Q10", "Q11", "Q12", "Q13", "Q14", "Q15", "Q16", "Q17", "Q18", "Q19"]


def combo_items(valid, q):
    """The CM03 combination for question q: full item set (not the derived top-box variants)."""
    for c in valid:
        if not c.startswith("CM03:"):
            continue
        f = c[5:].split("+")
        if "__" in c:
            continue
        if f == [q] or all(x.startswith(q + "_") for x in f):
            return c, f
    return None, None


def profile(gp, reg, sc, fields, g):
    """Answer profile of one group over the fields of one question: substantive options for one-answer/grid; share chosen for several."""
    v = []
    for f in fields:
        r = reg.loc[f]
        q = gp[(gp["item"] == f) & (gp.cohort == g)]
        if r.answer_format == "several":
            v.append(float(q.share_f.iloc[0]))
        else:
            k = int(sc.loc[r.scale_id, "n_substantive"])
            s = q.dropna(subset=["o"]).set_index("o").share_f
            v += [float(s.get(float(o), 0.0)) for o in range(1, k + 1)]
    return np.array(v)


def config(P, ns, k):
    Z = P * np.sqrt(ns)[:, None]
    Z = Z - Z.mean(0)
    U, s, _ = np.linalg.svd(Z, full_matrices=False)
    return U[:, :k] * s[:k], (s ** 2)[:k].sum() / (s ** 2).sum()


def main():
    gp, coh = lc.gate_profile(), lc.cohorts()
    reg = lc.rd("06_visualization/inventory/data_register.csv").set_index("field")
    sc = lc.rd("01_instrument_reconstruction/response_scales.csv").set_index("scale_id")
    valid = lc.rd("06_visualization/inventory/valid.csv").combo_id.tolist()
    groups = lc.groups39(coh)
    ns = np.array([int(coh.loc[g, "n_i"]) for g in groups], float)
    dims = [coh.loc[g, "dimension_id"] for g in groups]
    blocks = [np.where(np.array(dims) == d)[0] for d in dict.fromkeys(dims)]
    maps, conf2, conf3, meta = [], {}, {}, {}
    for q in QUESTIONS:
        combo, fields = combo_items(valid, q)
        allp = profile(gp, reg, sc, fields, lc.ALL)
        P = np.array([profile(gp, reg, sc, fields, g) - allp for g in groups])
        conf2[q], v2 = config(P, ns, 2)
        conf3[q], v3 = config(P, ns, 3)
        gate = reg.loc[fields[0], "gate"]
        meta[q] = {"gate": gate, "combo": combo, "columns": P.shape[1], "var2": v2, "var3": v3}
        for i, g in enumerate(groups):
            maps.append({"question": q, "gate": gate, "combo_id": combo, "cohort": g, "group": lc.label(g, coh), "n": int(ns[i]),
                         "axis1": round(float(conf2[q][i, 0]), 5), "axis2": round(float(conf2[q][i, 1]), 5)})
    lc.write_csv(pd.DataFrame(maps), f"{OID}_maps.csv")

    rng = np.random.default_rng(20261211)
    rows = []
    for a in range(len(QUESTIONS)):
        for b in range(a + 1, len(QUESTIONS)):
            qa, qb = QUESTIONS[a], QUESTIONS[b]
            r2 = lc.procrustes_r(conf2[qa], conf2[qb])
            r3 = lc.procrustes_r(conf3[qa], conf3[qb])
            null2, null3 = np.empty(PERMS), np.empty(PERMS)
            for t in range(PERMS):
                idx = np.arange(len(groups))
                for bl in blocks:
                    idx[bl] = bl[rng.permutation(len(bl))]
                null2[t] = lc.procrustes_r(conf2[qa], conf2[qb][idx])
                null3[t] = lc.procrustes_r(conf3[qa], conf3[qb][idx])
            ga, gb = meta[qa]["gate"], meta[qb]["gate"]
            rows.append({"question_a": qa, "gate_a": ga, "question_b": qb, "gate_b": gb, "gate_distance": abs(GATE_IX[ga] - GATE_IX[gb]),
                         "r_2axes": round(r2, 4), "null_median_2axes": round(float(np.median(null2)), 4), "null_p95_2axes": round(float(np.quantile(null2, 0.95)), 4),
                         "p_2axes": (1 + int((null2 >= r2).sum())) / (PERMS + 1), "r_3axes": round(r3, 4), "null_median_3axes": round(float(np.median(null3)), 4),
                         "p_3axes": (1 + int((null3 >= r3).sum())) / (PERMS + 1), "combo_a": meta[qa]["combo"], "combo_b": meta[qb]["combo"]})
    D = pd.DataFrame(rows)
    D["p_bh_2axes"] = lc.bh(D.p_2axes.values).round(5)
    D["p_bh_3axes"] = lc.bh(D.p_3axes.values).round(5)
    D["concordant_bh_2axes"] = D.p_bh_2axes < 0.05
    D["concordant_bh_3axes"] = D.p_bh_3axes < 0.05
    D["excess_2axes"] = (D.r_2axes - D.null_median_2axes).round(4)
    lc.write_csv(D, f"{OID}_pairs.csv")

    rho, prho = spearmanr(D.gate_distance, D.excess_2axes)
    same = D[D.gate_distance == 0]
    top = D.sort_values("excess_2axes", ascending=False).head(6)
    conc = D[D.concordant_bh_2axes]
    deg = pd.concat([conc.question_a, conc.question_b]).value_counts()
    lc.write_summary(OID, [
        ["questions", len(QUESTIONS), "; ".join(f"{q} {meta[q]['gate']}" for q in QUESTIONS)],
        ["pairs", len(D), f"{PERMS} restricted permutations each (within dimension), BH across pairs"],
        ["map_variance_2axes", "; ".join(f"{q} {meta[q]['var2']:.2f}" for q in QUESTIONS), "share of the scaled group variation the two-axis map keeps"],
        ["concordant_bh_2axes", int(D.concordant_bh_2axes.sum()), f"of {len(D)} pairs; three axes: {int(D.concordant_bh_3axes.sum())}; both: {int((D.concordant_bh_2axes & D.concordant_bh_3axes).sum())}"],
        ["r_median_2axes", f"{D.r_2axes.median():.3f}", f"null medians: median {D.null_median_2axes.median():.3f}; excess median {D.excess_2axes.median():.3f}"],
        ["top_pairs_excess", "; ".join(f"{r.question_a}–{r.question_b} r {r.r_2axes:.2f} (null {r.null_median_2axes:.2f}, p_BH {r.p_bh_2axes:.3f})" for r in top.itertuples()), "largest excess over the null median"],
        ["concordant_pairs_list", "; ".join(f"{r.question_a}–{r.question_b}" for r in conc.itertuples()) or "none", "pairs beyond the restricted null after BH (two axes)"],
        ["questions_by_concordant_links", "; ".join(f"{q} {int(v)}" for q, v in deg.items()) or "none", "how many concordant pairs each question takes part in"],
        ["same_gate_vs_cross_gate_excess", f"same gate median {same.excess_2axes.median():.3f} ({len(same)} pairs); cross gate median {D[D.gate_distance > 0].excess_2axes.median():.3f}",
         "excess of r over the null median"],
        ["excess_vs_gate_distance_spearman", f"{rho:.3f}", f"p {prho:.3f} (descriptive; pairs share questions, not independent)"],
    ])

    # ---- visual: matrix of r (two axes) with null-excess shading and BH marks
    lc.setup_plot()
    n = len(QUESTIONS)
    M = np.full((n, n), np.nan)
    E = np.full((n, n), np.nan)
    S = np.zeros((n, n), bool)
    for r in D.itertuples():
        i, j = QUESTIONS.index(r.question_a), QUESTIONS.index(r.question_b)
        for (x, y) in ((i, j), (j, i)):
            M[x, y] = r.r_2axes
            E[x, y] = r.excess_2axes
            S[x, y] = r.concordant_bh_2axes
    fig, ax = plt.subplots(figsize=(12.5, 11.5))
    fig.subplots_adjust(top=0.88)
    im = ax.imshow(np.clip(E, 0, None), cmap="Blues", vmin=0, vmax=max(0.3, float(np.nanmax(E))))
    for i in range(n):
        for j in range(n):
            if i == j:
                ax.text(j, i, "—", ha="center", va="center", fontsize=8, color=lc.MUTED)
                continue
            col = "white" if E[i, j] > 0.28 else lc.INK
            ax.text(j, i, f"{M[i, j] * 100:.0f}{'●' if S[i, j] else ''}", ha="center", va="center", fontsize=7.6, color=col, fontweight="bold" if S[i, j] else "normal")
    gates = [meta[q]["gate"] for q in QUESTIONS]
    for k in range(1, n):
        if gates[k] != gates[k - 1]:
            ax.axhline(k - 0.5, color=lc.INK, lw=1.2)
            ax.axvline(k - 0.5, color=lc.INK, lw=1.2)
    ax.set_xticks(range(n))
    ax.set_yticks(range(n))
    ax.set_xticklabels([f"{q}\n{meta[q]['gate'][:4]}" for q in QUESTIONS], fontsize=8)
    ax.set_yticklabels([f"{q} · {meta[q]['gate']}" for q in QUESTIONS], fontsize=8.5)
    cb = fig.colorbar(im, ax=ax, fraction=0.035, pad=0.02)
    cb.set_label("shading: r minus its null median (0 = no more than chance arrangement)", fontsize=8)
    fig.text(0.01, 0.955, "Does a segment keep its place from gate to gate? Procrustes r between the group maps of two questions (× 100); ● = beyond the "
             "within-dimension permutation null after BH", fontsize=10.5, ha="left")
    fig.text(0.01, 0.925, "Each map: 39 groups (n >= 25), deviation from all 319 scaled by √n, first two principal axes · lines separate the gates "
             "Baseline | Access | Agree | Vision | Case", fontsize=8.6, ha="left", color=lc.MUTED)
    lc.footer(fig, f"{OID} · LM14 PROTEST (Gower 1971; Jackson 1995) with restricted permutations (Anderson & ter Braak 2003) · data outputs/{OID}_pairs.csv, "
              f"outputs/{OID}_maps.csv · {PERMS} draws per pair; BH over {len(D)} pairs · only arrangements compared, no arithmetic between questions' values (R01) · "
              "groups share respondents: describes groups, not people; segment vs composition unknown (R07)", y=0.02)
    lc.save(fig, f"{OID}_protest.svg")
    print(D.sort_values("excess_2axes", ascending=False).head(12)[["question_a", "question_b", "r_2axes", "null_median_2axes", "p_bh_2axes", "p_bh_3axes"]].to_string())
    print(D.concordant_bh_2axes.sum(), D.concordant_bh_3axes.sum(), rho, prho)


if __name__ == "__main__":
    main()
