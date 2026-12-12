#!/usr/bin/env python3
"""L20261211-09 — NS02 community detection on threads, three times: the questions the designer linked, the questions the groups'
answers link, and the questions the lab's own readings link. Do the three networks join the same questions?

Networks (nodes = question threads Q1–Q25):
  DESIGN   the instrument's structural links (04_analytics_library/outputs/T06/thread_network_questions.graphml; screener nodes
           dropped) — the vendor-side view of which questions belong together, as built into the questionnaire.
  ANSWERS  today's L20261211-08: two questions linked when the groups keep their places between them (PROTEST beyond the restricted
           null after BH, two axes) — structured questions only (17 of them).
  READINGS the lab's evidence so far (inputs/from_2026-12-10/L20261210-10_meta_matrix.csv, every SUPPORTS or ROBUSTNESS cell of
           every pattern up to 2026-12-10): two questions linked when the same pattern rests on both; weight = number of patterns.
           Cells that span eight or more questions (e.g. 'Q2–Q20') are left out — they join everything and say nothing.
Method: NS02 Community detection on threads (Newman 2006; Clauset, Newman & Moore 2004 greedy modularity, networkx), engine
combination NS02:THREAD-GRAPH (valid.csv). Partitions compared on the nodes they share by normalised mutual information and adjusted
Rand index (Vinh, Epps & Bailey 2010); edges by Jaccard overlap. Also the gate partition (Scott's five gates) as a fourth reference.
The READINGS network is built from INFERRED pattern statements and evidence cells; ANSWERS from group-level results (ecological, R07).
No survey value is used here; no respondent is given a level or stakeholder type.
Writes outputs/L20261211-09_edges.csv, _communities.csv, _comparison.csv, _networks.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-11/scripts/L09_ns02_three_networks.py  (after L08)
"""
import re
import sys
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import networkx as nx  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from sklearn.metrics import adjusted_rand_score, normalized_mutual_info_score  # noqa: E402

OID = "L20261211-09"
META = "exploration/lab/runs/2026-12-11/inputs/from_2026-12-10/L20261210-10_meta_matrix.csv"
GATE = {1: "Baseline", 2: "Baseline", 3: "Access", 4: "Access", 5: "Access", 6: "Access", 7: "Access", 8: "Agree", 9: "Agree", 10: "Agree", 11: "Agree",
        12: "Vision", 13: "Vision", 14: "Vision", 15: "Vision", 16: "Vision", 17: "Vision", 18: "Case", 19: "Case", 20: "Case",
        21: "Written", 22: "Written", 23: "Written", 24: "Written", 25: "Written"}


def parse_questions(s):
    """'Q22–Q25' -> {22..25}; 'Q8; Q18' -> {8, 18}; 'Q21 vs Q22–Q25' -> {21..25}."""
    out = set()
    for a, b in re.findall(r"Q(\d+)\s*[–-]\s*Q(\d+)", s):
        out |= set(range(int(a), int(b) + 1))
    s2 = re.sub(r"Q\d+\s*[–-]\s*Q\d+", " ", s)
    out |= {int(x) for x in re.findall(r"Q(\d+)", s2)}
    return {q for q in out if 1 <= q <= 25}


def communities(G):
    if G.number_of_edges() == 0:
        return {n: i for i, n in enumerate(sorted(G.nodes))}
    cs = nx.algorithms.community.greedy_modularity_communities(G, weight="weight")
    cs = sorted([sorted(c, key=lambda q: int(q[1:])) for c in cs], key=lambda c: (-len(c), int(c[0][1:])))
    return {n: i + 1 for i, c in enumerate(cs) for n in c}


