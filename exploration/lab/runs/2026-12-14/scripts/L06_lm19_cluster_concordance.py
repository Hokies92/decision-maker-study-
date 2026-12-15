#!/usr/bin/env python3
"""L20261214-06 — LM19 (new method candidate) adjusted Rand index between partitions, on CM02 clusterings of the published groups,
question by question from Target to Case: if each question sorts the kinds of decision-maker into types, does every question sort
them into the SAME types?

PT30 and PT34 (candidates) rest on one day's group maps (LM14 Procrustes on principal axes, L20261211-08; read again by CM03 on
2026-12-12): groups keep their places along the gates. Both read continuous maps. This output asks the same question with a different
object — discrete types — and adds the Target gate (S5, decision stages), which no map has included.
Step 1, CM02 (method register; engine combinations CM02:<question items> in valid.csv, checked): for each question, the 39 published
groups (n >= 25, 11 non-overlapping dimensions) are profiled by their answer shares minus the all-319 profile, scaled by √n (sampling
noise of comparable size in every group), and clustered by Ward's method (Ward 1963) into k = 3 types (stated before results; k = 4
as robustness).
Step 2, LM19: two questions' partitions compared by the adjusted Rand index (Hubert & Arabie 1985): 0 = agreement expected by chance
for partitions of those sizes, 1 = identical types. Null: groups relabelled within their own dimension (restricted permutation,
Anderson & ter Braak 2003; 999 seeded draws per pair) — this keeps each dimension's structure (two-group dimensions always sit
opposite each other around all 319) and breaks only which segment sits where. BH across pairs.
Rules: only the partitions are compared; no value of one question is put on one axis with another's (R01, as CM04 and LM14). Groups share
respondents across dimensions and the same people answer every question, so concordant types may come from the segment or from who
happens to be in it (R07, ecological). No respondent is given a level or stakeholder type.
Writes outputs/L20261214-06_clusters.csv, _pairs.csv, _ari.svg, _summary.csv.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.cluster.hierarchy import fcluster, linkage  # noqa: E402
from scipy.special import comb  # noqa: E402

OID = "L20261214-06"
PERMS = 999
GATE_IX = {"Target": 0, "Baseline": 1, "Access": 2, "Agree": 3, "Vision": 4, "Case": 5}
QUESTIONS = ["S5", "Q1", "Q2", "Q3", "Q4", "Q5", "Q6", "Q7", "Q8", "Q9", "Q10", "Q11", "Q12", "Q13", "Q14", "Q15", "Q16", "Q17", "Q18", "Q19"]


def combo_items(valid, q):
    for c in valid:
        if not c.startswith("CM02:") or "__" in c:
            continue
        f = c[5:].split("+")
        if f == [q] or all(x.startswith(q + "_") for x in f):
            return c, f
    return None, None


def profile(gp, reg, sc, fields, g):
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


def fast_ari(a, b):
    """Adjusted Rand index (Hubert & Arabie 1985) for integer labels, vectorised (same value as lab_common.ari)."""
    ka, kb = a.max() + 1, b.max() + 1
    T = np.zeros((ka, kb))
    np.add.at(T, (a, b), 1)
    s_ij = comb(T, 2).sum()
    s_a = comb(T.sum(1), 2).sum()
    s_b = comb(T.sum(0), 2).sum()
    n2 = comb(len(a), 2)
    e = s_a * s_b / n2
    m = (s_a + s_b) / 2
    return float((s_ij - e) / (m - e)) if m != e else float("nan")


def main():
    gp, coh = lc.gate_profile(), lc.cohorts()
    reg = lc.rd("06_visualization/inventory/data_register.csv").set_index("field")
    sc = lc.rd("01_instrument_reconstruction/response_scales.csv").set_index("scale_id")
    valid = lc.rd("06_visualization/inventory/valid.csv").combo_id.tolist()
    groups = lc.groups39(coh)
    ns = np.array([int(coh.loc[g, "n_i"]) for g in groups], float)
    dims = [coh.loc[g, "dimension_id"] for g in groups]
    blocks = [np.where(np.array(dims) == d)[0] for d in dict.fromkeys(dims)]
    part = {3: {}, 4: {}}
    meta, crow = {}, []
    for q in QUESTIONS:
        combo, fields = combo_items(valid, q)
        assert combo, q
        allp = profile(gp, reg, sc, fields, lc.ALL)
        P = np.array([profile(gp, reg, sc, fields, g) - allp for g in groups]) * np.sqrt(ns)[:, None]
        L = linkage(P, method="ward")
        for k in (3, 4):
            lab = fcluster(L, k, criterion="maxclust") - 1
            part[k][q] = lab.astype(int)
        gate = reg.loc[fields[0], "gate"].replace(" (input)", "")
        meta[q] = {"gate": gate, "combo": combo}
        for i, g in enumerate(groups):
            crow.append({"question": q, "gate": gate, "combo_id": combo, "cohort": g, "group": lc.label(g, coh), "n": int(ns[i]),
                         "type_k3": int(part[3][q][i]) + 1, "type_k4": int(part[4][q][i]) + 1})
    lc.write_csv(pd.DataFrame(crow), f"{OID}_clusters.csv")

    rng = np.random.default_rng(20261214)
    rows = []
    for a in range(len(QUESTIONS)):
        for b in range(a + 1, len(QUESTIONS)):
            qa, qb = QUESTIONS[a], QUESTIONS[b]
            rec = {"question_a": qa, "gate_a": meta[qa]["gate"], "question_b": qb, "gate_b": meta[qb]["gate"],
                   "gate_distance": abs(GATE_IX[meta[qa]["gate"]] - GATE_IX[meta[qb]["gate"]]), "combo_a": meta[qa]["combo"], "combo_b": meta[qb]["combo"]}
            for k in (3, 4):
                x, y = part[k][qa], part[k][qb]
                obs = fast_ari(x, y)
                null = np.empty(PERMS)
                for t in range(PERMS):
                    idx = np.arange(len(groups))
                    for bl in blocks:
                        idx[bl] = bl[rng.permutation(len(bl))]
                    null[t] = fast_ari(x, y[idx])
                rec.update({f"ari_k{k}": round(obs, 4), f"null_median_k{k}": round(float(np.median(null)), 4),
                            f"null_p95_k{k}": round(float(np.quantile(null, 0.95)), 4), f"p_k{k}": (1 + int((null >= obs - 1e-12).sum())) / (PERMS + 1)})
            rows.append(rec)
    D = pd.DataFrame(rows)
    for k in (3, 4):
        D[f"p_bh_k{k}"] = lc.bh(D[f"p_k{k}"].values).round(5)
        D[f"concordant_bh_k{k}"] = D[f"p_bh_k{k}"] < 0.05
        D[f"excess_k{k}"] = (D[f"ari_k{k}"] - D[f"null_median_k{k}"]).round(4)
    lc.write_csv(D, f"{OID}_pairs.csv")

    within = D[D.gate_distance == 0]
    across = D[D.gate_distance > 0]
    s5 = D[(D.question_a == "S5") | (D.question_b == "S5")]
    top = D.sort_values("excess_k3", ascending=False).head(5)
    by_dist = D.groupby("gate_distance").agg(pairs=("excess_k3", "size"), mean_excess=("excess_k3", "mean"), above=("p_k3", lambda p: int((p < 0.05).sum())))
    lc.write_summary(OID, [
        ["questions", len(QUESTIONS), "with a CM02 combination; S5 (Target) included"],
        ["pairs", len(D), ""],
        ["median_ari_k3", round(float(D.ari_k3.median()), 4), f"null median of medians {float(D.null_median_k3.median()):.4f}"],
        ["p_below_05_k3", int((D.p_k3 < 0.05).sum()), f"of {len(D)}; about {0.05 * len(D):.0f} expected by chance"],
        ["concordant_bh_k3", int(D.concordant_bh_k3.sum()), "; ".join(f"{r.question_a}–{r.question_b} {r.ari_k3:.3f}" for r in D[D.concordant_bh_k3].itertuples()) or "none"],
        ["concordant_bh_k4", int(D.concordant_bh_k4.sum()), "robustness, k = 4"],
        ["p_below_05_k4", int((D.p_k4 < 0.05).sum()), f"of {len(D)}"],
        ["within_vs_across_gate", f"within {within.excess_k3.mean():+.4f} ({len(within)} pairs); across {across.excess_k3.mean():+.4f} ({len(across)} pairs)", "mean ARI above the null median, k = 3"],
        ["by_gate_distance", "; ".join(f"{d}: {int(r.pairs)} pairs, mean excess {r.mean_excess:+.4f}, p<0.05 {int(r.above)}" for d, r in by_dist.iterrows()), ""],
        ["target_s5_pairs", f"{int((s5.p_k3 < 0.05).sum())} of {len(s5)} below 0.05", f"mean excess {s5.excess_k3.mean():+.4f}"],
        ["most_concordant", "; ".join(f"{r.question_a}–{r.question_b} {r.ari_k3:.3f} (null median {r.null_median_k3:.3f}, p {r.p_k3:.3f})" for r in top.itertuples()), ""],
    ])

    # ---- visual: question × question heatmap of ARI excess over the null median (k = 3); '*' p < 0.05, '**' BH
    lc.setup_plot()
    n = len(QUESTIONS)
    Mx = np.full((n, n), np.nan)
    star = {}
    for r in D.itertuples():
        i, j = QUESTIONS.index(r.question_a), QUESTIONS.index(r.question_b)
        Mx[i, j] = Mx[j, i] = r.excess_k3
        star[(i, j)] = star[(j, i)] = "**" if r.concordant_bh_k3 else ("*" if r.p_k3 < 0.05 else "")
    fig, ax = plt.subplots(figsize=(10.5, 9))
    lim = float(np.nanmax(np.abs(Mx)))
    im = ax.imshow(Mx, cmap="PuOr_r", vmin=-lim, vmax=lim)
    for i in range(n):
        for j in range(n):
            if i != j:
                ax.text(j, i, f"{Mx[i, j]:+.2f}{star[(i, j)]}", ha="center", va="center", fontsize=6.2, color=lc.INK)
    labels = [f"{q} · {meta[q]['gate']}" for q in QUESTIONS]
    ax.set_xticks(range(n))
    ax.set_xticklabels(labels, rotation=60, ha="right", fontsize=8)
    ax.set_yticks(range(n))
    ax.set_yticklabels(labels, fontsize=8)
    prev = None
    for i, q in enumerate(QUESTIONS):
        if prev is not None and meta[q]["gate"] != prev:
            ax.axhline(i - 0.5, color=lc.INK, lw=0.8)
            ax.axvline(i - 0.5, color=lc.INK, lw=0.8)
        prev = meta[q]["gate"]
    cb = fig.colorbar(im, ax=ax, shrink=0.7)
    cb.set_label("adjusted Rand index minus its null median (k = 3 types)")
    ax.set_title("Do two questions sort the 39 kinds of decision-maker into the same types?  * p < 0.05   ** holds after BH", loc="left", fontsize=10)
    lc.footer(fig, f"{OID} · CM02 Ward clustering per question (√n-scaled deviations from all 319) → LM19 adjusted Rand index (Hubert & Arabie 1985) · null: groups relabelled "
              "within their own dimension, 999 draws · lines mark gate boundaries (Target, Baseline, Access, Agree, Vision, Case) · groups, not people (R07)", y=0.02)
    lc.save(fig, f"{OID}_ari.svg")
    print(by_dist.to_string())
    print(top[["question_a", "question_b", "ari_k3", "null_median_k3", "p_k3", "p_bh_k3"]].to_string())


if __name__ == "__main__":
    main()
