#!/usr/bin/env python3
"""L20261218-08 — NS03 code co-occurrence network on the lexicon layer: the vendor's concepts as decision-makers join them in their own
answers — do their sentences keep to the vendor's stages (gates), or tie concepts across them?

Question. The asymmetry lexicon (01_instrument_reconstruction/asymmetry_lexicon.csv) files each concept under a stage of the vendor's
process — Target, Baseline, Access, Agree, Vision, Case, Not yes, Relationship — the way a vendor's funnel is drawn. The Phase 5 coding
tagged each written answer with the lexicon concepts it touches (layer 'lexicon'). Holistic, inverted: drawn from the decision-makers'
own answers, does the network of concepts keep to the vendor's stages, or does one answer tie together concepts the funnel keeps apart?
And what travels with the concept decision-makers write about most after 'what makes a vendor worth it' — who carries the relationship
(L25, the account manager)?

Method: NS03 code co-occurrence network (engine combination NS03:CODE:lexicon, valid.csv): nodes = lexicon concepts named in at least one
answer; an edge joins two concepts coded in the same answer (Q21–Q25 and 'please specify'), weighted by answers (Carley 1993; Borgatti,
Everett & Johnson 2013, ch. 8). Stage keeping (fixed before results): the share of edge weight that joins two concepts of the same stage,
against a null that relabels the stages across the concepts (999 seeded permutations of the stage labels, stage sizes kept) — one-sided
p for 'more same-stage weight than the relabelled network'. Ego view of L25: for every concept, answers naming both, lift over
independence and a one-sided Fisher exact test, Benjamini–Hochberg across concepts. Translation along the stages: edge weight between
every pair of stages, read from Target to Case.
Unit: the answer. Written answers only; nothing is joined to a structured share (R08). No respondent is given a role level or
stakeholder type.
Writes outputs/L20261218-08_nodes.csv, _stages.csv, _ego.csv, _network.svg, _summary.csv.
"""
import sys
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import networkx as nx  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.stats import fisher_exact  # noqa: E402

OID = "L20261218-08"
EGO = "L25"
PERMS = 999
SEED = 20261218
STAGES = ["Target", "Baseline", "Access", "Agree", "Vision", "Case", "Not yes", "Relationship"]


