#!/usr/bin/env python3
"""L20261217-06 — NS03 code co-occurrence network, rotated around price: what decision-makers name together with price, and where price
sits in the whole network of what they write.

Question (rotation of PT56). At the Case gate decision-makers write about price. In their own answers, does price travel with the
vendor's case work (quantified value, proof), with the product, or with conduct — or does it stand alone? And in the whole co-occurrence
network of behaviours, is price a hub that ties other concerns together, or a node apart?

Method: NS03 code co-occurrence network (engine combination NS03:CODE:behaviour, valid.csv): nodes = behaviour codes of the Phase 5
frame; an edge joins two codes named in the same written answer (Q21–Q25 and the 'please specify' answers), weighted by the number of
answers (Borgatti, Everett & Johnson 2013, ch. 8; Phase 5 M-series co-occurrence). Ego view of B-PRICE: for every code, co-occurrence with
price, its lift (observed / expected under independence across answers with at least one behaviour code) and a one-sided Fisher exact test,
Benjamini–Hochberg across codes. Whole-network position of price: weighted degree (strength) and betweenness (Freeman 1977; distances
1/weight) against every other code, and the share of price answers that name no other behaviour, against the same share for all codes.
Unit: the answer; respondents are counted only to report bases. Written answers only — no structured share is joined (R08). No
respondent is given a role level or stakeholder type.
Writes outputs/L20261217-06_ego.csv, _nodes.csv, _ego.svg, _summary.csv.
"""
import math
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

OID = "L20261217-06"
EGO = "B-PRICE"


