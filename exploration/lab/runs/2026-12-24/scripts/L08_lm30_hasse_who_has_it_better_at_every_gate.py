#!/usr/bin/env python3
"""L20261224-08 — LM30 (new) partial order of the kinds of decision-maker across the gates (Hasse diagram technique): is any kind of
decision-maker better served than another at every gate from the meeting to the case — or does 'better served' depend on the gate?

Question (holistic; topology; translation along the gates Agree → Vision → Case). A vendor ranks segments on one axis (tiering: best-fit,
most-served, highest-value accounts). A partial order ranks without collapsing gates into one score: kind A is above kind B only if A
is at least as well served on every indicator and better on one (product order; Brüggemann & Patil 2011). Pairs that are better on some
gates and worse on others stay incomparable — the vendor's single ranking has no place for them. PT30 (groups keep their places along the
gates) and PT77 (who differs at the door is not who differs later) read the same question in other ways.
Design (stated before results): objects = the 39 groups (n >= 25, 11 exclusive dimensions). Five indicators of what decision-makers
receive, one binary share each, oriented so that higher = better served (orientation INFERRED, fixed before reading): Agree — Q8_3
'Knowledgeable about my specific business' answered 'Frequently'; Agree — Q9 meetings valuable 'Frequently'; Vision — Q12_5 'The materials
provided are relevant and useful to me' agree or strongly agree; Vision — Q14 the two most customer-centred agendas (options 4–5); Case —
Q18 the materials let them quantify impacts (options 1–3). No value is combined across indicators (R01): the order uses only
comparisons within each indicator. Statistics: comparable pairs, incomparable pairs, maximal and minimal groups, height (longest chain).
Null: each indicator permuted independently across groups within its own dimension (restricted, as LM28: groups of different dimensions
share respondents), 9,999 seeded draws (seed 20261224); one-sided p for 'more comparable pairs than chance' (groups line up along the
gates) and for 'fewer'. Sensitivity (fixed in advance): the same order on the 37 groups without BDM and North America (complements).
Rules: one share per indicator, never added across (R01, R03); groups, not people (R07); n >= 25 (R05). No respondent is given a role
level or stakeholder type. The study date is not used.
Writes outputs/L20261224-08_groups.csv, _covers.csv, _hasse.svg, _summary.csv.
Usage: python3 -I exploration/lab/runs/2026-12-24/scripts/L08_lm30_hasse_who_has_it_better_at_every_gate.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lab_common as lc  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

OID = "L20261224-08"
SEED = 20261224
PERMS = 9999
IND = [("Q8_3", "Agree", [4], "knows my specific business — frequently"), ("Q9", "Agree", [4], "meetings valuable — frequently"),
       ("Q12_5", "Vision", [3, 4], "material relevant and useful — agree"), ("Q14", "Vision", [4, 5], "agenda about our challenges / partnering"),
       ("Q18", "Case", [1, 2, 3], "material lets me quantify impacts")]
DROP = {"C-FUNCTION-BDM", "C-REGION-NORTH-AMERICA"}


def main():
    gp, coh = lc.gate_profile(), lc.cohorts()
    groups = lc.groups39(coh)
    X = np.array([[lc.top_share(gp, it, g, opts) for it, _, opts, _ in IND] for g in groups])
    allx = np.array([lc.top_share(gp, it, lc.ALL, opts) for it, _, opts, _ in IND])
    st = lc.poset_stats(X)
    dims = np.array([coh.loc[g, "dimension_id"] for g in groups])
    blocks = [np.where(dims == d)[0] for d in dict.fromkeys(dims)]
    rng = np.random.default_rng(SEED)

    def null_comp(Xm, blks):
        out = np.empty(PERMS)
        for p in range(PERMS):
            Y = Xm.copy()
            for c in range(Xm.shape[1]):
                for b in blks:
                    Y[b, c] = Xm[rng.permutation(b), c]
            G = lc.dominance(Y)
            out[p] = int(np.triu(G | G.T, 1).sum())
        return out
    nl = null_comp(X, blocks)
    p_more = float((1 + (nl >= st["comparable"]).sum()) / (PERMS + 1))
    p_fewer = float((1 + (nl <= st["comparable"]).sum()) / (PERMS + 1))
    keep = [i for i, g in enumerate(groups) if g not in DROP]
    Xs = X[keep]
    sts = lc.poset_stats(Xs)
    dims_s = dims[keep]
    blocks_s = [np.where(dims_s == d)[0] for d in dict.fromkeys(dims_s)]
    nls = null_comp(Xs, blocks_s)
    ps_more = float((1 + (nls >= sts["comparable"]).sum()) / (PERMS + 1))
    G = st["G"]
    # cover relations (Hasse edges): i covers j when i > j and no k with i > k > j
    covers = [(i, j) for i in range(len(groups)) for j in range(len(groups)) if G[i, j] and not any(G[i, k] and G[k, j] for k in range(len(groups)))]
    above = G.sum(1)
    below = G.sum(0)
    rows = []
    for i, g in enumerate(groups):
        rows.append({"cohort": g, "label": lc.tagged(g, coh), "dimension": coh.loc[g, "dimension_id"], "n": int(coh.loc[g, "n_i"]),
                     **{f"{it}_share": round(X[i, k], 4) for k, (it, _, _, _) in enumerate(IND)},
                     "dominates": int(above[i]), "dominated_by": int(below[i]), "incomparable_with": int(len(groups) - 1 - above[i] - below[i]),
                     "level_in_order": int(st["levels"][i]), "maximal": i in st["maximal"], "minimal": i in st["minimal"],
                     "above_all_319_everywhere": bool((X[i] >= allx).all()), "below_all_319_everywhere": bool((X[i] <= allx).all())})
    T = pd.DataFrame(rows)
    lc.write_csv(T, f"{OID}_groups.csv")
    lc.write_csv(pd.DataFrame([{"upper": groups[i], "lower": groups[j], "upper_label": lc.tagged(groups[i], coh), "lower_label": lc.tagged(groups[j], coh)} for i, j in covers]),
                 f"{OID}_covers.csv")
    mx = T[T.maximal]
    mn = T[T.minimal]
    top = T.sort_values(["dominates", "cohort"], ascending=[False, True]).head(5)
    lc.write_summary(OID, [
        ["groups", len(groups), "39 groups; 5 indicators: " + "; ".join(f"{it} ({gt})" for it, gt, _, _ in IND)],
        ["all_319", "; ".join(f"{it} {allx[k]:.3f}" for k, (it, _, _, _) in enumerate(IND)), "share better served, all respondents"],
        ["comparable_pairs", f"{st['comparable']} of {st['pairs']}", f"share {st['comparable'] / st['pairs']:.3f}; incomparable {st['incomparable']}"],
        ["null", f"mean {nl.mean():.1f}; 95% {np.quantile(nl, 0.025):.0f}–{np.quantile(nl, 0.975):.0f}", f"restricted permutation within dimension, {PERMS} draws; p(more) {p_more:.4f}; p(fewer) {p_fewer:.4f}"],
        ["ratio_to_null", round(st["comparable"] / nl.mean(), 3), "observed ÷ null mean comparable pairs"],
        ["height", st["height"], "longest chain of groups each better served than the next at every indicator"],
        ["maximal", len(mx), "; ".join(mx.label)],
        ["minimal", len(mn), "; ".join(mn.label)],
        ["isolated", int((T.maximal & T.minimal).sum()), ("; ".join(T[T.maximal & T.minimal].label) or "none") + " — comparable with no other group (both maximal and minimal)"],
        ["most_dominating", "; ".join(f"{r.label} {r.dominates}" for r in top.itertuples()), "groups below it at every indicator"],
        ["above_all_everywhere", int(T.above_all_319_everywhere.sum()), "; ".join(T[T.above_all_319_everywhere].label) or "none"],
        ["below_all_everywhere", int(T.below_all_319_everywhere.sum()), "; ".join(T[T.below_all_319_everywhere].label) or "none"],
        ["level", "; ".join(f"{r.label.split(' ·')[0]} dominates {r.dominates} / dominated by {r.dominated_by}" for r in T[T.dimension == "D-LEVEL"].itertuples()), "combined level"],
        ["sensitivity_37", f"{sts['comparable']} of {sts['pairs']} comparable (share {sts['comparable'] / sts['pairs']:.3f}); null mean {nls.mean():.1f}; p(more) {ps_more:.4f}",
         "without BDM and North America"],
        ["cover_edges", len(covers), "edges of the Hasse diagram"],
    ])

    # ---- visual: (left) Hasse diagram laid out by level in the order; (right) comparable pairs against the null
    lc.setup_plot()
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(17, 9), gridspec_kw={"width_ratios": [3.2, 1]})
    lev = st["levels"]
    pos = {}
    for h in sorted(set(lev)):
        idx = sorted([i for i in range(len(groups)) if lev[i] == h], key=lambda i: (dims[i], groups[i]))
        for k, i in enumerate(idx):
            pos[i] = ((k - (len(idx) - 1) / 2) * 1.0, h)
    for i, j in covers:
        ax.plot([pos[i][0], pos[j][0]], [pos[i][1], pos[j][1]], color=lc.MUTED, lw=0.6, zorder=1)
    dmark = {d: m for d, m in zip(dict.fromkeys(dims), ["o", "s", "D", "^", "v", "P", "X", "<", ">", "h", "*"])}
    for i, g in enumerate(groups):
        x, y = pos[i]
        fc = lc.C3 if i in st["maximal"] else (lc.C2 if i in st["minimal"] else "white")
        ax.scatter(x, y, marker=dmark[dims[i]], s=60, facecolor=fc, edgecolor=lc.INK, lw=0.7, zorder=3)
        ax.text(x + 0.05, y + 0.1, lc.tagged(g, coh, 24), ha="left", va="bottom", fontsize=6.4, rotation=32, rotation_mode="anchor")
    ax.set_yticks(sorted(set(lev)))
    ax.set_yticklabels([f"level {h}" for h in sorted(set(lev))], fontsize=8)
    ax.set_xticks([])
    for sp in ["bottom", "left"]:
        ax.spines[sp].set_visible(False)
    ax.set_title(f"Hasse diagram: a line means the upper group is at least as well served on all five indicators (and better on one). "
                 f"Filled green = maximal ({len(mx)}), orange = minimal ({len(mn)})", loc="left", fontsize=9)
    hd = [plt.Line2D([], [], marker=dmark[d], ls="", markerfacecolor="white", markeredgecolor=lc.INK, label=lc.DIM_TAG.get(d, d)) for d in dmark]
    ax.legend(handles=hd, fontsize=7, frameon=False, loc="upper left", bbox_to_anchor=(0.0, -0.01), ncol=6, title="dimension (marker shape)", title_fontsize=7)
    ax.set_ylim(0.6, max(lev) + 1.1)
    bx.hist(nl, bins=30, color="#d0d0d0", edgecolor=lc.INK, lw=0.4)
    bx.axvline(st["comparable"], color=lc.C1, lw=2)
    bx.text(st["comparable"], bx.get_ylim()[1] * 0.92, f" observed {st['comparable']}", color=lc.C1, fontsize=8.5)
    bx.set_xlabel("comparable pairs of groups (of 741)")
    bx.set_ylabel("permutations")
    bx.set_title(f"Against chance: null mean {nl.mean():.0f}; p(more) " + (f"{p_more:.4f}" if p_more >= 0.001 else f"< 0.001 ({PERMS} draws)"), loc="left", fontsize=9)
    fig.suptitle("Is any kind of decision-maker better served at every gate from the meeting to the case?", x=0.01, ha="left", fontsize=11.5)
    fig.tight_layout(rect=(0, 0.08, 1, 0.95))
    lc.footer(fig, f"{OID} · LM30 Hasse diagram technique / product order (Brüggemann & Patil 2011; Brüggemann et al. 2001) — method candidate, new today · indicators: "
              + "; ".join(f"{it} {d}" for it, _, _, d in IND) + " · orientation INFERRED · restricted permutation null, 9,999 draws · no value combined across indicators (R01) · groups, not people (R07)",
              y=0.012)
    lc.save(fig, f"{OID}_hasse.svg")
    print(open(lc.OUT / f"{OID}_summary.csv").read())


if __name__ == "__main__":
    main()
