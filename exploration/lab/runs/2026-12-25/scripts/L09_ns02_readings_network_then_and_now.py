#!/usr/bin/env python3
"""L20261225-09 — NS02 community detection on threads: the questions the lab's readings join, two weeks apart — do they join the
questions the designer linked, the gates, or neither?

Question (holistic; topology across runs; translation along the gates). On 2026-12-11 (L20261211-09) the network of questions joined by
the lab's readings matched neither the designer's links nor the gates closely (PT41: 'among the structured questions the lab's joins no
longer follow the gates'). Fourteen runs later, with 93 readings, is that still so — and which questions have become the lab's hubs?
Networks (nodes = question threads Q1–Q25):
  DESIGN       the instrument's structural links (04_analytics_library/outputs/T06/thread_network_questions.graphml; screener nodes dropped),
               as on 2026-12-11.
  READINGS-THEN  every SUPPORTS or ROBUSTNESS cell first produced up to 2026-12-10 (the cells L20261211-09 read).
  READINGS-NOW   every SUPPORTS or ROBUSTNESS cell up to 2026-12-24.
  Both READINGS networks are read from the meta-matrix through 2026-12-24 (inputs/from_2026-12-24/L20261224-10_meta_matrix.csv; earlier
  cells are carried there unchanged). Two questions are linked when the same pattern rests on both; weight = number of patterns. Cells
  that span eight or more questions (e.g. 'Q2–Q20') or name no question are left out, as on 2026-12-11.
Method (fixed before results): NS02 (Newman 2006; Clauset, Newman & Moore 2004 greedy modularity, networkx), engine combination
NS02:THREAD-GRAPH (valid.csv). Partitions compared on shared nodes by normalised mutual information and adjusted Rand index (Vinh, Epps &
Bailey 2010; Hubert & Arabie 1985), against each other and against the gate partition (Baseline Q1–Q2, Access Q3–Q7, Agree Q8–Q11,
Vision Q12–Q17, Case Q18–Q20, Written Q21–Q25, as on 2026-12-11). Null for 'the readings' communities follow the gates': gate labels
permuted across the nodes, 9,999 seeded draws (seed 20261225), one-sided p for NMI. Within-gate share of edge weight beside it, with the
same null. Hubs: weighted degree.
Added after the first run (stated, exploratory): the written questions form one block in every cell ('Q21–Q25'), so they join each other
by construction; the within-gate share is also reported on the structured questions only (Q1–Q20, the reading PT41 makes), with the same
null.
The READINGS networks are built from INFERRED pattern statements and evidence cells; no survey value is used; no respondent is given a role
level or stakeholder type. The study date is not used.
Writes outputs/L20261225-09_edges.csv, _communities.csv, _comparison.csv, _networks.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-25/scripts/L09_ns02_readings_network_then_and_now.py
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

OID = "L20261225-09"
SEED = 20261225
PERMS = 9999
META = "exploration/lab/runs/2026-12-25/inputs/from_2026-12-24/L20261224-10_meta_matrix.csv"
GATE = {1: "Baseline", 2: "Baseline", 3: "Access", 4: "Access", 5: "Access", 6: "Access", 7: "Access", 8: "Agree", 9: "Agree", 10: "Agree", 11: "Agree",
        12: "Vision", 13: "Vision", 14: "Vision", 15: "Vision", 16: "Vision", 17: "Vision", 18: "Case", 19: "Case", 20: "Case",
        21: "Written", 22: "Written", 23: "Written", 24: "Written", 25: "Written"}
QORD = lambda q: int(q[1:])  # noqa: E731


def parse_questions(s):
    """'Q22–Q25' -> {22..25}; 'Q8; Q18' -> {8, 18} (carried unchanged from L20261211-09)."""
    out = set()
    for a, b in re.findall(r"Q(\d+)\s*[–-]\s*Q(\d+)", s):
        out |= set(range(int(a), int(b) + 1))
    s2 = re.sub(r"Q\d+\s*[–-]\s*Q\d+", " ", s)
    out |= {int(x) for x in re.findall(r"Q(\d+)", s2)}
    return {q for q in out if 1 <= q <= 25}


def communities(G):
    if G.number_of_edges() == 0:
        return {n: i for i, n in enumerate(sorted(G.nodes, key=QORD))}
    cs = nx.algorithms.community.greedy_modularity_communities(G, weight="weight")
    cs = sorted([sorted(c, key=QORD) for c in cs], key=lambda c: (-len(c), QORD(c[0])))
    return {n: i + 1 for i, c in enumerate(cs) for n in c}


def readings(M):
    R = nx.Graph()
    used = dropped = 0
    pat_q = {}
    for r in M.itertuples():
        qs = parse_questions(r.questions)
        if len(qs) >= 8 or not qs:
            dropped += 1
            continue
        used += 1
        pat_q.setdefault(r.pattern_id, set()).update(qs)
    for pid, qs in pat_q.items():
        R.add_nodes_from(f"Q{q}" for q in qs)
        for a, b in combinations(sorted(qs), 2):
            u, v = f"Q{a}", f"Q{b}"
            R.add_edge(u, v, weight=R[u][v]["weight"] + 1 if R.has_edge(u, v) else 1.0)
    return R, used, dropped, len(pat_q)


def within_gate(G, lab):
    tot = sum(d["weight"] for _, _, d in G.edges(data=True))
    w = sum(d["weight"] for u, v, d in G.edges(data=True) if lab[u] == lab[v])
    return w / tot if tot else float("nan")


def main():
    T = nx.read_graphml(lc.ROOT / "04_analytics_library/outputs/T06/thread_network_questions.graphml")
    D = nx.Graph()
    for u, v, d in T.edges(data=True):
        if u.startswith("T-Q") and v.startswith("T-Q"):
            a, b = f"Q{int(u[3:])}", f"Q{int(v[3:])}"
            if a != b:
                D.add_edge(a, b, weight=1.0)
    D.add_nodes_from(f"Q{int(n[3:])}" for n in T.nodes if n.startswith("T-Q"))
    M = lc.rd(META)
    M = M[M.role.isin(["SUPPORTS", "ROBUSTNESS"])]
    then = M[M.run.map(lambda r: not (r[:2] == "20" and r > "2026-12-10"))]
    R0, u0, d0, p0 = readings(then)
    R1, u1, d1, p1 = readings(M)
    nets = {"DESIGN": D, "READINGS-THEN": R0, "READINGS-NOW": R1}
    edges = []
    for k, G in nets.items():
        for u, v, d in G.edges(data=True):
            a, b = sorted([u, v], key=QORD)
            edges.append({"network": k, "q_a": a, "q_b": b, "weight": round(float(d["weight"]), 4), "same_gate": GATE[QORD(a)] == GATE[QORD(b)]})
    E = pd.DataFrame(edges)
    E["_a"], E["_b"] = E.q_a.map(QORD), E.q_b.map(QORD)
    E = E.sort_values(["network", "_a", "_b"]).drop(columns=["_a", "_b"])
    lc.write_csv(E, f"{OID}_edges.csv")
    comm = {k: communities(G) for k, G in nets.items()}
    allq = sorted(set().union(*[set(G.nodes) for G in nets.values()]), key=QORD)
    gl = {q: GATE[QORD(q)] for q in allq}
    C = pd.DataFrame({"question": allq, "gate": [gl[q] for q in allq], **{f"community_{k}": [comm[k].get(q, "") for q in allq] for k in nets},
                      **{f"weighted_degree_{k}": [round(nets[k].degree(q, weight="weight"), 1) if q in nets[k] else "" for q in allq] for k in nets}})
    lc.write_csv(C, f"{OID}_communities.csv")
    rng = np.random.default_rng(SEED)
    parts = dict(comm, GATES=gl)
    rows = []
    for a, b in combinations(["DESIGN", "READINGS-THEN", "READINGS-NOW", "GATES"], 2):
        na = set(parts[a]) if a == "GATES" else set(nets[a].nodes)
        nb = set(parts[b]) if b == "GATES" else set(nets[b].nodes)
        common = sorted(na & nb, key=QORD)
        la, lb = [parts[a][q] for q in common], [parts[b][q] for q in common]
        nmi = normalized_mutual_info_score(la, lb)
        row = {"pair": f"{a} vs {b}", "common_nodes": len(common), "nmi": round(nmi, 4), "ari": round(adjusted_rand_score(la, lb), 4), "p_nmi_gate_null": ""}
        if b == "GATES":
            null = np.empty(PERMS)
            for i in range(PERMS):
                null[i] = normalized_mutual_info_score(la, list(rng.permutation(lb)))
            row["p_nmi_gate_null"] = round(float((1 + (null >= nmi - 1e-12).sum()) / (PERMS + 1)), 4)
            row["null_nmi_mean"] = round(float(null.mean()), 4)
        rows.append(row)
    K = pd.DataFrame(rows)
    K["combo_id"] = "NS02:THREAD-GRAPH"
    lc.write_csv(K, f"{OID}_comparison.csv")
    wg = {}
    for k, G in nets.items():
        obs = within_gate(G, gl)
        nodes = sorted(G.nodes, key=QORD)
        labs = [gl[q] for q in nodes]
        null = np.empty(PERMS)
        for i in range(PERMS):
            pl = dict(zip(nodes, rng.permutation(labs)))
            null[i] = within_gate(G, pl)
        wg[k] = (obs, float(null.mean()), float((1 + (null >= obs - 1e-12).sum()) / (PERMS + 1)))
    wgs = {}
    for k, G in nets.items():
        H = G.subgraph([q for q in G.nodes if QORD(q) <= 20]).copy()
        obs = within_gate(H, gl)
        nodes = sorted(H.nodes, key=QORD)
        labs = [gl[q] for q in nodes]
        null = np.empty(PERMS)
        for i in range(PERMS):
            pl = dict(zip(nodes, rng.permutation(labs)))
            null[i] = within_gate(H, pl)
        wgs[k] = (obs, float(null.mean()), float((1 + (null >= obs - 1e-12).sum()) / (PERMS + 1)))
    mod = {k: nx.algorithms.community.modularity(G, [set(n for n in G if comm[k][n] == c) for c in set(comm[k].values())], weight="weight") if G.number_of_edges() else 0
           for k, G in nets.items()}
    Ks = K.set_index("pair")
    hubs = {k: sorted(((q, G.degree(q, weight="weight")) for q in G.nodes), key=lambda x: (-x[1], QORD(x[0])))[:5] for k, G in nets.items() if k != "DESIGN"}
    new_edges = sorted({tuple(sorted(e, key=QORD)) for e in R1.edges()} - {tuple(sorted(e, key=QORD)) for e in R0.edges()}, key=lambda e: (QORD(e[0]), QORD(e[1])))
    cross_new = [e for e in new_edges if gl[e[0]] != gl[e[1]]]
    lc.write_summary(OID, [
        ["nodes", "; ".join(f"{k} {G.number_of_nodes()}" for k, G in nets.items()), "question threads"],
        ["edges", "; ".join(f"{k} {G.number_of_edges()}" for k, G in nets.items()), ""],
        ["readings_cells", f"then {u0} used, {d0} dropped, {p0} patterns; now {u1} used, {d1} dropped, {p1} patterns", "SUPPORTS/ROBUSTNESS cells; dropped = span 8+ questions or none"],
        ["communities", "; ".join(f"{k} {len(set(comm[k].values()))} (modularity {mod[k]:.3f})" for k in nets), "greedy modularity"],
        ["communities_now", " | ".join(", ".join(q for q in allq if comm['READINGS-NOW'].get(q) == c) for c in sorted(set(comm["READINGS-NOW"].values()))), ""],
        ["communities_then", " | ".join(", ".join(q for q in allq if comm['READINGS-THEN'].get(q) == c) for c in sorted(set(comm["READINGS-THEN"].values()))), ""],
        ["vs_gates", "; ".join(f"{p.split(' vs')[0]} NMI {r.nmi:.3f} (null {r.null_nmi_mean:.3f}, p {r.p_nmi_gate_null:.4f}); ARI {r.ari:.3f}" for p, r in Ks.iterrows() if p.endswith("GATES")),
         "communities against the gate partition; null = gate labels permuted across nodes"],
        ["then_vs_now", f"NMI {Ks.loc['READINGS-THEN vs READINGS-NOW', 'nmi']:.3f}; ARI {Ks.loc['READINGS-THEN vs READINGS-NOW', 'ari']:.3f}", "the lab's own communities, 2026-12-10 vs 2026-12-24"],
        ["design_vs_now", f"NMI {Ks.loc['DESIGN vs READINGS-NOW', 'nmi']:.3f}; ARI {Ks.loc['DESIGN vs READINGS-NOW', 'ari']:.3f}", f"then: NMI {Ks.loc['DESIGN vs READINGS-THEN', 'nmi']:.3f}"],
        ["within_gate_weight", "; ".join(f"{k} {o:.3f} (null {m:.3f}, p {p:.4f})" for k, (o, m, p) in wg.items()), "share of edge weight joining two questions of the same gate"],
        ["within_gate_structured", "; ".join(f"{k} {o:.3f} (null {m:.3f}, p {p:.4f})" for k, (o, m, p) in wgs.items()), "structured questions Q1–Q20 only (added after the first run)"],
        ["hubs_now", "; ".join(f"{q} {w:.0f}" for q, w in hubs["READINGS-NOW"]), "weighted degree (patterns × links)"],
        ["hubs_then", "; ".join(f"{q} {w:.0f}" for q, w in hubs["READINGS-THEN"]), ""],
        ["new_edges", len(new_edges), f"of which across gates {len(cross_new)}: " + "; ".join(f"{a}–{b}" for a, b in cross_new[:12])],
    ])

    # ---- visual: three networks on one circular layout ordered by question number, gates as arcs; community by marker shape
    lc.setup_plot()
    fig, axes = plt.subplots(1, 3, figsize=(18, 6.8))
    order = [f"Q{i}" for i in range(1, 26)]
    ang = {q: np.pi / 2 - 2 * np.pi * i / 25 for i, q in enumerate(order)}
    pos = {q: (np.cos(a), np.sin(a)) for q, a in ang.items()}
    gfill = {"Baseline": "#f0f0f0", "Access": "#d9ecf7", "Agree": "#fde0c5", "Vision": "#d5efe3", "Case": "#f3d9ea", "Written": "#e8e8e8"}
    marks = ["o", "s", "D", "^", "v", "P", "X", "h", "*", "<", ">"]
    for ax, (k, G) in zip(axes, nets.items()):
        mx = max([d["weight"] for _, _, d in G.edges(data=True)] or [1])
        for u, v, d in G.edges(data=True):
            same = gl[u] == gl[v]
            ax.plot([pos[u][0], pos[v][0]], [pos[u][1], pos[v][1]], color=lc.C1 if same else lc.MUTED, lw=0.4 + 2.6 * d["weight"] / mx,
                    alpha=0.75 if same else 0.45, ls="-" if same else (0, (3, 1.5)), zorder=1)
        for q in order:
            x, y = pos[q]
            c = comm[k].get(q)
            ax.scatter(x, y, s=150, marker=marks[(c - 1) % len(marks)] if c else "o", facecolor=gfill[gl[q]] if q in G else "white", edgecolor=lc.INK if q in G else lc.GRID,
                       lw=0.8, zorder=3)
            ax.text(x * 1.14, y * 1.14, q, ha="center", va="center", fontsize=7.5, color=lc.INK if q in G else lc.GRID)
        o, m, p = wg[k]
        ax.set_title(f"{k}: {G.number_of_edges()} links, {len(set(comm[k].values()))} communities\nwithin-gate weight {o:.2f} (null {m:.2f}, p {p:.3f})", fontsize=9, loc="left")
        ax.set_xlim(-1.3, 1.3)
        ax.set_ylim(-1.3, 1.3)
        ax.set_aspect("equal")
        ax.axis("off")
    hd = [plt.Line2D([], [], marker="s", ls="", markersize=9, markerfacecolor=c, markeredgecolor=lc.INK, label=g) for g, c in gfill.items()]
    hd += [plt.Line2D([], [], color=lc.C1, lw=2, label="link inside one gate"), plt.Line2D([], [], color=lc.MUTED, lw=2, ls=(0, (3, 1.5)), label="link across gates")]
    fig.legend(handles=hd, loc="lower center", ncol=8, fontsize=8, frameon=False, bbox_to_anchor=(0.5, 0.06))
    fig.suptitle("Which questions do the lab's readings join — the designer's links, the gates, or neither? (2026-12-10 vs 2026-12-24)", x=0.01, ha="left", fontsize=11.5)
    fig.tight_layout(rect=(0, 0.12, 1, 0.94))
    lc.footer(fig, f"{OID} · NS02 community detection (greedy modularity; Clauset, Newman & Moore 2004; Newman 2006) · marker shape = community, fill = gate · READINGS networks built from the lab's "
              "INFERRED patterns (cells spanning 8+ questions left out) · gate-label permutation null, 9,999 draws · no survey value used", y=0.03)
    lc.save(fig, f"{OID}_networks.svg")
    print(open(lc.OUT / f"{OID}_summary.csv").read())


if __name__ == "__main__":
    main()
