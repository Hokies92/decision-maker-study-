#!/usr/bin/env python3
"""L20261208-08 — NS03 code co-occurrence network, by frame: when decision-makers write in the abstract, about their best, and
about their worst, which behaviours travel together in one answer — and is the abstract network organised around what the vendor
is or has, the remembered ones around how people treat the decision-maker?

Question: PT08 (candidate) reads, from vocabulary alone (keyness L20261204-06; dictionary L20261204-07), that asked in the
abstract decision-makers describe vendors in capability nouns, and recalling real relationships they describe people and conduct.
This looks from the structure of the coded answers instead: a different vantage (network), the same line (abstract ↔
remembered), and mirror (best ↔ worst).
Method: NS03 code co-occurrence network (Carley 1993; register method, valid.csv NS03:CODE:behaviour): nodes are behaviour codes,
an edge joins two codes carried by the same answer, weighted by the number of answers. One network per frame: differentiator (Q21),
best (Q22 + Q24), worst (Q23 + Q25); codable answers only. Communities by greedy modularity (Clauset, Newman & Moore 2004),
deterministic. Phase 5 codes: one coder (INFERRED), blind-checked.
Classification fixed before counting (INFERRED): 'what the vendor is or has' = product expertise, the vendor's organisation,
empowered to decide, stable, proven, fits our environment, competent people, support after the sale, price, product quality;
'how people treat me' = the other 20 behaviours (knows my business, listens, responsive, prepared, honest, puts my needs first,
insight, respect, easy, personal attention, committed, partners, helps me sell internally, quantifies value, follows through,
solves my problem, continuity, communicates, flexible, professional).
Measures per frame: answers coded, answers with two or more behaviours, nodes, edges, density; share of node strength on 'is or
has' codes; edge mix (is/has–is/has, treat–treat, across); decision-makers naming any 'is or has' code, compared between frames
only beyond the worst-case SE (same people write several frames). Written answers only (R08). No respondent is given a role
level or stakeholder type.
Writes outputs/L20261208-08_frames.csv, outputs/L20261208-08_nodes.csv, outputs/L20261208-08_edges.csv,
outputs/L20261208-08_networks.svg, outputs/L20261208-08_summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-08/scripts/L08_ns03_cooccurrence_by_frame.py
"""
import itertools
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import networkx as nx  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261208-08"
HAS = {"B-PRODUCT-EXPERTISE", "B-ACCESS-TO-RESOURCES", "B-EMPOWERED", "B-STABILITY", "B-PROVEN", "B-FIT", "B-COMPETENT", "B-SUPPORT", "B-PRICE", "B-PRODUCT-QUALITY"}
FR = ["differentiator", "best", "worst"]
TITLE = {"differentiator": "Abstract — Q21 what differentiates", "best": "Best — Q22 + Q24", "worst": "Worst — Q23 + Q25"}


