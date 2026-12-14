#!/usr/bin/env python3
"""L20261213-08 — LM09 Two-mode (affiliation) network of the lab's own evidence: patterns × source questions, ten runs in. Which
questions does the lab's evidence rest on, which questions are joined by the same patterns, and do those joins follow the gates the
questionnaire was built on (Target → Case) or cross them (PT34)? And which questions has no pattern reached — the lab's blind spots?

Method: LM09 (method candidate; Borgatti & Everett 1997; Breiger 1974), used here on the meta-matrix (patterns × outputs × questions)
of 2026-12-12, read unchanged from inputs/from_2026-12-12/L20261212-10_meta_matrix.csv. A tie pattern–question = at least one SUPPORTS or
ROBUSTNESS cell of that pattern naming that question; cells naming the whole instrument ('Q1–Q19 (17 questions)', 'Q2–Q20', …) are
counted separately and left out of the ties (they name no question in particular); written ranges (Q21–Q25) are expanded.
Projection onto questions: weight = number of patterns two questions share. Statistic stated before results: share of projected weight
between questions of the same gate (Baseline Q1–Q2, Access Q3–Q7, Agree Q8–Q11, Vision Q12–Q17, Case Q18–Q20, written Q21–Q25), against
a null that rewires the two-mode ties keeping every pattern's and every question's number of ties (curveball algorithm, Strona et al.
2014; 999 seeded draws). Communities on the projection: greedy modularity (Clauset, Newman & Moore 2004), deterministic.
Today's cells are not in this network (they are added by L20261213-10 afterwards). Patterns are INFERRED readings, not findings.
Writes outputs/L20261213-08_ties.csv, _questions.csv, _network.svg, _summary.csv.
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

OID = "L20261213-08"
META = "exploration/lab/runs/2026-12-13/inputs/from_2026-12-12/L20261212-10_meta_matrix.csv"
DRAWS = 999
GATE = {**{f"Q{i}": "Baseline" for i in (1, 2)}, **{f"Q{i}": "Access" for i in range(3, 8)}, **{f"Q{i}": "Agree" for i in range(8, 12)},
        **{f"Q{i}": "Vision" for i in range(12, 18)}, **{f"Q{i}": "Case" for i in range(18, 21)}, **{f"Q{i}": "Written" for i in range(21, 26)}}
GORDER = ["Baseline", "Access", "Agree", "Vision", "Case", "Written"]
WIDE = re.compile(r"^Q(\d+)–Q(\d+)")


def parse(qs):
    out, wide = set(), 0
    for part in qs.split(";"):
        p = part.strip()
        m = WIDE.match(p)
        if m:
            a, b = int(m.group(1)), int(m.group(2))
            if a >= 21:
                out |= {f"Q{i}" for i in range(a, b + 1)}
            else:
                wide += 1
            continue
        if p.startswith("Q21 vs"):
            out |= {f"Q{i}" for i in range(21, 26)}
            continue
        m = re.match(r"^Q(\d+)", p)
        if m:
            out.add(f"Q{int(m.group(1))}")
    return out, wide


def within_share(B, qs, structured_only=False):
    """B = patterns × questions 0/1. Share of projected weight (questions sharing patterns) within the same gate; optionally among Q1–Q20 only."""
    if structured_only:
        keep = [k for k, q in enumerate(qs) if GATE[q] != "Written"]
        B, qs = B[:, keep], [qs[k] for k in keep]
    W = B.T @ B
    np.fill_diagonal(W, 0)
    g = np.array([GATE[q] for q in qs])
    same = g[:, None] == g[None, :]
    tot = W.sum()
    return float(W[same].sum() / tot) if tot else float("nan")


def curveball(B, rng, swaps):
    rows = [set(np.flatnonzero(r)) for r in B]
    n = len(rows)
    for _ in range(swaps):
        i, j = rng.choice(n, 2, replace=False)
        common = rows[i] & rows[j]
        a, b = rows[i] - rows[j], rows[j] - rows[i]
        pool = sorted(a | b)
        if not pool:
            continue
        rng.shuffle(pool)
        k = len(a)
        rows[i] = common | set(pool[:k])
        rows[j] = common | set(pool[k:])
    M = np.zeros_like(B)
    for i, r in enumerate(rows):
        M[i, list(r)] = 1
    return M


def main():
    m = lc.rd(META)
    ev = m[m.role.isin(["SUPPORTS", "ROBUSTNESS"])]
    ties, wide_cells = [], 0
    for r in ev.itertuples():
        qs, w = parse(r.questions)
        wide_cells += w > 0
        for q in sorted(qs):
            ties.append({"pattern_id": r.pattern_id, "question": q, "gate": GATE[q], "output_id": r.output_id, "role": r.role})
    T = pd.DataFrame(ties).sort_values(["pattern_id", "question", "output_id"]).reset_index(drop=True)
    lc.write_csv(T, f"{OID}_ties.csv")
    pats = sorted(T.pattern_id.unique())
    qs = [f"Q{i}" for i in range(1, 26)]
    B = np.zeros((len(pats), len(qs)), dtype=int)
    for r in T[["pattern_id", "question"]].drop_duplicates().itertuples():
        B[pats.index(r.pattern_id), qs.index(r.question)] = 1
    obs = within_share(B, qs)
    rng = np.random.default_rng(20261213)
    null = np.array([within_share(curveball(B, rng, 5 * len(pats)), qs) for _ in range(DRAWS)])
    p_low = float((np.sum(null <= obs + 1e-12) + 1) / (DRAWS + 1))
    p_high = float((np.sum(null >= obs - 1e-12) + 1) / (DRAWS + 1))
    obs_s = within_share(B, qs, True)
    rng_s = np.random.default_rng(20261214)
    null_s = np.array([within_share(curveball(B, rng_s, 5 * len(pats)), qs, True) for _ in range(DRAWS)])
    p_high_s = float((np.sum(null_s >= obs_s - 1e-12) + 1) / (DRAWS + 1))
    p_low_s = float((np.sum(null_s <= obs_s + 1e-12) + 1) / (DRAWS + 1))
    wrt = [k for k, q in enumerate(qs) if GATE[q] == "Written"]
    mixed = int(((B[:, wrt].sum(1) > 0) & (np.delete(B, wrt, axis=1).sum(1) > 0)).sum())
    W = B.T @ B
    np.fill_diagonal(W, 0)
    G = nx.Graph()
    G.add_nodes_from(qs)
    for i in range(len(qs)):
        for j in range(i + 1, len(qs)):
            if W[i, j]:
                G.add_edge(qs[i], qs[j], weight=int(W[i, j]))
    comms = sorted([sorted(c, key=lambda x: int(x[1:])) for c in nx.algorithms.community.greedy_modularity_communities(G, weight="weight") if len(c) > 1],
                   key=lambda c: int(c[0][1:]))
    cid = {q: k + 1 for k, c in enumerate(comms) for q in c}
    btw = nx.betweenness_centrality(G, weight=None, normalized=True)
    Qd = pd.DataFrame({"question": qs, "gate": [GATE[q] for q in qs], "patterns": B.sum(0), "weighted_degree": W.sum(1),
                       "neighbours": [G.degree(q) for q in qs], "betweenness": [round(btw[q], 4) for q in qs], "community": [cid.get(q, 0) for q in qs]})
    lc.write_csv(Qd, f"{OID}_questions.csv")
    isl = Qd[Qd.patterns == 0].question.tolist()
    cross = [c for c in comms if len({GATE[q] for q in c}) > 1]
    lc.write_summary(OID, [
        ["patterns_in_network", len(pats), f"patterns with at least one SUPPORTS or ROBUSTNESS cell naming a question (of {m.pattern_id.nunique()})"],
        ["ties", int(B.sum()), f"pattern–question ties from {len(ev)} evidence cells; {wide_cells} cells name the whole instrument and give no tie"],
        ["within_gate_share", round(obs, 4), f"share of projected weight between questions of the same gate; null median {np.median(null):.4f} "
                                             f"(95% {np.quantile(null, 0.025):.4f} to {np.quantile(null, 0.975):.4f}); p(lower) {p_low:.4f}; p(higher) {p_high:.4f}"],
        ["within_gate_share_structured", round(obs_s, 4), f"same, among Q1–Q20 only (written questions removed); null median {np.median(null_s):.4f} "
                                                         f"(95% {np.quantile(null_s, 0.025):.4f} to {np.quantile(null_s, 0.975):.4f}); p(lower) {p_low_s:.4f}; p(higher) {p_high_s:.4f}"],
        ["patterns_tying_written_and_structured", f"{mixed} of {len(pats)}", "patterns with evidence ties to both a written question (Q21–Q25) and a structured one"],
        ["questions_most_patterns", "; ".join(f"{r.question} ({r.gate}) {r.patterns}" for r in Qd.nlargest(6, "patterns").itertuples()), "patterns tied to each question"],
        ["questions_highest_betweenness", "; ".join(f"{r.question} {r.betweenness:.3f}" for r in Qd.nlargest(4, "betweenness").itertuples()), "bridges between groups of questions"],
        ["islands", f"{len(isl)} of 25", "; ".join(isl) or "none"],
        ["communities", len(comms), " | ".join(f"C{k + 1}: " + ", ".join(f"{q} ({GATE[q][:3]})" for q in c) for k, c in enumerate(comms))],
        ["communities_crossing_gates", f"{len(cross)} of {len(comms)}", "communities whose questions come from more than one gate"],
        ["by_gate_patterns", "; ".join(f"{g} {int(Qd[Qd.gate == g].patterns.sum())}" for g in GORDER), "pattern ties per gate (sum over its questions)"],
    ])

    lc.setup_plot()
    fig, axes = plt.subplots(1, 2, figsize=(15.5, 7.5), gridspec_kw={"width_ratios": [3, 2]})
    ax = axes[0]
    xpos = {g: k for k, g in enumerate(GORDER)}
    pos = {}
    for g in GORDER:
        members = [q for q in qs if GATE[q] == g]
        for k, q in enumerate(members):
            pos[q] = (xpos[g] + (0.18 if k % 2 else -0.18), -k * 1.0)
    for u, v, d in G.edges(data=True):
        same = GATE[u] == GATE[v]
        ax.plot([pos[u][0], pos[v][0]], [pos[u][1], pos[v][1]], color=lc.C1 if same else lc.MUTED, lw=0.4 + 0.6 * d["weight"],
                ls="-" if same else (0, (4, 2)), alpha=0.75, zorder=1)
    mk = ["o", "s", "^", "D", "v", "P", "X", "h"]
    for q in qs:
        r = Qd[Qd.question == q].iloc[0]
        ax.scatter(*pos[q], s=60 + 40 * r.patterns, marker=mk[(r.community - 1) % len(mk)] if r.community else "X",
                   facecolor="white" if r.patterns == 0 else lc.C5, edgecolor=lc.INK, lw=0.9, zorder=3)
        ax.text(pos[q][0], pos[q][1] - 0.42, f"{q} ({r.patterns})", ha="center", va="top", fontsize=7.5)
    for g in GORDER:
        ax.text(xpos[g], 1.0, g, ha="center", fontsize=9, fontweight="bold")
    ax.set_xlim(-0.6, len(GORDER) - 0.4)
    ax.set_ylim(-7, 1.6)
    ax.axis("off")
    ax.set_title("Questions joined by shared patterns (solid blue = same gate; dashed grey = across gates; width = patterns shared;\nmarker = community; "
                 "size and (n) = patterns tied; X = no pattern shared with another question)", loc="left", fontsize=9)
    ax2 = axes[1]
    ax2.hist(null, bins=30, color="white", edgecolor=lc.INK, hatch="//", label="null: all 25 questions")
    ax2.hist(null_s, bins=30, color="#dddddd", edgecolor=lc.MUTED, label="null: structured Q1–Q20 only")
    ax2.axvline(obs, color=lc.C2, lw=2.5, ls="-")
    ax2.axvline(obs_s, color=lc.C1, lw=2.5, ls="--")
    top = ax2.get_ylim()[1]
    ax2.text(obs, top * 0.92, f" observed, all\n {obs:.3f}", color=lc.INK, fontsize=8.5, ha="right")
    ax2.text(obs_s, top * 0.75, f" observed,\n structured {obs_s:.3f}", color=lc.INK, fontsize=8.5)
    ax2.legend(fontsize=7.5, frameon=False, loc="upper center")
    ax2.set_xlabel("share of projected weight within the same gate")
    ax2.set_ylabel("null draws (ties rewired, degrees kept)")
    ax2.set_title(f"Within-gate share vs {DRAWS} rewired networks", loc="left", fontsize=9)
    s = {r.metric: r.value for r in pd.read_csv(lc.OUT / f"{OID}_summary.csv", dtype=str, keep_default_na=False).itertuples()}
    fig.suptitle(f"The lab's evidence as a network of questions ({s['patterns_in_network']} patterns, {s['ties']} ties): {s['communities_crossing_gates']} communities "
                 f"cross gate lines; islands: {s['islands']}", x=0.01, ha="left", fontsize=10.5)
    lc.footer(fig, f"{OID} · LM09 two-mode network (Borgatti & Everett 1997), projected onto questions · null: curveball rewiring (Strona et al. 2014), {DRAWS} draws · "
              "communities: greedy modularity (Clauset, Newman & Moore 2004) · cells to 2026-12-12 only · patterns INFERRED · "
              f"data: outputs/{OID}_ties.csv, _questions.csv")
    lc.save(fig, f"{OID}_network.svg")


if __name__ == "__main__":
    main()