def main():
    valid = set(lc.rd("06_visualization/inventory/valid.csv").combo_id)
    assert "NS03:CODE:lexicon" in valid
    lex = lc.rd("01_instrument_reconstruction/asymmetry_lexicon.csv").set_index("entry_id")
    codes = lc.rd("05_open_ended/codes.csv")
    b = codes[codes.layer == "lexicon"][["answer_id", "frame", "code"]].drop_duplicates(["answer_id", "code"])
    sets = b.groupby("answer_id").code.apply(lambda s: sorted(set(s)))
    N = len(sets)
    allc = sorted(b.code.unique(), key=lambda c: int(c[1:]))
    stage = {c: lex.loc[c, "group"] for c in allc}
    freq = {c: int(sum(c in s for s in sets)) for c in allc}
    multi = int(sum(1 for s in sets if len(s) > 1))
    G = nx.Graph()
    G.add_nodes_from(allc)
    for s in sets:
        for a, c in combinations(s, 2):
            G.add_edge(a, c, weight=G[a][c]["weight"] + 1 if G.has_edge(a, c) else 1)
    E = [(a, c, d["weight"]) for a, c, d in G.edges(data=True)]
    W = sum(w for _, _, w in E)

    def same_share(lab):
        return sum(w for a, c, w in E if lab[a] == lab[c]) / W if W else float("nan")

    obs = same_share(stage)
    rng = np.random.default_rng(SEED)
    labs = [stage[c] for c in allc]
    null = np.empty(PERMS)
    for t in range(PERMS):
        perm = rng.permutation(labs)
        null[t] = same_share(dict(zip(allc, perm)))
    p = (1 + int((null >= obs - 1e-12).sum())) / (PERMS + 1)

    strength = dict(G.degree(weight="weight"))
    nodes = pd.DataFrame([{"code": c, "stage": stage[c], "concept": lex.loc[c, "concept"], "vendor_term": lex.loc[c, "vendor_term"], "answers": freq[c],
                           "strength": strength.get(c, 0), "degree": G.degree(c),
                           "same_stage_weight": sum(G[c][d]["weight"] for d in G.neighbors(c) if stage[d] == stage[c])} for c in allc])
    nodes = nodes.sort_values(["answers", "code"], ascending=[False, True])
    lc.write_csv(nodes, f"{OID}_nodes.csv")
    st = []
    for i, s1 in enumerate(STAGES):
        for s2 in STAGES[i:]:
            w = sum(wt for a, c, wt in E if {stage[a], stage[c]} == {s1, s2} and (s1 != s2 or stage[a] == stage[c] == s1))
            if w:
                st.append({"stage_a": s1, "stage_b": s2, "edge_weight": w, "share_of_weight": round(w / W, 4), "same_stage": s1 == s2})
    ST = pd.DataFrame(st).sort_values("edge_weight", ascending=False)
    lc.write_csv(ST, f"{OID}_stages.csv")
    nE = freq[EGO]
    rows = []
    for c in allc:
        if c == EGO:
            continue
        both = int(sum(1 for s in sets if EGO in s and c in s))
        exp = nE * freq[c] / N
        pf = float(fisher_exact([[both, nE - both], [freq[c] - both, N - nE - (freq[c] - both)]], alternative="greater")[1])
        rows.append({"code": c, "stage": stage[c], "concept": lex.loc[c, "concept"], "co_answers": both, "code_answers": freq[c], "expected": round(exp, 3),
                     "lift": round(both / exp, 3) if exp > 0 else float("nan"), "p_greater": float(f"{pf:.6g}")})
    EG = pd.DataFrame(rows)
    EG["p_bh"] = [float(f"{x:.6g}") for x in lc.bh(EG.p_greater)]
    EG = EG.sort_values(["co_answers", "code"], ascending=[False, True])
    lc.write_csv(EG, f"{OID}_ego.csv")
    top_edges = sorted(E, key=lambda e: (-e[2], e[0], e[1]))[:6]
    ego_tot = int(sum(1 for s in sets if EGO in s))
    ego_alone = int(sum(1 for s in sets if s == [EGO]))
    sig = EG[EG.p_bh < 0.05]
    cross = ST[~ST.same_stage].head(4)
    lc.write_summary(OID, [
        ["answers_coded", N, f"answers with at least one lexicon code; with two or more: {multi} ({multi / N:.3f})"],
        ["concepts", len(allc), f"of 28 lexicon entries named in at least one answer; edges {G.number_of_edges()}; total edge weight {W}"],
        ["by_stage_answers", "; ".join(f"{s} {sum(freq[c] for c in allc if stage[c] == s)}" for s in STAGES), "answers naming a concept of the stage (an answer may count in several)"],
        ["same_stage_share", round(obs, 4), f"share of edge weight joining two concepts of the same stage; relabelled null median {float(np.median(null)):.4f} (95th pct {float(np.quantile(null, 0.95)):.4f}); p {p:.4f}"],
        ["stage_keeping_beyond_null", bool(p < 0.05), "rule fixed before results (one-sided, 999 permutations of stage labels)"],
        ["same_stage_lower_tail", round((1 + int((null <= obs + 1e-12).sum())) / (PERMS + 1), 4),
         "share of relabelled networks with as little same-stage weight or less (other tail; reported after the first run, descriptive)"],
        ["heaviest_edges", "; ".join(f"{a} ({stage[a]}) – {c} ({stage[c]}) {w}" for a, c, w in top_edges), "answers naming both"],
        ["heaviest_stage_pairs_across", "; ".join(f"{r.stage_a}–{r.stage_b} {r.edge_weight} ({r.share_of_weight:.2f})" for r in cross.itertuples()), "edge weight between two different stages"],
        ["ego_L25", ego_tot, f"answers naming who carries the relationship (L25); naming nothing else: {ego_alone} ({ego_alone / ego_tot:.3f})"],
        ["ego_L25_with", "; ".join(f"{r.code} {r.concept[:34]} {r.co_answers} (lift {r.lift:.2f}; BH {r.p_bh:.3g})" for r in EG.head(5).itertuples()), "concepts most often named with L25"],
        ["ego_L25_beyond_chance", len(sig), "; ".join(f"{r.code} lift {r.lift:.2f}" for r in sig.itertuples()) or "none (BH < 0.05)"],
        ["top_concepts", "; ".join(f"{r.code} {r.answers}" for r in nodes.head(6).itertuples()), "answers"],
    ])

    # ---- visual: left — circle layout with concepts grouped by stage (Target → Relationship, clockwise), edge width = answers, labels;
    #               right — stage × stage edge-weight matrix with the numbers printed
    lc.setup_plot()
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(16, 8), gridspec_kw={"width_ratios": [1.25, 1]})
    order = sorted(allc, key=lambda c: (STAGES.index(stage[c]), int(c[1:])))
    ang = np.linspace(np.pi * 0.75, np.pi * 0.75 - 2 * np.pi, len(order), endpoint=False)
    pos = {c: (np.cos(a), np.sin(a)) for c, a in zip(order, ang)}
    wmax = max(w for _, _, w in E)
    for a, c, w in sorted(E, key=lambda e: e[2]):
        same = stage[a] == stage[c]
        ax.plot([pos[a][0], pos[c][0]], [pos[a][1], pos[c][1]], color=lc.C3 if same else lc.MUTED, lw=0.6 + 5 * w / wmax, ls="-" if same else (0, (4, 2)),
                alpha=0.85, zorder=1)
    for c in order:
        x, y = pos[c]
        ax.scatter([x], [y], s=40 + 3 * freq[c], color="white", edgecolor=lc.INK, lw=1, zorder=3)
        ax.text(x * 1.1, y * 1.1, f"{c} {lc.short(lex.loc[c, 'concept'], 26)} ({freq[c]})\n[{stage[c]}]", fontsize=6.8, ha="left" if x > 0.15 else ("right" if x < -0.15 else "center"), va="center")
    ax.plot([], [], color=lc.C3, lw=2, label="same stage")
    ax.plot([], [], color=lc.MUTED, lw=2, ls=(0, (4, 2)), label="across stages")
    ax.legend(loc="lower left", fontsize=7.6, frameon=False)
    ax.set_xlim(-1.9, 1.9)
    ax.set_ylim(-1.35, 1.35)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(f"Concepts joined in one answer (edge width = answers)\nsame-stage share {obs:.2f} vs relabelled null {float(np.median(null)):.2f} (p {p:.3f})",
                 loc="left", fontsize=9.6)
    present = [s for s in STAGES if any(stage[c] == s for c in allc)]
    M = np.zeros((len(present), len(present)))
    for a, c, w in E:
        i, j = present.index(stage[a]), present.index(stage[c])
        M[i, j] += w
        if i != j:
            M[j, i] += w
    ax2.imshow(M, cmap="Greys", vmin=0, vmax=M.max() * 1.4)
    for i in range(len(present)):
        for j in range(len(present)):
            if M[i, j]:
                ax2.text(j, i, f"{int(M[i, j])}", ha="center", va="center", fontsize=8.5, fontweight="bold" if i == j else "normal",
                         color="white" if M[i, j] > M.max() * 0.7 else lc.INK)
    ax2.set_xticks(range(len(present)), present, rotation=40, ha="right", fontsize=8)
    ax2.set_yticks(range(len(present)), present, fontsize=8)
    ax2.set_title("Edge weight between stages (diagonal bold = same stage)", loc="left", fontsize=9.6)
    fig.suptitle("The vendor's concepts as decision-makers join them: lexicon codes co-occurring in written answers (Q21–Q25, 'please specify')", x=0.01, ha="left", fontsize=10.6)
    lc.footer(fig, f"{OID} · NS03 code co-occurrence network, lexicon layer (Carley 1993) · stages as filed in the asymmetry lexicon · null: {PERMS} relabellings of the stages "
                   "(fixed before results) · unit: answer · written only, never set against survey shares (R08) · codes INFERRED (Phase 5)", y=0.0)
    lc.save(fig, f"{OID}_network.svg")
    print(nodes.to_string())
    print(ST.to_string())
    print(EG.head(10).to_string())


if __name__ == "__main__":
    main()
