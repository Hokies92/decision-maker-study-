#!/usr/bin/env python3
"""L20261228-08 — Bibliographic coupling of the lab's readings with modularity communities against a fixed-margins null (method candidate
LM25, used again unchanged from L20261220-08, commit on explore/lab-2026-12-20), re-read eight runs on: after 2026-12-20 to -27 added
about 28 readings and some 250 evidence cells, do the families of readings hold — where do the new readings sit, and which tensions now
cross families?

Question (holistic, cross-run). On 2026-12-20 the readings through 2026-12-19 formed families beyond a curveball null. A family structure
that dissolves as evidence accumulates was a property of those days, not of the evidence; one that holds tells Scott which readings belong
together when he gives verdicts.
Method (LM25, unchanged; Kessler 1963; Clauset, Newman & Moore 2004; Newman 2006; Strona et al. 2014): two patterns are coupled by every
output holding an evidence cell for both (any role but WITHDRAWN), weight = shared outputs; greedy modularity communities; 200 seeded
curveball randomisations (seed 20261228) keeping every pattern's and every output's number of cells (lab_common.curveball, unchanged);
observed modularity counts as structure only above the null 95th percentile. Tensions: an output whose cell SUPPORTS (or is ROBUSTNESS
for) one pattern and CONTRASTS another. Stability (rule fixed before results, as on 2026-12-20): adjusted Rand index (Hubert & Arabie 1985)
between the families of 2026-12-20 (inputs/from_2026-12-20/L20261220-08_families.csv) and today's, over the patterns in both. Input: the
lab's meta-matrix through 2026-12-27, read unchanged from inputs/from_2026-12-27/L20261227-10_meta_matrix.csv. Today's cells (2026-12-28)
are not included. Scope: the lab's own evidence — no new number about decision-makers (R12 for any interpretation).
Writes outputs/L20261228-08_edges.csv, _families.csv, _tensions.csv, _moves.csv, _network.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-28/scripts/L08_lm25_families_eight_runs_on.py
"""
import sys
from collections import Counter
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import networkx as nx  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from networkx.algorithms.community import greedy_modularity_communities, modularity  # noqa: E402

OID = "L20261228-08"
INP = "exploration/lab/runs/2026-12-28/inputs/from_2026-12-27/"
PREV = "exploration/lab/runs/2026-12-28/inputs/from_2026-12-20/L20261220-08_families.csv"
DRAWS = 200
SEED = 20261228
POS = {"SUPPORTS", "ROBUSTNESS"}


def coupled(inc):
    """inc: dict pattern -> set(outputs). Weighted coupling graph."""
    G = nx.Graph()
    G.add_nodes_from(inc)
    for a, b in combinations(sorted(inc), 2):
        w = len(inc[a] & inc[b])
        if w:
            G.add_edge(a, b, weight=w)
    return G


def best_q(G):
    if G.number_of_edges() == 0:
        return 0.0, []
    comms = greedy_modularity_communities(G, weight="weight")
    return float(modularity(G, comms, weight="weight")), comms


