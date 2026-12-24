#!/usr/bin/env python3
"""L20261223-07 — NS03 code co-occurrence network around the person who carries the relationship (lexicon L25): when decision-makers
describe the primary contact of their best and of their worst vendor relationship (Q24, Q25), which behaviours travel together — and is
the worst network the mirror of the best?

Question (holistic; co-occurrence network; mirror across best / worst). The vendor's frame hands the relationship to an account manager or
customer success after the sale (lexicon L25). PT85 found L25 never examined by an output supporting an emerging pattern; L20261223-02 finds
it the vendor belief decision-makers write about most. Here its structure: in answers coded L25, which behaviour codes co-occur, in the best
and in the worst relationship?
Design (stated before results): engine combinations NS03:CODE:behaviour and NS03:CODE:lexicon (valid.csv). Answers: Q24 (best) and Q25
(worst) answers that carry the lexicon code L25 (Phase 5, INFERRED). Nodes: behaviour codes; node weight = answers carrying the code;
edge = two behaviour codes in the same answer, weight = answers. Per frame: answers, nodes, edges, density, weighted degree. Mirror
statistics: (1) Jaccard overlap of the two edge sets; (2) for each behaviour, the share of best answers minus the share of worst answers
carrying it. Null: frame labels swapped at random within each respondent who answered both questions, kept for those who answered one
(999 seeded draws, seed 20261223) — a within-respondent permutation, as for LM13 (2026-12-11). Two-sided p per behaviour, BH across
behaviours; one-sided p for 'edge overlap lower than chance'.
Rules: written answers only, no survey share on the same axis (R08); unit = answers (one per respondent per question); codes INFERRED; no
respondent is given a role level or stakeholder type.
Writes outputs/L20261223-07_nodes.csv, _edges.csv, _network.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-23/scripts/L07_ns03_who_carries_the_relationship.py
"""
import itertools
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261223-07"
SEED = 20261223
PERMS = 999


