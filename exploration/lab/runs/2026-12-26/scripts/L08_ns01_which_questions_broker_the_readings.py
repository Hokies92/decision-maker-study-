#!/usr/bin/env python3
"""L20261226-08 — NS01 thread network centrality, on the lab's own readings: which questions broker the lab's readings — are they the
questions the designer made central, and is any question a broker beyond what its number of readings alone would give?

Question (holistic; rotation: the same centrality measure from the designer's vantage and from the lab's; cross-run). NS01 last read the
lab's readings on 2026-12-17 (L20261217-07). Nine runs on, a reading network built from every pattern's evidence can show which questions
hold the lab's picture of the customer together — and whether those are the questions the instrument's design put at the centre.
Networks (nodes = question threads Q1–Q25):
  DESIGN        the instrument's structural links (04_analytics_library/outputs/T06/thread_network_questions.graphml; screener nodes dropped).
  READINGS-THEN every SUPPORTS or ROBUSTNESS cell first produced up to 2026-12-17.
  READINGS-NOW  every SUPPORTS or ROBUSTNESS cell up to 2026-12-25 (inputs/from_2026-12-25/L20261225-10_meta_matrix.csv, earlier cells
                carried there unchanged). Two questions are linked when the same pattern rests on both; weight = number of patterns. Cells
                spanning eight or more questions (e.g. 'Q2–Q20') or naming none are left out (as on 2026-12-11, -17, -25).
Method (fixed before results): NS01 (Freeman 1977; Brandes 2001; networkx), engine combination NS01:THREAD-GRAPH (valid.csv): weighted
degree (strength) and betweenness (shortest paths on distance = 1 / weight), per network. Agreement between networks: Spearman rank
correlation of each centrality over the questions present in both. Brokers beyond degree: the pattern × question incidence of READINGS-NOW
is randomised with fixed margins (curveball; every pattern keeps its number of questions, every question its number of patterns; 999
draws, 20 × incidences swaps each, seed 20261226); for each question, one-sided p for betweenness at least as large as observed; BH across
questions. The written questions enter as one block ('Q21–Q25' or 'Q22–Q25') in most cells, so they link each other by construction.
The READINGS networks are built from INFERRED pattern statements and evidence cells; no survey value is used; no respondent is given a
role level or stakeholder type. The study date is not used.
Writes outputs/L20261226-08_centrality.csv, _nodes_null.csv, _brokers.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-26/scripts/L08_ns01_which_questions_broker_the_readings.py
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

OID = "L20261226-08"
SEED = 20261226
DRAWS = 999
META = "exploration/lab/runs/2026-12-26/inputs/from_2026-12-25/L20261225-10_meta_matrix.csv"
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


def incidence(M):
    pat_q = {}
    used = dropped = 0
    for r in M.itertuples():
        qs = parse_questions(r.questions)
        if len(qs) >= 8 or not qs:
            dropped += 1
            continue
        used += 1
        pat_q.setdefault(r.pattern_id, set()).update(f"Q{q}" for q in qs)
    return pat_q, used, dropped


def graph(pat_q):
    R = nx.Graph()
    for qs in pat_q.values():
        R.add_nodes_from(qs)
        for a, b in combinations(sorted(qs, key=QORD), 2):
            R.add_edge(a, b, weight=R[a][b]["weight"] + 1 if R.has_edge(a, b) else 1.0)
    return R


def central(G):
    H = G.copy()
    for u, v, d in H.edges(data=True):
        d["dist"] = 1.0 / d["weight"]
    bt = nx.betweenness_centrality(H, weight="dist", normalized=True)
    st = dict(G.degree(weight="weight"))
    return st, bt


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
    then = M[M.run.map(lambda r: not (r[:2] == "20" and r > "2026-12-17"))]
    pq0, u0, d0 = incidence(then)
    pq1, u1, d1 = incidence(M)
    nets = {"DESIGN": D, "READINGS-THEN": graph(pq0), "READINGS-NOW": graph(pq1)}
    cen = {k: central(G) for k, G in nets.items()}
    qs = sorted(set().union(*[set(G.nodes) for G in nets.values()]), key=QORD)
    rows = []
    for q in qs:
        r = {"question": q, "gate": GATE[QORD(q)]}
        for k in nets:
            st, bt = cen[k]
            r[f"{k}_strength"] = round(float(st.get(q, np.nan)), 4) if q in st else ""
            r[f"{k}_betweenness"] = round(float(bt.get(q, np.nan)), 4) if q in bt else ""
        rows.append(r)
    C = pd.DataFrame(rows)
    lc.write_csv(C, f"{OID}_centrality.csv")

    def rho(a, b, measure):
        common = [q for q in qs if q in nets[a] and q in nets[b]]
        x = [cen[a][0 if measure == "strength" else 1][q] for q in common]
        y = [cen[b][0 if measure == "strength" else 1][q] for q in common]
        r_, p_ = spearmanr(x, y)
        return float(r_), float(p_), len(common)
    agree = {(a, b, m): rho(a, b, m) for a, b in [("DESIGN", "READINGS-NOW"), ("DESIGN", "READINGS-THEN"), ("READINGS-THEN", "READINGS-NOW")] for m in ("strength", "betweenness")}
    # ---- null: curveball on the READINGS-NOW pattern × question incidence
    rng = np.random.default_rng(SEED)
    pats = sorted(pq1)
    rows_sets = [pq1[p] for p in pats]
    swaps = 20 * sum(len(s) for s in rows_sets)
    obs_st, obs_bt = cen["READINGS-NOW"]
    nodes = sorted(obs_bt, key=QORD)
    nb = {q: [] for q in nodes}
    cur = [set(s) for s in rows_sets]
    for t in range(DRAWS):
        cur = lc.curveball(cur, rng, swaps if t == 0 else swaps // 4)
        G = graph({i: s for i, s in enumerate(cur)})
        _, bt = central(G)
        for q in nodes:
            nb[q].append(bt.get(q, 0.0))
    N = pd.DataFrame([{"question": q, "gate": GATE[QORD(q)], "patterns": sum(q in s for s in rows_sets), "strength": round(float(obs_st[q]), 4),
                       "betweenness": round(float(obs_bt[q]), 4), "null_mean": round(float(np.mean(nb[q])), 4), "null_hi95": round(float(np.quantile(nb[q], 0.95)), 4),
                       "p_more": round(float((1 + sum(v >= obs_bt[q] - 1e-12 for v in nb[q])) / (DRAWS + 1)), 4)} for q in nodes])
    N["p_bh"] = np.round(lc.bh(N.p_more.values), 4)
    lc.write_csv(N, f"{OID}_nodes_null.csv")
    top = N.sort_values(["betweenness", "question"], ascending=[False, True])
    dtop = sorted(cen["DESIGN"][1].items(), key=lambda kv: (-kv[1], QORD(kv[0])))[:5]
    stop = N.sort_values(["strength", "question"], ascending=[False, True])
    lc.write_summary(OID, [
        ["networks", "; ".join(f"{k} {G.number_of_nodes()} nodes, {G.number_of_edges()} edges" for k, G in nets.items()),
         f"readings cells used: then {u0} (dropped {d0}), now {u1} (dropped {d1}); patterns: then {len(pq0)}, now {len(pq1)}"],
        ["brokers_now", "; ".join(f"{r.question} {r.betweenness:.3f} (null {r.null_mean:.3f}; p {r.p_more:.3f})" for r in top.head(5).itertuples()), "betweenness, READINGS-NOW, against the curveball null"],
        ["brokers_design", "; ".join(f"{q} {v:.3f}" for q, v in dtop), "betweenness, DESIGN"],
        ["hubs_now", "; ".join(f"{r.question} {r.strength:.0f}" for r in stop.head(5).itertuples()), "weighted degree (patterns × links), READINGS-NOW"],
        ["beyond_degree", int((N.p_bh < 0.05).sum()), "; ".join(f"{r.question} p_BH {r.p_bh:.3f}" for r in N[N.p_bh < 0.05].itertuples()) or "none"],
        ["p_below_05", int((N.p_more < 0.05).sum()), "; ".join(f"{r.question} {r.p_more:.3f}" for r in N[N.p_more < 0.05].itertuples()) or "none"],
        ["design_vs_now", "; ".join(f"{m} rho {agree[('DESIGN', 'READINGS-NOW', m)][0]:+.2f} (p {agree[('DESIGN', 'READINGS-NOW', m)][1]:.3f}, {agree[('DESIGN', 'READINGS-NOW', m)][2]} questions)" for m in ("strength", "betweenness")), "Spearman over shared questions"],
        ["design_vs_then", "; ".join(f"{m} rho {agree[('DESIGN', 'READINGS-THEN', m)][0]:+.2f} (p {agree[('DESIGN', 'READINGS-THEN', m)][1]:.3f})" for m in ("strength", "betweenness")), "Spearman over shared questions"],
        ["then_vs_now", "; ".join(f"{m} rho {agree[('READINGS-THEN', 'READINGS-NOW', m)][0]:+.2f} (p {agree[('READINGS-THEN', 'READINGS-NOW', m)][1]:.3f})" for m in ("strength", "betweenness")), "Spearman over shared questions"],
        ["by_gate_betweenness", "; ".join(f"{g} {v:.3f}" for g, v in N.groupby("gate").betweenness.sum().sort_values(ascending=False).items()), "sum of betweenness by gate, READINGS-NOW"],
    ])

    # ---- visual: (left) betweenness: designer vs lab now, per question (two markers); (right) observed betweenness vs null band, READINGS-NOW
    lc.setup_plot()
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(16, 8.4), gridspec_kw={"width_ratios": [1, 1]})
    y = np.arange(len(qs))
    for yi, q in zip(y, qs):
        d = cen["DESIGN"][1].get(q)
        n = cen["READINGS-NOW"][1].get(q)
        t = cen["READINGS-THEN"][1].get(q)
        if d is not None:
            ax.scatter(d, yi, marker="s", s=40, facecolor="white", edgecolor=lc.INK, zorder=3)
        if t is not None:
            ax.scatter(t, yi, marker="^", s=34, facecolor=lc.C6, edgecolor=lc.INK, zorder=3)
        if n is not None:
            ax.scatter(n, yi, marker="D", s=44, facecolor=lc.C2, edgecolor=lc.INK, zorder=4)
        vals = [v for v in (d, n, t) if v is not None]
        if vals:
            ax.plot([min(vals), max(vals)], [yi, yi], color=lc.GRID, lw=1, zorder=1)
    ax.set_yticks(y)
    ax.set_yticklabels([f"{q} ({GATE[QORD(q)]})" for q in qs], fontsize=7.8)
    ax.set_ylim(len(qs) - 0.4, -0.6)
    ax.set_xlabel("betweenness (normalised)")
    hd = [plt.Line2D([], [], marker="s", ls="", markerfacecolor="white", markeredgecolor=lc.INK, label="designer's links"),
          plt.Line2D([], [], marker="^", ls="", markerfacecolor=lc.C6, markeredgecolor=lc.INK, label="lab's readings to 2026-12-17"),
          plt.Line2D([], [], marker="D", ls="", markerfacecolor=lc.C2, markeredgecolor=lc.INK, label="lab's readings to 2026-12-25")]
    ax.legend(handles=hd, fontsize=7.6, frameon=False, loc="lower right")
    r_ = agree[("DESIGN", "READINGS-NOW", "betweenness")]
    ax.set_title(f"Which questions sit between the others? Designer vs the lab (Spearman {r_[0]:+.2f}, p {r_[1]:.2f})", loc="left", fontsize=9)
    nn = N.sort_values(["betweenness", "question"], ascending=[True, True]).reset_index(drop=True)
    for i, r in nn.iterrows():
        bx.plot([0, r.null_hi95], [i, i], color=lc.GRID, lw=7, solid_capstyle="butt")
        bx.scatter(r.null_mean, i, marker="|", s=120, color=lc.INK)
        bx.scatter(r.betweenness, i, marker="D", s=44, color=lc.C2 if r.p_bh < 0.05 else "white", edgecolor=lc.INK, zorder=3)
        bx.text(max(r.betweenness, r.null_hi95) + 0.004, i, f"{r.question} ({r.gate}, {r.patterns} patterns) p {r.p_more:.3f}", va="center", fontsize=7)
    bx.set_yticks([])
    bx.set_xlabel("betweenness in the lab's readings (◆ filled: beyond BH against the fixed-margins null)")
    bx.set_xlim(0, max(nn.betweenness.max(), nn.null_hi95.max()) * 1.5)
    bx.set_title("Broker beyond its number of readings? (band: up to the 95th percentile of 999 curveball draws)", loc="left", fontsize=9)
    fig.suptitle("Which questions hold the lab's picture of the customer together?", x=0.01, ha="left", fontsize=12)
    fig.tight_layout(rect=(0, 0.05, 1, 0.95))
    lc.footer(fig, f"{OID} · NS01 centrality (Freeman 1977; Brandes 2001) on the designer's links and on the lab's readings (patterns' evidence cells, INFERRED) · curveball null with fixed margins "
              "(Strona et al. 2014), 999 draws, BH · cells spanning 8+ questions left out · the written block links itself by construction · no survey value used", y=0.02)
    lc.save(fig, f"{OID}_brokers.svg")
    print(open(lc.OUT / f"{OID}_summary.csv").read())


if __name__ == "__main__":
    main()