def main():
    # DESIGN
    T = nx.read_graphml(lc.ROOT / "04_analytics_library/outputs/T06/thread_network_questions.graphml")
    D = nx.Graph()
    for u, v, d in T.edges(data=True):
        if u.startswith("T-Q") and v.startswith("T-Q"):
            a, b = f"Q{int(u[3:])}", f"Q{int(v[3:])}"
            if a != b:
                D.add_edge(a, b, weight=1.0)
    D.add_nodes_from(f"Q{int(n[3:])}" for n in T.nodes if n.startswith("T-Q"))
    # ANSWERS
    P = pd.read_csv(lc.OUT / "L20261211-08_pairs.csv")
    A = nx.Graph()
    A.add_nodes_from(sorted(set(P.question_a) | set(P.question_b), key=lambda q: int(q[1:])))
    for r in P[P.concordant_bh_2axes].itertuples():
        A.add_edge(r.question_a, r.question_b, weight=float(r.excess_2axes))
    # READINGS
    M = lc.rd(META)
    M = M[M.role.isin(["SUPPORTS", "ROBUSTNESS"])]
    R = nx.Graph()
    cells_used, cells_dropped = 0, 0
    pat_q = {}
    for r in M.itertuples():
        qs = parse_questions(r.questions)
        if len(qs) >= 8 or not qs:
            cells_dropped += 1
            continue
        cells_used += 1
        pat_q.setdefault(r.pattern_id, set()).update(qs)
    for pid, qs in pat_q.items():
        R.add_nodes_from(f"Q{q}" for q in qs)
        for a, b in combinations(sorted(qs), 2):
            u, v = f"Q{a}", f"Q{b}"
            R.add_edge(u, v, weight=R[u][v]["weight"] + 1 if R.has_edge(u, v) else 1.0)
    nets = {"DESIGN": D, "ANSWERS": A, "READINGS": R}
    edges = []
    for k, G in nets.items():
        for u, v, d in G.edges(data=True):
            a, b = sorted([u, v], key=lambda q: int(q[1:]))
            edges.append({"network": k, "q_a": a, "q_b": b, "weight": round(float(d["weight"]), 4)})
    E = pd.DataFrame(edges).sort_values(["network", "q_a", "q_b"], key=lambda s: s.map(lambda x: int(x[1:]) if isinstance(x, str) and x.startswith("Q") else x))
    lc.write_csv(E, f"{OID}_edges.csv")
    comm = {k: communities(G) for k, G in nets.items()}
    allq = sorted(set().union(*[set(G.nodes) for G in nets.values()]), key=lambda q: int(q[1:]))
    C = pd.DataFrame({"question": allq, "gate": [GATE[int(q[1:])] for q in allq],
                      **{f"community_{k}": [comm[k].get(q, "") for q in allq] for k in nets},
                      **{f"degree_{k}": [nets[k].degree(q) if q in nets[k] else "" for q in allq] for k in nets}})
    lc.write_csv(C, f"{OID}_communities.csv")

    def esets(G, nodes):
        return {tuple(sorted((u, v), key=lambda q: int(q[1:]))) for u, v in G.edges() if u in nodes and v in nodes}
    rows = []
    parts = dict(comm, GATES={q: GATE[int(q[1:])] for q in allq})
    for a, b in combinations(["DESIGN", "ANSWERS", "READINGS", "GATES"], 2):
        na = set(parts[a]) if a == "GATES" else set(nets[a].nodes)
        nb = set(parts[b]) if b == "GATES" else set(nets[b].nodes)
        common = sorted(na & nb, key=lambda q: int(q[1:]))
        la = [parts[a][q] for q in common]
        lb = [parts[b][q] for q in common]
        row = {"pair": f"{a} vs {b}", "common_nodes": len(common), "nmi": round(normalized_mutual_info_score(la, lb), 4), "ari": round(adjusted_rand_score(la, lb), 4)}
        if "GATES" not in (a, b):
            ea, eb = esets(nets[a], set(common)), esets(nets[b], set(common))
            row.update({"edges_a": len(ea), "edges_b": len(eb), "edges_shared": len(ea & eb), "jaccard": round(len(ea & eb) / len(ea | eb), 4) if ea | eb else 0.0,
                        "density_a": round(len(ea) / (len(common) * (len(common) - 1) / 2), 4), "density_b": round(len(eb) / (len(common) * (len(common) - 1) / 2), 4)})
        rows.append(row)
    K = pd.DataFrame(rows)
    lc.write_csv(K, f"{OID}_comparison.csv")
    mod = {k: nx.algorithms.community.modularity(G, [set(n for n in G if comm[k][n] == c) for c in set(comm[k].values())], weight="weight") if G.number_of_edges() else 0
           for k, G in nets.items()}
    Ks = K.set_index("pair")
    struct = [q for q in allq if int(q[1:]) <= 20]
    ra = esets(R, set(A.nodes)) - esets(D, set(A.nodes))
    da = esets(D, set(A.nodes))
    ans_only = sorted(esets(A, set(A.nodes)) - da - esets(R, set(A.nodes)), key=lambda e: (int(e[0][1:]), int(e[1][1:])))
    rdeg = sorted(((q, R.degree(q, weight="weight")) for q in R.nodes), key=lambda x: -x[1])
    lc.write_summary(OID, [
        ["nodes", "; ".join(f"{k} {G.number_of_nodes()}" for k, G in nets.items()), "question threads in each network"],
        ["edges", "; ".join(f"{k} {G.number_of_edges()}" for k, G in nets.items()), ""],
        ["readings_cells", f"{cells_used} used; {cells_dropped} dropped", "SUPPORTS/ROBUSTNESS cells up to 2026-12-10; dropped = span 8+ questions or none"],
        ["communities", "; ".join(f"{k} {len(set(comm[k].values()))} (modularity {mod[k]:.3f})" for k in nets), "greedy modularity"],
        ["communities_ANSWERS", " | ".join(", ".join(q for q in allq if comm['ANSWERS'].get(q) == c) for c in sorted(set(comm["ANSWERS"].values()))), ""],
        ["communities_READINGS", " | ".join(", ".join(q for q in allq if comm['READINGS'].get(q) == c) for c in sorted(set(comm["READINGS"].values()))), ""],
        ["communities_DESIGN_structured", " | ".join(", ".join(q for q in struct if comm['DESIGN'].get(q) == c) for c in sorted(set(comm["DESIGN"][q] for q in struct))), "structured questions only"],
        ["partition_agreement", "; ".join(f"{p}: NMI {r.nmi:.2f}, ARI {r.ari:.2f} ({int(r.common_nodes)} nodes)" for p, r in Ks.iterrows()), ""],
        ["edge_overlap", "; ".join(f"{p}: {int(r.edges_shared)} shared of {int(r.edges_a)} and {int(r.edges_b)} (Jaccard {r.jaccard:.2f})" for p, r in Ks.iterrows() if not pd.isna(r.get('jaccard'))), ""],
        ["answers_links_neither_design_nor_readings", len(ans_only), "; ".join(f"{a}–{b}" for a, b in ans_only[:14]) + (" …" if len(ans_only) > 14 else "")],
        ["readings_links_not_in_design", len(ra), "among the structured questions both networks hold"],
        ["readings_most_connected", "; ".join(f"{q} {int(d)}" for q, d in rdeg[:6]), "weighted degree (pattern co-occurrences)"],
        ["questions_unjoined_in_readings", "; ".join(q for q in allq if q not in R.nodes or R.degree(q) == 0) or "none",
         "no pattern joins them to another question (absent, or every cell rests on them alone)"],
    ])

    # ---- visual: three circular layouts on a common gate-ordered ring, nodes marked by gate shape, community number on each node
    lc.setup_plot()
    ring = [f"Q{i}" for i in range(1, 26)]
    ang = {q: np.pi / 2 - 2 * np.pi * i / len(ring) for i, q in enumerate(ring)}
    pos = {q: (np.cos(a), np.sin(a)) for q, a in ang.items()}
    shp = {"Baseline": "o", "Access": "s", "Agree": "^", "Vision": "D", "Case": "p", "Written": "h"}
    fig, axes = plt.subplots(1, 3, figsize=(19, 7.6))
    fig.subplots_adjust(top=0.82, wspace=0.08)
    titles = {"DESIGN": "DESIGN — links the questionnaire builds in", "ANSWERS": "ANSWERS — groups keep their places (L20261211-08)",
              "READINGS": "READINGS — the lab's patterns rest on both (to 2026-12-10)"}
    for ax, (k, G) in zip(axes, nets.items()):
        wmax = max([d["weight"] for *_, d in G.edges(data=True)] or [1])
        for u, v, d in G.edges(data=True):
            x0, y0 = pos[u]
            x1, y1 = pos[v]
            ax.plot([x0, x1], [y0, y1], color=lc.C1 if k == "ANSWERS" else (lc.C2 if k == "READINGS" else lc.MUTED), lw=0.5 + 2.5 * d["weight"] / wmax, alpha=0.55, zorder=1)
        for q in ring:
            x, y = pos[q]
            on = q in G.nodes
            ax.scatter(x, y, marker=shp[GATE[int(q[1:])]], s=170, color="white", edgecolor=lc.INK if on else lc.GRID, lw=1.2, zorder=3)
            ax.text(x * 1.16, y * 1.16, q, ha="center", va="center", fontsize=8, color=lc.INK if on else lc.GRID)
            if on and q in comm[k]:
                ax.text(x, y, str(comm[k][q]), ha="center", va="center", fontsize=6.6, zorder=4)
        ax.set_xlim(-1.3, 1.3)
        ax.set_ylim(-1.3, 1.3)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(f"{titles[k]}\n{G.number_of_nodes()} questions · {G.number_of_edges()} links · {len(set(comm[k].values()))} communities", fontsize=9.4, loc="left")
    for g, m in shp.items():
        axes[0].scatter([], [], marker=m, color="white", edgecolor=lc.INK, label=g)
    axes[0].legend(loc="upper center", bbox_to_anchor=(1.6, -0.0), ncol=6, fontsize=8, frameon=False, title="gate (shape); number inside = community")
    fig.text(0.01, 0.955, "Which questions belong together? Three networks on one ring (Q1 at the top, clockwise to Q25): designed, answered, read", fontsize=11, ha="left")
    fig.text(0.01, 0.915, "Partition agreement (NMI): " + "; ".join(f"{p} {r.nmi:.2f}" for p, r in Ks.iterrows()), fontsize=8.6, ha="left", color=lc.MUTED)
    lc.footer(fig, f"{OID} · NS02 community detection (Newman 2006; Clauset, Newman & Moore 2004) · NMI / ARI (Vinh et al. 2010) · data outputs/{OID}_edges.csv, "
              f"_communities.csv, _comparison.csv · ANSWERS links are ecological (R07) and cover structured questions only · READINGS links come from INFERRED patterns · "
              "grey = question not in that network", y=0.03)
    lc.save(fig, f"{OID}_networks.svg")
    print(K.to_string())
    print(C.to_string())


if __name__ == "__main__":
    main()