def main():
    M = lc.rd(INP + "L20261227-10_meta_matrix.csv")
    P = lc.rd(INP + "patterns.csv").set_index("pattern_id")
    M = M[M.role != "WITHDRAWN"]
    inc = {p: set(g.output_id) for p, g in M.groupby("pattern_id")}
    G = coupled(inc)
    q_obs, comms = best_q(G)
    comms = sorted([sorted(c) for c in comms], key=lambda c: (-len(c), c[0]))
    fam = {p: i + 1 for i, c in enumerate(comms) for p in c}
    rng = np.random.default_rng(SEED)
    keys = sorted(inc)
    nullq = np.empty(DRAWS)
    for t in range(DRAWS):
        rr = lc.curveball([inc[k] for k in keys], rng, swaps=5 * len(keys))
        nullq[t] = best_q(coupled(dict(zip(keys, rr))))[0]
    p95 = float(np.quantile(nullq, 0.95))
    pq = (1 + int((nullq >= q_obs - 1e-12).sum())) / (DRAWS + 1)
    # edges and tensions
    E = pd.DataFrame([{"pattern_a": a, "pattern_b": b, "shared_outputs": d["weight"], "family_a": fam.get(a, 0), "family_b": fam.get(b, 0)} for a, b, d in G.edges(data=True)])
    E = E.sort_values(["shared_outputs", "pattern_a", "pattern_b"], ascending=[False, True, True]).reset_index(drop=True)
    lc.write_csv(E, f"{OID}_edges.csv")
    tens = []
    for o, g in M.groupby("output_id"):
        pos = sorted(set(g[g.role.isin(POS)].pattern_id))
        neg = sorted(set(g[g.role == "CONTRASTS"].pattern_id))
        for a in pos:
            for b in neg:
                if a != b:
                    tens.append({"output_id": o, "supports_or_robust": a, "contrasts": b, "family_supported": fam.get(a, 0), "family_contrasted": fam.get(b, 0),
                                 "same_family": fam.get(a, 0) == fam.get(b, 0), "run": g.run.iloc[0]})
    T = pd.DataFrame(tens).sort_values(["supports_or_robust", "contrasts", "output_id"]).reset_index(drop=True)
    lc.write_csv(T, f"{OID}_tensions.csv")
    btw = nx.betweenness_centrality(G, weight=lambda u, v, d: 1.0 / d["weight"], normalized=True)
    F = []
    for i, c in enumerate(comms):
        st = Counter(P.loc[p, "status"] for p in c if p in P.index)
        ops = Counter(op.strip() for p in c for op in "; ".join(M[M.pattern_id == p].operation).split(";") if op.strip())
        qs = Counter(q.strip() for p in c for q in "; ".join(M[(M.pattern_id == p) & M.role.isin(["SUPPORTS"])].questions).split(";") if q.strip())
        F.append({"family": i + 1, "patterns": len(c), "members": "; ".join(c), "emerging": st.get("emerging", 0), "candidate": st.get("candidate", 0),
                  "bridge_member": max(c, key=lambda p: (btw.get(p, 0), p)), "outputs": len(set().union(*[inc[p] for p in c])),
                  "top_operations": "; ".join(f"{k} {v}" for k, v in ops.most_common(3)), "top_questions": "; ".join(f"{k} {v}" for k, v in qs.most_common(5)),
                  "statements_INFERRED": " | ".join(f"{p}: {lc.short(P.loc[p, 'statement_INFERRED'], 90)}" for p in c if p in P.index)})
    Fd = pd.DataFrame(F)
    lc.write_csv(Fd, f"{OID}_families.csv")
    iso = [p for p in G.nodes if G.degree(p) == 0]
    topb = sorted(btw.items(), key=lambda x: (-x[1], x[0]))[:5]
    cross_t = T[~T.same_family] if len(T) else T
    pair_t = T.groupby(["supports_or_robust", "contrasts"]).output_id.nunique().sort_values(ascending=False) if len(T) else pd.Series(dtype=int)
    prev = lc.rd(PREV)
    yfam = {p.strip(): int(r.family) for r in prev.itertuples() for p in r.members.split(";")}
    both = sorted(set(yfam) & set(fam))
    stab = lc.ari([yfam[p] for p in both], [fam[p] for p in both])
    # moves: for each pattern present both days, the family today and the families yesterday of its new companions
    mv = []
    for p in both:
        mates_now = {q for q in both if fam[q] == fam[p] and q != p}
        mates_then = {q for q in both if yfam[q] == yfam[p] and q != p}
        jac = len(mates_now & mates_then) / len(mates_now | mates_then) if (mates_now | mates_then) else 1.0
        mv.append({"pattern_id": p, "family_2026_12_20": yfam[p], "family_today": fam[p], "companions_kept_jaccard": round(jac, 4),
                   "joined_by": "; ".join(sorted(mates_now - mates_then)), "left": "; ".join(sorted(mates_then - mates_now))})
    MV = pd.DataFrame(mv).sort_values(["companions_kept_jaccard", "pattern_id"]).reset_index(drop=True)
    lc.write_csv(MV, f"{OID}_moves.csv")
    newp = sorted(set(fam) - set(yfam))
    lc.write_summary(OID, [
        ["stability_ari", round(stab, 4), f"adjusted Rand index between the families of 2026-12-20 and today's, over {len(both)} patterns present both days"],
        ["moved", int((MV.companions_kept_jaccard < 0.5).sum()), "patterns that kept fewer than half their family companions: " + "; ".join(f"{r.pattern_id} ({r.family_2026_12_20}→{r.family_today})" for r in MV[MV.companions_kept_jaccard < 0.5].itertuples())],
        ["new_patterns_placed", len(newp), "; ".join(f"{p} → family {fam[p]}" for p in newp) or "none"],
        ["patterns", G.number_of_nodes(), f"readings with at least one evidence cell through 2026-12-27 (withdrawn cells left out); coupled pairs {G.number_of_edges()}; isolated {len(iso)}"
         + (f" ({'; '.join(iso)})" if iso else "")],
        ["modularity", round(q_obs, 4), f"greedy modularity; curveball null ({DRAWS} draws) median {float(np.median(nullq)):.4f}; 95th pct {p95:.4f}; observed exceeds it: {q_obs > p95}; p {pq:.4f} (descriptive)"],
        ["structure_beyond_null", bool(q_obs > p95), "rule fixed before results"],
        ["families", len(comms), "; ".join(f"{r.family}: {r.patterns} ({r.emerging} emerging)" for r in Fd.itertuples())],
        ["family_members", " | ".join(f"{r.family}: {r.members}" for r in Fd.itertuples()), "members of each family"],
        ["bridges", "; ".join(f"{p} {b:.3f}" for p, b in topb), "highest betweenness (normalised)"],
        ["heaviest_couplings", "; ".join(f"{r.pattern_a}–{r.pattern_b} {r.shared_outputs}" for r in E.head(6).itertuples()), "shared outputs"],
        ["tensions", len(T), f"output × (supported, contrasted) pairs; across families {len(cross_t)}; distinct pattern pairs {len(pair_t)}"],
        ["tension_pairs_top", "; ".join(f"{a} vs {b} ({k})" for (a, b), k in pair_t.head(8).items()), "supported vs contrasted by the same output (number of outputs)"],
    ])

    # ---- visual: group-in-a-box layout — each family on its own small circle, family centres on a large circle, singletons in a row;
    #      node shape by status, pattern id printed on every node, family number at each centre (not colour alone)
    lc.setup_plot()
    multi = [c for c in comms if len(c) > 1]
    single = [c[0] for c in comms if len(c) == 1]
    pos = {}
    for i, c in enumerate(multi):
        ang = 2 * np.pi * i / len(multi) + np.pi / 2
        cx, cy = 1.55 * np.cos(ang), 1.55 * np.sin(ang)
        r = max(0.22, 0.12 + 0.02 * len(c))
        for j, p in enumerate(c):
            t = 2 * np.pi * j / len(c)
            pos[p] = (cx + r * np.cos(t), cy + r * np.sin(t))
        pos[f"_c{i + 1}"] = (cx, cy)
    for j, p in enumerate(single):
        pos[p] = (-0.9 + 1.8 * j / max(1, len(single) - 1), -2.45)
    fig, ax = plt.subplots(figsize=(15, 15))
    for a_, b_, d in G.edges(data=True):
        xa, ya = pos[a_]
        xb, yb = pos[b_]
        same = fam.get(a_) == fam.get(b_)
        ax.plot([xa, xb], [ya, yb], color=lc.MUTED if same else lc.GRID, lw=0.4 + 0.5 * min(d["weight"], 8), alpha=0.9 if same else 0.6, zorder=1,
                ls="-" if same else ":")
    shp = {"emerging": "s", "candidate": "o", "withdrawn": "X"}
    palette = [lc.C1, lc.C2, lc.C3, lc.C4, lc.C5, lc.C6, "#999999", "#444444", "#bbbbbb", "#777777", "#dddddd"]
    for p in G.nodes:
        st = P.loc[p, "status"] if p in P.index else "candidate"
        f = fam.get(p, 0)
        ax.scatter(*pos[p], marker=shp.get(st, "o"), s=230 if st == "emerging" else 150, facecolor=palette[(f - 1) % len(palette)], edgecolor=lc.INK, lw=0.8, zorder=3)
        ax.text(pos[p][0], pos[p][1] - 0.055, p, ha="center", va="top", fontsize=7.2, zorder=4)
    for i, c in enumerate(multi):
        x = Fd[Fd.family == i + 1].iloc[0]
        cx, cy = pos[f"_c{i + 1}"]
        ax.text(cx, cy, f"family {i + 1}", ha="center", va="center", fontsize=10, fontweight="bold", zorder=5)
        ax.text(cx, cy - 0.06, f"{x.patterns} readings · {x.emerging} emerging", ha="center", va="center", fontsize=7.6, color=lc.MUTED, zorder=5)
        ax.text(cx, cy - 0.11, lc.short(x.top_questions, 34), ha="center", va="center", fontsize=6.8, color=lc.MUTED, zorder=5)
    ax.text(0, -2.25, "single readings (no shared outputs, or a family of one): " + ", ".join(single), ha="center", fontsize=8, color=lc.MUTED)
    for k, v in shp.items():
        ax.scatter([], [], marker=v, s=80, facecolor="white", edgecolor=lc.INK, label=k)
    ax.plot([], [], color=lc.MUTED, lw=1.5, label="shared outputs inside a family")
    ax.plot([], [], color=lc.GRID, lw=1.5, ls=":", label="shared outputs across families")
    ax.legend(fontsize=8, frameon=False, loc="upper left", title="shape = pattern status", title_fontsize=8)
    ax.set_xlim(-2.15, 2.15)
    ax.set_ylim(-2.6, 2.15)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(f"How the lab's {G.number_of_nodes()} readings hang together: coupled by shared evidence outputs, {len(multi)} families of two or more "
                 f"(modularity {q_obs:.2f}; fixed-margins null 95th pct {p95:.2f})", loc="left", fontsize=10.6)
    lc.footer(fig, f"{OID} · bibliographic coupling (Kessler 1963) · greedy modularity communities (Clauset, Newman & Moore 2004) · curveball null keeping each pattern's and each "
                   f"output's number of cells (Strona et al. 2014; {DRAWS} seeded draws) — method candidate LM25 · lab evidence through 2026-12-27 (re-read eight runs after 2026-12-20) · pattern id on every node, family "
                   "number at every centre, not colour alone · a reading about the lab's evidence, not about decision-makers", y=0.03)
    lc.save(fig, f"{OID}_network.svg")
    print(Fd[["family", "patterns", "emerging", "members", "top_questions"]].to_string())
    print(pair_t.head(15))


if __name__ == "__main__":
    main()