def main():
    valid = set(lc.rd("06_visualization/inventory/valid.csv").combo_id)
    assert "NS03:CODE:behaviour" in valid
    codes = lc.rd("05_open_ended/codes.csv")
    frame = lc.rd("05_open_ended/coding_frame.csv")
    labels = frame[frame.layer == "behaviour"].set_index("code").label.to_dict()
    b = codes[codes.layer == "behaviour"][["answer_id", "respid", "frame", "code", "polarity"]].drop_duplicates(["answer_id", "code"])
    sets = b.groupby("answer_id").code.apply(lambda s: sorted(set(s)))
    N = len(sets)
    allcodes = sorted(b.code.unique())
    freq = {c: int(sum(c in s for s in sets)) for c in allcodes}
    G = nx.Graph()
    G.add_nodes_from(allcodes)
    for s in sets:
        for a, c in combinations(s, 2):
            w = G[a][c]["weight"] + 1 if G.has_edge(a, c) else 1
            G.add_edge(a, c, weight=w)
    for a, c, d in G.edges(data=True):
        d["dist"] = 1.0 / d["weight"]
    strength = dict(G.degree(weight="weight"))
    btw = nx.betweenness_centrality(G, weight="dist", normalized=True)
    alone = {c: int(sum(1 for s in sets if c in s and len(s) == 1)) for c in allcodes}
    nodes = pd.DataFrame([{"code": c, "label": labels.get(c, c), "answers": freq[c], "strength": strength[c], "degree": G.degree(c),
                           "betweenness": round(btw[c], 4), "answers_naming_nothing_else": alone[c], "share_alone": round(alone[c] / freq[c], 4)} for c in allcodes])
    nodes["strength_per_answer"] = (nodes.strength / nodes.answers).round(4)
    nodes["rank_strength"] = nodes.strength.rank(ascending=False, method="min").astype(int)
    nodes["rank_betweenness"] = nodes.betweenness.rank(ascending=False, method="min").astype(int)
    nodes = nodes.sort_values("strength", ascending=False)
    lc.write_csv(nodes, f"{OID}_nodes.csv")
    nE = freq[EGO]
    rows = []
    for c in allcodes:
        if c == EGO:
            continue
        both = int(sum(1 for s in sets if EGO in s and c in s))
        a, bb = both, nE - both
        cc, dd = freq[c] - both, N - nE - (freq[c] - both)
        exp = nE * freq[c] / N
        p = float(fisher_exact([[a, bb], [cc, dd]], alternative="greater")[1])
        pneg = b[(b.code == EGO) & b.answer_id.isin([aid for aid, s in sets.items() if c in s])].polarity
        rows.append({"code": c, "label": labels.get(c, c), "co_answers": both, "code_answers": freq[c], "expected": round(exp, 3),
                     "lift": round(both / exp, 3) if exp > 0 else float("nan"), "p_greater": float(f"{p:.6g}"),
                     "price_neg_in_co": int((pneg == "-").sum()), "price_pos_in_co": int((pneg == "+").sum())})
    E = pd.DataFrame(rows)
    E["p_bh"] = [float(f"{x:.6g}") for x in lc.bh(E.p_greater)]
    E = E.sort_values(["co_answers", "lift"], ascending=False)
    lc.write_csv(E, f"{OID}_ego.csv")
    pr = nodes.set_index("code").loc[EGO]
    allalone = sum(alone.values()) / sum(freq.values())
    single = sum(1 for s in sets if len(s) == 1) / N
    top = E[E.co_answers > 0].head(8)
    lc.write_summary(OID, [
        ["answers_with_behaviour", N, f"{len(allcodes)} behaviour codes; {G.number_of_edges()} edges"],
        ["price_answers", nE, f"answers naming price (B-PRICE); rank by answers {int((nodes.answers > nE).sum()) + 1} of {len(nodes)}"],
        ["price_alone", f"{pr.share_alone:.3f}", f"{int(pr.answers_naming_nothing_else)} of {nE} price answers name no other behaviour; all answers naming one behaviour only: {single:.3f}; code-weighted: {allalone:.3f}"],
        ["price_strength_rank", int(pr.rank_strength), f"strength {int(pr.strength)} (per answer {pr.strength_per_answer:.2f}; median per answer, all codes {nodes.strength_per_answer.median():.2f}); degree {int(pr.degree)}"],
        ["price_betweenness_rank", int(pr.rank_betweenness), f"betweenness {pr.betweenness:.4f} (median {nodes.betweenness.median():.4f})"],
        ["price_co_top", "; ".join(f"{r.label} {r.co_answers} (lift {r.lift:.2f})" for r in top.itertuples()), "codes named in the same answer as price, most frequent"],
        ["price_co_bh", int((E.p_bh < 0.05).sum()), "; ".join(f"{r.label} (lift {r.lift:.2f}, BH {r.p_bh:.3g})" for r in E[E.p_bh < 0.05].itertuples()) or "none"],
        ["price_with_case_work", "; ".join(f"{labels.get(c, c)} {int(E.set_index('code').loc[c, 'co_answers'])}" for c in ["B-QUANTIFIES-VALUE", "B-PROVEN", "B-HELPS-SELL-INTERNALLY"]), "the vendor's case work named with price"],
        ["price_with_product", "; ".join(f"{labels.get(c, c)} {int(E.set_index('code').loc[c, 'co_answers'])}" for c in ["B-PRODUCT-QUALITY", "B-PRODUCT-EXPERTISE", "B-FIT"]), "the product named with price"],
        ["hubs", "; ".join(f"{r.label} {int(r.strength)}" for r in nodes.head(5).itertuples()), "highest strength"],
    ])

    # ---- visual: ego network (left, deterministic radial layout) + strength vs share alone for every code (right)
    lc.setup_plot()
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(15, 7.4), gridspec_kw={"width_ratios": [1.15, 1], "wspace": 0.25})
    nb = E[E.co_answers > 0].sort_values("co_answers", ascending=False).reset_index(drop=True)
    k = len(nb)
    ang = np.linspace(np.pi / 2, np.pi / 2 - 2 * np.pi, k, endpoint=False)
    ax.plot(0, 0, "o", ms=30, color=lc.C2, mec=lc.INK)
    ax.text(0, 0, f"price\n({nE})", ha="center", va="center", fontsize=8.5, fontweight="bold", color="white")
    mx = nb.co_answers.max()
    for i, r in nb.iterrows():
        x, y = math.cos(ang[i]), math.sin(ang[i])
        ax.plot([0, x * 0.86], [0, y * 0.86], color=lc.INK if r.p_bh < 0.05 else lc.MUTED, lw=0.6 + 4.0 * r.co_answers / mx, ls="-" if r.lift >= 1 else "--", zorder=1)
        ax.plot(x, y, "o", ms=6 + 10 * math.sqrt(r.code_answers / max(freq.values())), color=lc.C1, mec=lc.INK, mew=0.4, zorder=2)
        rr = 1.15 if i % 2 == 0 else 1.45
        ax.text(x * rr, y * rr, f"{lc.short(r.label, 24)}\n{r.co_answers} · lift {r.lift:.1f}", ha="center", va="center", fontsize=6.5)
    ax.set_xlim(-1.8, 1.8)
    ax.set_ylim(-1.65, 1.65)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("What decision-makers name in the same answer as price", loc="left", fontsize=10.2)
    ax.text(-1.8, -1.64, "edge width = answers naming both · solid = lift ≥ 1, dashed = lift < 1 · dark = BH < 0.05 · node size = answers naming the code", fontsize=7, color=lc.MUTED)
    ax2.scatter(nodes.share_alone, nodes.strength_per_answer, s=14 + nodes.answers * 0.6, color=lc.C1, edgecolor=lc.INK, lw=0.4, alpha=0.85)
    ax2.scatter([pr.share_alone], [pr.strength_per_answer], s=14 + nE * 0.6, color=lc.C2, edgecolor=lc.INK, lw=0.8, marker="D", zorder=3)
    for r in nodes.itertuples():
        if r.code == EGO or r.rank_strength <= 5 or r.share_alone >= nodes.share_alone.quantile(0.9):
            ax2.annotate(lc.short(r.label, 22), (r.share_alone, r.strength_per_answer), xytext=(4, 3), textcoords="offset points", fontsize=6.8,
                         fontweight="bold" if r.code == EGO else "normal")
    ax2.set_xlabel("Share of the code's answers that name no other behaviour")
    ax2.set_ylabel("Co-occurrences per answer (strength ÷ answers)")
    ax2.set_title("Every behaviour: alone or tied to others (◆ = price)", loc="left", fontsize=10.2)
    lc.footer(fig, f"{OID} · NS03 co-occurrence network of behaviour codes within one written answer ({N} answers with a behaviour code; Q21–Q25 and 'please specify') · lift = observed / expected "
                   "under independence; one-sided Fisher exact, BH across codes · written answers only, joined to nothing structured (R08) · codes INFERRED (Phase 5)")
    lc.save(fig, f"{OID}_ego.svg")
    print(E.head(12).to_string())
    print(nodes.head(10).to_string())


if __name__ == "__main__":
    main()
