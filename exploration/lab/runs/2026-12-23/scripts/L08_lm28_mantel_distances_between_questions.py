#!/usr/bin/env python3
"""L20261223-08 — LM28 (new) Mantel test between the 39 groups' distance matrices of every pair of questions: when two questions sort
the kinds of decision-maker into types that barely agree (PT84), do they still place the same groups near and far from each other?

Question (holistic; topology across questions; rotation from partitions to distances). PT84 (2026-12-22) reads that no segment stays a
segment: the 19 questions' Ward partitions of the 39 groups agree barely above chance (median ARI near zero). A lead named that day:
near-chance partitions may come from forcing k = 3 on flat profiles. Read the same pairs without cutting: are the groups' distances alike
from question to question, even where their types are not — 'no shared types' against 'no shared distances'?
Design (stated before results): objects = the 39 groups (n >= 25, 11 non-overlapping dimensions); per question the profile of
L20261222-07 (answer shares minus all 319, × √base; CM02 engine combinations, valid.csv) and the Euclidean distance between groups (a
39 × 39 matrix per question, computed within one question only — R01). For every pair of the 19 questions Q1–Q19 (171 pairs): Mantel r
(Pearson, upper triangles) with a restricted permutation null — group labels permuted only within their own dimension (999 seeded draws
per pair, seed 20261223), because groups of different dimensions share respondents (Anderson & ter Braak 2003) — one-sided p for r > 0,
BH across the 171 pairs. Gate reading as on 2026-12-22: mean r same gate minus different gates, gate labels permuted (9,999 draws).
Beside it, yesterday's ARI (k = 3) for the same pair, read unchanged from inputs/from_2026-12-22/L20261222-07_pairs.csv (checksum in
inputs/inputs_manifest.csv): the share of pairs with distances alike beyond BH whose partitions agree barely (ARI < 0.1).
Added after the first run (stated; no number of the stated design changed): the √base weighting gives every question a common
component — groups of very different size sit far apart on every question — which could by itself make distances alike. A robustness
reading repeats the Mantel test on the unweighted profiles (shares minus all 319, no √base), same permutations, BH across 171.
Rules: only structures are compared, no value of one question is placed on an axis with another's (R01); groups, not people (R07). No
respondent is given a role level or stakeholder type. The study date is not used.
Writes outputs/L20261223-08_pairs.csv, _mantel.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-23/scripts/L08_lm28_mantel_distances_between_questions.py
"""
import itertools
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261223-08"
SEED = 20261223
PERMS = 999
GPERMS = 9999
QS = [f"Q{i}" for i in range(1, 20)]
GATE_IX = {"Baseline": 0, "Access": 1, "Agree": 2, "Vision": 3, "Case": 4}
PREV = "exploration/lab/runs/2026-12-23/inputs/from_2026-12-22/L20261222-07_pairs.csv"


def combo_items(valid, q):
    for c in valid:
        if not c.startswith("CM02:") or "__" in c:
            continue
        f = c[5:].split("+")
        if f == [q] or all(x.startswith(q + "_") for x in f):
            return c, f
    return None, None


