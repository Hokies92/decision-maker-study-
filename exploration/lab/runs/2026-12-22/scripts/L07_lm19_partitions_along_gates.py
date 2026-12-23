#!/usr/bin/env python3
"""L20261222-07 — LM19 adjusted Rand index between partitions, read along the gates: do questions of the same gate sort the 39 kinds
of decision-maker into the same types — and does that agreement fade as the gates move apart?

Question (holistic; clustering; translation). The vendor's map assumes a segment stays a segment through the journey: the kinds of
customer that look alike at the door look alike at the case. Earlier runs compared partitions question by question (L20261214-06,
L20261215-07). Translated along the gates: for every pair of the 19 survey questions Q1–Q19, how far do their partitions of the 39 groups
agree, and is agreement higher inside a gate than across gates, and lower the further apart the gates are?
Design (stated before results; carried from L20261215-07, commit of the 2026-12-15 run): Step 1, CM02 cohort profile clustering
(engine combinations CM02:<items of the question> in valid.csv, checked; register: Everitt et al. 2011): objects = the 39 groups
(n >= 25, 11 non-overlapping dimensions); profile = answer shares minus the all-319 profile, × √(base); Ward's method; k = 3 types
(k = 4 as robustness). Step 2, LM19 (method candidate; Hubert & Arabie 1985): adjusted Rand index for every pair of questions (171).
Step 3, the gate reading: mean ARI of same-gate pairs minus mean ARI of different-gate pairs; null = the 19 questions' gate labels
permuted, keeping how many questions each gate holds (9,999 seeded draws, seed 20261222); one-sided p for 'same gate agrees more'.
Beside it, the mean ARI by gate distance (0 = same gate … 4 = Baseline to Case), and Spearman's rho between gate distance and ARI
with the same permutation null. Gates from 06_visualization/inventory/data_register.csv.
Rules: only partitions are compared — no value of one question is placed on an axis with another's (R01). Groups share people across
dimensions; types describe groups, not people (R07). No respondent is given a role level or stakeholder type.
Writes outputs/L20261222-07_pairs.csv, _gates.csv, _gates.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-22/scripts/L07_lm19_partitions_along_gates.py
"""
import itertools
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.cluster.hierarchy import fcluster, linkage  # noqa: E402
from scipy.stats import spearmanr  # noqa: E402

