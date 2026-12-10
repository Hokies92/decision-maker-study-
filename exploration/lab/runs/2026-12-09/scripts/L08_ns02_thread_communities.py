#!/usr/bin/env python3
"""L20261209-08 — NS02 community detection on the thread graph: which questions belong together by the instrument's own links,
how far is that from the gate sequence Target → Case, how stable is it — and which of those clusters has the lab looked at least?

Question: the gates are the decision-maker's path as the study frames it; the thread graph is how the instrument's questions refer
to one another (links defined by the instrument: routing, shared concepts, mirrored items — 03_schema / Phase 4 T06). If the clusters
of the design graph cut across the gates, a reading that walks the gates one by one will miss what the instrument ties together.
Method: NS02 community detection on threads (Newman 2018; register method). Graph: 04_analytics_library/outputs/T06/
thread_network_questions.graphml (questions only, edge weight = number of links). (1) Greedy modularity (Clauset, Newman & Moore 2004),
recomputed and checked against T06's communities.csv. (2) Stability, fixed before computing: Louvain (Blondel et al. 2008) with 200 seeds
(1 … 200); co-assignment = share of runs in which two threads fall in the same community; a CORE is a set of threads co-assigned in
>= 90% of runs (connected components of that relation). (3) Against the gates: modularity of the gate partition on the same graph, and
normalised mutual information (Danon et al. 2005) between each partition and the gates (isolated threads excluded from NMI).
(4) The lab's own vantage (inversion): focused lab outputs per core, counted from every run's catalogue by the rule of L20261205-09
(an output naming >= 5 question units is a sweep; Q21–Q25 count as one written unit; pattern syntheses excluded), today's run included.
Combination: NS02:THREAD-GRAPH (valid.csv). No survey numbers enter this analysis.
Writes outputs/L20261209-08_threads.csv, outputs/L20261209-08_cores.csv, outputs/L20261209-08_communities.svg, outputs/L20261209-08_summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-09/scripts/L08_ns02_thread_communities.py  (after write_analyses.py)
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import networkx as nx  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from networkx.algorithms import community as nxc  # noqa: E402
from sklearn.metrics import normalized_mutual_info_score  # noqa: E402

OID = "L20261209-08"
INP = "exploration/lab/runs/2026-12-09/inputs/"
SEEDS = range(1, 201)
CORE_AT = 0.9
SWEEP_AT = 5
GATE_ORDER = {"TARGET": 0, "baseline": 1, "ACCESS": 2, "AGREE": 3, "VISION": 4, "CASE": 5, "crossGate": 6}
SYNTH_METHODS = {"LM02", "LM04", "LM04 (new)", "LM02 (new)", "LM08", "LM08 (new)", "NS01", "NS02"}


def questions_in(text):
    qs = {int(x) for x in re.findall(r"Q(\d+)", text)}
    for a, b in re.findall(r"Q(\d+)\s*(?:–|-|to)\s*Q(\d+)", text):
        qs |= set(range(int(a), int(b) + 1))
    return qs


def units(qs):
    return len({q if q < 21 else 21 for q in qs})


def lab_reads():
    cats = [lc.rd(INP + f"from_2026-12-0{d}/analyses.csv") for d in range(3, 9)] + [lc.rd("exploration/lab/runs/2026-12-09/analyses.csv")]
    cat = pd.concat(cats)
    cat = cat[(cat.status == "run") & ~cat.method_id.isin(SYNTH_METHODS)]
    reads = {}
    for r in cat.itertuples():
        qs = questions_in(" ".join([r.combo_id, r.items_compared, r.question]))
        if not qs and "written" in (r.line_of_demarcation + r.items_compared).lower():
            qs = set(range(21, 26))
        if qs:
            reads[r.output_id] = qs
    return reads


def main():
    G = nx.Graph(nx.read_graphml(lc.ROOT / "04_analytics_library/outputs/T06/thread_network_questions.graphml"))
    for u, v, d in G.edges(data=True):
        d["weight"] = float(d.get("links", 1))
    nodes = sorted(G.nodes(), key=lambda t: (t[2], int(t[3:])))
    gate = {t: G.nodes[t].get("gate", "") for t in nodes}
    iso = [t for t in nodes if G.degree(t) == 0]
    conn = [t for t in nodes if G.degree(t) > 0]

    greedy = sorted((sorted(c) for c in nxc.greedy_modularity_communities(G, weight="weight")), key=lambda c: (-len(c), c))
    gid = {t: i + 1 for i, c in enumerate(greedy) for t in c}
    t06 = lc.rd("04_analytics_library/outputs/T06/communities.csv")
    t06_sets = {frozenset(t06[t06.community == k].thread) for k in t06.community.unique()}
    same_as_t06 = {frozenset(c) for c in greedy} == t06_sets
    q_greedy = nxc.modularity(G, greedy, weight="weight")
    gate_part = [[t for t in nodes if gate[t] == g] for g in sorted(set(gate.values()))]
    q_gates = nxc.modularity(G, [p for p in gate_part if p], weight="weight")

    idx = {t: i for i, t in enumerate(nodes)}
    co = np.zeros((len(nodes), len(nodes)))
    qs_louv = []
    for s in SEEDS:
        part = nxc.louvain_communities(G, weight="weight", seed=s)
        qs_louv.append(nxc.modularity(G, part, weight="weight"))
        for c in part:
            ii = [idx[t] for t in c]
            for a in ii:
                co[a, ii] += 1
    co /= len(SEEDS)
    H = nx.Graph()
    H.add_nodes_from(conn)
    for a in conn:
        for b in conn:
            if a < b and co[idx[a], idx[b]] >= CORE_AT:
                H.add_edge(a, b)
    cores = sorted((sorted(c) for c in nx.connected_components(H)), key=lambda c: (-len(c), min(GATE_ORDER.get(gate[t], 9) for t in c), c))
    cid = {t: i + 1 for i, c in enumerate(cores) for t in c}
    nmi_greedy = normalized_mutual_info_score([gate[t] for t in conn], [gid[t] for t in conn])
    nmi_cores = normalized_mutual_info_score([gate[t] for t in conn], [cid[t] for t in conn])

    reads = lab_reads()
    rows = []
    for t in nodes:
        q = int(t[3:]) if t.startswith("T-Q") else None
        foc = sorted(o for o, qs in reads.items() if q is not None and q in qs and units(qs) < SWEEP_AT)
        swp = sorted(o for o, qs in reads.items() if q is not None and q in qs and units(qs) >= SWEEP_AT)
        mean_co = float(np.mean([co[idx[t], idx[u]] for u in cores[cid[t] - 1] if u != t])) if t in cid and len(cores[cid[t] - 1]) > 1 else float("nan")
        rows.append({"thread": t, "gate": gate[t], "degree": G.degree(t), "greedy_community": gid.get(t, 0), "core": cid.get(t, 0) if t in cid else 0,
                     "core_size": len(cores[cid[t] - 1]) if t in cid else 0, "mean_coassignment_in_core": round(mean_co, 4) if mean_co == mean_co else "",
                     "isolated": t in iso, "lab_focused": len(foc), "lab_sweep": len(swp), "lab_focused_ids": "; ".join(foc)})
    T = pd.DataFrame(rows)
    lc.write_csv(T, f"{OID}_threads.csv")
    crow = []
    for i, c in enumerate(cores, start=1):
        sub = T[T.thread.isin(c)]
        qn = sub[sub.thread.str.startswith("T-Q")]
        crow.append({"core": i, "threads": "; ".join(c), "size": len(c), "gates": "; ".join(sorted({gate[t] for t in c}, key=lambda g: GATE_ORDER.get(g, 9))),
                     "n_gates": len({gate[t] for t in c}), "question_threads": len(qn), "lab_focused_total": int(qn.lab_focused.sum()),
                     "lab_focused_per_question": round(float(qn.lab_focused.mean()), 2) if len(qn) else ""})
    C = pd.DataFrame(crow)
    lc.write_csv(C, f"{OID}_cores.csv")
    qc = C[C.question_threads > 0]
    least = qc.sort_values("lab_focused_per_question").iloc[0] if len(qc) else None
    lc.write_summary(OID, [
        ["threads", len(nodes), f"{len(conn)} connected, {len(iso)} isolated (no instrument link)"],
        ["greedy_equals_t06", bool(same_as_t06), "recomputed greedy-modularity communities equal 04_analytics_library/outputs/T06/communities.csv"],
        ["modularity_greedy", round(q_greedy, 4), f"Louvain over {len(SEEDS)} seeds: {min(qs_louv):.4f} to {max(qs_louv):.4f}"],
        ["modularity_gates", round(q_gates, 4), "the gate sequence as a partition of the same graph"],
        ["nmi_greedy_vs_gates", round(nmi_greedy, 4), "normalised mutual information, connected threads only (1 = same grouping)"],
        ["nmi_cores_vs_gates", round(nmi_cores, 4), ""],
        ["cores", len(cores), f"sets co-assigned in >= {CORE_AT:.0%} of {len(SEEDS)} Louvain runs; " + " | ".join(f"core {r.core}: {r.threads}" for r in C[C['size'] > 1].itertuples())],
        ["cores_spanning_gates", int((C.n_gates > 1).sum()), "cores whose threads sit at two or more gates"],
        ["lab_focus_by_core", "; ".join(f"core {r.core} ({r.size} threads) {r.lab_focused_total} focused" for r in qc.itertuples()), "focused lab outputs on the core's question threads, all runs incl. today"],
        ["least_examined_core", f"core {int(least.core)}" if least is not None else "none", f"{least.threads}: {least.lab_focused_per_question} focused outputs per question" if least is not None else ""],
        ["lab_outputs_counted", len(reads), "outputs naming at least one question (pattern syntheses excluded)"],
    ])

    # ---- visual: left — the graph laid out by gate (x) with core as marker/fill; right — lab focus per core
    lc.setup_plot()
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(16, 8.4), gridspec_kw={"width_ratios": [1.7, 1]})
    xs = {}
    for g, k in GATE_ORDER.items():
        ts = [t for t in nodes if gate[t] == g]
        for j, t in enumerate(ts):
            xs[t] = (k, -j)
    for u, v, d in G.edges(data=True):
        a1.plot([xs[u][0], xs[v][0]], [xs[u][1], xs[v][1]], color=lc.GRID, lw=0.5 + 0.6 * d["weight"], zorder=0)
    mk = ["o", "s", "^", "D", "v", "P", "X", "*", "h", "<", ">", "p"]
    col = [lc.C1, lc.C2, lc.C3, lc.C4, lc.C5, lc.C6]
    for t in nodes:
        x, y = xs[t]
        if t in cid:
            k = cid[t] - 1
            a1.scatter(x, y, s=90, marker=mk[k % len(mk)], color=col[k % len(col)] if len(cores[k]) > 1 else "white", edgecolor=lc.INK, zorder=3)
        else:
            a1.scatter(x, y, s=40, marker="o", color="white", edgecolor=lc.MUTED, zorder=3)
        a1.text(x + 0.12, y, t.replace("T-", "") + (f" [{cid[t]}]" if t in cid and len(cores[cid[t] - 1]) > 1 else ""), va="center", fontsize=7.4)
    a1.set_xticks(list(GATE_ORDER.values()))
    a1.set_xticklabels(["Target", "Baseline", "Access", "Agree", "Vision", "Case", "Cross-gate\n(written)"], fontsize=8.4)
    a1.set_yticks([])
    for sp in ["left", "right", "top"]:
        a1.spines[sp].set_visible(False)
    a1.set_title("Thread graph laid out by gate; marker and [number] = stable core (co-assigned in >= 90% of Louvain runs); hollow = singleton or isolated",
                 loc="left", fontsize=8.8)
    Q = qc.reset_index(drop=True)
    a2.barh(range(len(Q)), Q.lab_focused_per_question, color=[col[(int(r.core) - 1) % len(col)] if r.size > 1 else "white" for r in Q.itertuples()],
            edgecolor=lc.INK, hatch=["" if r.size > 1 else "///" for r in Q.itertuples()])
    for i, r in Q.iterrows():
        a2.text(r.lab_focused_per_question + 0.1, i, f"{r.lab_focused_total} focused on {r.question_threads} question(s)", va="center", fontsize=7.4)
    a2.set_yticks(range(len(Q)))
    a2.set_yticklabels([f"core {r.core}: {lc.short(r.threads.replace('T-', ''), 48)}" for r in Q.itertuples()], fontsize=7.4)
    a2.invert_yaxis()
    a2.set_xlim(0, Q.lab_focused_per_question.max() * 1.6 + 1)
    a2.set_xlabel("Focused lab outputs per question in the core (all runs, today included)")
    a2.set_title("The lab's own attention by design cluster", loc="left", fontsize=9)
    fig.suptitle(f"The instrument's own clusters cut across the gates: modularity {q_greedy:.2f} for its communities vs {q_gates:.2f} for the gate sequence; "
                 f"NMI with the gates {nmi_cores:.2f}; {int((C.n_gates > 1).sum())} of {len(C[C['size'] > 1])} multi-thread cores span two or more gates",
                 x=0.01, ha="left", fontsize=10.2)
    lc.footer(fig, f"{OID} · NS02 community detection (Newman 2018): greedy modularity (Clauset, Newman & Moore 2004; equals T06: {same_as_t06}) and Louvain (Blondel et al. "
              f"2008) over seeds 1–200 for stability; NMI (Danon et al. 2005) · graph: 04_analytics_library/outputs/T06/thread_network_questions.graphml (links defined by the "
              "instrument) · lab coverage by the rule of L20261205-09 · no survey numbers", y=0.005)
    fig.tight_layout(rect=(0, 0.03, 1, 0.95))
    lc.save(fig, f"{OID}_communities.svg")
    print(pd.read_csv(lc.OUT / f"{OID}_summary.csv")[["metric", "value", "note"]].to_string())


if __name__ == "__main__":
    main()