def main():
    gp, coh = lc.gate_profile(), lc.cohorts()
    reg = lc.rd("06_visualization/inventory/data_register.csv").set_index("field")
    sc = lc.rd("01_instrument_reconstruction/response_scales.csv").set_index("scale_id")
    valid = lc.rd("06_visualization/inventory/valid.csv").combo_id.tolist()
    groups = lc.groups39(coh)
    dims = np.array([coh.loc[g, "dimension_id"] for g in groups])
    blocks = [np.where(dims == d)[0] for d in dict.fromkeys(dims)]
    gpi = gp.set_index(["item", "cohort"]).sort_index()

    def vec(fields, g):
        v, base = [], None
        for f in fields:
            r = reg.loc[f]
            q = gpi.loc[(f, g)]
            q = q if isinstance(q, pd.DataFrame) else q.to_frame().T
            base = base or int(round(float(q.base.iloc[0])))
            if r.answer_format == "several":
                v.append(float(q.share_f.iloc[0]))
            else:
                k = int(sc.loc[r.scale_id, "n_substantive"])
                s = q.dropna(subset=["o"]).set_index("o").share_f
                v += [float(s.get(float(o), 0.0)) for o in range(1, k + 1)]
        return np.nan_to_num(np.array(v, float)), base

    Dm, Du, meta = {}, {}, {}
    for q in QS:
        combo, fields = combo_items(valid, q)
        assert combo, q
        allp = vec(fields, lc.ALL)[0]
        P = np.array([(vec(fields, g)[0] - allp) * np.sqrt(vec(fields, g)[1]) for g in groups])
        Dm[q] = np.sqrt(((P[:, None, :] - P[None, :, :]) ** 2).sum(-1))
        Pu = np.array([vec(fields, g)[0] - allp for g in groups])
        Du[q] = np.sqrt(((Pu[:, None, :] - Pu[None, :, :]) ** 2).sum(-1))
        meta[q] = {"combo": combo, "gate": reg.loc[fields[0], "gate"].replace(" (input)", "")}
    rng = np.random.default_rng(SEED)
    n = len(groups)
    iu = np.triu_indices(n, 1)

    def restricted():
        o = np.arange(n)
        for b in blocks:
            o[b] = rng.permutation(b)
        return o
    perms = [restricted() for _ in range(PERMS)]
    prev = pd.read_csv(lc.ROOT / PREV).set_index(["q_a", "q_b"])
    rows = []
    def mt(A, B):
        x = A[iu]
        x = (x - x.mean()) / x.std()

        def r_of(M):
            y = M[iu]
            return float((x * (y - y.mean()) / y.std()).mean())
        r = r_of(B)
        null = np.array([r_of(B[np.ix_(o, o)]) for o in perms])
        return r, null
    for a, b in itertools.combinations(QS, 2):
        r, null = mt(Dm[a], Dm[b])
        ru, nullu = mt(Du[a], Du[b])
        ga, gb = GATE_IX[meta[a]["gate"]], GATE_IX[meta[b]["gate"]]
        rows.append({"q_a": a, "q_b": b, "gate_a": meta[a]["gate"], "gate_b": meta[b]["gate"], "same_gate": ga == gb, "gate_distance": abs(ga - gb),
                     "mantel_r": round(r, 4), "p": round(float((1 + (null >= r - 1e-12).sum()) / (PERMS + 1)), 4), "null_mean": round(float(null.mean()), 4),
                     "null_95": round(float(np.quantile(null, 0.95)), 4),
                     "mantel_r_unweighted": round(ru, 4), "p_unweighted": round(float((1 + (nullu >= ru - 1e-12).sum()) / (PERMS + 1)), 4), "ari_k3_20261222": float(prev.loc[(a, b), "ari_k3"]),
                     "combo_a": meta[a]["combo"], "combo_b": meta[b]["combo"]})
    D = pd.DataFrame(rows)
    D["p_bh"] = np.round(lc.bh(D.p.values), 4)
    D["p_bh_unweighted"] = np.round(lc.bh(D.p_unweighted.values), 4)
    lc.write_csv(D, f"{OID}_pairs.csv")

    gates = np.array([GATE_IX[meta[q]["gate"]] for q in QS])
    ia = np.array([QS.index(a) for a in D.q_a])
    ib = np.array([QS.index(b) for b in D.q_b])
    rr = D.mantel_r.values

    def gstat(gl):
        same = gl[ia] == gl[ib]
        return rr[same].mean() - rr[~same].mean()
    g_obs = gstat(gates)
    g_null = np.array([gstat(rng.permutation(gates)) for _ in range(GPERMS)])
    p_gate = (1 + (g_null >= g_obs - 1e-12).sum()) / (GPERMS + 1)
    sig = D[D.p_bh < 0.05]
    flat = sig[sig.ari_k3_20261222 < 0.1]
    rho = float(pd.Series(D.mantel_r).corr(pd.Series(D.ari_k3_20261222), method="spearman"))
    top = D.sort_values(["mantel_r", "q_a"], ascending=[False, True]).head(5)
    low = D.sort_values(["mantel_r", "q_a"], ascending=[True, True]).head(3)
    by_q = {q: float(D[(D.q_a == q) | (D.q_b == q)].mantel_r.mean()) for q in QS}
    lc.write_summary(OID, [
        ["pairs", len(D), "19 questions Q1–Q19; 39 groups"],
        ["median_r", round(float(D.mantel_r.median()), 4), f"range {D.mantel_r.min():.3f} to {D.mantel_r.max():.3f}"],
        ["p_below_05", int((D.p < 0.05).sum()), f"of {len(D)} ({0.05 * len(D):.1f} expected by chance)"],
        ["bh_below_05", len(sig), f"of {len(D)} pairs: distances alike beyond chance after BH"],
        ["unweighted_bh_below_05", int((D.p_bh_unweighted < 0.05).sum()), f"robustness without the √base weighting: median r {D.mantel_r_unweighted.median():.4f}; "
         f"beyond BH in both readings {int(((D.p_bh < 0.05) & (D.p_bh_unweighted < 0.05)).sum())}; flat types (ARI < 0.1) among unweighted beyond BH "
         f"{int(((D.p_bh_unweighted < 0.05) & (D.ari_k3_20261222 < 0.1)).sum())}"],
        ["alike_distances_flat_types", len(flat), f"of the {len(sig)} pairs beyond BH, partitions agree barely (ARI k = 3 < 0.1, 2026-12-22)"],
        ["spearman_r_vs_ari", round(rho, 4), "across the 171 pairs, Mantel r against yesterday's ARI (descriptive)"],
        ["same_vs_different_gate", f"{rr[gates[ia] == gates[ib]].mean():.4f} vs {rr[gates[ia] != gates[ib]].mean():.4f}",
         f"mean Mantel r; difference {g_obs:+.4f}; gate-label permutation p {p_gate:.4f} (9,999 draws)"],
        ["by_distance", "; ".join(f"{k}: {v:.3f}" for k, v in D.groupby("gate_distance").mantel_r.mean().items()), "mean Mantel r by gate distance (0 = same gate)"],
        ["highest_pairs", "; ".join(f"{r.q_a}×{r.q_b} {r.mantel_r:.3f} (ARI {r.ari_k3_20261222:.3f})" for r in top.itertuples()), ""],
        ["lowest_pairs", "; ".join(f"{r.q_a}×{r.q_b} {r.mantel_r:.3f}" for r in low.itertuples()), ""],
        ["most_connected_questions", "; ".join(f"{q} {v:.3f}" for q, v in sorted(by_q.items(), key=lambda kv: -kv[1])[:4]), "mean Mantel r with the other 18"],
        ["least_connected_questions", "; ".join(f"{q} {v:.3f}" for q, v in sorted(by_q.items(), key=lambda kv: kv[1])[:4]), "mean Mantel r with the other 18"],
    ])

    # ---- visual: (left) 19 × 19 matrix of Mantel r, gate blocks outlined, '*' beyond BH; (right) Mantel r against yesterday's ARI
    lc.setup_plot()
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(16, 7.6), gridspec_kw={"width_ratios": [1.15, 1]})
    M = np.full((19, 19), np.nan)
    S = np.zeros((19, 19), bool)
    for r in D.itertuples():
        i, j = QS.index(r.q_a), QS.index(r.q_b)
        M[i, j] = M[j, i] = r.mantel_r
        S[i, j] = S[j, i] = r.p_bh < 0.05
    im = ax.imshow(M, cmap="Blues", vmin=min(0, np.nanmin(M)), vmax=np.nanmax(M))
    for i in range(19):
        for j in range(19):
            if i != j:
                ax.text(j, i, f"{M[i, j]:.2f}".replace("0.", ".") + ("*" if S[i, j] else ""), ha="center", va="center", fontsize=5.8,
                        color="white" if M[i, j] > 0.6 * np.nanmax(M) else lc.INK)
    ax.set_xticks(range(19))
    ax.set_yticks(range(19))
    ax.set_xticklabels([f"{q} {meta[q]['gate'][:3]}" for q in QS], rotation=90, fontsize=7)
    ax.set_yticklabels([f"{q} {meta[q]['gate'][:3]}" for q in QS], fontsize=7)
    edges = [k for k in range(1, 19) if meta[QS[k]]["gate"] != meta[QS[k - 1]]["gate"]]
    for k in edges:
        ax.axhline(k - 0.5, color=lc.INK, lw=1)
        ax.axvline(k - 0.5, color=lc.INK, lw=1)
    fig.colorbar(im, ax=ax, fraction=0.04, pad=0.02, label="Mantel r")
    ax.set_title("Mantel r between the groups' distance matrices (* beyond BH); lines = gates", loc="left", fontsize=9.5)
    bx.scatter(D.ari_k3_20261222, D.mantel_r, s=np.where(D.p_bh < 0.05, 36, 16), marker="o", facecolor=np.where(D.p_bh < 0.05, lc.C1, "white"),
               edgecolor=lc.INK, lw=0.5)
    bx.axvline(0.1, color=lc.MUTED, ls=":", lw=0.8)
    bx.axhline(0, color=lc.MUTED, lw=0.6)
    for r in top.itertuples():
        bx.annotate(f"{r.q_a}×{r.q_b}", (r.ari_k3_20261222, r.mantel_r), fontsize=7, xytext=(4, 2), textcoords="offset points")
    bx.set_xlabel("ARI of the k = 3 partitions (L20261222-07)")
    bx.set_ylabel("Mantel r of the distances (today)")
    bx.set_title(f"Types against distances: {len(flat)} of {len(sig)} pairs with alike distances (filled) have partitions that agree barely (left of dotted line)",
                 loc="left", fontsize=9.5)
    bx.grid(color=lc.GRID, lw=0.5)
    fig.suptitle("Do the questions place the same kinds of decision-maker near and far from each other? 171 question pairs, 39 groups", x=0.01, ha="left", fontsize=11)
    fig.tight_layout(rect=(0, 0.04, 1, 0.95))
    lc.footer(fig, f"{OID} · LM28 Mantel test (Mantel 1967; Legendre & Legendre 2012) — method candidate, new today · restricted permutations within dimension "
              "(Anderson & ter Braak 2003), 999 per pair, BH across 171 · profiles as L20261222-07 · structures compared, no values across questions (R01) · groups, not people (R07)",
              y=0.015)
    lc.save(fig, f"{OID}_mantel.svg")
    print(open(lc.OUT / f"{OID}_summary.csv").read())


if __name__ == "__main__":
    main()
