#!/usr/bin/env python3
"""L20261203-07 — NS03 code co-occurrence network, behaviour layer, mirrored across best and worst accounts (written).

Combination: NS03:CODE:behaviour (valid.csv). Lane: holistic (network). Operation: MIRROR across the best / worst line:
the same behaviour codes, one network built from best accounts (Q22 most effective sales teams, Q24 best relationships;
codes with polarity +) and one from worst accounts (Q23, Q25; polarity −). Nodes keep the same position in both panels so
the reader sees the reflection. Edge = two behaviour codes in the same written answer; weight = number of answers.
Unit: written answers (respondent-level text; codes INFERRED, behaviour layer alpha 0.87 — 05_open_ended/consistency_report.md).
No structured result is used; no respondent is given a level or stakeholder type. Method: Carley (1993); measures Newman (2018).
Usage: python3 -I exploration/lab/runs/2026-12-03/scripts/L07_ns03_best_worst_network.py
"""
import math
import sys
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import networkx as nx  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261203-07"
SIDES = {"best": (["Q22", "Q24"], "+"), "worst": (["Q23", "Q25"], "-")}
MIN_EDGE_DRAW = 3


def main():
    c = lc.rd("05_open_ended/codes.csv")
    fr = lc.rd("05_open_ended/coding_frame.csv").set_index("code")
    b = c[c.layer == "behaviour"]
    nets, edges, nodes = {}, [], []
    for side, (items, pol) in SIDES.items():
        x = b[b["item"].isin(items) & (b.polarity == pol)]
        per = x.groupby("answer_id").code.apply(lambda s: sorted(set(s)))
        G = nx.Graph()
        for codes in per:
            for cd in codes:
                G.add_node(cd)
                G.nodes[cd]["answers"] = G.nodes[cd].get("answers", 0) + 1
            for u, v in combinations(codes, 2):
                w = G.edges[u, v]["weight"] + 1 if G.has_edge(u, v) else 1
                G.add_edge(u, v, weight=w)
        nets[side] = (G, per)
        for u, v, d in G.edges(data=True):
            edges.append({"side": side, "source": u, "target": v, "answers": d["weight"]})
        for n in G.nodes:
            nodes.append({"side": side, "code": n, "label": fr.loc[n, "label"], "answers": G.nodes[n]["answers"],
                          "weighted_degree": int(sum(d["weight"] for _, _, d in G.edges(n, data=True))), "neighbours": G.degree(n)})
    E = pd.DataFrame(edges).sort_values(["side", "answers", "source", "target"], ascending=[True, False, True, True])
    N = pd.DataFrame(nodes).sort_values(["side", "weighted_degree", "code"], ascending=[True, False, True])
    lc.write_csv(E, f"{OID}_edges.csv")
    lc.write_csv(N, f"{OID}_nodes.csv")
    summ = []
    for side, (G, per) in nets.items():
        summ.append({"side": side, "answers_with_behaviour_code": len(per), "answers_with_2plus_codes": int((per.map(len) >= 2).sum()),
                     "mean_codes_per_answer": round(float(per.map(len).mean()), 3), "nodes": G.number_of_nodes(), "edges": G.number_of_edges(),
                     "density": round(nx.density(G), 4)})
    eb = {frozenset((r.source, r.target)) for r in E[E.side == "best"].itertuples()}
    ew = {frozenset((r.source, r.target)) for r in E[E.side == "worst"].itertuples()}
    summ.append({"side": "both", "answers_with_behaviour_code": "", "answers_with_2plus_codes": "", "mean_codes_per_answer": "",
                 "nodes": len(set(N[N.side == "best"].code) & set(N[N.side == "worst"].code)), "edges": len(eb & ew),
                 "density": round(len(eb & ew) / len(eb | ew), 4)})  # for 'both': density column holds the Jaccard overlap of edge sets
    S = pd.DataFrame(summ)
    lc.write_csv(S, f"{OID}_summary.csv")

    # ---- visual: two panels, same node positions (circle ordered by combined weighted degree)
    tot = N.groupby("code").weighted_degree.sum().sort_values(ascending=False)
    order = list(tot.index)
    pos = {cd: (math.cos(math.pi / 2 - 2 * math.pi * (i + 0.5) / len(order)), math.sin(math.pi / 2 - 2 * math.pi * (i + 0.5) / len(order))) for i, cd in enumerate(order)}
    lc.setup_plot()
    fig, axes = plt.subplots(1, 2, figsize=(15, 7.4))
    for ax, side, colr, ls in [(axes[0], "best", lc.C1, "solid"), (axes[1], "worst", lc.C2, "dashed")]:
        G, _ = nets[side]
        for u, v, d in G.edges(data=True):
            if d["weight"] >= MIN_EDGE_DRAW:
                ax.plot([pos[u][0], pos[v][0]], [pos[u][1], pos[v][1]], color=colr, lw=0.6 + 0.7 * d["weight"], ls=ls, alpha=0.75, zorder=1)
        for cd in order:
            if cd in G:
                a = G.nodes[cd]["answers"]
                ax.scatter(*pos[cd], s=12 + 9 * a, color=colr, edgecolor=lc.INK, zorder=2)
                px, py = pos[cd]
                ax.text(px * 1.09, py * 1.09, f"{fr.loc[cd, 'label']} ({a})", fontsize=6.8, va="center",
                        ha="left" if px > 0.08 else "right" if px < -0.08 else "center")
            else:
                ax.scatter(*pos[cd], s=10, facecolor="none", edgecolor=lc.MUTED, zorder=2)
        s = S[S.side == side].iloc[0]
        ax.set_title(f"{side.upper()} accounts ({'Q22, Q24' if side == 'best' else 'Q23, Q25'}) — {s.answers_with_behaviour_code} answers, "
                     f"{s.edges} links, {s.mean_codes_per_answer:.2f} codes per answer", fontsize=9.5)
        ax.set_xlim(-1.9, 1.9)
        ax.set_ylim(-1.3, 1.3)
        ax.axis("off")
    fig.suptitle("Which behaviours travel together when it goes well — and when it goes badly (written accounts, mirrored)", x=0.01, ha="left", fontsize=11)
    lc.footer(fig, f"{OID} · NS03 code co-occurrence network (Carley 1993) · data: 05_open_ended/codes.csv (behaviour layer, INFERRED codes) · "
              f"unit: written answer · node size = answers naming the code (number in brackets) · lines drawn for pairs in ≥ {MIN_EDGE_DRAW} answers; "
              "best = solid, worst = dashed · hollow node = code absent on that side · written data only, no survey shares", y=0.02)
    lc.save(fig, f"{OID}_best_worst_network.svg")
    print(OID); print(S.to_string()); print(E.groupby("side").head(6).to_string())


if __name__ == "__main__":
    main()