def main():
    codes = lc.rd("05_open_ended/codes.csv")
    frame = lc.rd("05_open_ended/coding_frame.csv").set_index("code")
    l25 = codes[(codes.layer == "lexicon") & (codes.code == "L25") & codes["item"].isin(["Q24", "Q25"])][["answer_id", "respid", "item"]].drop_duplicates()
    beh = codes[(codes.layer == "behaviour") & codes.answer_id.isin(l25.answer_id)][["answer_id", "code", "polarity"]].drop_duplicates(["answer_id", "code"])
    ans = l25.set_index("answer_id")
    sets = beh.groupby("answer_id").code.apply(lambda s: tuple(sorted(s))).reindex(ans.index).apply(lambda v: v if isinstance(v, tuple) else tuple())
    resp = ans.respid.values
    item0 = ans["item"].values
    allcodes = sorted(beh.code.unique())
    ci = {c: i for i, c in enumerate(allcodes)}
    X = np.zeros((len(ans), len(allcodes)), int)
    for r, s in enumerate(sets.values):
        for c in s:
            X[r, ci[c]] = 1
    pairs = list(itertools.combinations(range(len(allcodes)), 2))

    def stats(items):
        b, w = items == "Q24", items == "Q25"
        sb, sw = X[b].mean(0), X[w].mean(0)
        eb = {(i, j) for i, j in pairs if (X[b, i] & X[b, j]).any()}
        ew = {(i, j) for i, j in pairs if (X[w, i] & X[w, j]).any()}
        jac = len(eb & ew) / len(eb | ew) if eb | ew else float("nan")
        return sb - sw, jac, sb, sw, eb, ew
    d_obs, j_obs, sb, sw, eb, ew = stats(item0)
    # within-respondent label swap for respondents with both answers
    both = {}
    for k, (r, it) in enumerate(zip(resp, item0)):
        both.setdefault(r, []).append(k)
    swap = [v for v in both.values() if len(v) == 2]
    rng = np.random.default_rng(SEED)
    nd, nj = np.empty((PERMS, len(allcodes))), np.empty(PERMS)
    for p in range(PERMS):
        it = item0.copy()
        for a, b in swap:
            if rng.random() < 0.5:
                it[a], it[b] = it[b], it[a]
        d, j, *_ = stats(it)
        nd[p], nj[p] = d, j
    p_code = (1 + (np.abs(nd) >= np.abs(d_obs) - 1e-12).sum(0)) / (PERMS + 1)
    p_jac = (1 + (nj <= j_obs + 1e-12).sum()) / (PERMS + 1)
    nb, nw = int((item0 == "Q24").sum()), int((item0 == "Q25").sum())
    pol = beh.assign(item=beh.answer_id.map(ans["item"]))
    N = pd.DataFrame({"code": allcodes, "label": [frame.loc[c, "label"] for c in allcodes],
                      "answers_best": X[item0 == "Q24"].sum(0), "answers_worst": X[item0 == "Q25"].sum(0),
                      "share_best": np.round(sb, 4), "share_worst": np.round(sw, 4), "best_minus_worst": np.round(d_obs, 4),
                      "worst_negative_polarity": [int(((pol.code == c) & (pol["item"] == "Q25") & (pol.polarity == "-")).sum()) for c in allcodes],
                      "p_perm": np.round(p_code, 4)})
    N["p_bh"] = np.round(lc.bh(N.p_perm.values), 4)
    N["combo_id"] = "NS03:CODE:behaviour; NS03:CODE:lexicon"
    lc.write_csv(N, f"{OID}_nodes.csv")
    erows = []
    for i, j in pairs:
        wb = int((X[item0 == "Q24", i] & X[item0 == "Q24", j]).sum())
        ww = int((X[item0 == "Q25", i] & X[item0 == "Q25", j]).sum())
        if wb or ww:
            erows.append({"code_a": allcodes[i], "code_b": allcodes[j], "weight_best": wb, "weight_worst": ww})
    E = pd.DataFrame(erows).sort_values(["code_a", "code_b"])
    lc.write_csv(E, f"{OID}_edges.csv")

    def dens(e, k):
        return len(e) / (k * (k - 1) / 2) if k > 1 else float("nan")
    kb, kw = int((N.answers_best > 0).sum()), int((N.answers_worst > 0).sum())
    sig = N[N.p_bh < 0.05].sort_values("best_minus_worst")
    top_b = N.sort_values(["answers_best", "code"], ascending=[False, True]).head(5)
    top_w = N.sort_values(["answers_worst", "code"], ascending=[False, True]).head(5)
    no_beh = {f: int(sum(1 for s, it in zip(sets.values, item0) if it == q and not s)) for f, q in (("best", "Q24"), ("worst", "Q25"))}
    lc.write_summary(OID, [
        ["answers", f"best (Q24) {nb}; worst (Q25) {nw}", f"answers coded L25; respondents with both: {len(swap)}"],
        ["no_behaviour_code", f"best {no_beh['best']}; worst {no_beh['worst']}", "L25 answers that carry no behaviour code (the person named, nothing said of them)"],
        ["network_best", f"nodes {kb}; edges {len(eb)}; density {dens(eb, kb):.3f}", "behaviour codes co-occurring in Q24 L25 answers"],
        ["network_worst", f"nodes {kw}; edges {len(ew)}; density {dens(ew, kw):.3f}", "behaviour codes co-occurring in Q25 L25 answers"],
        ["edge_overlap", round(j_obs, 4), f"Jaccard of the two edge sets; null mean {nj.mean():.4f}; p (lower than chance) {p_jac:.4f}"],
        ["top_best", "; ".join(f"{r.code} {r.answers_best}" for r in top_b.itertuples()), "answers"],
        ["top_worst", "; ".join(f"{r.code} {r.answers_worst} ({r.worst_negative_polarity} negative)" for r in top_w.itertuples()), "answers (negative polarity: the behaviour named as missing or failed)"],
        ["beyond_bh", len(sig), "; ".join(f"{r.code} {r.share_best:.2f}/{r.share_worst:.2f} (BH {r.p_bh:.3f})" for r in sig.itertuples()) or "none"],
        ["p_below_05", int((N.p_perm < 0.05).sum()), "; ".join(f"{r.code} {r.best_minus_worst:+.2f} (p {r.p_perm:.3f})" for r in N[N.p_perm < 0.05].sort_values('best_minus_worst').itertuples()) or "none"],
    ])

    # ---- visual: the two networks on one fixed circular layout (same position per code), sizes and widths by count, labels on every node
    lc.setup_plot()
    keep = N[(N.answers_best + N.answers_worst) >= 3].code.tolist()
    ang = {c: 2 * math.pi * k / len(keep) for k, c in enumerate(keep)}
    pos = {c: (math.cos(a), math.sin(a)) for c, a in ang.items()}
    fig, axes = plt.subplots(1, 2, figsize=(15, 7.6))
    for ax, (q, col, mk, ttl, n) in zip(axes, (("best", lc.C1, "o", "Best relationship (Q24)", nb), ("worst", lc.C2, "s", "Worst relationship (Q25)", nw))):
        for r in E.itertuples():
            w = getattr(r, f"weight_{q}")
            if w and r.code_a in pos and r.code_b in pos:
                (x1, y1), (x2, y2) = pos[r.code_a], pos[r.code_b]
                ax.plot([x1, x2], [y1, y2], color=lc.MUTED, lw=0.5 + 1.2 * w, alpha=0.55, zorder=1)
        for c in keep:
            v = int(N.set_index("code").loc[c, f"answers_{q}"])
            x, y = pos[c]
            ax.scatter(x, y, s=20 + 26 * v, marker=mk, color=col if v else "white", edgecolor=lc.INK, lw=0.6, zorder=3)
            ax.text(x * 1.2, y * 1.2, f"{lc.short(N.set_index('code').loc[c, 'label'], 24)} ({v})", ha="center", va="center", fontsize=7.2,
                    color=lc.INK if v else lc.MUTED)
        ax.set_xlim(-1.65, 1.65)
        ax.set_ylim(-1.45, 1.45)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(f"{ttl}: {n} answers coded L25 'who carries the relationship'", loc="left", fontsize=10)
    fig.suptitle(f"Behaviours that travel with the person who carries the relationship — best vs worst (edge overlap {j_obs:.2f}; null mean {nj.mean():.2f}, p {p_jac:.3f})",
                 x=0.01, ha="left", fontsize=11)
    lc.footer(fig, f"{OID} · NS03 code co-occurrence network (Carley 1993) on CODE:behaviour within CODE:lexicon = L25 · node size = answers; edge width = answers "
              "with both codes; same node position in both panels; codes with fewer than 3 answers omitted from the drawing (all in the data file) · within-respondent "
              "label-swap null, 999 draws · codes INFERRED · written answers only (R08)", y=0.03)
    lc.save(fig, f"{OID}_network.svg")
    print(open(lc.OUT / f"{OID}_summary.csv").read())


if __name__ == "__main__":
    main()