OID = "L20261222-07"
SEED = 20261222
PERMS = 9999
QS = [f"Q{i}" for i in range(1, 20)]
GATE_IX = {"Baseline": 0, "Access": 1, "Agree": 2, "Vision": 3, "Case": 4}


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

    meta, parts = {}, {}
    for q in QS:
        combo, fields = combo_items(valid, q)
        assert combo, q
        gate = reg.loc[fields[0], "gate"].replace(" (input)", "")
        allp = vec(fields, lc.ALL)[0]
        P = np.array([(vec(fields, g)[0] - allp) * np.sqrt(vec(fields, g)[1]) for g in groups])
        Z = linkage(P, method="ward")
        parts[q] = {k: fcluster(Z, k, criterion="maxclust") for k in (3, 4)}
        meta[q] = {"combo": combo, "gate": gate, "fields": len(fields)}
    rows = []
    for a, b in itertools.combinations(QS, 2):
        ga, gb = GATE_IX[meta[a]["gate"]], GATE_IX[meta[b]["gate"]]
        rows.append({"q_a": a, "q_b": b, "gate_a": meta[a]["gate"], "gate_b": meta[b]["gate"], "same_gate": ga == gb, "gate_distance": abs(ga - gb),
                     "ari_k3": round(lc.ari(parts[a][3], parts[b][3]), 4), "ari_k4": round(lc.ari(parts[a][4], parts[b][4]), 4),
                     "combo_a": meta[a]["combo"], "combo_b": meta[b]["combo"]})
    D = pd.DataFrame(rows)
    lc.write_csv(D, f"{OID}_pairs.csv")

    rng = np.random.default_rng(SEED)
    gates = np.array([GATE_IX[meta[q]["gate"]] for q in QS])
    ia = np.array([QS.index(a) for a in D.q_a])
    ib = np.array([QS.index(b) for b in D.q_b])
    out = {}
    for k in (3, 4):
        ari = D[f"ari_k{k}"].values

        def stat(gl):
            same = gl[ia] == gl[ib]
            dist = np.abs(gl[ia] - gl[ib])
            return ari[same].mean() - ari[~same].mean(), spearmanr(dist, ari).correlation
        obs_d, obs_r = stat(gates)
        null = np.array([stat(rng.permutation(gates)) for _ in range(PERMS)])
        out[k] = {"diff": obs_d, "rho": obs_r, "p_diff": (1 + (null[:, 0] >= obs_d - 1e-12).sum()) / (PERMS + 1),
                  "p_rho": (1 + (null[:, 1] <= obs_r + 1e-12).sum()) / (PERMS + 1),
                  "same": ari[gates[ia] == gates[ib]].mean(), "diffg": ari[gates[ia] != gates[ib]].mean()}
    G = (D.groupby("gate_distance").agg(pairs=("ari_k3", "size"), mean_ari_k3=("ari_k3", "mean"), mean_ari_k4=("ari_k4", "mean")).round(4).reset_index())
    W = (D[D.same_gate].groupby("gate_a").agg(pairs=("ari_k3", "size"), mean_ari_k3=("ari_k3", "mean"), mean_ari_k4=("ari_k4", "mean")).round(4).reset_index()
         .rename(columns={"gate_a": "gate"}))
    W["questions"] = W.gate.map(lambda g: "; ".join(q for q in QS if meta[q]["gate"] == g))
    lc.write_csv(pd.concat([G.assign(reading="by gate distance"), W.assign(reading="inside one gate")], ignore_index=True), f"{OID}_gates.csv")
    top = D.sort_values("ari_k3", ascending=False).head(5)
    lc.write_summary(OID, [
        ["questions", len(QS), "; ".join(f"{g} {sum(meta[q]['gate'] == g for q in QS)}" for g in GATE_IX)],
        ["pairs", len(D), f"same gate {int(D.same_gate.sum())}; different gates {int((~D.same_gate).sum())}"],
        ["same_vs_different_k3", f"{out[3]['same']:.4f} vs {out[3]['diffg']:.4f}", f"mean ARI, k = 3; difference {out[3]['diff']:+.4f} (gate-label permutation p {out[3]['p_diff']:.4f}, one-sided)"],
        ["same_vs_different_k4", f"{out[4]['same']:.4f} vs {out[4]['diffg']:.4f}", f"k = 4 robustness; difference {out[4]['diff']:+.4f} (p {out[4]['p_diff']:.4f})"],
        ["distance_rho_k3", f"{out[3]['rho']:+.4f}", f"Spearman rho, gate distance vs ARI (k = 3); permutation p {out[3]['p_rho']:.4f} for 'falls with distance'"],
        ["distance_rho_k4", f"{out[4]['rho']:+.4f}", f"k = 4; p {out[4]['p_rho']:.4f}"],
        ["by_distance_k3", "; ".join(f"{int(r.gate_distance)}: {r.mean_ari_k3:.3f} ({int(r.pairs)})" for r in G.itertuples()), "gate distance: mean ARI (pairs)"],
        ["inside_gate_k3", "; ".join(f"{r.gate} {r.mean_ari_k3:.3f} ({int(r.pairs)})" for r in W.itertuples()), "mean ARI of pairs inside each gate"],
        ["highest_pairs", "; ".join(f"{r.q_a}–{r.q_b} {r.ari_k3:.2f}" for r in top.itertuples()), "k = 3"],
        ["median_ari_k3", f"{D.ari_k3.median():.4f}", "all pairs (0 = chance agreement)"],
    ])

    # ---- visual: left, ARI heat-table (questions in gate order, gate blocks outlined, values printed); right, mean ARI by gate distance
    lc.setup_plot()
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(15, 7.6), gridspec_kw={"width_ratios": [1.5, 1]})
    M = np.full((len(QS), len(QS)), np.nan)
    for r in D.itertuples():
        i, j = QS.index(r.q_a), QS.index(r.q_b)
        M[i, j] = M[j, i] = r.ari_k3
    im = a1.imshow(M, cmap="Greys", vmin=-0.1, vmax=max(0.6, np.nanmax(M)))
    for i in range(len(QS)):
        for j in range(len(QS)):
            if i != j:
                a1.text(j, i, f"{M[i, j]:.2f}".replace("0.", ".").replace("-.", "−."), ha="center", va="center", fontsize=5.6, color="white" if M[i, j] > 0.35 else lc.INK)
    start = 0
    for g in GATE_IX:
        k = sum(meta[q]["gate"] == g for q in QS)
        a1.add_patch(plt.Rectangle((start - 0.5, start - 0.5), k, k, fill=False, ec=lc.C2, lw=2))
        a1.text(start - 0.4, -0.9, g.upper(), fontsize=7, fontweight="bold")
        start += k
    a1.set_xticks(range(len(QS)))
    a1.set_xticklabels(QS, fontsize=7.4)
    a1.set_yticks(range(len(QS)))
    a1.set_yticklabels(QS, fontsize=7.4)
    a1.set_title("ARI between the questions' partitions of the 39 groups (k = 3); boxes = same gate", loc="left", fontsize=8.8, pad=16)
    fig.colorbar(im, ax=a1, fraction=0.04, pad=0.02).set_label("adjusted Rand index (0 = chance)", fontsize=7.6)
    for k, m, c in ((3, "o", lc.C1), (4, "s", lc.C5)):
        a2.plot(G.gate_distance, G[f"mean_ari_k{k}"], marker=m, color=c, mec=lc.INK, lw=1.4, label=f"k = {k}")
        for x, v in zip(G.gate_distance, G[f"mean_ari_k{k}"]):
            a2.text(x + 0.06, v, f"{v:.3f}", fontsize=7.4, va="center")
    a2.axhline(0, color=lc.MUTED, lw=0.8, ls="--")
    a2.set_xticks(G.gate_distance)
    a2.set_xticklabels([f"{int(d)}\n({int(p)} pairs)" for d, p in zip(G.gate_distance, G.pairs)], fontsize=7.6)
    a2.set_xlabel("gate distance between the two questions (0 = same gate … 4 = Baseline to Case)")
    a2.set_ylabel("mean ARI")
    a2.legend(frameon=False, fontsize=8)
    a2.set_title(f"same gate {out[3]['same']:.3f} vs different gates {out[3]['diffg']:.3f} (k = 3; permutation p {out[3]['p_diff']:.3f});\n"
                 f"rho(distance, ARI) {out[3]['rho']:+.3f} (p {out[3]['p_rho']:.3f})", loc="left", fontsize=8.8)
    fig.suptitle("Do the same kinds of decision-maker look alike from gate to gate? Agreement of the 19 questions' partitions of the 39 groups", x=0.01, ha="left", fontsize=10.5)
    lc.footer(fig, f"{OID} · CM02 Ward clustering (k = 3; k = 4 robustness) per question on profile − all-319 profile × √base, then LM19 adjusted Rand index (Hubert & Arabie 1985; "
                   f"method candidate) · null: questions' gate labels permuted, {PERMS} draws, seed {SEED} · partitions only, no values across questions (R01) · values printed, "
                   "marker shapes, not colour alone · groups, not people (R07)", y=0.02)
    fig.tight_layout(rect=(0, 0.05, 1, 0.95))
    lc.save(fig, f"{OID}_gates.svg")
    print(pd.read_csv(lc.OUT / f"{OID}_summary.csv")[["metric", "value", "note"]].to_string())


if __name__ == "__main__":
    main()
