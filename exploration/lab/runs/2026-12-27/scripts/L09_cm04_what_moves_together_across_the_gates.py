#!/usr/bin/env python3
"""L20261227-09 — CM04 correlation of two measures across groups, read as a network (holistic lane: topology): across the 39 kinds of
decision-maker, which answers from the door to the case rise and fall together — and do the answers that move together belong to the same
gate, or to the same side (what reaches the decision-maker, what they receive, what they value)?

Why: the lab has mapped groups (CM01, CM03), types (CM02) and question pairs (LM14, LM28), never the answers themselves as one network of
co-movement. If the answers group by gate, the vendor's funnel is how the customer's experience is organised; if they group by side, it is not.
Design (stated before results): nodes = the 45 binary measures the engine pairs under CM04 (Q3_1–Q3_6 'Frequently', Q4_1–Q4_4 'Frequently',
Q8_1–Q8_7 'Frequently', Q11_1, Q11_3, Q11_5, Q11_6 selected, Q12_1–Q12_9 agree, Q13_1–Q13_9 'a differentiator', Q18 options 4–5 'did most or
all of the business justification ourselves', Q19 very or somewhat important); values per group from 04_analytics_library/outputs/T02/
summary_measures.csv (Q11 from the gate profile). Edges = every pair the engine lists as a CM04 combination (valid.csv). r = Pearson across
the 39 groups (n >= 25). Null: each measure's 39 values permuted within its own dimension (restricted; groups of different dimensions share
respondents), 999 seeded draws (seed 20261227); two-sided p per pair; BH across the valid pairs. Network = pairs beyond BH, sign kept.
Communities: greedy modularity on the positive edges (Clauset, Newman & Moore 2004). Labels fixed before results: GATE (Access, Agree, Vision,
Case) and SIDE (door: Q3, Q4; received: Q8, Q12, Q18; valued: Q11, Q13, Q19); agreement of communities with each by adjusted Rand index
(Hubert & Arabie 1985); share of positive edges inside a gate and inside a side.
Rules: ecological — links describe groups, not people (R07, the CM04 condition); one share per measure, never combined (R01); groups n >= 25
(R05). No respondent is given a role level or stakeholder type. The study date is not used.
Writes outputs/L20261227-09_pairs.csv, _nodes.csv, _network.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-27/scripts/L09_cm04_what_moves_together_across_the_gates.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import networkx as nx  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261227-09"
SEED, DRAWS = 20261227, 999
SIDE = {"Q3": "door", "Q4": "door", "Q8": "received", "Q12": "received", "Q18": "received", "Q11": "valued", "Q13": "valued", "Q19": "valued"}
GATE = {"Q3": "Access", "Q4": "Access", "Q8": "Agree", "Q11": "Agree", "Q12": "Vision", "Q13": "Vision", "Q18": "Case", "Q19": "Case"}


def q_of(f):
    return f.split("_")[0]


def main():
    gp, coh, qm = lc.gate_profile(), lc.cohorts(), lc.question_map()
    v = lc.rd("06_visualization/inventory/valid.csv")
    cm = v[(v.method_id == "CM04") & v.status.isin(["valid", "valid_with_condition"])]
    fields = sorted({x for c in cm.combo_id for x in c.split(":")[1].split("+")} - {"Q14", "Q18"},
                    key=lambda s: (int(s.split("_")[0][1:]), s))
    pairs = sorted({tuple(c.split(":")[1].split("+")) for c in cm.combo_id if not ({"Q14", "Q18"} & set(c.split(":")[1].split("+")))})
    groups = lc.groups39(coh)
    sm = lc.rd("04_analytics_library/outputs/T02/summary_measures.csv")
    smi = sm.set_index(["measure", "cohort"]).value
    X = np.array([[float(smi[(f, g)]) if (f, g) in smi.index else lc.sel_share(gp, f, g) for f in fields] for g in groups])
    fi = {f: i for i, f in enumerate(fields)}
    dims = np.array([coh.loc[g, "dimension_id"] for g in groups])
    blocks = [np.where(dims == d)[0] for d in dict.fromkeys(dims)]
    rng = np.random.default_rng(SEED)

    def corr(Z):
        Zs = (Z - Z.mean(0)) / Z.std(0)
        return (Zs.T @ Zs) / Z.shape[0]
    R = corr(X)
    ia = np.array([fi[a] for a, _ in pairs])
    ib = np.array([fi[b] for _, b in pairs])
    obs = R[ia, ib]
    exceed = np.zeros(len(pairs))
    for _ in range(DRAWS):
        Z = X.copy()
        for c in range(Z.shape[1]):
            for b in blocks:
                Z[b, c] = X[rng.permutation(b), c]
        Rn = corr(Z)
        exceed += np.abs(Rn[ia, ib]) >= np.abs(obs) - 1e-12
    p = (1 + exceed) / (DRAWS + 1)
    pb = lc.bh(p)
    P = pd.DataFrame({"a": [a for a, _ in pairs], "b": [b for _, b in pairs], "gate_a": [GATE[q_of(a)] for a, _ in pairs], "gate_b": [GATE[q_of(b)] for _, b in pairs],
                      "side_a": [SIDE[q_of(a)] for a, _ in pairs], "side_b": [SIDE[q_of(b)] for _, b in pairs], "r": np.round(obs, 4), "p_perm": np.round(p, 5),
                      "p_bh": np.round(pb, 5), "combo_id": [f"CM04:{a}+{b}" for a, b in pairs]})
    P["same_gate"] = P.gate_a == P.gate_b
    P["same_side"] = P.side_a == P.side_b
    lc.write_csv(P, f"{OID}_pairs.csv")
    E = P[P.p_bh < 0.05]
    pos = E[E.r > 0]
    Gx = nx.Graph()
    Gx.add_nodes_from(fields)
    Gx.add_weighted_edges_from([(r.a, r.b, r.r) for r in pos.itertuples()])
    comms = nx.algorithms.community.greedy_modularity_communities(Gx, weight="weight") if len(pos) else []
    Q = nx.algorithms.community.modularity(Gx, comms, weight="weight") if len(pos) else float("nan")
    comms = [c for c in comms if len(c) > 1]  # singletons (measures with no positive link) are not communities
    comm = {}
    for k, cset in enumerate(sorted(comms, key=lambda s: (-len(s), sorted(s)[0]))):
        for f in cset:
            comm[f] = k + 1
    deg = dict(Gx.degree())
    N = pd.DataFrame([{"field": f, "question": q_of(f), "gate": GATE[q_of(f)], "side": SIDE[q_of(f)], "label": lc.item_text(f.split("__")[0], qm),
                       "community": comm.get(f, 0), "degree_positive": deg[f], "degree_negative": int(((E.r < 0) & ((E.a == f) | (E.b == f))).sum()),
                       "share_all319": round(float(smi[(f, lc.ALL)]) if (f, lc.ALL) in smi.index else lc.sel_share(gp, f, lc.ALL), 4)} for f in fields])
    lc.write_csv(N, f"{OID}_nodes.csv")
    conn = N[N.degree_positive > 0]
    ari_gate = lc.ari(conn.community, conn.gate) if len(conn) > 1 else float("nan")
    ari_side = lc.ari(conn.community, conn.side) if len(conn) > 1 else float("nan")
    base_gate = P.same_gate.mean()
    base_side = P.same_side.mean()
    lc.write_summary(OID, [
        ["nodes_pairs", f"{len(fields)} measures; {len(P)} engine-valid pairs", "CM04 combinations in valid.csv (Q14 and Q18 as five-option items left out; Q18 read as Q18__self_built)"],
        ["beyond_bh", len(E), f"positive {len(pos)}; negative {int((E.r < 0).sum())}; p < 0.05 before correction {int((P.p_perm < 0.05).sum())} (expected by chance about {0.05 * len(P):.0f})"],
        ["within_gate", f"{pos.same_gate.mean():.3f}" if len(pos) else "n/a", f"share of positive edges inside one gate (all valid pairs: {base_gate:.3f})"],
        ["within_side", f"{pos.same_side.mean():.3f}" if len(pos) else "n/a", f"share of positive edges inside one side (all valid pairs: {base_side:.3f})"],
        ["communities", len(comms), "; ".join(f"C{k}: " + ", ".join(N[N.community == k].field.str.replace('__topbox', '').str.replace('__top2', '').str.replace('__differentiator', 'd')) for k in sorted(set(comm.values()))) + f" (modularity {Q:.3f}; measures with no positive link left out)"],
        ["ari", f"gate {ari_gate:+.3f}; side {ari_side:+.3f}", f"agreement of the {len(conn)} connected measures' communities with each label (0 = chance)"],
        ["hubs", "; ".join(f"{r.field} {r.degree_positive}" for r in N.sort_values(['degree_positive', 'field'], ascending=[False, True]).head(6).itertuples()), "most positive links beyond BH"],
        ["isolates", int((N.degree_positive + N.degree_negative == 0).sum()), "; ".join(N[(N.degree_positive + N.degree_negative) == 0].field)],
        ["strongest", "; ".join(f"{r.a}×{r.b} {r.r:+.2f}" for r in E.reindex(E.r.abs().sort_values(ascending=False).index).head(6).itertuples()), "largest |r| beyond BH"],
        ["cross_side_edges", "; ".join(f"{r.a}×{r.b} {r.r:+.2f}" for r in E[~E.same_side].reindex(E[~E.same_side].r.abs().sort_values(ascending=False).index).head(8).itertuples()) or "none", "edges joining door, received and valued"],
    ])

    # ---- visual: measures on a circle ordered by gate, edges beyond BH (solid = positive, dashed = negative), community marked by shape
    lc.setup_plot()
    fig, ax = plt.subplots(figsize=(12.5, 12.5))
    th = np.linspace(0, 2 * np.pi, len(fields), endpoint=False) + np.pi / 2
    pos_xy = {f: (np.cos(t), np.sin(t)) for f, t in zip(fields, th)}
    for r in E.itertuples():
        (x1, y1), (x2, y2) = pos_xy[r.a], pos_xy[r.b]
        ax.plot([x1, x2], [y1, y2], color=lc.C1 if r.r > 0 else lc.C2, lw=0.6 + 2.4 * abs(r.r), ls="-" if r.r > 0 else "--", alpha=0.75, zorder=1)
    shapes = ["o", "s", "D", "^", "v", "P", "X", "*", "<", ">"]
    for f in fields:
        x, y = pos_xy[f]
        c = comm.get(f, 0)
        ax.scatter(x, y, s=90, marker=shapes[(c - 1) % len(shapes)] if c else "o", facecolor="white" if c == 0 else lc.C5, edgecolor=lc.INK, lw=1, zorder=3)
        ang = np.degrees(np.arctan2(y, x))
        ax.text(1.07 * x, 1.07 * y, f"{f.replace('__topbox', '').replace('__top2', '').replace('__differentiator', ' d').replace('__self_built', ' self-built')} · {lc.short(N[N.field == f].label.iloc[0], 26)}"
                + (f" [C{c}]" if c else ""), fontsize=6.6, rotation=ang if -90 <= ang <= 90 else ang + 180, rotation_mode="anchor", ha="left" if -90 <= ang <= 90 else "right", va="center")
    for gname in ["Access", "Agree", "Vision", "Case"]:
        idx = [i for i, f in enumerate(fields) if GATE[q_of(f)] == gname]
        t = th[idx].mean()
        ax.text(0.55 * np.cos(t), 0.55 * np.sin(t), gname.upper(), ha="center", va="center", fontsize=11, color=lc.MUTED, fontweight="bold")
    ax.set_xlim(-1.75, 1.75)
    ax.set_ylim(-1.75, 1.75)
    ax.set_aspect("equal")
    ax.axis("off")
    hd = [plt.Line2D([], [], color=lc.C1, lw=2, label="rise together across groups (beyond BH)"), plt.Line2D([], [], color=lc.C2, lw=2, ls="--", label="one rises as the other falls"),
          plt.Line2D([], [], marker="o", ls="", markerfacecolor=lc.C5, markeredgecolor=lc.INK, label="community member (shape = community)"),
          plt.Line2D([], [], marker="o", ls="", markerfacecolor="white", markeredgecolor=lc.INK, label="no positive link")]
    ax.legend(handles=hd, loc="lower left", fontsize=8, frameon=False)
    ax.set_title("Which answers rise and fall together across the 39 kinds of decision-maker — by gate, or by side (door, received, valued)?", loc="left", fontsize=11)
    lc.footer(fig, f"{OID} · CM04 correlation across groups (ecological, R07) as a network · {len(P)} engine-valid pairs, restricted permutation null (999), BH · communities by greedy modularity "
              f"(Clauset, Newman & Moore 2004); ARI with gate {ari_gate:+.2f}, with side {ari_side:+.2f} · groups, not people", y=0.03)
    lc.save(fig, f"{OID}_network.svg")
    print(open(lc.OUT / f"{OID}_summary.csv").read())


if __name__ == "__main__":
    main()