def main():
    codes, base, codable = lc.written_frames()
    fr = lc.rd("05_open_ended/coding_frame.csv")
    lab = dict(zip(fr.code, fr.label))
    beh = codes[codes.layer == "behaviour"][["answer_id", "respid", "f", "code"]].drop_duplicates()
    allcodes = sorted(fr[fr.layer == "behaviour"].code)
    frows, nrows, erows, nets = [], [], [], {}
    for f in FR:
        b = beh[beh.f == f]
        G = nx.Graph()
        for c in allcodes:
            G.add_node(c)
        for _, g in b.groupby("answer_id"):
            cs = sorted(set(g.code))
            for u, v in itertools.combinations(cs, 2):
                G.add_edge(u, v, weight=G[u][v]["weight"] + 1 if G.has_edge(u, v) else 1)
        occ = b.groupby("code").answer_id.nunique()
        strength = dict(G.degree(weight="weight"))
        H = G.subgraph([n for n in G if G.degree(n) > 0]).copy()
        comms = sorted(nx.algorithms.community.greedy_modularity_communities(H, weight="weight"), key=lambda s: (-len(s), sorted(s)[0])) if H.number_of_edges() else []
        cid = {n: i + 1 for i, s in enumerate(comms) for n in s}
        mod = nx.algorithms.community.modularity(H, comms, weight="weight") if comms else float("nan")
        tw = sum(d["weight"] for _, _, d in G.edges(data=True))
        mix = {"has-has": 0, "treat-treat": 0, "across": 0}
        for u, v, d in G.edges(data=True):
            k = "has-has" if (u in HAS and v in HAS) else ("treat-treat" if (u not in HAS and v not in HAS) else "across")
            mix[k] += d["weight"]
            erows.append({"frame": f, "code_a": u, "code_b": v, "label_a": lab[u], "label_b": lab[v], "answers": d["weight"], "type": k})
        ts = sum(strength.values())
        k_has = b[b.code.isin(HAS)].respid.nunique()
        k_treat = b[~b.code.isin(HAS)].respid.nunique()
        multi = int((b.groupby("answer_id").code.nunique() >= 2).sum())
        frows.append({"frame": f, "respondents_base": int(base[f]), "answers_with_behaviour": b.answer_id.nunique(), "answers_two_plus": multi,
                      "nodes_active": H.number_of_nodes(), "edges": G.number_of_edges(), "density_active": round(nx.density(H), 4) if H.number_of_nodes() > 1 else 0,
                      "edge_weight_total": tw, "strength_share_is_or_has": round(sum(strength[n] for n in HAS) / ts, 4) if ts else float("nan"),
                      "mentions_share_is_or_has": round(float(b.code.isin(HAS).mean()), 4),
                      "edge_share_has_has": round(mix["has-has"] / tw, 4) if tw else 0, "edge_share_treat_treat": round(mix["treat-treat"] / tw, 4) if tw else 0,
                      "edge_share_across": round(mix["across"] / tw, 4) if tw else 0,
                      "respondents_naming_is_or_has": k_has, "share_naming_is_or_has": round(k_has / base[f], 4),
                      "respondents_naming_treat": k_treat, "share_naming_treat": round(k_treat / base[f], 4),
                      "communities": len(comms), "modularity": round(mod, 4) if not math.isnan(mod) else float("nan")})
        for n in allcodes:
            nrows.append({"frame": f, "code": n, "label": lab[n], "class_fixed": "is or has" if n in HAS else "how people treat me", "answers": int(occ.get(n, 0)),
                          "strength": strength[n], "degree": G.degree(n), "community": cid.get(n, 0)})
        nets[f] = (G, strength, cid)
    F = pd.DataFrame(frows)
    N = pd.DataFrame(nrows)
    E = pd.DataFrame(erows).sort_values(["frame", "answers", "code_a", "code_b"], ascending=[True, False, True, True])
    lc.write_csv(F, f"{OID}_frames.csv")
    lc.write_csv(N, f"{OID}_nodes.csv")
    lc.write_csv(E, f"{OID}_edges.csv")

    Fi = F.set_index("frame")
    seps = []
    for a, b2 in [("differentiator", "best"), ("differentiator", "worst"), ("best", "worst")]:
        p1, p2, se, sep = lc.frame_sep(Fi.loc[a, "respondents_naming_is_or_has"], Fi.loc[a, "respondents_base"], Fi.loc[b2, "respondents_naming_is_or_has"], Fi.loc[b2, "respondents_base"])
        seps.append((a, b2, p1, p2, sep))

    def top(f, k=4):
        x = N[N.frame == f].sort_values(["strength", "answers"], ascending=False).head(k)
        return "; ".join(f"{r.label} {r.strength}" for r in x.itertuples())

    def topedge(f, k=3):
        x = E[E.frame == f].head(k)
        return "; ".join(f"{r.label_a} + {r.label_b} ({r.answers})" for r in x.itertuples())
    rows = [["frames", "; ".join(f"{r.frame}: {r.answers_with_behaviour} answers, {r.answers_two_plus} with two or more behaviours, {r.edges} edges" for r in F.itertuples()), ""]]
    rows += [[f"is_or_has_{f}", Fi.loc[f, "share_naming_is_or_has"], f"share of decision-makers naming any 'is or has' code; strength share {Fi.loc[f, 'strength_share_is_or_has']:.3f}; "
              f"mentions share {Fi.loc[f, 'mentions_share_is_or_has']:.3f}"] for f in FR]
    rows += [[f"sep_{a}_{b2}", sep, f"'is or has' named: {p1:.3f} vs {p2:.3f}, beyond the worst-case SE: {sep}"] for a, b2, p1, p2, sep in seps]
    rows += [[f"edge_mix_{f}", f"has-has {Fi.loc[f, 'edge_share_has_has']:.3f}; treat-treat {Fi.loc[f, 'edge_share_treat_treat']:.3f}; across {Fi.loc[f, 'edge_share_across']:.3f}",
              "share of co-occurrence weight"] for f in FR]
    rows += [[f"top_nodes_{f}", top(f), "highest strength (answers shared with other codes)"] for f in FR]
    rows += [[f"top_edges_{f}", topedge(f), ""] for f in FR]
    rows += [["communities", "; ".join(f"{f} {Fi.loc[f, 'communities']} (Q {Fi.loc[f, 'modularity']})" for f in FR), "greedy modularity"]]
    lc.write_summary(OID, rows)

    # ---- visual: three circular networks with the same node positions; square = is or has, circle = how people treat me
    lc.setup_plot()
    order = sorted(HAS) + sorted(set(allcodes) - HAS)
    ang = {c: 2 * math.pi * i / len(order) + math.pi / 2 for i, c in enumerate(order)}
    pos = {c: (math.cos(a), math.sin(a)) for c, a in ang.items()}
    fig, axes = plt.subplots(1, 3, figsize=(17, 7.4))
    for ax, f in zip(axes, FR):
        G, strength, cid = nets[f]
        mx = max((d["weight"] for _, _, d in G.edges(data=True)), default=1)
        for u, v, d in sorted(G.edges(data=True), key=lambda e: e[2]["weight"]):
            ax.plot([pos[u][0], pos[v][0]], [pos[u][1], pos[v][1]], color=lc.INK, alpha=0.15 + 0.6 * d["weight"] / mx, lw=0.4 + 3.2 * d["weight"] / mx, zorder=1)
        smax = max(strength.values()) or 1
        for c in order:
            s = strength[c]
            ax.scatter(*pos[c], s=14 + 380 * s / smax, marker="s" if c in HAS else "o", color=lc.C2 if c in HAS else lc.C1, edgecolors="white", linewidths=0.8, zorder=3)
            if s >= 0.25 * smax:
                x, y = pos[c]
                ax.text(x * 1.13, y * 1.13, lc.short(lab[c], 22), ha="left" if x > 0.05 else ("right" if x < -0.05 else "center"), va="center", fontsize=7.2)
        r = Fi.loc[f]
        ax.set_title(f"{TITLE[f]}\n{int(r.answers_with_behaviour)} answers · {int(r.answers_two_plus)} with ≥ 2 behaviours · 'is or has' named by {r.share_naming_is_or_has * 100:.0f}%",
                     fontsize=9, loc="left")
        ax.set_xlim(-1.75, 1.75)
        ax.set_ylim(-1.45, 1.45)
        ax.set_aspect("equal")
        ax.axis("off")
    axes[0].scatter([], [], marker="s", color=lc.C2, label="what the vendor is or has (10 codes)")
    axes[0].scatter([], [], marker="o", color=lc.C1, label="how people treat me (20 codes)")
    axes[0].legend(loc="lower left", fontsize=8, frameon=False, bbox_to_anchor=(0, -0.08))
    fig.suptitle("Which behaviours travel together in one answer — same node positions in each frame; node size = answers shared with other codes; "
                 "labels on the larger nodes only (all in the data files)", x=0.01, ha="left", fontsize=10.2)
    lc.footer(fig, f"{OID} · NS03 code co-occurrence network (Carley 1993); communities by greedy modularity (Clauset, Newman & Moore 2004) · codable answers only; one coder "
              "(INFERRED), blind-checked in Phase 5 · 'is or has' vs 'how people treat me' fixed before counting (INFERRED) · frames compared only beyond the worst-case SE "
              "· written answers only (R08)", y=0.01)
    fig.tight_layout(rect=(0, 0.03, 1, 0.95))
    lc.save(fig, f"{OID}_networks.svg")
    print(pd.read_csv(lc.OUT / f"{OID}_summary.csv").to_string())


if __name__ == "__main__":
    main()
