#!/usr/bin/env python3
"""L20261217-07 — NS01 thread network: the links the instrument was designed with, mirrored against the links the lab's patterns make.

Question (holistic, cross-run; mirror). The survey asks related things several ways on purpose: its threads are linked by design (same
construct, mirror, topic, shared scale, same respondents). Fourteen runs of the lab have produced patterns, each resting on a set of
questions. Which designed links has the evidence walked along, which has it never used — and which links has the evidence made that the
design did not draw?

Method: NS01 thread network centrality (Newman 2018, Networks, 2nd ed.; engine combination NS01:THREAD-GRAPH, valid.csv) on the instrument's
question graph (04_analytics_library/outputs/T06/thread_network_questions.graphml: 37 threads, 90 links), set beside an evidence graph built
from the lab's patterns (inputs/from_2026-12-16/patterns.csv, the state after 2026-12-16; withdrawn patterns left out): two questions are
joined when one pattern's supporting cells rest on both; edges weighted by Newman's collaboration weight, 1/(k − 1) for a pattern resting
on k questions, so broad patterns do not swamp narrow ones (Newman 2001, Phys. Rev. E 64, 016132). Question ranges in the pattern files
('Q2–Q20') are expanded to every question in the range; screener mentions (S5, S10, …) map to their threads. The written threads
(Q21–Q25) are left out of both graphs, because the lab names written evidence as one block ('Q21–Q25'; rule of 2026-12-05) and a block is
not a set of linked questions; the number of patterns resting on written answers is reported apart. Compared: degree
and weighted degree in each graph (Spearman), edge overlap (Jaccard), designed meaning links (same construct, mirror, topic) that the
evidence reproduces, and evidence links between questions the design never joined, ranked by weight; the weight carried by emerging
patterns alone is reported beside the total.
No survey numbers; a reading about the lab's own evidence and the instrument's design, not about decision-makers.
Writes outputs/L20261217-07_nodes.csv, _edges.csv, _graphs.svg, _summary.csv.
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
from scipy.stats import spearmanr  # noqa: E402

OID = "L20261217-07"
INP = "exploration/lab/runs/2026-12-17/inputs/from_2026-12-16/patterns.csv"
MEANING = {"same_construct", "mirror", "topic"}
SHOW = 0.3  # display only: evidence links below this weight are in the data file, not drawn (stated on the visual)


def parse(qs):
    out = set()
    for tok in re.split(r"[;,]| vs ", qs):
        tok = tok.strip()
        m = re.fullmatch(r"([QS])(\d+)(?:_\w+)?\s*[–-]\s*([QS])?(\d+)", tok)
        if m:
            a, b = int(m.group(2)), int(m.group(4))
            out |= {f"T-{m.group(1)}{i:02d}" for i in range(min(a, b), max(a, b) + 1)}
            continue
        m = re.fullmatch(r"([QS])(\d+)(?:_\w+)?", tok)
        if m:
            out.add(f"T-{m.group(1)}{int(m.group(2)):02d}")
    return out


def main():
    valid = set(lc.rd("06_visualization/inventory/valid.csv").combo_id)
    assert "NS01:THREAD-GRAPH" in valid
    D = nx.read_graphml(str(lc.ROOT / "04_analytics_library/outputs/T06/thread_network_questions.graphml"))
    WRITTEN = {f"T-Q{i}" for i in range(21, 26)}
    D.remove_nodes_from(WRITTEN)
    gate = nx.get_node_attributes(D, "gate")
    P = lc.rd(INP)
    P = P[P.status != "withdrawn"]
    E = nx.Graph()
    E.add_nodes_from(D.nodes())
    pat_q = {}
    on_written = sorted(r.pattern_id for r in P.itertuples() if parse(r.source_questions) & WRITTEN)
    for r in P.itertuples():
        qs = sorted(q for q in parse(r.source_questions) if q in D)
        pat_q[r.pattern_id] = qs
        if len(qs) < 2:
            continue
        w = 1.0 / (len(qs) - 1)
        for a, b in combinations(qs, 2):
            if E.has_edge(a, b):
                E[a][b]["weight"] += w
                E[a][b]["patterns"].append(r.pattern_id)
                E[a][b]["emerging"] += w * (r.status == "emerging")
            else:
                E.add_edge(a, b, weight=w, patterns=[r.pattern_id], emerging=w * (r.status == "emerging"))
    nodes = []
    ws_d = dict(D.degree(weight="links"))
    ws_e = dict(E.degree(weight="weight"))
    btw_d = nx.betweenness_centrality(D, normalized=True)
    for n in sorted(D.nodes()):
        nodes.append({"thread": n, "gate": gate.get(n, ""), "design_degree": D.degree(n), "design_links": int(ws_d[n]), "design_betweenness": round(btw_d[n], 4),
                      "evidence_degree": E.degree(n), "evidence_weight": round(ws_e[n], 4), "patterns_resting_on_it": int(sum(n in q for q in pat_q.values()))})
    N = pd.DataFrame(nodes)
    lc.write_csv(N, f"{OID}_nodes.csv")
    rows = []
    for a, b in sorted({tuple(sorted(e)) for e in list(D.edges()) + list(E.edges())}):
        dd = D.get_edge_data(a, b)
        ee = E.get_edge_data(a, b)
        types = set((dd or {}).get("types", "").split(";")) - {""}
        rows.append({"a": a, "b": b, "gate_a": gate.get(a, ""), "gate_b": gate.get(b, ""), "in_design": dd is not None, "design_types": ";".join(sorted(types)),
                     "design_meaning_link": bool(types & MEANING), "in_evidence": ee is not None, "evidence_weight": round(ee["weight"], 4) if ee else 0.0,
                     "evidence_patterns": "; ".join(ee["patterns"]) if ee else "", "evidence_weight_emerging": round(ee["emerging"], 4) if ee else 0.0,
                     "crosses_gate": gate.get(a, "") != gate.get(b, "")})
    L = pd.DataFrame(rows).sort_values(["evidence_weight", "a", "b"], ascending=[False, True, True])
    lc.write_csv(L, f"{OID}_edges.csv")
    q = N[N.thread.str.startswith("T-Q")]
    rho, prho = spearmanr(q.design_degree, q.evidence_weight)
    de, ev = set(map(tuple, L[L.in_design][["a", "b"]].values)), set(map(tuple, L[L.in_evidence][["a", "b"]].values))
    jac = len(de & ev) / len(de | ev) if de | ev else float("nan")
    mean = L[L.design_meaning_link]
    new = L[L.in_evidence & ~L.in_design]
    unused = L[L.in_design & ~L.in_evidence]
    top_new = new.head(8)
    lc.write_summary(OID, [
        ["design_graph", f"{D.number_of_nodes()} threads, {D.number_of_edges()} links", f"meaning links (same construct, mirror, topic): {int(mean.shape[0])}"],
        ["evidence_graph", f"{E.number_of_edges()} links", f"from {len(P)} patterns (not withdrawn) after 2026-12-16; {int((P.status == 'emerging').sum())} emerging"],
        ["edge_overlap", round(jac, 4), f"Jaccard; shared {len(de & ev)}; design only {len(de - ev)}; evidence only {len(ev - de)}"],
        ["meaning_links_walked", int((mean.in_evidence).sum()), f"of {len(mean)}: " + "; ".join(f"{r.a[2:]}–{r.b[2:]} ({r.design_types}; {r.evidence_weight:.2f})" for r in mean.itertuples())],
        ["degree_spearman", round(float(rho), 4), f"design degree vs evidence weight over Q1–Q20 threads (p {prho:.3g}, descriptive)"],
        ["evidence_only_links", len(new), f"crossing a gate {int(new.crosses_gate.sum())}; weight {new.evidence_weight.sum():.2f} of {L.evidence_weight.sum():.2f} ({new.evidence_weight.sum() / L.evidence_weight.sum():.3f})"],
        ["evidence_only_top", "; ".join(f"{r.a[2:]}–{r.b[2:]} {r.evidence_weight:.2f} (emerging {r.evidence_weight_emerging:.2f}; {r.evidence_patterns[:40]})" for r in top_new.itertuples()), "heaviest links the design did not draw"],
        ["evidence_only_top_emerging", "; ".join(f"{r.a[2:]}–{r.b[2:]} {r.evidence_weight_emerging:.2f}" for r in new.sort_values(["evidence_weight_emerging", "a", "b"], ascending=[False, True, True]).head(6).itertuples()), "heaviest by the weight of emerging patterns alone"],
        ["patterns_on_written", len(on_written), "patterns resting on written answers (Q21–Q25 block), left out of both graphs"],
        ["design_unused_q", int(unused[unused.a.str.startswith("T-Q") & unused.b.str.startswith("T-Q")].shape[0]), "designed links between two questions that no pattern rests on together"],
        ["most_evidence_threads", "; ".join(f"{r.thread[2:]} {r.evidence_weight:.2f} ({r.patterns_resting_on_it})" for r in N.sort_values("evidence_weight", ascending=False).head(6).itertuples()), "evidence weight (patterns resting on it)"],
        ["no_evidence_threads", "; ".join(r.thread[2:] for r in N[N.patterns_resting_on_it == 0].itertuples()) or "none", "threads no pattern rests on"],
    ])

    # ---- visual: the same circular layout (threads in gate order) for both graphs, side by side
    lc.setup_plot()
    order = sorted(D.nodes(), key=lambda n: (lc.GATE_ORDER.index(gate[n].upper()) if gate.get(n, "").upper() in lc.GATE_ORDER else 9, n))
    ang = {n: np.pi / 2 - 2 * np.pi * i / len(order) for i, n in enumerate(order)}
    pos = {n: (np.cos(a), np.sin(a)) for n, a in ang.items()}
    fig, axes = plt.subplots(1, 2, figsize=(14, 7.2))
    gmark = {"TARGET": "s", "BASELINE": "D", "ACCESS": "o", "AGREE": "^", "VISION": "v", "CASE": "P"}
    for ax, G, title in [(axes[0], D, "Designed links (instrument)"), (axes[1], E, f"Links the lab's patterns make (Newman weight >= {SHOW} drawn)")]:
        for a, b, d in sorted(G.edges(data=True), key=lambda e: e[2].get("weight", 0)):
            if G is E and d["weight"] < SHOW:
                continue
            x = [pos[a][0], pos[b][0]]
            y = [pos[a][1], pos[b][1]]
            if G is D:
                types = set(d.get("types", "").split(";"))
                ax.plot(x, y, color=lc.C1 if types & MEANING else lc.GRID, lw=1.6 if types & MEANING else 0.6, zorder=1)
            else:
                ax.plot(x, y, color=lc.INK if not D.has_edge(a, b) else lc.C1, lw=0.3 + 2.2 * d["weight"], alpha=0.75, ls="-" if d["emerging"] > 0 else ":", zorder=1)
        for n in order:
            g = gate.get(n, "").upper()
            ax.plot(*pos[n], gmark.get(g, "o"), ms=8, color="white", mec=lc.INK, mew=0.8, zorder=2)
            ax.text(pos[n][0] * 1.1, pos[n][1] * 1.1, n[2:], ha="center", va="center", fontsize=7)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_xlim(-1.25, 1.25)
        ax.set_ylim(-1.25, 1.25)
        ax.set_title(title, loc="left", fontsize=10.2)
    axes[0].text(-1.25, -1.24, "blue = meaning links (same construct, mirror, topic); grey = shared scale, same respondents, routing", fontsize=7, color=lc.MUTED)
    axes[1].text(-1.25, -1.24, f"blue = a designed link the evidence walks; black = a link the design did not draw · solid = an emerging pattern carries it · width = weight · links below {SHOW} not drawn (in the data file)", fontsize=7, color=lc.MUTED)
    fig.text(0.01, 0.95, "markers by gate: ■ Target ◆ Baseline ● Access ▲ Agree ▼ Vision ✚ Case · written threads Q21–Q25 left out of both graphs", fontsize=7.5)
    lc.footer(fig, f"{OID} · NS01 on the instrument's question graph (T06) beside the lab's pattern graph (patterns after 2026-12-16, withdrawn left out; collaboration weight 1/(k − 1), Newman 2001) · "
                   "same circular layout, threads in gate order · a reading about the lab's evidence and the design, not about decision-makers")
    lc.save(fig, f"{OID}_graphs.svg")
    print(N.sort_values("evidence_weight", ascending=False).head(12).to_string())
    print(new.head(10)[["a", "b", "evidence_weight", "evidence_patterns", "crosses_gate"]].to_string())


if __name__ == "__main__":
    main()
